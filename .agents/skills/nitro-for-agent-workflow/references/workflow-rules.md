# Nitro for Agent Workflow Rules

These rules define the final OpenSpec-compatible, OpenSpec-optional Nitro for Agent workflow.

## Control Rules

- `$nitro-for-agent-workflow` is the guided controller for normal end-to-end operation.
- Route Nitro for Agent, IAT, Agent SDK, and agentic-work signals to `$nitro-for-agent-workflow` for scope assessment. Routing starts only the controller's Scope Gate and never creates workflow state.
- Immediately after routing, apply the Scope Gate before change initialization, environment preflight, delegation, or artifact writes. Agentic, LLM/model-based, and guardrail/safety requests qualify as IAT Agent SDK work by default unless they explicitly require another runtime.
- Routing signals do not accept a request by themselves; the Scope Gate rejects explicit non-IAT runtime work and requests without an agentic, LLM/model, or guardrail/safety purpose.
- Reject requests to build, retain, or add a non-IAT agent runtime. A legacy-framework migration qualifies only when the delivered runtime is entirely IAT Agent SDK and the legacy framework is removal-only.
- A resume, approval, status, or revision request qualifies only when its existing proposal, spec, or design explicitly records IAT Agent SDK scope.
- When rejecting, create no artifacts or change directory; explain that Nitro for Agent supports only agentic applications implemented with IAT Agent SDK and identify the scope mismatch.
- Generic IAT documentation, debugging, or explanation questions route to the Scope Gate and are rejected unless they manage a qualified IAT Agent SDK application.
- The Scope Gate is the one-time admission decision. Record accepted scope in Proposal; route any later request to change the primary runtime or retain a non-IAT agent runtime back to Proposal before downstream work. Build and Validation do not re-decide scope.
- Phase skills may be invoked manually, but they must only write their phase-owned artifacts.
- For guided workflow phase artifact generation, `$nitro-for-agent-workflow` must attempt one subagent delegation before parent-thread artifact drafting, unless the controller is itself a subagent.
- Parent-thread phase execution is required when the controller is itself a subagent, subagent execution is unavailable, delegation fails, or the user explicitly requests no subagents.
- Canonical artifacts under `openspec/changes/<change-id>/` are the workflow state.
- Product implementation files must be written at repo-root-relative paths outside `openspec/`; `openspec/changes/<change-id>/` is not an implementation workspace.
- OpenSpec CLI can be used when present, but local file behavior must always work.

## IAT Source Of Truth Rules

- This harness supports only IAT Agent SDK agentic applications.
- Treat the `toolkitdocs` MCP server as the first-class source for current IAT documentation, versions, patterns, features, and bugfixes.
- Use installed IAT/ORCA AI-assisted development skills as applied guidance for IAT-specific authoring, graph, state, routing, checkpointing, testing, and debugging decisions.
- Before asking technical Interview questions or writing parent-owned Spec content about IAT SDK behavior, consult `toolkitdocs` when current docs may answer the question.
- Implement the IAT Agent SDK scope approved in Proposal. A requested scope change returns to Proposal.
- If IAT skills or `toolkitdocs` are unavailable, state the limitation in the artifact and avoid inventing SDK-specific APIs.
- When `$nitro-for-agent-workflow` is triggered for IAT agent work, initialize or locate the change after Scope Gate acceptance, run the read-only environment preflight, and confirm toolkitdocs tools are callable before Interview/Proposal or delegation. A non-ready environment blocks the entire workflow until repair is approved and preflight passes. For a greenfield project, resolve the latest supported requirements with toolkitdocs and invoke the approved Poetry bootstrap through `iat-agent-service-project-init`; for a brownfield project, preserve existing manifests and lockfiles unless the user explicitly requests migration. After bootstrap or repair, rerun preflight and use `poetry run` for every project command that imports IAT packages.

## Ordering Rules

- Interview and proposal come before proposal approval.
- Spec and design come after proposal approval.
- Spec is parent-owned in this harness version; there is no delegated Spec agent.
- Tasks, task contracts, the generated task graph, coverage, and the Evaluation plan come after design approval.
- Build comes after Task Breakdown approval.
- Validation comes after Build has progress evidence and no active blockers.
- Archive comes after validation approval.
- Design should prefer the simplest graph topology that satisfies approved requirements and explain added graph complexity when multiple agents, custom lambdas, conditional routers, fan-out/fan-in, or subgraphs are introduced.
- Build must treat any preliminary Agent SDK configuration in `design.md` as draft input to validate and refine, not final implementation truth.

