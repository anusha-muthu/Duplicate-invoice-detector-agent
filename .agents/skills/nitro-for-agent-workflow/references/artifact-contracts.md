# Artifact Contracts

Workflow artifact paths are relative to `openspec/changes/<change-id>/`. Product implementation outputs in task contracts are relative to the project root and must stay outside `openspec/`.

## .openspec.yaml

Declares the schema and metadata for the change.

Required fields:

- `schema`
- `change`
- `created_at`

## proposal.md

Human-readable proposal and PRD.

Required sections:

- Why
- What Changes
- Impact
- Summary
- Problem Statement
- Target Users
- Goals
- Non-Goals
- Functional Requirements
- Non-Functional Requirements
- Inputs And Outputs
- Constraints
- Success Metrics
- Acceptance Criteria

## specs/nitro-for-agent-flows/spec.md

OpenSpec-compatible delta spec.

Required structure:

```md
## ADDED Requirements

### Requirement: <Name>

<Description>

#### Scenario: <Name>

- WHEN <condition>
- THEN <expected behavior>
```

## design.md

Human-readable design.

Required sections:

- Overview
- Requirements Mapping
- Architecture
- Graph Quality
- Preliminary Agent SDK Configuration
- Graph Mermaid Diagram
- Data And State
- Tooling And Integrations
- Error Handling
- Validation Strategy
- Risks And Tradeoffs
- Open Questions

The preliminary configuration must be embedded in `design.md` as fenced YAML and should use current IAT Agent SDK `ConfigCrate` fields. The graph diagram must be embedded as fenced `mermaid` markdown derived from the preliminary graph topology. Mermaid diagrams must use safe synthetic node ids instead of raw SDK labels, preserving SDK labels as display text so labels such as `end` cannot be parsed as Mermaid syntax. Build must validate SDK syntax and configuration details while preserving the approved graph shape unless a revision is approved.

Designs should prefer the simplest graph topology that satisfies the approved requirements. `Graph Quality` must state that the graph is intentionally simple or justify routers, multiple agents, custom lambdas, conditional routers, fan-out/fan-in, subgraphs, HITL gates, retries, memory/checkpointing, or separate policy boundaries.

The approved preliminary configuration and graph diagram are the graph contract for Build. Build may refine SDK syntax and non-material configuration details, but material graph changes such as added or removed nodes, changed routing, changed agent/tool topology, or new orchestration require Design or Task Breakdown revision.

For new IAT projects, designs should prefer the standard initialized layout: `app_agents/` for Agent SDK code, `services/` for Service SDK code, and `resources/` for declarative service and agent config entrypoints. Use `resources/agent-config.yaml` as the default Agent SDK config path unless an existing project layout or approved requirement says otherwise.

## tasks.md

Human-readable implementation checklist.

Task lines must use stable task ids:

```md
- [ ] task_001: Implement first unit of work.
- [x] task_002: Complete second unit of work.
```

## task_contracts/*.json

Machine-readable executable task contracts. Each contract must have a `task_id` matching a task id in `tasks.md`.

`outputs` are repo-root-relative product implementation paths. They must not be absolute and must not begin with `openspec/`, `openspec/changes/`, or `build/artifacts/`. `build/artifacts/` is reserved for evidence, reports, logs, and temporary validation attachments.

Required fields:

- `task_id`
- `title`
- `objective`
- `inputs`
- `outputs`
- `dependencies`
- `source_refs`
- `iat_skills`
- `acceptance_checks`
- `validation_commands`

Example:

```json
{
  "task_id": "task_001",
  "title": "Implement IAT agent configuration",
  "objective": "Create the Agent SDK configuration and tool wiring for the requested agent.",
  "inputs": ["proposal.md", "design.md", "specs/nitro-for-agent-flows/spec.md"],
  "outputs": ["resources/agent-config.yaml"],
  "dependencies": [],
  "source_refs": ["proposal.md#Functional Requirements", "design.md#Architecture"],
  "iat_skills": ["iat-agent-sdk-config-authoring", "iat-agent-sdk-config-debug-and-review"],
  "acceptance_checks": ["Config loads successfully", "All graph labels resolve"],
  "validation_commands": []
}
```

## task_graph.json

Generated from `tasks.md` and `task_contracts/*.json`. Each graph task must match its contract's `task_id`, title, dependencies, outputs, and acceptance checks.

## coverage_report.md

Maps proposal, spec, and design requirements to task ids. It must call out gaps before Task Breakdown approval.

