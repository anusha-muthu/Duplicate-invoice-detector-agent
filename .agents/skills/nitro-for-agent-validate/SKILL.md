---
name: nitro-for-agent-validate
description: Nitro for Agent Validation helper. Use after Build to run checks, write findings, and route revisions or request validation approval.
---

# Nitro for Agent Validation Skill

Run only the Validation phase for one change directory.

## Inputs

Read:

- `proposal.md`
- `specs/nitro-for-agent-flows/spec.md`
- `design.md`
- `tasks.md`
- `task_graph.json`
- `task_contracts/*.json`
- `coverage_report.md`
- `build/progress_log.md`
- `build/build_result.json`
- build artifact evidence referenced by `build/progress_log.md`
- `build/blockers.md` if present
- `validation/live_llm_proof.json` if live LLM proof is required or already present

Do not pass validation when active build blockers remain.

## IAT Source Of Truth

Use the `toolkitdocs` MCP server as the first-class source for current IAT docs, versions, patterns, features, and bugfixes. Use installed IAT/ORCA skills as applied guidance to validate IAT Agent SDK correctness. Check configuration validity, graph topology, graph state, conditional routing, memory/checkpointing behavior, tool/MCP wiring, and validation evidence when applicable.

Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, use `toolkitdocs` to search the current documentation applicable to the project’s IAT version, including its **Known Issues** section, before selecting a fix.

If IAT skills or `toolkitdocs` are unavailable, report that limitation in `validation/validation_report.md` and route revisions when SDK correctness cannot be verified.

When `design.md` contains preliminary Agent SDK configuration or mermaid graph planning artifacts, treat the approved graph shape as the graph contract for Build. Validation must verify that the final implementation follows the approved graph. Material graph deviations such as added or removed nodes, changed routing, changed graph labels that affect wiring, changed agent/tool topology, or new orchestration require revision routing to Design or Tasks unless the approved artifacts already captured the change.

## Validation Evidence

Validation is the deterministic correctness gate. It must distinguish static artifact proof, mocked/unit proof, runtime-path proof, and live LLM proof when explicitly required. It must not score subjective output quality except to reject obvious hardcoded, canned, stubbed, or fake behavior that violates approved requirements.

- Static artifact proof confirms proposal, spec, design, tasks, task contracts, coverage, build progress, blockers, and build evidence are present and internally consistent.
- SDK/config proof uses current IAT/ORCA skills and `toolkitdocs` to verify the approved Agent SDK configuration shape, labels, routing, tools/MCPs, memory, and checkpointing behavior.
- Runtime-path proof verifies that the implementation invokes the approved Agent SDK, service, or LLM path and handles output from that path; mocked SDK or LLM boundaries are acceptable only when the delegation is still proven.
- Live LLM proof is required only when approved artifacts explicitly require live model validation. A supplied LLM config is configuration input, not approval to call the model.

Hardcoded final answers, canned classifications, stubbed agent output, or mock-only responses do not satisfy runtime or live LLM proof unless the approved artifacts explicitly define mock/demo behavior.

When `design.md` or `coverage_report.md` contains `Live LLM proof: required`, Validation must use project-specific validation commands or build evidence for the approved runtime surface. If live evidence is recorded in `validation/live_llm_proof.json`, it must show successful non-mock runtime evidence; auth failures should be recorded as `status: "blocked_auth"` and routed as revisions instead of passing validation.

For a Poetry project, run validation commands that import project or IAT packages through `poetry run`. Codex's own Python is not project-runtime evidence.

## Python Simplicity

Validation must include a `Python simplicity` section in `validation/validation_report.md`. Keep this review lightweight and evidence-based. Flag obvious overengineering such as unnecessary classes, factories, registries, duplicated orchestration, custom wrappers around simple SDK/service calls, fake or hardcoded service behavior, broad implementation files beyond task scope, or reimplemented SDK behavior. Route simplicity findings to Build unless the complexity was explicitly approved in Design or Tasks.

## Outputs

Write:

- `validation/validation_report.md`
- `validation/validation_findings.json`
- `validation/revision_plan.json`
- `validation/revision_requests.md`
- `validation/live_llm_proof.json` when live LLM proof is required or evaluated

## Decision Rules

Use this shape when validation passes:

```json
{
  "status": "VALIDATION_PASSED",
  "route_to": null,
  "reason": "Build evidence satisfies the proposal, spec, design, and task contracts.",
  "finding_ids": [],
  "required_updates": []
}
```

Use this shape when revisions are required:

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

Allowed `route_to` values are `interview`, `proposal`, `specs`, `design`, `tasks`, and `build`.

## Hard Rules

- Do not modify proposal, spec, design, task, or build artifacts.
- Do not write approval files.
- Do not write Evaluation artifacts.
- Return a concise summary and the next parent action.
