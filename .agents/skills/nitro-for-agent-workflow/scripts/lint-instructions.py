#!/usr/bin/env python3
"""Check that the packaged Nitro for Agent instructions preserve controller boundaries."""

from __future__ import annotations

import sys
from pathlib import Path


STATUSES = ["passed", "skipped", "blocked_config_input", "blocked_auth", "blocked_config", "blocked_runtime", "failed"]


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    content_root = script_dir.parents[3]
    errors: list[str] = []

    def text(relative: str) -> str:
        path = content_root / relative
        if not path.is_file():
            errors.append(f"missing file for instruction lint: {relative}")
            return ""
        return path.read_text(encoding="utf-8")

    def require(relative: str, expected: str, description: str) -> None:
        if expected not in text(relative):
            errors.append(f"{relative} missing {description}")

    def require_statuses(relative: str) -> None:
        content = text(relative)
        for status in STATUSES:
            if status not in content:
                errors.append(f"{relative} missing Evaluation status: {status}")

    workflow = ".agents/skills/nitro-for-agent-workflow/SKILL.md"
    contracts = ".agents/skills/nitro-for-agent-workflow/references/artifact-contracts.md"
    communication = ".agents/skills/nitro-for-agent-workflow/references/ste-inspired-communication.md"
    evaluator = ".agents/skills/nitro-for-agent-evaluate/SKILL.md"
    require("AGENTS.md", "$nitro-for-agent-evaluate", "nitro-for-agent-evaluate in the user-facing skill set")
    require(workflow, "Spec is parent-owned in this harness version.", "parent-owned Spec rule")
    require(workflow, "the parent writes `validation/evaluation_report.md` and `validation/evaluation_result.json` directly with `status: \"skipped\"`", "parent-owned Evaluation skip rule")
    require(contracts, "parent workflow records a skip without delegating to the evaluator", "parent-owned Evaluation skip contract")
    require(workflow, "Evaluation planning is required before Task Breakdown approval; Evaluation execution is optional after Validation approval.", "Evaluation planning/execution distinction")
    require(workflow, "A new request qualifies when it asks to create, change, validate, or manage an agentic application", "IAT eligibility rule")
    require(workflow, "Route requests mentioning `Nitro for Agent`", "broad Nitro for Agent routing rule")
    require(workflow, "Immediately after routing, apply the Scope Gate", "Scope Gate after routing")
    require(workflow, "do not create or alter a change directory and do not delegate", "Scope Gate rejection no-write rule")
    require(workflow, "The Scope Gate is the one-time admission decision", "one-time Scope Gate rule")
    require("AGENTS.md", "Route Nitro for Agent, IAT, Agent SDK, agentic-work, LLM/model", "AGENTS broad routing rule")
    require("AGENTS.md", "Immediately after routing, apply the Scope Gate", "AGENTS Scope Gate")
    require("AGENTS.md", "do not create or alter artifacts", "AGENTS Scope Gate no-write rule")
    require("AGENTS.md", "The Scope Gate is the one-time admission decision", "AGENTS one-time Scope Gate rule")
    require(workflow, "attempt subagent delegation before parent-thread phase artifact work", "subagent delegation-first guarantee")
    require(workflow, "Run at most one delegated phase at a time.", "single-flight delegation rule")
    require(workflow, "agent-thread-limit error", "thread-limit fallback rule")
    require(workflow, "workspace/delegation_state.md", "delegation state artifact")
    require(workflow, "## User-Facing Communication", "plain-language controller communication contract")
    require(workflow, "Do not relay raw subagent wording", "raw subagent wording prohibition")
    require(workflow, "Use `references/ste-inspired-communication.md`", "STE-inspired communication reference")
    require(workflow, "the observed application impact", "Validation revision user-impact requirement")
    require(".codex/agents/nitro_for_agent_validator.toml", "the observed application impact", "validator user-impact handoff")
    require(workflow, "run the read-only preflight before Interview/Proposal or delegation", "environment preflight execution rule")
    require(workflow, "A non-ready report blocks Interview, Proposal, delegation, and all technical phases", "environment preflight workflow gate")
    lambda_rule = "app_agents/lambdas/<module>.py"
    known_issues_rule = "Known Issues"
    lambda_surfaces = [
        workflow,
        ".agents/skills/nitro-for-agent-design/SKILL.md",
        ".agents/skills/nitro-for-agent-tasks/SKILL.md",
        ".agents/skills/nitro-for-agent-build/SKILL.md",
        ".codex/agents/nitro_for_agent_designer.toml",
        ".codex/agents/nitro_for_agent_task_planner.toml",
        ".codex/agents/nitro_for_agent_builder.toml",
    ]
    for relative in lambda_surfaces:
        require(relative, lambda_rule, "greenfield lambda-directory convention")
        require(relative, "app_agents/lambdas.py", "root-level lambda-module prohibition")
    known_issues_surfaces = [
        workflow,
        ".agents/skills/nitro-for-agent-build/SKILL.md",
        ".agents/skills/nitro-for-agent-validate/SKILL.md",
        ".codex/agents/nitro_for_agent_builder.toml",
        ".codex/agents/nitro_for_agent_validator.toml",
    ]
    for relative in known_issues_surfaces:
        require(relative, known_issues_rule, "toolkitdocs Known Issues troubleshooting rule")
    require("AGENTS.md", lambda_rule, "generated-project lambda-directory convention")
    require("AGENTS.md", known_issues_rule, "generated-project Known Issues troubleshooting rule")
    require("INSTRUCTIONS.md", lambda_rule, "generated-project lambda-directory convention")
    require("INSTRUCTIONS.md", known_issues_rule, "generated-project Known Issues troubleshooting rule")
    require("AGENTS.md", "ste-inspired-communication.md", "generated-project STE-inspired communication reference")
    require("INSTRUCTIONS.md", "STE-inspired communication guide", "generated-project STE-inspired communication policy")
    require(communication, "ASD-STE100 compliance.", "no false ASD-STE100 compliance claim")
    require(communication, "workflow artifacts or subagent handoffs", "controller-only communication scope")
    require(communication, "(plain explanation)", "technical-term explanation pattern")
    require(communication, "### Scope Gate rejection", "Scope Gate response pattern")
    require(communication, "### Blocker", "blocker response pattern")
    require(communication, "### Validation revision", "Validation revision response pattern")
    require(communication, "### Passed Validation", "passed Validation response pattern")
    require(communication, "Give technical detail when it is needed for a safe decision.", "critical technical-detail rule")
    require(".codex/agents/nitro_for_agent_interviewer.toml", "Record exactly one blocking question for the parent to ask", "parent-owned interview question rule")
    require(evaluator, "Use the `toolkitdocs` MCP server as the first-class current IAT reference", "Evaluation toolkitdocs rule")
    require(".codex/agents/nitro_for_agent_evaluator.toml", "Treat toolkitdocs as the first-class current IAT reference", "Evaluator toolkitdocs rule")
    require(".agents/skills/nitro-for-agent-tasks/SKILL.md", "current toolkitdocs guidance when runtime/config/auth/service/tool/MCP/live-path behavior is in scope", "Task Breakdown docs-grounded Evaluation plan")

    for relative in [evaluator, workflow, contracts, "openspec/config.yaml", "openspec/schemas/nitro-for-agent-flow/templates/evaluation.md"]:
        require_statuses(relative)

    design_template = text("openspec/schemas/nitro-for-agent-flow/templates/design.md").casefold()
    for framework in ("langchain", "langgraph"):
        if framework in design_template:
            errors.append(f"design template must not contain non-IAT framework placeholder: {framework}")

    inputs = evaluator and text(evaluator).split("## Evaluation Scope", 1)[0]
    for forbidden in ["tasks.md", "task_contracts", "coverage_report.md", "build/progress_log.md", "build/artifacts"]:
        if forbidden in inputs:
            errors.append(f"{evaluator} lists forbidden Evaluation input: {forbidden}")

    searchable = [content_root / "AGENTS.md", content_root / ".agents" / "skills", content_root / ".codex" / "agents", content_root / "openspec"]
    for root in searchable:
        for path in root.rglob("*") if root.exists() else []:
            if "__pycache__" in path.parts or path.name == "lint-instructions.py":
                continue
            if path.is_file() and "runtime validation" in path.read_text(encoding="utf-8", errors="ignore").casefold():
                errors.append(f"legacy Runtime Validation wording found: {path.relative_to(content_root)}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"instruction lint failed with {len(errors)} error(s)", file=sys.stderr)
        return 1
    print("instruction lint passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
