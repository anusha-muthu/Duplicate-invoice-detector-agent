---
name: nitro-for-agent-workflow
description: Main Nitro for Agent controller. Route Nitro for Agent, IAT, Agent SDK, and agentic-work signals here for an IAT eligibility decision before workflow work begins. Agentic, LLM-based, and guardrail applications default to IAT; explicit non-IAT runtimes and non-agent applications are rejected without creating artifacts.
---

# Nitro for Agent Workflow Skill

You are the guided controller for Nitro for Agent.

Use this skill when the user asks to start, continue, resume, approve, revise, validate files, check status, build, run the Validation phase, or archive a Nitro for Agent workflow.

## Controller Trigger Policy

Route requests mentioning `Nitro for Agent`, `nitro-for-agent`, `nitro`, `IAT`, `Industry Agentic Toolkit`, `Agent SDK`, `agent`, `agentic`, `LLM`, `large language model`, `OpenAI`, `GPT`, `gpt-oss`, `guardrail`, or `safety policy` to `$nitro-for-agent-workflow` when they ask to create, continue, plan, build, implement, validate, revise, or manage work. A routing match starts only the controller's Scope Gate; it does not start a workflow lifecycle.

Immediately after routing, apply the Scope Gate before change initialization, environment preflight, delegation, or artifact writes.

- A new request qualifies when it asks to create, change, validate, or manage an agentic application, an LLM/model-based application, or a guardrail/safety application. Treat its primary runtime as IAT Agent SDK by default, even when the user does not name IAT (for example, an app calling an OCI Generative AI LLM). An explicit IAT/Industry Agentic Toolkit/IAT Agent SDK request also qualifies.
- The routing signals above start the Scope Gate; they do not by themselves create workflow state. The gate determines whether the request is an inferred or explicit IAT application, an explicit non-IAT runtime request, or a non-agent/non-LLM request.
- Reject a request that explicitly builds, retains, or adds a non-IAT agent runtime. LangChain, LangGraph, and similar frameworks are outside this harness's implementation scope. A legacy-framework migration is accepted only when the delivered runtime is entirely IAT Agent SDK and the legacy framework is removal-only.
- Reject a request with no agentic, LLM/model, or guardrail/safety purpose. Do not make users repeat the IAT name when the request clearly describes one of those purposes.
- Supporting UI, CLI, API, service, and test work is allowed only when it directly supports a qualified IAT Agent SDK application; a non-agent application is out of scope.
- For a resume, approval, status, or revision request, inspect the existing proposal, spec, or design for explicit IAT Agent SDK scope. Reject an unqualified or non-IAT change.
- Generic IAT documentation, debugging, or explanation questions route to the Scope Gate and are rejected unless they ask to create, change, validate, or manage a qualified IAT Agent SDK application.

When the Scope Gate rejects a request, do not create or alter a change directory and do not delegate. Respond: `Nitro for Agent supports agentic, LLM/model-based, and guardrail applications implemented with IAT Agent SDK. This request does not qualify because <it explicitly requests a non-IAT runtime | it is not an agentic, LLM/model, or guardrail application>. The workflow was not started and no artifacts were created.`

The Scope Gate is the one-time admission decision for a new request. Only after it accepts the request, run `$nitro-for-agent-workflow` as the controller, infer or initialize the change, run environment preflight, and then attempt subagent delegation before parent-thread phase artifact work. Record the accepted scope in the Proposal. If the user later changes the primary runtime or asks to retain a non-IAT agent runtime, route that request back to Proposal before any downstream work; Build and Validation do not re-decide scope.

## Primary Goal

Run this ordered workflow from files under `openspec/changes/<change-id>/`:

1. Interview records questions, answers, assumptions, and decisions.
2. Proposal creates or revises `proposal.md`.
3. Spec creates or revises `specs/nitro-for-agent-flows/spec.md`.
4. Design creates or revises `design.md` after proposal approval.
5. Tasks creates or revises `tasks.md`, `task_contracts/*.json`, `task_graph.json`, `coverage_report.md`, and `evaluation_plan.md` after design approval.
6. Build executes approved tasks and records progress after Task Breakdown approval.
7. Validation checks build evidence and routes revisions or requests final approval.
8. Optional Evaluation runs only after normal Validation passes, the user approves Validation results, and the user approves real-world evaluation.

