<!-- >>> nitro-for-agent:agents:v1 >>> -->
# Nitro for Agent Codex Rules

This project uses Nitro for Agent. `$nitro-for-agent-workflow` is the controller for end-to-end orchestration.

Controller trigger policy:

- Route Nitro for Agent, IAT, Agent SDK, agentic-work, LLM/model, OpenAI/GPT, and guardrail/safety signals to `$nitro-for-agent-workflow` for scope assessment. Routing starts only the controller's Scope Gate and never creates workflow state.
- Immediately after routing, apply the Scope Gate before change initialization, environment preflight, delegation, or artifact writes. Agentic, LLM/model-based, and guardrail/safety requests qualify by default as IAT Agent SDK work, even when the user does not name IAT.
- Reject only explicit non-IAT runtime requests, or requests that are not agentic, LLM/model-based, or guardrail/safety work. A legacy-framework migration qualifies when the delivered runtime is entirely IAT Agent SDK and the legacy framework is removal-only.
- For a rejected new or existing change, do not create or alter artifacts. Explain the scope mismatch and that Nitro for Agent supports agentic, LLM/model-based, and guardrail applications implemented with IAT Agent SDK.
- Generic IAT documentation, debugging, or explanation questions route to the Scope Gate and are rejected unless they manage a qualified IAT Agent SDK application.
- The Scope Gate is the one-time admission decision. Record accepted scope in Proposal; route any later primary-runtime change back to Proposal before downstream work. Build and Validation do not re-decide scope.
- Once a request passes the Scope Gate, `$nitro-for-agent-workflow` owns user interaction, phase transitions, approvals, and subagent delegation.
- Run only one phase worker at a time. If delegation hits a thread limit, stalls, times out, or would nest under a subagent controller, record the fallback and run the phase in the controller thread.

Core rules:

- Read and validate `.nitro/nitro-for-agent/project-state.json` before workflow work. Its layout
  mappings are authoritative; missing or invalid state routes to `$nitro-for-agent-adopt` or the
  adopter's repair command. Never silently create canonical application directories beside
  recorded non-standard roots.
- Keep Nitro for Agent work under `openspec/changes/<change-id>/`.
- Keep product implementation files at the project root, outside `openspec/`. `openspec/changes/<change-id>/` is workflow state only, not an implementation workspace.
- For greenfield projects, put new Python lambda modules in `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. An existing root-level `app_agents/lambdas.py` is a supported brownfield layout: do not move or flag it, and follow the existing layout unless the user explicitly requests migration.
- Nitro CLI is the only supported Nitro for Agent bootstrap path. Create projects with `nitro-cli setup`, `nitro-cli doctor`, `nitro-cli verify`, and `nitro-cli new <project> --cli codex --template nitro-for-agent`; do not add a separate Nitro for Agent initializer or installation-version marker.
- Treat OpenSpec-compatible artifacts as the source of truth for workflow progress.
- Treat `toolkitdocs` MCP as the first-class source for current IAT docs, versions, patterns, features, and bugfixes; use IAT/ORCA skills as applied guidance.
- Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, use `toolkitdocs` to search the current project-applicable IAT documentation's **Known Issues** section before choosing a fix.
- When `$nitro-for-agent-workflow` starts IAT agent work, initialize the change after Scope Gate acceptance, then run the read-only environment/version preflight before Interview/Proposal. It blocks the workflow until Python, declared IAT dependencies, toolkitdocs, and the applicable version policy are ready. For greenfield projects, resolve the latest supported requirements through toolkitdocs and request approval before Poetry bootstrap. For brownfield projects, preserve existing manifests, constraints, and lockfiles unless the user explicitly requests migration. Run project commands that import IAT packages through `poetry run`, not Codex's own Python.
- Treat `openspec/changes/<change-id>/workspace/` as change-local generated scratch, handoff, or evidence; final product implementation outputs stay outside `openspec/`.
- Use Markdown for human review artifacts and JSON for machine-readable task and validation artifacts.
- For user-facing workflow messages, the controller follows `.agents/skills/nitro-for-agent-workflow/references/ste-inspired-communication.md`.
- Run phases in order: Interview, Proposal, Spec, Design, Tasks, Build, Validation, then optional Evaluation if the user approves it after Validation approval.
- Do not start Design before `approvals/proposal.md` exists.
- Do not start Tasks before `approvals/design.md` exists.
- Do not start Build before `approvals/task-breakdown.md` exists.
- Do not approve Task Breakdown unless `task_graph.json` matches `tasks.md` and `task_contracts/*.json`, and `evaluation_plan.md` contains all required Evaluation sections.
- Do not start Validation before Build has progress evidence and no active blockers.
- Design must review graph quality before approval. Final Validation must enforce the approved graph shape and route material graph changes back to Design or Tasks.
- Final Validation must include a lightweight Python simplicity review and route obvious overengineering to Build unless it was explicitly approved.
- Validation is a deterministic correctness gate for artifacts, implementation evidence, graph adherence, SDK/config correctness, required commands, and non-fake runtime-path proof when explicitly required.
- Evaluation planning is required before Task Breakdown approval; Evaluation execution is optional but highly recommended after Validation approval. Ask before running real OCI/config/request evaluation, record declines as skipped without delegation, and check YAML config for missing or placeholder runtime values. The parent may supply non-secret values as explicit evaluation-only environment overrides and credentials only by existing environment-variable or secret-manager reference name; never persist secrets or override values. A persistent product-config change routes through Build and repeats Validation. A passed Evaluation must contain executed golden-case IDs, redacted assertion/rubric/runtime evidence, and a non-mock runtime-path attestation. Blocked or failed Evaluation requires an explicit user decision to rerun, decline, revise, or accept the limitation before archive.
- Completed Build tasks require `tasks.md`, `build/progress_log.md`, and minimal `build/build_result.json` evidence.
- Ask exactly one blocking interview question at a time when an unknown affects user-visible behavior, inputs, outputs, tool routing, acceptance criteria, validation expectations, required integrations, HITL behavior, security, privacy, or data handling.
- If a correction is requested, update the owning artifact and remove or supersede downstream approvals that no longer apply.
- OpenSpec CLI is optional. Use local files and helper scripts as fallbacks.
- Keep the user-facing skill set small: `$nitro-for-agent-workflow`, `$nitro-for-agent-interview`, `$nitro-for-agent-design`, `$nitro-for-agent-tasks`, `$nitro-for-agent-build`, `$nitro-for-agent-validate`, and `$nitro-for-agent-evaluate`.

When local artifacts, OpenSpec output, and user instructions disagree, prefer explicit user instructions first, then canonical artifacts, then optional OpenSpec output.
<!-- <<< nitro-for-agent:agents:v1 <<< -->
