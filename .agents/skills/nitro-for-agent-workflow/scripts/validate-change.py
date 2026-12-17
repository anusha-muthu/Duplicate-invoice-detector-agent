#!/usr/bin/env python3
"""Validate a Nitro for Agent change without requiring the OpenSpec CLI."""

from __future__ import annotations

import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


TASK_RE = re.compile(r"^- \[[ xX]\] (task_[0-9]{3,}):")
EVALUATION_STATUSES = {"passed", "skipped", "blocked_config_input", "blocked_auth", "blocked_config", "blocked_runtime", "failed"}
errors = 0
warnings = 0


def error(message: str) -> None:
    global errors
    errors += 1
    print(f"ERROR: {message}", file=sys.stderr)


def warn(message: str) -> None:
    global warnings
    warnings += 1
    print(f"WARN: {message}", file=sys.stderr)


def info(message: str) -> None:
    print(f"INFO: {message}")


def load_json(path: Path) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        error(f"invalid JSON: {path}: {exc}")
        return None


def require_file(change_dir: Path, relative: str) -> None:
    if not (change_dir / relative).is_file():
        error(f"missing file: {relative}")


def require_dir(change_dir: Path, relative: str) -> None:
    if not (change_dir / relative).is_dir():
        error(f"missing directory: {relative}")


def forbidden_output(output: str) -> bool:
    normalized = output
    while normalized.startswith("./"):
        normalized = normalized[2:]
    collapsed = posixpath.normpath(normalized)
    return (
        collapsed == ".."
        or collapsed.startswith("../")
        or "/../" in f"/{normalized}/"
        or normalized == "openspec"
        or normalized.startswith("openspec/")
        or normalized == "build/artifacts"
        or normalized.startswith("build/artifacts/")
    )


def validate_contract_outputs(contract_path: Path, change_dir: Path) -> str | None:
    rel = contract_path.relative_to(change_dir).as_posix()
    contract = load_json(contract_path)
    if not isinstance(contract, dict):
        return None
    outputs = contract.get("outputs")
    if "outputs" not in contract:
        error(f"task contract {rel} missing outputs")
    elif not isinstance(outputs, list) or not outputs:
        error(f"task contract {rel} outputs must be a non-empty array")
    else:
        for index, output in enumerate(outputs):
            label = f"outputs[{index}]"
            if not isinstance(output, str):
                error(f"task contract {rel} {label} must be a string")
            elif output.strip() == "":
                error(f"task contract {rel} {label} must not be empty")
            elif output.startswith("/") or (len(output) > 2 and output[1] == ":" and output[2:3] in ("\\", "/")):
                error(f"task contract {rel} {label} must be repo-root-relative, not absolute: {output}")
            elif forbidden_output(output):
                error(f"task contract {rel} {label} must not traverse outside the repo root or point into workflow state: {output}")
    task_id = contract.get("task_id")
    if not isinstance(task_id, str) or not task_id:
        error(f"task contract {rel} missing task_id")
        return None
    return task_id


def validate_live_llm_proof(proof_path: Path, change_dir: Path) -> None:
    rel = proof_path.relative_to(change_dir).as_posix()
    proof = load_json(proof_path)
    if not isinstance(proof, dict):
        return
    checks = [
        (proof.get("status") == "passed", "must have status passed when live LLM proof is required"),
        (proof.get("mock_or_stub") is False, "must record mock_or_stub false"),
        (proof.get("runtime_path_verified") is True, "must record runtime_path_verified true"),
        (proof.get("response_nonempty") is True, "must record response_nonempty true"),
        (proof.get("error_detected") is False, "must record error_detected false"),
    ]
    for passed, message in checks:
        if not passed:
            error(f"live LLM proof {rel} {message}")


def run_validator(script: Path, *args: Path | str, label: str) -> None:
    if not script.is_file():
        error(f"missing {label} validator: {script}")
        return
    result = subprocess.run([sys.executable, str(script), *(str(arg) for arg in args)], check=False)
    if result.returncode:
        error(f"{label} validation failed")


def completed_task_ids(tasks_md: Path) -> set[str]:
    if not tasks_md.is_file():
        return set()
    completed: set[str] = set()
    for line in tasks_md.read_text(encoding="utf-8").splitlines():
        match = TASK_RE.match(line)
        if match and line[3:4].lower() == "x":
            completed.add(match.group(1))
    return completed


def validate_blockers(blockers_path: Path, change_dir: Path) -> None:
    if not blockers_path.is_file():
        return
    match = re.search(r"^\s*Active blockers:\s*(.+?)\s*$", blockers_path.read_text(encoding="utf-8"), re.IGNORECASE | re.MULTILINE)
    rel = blockers_path.relative_to(change_dir).as_posix()
    if not match:
        error(f"{rel} must declare Active blockers: none or describe active blockers")
    elif match.group(1).strip().casefold() != "none":
        error(f"{rel} reports active blockers: {match.group(1).strip()}")