When live LLM behavior is in scope, include exactly one marker line:

- `Live LLM proof: required`
- `Live LLM proof: not required`

Use `required` only when approved artifacts explicitly require live model validation and the task contracts include acceptance checks or `validation_commands` for the approved runtime surface. A supplied config alone is not approval to call the model.

## evaluation_plan.md

Evaluation planning artifact produced during Task Breakdown. It is required before Task Breakdown approval so the user can review quality expectations before Build, but Evaluation execution remains optional after Validation approval.

Copy `openspec/schemas/nitro-for-agent-flow/templates/evaluation-plan.md` and preserve every heading and field label. The adjacent `evaluation-plan-contract.json` is the canonical source used by validation.

When runtime/config/auth/service/tool/MCP/live-path behavior is in scope, ground Runtime Checks and File/Artifact Checks in current toolkitdocs guidance.

Required sections:

- Requirement Coverage
- Golden Test Cases
- Rubric Checks
- Runtime Checks
- File/Artifact Checks

Keep Evaluation lightweight by default. Prefer 1-3 golden test cases unless the proposal/PRD, specs, or design require broader coverage. Each case must have a stable id, redacted input fixture/payload reference, injection method, expected assertions, rubric threshold, and live model/tool expectation. Do not invent credentials, private endpoints, model ids, business examples, or expected outputs when the approved artifacts do not provide enough information; record missing values or examples for collection during Evaluation.

Runtime Checks must identify the runtime surface, command/request procedure, approved config paths, required non-secret override environment-variable names, and secret references by name only. Evaluation may receive non-secret values as ephemeral parent-provided environment overrides; it must never persist override or secret values. A product configuration change belongs to Build and requires normal Validation again.

## approvals/*.md

Approvals are written only after explicit user approval.

Required format:

```md
# Approval: <Phase>

Approved by: <user or requester>
Approved at: <ISO8601 timestamp>
Scope: <what was approved>
Notes: <optional notes>
```

## build/progress_log.md

Records build activity, completed tasks, validation commands, and evidence.

Required behavior:

- Create or update this file before implementation starts.
- Append an entry immediately after each completed task.
- Each task entry should include task id, files changed, acceptance checks, validation commands, result, and notes.
- This file is the evidence source for Build and Validation.

Suggested task entry:

```md
### task_001: Implement IAT agent configuration

Status: completed
Files changed:
- path/to/file.yaml
Acceptance checks:
- Config loads successfully: passed
Validation commands:
- `pytest tests/test_config.py`: passed
Notes: <optional>
```

## build/blockers.md

Records active blockers. Use `Active blockers: none` when there are no active blockers.

## build/build_result.json

Records structured evidence for each completed, failed, or blocked task. A completed task needs a matching checked task in `tasks.md`, a progress-log entry, and non-empty `evidence_artifacts` that reference existing files under the project root.

## validation/validation_report.md

Human-readable validation report.

Required sections:

- Artifact consistency
- Approved graph adherence
- SDK/config evidence
- Runtime evidence
- Python simplicity
- Live LLM proof when required
- Decision

Validation is the deterministic correctness gate. `Approved graph adherence` must compare the final implementation to the graph approved in `design.md`. `Python simplicity` must flag unnecessary abstractions, duplicated orchestration, custom wrappers around simple SDK/service calls, fake or hardcoded service behavior, implementation beyond task scope, or reimplemented SDK behavior unless explicitly approved. Subjective output quality belongs in optional Evaluation, not normal Validation, except for obvious hardcoded, canned, stubbed, or fake behavior that violates approved requirements.

## validation/validation_findings.json

Machine-readable findings.

Required shape:

```json
{
  "findings": [
    {
      "id": "finding_001",
      "severity": "medium",
      "phase": "build",
      "summary": "Short finding summary.",
      "required_action": "Describe the required correction.",
      "related_task_ids": ["task_001"],
      "artifact_refs": ["build/progress_log.md"]
    }
  ]
}
```

## validation/revision_plan.json

Machine-readable revision routing.

Passing shape:

```json
{
  "status": "VALIDATION_PASSED",
  "route_to": null,
  "reason": "Build evidence satisfies the proposal, spec, design, and task contracts.",
  "finding_ids": [],
  "required_updates": []
}
```

Required shape:

