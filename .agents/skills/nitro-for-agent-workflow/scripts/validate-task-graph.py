#!/usr/bin/env python3
"""Validate that a Nitro for Agent task graph matches its task contracts."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


TASK_RE = re.compile(r"^- \[[ xX]\] (task_[0-9]{3,}):")
ALLOWED_TASK_FIELDS = {
    "task_id",
    "title",
    "dependencies",
    "expected_artifacts",
    "evaluation_checks",
}
CANONICAL_LAYOUT = {
    "agentRoot": "app_agents",
    "serviceRoot": "services",
    "resourceRoot": "resources",
    "testRoot": "tests",
}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc


def task_ids_from_md(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {
        match.group(1)
        for line in path.read_text(encoding="utf-8").splitlines()
        if (match := TASK_RE.match(line))
    }


def normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    return [str(item) for item in value] if isinstance(value, list) else [str(value)]


def expected_evaluation_checks(contract: dict[str, Any]) -> list[str]:
    return normalize_list(contract.get("acceptance_checks")) + [
        f"validation command: {command}" for command in normalize_list(contract.get("validation_commands"))
    ]


def contracts_by_id(change_dir: Path, errors: list[str]) -> dict[str, dict[str, Any]]:
    contracts: dict[str, dict[str, Any]] = {}
    for contract_path in sorted((change_dir / "task_contracts").glob("*.json")):
        rel = contract_path.relative_to(change_dir)
        try:
            data = load_json(contract_path)
        except ValueError as exc:
            errors.append(f"{rel}: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel}: task contract must be an object")
            continue
        task_id = data.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            errors.append(f"{rel}: task contract missing task_id")
        elif task_id in contracts:
            errors.append(f"duplicate task_id in task contracts: {task_id}")
        else:
            contracts[task_id] = data
    return contracts


def validate_string_list(task_id: str, task: dict[str, Any], field: str, errors: list[str], *, require_non_empty: bool = False) -> None:
    value = task.get(field)
    if not isinstance(value, list):
        errors.append(f"{task_id}: {field} must be a list")
        return
    if require_non_empty and not value:
        errors.append(f"{task_id}: {field} must not be empty")
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item:
            errors.append(f"{task_id}: {field}[{index}] must be a non-empty string")


def validate_graph_matches_contracts(tasks: list[Any], contracts: dict[str, dict[str, Any]], errors: list[str]) -> None:
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("task_id"), str):
            continue
        task_id = task["task_id"]
        contract = contracts.get(task_id)
        if contract is None:
            continue
        expected = {
            "title": str(contract.get("title") or task_id),
            "dependencies": normalize_list(contract.get("dependencies")),
            "expected_artifacts": normalize_list(contract.get("outputs")),
            "evaluation_checks": expected_evaluation_checks(contract),
        }
        for field, value in expected.items():
            if task.get(field) != value:
                suffix = " task contract outputs" if field == "expected_artifacts" else " task contract"
                errors.append(f"{task_id}: {field} must match{suffix}")


def validate_outputs_against_managed_layout(change_dir: Path, contracts: dict[str, dict[str, Any]], errors: list[str]) -> None:
    project_root = change_dir.parents[2]
    state_path = project_root / ".nitro" / "nitro-for-agent" / "project-state.json"
    if not state_path.is_file():
        errors.append("managed project state is required before Task Breakdown approval")
        return
    try:
        state = load_json(state_path)
    except ValueError as exc:
        errors.append(f"invalid managed project state: {exc}")
        return
    layout = state.get("layout") if isinstance(state, dict) else None
    if not isinstance(layout, dict) or set(layout) != set(CANONICAL_LAYOUT):
        errors.append("managed project state has an invalid layout mapping")
        return
    for task_id, contract in contracts.items():
        for output in normalize_list(contract.get("outputs")):
            path = Path(output)
            if path.is_absolute() or ".." in path.parts:
                errors.append(f"{task_id}: output must be a safe repo-root-relative path: {output}")
                continue
            first = path.parts[0] if path.parts else ""
            for role, canonical in CANONICAL_LAYOUT.items():
                mapped = layout[role]
                if first == canonical and mapped not in {None, canonical}:
                    errors.append(
                        f"{task_id}: output {output} introduces canonical {canonical}/ beside recorded {role} {mapped}"
                    )


def validate_graph(graph: Any, change_dir: Path | None, allow_empty: bool) -> list[str]:
    if not isinstance(graph, dict):
        return ["task graph must be a JSON object"]
    tasks = graph.get("tasks")
    if not isinstance(tasks, list):
        return ["task graph must contain tasks list"]

    errors: list[str] = []
    if not tasks and not allow_empty:
        errors.append("task graph must contain at least one task")
    seen: set[str] = set()
    graph_ids: set[str] = set()
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            errors.append(f"tasks[{index}] must be an object")
            continue
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            errors.append(f"tasks[{index}] missing task_id")
            continue
        if task_id in seen:
            errors.append(f"duplicate task_id: {task_id}")
        seen.add(task_id)
        graph_ids.add(task_id)
        extra_fields = sorted(set(task) - ALLOWED_TASK_FIELDS)
        if extra_fields:
            errors.append(f"{task_id}: unsupported task_graph fields: {', '.join(extra_fields)}")
        for field in ("title",):
            if not isinstance(task.get(field), str) or not task[field]:
                errors.append(f"{task_id}: missing {field}")
        validate_string_list(task_id, task, "dependencies", errors)
        validate_string_list(task_id, task, "expected_artifacts", errors, require_non_empty=True)
        validate_string_list(task_id, task, "evaluation_checks", errors)

    for task in tasks:
        if isinstance(task, dict) and isinstance(task.get("task_id"), str) and isinstance(task.get("dependencies"), list):
            for dependency in task["dependencies"]:
                if isinstance(dependency, str) and dependency not in graph_ids:
                    errors.append(f"{task['task_id']}: dependency target does not exist: {dependency}")

    if change_dir:
        contracts = contracts_by_id(change_dir, errors)
        tasks_md = change_dir / "tasks.md"
        if not tasks_md.is_file():
            errors.append("task graph requires tasks.md when --change-dir is provided")
        md_ids = task_ids_from_md(tasks_md)
        for label, expected_ids in (("tasks.md", md_ids), ("task_contracts/*.json", set(contracts))):
            if graph_ids != expected_ids:
                missing = ", ".join(sorted(expected_ids - graph_ids))
                extra = ", ".join(sorted(graph_ids - expected_ids))
                details = "; ".join(part for part in (f"missing from graph: {missing}" if missing else "", f"extra in graph: {extra}" if extra else "") if part)
                errors.append(f"task graph ids must match {label} ids: {details}")
        validate_graph_matches_contracts(tasks, contracts, errors)
        validate_outputs_against_managed_layout(change_dir, contracts, errors)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Nitro for Agent task_graph.json")
    parser.add_argument("task_graph")
    parser.add_argument("--change-dir", default=None)
    parser.add_argument("--allow-empty", action="store_true")
    args = parser.parse_args()
    try:
        graph = load_json(Path(args.task_graph))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = validate_graph(graph, Path(args.change_dir) if args.change_dir else None, args.allow_empty)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"task graph validation failed: {len(errors)} error(s)")
        return 1
    print("task graph validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