## Human Gate Rules

- Approval is explicit and file-backed.
- Interview must ask exactly one question and stop when an unknown affects user-visible behavior, accepted inputs, generated outputs, tool routing, acceptance criteria, validation expectations, required integrations, HITL behavior, or security and data handling.
- Unresolved questions are allowed only for very non-blocking details with a documented safe default and a target resolution phase.
- `approvals/proposal.md` is required before design.
- `approvals/design.md` is required before tasks.
- `approvals/task-breakdown.md` is required before build.
- `approvals/validation.md` is required before archive.
- If using non-interactive execution, stop when user input or approval is required.

## State Inference Rules

- If the change directory is missing for an accepted request, initialize it before running preflight so the report has a durable change workspace.
- If preflight reports a greenfield project without IAT requirements, resolve the latest supported requirements through toolkitdocs, obtain bootstrap approval, run the IAT Poetry initializer, and rerun preflight.
- If preflight reports a brownfield project, preserve its declared and locked IAT versions; block on missing/incompatible dependencies and require explicit migration approval before upgrades.
- If `interview.md` has an open blocking question, ask exactly that question.
- If proposal-level behavior is ambiguous, update `interview.md` with one blocking question instead of generating `proposal.md`.
- If `proposal.md` is missing or scaffold-only and no proposal-level blocking questions remain, generate or revise it.
- If proposal approval is missing, request approval or revision notes.
- If the delta spec is missing or invalid, generate or revise it.
- If `design.md` is missing or scaffold-only, generate or revise it.
- A non-scaffold `design.md` for IAT Agent SDK work should include preliminary ConfigCrate YAML and a fenced mermaid graph diagram before design approval.
- If design approval is missing, request approval or revision notes.
- If `tasks.md`, task contracts, `task_graph.json`, `coverage_report.md`, or `evaluation_plan.md` are missing or incomplete, delegate the full Task Breakdown pass to `nitro_for_agent_task_planner` unless fallback is required.
- If Task Breakdown approval is missing, request approval or revision notes.
- If `build/blockers.md` contains active blockers, request user routing.
- If build evidence is missing or tasks are incomplete, run Build.
- If validation artifacts are missing, run Validation.
- If `validation/revision_plan.json` requires revisions, request routing approval and return to the owning phase.
- If validation passed and validation approval is missing, request approval.
- If validation passed, validation approval exists, and Evaluation has not been recorded, ask whether to run optional Evaluation.
- If the user declines Evaluation, the parent writes skipped Evaluation artifacts directly without delegating to the evaluator.
- If Evaluation is blocked by config input, ask for the exact missing values, representative examples, or rubric criteria and rerun it.
- If Evaluation is blocked by auth, configuration, or runtime, ask whether to resolve the blocker and rerun or decline the remaining Evaluation.
- If Evaluation failed, ask whether to revise the owning phase and rerun or explicitly accept the recorded limitation before archive.
- The change is complete and ready to archive only when Evaluation passed or was skipped.

## Revision Rules

- Route proposal revisions to `proposal.md`, `interview.md`, `assumptions.md`, and `unresolved_questions.md` as needed.
- Route spec revisions to `specs/nitro-for-agent-flows/spec.md`.
- Route design revisions to `design.md`.
- Route task revisions to `tasks.md`, `task_contracts/*.json`, `task_graph.json`, `coverage_report.md`, and `evaluation_plan.md`.
- Route build revisions to the implementation target, `tasks.md`, `build/progress_log.md`, and `build/blockers.md`.
- Remove or supersede downstream approvals when their approved scope is no longer valid.

## Recovery Rules

- Prefer canonical artifact contents over optional OpenSpec command output.
- If artifacts disagree, stop at the safest prior gate and ask the user before overwriting reviewed work.
- If validation fails, report the missing or invalid artifacts and the next recommended phase.

## Delegation Rules