def validate_evaluation_artifacts(change_dir: Path) -> None:
    report = change_dir / "validation" / "evaluation_report.md"
    result = change_dir / "validation" / "evaluation_result.json"
    if report.is_file() and not result.is_file():
        error("validation/evaluation_report.md requires validation/evaluation_result.json")
        return
    if not result.is_file():
        return
    evaluation = load_json(result)
    if not isinstance(evaluation, dict):
        return
    status = evaluation.get("status")
    if status not in EVALUATION_STATUSES:
        error("validation/evaluation_result.json must contain a supported status")
    if not report.is_file():
        error("validation/evaluation_result.json requires validation/evaluation_report.md")

    revision_plan = change_dir / "validation" / "revision_plan.json"
    if not revision_plan.is_file():
        error("Evaluation artifacts require validation/revision_plan.json with status VALIDATION_PASSED")
    else:
        validation = load_json(revision_plan)
        if not isinstance(validation, dict) or validation.get("status") != "VALIDATION_PASSED":
            error("Evaluation artifacts require validation/revision_plan.json with status VALIDATION_PASSED")
    if not (change_dir / "approvals" / "validation.md").is_file():
        error("Evaluation artifacts require approvals/validation.md")
    if status == "passed":
        required_values = {
            "config_ready": True,
            "runtime_path_verified": True,
            "end_to_end_request_response_verified": True,
            "mock_or_stub": False,
            "response_nonempty": True,
            "error_detected": False,
        }
        for field, expected in required_values.items():
            if evaluation.get(field) is not expected:
                error(f"passed Evaluation result must record {field}: {str(expected).lower()}")
        for field in ("runtime_surface", "evidence"):
            if not isinstance(evaluation.get(field), str) or not evaluation[field].strip():
                error(f"passed Evaluation result requires non-empty {field}")
        for field in ("config_refs", "golden_cases_executed", "rubric_results"):
            if not isinstance(evaluation.get(field), list) or not evaluation[field]:
                error(f"passed Evaluation result requires non-empty {field}")
        golden_cases = evaluation.get("golden_cases_executed")
        if isinstance(golden_cases, list) and any(not isinstance(case_id, str) or not case_id.strip() for case_id in golden_cases):
            error("passed Evaluation golden_cases_executed must contain non-empty case IDs")
        rubric_results = evaluation.get("rubric_results")
        if isinstance(rubric_results, list):
            required_rubric_fields = ("case_id", "status", "input_ref", "assertions", "response_evidence", "rubric_summary")
            for index, rubric in enumerate(rubric_results):
                if not isinstance(rubric, dict):
                    error(f"passed Evaluation rubric_results[{index}] must be an object")
                    continue
                for field in required_rubric_fields:
                    value = rubric.get(field)
                    if field == "assertions":
                        if not isinstance(value, list) or not value:
                            error(f"passed Evaluation rubric_results[{index}] requires non-empty assertions")
                    elif not isinstance(value, str) or not value.strip():
                        error(f"passed Evaluation rubric_results[{index}] requires non-empty {field}")
                if rubric.get("status") != "passed":
                    error(f"passed Evaluation rubric_results[{index}] must have status passed")
            if isinstance(golden_cases, list):
                rubric_case_ids = {item.get("case_id") for item in rubric_results if isinstance(item, dict)}
                if set(golden_cases) != rubric_case_ids:
                    error("passed Evaluation golden_cases_executed must exactly match rubric result case_id values")


def load_evaluation_plan_contract(root_dir: Path) -> dict[str, tuple[str, ...]] | None:
    contract_path = root_dir / "openspec" / "schemas" / "nitro-for-agent-flow" / "templates" / "evaluation-plan-contract.json"
    contract = load_json(contract_path)
    if not isinstance(contract, dict):
        return None
    sections = contract.get("sections")
    fields = contract.get("fields")
    if not all(isinstance(value, list) and all(isinstance(item, str) and item for item in value) for value in (sections, fields)):
        error("evaluation-plan contract must contain non-empty string sections and fields")
        return None
    return {"sections": tuple(sections), "fields": tuple(fields)}


