#!/usr/bin/env python3
"""Resolve the installed Nitro for Agent runtime and delegate adoption commands."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path


def runtime_version(root: Path) -> tuple[int, int, int] | None:
    if not (root / "scripts" / "apply_existing_project.py").is_file():
        return None
    try:
        version = (root / "VERSION").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        return None
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


def managed_version(project: Path) -> str | None:
    path = project / ".nitro" / "nitro-for-agent" / "project-state.json"
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    if not isinstance(state, dict):
        return None
    version = state.get("harnessVersion")
    return version if state.get("schemaVersion") == 1 and isinstance(version, str) else None


def resolve_runtime(project: Path, home: Path | None = None, *, prefer_installed: bool = False) -> Path:
    version = managed_version(project)
    local = project / ".nitro" / "nitro-for-agent"
    local_version = runtime_version(local)
    local_matches = local_version is not None and version == ".".join(map(str, local_version))
    user = (home or Path(os.environ.get("HOME") or Path.home())) / ".nitro" / "nitro-for-agent"
    user_version = runtime_version(user)
    if local_matches:
        if prefer_installed and user_version is not None and user_version >= local_version:
            return user
        return local
    if user_version is not None:
        return user
    raise RuntimeError("Nitro for Agent is not installed for this user. Run the supported user-scope Nitro CLI setup command, then retry.")


def main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--project", default=".")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--recover", action="store_true")
    args, _ = parser.parse_known_args()
    project = Path(args.project).resolve()
    try:
        runtime = resolve_runtime(project, prefer_installed=(args.dry_run or args.apply) and not args.recover)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    entrypoint = runtime / "scripts" / "apply_existing_project.py"
    os.execv(sys.executable or "python3", [sys.executable or "python3", str(entrypoint), "--project", str(project), *sys.argv[1:]])
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
