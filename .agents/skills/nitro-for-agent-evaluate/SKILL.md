---
name: nitro-for-agent-evaluate
description: Nitro for Agent Evaluation helper. Use after Validation approval to run approved quality evaluation with golden cases, rubric checks, runtime checks, and file/artifact checks.
---

# Nitro for Agent Evaluation Skill

Run only the optional Evaluation phase for one change directory.

Evaluation is a quality gate, not the deterministic Validation gate. It checks whether the built result meets user expectations using real or realistic payloads, rubric criteria, runtime behavior, and required files/artifacts.

## Inputs

Read:

- `proposal.md`
- `specs/nitro-for-agent-flows/spec.md`
- `design.md`
- `evaluation_plan.md`
- `validation/revision_plan.json`
- `approvals/validation.md`
- `validation/evaluation_result.json` if Evaluation already ran or was blocked

Before running Evaluation, verify normal Validation passed and `approvals/validation.md` exists. Do not run Evaluation if `validation/revision_plan.json` is missing, has revisions required, or does not show `VALIDATION_PASSED`.

## Evaluation Scope

Follow `evaluation_plan.md`. It must cover:

- Requirement Coverage
- Golden Test Cases
- Rubric Checks
- Runtime Checks
- File/Artifact Checks

Keep Evaluation lightweight by default. Run 1-3 golden examples unless the approved Evaluation plan requires more.

## Readiness

First run an Evaluation readiness pass. Discover the approved runtime command, YAML config paths, golden test cases, rubric expectations, and file/artifact checks.

Use `evaluation_plan.md`, the PRD/proposal, design, and actual repo-root implementation/config files to discover how to run the built app. Do not use `tasks.md`, `task_contracts/*.json`, `coverage_report.md`, `build/progress_log.md`, or `build/artifacts/` as Evaluation inputs or evidence. Those belong to Validation.

Use the `toolkitdocs` MCP server as the first-class current IAT reference, and IAT skills as applied guidance, when determining config loading, runtime or service startup, auth/session behavior, SDK invocation, MCP/tool calls, or live model paths. If `toolkitdocs` is unavailable and current IAT runtime behavior cannot be verified, block with the exact missing documentation-dependent decision instead of guessing.

Inspect YAML config for missing or placeholder runtime values before execution. Treat empty values, `null`, `TODO`, `TBD`, `<...>`, `your-*`, `replace-me`, dummy endpoints, and similar placeholder values as missing runtime input. Common fields include model ids, inference endpoints, auth/profile/compartment settings, tool endpoints, MCP URLs, and service or pipeline settings required by the approved runtime surface.

If required values, realistic examples, or expected rubric criteria are missing, write the blocked result and return control to the parent with an exact list of needed values and why each is needed. Do not invent credentials, endpoints, model ids, business inputs, expected outputs, or rubric criteria.

After the user provides values, rerun the readiness pass using the approved runtime configuration. The parent may pass non-secret values as an explicit, evaluation-only environment override map and may identify credentials only by pre-existing environment-variable or secret-manager reference. Never persist override values or secret values. If a value must be committed to project configuration to make the product work, route it to Build and repeat normal Validation; Evaluation does not modify project configuration or implementation files.

## Execution

When config is ready, use project-specific commands from `evaluation_plan.md` or the actual project runtime/config files to exercise the approved runtime surface with approved golden examples. If the command, config path, payload shape, credentials, endpoints, or expected behavior cannot be determined from Evaluation inputs and the built project, return control to the parent with the exact missing information.

For a Poetry project, run the approved runtime command through `poetry run`. Codex's own Python is not project-runtime evidence for IAT dependencies.

Verify:

- the complete request-to-response path is exercised: entrypoint -> config/auth/session -> agent/service/SDK pipeline -> model/tool/MCP path when applicable -> caller response
- config loads from the approved path
- auth/session is usable when needed
- the service, CLI, SDK pipeline, or UI accepts each request
- responses come from the configured runtime path
- outputs satisfy the approved rubric
- required files/artifacts exist and match the plan
- each result includes the case id, redacted input reference, assertion evidence, rubric result, and redacted runtime/trace evidence
- the result attests whether a mock or stub was used; real-world Evaluation must record `mock_or_stub: false`

## Outputs

Write:

- `validation/evaluation_report.md`
- `validation/evaluation_result.json`

Allowed statuses for `validation/evaluation_result.json`:

- `passed`
- `skipped`
- `blocked_config_input`
- `blocked_auth`
- `blocked_config`
- `blocked_runtime`
- `failed`

For `passed`, record a machine-readable result with `end_to_end_request_response_verified: true`, in addition to non-empty `golden_cases_executed` and `rubric_results`, `config_ready: true`, `runtime_path_verified: true`, `mock_or_stub: false`, `response_nonempty: true`, and `error_detected: false`. Each rubric result must include `case_id`, `status`, `input_ref`, `assertions`, `response_evidence`, and `rubric_summary`. Evidence must be redacted. `runtime_path_verified` alone does not prove end-to-end execution: config loading, a direct function call, or a mocked response is insufficient.

## Hard Rules

- Do not read task contracts or build artifacts as Evaluation context.
- Do not modify proposal, spec, design, tasks, task contracts, build artifacts, normal Validation artifacts, or approvals.
- Do not write `validation/validation_report.md`, `validation/validation_findings.json`, `validation/revision_plan.json`, `validation/revision_requests.md`, or `validation/live_llm_proof.json`.
- Never write credentials, tokens, authorization headers, or raw sensitive payloads/responses to Evaluation artifacts. Record only redacted evidence and secret-reference names.
- Do not ask the user directly. The parent handles approval, missing input collection, and routing.
- Return a concise summary and the next parent action.
