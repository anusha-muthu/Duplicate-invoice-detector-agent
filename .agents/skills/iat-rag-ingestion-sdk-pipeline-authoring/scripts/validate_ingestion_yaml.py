#!/usr/bin/env python3
"""Validate an IAT ingestion YAML file."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path
from unittest.mock import patch

import yaml


def load_yaml(config_path: Path) -> dict:
    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError("Root YAML document must be a mapping/object.")
    return data


def _validate_with_sdk_models(config_path: Path) -> None:
    from iat_rag_ingestion.config.config_manager import AppConfig

    # Validate SDK models without ConfigManager's logging/file setup.
    AppConfig(**load_yaml(config_path))


def validate_with_pydantic(config_path: Path, sdk_root: Path | None = None, check_db_connectivity: bool = False) -> None:
    if sdk_root is not None:
        sys.path.insert(0, str(sdk_root))
    try:
        importlib.import_module("iat_rag_ingestion.config.config_manager")
    except Exception as exc:
        raise RuntimeError(
            "Failed to import IAT ingestion SDK config models. "
            "Install compatible SDK dependencies in the project environment; use --sdk-root only for a source checkout."
        ) from exc

    if check_db_connectivity:
        _validate_with_sdk_models(config_path)
        return

    # AppConfig registers databases during validation; static checks replace only
    # that external boundary and restore it even if model validation fails.
    with patch("iat_rag_ingestion.core.db_connection_manager.get_db_manager", return_value=object()):
        _validate_with_sdk_models(config_path)


def validate_with_jsonschema(config_data: dict, schema_path: Path) -> None:
    try:
        import jsonschema
    except Exception as exc:
        raise RuntimeError("jsonschema is not installed; cannot run JSON Schema validation.") from exc

    with schema_path.open("r", encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.validate(config_data, schema)


def discover_schema(explicit_schema: str | None, config_path: Path) -> Path | None:
    if explicit_schema:
        return Path(explicit_schema).expanduser().resolve()

    for base in [config_path.parent, *config_path.parents]:
        candidate = base / "schemas" / "iat-ingestion.schema.json"
        if candidate.exists():
            return candidate.resolve()
    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate an IAT ingestion YAML file.")
    parser.add_argument("config", help="Path to the ingestion YAML file.")
    parser.add_argument(
        "--sdk-root",
        help="Optional source root containing iat_rag_ingestion/. Defaults to the installed SDK.",
    )
    parser.add_argument(
        "--schema",
        help="Path to iat-ingestion.schema.json. If omitted, the script searches for schemas/iat-ingestion.schema.json.",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "pydantic", "jsonschema", "both"],
        default="auto",
        help="Validation mode. 'auto' validates SDK models and adds JSON Schema when found; 'jsonschema' can run without the SDK.",
    )
    parser.add_argument(
        "--check-db-connectivity",
        action="store_true",
        help="When running SDK/Pydantic validation, also execute the SDK's live database connectivity checks. Leave unset for scaffold-safe static validation.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.check_db_connectivity and args.mode == "jsonschema":
        print("[FAIL] --check-db-connectivity requires SDK model validation.", file=sys.stderr)
        return 2

    config_path = Path(args.config).expanduser().resolve()
    if not config_path.exists():
        print(f"[FAIL] Config file not found: {config_path}", file=sys.stderr)
        return 1

    try:
        config_data = load_yaml(config_path)
        print(f"[OK] YAML syntax: {config_path}")
    except Exception as exc:
        print(f"[FAIL] YAML syntax: {exc}", file=sys.stderr)
        return 1

    sdk_root = Path(args.sdk_root).expanduser().resolve() if args.sdk_root else None
    schema_path = discover_schema(args.schema, config_path)

    run_pydantic = False
    run_schema = False

    if args.mode == "pydantic":
        run_pydantic = True
    elif args.mode == "jsonschema":
        run_schema = True
    elif args.mode == "both":
        run_pydantic = True
        run_schema = True
    else:
        run_pydantic = True
        run_schema = schema_path is not None

    if run_pydantic:
        try:
            validate_with_pydantic(
                config_path,
                sdk_root,
                check_db_connectivity=args.check_db_connectivity,
            )
            if args.check_db_connectivity:
                print(f"[OK] Pydantic validation via SDK models with DB connectivity checks: {sdk_root or 'installed SDK'}")
            else:
                print(f"[OK] Static Pydantic validation via SDK models (DB connectivity skipped): {sdk_root or 'installed SDK'}")
        except Exception as exc:
            print(f"[FAIL] Pydantic validation: {exc}", file=sys.stderr)
            return 1

    if run_schema:
        if schema_path is None:
            print("[FAIL] No schema file found. Pass --schema or add schemas/iat-ingestion.schema.json.", file=sys.stderr)
            return 1
        try:
            validate_with_jsonschema(config_data, schema_path)
            print(f"[OK] JSON Schema validation: {schema_path}")
        except Exception as exc:
            print(f"[FAIL] JSON Schema validation: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
