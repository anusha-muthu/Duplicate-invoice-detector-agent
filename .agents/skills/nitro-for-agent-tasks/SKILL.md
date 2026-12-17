---
name: nitro-for-agent-tasks
description: Nitro for Agent Task Breakdown helper. Use after design approval to create or revise tasks.md, task_contracts/*.json, task_graph.json, coverage_report.md, and evaluation_plan.md for one change.
---

# Nitro for Agent Tasks Skill

Run only the Task Breakdown phase for one change directory.

## Inputs

Read:

- `proposal.md`
- `specs/nitro-for-agent-flows/spec.md`
- `design.md`
- `approvals/design.md`
- existing `tasks.md`, `task_contracts/*.json`, `task_graph.json`, `coverage_report.md`, and `evaluation_plan.md` when revising

Before proceeding, verify `approvals/design.md` exists unless the user explicitly asks for draft tasks before approval.

## IAT Source Of Truth

Use the `toolkitdocs` MCP server as the first-class source for current IAT docs, versions, patterns, features, and bugfixes. Use installed IAT/ORCA skills as applied guidance when turning design decisions into tasks. Tasks and task contracts should be specific to current IAT Agent SDK behavior, files, labels, graph/config structure, and validation expectations.

If IAT skills or `toolkitdocs` are unavailable, record that limitation in `coverage_report.md` and avoid inventing SDK-specific APIs.

When `design.md` includes `Preliminary Agent SDK Configuration` and `Graph Mermaid Diagram`, treat them as design inputs for planning implementation work. Create tasks and acceptance checks that require Build to validate and refine the preliminary ConfigCrate YAML, graph labels, graph state, routing, memory/checkpointer wiring, and the final diagram when applicable.

When `design.md` contains `Live LLM proof: required`, keep the requirement in the existing task contract structure: add explicit acceptance checks and project-specific `validation_commands` for the approved runtime surface. Do not add new task contract fields for this. Mirror the live-proof marker in `coverage_report.md`. If live model calls are not approved, use `Live LLM proof: not required` and keep validation commands mock-safe.

Task contract `outputs` must be repo-root-relative implementation paths outside `openspec/`. Do not use absolute paths, `openspec/`, `openspec/changes/`, or `build/artifacts/` as implementation outputs. If target paths cannot be inferred from the project layout or design, record a task-planning gap before asking for Task Breakdown approval.

Read `.nitro/nitro-for-agent/project-state.json` first and require every application output to use
its validated agent, service, resource, or test root as applicable. Missing or invalid state blocks
Tasks. Do not introduce a canonical root beside a recorded non-standard root.

For newly initialized projects, prefer the standard IAT project-init layout for task outputs: `app_agents/` for Agent SDK code, `app_agents/lambdas/<module>.py` for new Python lambda modules, `services/` for Service SDK code, and `resources/` for declarative config entrypoints. Do not create `app_agents/lambdas.py`. In brownfield work, preserve an existing root-level `app_agents/lambdas.py` and follow the existing layout unless the user explicitly requests migration. Use `resources/agent-config.yaml` for Agent SDK configuration examples unless the approved design names another path.

## Outputs

Write:

- `tasks.md`
- `task_contracts/*.json`
- `task_graph.json`
- `coverage_report.md`
- `evaluation_plan.md`

## tasks.md Rules

- Use stable ids in checkbox lines: `task_001`, `task_002`, and so on.
- Keep tasks ordered and independently executable.
- Include validation and documentation work when relevant.
- Do not mark tasks complete during planning.

## Task Contract Shape

Each `task_contracts/<task_id>.json` should include:

```json
{
  "task_id": "task_001",
  "title": "Implement configuration skeleton",
  "objective": "Create the minimal working artifact for this task.",
  "inputs": ["proposal.md", "design.md", "specs/nitro-for-agent-flows/spec.md"],
  "outputs": ["resources/agent-config.yaml"],
  "dependencies": [],
  "source_refs": ["proposal.md#Functional Requirements"],
  "iat_skills": ["iat-agent-sdk-config-authoring"],
  "acceptance_checks": ["Observable acceptance check"],
  "validation_commands": [],
  "notes": "Implementation guidance."
}
```

`outputs` are implementation paths relative to the project root, not paths relative to `openspec/changes/<change-id>/`.

## coverage_report.md Rules

- Map every proposal, spec, and design requirement to one or more task ids.
- Explicitly call out gaps before asking for Task Breakdown approval.

## evaluation_plan.md Rules

Create a lightweight but concrete Evaluation plan grounded in proposal/PRD requirements, specs, design, and current toolkitdocs guidance when runtime/config/auth/service/tool/MCP/live-path behavior is in scope. Evaluation is optional but highly recommended after Validation approval, so this plan must be reviewable during Task Breakdown approval without requiring live execution yet.

Start from `openspec/schemas/nitro-for-agent-flow/templates/evaluation-plan.md` and retain every heading and field label. `evaluation-plan-contract.json` beside that template is the canonical validation contract; do not substitute equivalent wording for its labels.

Required sections:

- `Requirement Coverage`: map user-visible requirements and acceptance criteria to evaluation checks.
- `Golden Test Cases`: for each 1-3 representative cases by default, provide a stable case id, redacted input fixture/payload reference, runtime injection method, expected assertions, rubric threshold, and live model/tool expectation.
- `Rubric Checks`: define criterion ids, pass/fail assertions or scoring thresholds, and redacted evidence to capture.
- `Runtime Checks`: name the approved runtime surface, command/request procedure, config paths, auth/session needs, required non-secret override variable names, and secret reference names. Require `mock_or_stub: false` for real-world Evaluation.
- `File/Artifact Checks`: list check ids, files/configs/logs/outputs, and expected conditions.

Do not place credentials, tokens, authorization headers, or raw sensitive payloads/responses in `evaluation_plan.md`. Plan only environment-variable or secret-manager reference names. If a runtime value must be persisted in product configuration, plan the required Build task and Validation rerun; Evaluation-only values must be supplied as ephemeral overrides.

## task_graph.json Rules

- Generate it from `task_contracts/*.json` with `.agents/skills/nitro-for-agent-workflow/scripts/generate-task-graph.py <change-id>`.
- Include only `task_id`, `title`, `dependencies`, `expected_artifacts`, and `evaluation_checks`.
- Do not create a Build capability registry or execute Build during Task Breakdown.

## Hard Rules

- Do not write approvals.
- Do not start Build.
- Do not edit build or validation artifacts.
- Return a concise summary and the next parent action.