- Delegate Interview / Proposal artifact work to `nitro_for_agent_interviewer`.
- Delegate Design artifact work to `nitro_for_agent_designer`.
- Delegate Task Breakdown artifact work to `nitro_for_agent_task_planner`.
- Delegate Build artifact work to `nitro_for_agent_builder`.
- Delegate Validation artifact work to `nitro_for_agent_validator`.
- Delegate optional Evaluation artifact work to `nitro_for_agent_evaluator`.
- The parent workflow owns user interaction, approvals, blocker routing, revision routing, status, validation approval, and archive.
- If fallback to parent-thread execution is needed, state that fallback explicitly before running the phase skill directly.
- Run one delegated phase at a time; do not queue or start another phase worker before the active worker reaches a terminal state.
- Before each delegation, record phase, worker, start time, 15-minute deadline, and `status: running` in `workspace/delegation_state.md`.
- Check progress at least every three minutes. A worker must return `completed`, `blocked`, or `failed`, exact files written, and the next parent action.
- An agent-thread-limit error, missed progress check, expired deadline, or nested-controller context is a delegation failure. Record `status: fallback` and the reason, then execute the phase in the parent thread without retrying delegation.

## Build Progress Rules

- Build progress is tracked by `tasks.md` checkboxes, `build/progress_log.md`, and `build/build_result.json` evidence.
- The builder must update `tasks.md` and `build/progress_log.md` immediately after each completed task before starting the next task.
- OpenSpec progress will remain stale until task checkboxes in `tasks.md` are updated.
- A task may be checked only after its task contract acceptance checks are satisfied or explicitly documented as not applicable.
- Unfinished tasks must remain unchecked.
- Build is not ready for validation unless `build/progress_log.md` and `build/build_result.json` exist and every completed task has evidence in both.

## Validation Evidence Rules

- Graph quality and conciseness are reviewed during Design before user approval.
- Final Validation must verify that the implementation follows the approved graph from `design.md`; material graph changes route back to Design or Tasks unless already approved.
- Validation must include a lightweight Python simplicity review and route obvious overengineering to Build unless explicitly approved.
- Validation is the deterministic correctness gate. It must distinguish static artifact proof, mocked/unit proof, runtime-path proof, and live LLM proof when explicitly required.
- Validation must read task contract `iat_skills`, acceptance checks, and `validation_commands` before deciding status.
- Static artifact proof confirms proposal, spec, design, tasks, task contracts, task graph, coverage, Evaluation plan, build progress, blockers, and build evidence are present and internally consistent.
- IAT config proof uses current IAT/ORCA skills and `toolkitdocs` to verify the approved Agent SDK configuration shape, labels, routing, tools/MCPs, memory, and checkpointers.
- Runtime-path proof verifies the implementation invokes the approved Agent SDK, service, or LLM path and handles output from that path instead of returning hardcoded responses.
- Live LLM proof is required only when approved artifacts explicitly require live model validation.
- Design and coverage should mark live scope with exactly `Live LLM proof: required` or `Live LLM proof: not required`.
- A supplied real LLM config is not enough by itself to authorize live calls; Interview or approved artifacts must capture live validation approval.
- When live LLM proof is required, Validation must use project-specific validation commands or build evidence and may record `validation/live_llm_proof.json`.
- `VALIDATION_PASSED` is not allowed with required live LLM proof unless evidence shows successful non-mock execution of the approved runtime surface.
- Mock-only proof is acceptable for unit tests, but it does not satisfy runtime or live LLM validation when those are in scope.
- If runtime or live validation is in scope and the build only has hardcoded, stubbed, or mock-only responses, route revisions to Build unless mock/demo behavior was explicitly approved.
- Evaluation planning is required before Task Breakdown approval; Evaluation execution is optional after Validation approval.
- Optional Evaluation runs only after normal Validation passes, Validation approval exists, and the user approves real payload/rubric execution. It follows `evaluation_plan.md`, checks requirement coverage, golden test cases, rubric checks, runtime checks, and file/artifact checks. Use `toolkitdocs` for current runtime/config/auth/service/tool/MCP/live-path behavior. First check approved YAML configs for missing or placeholder values and ask the user for exact values, representative examples, or rubric criteria instead of inventing them. The parent may pass non-secret values as explicit evaluation-only environment overrides and may identify credentials only by existing environment-variable or secret-manager reference name; do not persist the values. Route persistent configuration updates to Build and repeat normal Validation. A passed result must include executed golden-case IDs, redacted input/assertion/response evidence, rubric results, and non-mock runtime-path attestation. Record `passed`, `skipped`, `blocked_config_input`, `blocked_auth`, `blocked_config`, `blocked_runtime`, or `failed` in `validation/evaluation_result.json`.
- End-to-end Runtime Checks must exercise the complete approved request-to-response path from the public entrypoint through config/auth, agent/service/SDK execution, applicable model/tool/MCP calls, and the response returned to the caller. Passed results must record command/request and response evidence plus `end_to_end_request_response_verified: true`; `runtime_path_verified` alone is insufficient.