```json
{
  "status": "REVISIONS_REQUIRED",
  "route_to": "design",
  "reason": "Design omits required persistence behavior.",
  "finding_ids": ["finding_001"],
  "required_updates": [
    {
      "artifact": "design.md",
      "change": "Add memory and validation criteria."
    }
  ]
}
```

Allowed `route_to` values when revisions are required:

- `interview`
- `proposal`
- `specs`
- `design`
- `tasks`
- `build`

## validation/live_llm_proof.json

Required when `design.md` or `coverage_report.md` says
`Live LLM proof: required`, and optional otherwise.

Suggested passing shape:

```json
{
  "status": "passed",
  "runtime_surface": "service route, CLI, SDK pipeline, or UI path exercised",
  "config_refs": ["resources/agent-config.yaml"],
  "model_id": "configured model label or id",
  "auth_status": "available",
  "mock_or_stub": false,
  "runtime_path_verified": true,
  "end_to_end_request_response_verified": true,
  "response_nonempty": true,
  "error_detected": false,
  "evidence": "Brief command/request and response summary."
}
```

Use `status: "blocked_auth"` when auth is missing, expired, or unauthorized; Validation must route revisions instead of passing in that state. This file records evidence for the approved runtime surface and should not encode SDK implementation details that belong in current IAT docs or skills.

## validation/evaluation_result.json

Optional post-Validation Evaluation result. Write this only when the user approves Evaluation after normal Validation passes and Validation is approved, or when the user explicitly declines and the parent workflow records a skip without delegating to the evaluator.

Suggested shape:

```json
{
  "status": "passed",
  "runtime_surface": "service route, CLI, SDK pipeline, or UI path exercised",
  "config_refs": ["resources/agent-config.yaml"],
  "config_ready": true,
  "missing_config_values": [],
  "placeholder_values_detected": [],
  "user_inputs_collected": true,
  "runtime_override_names": ["IAT_MODEL_ID"],
  "secret_reference_names": ["OCI_API_KEY"],
  "auth_status": "available",
  "golden_cases_executed": ["Brief description of representative request"],
  "rubric_results": [
    {
      "case_id": "golden_001",
      "status": "passed",
      "input_ref": "fixtures/golden_001.json (redacted)",
      "assertions": ["Required field is present"],
      "response_evidence": "Redacted response field or trace id",
      "rubric_summary": "Short quality judgment against the approved rubric"
    }
  ],
  "artifact_checks": [],
  "runtime_path_verified": true,
  "mock_or_stub": false,
  "response_nonempty": true,
  "error_detected": false,
  "evidence": "Brief command/request and response summary."
}
```

Allowed statuses include `passed`, `skipped`, `blocked_config_input`, `blocked_auth`, `blocked_config`, `blocked_runtime`, and `failed`. Evaluation is optional unless approved artifacts explicitly require real-world runtime-path proof or output-quality evaluation. A `passed` result requires `end_to_end_request_response_verified: true`, non-empty golden cases and rubric results, `config_ready: true`, `runtime_path_verified: true`, `mock_or_stub: false`, `response_nonempty: true`, and `error_detected: false`; each rubric result requires `case_id`, `status`, `input_ref`, `assertions`, `response_evidence`, and `rubric_summary`.

Evaluation artifacts are valid only after `validation/revision_plan.json` records `VALIDATION_PASSED` and `approvals/validation.md` exists. A blocked or failed Evaluation does not invalidate normal Validation, but the parent must obtain explicit user direction to rerun, decline the remaining Evaluation, revise the owning phase, or accept the recorded limitation before archive.

Before execution, Evaluation must inspect approved YAML config paths for missing or placeholder values such as model ids, inference endpoints, auth/profile/compartment values, tool endpoints, MCP URLs, empty strings, `null`, `TODO`, `TBD`, `<...>`, `your-*`, `replace-me`, or dummy endpoints. If values, representative examples, or rubric criteria are missing, write `status: "blocked_config_input"` with `missing_config_values` and `placeholder_values_detected`, then return control so the parent can ask the user. The parent may provide non-secret values as ephemeral environment overrides and secret references by name only; never store secret values or raw sensitive evidence in this result or report.

## validation/evaluation_report.md

Human-readable report for optional Evaluation. It should summarize the user's decision, config readiness, missing or placeholder values, user-provided runtime values or env/session references, golden examples selected, command or request executed, config path, auth/session result, rubric results, file/artifact checks, response evidence, and any blocked or failed condition.

## validation/revision_requests.md

Human-readable required fixes and routing rationale.