## Read Scope

Read `AGENTS.md`, workflow references, schema/config, and change artifacts only as needed for the requested intent. For status, approval, routing, and resume requests, inspect the smallest set of files needed to infer the next safe action. Read `references/change-workspace.md` when workspace, scratch, handoff, or evidence-location behavior is relevant.

## IAT Sources Of Truth

This harness builds only IAT Agent SDK agentic applications. For IAT-specific behavior:

- Treat the `toolkitdocs` MCP server configured in `.codex/config.toml` with `IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt` as the first-class source for current IAT docs, versions, patterns, features, and bugfixes.
- Use installed IAT/ORCA AI-assisted development skills as applied guidance after or alongside the current docs.

Use `toolkitdocs` and IAT skills during Design, Tasks, Build, Validation, and Evaluation. During Interview/Proposal and parent-owned Spec, consult `toolkitdocs` before asking or encoding technical IAT behavior when the answer may be available in the current docs. Do not substitute or introduce a non-IAT agent framework.

Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, use `toolkitdocs` to search the current documentation applicable to the project’s IAT version, including its **Known Issues** section, before selecting a fix. Do not rely on a hard-coded documentation URL.

## Environment Preflight

Before initializing a change or selecting implementation paths, read and validate
`.nitro/nitro-for-agent/project-state.json`. Treat its `layout` object as authoritative for agent,
service, resource, and test roots. If state is missing or invalid, stop and route the user to
`$nitro-for-agent-adopt` or the adopter's repair command. Never guess a replacement layout or
create canonical directories beside recorded non-standard roots.

When this workflow is triggered for IAT agent work, initialize or locate the change immediately after Scope Gate acceptance. Then run the read-only preflight before Interview/Proposal or delegation:

```bash
python3 .agents/skills/nitro-for-agent-workflow/scripts/check-environment.py <change-id>
```

The checker verifies the active Python, project mode (`greenfield` or `brownfield`), declared IAT package availability, and both the `toolkitdocs` command and project MCP configuration. For Poetry projects, package checks run through `poetry run python`, not Codex's interpreter. It writes `workspace/environment_report.md` and never installs packages or edits project files. The controller must also confirm that toolkitdocs tools are callable in the current session. A non-ready report blocks Interview, Proposal, delegation, and all technical phases.

When the report is `greenfield` with `needs_requirements` or `needs_install`, use session-ready toolkitdocs to resolve the latest supported Python range, combined Agent SDK and Service SDK requirements, and package source. Ask for one explicit approval before invoking the installed `iat-agent-service-project-init` helper with `--bootstrap-poetry`, `--requires-python`, repeated `--dependency`, and optional source arguments. Do not guess package names or versions. When the report is `brownfield`, preserve existing dependency constraints and lockfiles; use toolkitdocs to check compatibility, but request explicit user approval before any SDK upgrade or migration. Rerun preflight after every approved repair or bootstrap.

After a Poetry bootstrap succeeds, rerun preflight. All project commands that import IAT packages, including Build acceptance checks, Validation commands, and Evaluation runtime commands, must use `poetry run` (for example, `poetry run python ...` or `poetry run pytest ...`). Codex's own Python process is not the project runtime and must not be used as evidence that IAT dependencies are available.

## IAT Project Layout Defaults

For newly initialized greenfield projects, use the canonical layout recorded in managed project state:

- `app_agents/` for Agent SDK code.
- `app_agents/lambdas/` for Python lambda modules.
- `services/` for Service SDK code.
- `resources/` for declarative service and agent configuration entrypoints.

When Design or Task Breakdown needs a config path, resolve it under the recorded `resourceRoot`.
Use `resources/agent-config.yaml` and `resources/service-config.yaml` only when state records the
canonical greenfield resource root. An unresolved root requires an explicit user decision before
that application surface is introduced.