def validate_evaluation_plan(change_dir: Path, root_dir: Path) -> None:
    path = change_dir / "evaluation_plan.md"
    if not path.is_file():
        return
    contract = load_evaluation_plan_contract(root_dir)
    if contract is None:
        return
    content = path.read_text(encoding="utf-8")
    for section in contract["sections"]:
        if not re.search(rf"^#+\s+{re.escape(section)}\s*$", content, re.IGNORECASE | re.MULTILINE):
            error(f"evaluation_plan.md missing required section: {section}")
    for field in contract["fields"]:
        if field not in content:
            error(f"evaluation_plan.md missing required field: {field}")


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python .agents/skills/nitro-for-agent-workflow/scripts/validate-change.py <change-id>", file=sys.stderr)
        return 2

    change_id = sys.argv[1]
    script_dir = Path(__file__).resolve().parent
    root_dir = script_dir.parents[3]
    change_dir = root_dir / "openspec" / "changes" / change_id
    graph_validator = script_dir / "validate-task-graph.py"
    build_validator = root_dir / ".agents" / "skills" / "nitro-for-agent-build" / "scripts" / "validate-build-evidence.py"
    if not change_dir.is_dir():
        error(f"missing change directory: openspec/changes/{change_id}")
        print(f"validation failed: {errors} error(s), {warnings} warning(s)", file=sys.stderr)
        return 1

    for directory in ["specs", "task_contracts", "approvals", "workspace", "build", "validation"]:
        require_dir(change_dir, directory)
    for relative in [
        ".openspec.yaml",
        "input.json",
        "interview.md",
        "proposal.md",
        "specs/nitro-for-agent-flows/spec.md",
        "assumptions.md",
        "unresolved_questions.md",
    ]:
        require_file(change_dir, relative)

    tasks_md = change_dir / "tasks.md"
    contract_ids: set[str] = set()
    for contract in sorted((change_dir / "task_contracts").glob("*.json")):
        task_id = validate_contract_outputs(contract, change_dir)
        if task_id:
            contract_ids.add(task_id)
            if not tasks_md.is_file():
                error("task contracts exist before tasks.md")
            elif f"{task_id}:" not in tasks_md.read_text(encoding="utf-8"):
                error(f"task contract {contract.relative_to(change_dir)} has no matching task id in tasks.md")

    task_graph = change_dir / "task_graph.json"
    if task_graph.is_file():
        run_validator(graph_validator, task_graph, "--change-dir", change_dir, label="task_graph.json")

    design_approval = change_dir / "approvals" / "design.md"
    proposal_approval = change_dir / "approvals" / "proposal.md"
    task_approval = change_dir / "approvals" / "task-breakdown.md"
    if design_approval.is_file() and not proposal_approval.is_file():
        error("design approval exists before proposal approval")
    if task_approval.is_file():
        if not design_approval.is_file():
            error("task breakdown approval exists before design approval")
        require_file(change_dir, "coverage_report.md")
        if not task_graph.is_file():
            error("task breakdown approval requires task_graph.json")
        require_file(change_dir, "evaluation_plan.md")
        validate_evaluation_plan(change_dir, root_dir)

    progress_log = change_dir / "build" / "progress_log.md"
    if progress_log.is_file() and not task_approval.is_file():
        error("build/progress_log.md exists before task breakdown approval")
    validate_blockers(change_dir / "build" / "blockers.md", change_dir)
    completed = completed_task_ids(tasks_md)
    if completed or (change_dir / "build" / "build_result.json").is_file():
        run_validator(build_validator, change_dir, label="build evidence")

    proof = change_dir / "validation" / "live_llm_proof.json"
    if proof.is_file():
        validate_live_llm_proof(proof, change_dir)
    live_llm_required = any(
        path.is_file() and re.search(r"^\s*-?\s*Live LLM proof:\s*required(?:\s|$)", path.read_text(encoding="utf-8"), re.IGNORECASE | re.MULTILINE)
        for path in (change_dir / "design.md", change_dir / "coverage_report.md")
    )
    revision_plan = change_dir / "validation" / "revision_plan.json"
    if live_llm_required and revision_plan.is_file():
        plan = load_json(revision_plan)
        if isinstance(plan, dict) and plan.get("status") == "VALIDATION_PASSED" and not proof.is_file():
            error("VALIDATION_PASSED requires validation/live_llm_proof.json because Live LLM proof is required")

    validate_evaluation_artifacts(change_dir)

    if shutil.which("openspec"):
        result = subprocess.run(["openspec", "validate", change_id, "--type", "change", "--json", "--no-interactive"], cwd=root_dir, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode:
            warn("optional OpenSpec validation did not pass; file-based validation remains authoritative for Nitro for Agent runtime")
        else:
            info("optional OpenSpec validation passed")
    else:
        info("OpenSpec CLI not found; skipped optional OpenSpec validation")

    if errors:
        print(f"validation failed: {errors} error(s), {warnings} warning(s)", file=sys.stderr)
        return 1
    print(f"validation passed: {warnings} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
