#!/usr/bin/env python3
"""Generate task_graph.json from Nitro for Agent task contracts."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


TASK_RE = re.compile(r"^- \[[ xX]\] (task_[0-9]{3,}):\s*(.+?)\s*$")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"invalid JSON in {path}: {exc}") from exc


def task_lines(tasks_md: Path) -> list[tuple[str, str]]:
    if not tasks_md.exists():
        return []
    tasks: list[tuple[str, str]] = []
    for line in tasks_md.read_text(encoding="utf-8").splitlines():
        match = TASK_RE.match(line)
        if match:
            tasks.append((match.group(1), match.group(2)))
    return tasks


def normalize_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    return [str(value)]


def output_path(root: Path, change_id: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    return root / "openspec" / "changes" / change_id / "task_graph.json"


def build_graph(root: Path, change_id: str) -> dict:
    change_dir = root / "openspec" / "changes" / change_id
    if not change_dir.is_dir():
        raise SystemExit(f"missing change directory: openspec/changes/{change_id}")

    task_order = task_lines(change_dir / "tasks.md")
    task_titles = {task_id: title for task_id, title in task_order}
    ordered_ids = [task_id for task_id, _ in task_order]

    contracts: dict[str, dict] = {}
    for contract_path in sorted((change_dir / "task_contracts").glob("*.json")):
        contract = read_json(contract_path)
        task_id = str(contract.get("task_id", ""))
        if not task_id:
            raise SystemExit(f"task contract missing task_id: {contract_path.relative_to(change_dir)}")
        if task_id in contracts:
            raise SystemExit(f"duplicate task_id in task contracts: {task_id}")
        contracts[task_id] = contract

    if not ordered_ids:
        ordered_ids = sorted(contracts)

    missing_contracts = [task_id for task_id in ordered_ids if task_id not in contracts]
    if missing_contracts:
        raise SystemExit("missing task contracts for: " + ", ".join(missing_contracts))

    contract_without_task = [task_id for task_id in contracts if task_titles and task_id not in task_titles]
    if contract_without_task:
        raise SystemExit("task contracts missing from tasks.md: " + ", ".join(sorted(contract_without_task)))

    tasks = []
    for task_id in ordered_ids:
        contract = contracts[task_id]
        evaluation_checks = normalize_list(contract.get("acceptance_checks"))
        evaluation_checks.extend(
            f"validation command: {command}" for command in normalize_list(contract.get("validation_commands"))
        )
        tasks.append(
            {
                "task_id": task_id,
                "title": str(contract.get("title") or task_titles.get(task_id) or task_id),
                "dependencies": normalize_list(contract.get("dependencies")),
                "expected_artifacts": normalize_list(contract.get("outputs")),
                "evaluation_checks": evaluation_checks,
            }
        )

    return {
        "schema_version": 1,
        "change_id": change_id,
        "source": {
            "tasks": f"openspec/changes/{change_id}/tasks.md",
            "task_contracts": f"openspec/changes/{change_id}/task_contracts/*.json",
        },
        "tasks": tasks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Nitro for Agent task_graph.json")
    parser.add_argument("change_id")
    parser.add_argument("--root", default=None)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else repo_root()
    graph = build_graph(root, args.change_id)
    target = output_path(root, args.change_id, args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(graph, indent=2) + "\n", encoding="utf-8")
    print(target.relative_to(root) if target.is_relative_to(root) else target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