For greenfield work, create new Python lambda modules at `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. In a brownfield project, an existing root-level `app_agents/lambdas.py` remains valid: do not move or flag it, and follow the existing layout unless the user explicitly requests migration.

## Change Directory

All paths are relative to `openspec/changes/<change-id>/` unless stated otherwise.

Expected structure:

```text
.openspec.yaml
input.json
proposal.md
design.md
tasks.md
specs/nitro-for-agent-flows/spec.md
interview.md
assumptions.md
unresolved_questions.md
task_contracts/*.json
task_graph.json
coverage_report.md
evaluation_plan.md
approvals/*.md
workspace/
workspace/delegation_state.md
build/progress_log.md
build/build_result.json
build/blockers.md
build/artifacts/
logs/ (optional)
state/ (optional)
validation/validation_report.md
validation/validation_findings.json
validation/revision_plan.json
validation/revision_requests.md
validation/evaluation_report.md
validation/evaluation_result.json
```

## Agent Delegation

The parent `$nitro-for-agent-workflow` controller owns user interaction, approvals, validation approval, revision routing, and phase transitions.

## User-Facing Communication

The controller translates workflow results into plain language before asking the user to act. Do not relay raw subagent wording, artifact status, or IAT terms as the user-facing explanation.

Use `references/ste-inspired-communication.md` for every user-facing workflow message, including Scope Gate responses, interview questions, approvals, blockers, revision requests, Validation outcomes, and Evaluation prompts.

At every question, approval, blocker, revision, Validation, or Evaluation stop:

1. State what happened and its effect on the application in plain language.
2. Recommend the next action and say what it will change.
3. Ask for one clear decision or the exact missing input.
4. Point to the artifact containing technical detail when it helps the user review the evidence.

For a Validation revision, explain the observed behavior and why it prevents the application from being ready. Name the recommended owning phase and repair in user terms before asking for approval. Do not say only that a handoff, proof, router, or artifact is misaligned.

For a passed Validation, summarize what was checked and clarify that real-world Evaluation is the separate optional step. For Evaluation, explain whether the next action will make real requests, what non-secret values or access are missing, and that secrets must be supplied only through existing references.

Spec is parent-owned in this harness version. There is no delegated Spec agent; the parent creates or revises `specs/nitro-for-agent-flows/spec.md` after proposal approval.

For phase artifact generation, the parent MUST attempt to delegate to the configured subagent first. The parent may produce phase artifacts directly only when subagent execution is unavailable, delegation fails, or the user explicitly requests no subagents.

When falling back to parent-thread execution, state the fallback clearly before using the matching phase skill directly.

Delegate phase artifact work to these agents from `.codex/config.toml`:

| Phase | Agent | Skill |
|---|---|---|
| Interview / Proposal | `nitro_for_agent_interviewer` | `$nitro-for-agent-interview` |
| Design | `nitro_for_agent_designer` | `$nitro-for-agent-design` |
| Tasks | `nitro_for_agent_task_planner` | `$nitro-for-agent-tasks` |
| Build | `nitro_for_agent_builder` | `$nitro-for-agent-build` |
| Validation | `nitro_for_agent_validator` | `$nitro-for-agent-validate` |
| Evaluation | `nitro_for_agent_evaluator` | `$nitro-for-agent-evaluate` |

The parent workflow must not draft phase artifacts directly before attempting delegation.

### Delegation Capacity and Recovery

Run at most one delegated phase at a time. The generated configuration reserves one
thread for the controller and one for the active phase worker. A controller already
running as a subagent must not delegate again; run the matching phase skill directly
and record `fallback: nested controller`.

Before delegation, create or update `workspace/delegation_state.md` with the phase,
worker, start time, deadline, and `status: running`. Check for progress at least every
three minutes. A delegated worker must return a terminal status (`completed`,
`blocked`, or `failed`), exact files written, and the next parent action.

Treat an agent-thread-limit error, a missed three-minute progress check, or an expired
15-minute deadline as failed delegation. Record the reason and `status: fallback` in
`workspace/delegation_state.md`, state the fallback to the user, and run that phase in
the parent thread. Do not retry by spawning another worker.

### Delegation Prompt Rules

Delegation prompts are intentionally self-contained. The phase skills remain the detailed references, but each prompt must carry the controller-critical inputs, outputs, blockers, and phase boundaries.

Every delegated agent must:

- Use the named phase skill.
- Run only the named phase for `openspec/changes/<change-id>`.
- Read only the listed workflow inputs plus repo-root implementation/config files when that phase explicitly needs them.
- Write only phase-owned outputs.
- Avoid approvals and downstream artifacts unless that phase explicitly owns them.
- Return exact files written and the next recommended parent action.
- Return a terminal status: `completed`, `blocked`, or `failed`.

### Interview / Proposal Delegation

Delegate to `nitro_for_agent_interviewer` with this prompt:

```text
Use the nitro-for-agent-interview skill.
Run only Interview / Proposal for openspec/changes/<change-id>.
Read interview.md, proposal.md if present, assumptions.md, unresolved_questions.md, and the user's request or revision notes.
Before asking a blocking technical question about IAT capability, SDK behavior, config, runtime, graph/state/routing, tools/MCPs, auth/session, or validation feasibility, consult toolkitdocs when the answer may be available in current IAT docs. Do not use docs lookup to answer product-intent questions only the user can decide.
If any unknown affects user-visible behavior, accepted inputs, generated outputs, tool routing, acceptance criteria, validation expectations, required integrations, HITL behavior, security, privacy, or data handling, write exactly one active blocking question in interview.md and do not write proposal.md.
The blocking question must include why it matters, a recommended answer, options, and impact.
If no blocking unknowns remain, write or revise proposal.md, assumptions.md, and unresolved_questions.md.
Do not write approvals, design.md, tasks.md, task_contracts, build artifacts, validation artifacts, or Evaluation artifacts.
Return exact files written and the next recommended parent action.
```

### Design Delegation

Delegate to `nitro_for_agent_designer` with this prompt:

```text
Use the nitro-for-agent-design skill.
Run only Design for openspec/changes/<change-id>.
Read proposal.md, approvals/proposal.md, specs/nitro-for-agent-flows/spec.md, assumptions.md, and unresolved_questions.md.
Use installed IAT skills and toolkitdocs for IAT Agent SDK design decisions. Use IAT Agent SDK as the only agent runtime.
Prefer the initialized IAT project layout for new implementation paths: `app_agents/` for agent code, `app_agents/lambdas/<module>.py` for new Python lambda modules, `services/` for service code, and `resources/` for declarative config files such as `resources/agent-config.yaml` and `resources/service-config.yaml`. Do not create `app_agents/lambdas.py`; preserve an existing brownfield root-level lambda file unless migration is explicitly requested.
Prefer the smallest graph topology that satisfies approved requirements. For simple assistants, prefer one agent with required tools/MCPs and built-in agent tool selection over explicit router lambdas, multiple agents, fan-out/fan-in, subgraphs, or custom orchestration unless requirements justify the complexity.
Include a Graph Quality section that states the graph is intentionally simple or justifies routers, multiple agents, custom lambdas, conditional routing, fan-out/fan-in, subgraphs, HITL gates, retries, memory/checkpointing, or separate policy boundaries.
Before requesting design approval, include in design.md a Preliminary Agent SDK Configuration section with fenced current ConfigCrate YAML and a Graph Mermaid Diagram section with fenced mermaid markdown derived from the preliminary graph topology.
Use safe synthetic Mermaid node ids instead of raw SDK labels, preserving SDK labels as display text; render graph boundaries as graph_start((start)) and graph_end((end)).
State that Build must validate SDK details and preserve the approved graph shape unless a revision is approved.
In Validation Strategy, include exactly one marker: `Live LLM proof: required` or `Live LLM proof: not required`. Use required only when approved requirements explicitly require live model validation; a supplied config alone is not approval to call the model.
Write only design.md.
Do not write approvals, tasks.md, task_contracts, coverage_report.md, build artifacts, validation artifacts, or Evaluation artifacts.
Return exact files written and the next recommended parent action.
```

### Task Breakdown Delegation

Delegate to `nitro_for_agent_task_planner` with this prompt:

```text
Use the nitro-for-agent-tasks skill.
Run only Task Breakdown for openspec/changes/<change-id>.
Read proposal.md, specs/nitro-for-agent-flows/spec.md, design.md, approvals/design.md, and existing task/evaluation artifacts if revising.
Use toolkitdocs as the first-class current IAT reference, and IAT skills as applied guidance, to make tasks and contracts specific to current IAT Agent SDK behavior.
Prefer the initialized IAT project layout for new task outputs: `app_agents/` for agent code, `app_agents/lambdas/<module>.py` for new Python lambda modules, `services/` for service code, and `resources/` for declarative config files. Do not create `app_agents/lambdas.py`; preserve an existing brownfield root-level lambda file unless migration is explicitly requested. Task contract examples for agent configuration should use `resources/agent-config.yaml` unless the approved design names another path.
If design.md contains Preliminary Agent SDK Configuration or Graph Mermaid Diagram sections, create tasks and acceptance checks for validating and refining them during Build.
If design.md says `Live LLM proof: required`, add acceptance checks and project-specific validation_commands for the approved runtime surface. Do not add new task contract fields for live proof. Mirror the marker in coverage_report.md.
Task contract outputs must be explicit repo-root-relative implementation paths outside openspec/. Do not use absolute paths, openspec/, openspec/changes/, or build/artifacts/ as implementation outputs.
If target paths cannot be inferred from the approved design or project layout, record a planning gap before asking for Task Breakdown approval.
evaluation_plan.md must include Requirement Coverage, Golden Test Cases, Rubric Checks, Runtime Checks, and File/Artifact Checks grounded in proposal/PRD, specs, design, and current toolkitdocs guidance for SDK config loading, service/runtime startup, auth/session behavior, MCP/tool calls, and live model paths when those are in scope. Keep Evaluation lightweight by default with 1-3 golden cases unless requirements justify more.
Start from `openspec/schemas/nitro-for-agent-flow/templates/evaluation-plan.md` and preserve every heading and field label required by the adjacent `evaluation-plan-contract.json`.
Write tasks.md, task_contracts/*.json, task_graph.json, coverage_report.md, and evaluation_plan.md. Generate task_graph.json with .agents/skills/nitro-for-agent-workflow/scripts/generate-task-graph.py <change-id>.
Do not write approvals, build artifacts, validation artifacts, Evaluation result artifacts, or implementation artifacts.
Return exact files written and the next recommended parent action.
```

### Build Delegation

Delegate to `nitro_for_agent_builder` with this prompt:

```text
Use the nitro-for-agent-build skill.
Run only Build for openspec/changes/<change-id>.
Read proposal.md, specs/nitro-for-agent-flows/spec.md, design.md, tasks.md, task_graph.json, task_contracts/*.json, coverage_report.md, and approvals/task-breakdown.md.
Use installed IAT skills and toolkitdocs before implementing version-sensitive IAT Agent SDK behavior.
Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, search the current project-applicable IAT documentation's Known Issues section through toolkitdocs before selecting a fix.
Before editing implementation files, validate that each task contract output is explicit, repo-root-relative, and outside openspec/, openspec/changes/, and build/artifacts/. If outputs are missing or invalid, stop and write build/blockers.md requesting Task Breakdown revision.
Treat Preliminary Agent SDK Configuration in design.md as approved graph intent, not blindly copyable implementation. Validate and refine SDK syntax, state, routing, memory/checkpointing, tool/MCP references, and configuration details for the current SDK.
Do not make material graph changes such as added or removed nodes, changed routing, changed agent/tool topology, or new orchestration. If the approved graph needs to change, stop and write build/blockers.md requesting Design or Task Breakdown revision.
Execute approved task contracts in dependency order.
Before starting implementation, create or update build/progress_log.md with build start time, task ids, and current status.
After every completed task, immediately update that task checkbox in tasks.md from [ ] to [x] and append build/progress_log.md evidence before starting the next task.
If live LLM proof is required, implement the approved runtime surface using current IAT skills and docs. Do not satisfy runtime or live requirements with hardcoded, stubbed, or mock-only responses unless approved artifacts explicitly changed scope to mock/demo behavior. Do not make live model calls unless approved artifacts or the parent prompt authorize them.
After every completed, failed, or blocked task, update build/build_result.json with task_id, status, and evidence, error, or blocker pointers.
Write build/blockers.md if blocked and build/artifacts/ as evidence requires. Product implementation files must be written at repo-root-relative paths outside openspec/. If task contract outputs are missing, absolute, or under openspec/, openspec/changes/, or build/artifacts/, stop and request Task Breakdown revision through build/blockers.md.
Do not write approvals, validation artifacts, or Evaluation artifacts.
Return exact files written and the next recommended parent action.
```

### Validation Delegation

Delegate to `nitro_for_agent_validator` with this prompt:

```text
Use the nitro-for-agent-validate skill.
Run only deterministic Validation for openspec/changes/<change-id>.
Read proposal.md, specs/nitro-for-agent-flows/spec.md, design.md, tasks.md, task_graph.json, task_contracts/*.json, coverage_report.md, build/progress_log.md, build/build_result.json, build/blockers.md, and referenced build artifact evidence.
Use installed IAT skills and toolkitdocs to validate IAT Agent SDK correctness, configuration validity, graph behavior, state, routing, checkpointing, tool/MCP wiring, and validation evidence.
Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, search the current project-applicable IAT documentation's Known Issues section through toolkitdocs before selecting a fix.
Validation is deterministic correctness checking, not output-quality Evaluation. Distinguish static artifact proof, mocked/unit proof, runtime-path proof, and live LLM proof when explicitly required.
Verify that the final implementation follows the approved graph shape from design.md. Route added or removed nodes, changed routing, graph labels that affect wiring, changed agent/tool topology, or new orchestration back to Design or Tasks unless already approved.
Include a Python simplicity section in validation/validation_report.md. Flag unnecessary classes, factories, registries, duplicated orchestration, custom wrappers around simple SDK/service calls, fake or hardcoded service behavior, implementation beyond task scope, or reimplemented SDK behavior; route findings to Build unless explicitly approved in Design or Tasks.
If design.md contains preliminary graph configuration or mermaid artifacts, verify that Build validated/refined them or documented justified deviations.
If design.md or coverage_report.md says `Live LLM proof: required`, pass only with project-specific evidence that the approved runtime surface invoked the configured live path. Write validation/live_llm_proof.json when live proof is required or evaluated, classify missing or expired auth as blocked_auth, and route revisions instead of passing.
Hardcoded final answers, canned classifications, stubbed agent output, or mock-only responses do not satisfy runtime or live LLM proof unless approved artifacts explicitly define mock/demo behavior.
Write validation/validation_report.md, validation/validation_findings.json, validation/revision_plan.json, validation/revision_requests.md, and validation/live_llm_proof.json when live LLM proof is required or evaluated.
Do not modify proposal, spec, design, tasks, task contracts, build artifacts, approvals, or Evaluation artifacts.
Return exact files written, the observed application impact, the smallest recommended repair, and the next parent action. The parent will translate this into the user-facing explanation.
```

### Evaluation Delegation

Ask the user whether to run Evaluation only after normal Validation has `VALIDATION_PASSED` and `approvals/validation.md` exists. Evaluation planning is required before Task Breakdown approval; Evaluation execution is optional after Validation approval.

If the user declines Evaluation, the parent writes `validation/evaluation_report.md` and `validation/evaluation_result.json` directly with `status: "skipped"` and continues without failing Validation. Do not delegate declined Evaluation to `nitro_for_agent_evaluator`.

Delegate to `nitro_for_agent_evaluator` with this prompt when the user approves Evaluation:

```text
Use the nitro-for-agent-evaluate skill.
Run only optional Evaluation for openspec/changes/<change-id>; normal Validation has passed and has been approved.
Read proposal.md, specs/nitro-for-agent-flows/spec.md, design.md, evaluation_plan.md, validation/revision_plan.json, and approvals/validation.md.
Use evaluation_plan.md plus actual repo-root implementation/config files to run grounded quality checks against requirement coverage, golden test cases, rubric checks, runtime checks, and file/artifact checks.
Use toolkitdocs as the first-class current IAT reference, and IAT skills as applied guidance, when determining config loading, runtime/service startup, auth/session behavior, SDK invocation, MCP/tool calls, or live model paths.
Do not use tasks.md, task_contracts/*.json, coverage_report.md, build/progress_log.md, or build/artifacts/ as Evaluation inputs or evidence; those belong to Validation.
First run a readiness pass: discover approved YAML config paths, runtime commands, golden examples, rubric expectations, and artifact checks; inspect config for missing or placeholder runtime values such as model ids, inference endpoints, auth/profile/compartment values, tool endpoints, MCP URLs, empty/null values, TODO/TBD markers, <...>, your-*, replace-me, or dummy endpoints.
If config values, realistic examples, or expected rubric criteria are missing, write validation/evaluation_report.md and validation/evaluation_result.json with status blocked_config_input and return the exact values/examples/criteria needed so the parent can ask the user. Do not invent credentials, endpoints, model ids, business examples, expected outputs, or rubric criteria.
After the user provides values, rerun Evaluation using the approved runtime configuration. The parent may pass non-secret values as explicit, evaluation-only environment overrides and credentials only as existing environment-variable or secret-manager reference names. Never persist secret or override values. If project configuration itself must change, route to Build and rerun normal Validation. Do not modify project configuration or implementation files.
Run 1-3 golden examples supplied or approved by the user. Verify the complete request-to-response path from the approved public entrypoint through config/auth, agent/service/SDK execution, applicable model/tool/MCP calls, and the response returned to the caller. Record command/request and redacted response evidence, plus end_to_end_request_response_verified: true. Verify that config loads from the approved path, auth/session is usable when needed, the service or pipeline accepts each request, responses come from the configured runtime path, outputs satisfy the rubric, and required files/artifacts exist. For passed Evaluation, record stable case ids, redacted input references, assertion/rubric evidence, redacted response/trace evidence, and mock_or_stub: false.
Write validation/evaluation_report.md and validation/evaluation_result.json. Use skipped, blocked_config_input, blocked_auth, blocked_config, blocked_runtime, failed, or passed. Do not write credentials, tokens, authorization headers, or raw sensitive payloads/responses; record secret reference names and redacted evidence only. Do not modify normal Validation artifacts, build artifacts, approvals, or unrelated implementation files.
Return exact files written and the next recommended parent action.
```

## Intents

### new <change-id>

Create a scaffold without requiring OpenSpec:

```bash
python3 .agents/skills/nitro-for-agent-workflow/scripts/init-change.py <change-id>
```

If the user provided an initial prompt, pipe it to the script or write it into `interview.md` under `## Initial Request`.

After initialization, continue until either a blocking interview question or proposal approval is needed.

### continue or resume <change-id>

Inspect files and infer the next safe action. Do not ask the user what to do if the next action is clear and does not require approval.

### status <change-id>

Report existing artifacts, missing artifacts, approvals, blockers, validation status, and the next recommended action.

### approve <phase> <change-id>

Write the matching approval file only when the user explicitly approves.

Phase mapping:

- `proposal` writes `approvals/proposal.md`
- `design` writes `approvals/design.md`
- `tasks`, `task-breakdown`, or `task_breakdown` writes `approvals/task-breakdown.md`
- `validation` writes `approvals/validation.md`

Approval file format:

```md
# Approval: <Phase>

Approved by: user
Approved at: <ISO8601 timestamp>
Scope: <artifact paths approved>
Notes: <optional notes>
```

### revise <phase> <change-id>

Apply the user's revision notes to the owning artifact. If downstream approvals no longer match the revised artifact, ask before removing or superseding them.

Allowed revision routes:

- `interview`
- `proposal`
- `specs`
- `design`
- `tasks`
- `build`

### validate <change-id>

Run:

```bash
python3 .agents/skills/nitro-for-agent-workflow/scripts/validate-change.py <change-id>
```

If OpenSpec is installed, the script may also run optional OpenSpec validation.

### archive <change-id>

Archive only after `approvals/validation.md` exists, unless the user explicitly confirms an early archive.

If OpenSpec is available, use:

```bash
openspec archive <change-id>
```

If OpenSpec is unavailable, move the change to `openspec/changes/archive/YYYY-MM-DD-<change-id>/`.

## State Inference

Use this order:

1. If the change directory is missing, initialize it.
2. Run the environment and version preflight immediately after Scope Gate; record its report and stop the workflow until it is ready. For greenfield projects, bootstrap only after toolkitdocs resolution and explicit approval. For brownfield projects, preserve existing versions unless migration is explicitly requested.
3. If `interview.md` contains an open blocking question, ask exactly that question.
4. If proposal-level behavior is ambiguous, delegate to `nitro_for_agent_interviewer`. Fall back to `$nitro-for-agent-interview` directly only if subagent execution is unavailable or fails. The interview phase must ask one blocking question instead of assuming when an unknown affects user-visible behavior, inputs, outputs, tool routing, acceptance criteria, validation expectations, required integrations, HITL behavior, or security and data handling.
5. If `proposal.md` is missing or scaffold-only, delegate to `nitro_for_agent_interviewer`. Fall back to `$nitro-for-agent-interview` directly only if subagent execution is unavailable or fails.
6. If `approvals/proposal.md` is missing, ask for proposal approval or revision notes.
7. If `specs/nitro-for-agent-flows/spec.md` is missing or invalid, the parent generates or revises the delta spec. Use toolkitdocs before encoding IAT-specific behavior, SDK terminology, config/runtime expectations, or validation language.
8. If `design.md` is missing or scaffold-only, delegate to `nitro_for_agent_designer`. Fall back to `$nitro-for-agent-design` directly only if subagent execution is unavailable or fails.
9. If `approvals/design.md` is missing, ask for design approval or revision notes.
10. If `tasks.md`, `task_contracts/*.json`, `task_graph.json`, `coverage_report.md`, or `evaluation_plan.md` are missing or incomplete, delegate the full Task Breakdown pass to `nitro_for_agent_task_planner`. Fall back to `$nitro-for-agent-tasks` directly only if subagent execution is unavailable or fails. Do not generate these artifacts piecemeal in the parent thread unless fallback is needed.
11. If `approvals/task-breakdown.md` is missing, ask for Task Breakdown approval or revision notes.
12. If `build/blockers.md` has active blockers, show blockers and request routing.
13. If `build/progress_log.md` is missing or `tasks.md` has incomplete build tasks, delegate to `nitro_for_agent_builder`. Fall back to `$nitro-for-agent-build` directly only if subagent execution is unavailable or fails.
14. If `validation/validation_report.md` is missing, delegate to `nitro_for_agent_validator`. Fall back to `$nitro-for-agent-validate` directly only if subagent execution is unavailable or fails.
15. If `validation/revision_plan.json` has `status = REVISIONS_REQUIRED`, ask for routing approval and return to the owning phase.
16. If `validation/revision_plan.json` has `status = VALIDATION_PASSED` and `approvals/validation.md` is missing, ask for validation approval.
17. If `validation/revision_plan.json` has `status = VALIDATION_PASSED`, `approvals/validation.md` exists, and `validation/evaluation_result.json` is missing, ask whether the user wants optional but highly recommended Evaluation with real payloads and rubric checks. If the user declines, write skipped Evaluation artifacts directly without delegating to `nitro_for_agent_evaluator`.
18. If `validation/evaluation_result.json` has `status = blocked_config_input`, ask the user for the exact missing runtime config values, representative examples, or rubric criteria listed in `validation/evaluation_report.md`, then rerun optional Evaluation.
19. If `validation/evaluation_result.json` has `status = blocked_auth`, `blocked_config`, or `blocked_runtime`, report the blocker and ask whether to resolve it and rerun Evaluation or decline the remaining Evaluation.
20. If `validation/evaluation_result.json` has `status = failed`, report the failed checks and ask whether to revise the owning phase and rerun Evaluation or explicitly accept the recorded limitation before archive.
21. Otherwise, report that the change is complete and ready to archive only when Evaluation passed or was skipped.

Treat `Status: scaffold`, `TBD`, and scaffold task titles as incomplete content even when files exist.

## Hard Rules

- Do not start Design before proposal approval.
- Do not start Tasks before design approval.
- Do not start Build before Task Breakdown approval.
- Do not start Validation while active build blockers exist.
- Do not invent approvals.
- Do not allow Interview to silently defer proposal-level behavior questions.
- Do not draft phase artifacts in the parent thread before attempting subagent delegation.
- Preserve user-edited artifacts unless the user explicitly asks to replace them.
