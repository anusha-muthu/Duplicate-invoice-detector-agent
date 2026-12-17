#!/usr/bin/env python3
"""Validate minimal structured Build evidence for completed Nitro for Agent tasks."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


CHECKED_RE = re.compile(r"^- \[[xX]\] (task_[0-9]{3,}):")


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc


def completed_task_ids(tasks_md: Path) -> list[str]:
    if not tasks_md.exists():
        return []
    ids: list[str] = []
    for line in tasks_md.read_text(encoding="utf-8").splitlines():
        match = CHECKED_RE.match(line)
        if match:
            ids.append(match.group(1))
    return ids


def validate_evidence_artifacts(task_id: str, evidence: Any, root_dir: Path, errors: list[str]) -> None:
    if not isinstance(evidence, list) or not evidence:
        errors.append(f"{task_id}: completed build_result requires non-empty evidence_artifacts")
        return
    for index, artifact in enumerate(evidence):
        label = f"evidence_artifacts[{index}]"
        if not isinstance(artifact, str) or not artifact.strip():
            errors.append(f"{task_id}: {label} must be a non-empty project-relative file path")
            continue
        artifact_path = Path(artifact)
        if artifact_path.is_absolute():
            errors.append(f"{task_id}: {label} must be project-relative, not absolute: {artifact}")
            continue
        resolved = (root_dir / artifact_path).resolve()
        if not resolved.is_relative_to(root_dir):
            errors.append(f"{task_id}: {label} must not traverse outside the project: {artifact}")
        elif not resolved.is_file():
            errors.append(f"{task_id}: {label} does not exist: {artifact}")


def validate(change_dir: Path) -> list[str]:
    errors: list[str] = []
    root_dir = change_dir.parents[2].resolve()
    completed = completed_task_ids(change_dir / "tasks.md")
    completed_set = set(completed)
    progress_log = change_dir / "build" / "progress_log.md"
    progress_text = progress_log.read_text(encoding="utf-8") if progress_log.exists() else ""
    build_result_path = change_dir / "build" / "build_result.json"

    if completed and not build_result_path.exists():
        return ["completed tasks require build/build_result.json"]
    if not build_result_path.exists():
        return []

    try:
        build_result = load_json(build_result_path)
    except ValueError as exc:
        return [str(exc)]

    task_results = build_result.get("task_results")
    if not isinstance(task_results, list):
        return ["build/build_result.json must contain task_results list"]

    by_task: dict[str, dict[str, Any]] = {}
    for index, result in enumerate(task_results):
        if not isinstance(result, dict):
            errors.append(f"task_results[{index}] must be an object")
            continue
        task_id = result.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            errors.append(f"task_results[{index}] missing task_id")
            continue
        by_task[task_id] = result
        status = result.get("status")
        if not isinstance(status, str) or not status:
            errors.append(f"{task_id}: missing status")
        if status == "completed":
            if task_id not in completed_set:
                errors.append(f"{task_id}: completed build_result requires checked task in tasks.md")
            if not progress_log.exists():
                errors.append(f"{task_id}: completed build_result requires build/progress_log.md")
            elif task_id not in progress_text:
                errors.append(f"{task_id}: completed build_result requires progress log evidence")
            validate_evidence_artifacts(task_id, result.get("evidence_artifacts"), root_dir, errors)
        if status in {"failed", "blocked"} and not (result.get("error_context") or result.get("blocker_reason")):
            errors.append(f"{task_id}: {status} result requires error_context or blocker_reason")

    for task_id in completed:
        result = by_task.get(task_id)
        if not result:
            errors.append(f"completed task {task_id} has no build_result task entry")
            continue
        if result.get("status") != "completed":
            errors.append(f"completed task {task_id} build_result status must be completed")
        validate_evidence_artifacts(task_id, result.get("evidence_artifacts"), root_dir, errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Nitro for Agent Build evidence")
    parser.add_argument("change_dir")
    args = parser.parse_args()

    errors = validate(Path(args.change_dir))
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"build evidence validation failed: {len(errors)} error(s)")
        return 1
    print("build evidence validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
