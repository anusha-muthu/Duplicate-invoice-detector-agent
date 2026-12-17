# Nitro for Agent

Nitro for Agent is a file-first, OpenSpec-compatible workflow for building IAT Agent SDK agents with Codex.

OpenSpec is optional. Nitro for Agent owns the workflow, Codex skills execute it, and OpenSpec-compatible files under `openspec/changes/<change-id>/` are the durable state.

## Workflow

```text
Interview -> Proposal -> Spec -> Design -> Tasks -> Build -> Validation -> Archive
```

`nitro-cli setup` stores Nitro trust, the adoption runtime, and a verified project payload under `~/.nitro`. Ensure that directory and `~/.agents/skills` are writable in managed or sandboxed environments.

## Install And Create A Project With Nitro CLI

Nitro CLI is the only supported Nitro for Agent bootstrap path. User-scope setup exposes only the `nitro-for-agent-adopt` skill; the complete workflow and Codex subagents become active only inside a generated or adopted project.

```bash
workspace="$HOME/demos/nitro-for-agent-sample-workspace"
mkdir -p "$workspace"
cd "$workspace"

nitro-cli setup <supported-manifest-url> --scope user --cli codex --verify --allow-commands
nitro-cli new planning-agent-demo --scope user --cli codex --template nitro-for-agent
cd planning-agent-demo
nitro-cli doctor
nitro-cli verify
```

The setup command automatically selects the minimal bootstrap bundle. Do not add `--force` or select the `full` bundle at user scope.

The template installs the complete Nitro for Agent workflow skills, Codex subagents and configuration, and the standard IAT starter layout in the project:

```text
app_agents/
app_agents/lambdas/
services/
resources/
resources/agent-config.yaml
resources/service-config.yaml
```

For a populated repository, do not run `nitro-cli new`. Open the repository in Codex and ask: `Add Nitro for Agent to this project.` The adopter previews the complete project-local harness before requesting approval.

To check an adopted project without changing it, open the project in Codex and ask: `Check Nitro for Agent in this project.`

Use `.agents/skills/nitro-for-agent-workflow/scripts/init-change.py` only after Nitro has created or adopted the project; it creates one `openspec/changes/<change-id>/` workflow and is not a project installer.

## IAT Prerequisites

This harness is currently focused on building agents with the IAT Agent SDK. Two IAT sources are strongly recommended for reliable Design, Tasks, Build, and Validation phases:

- IAT/ORCA AI-assisted development skills.
- IAT documentation through the `toolkitdocs` MCP server.

Install the recommended IAT/ORCA skills using the IAT documentation:

Follow the IAT documentation here: [AI-Assisted Development with ORCA](https://iip.oraclecorp.com/docs/iat/latest/getting_started/ai_native_development_support/ai-assisted-development-with-orca/)

Install the `toolkitdocs` command with pip:

```bash
python3 -m pip install --index-url https://artifactory.oci.oraclecorp.com/api/pypi/global-release-pypi/simple 'toolkitdocs>=1.0.2'
```

Verify it is available on your `PATH`:

```bash
toolkitdocs --help
```

If you prefer `uv`, the equivalent tool install is:

```bash
uv tool install 'toolkitdocs>=1.0.2' --index https://artifactory.oci.oraclecorp.com/api/pypi/global-release-pypi/simple
```

The Nitro project template installs a project-scoped Codex MCP configuration for IAT docs in `.codex/config.toml`:

```toml
[mcp_servers.toolkitdocs]
command = "toolkitdocs"
args = ["--urls", "IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt", "--follow-redirects"]
startup_timeout_sec = 20
tool_timeout_sec = 120
enabled = true
required = false
```

Make sure the `toolkitdocs` command is available to Codex before starting a workflow. The MCP gives the harness access to the current IAT documentation source:

```text
IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

After installing the IAT skills and making `toolkitdocs` available, run Codex from the Nitro-created project root. The Nitro for Agent workflow can then call on the IAT skills and IAT docs MCP during Design, Tasks, Build, and Validation.

For new projects, place each new Python lambda module at `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. In an existing project, preserve an existing root-level `app_agents/lambdas.py` and continue to follow that layout unless an explicit migration is requested. When debugging or repairing IAT SDK behavior, configuration, runtime, or integration failures, search the current project-applicable IAT documentation's **Known Issues** section through `toolkitdocs` before selecting a fix.

Before Interview or Proposal, the workflow performs an environment and version preflight. Missing or empty projects are treated as greenfield: the workflow uses `toolkitdocs` to resolve the latest supported IAT SDK requirements, asks for approval, bootstraps Poetry through the IAT project-init skill, and reruns the check. Existing projects are treated as brownfield: their manifests, constraints, lockfiles, and installed IAT versions are preserved; upgrades require an explicit migration request. A non-ready environment blocks the workflow until the check passes.

## End-To-End Usage

Run Codex from the project created by `nitro-cli new` so `.agents/skills` and `.codex/config.toml` are visible.

Use the guided controller for the normal path. The user should not need to invoke phase skills manually.

## Start From A Requirement File

Generated and adopted projects include `requirements-template.md` at the project root. Copy it to a project-specific file, complete every applicable section, use `Not applicable` only when a section does not apply, use `Unknown — help me decide` when guidance is needed, and do not put secrets in it. Then attach or explicitly reference that completed file when starting `$nitro-for-agent-workflow`:

```text
Use the nitro-for-agent-workflow skill.

Create change build-support-triage-agent.
Read support-triage-requirements.md and use it as the initial request.

Run the full workflow.
```

The requirement file is a user-provided input, not a workflow artifact. A complete file reduces interview questions, but it does not replace the normal Interview or approval gates.

Routing signals:

- Nitro for Agent, IAT, Agent SDK, agentic-work, LLM/model, OpenAI/GPT, and guardrail/safety signals route to `$nitro-for-agent-workflow` for scope assessment.
- Routing starts only the Scope Gate. Agentic, LLM/model-based, and guardrail/safety requests proceed as IAT Agent SDK work by default, even when the request does not explicitly name IAT (for example, an app calling an OCI Generative AI LLM).
- Explicit non-IAT agent runtimes are out of scope. Requests with no agentic, LLM/model, or guardrail/safety purpose are also out of scope. A legacy-framework migration is allowed only when the delivered runtime is entirely IAT Agent SDK and the legacy framework is removed.
- When a request does not qualify, Nitro for Agent rejects it before creating workflow artifacts and explains the scope mismatch.
- Scope is decided once before Proposal. If the user later changes the primary runtime, Nitro for Agent routes that request back to Proposal rather than reopening scope in Build or Validation.
- Once a request passes the Scope Gate, `$nitro-for-agent-workflow` owns approvals, phase transitions, and subagent delegation.

Explicit invocation remains supported:

```text
Use the nitro-for-agent-workflow skill.

Create change build-support-triage-agent.
Initial request: Build a support triage agent that classifies incoming support messages, asks one clarifying question when required, and returns a recommended next action.

Run the full workflow. Continue automatically until user input, approval, blocker routing, validation revision routing, or archive confirmation is required.
```

Equivalent short form:

```text
$nitro-for-agent-workflow new build-support-triage-agent
```

Continue the same change after answering a question or giving an approval:

```text
$nitro-for-agent-workflow continue build-support-triage-agent
```

Approve gates explicitly when prompted:

```text
$nitro-for-agent-workflow approve proposal build-support-triage-agent
$nitro-for-agent-workflow approve design build-support-triage-agent
$nitro-for-agent-workflow approve tasks build-support-triage-agent
$nitro-for-agent-workflow approve validation build-support-triage-agent
```

The workflow controller will infer progress from files under `openspec/changes/build-support-triage-agent/`, delegate phase work to the configured Codex agents when available, and fall back to phase skills in the parent thread when multi-agent execution is unavailable.

### Clear workflow messages

The controller follows its STE-inspired communication guide for messages. It keeps the technical facts you need for a decision. Ask for more technical detail when you want it; the controller will point to the relevant workflow artifact.

## Implementation Output Location

Nitro for Agent separates workflow state from product implementation:

- Workflow artifacts live under `openspec/changes/<change-id>/`.
- Product implementation files are written at repo-root-relative paths outside `openspec/`.
- New IAT projects should use `app_agents/` for Agent SDK code, `services/` for Service SDK code, and `resources/` for declarative config entrypoints.
- New Python lambda modules belong in `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. Preserve an existing root-level `app_agents/lambdas.py` in brownfield projects and follow the existing layout unless migration is explicitly requested.
- `resources/` is the default location for declarative service and agent configuration files, including `resources/agent-config.yaml` and `resources/service-config.yaml`.
- Task contract `outputs` must name explicit implementation paths relative to the project root, such as `resources/agent-config.yaml`, `app_agents/...`, `services/...`, or `tests/...`.
- `build/artifacts/` is reserved for evidence, generated reports, logs, and temporary validation attachments. It is not a fallback implementation workspace.

If Task Breakdown cannot infer target implementation paths from the project layout or approved design, it should record a gap before task approval. If Build sees missing, absolute, or OpenSpec-contained implementation output paths, it should stop and write `build/blockers.md` requesting Task Breakdown revision.

## Subagent Delegation

During the guided workflow, `$nitro-for-agent-workflow` owns user interaction, approvals, status, validation, revision routing, and archive. Phase artifact work is delegated to configured Codex subagents first:

| Phase | Agent |
|---|---|
| Interview / Proposal | `nitro_for_agent_interviewer` |
| Design | `nitro_for_agent_designer` |
| Task Breakdown | `nitro_for_agent_task_planner` |
| Build | `nitro_for_agent_builder` |
| Validation | `nitro_for_agent_validator` |

Subagents are available only when Codex is launched from a project root containing `.codex/config.toml`, `.codex/agents/*.toml`, and `.agents/skills/*`. If the Codex runtime does not expose multi-agent execution, `$nitro-for-agent-workflow` falls back to running the corresponding phase skill in the parent thread and should state that fallback explicitly.

The controller stops only for:

- A blocking interview question.
- Proposal approval.
- Design approval.
- Task Breakdown approval.
- Build blocker routing.
- Validation revision routing approval.
- Validation approval.
- Archive confirmation.

## Manual Phase Control

Manual phase control is available when needed:

```text
$nitro-for-agent-interview build-support-triage-agent
$nitro-for-agent-design build-support-triage-agent
$nitro-for-agent-tasks build-support-triage-agent
$nitro-for-agent-build build-support-triage-agent
$nitro-for-agent-validate build-support-triage-agent
```

Manual phase control is optional and should be used for targeted repairs or debugging rather than the normal workflow.

## Change Layout

Each change lives under `openspec/changes/<change-id>/`:

```text
openspec/changes/<change-id>/
├── .openspec.yaml
├── proposal.md
├── design.md
├── tasks.md
├── specs/nitro-for-agent-flows/spec.md
├── interview.md
├── assumptions.md
├── unresolved_questions.md
├── task_contracts/*.json
├── coverage_report.md
├── approvals/
│   ├── proposal.md
│   ├── design.md
│   ├── task-breakdown.md
│   └── validation.md
├── build/
│   ├── progress_log.md
│   ├── blockers.md
│   └── artifacts/
└── validation/
    ├── validation_report.md
    ├── validation_findings.json
    ├── revision_plan.json
    └── revision_requests.md
```

The workflow skill infers state from artifacts, approvals, task checkboxes, blockers, and validation outputs.

The change directory is not an implementation workspace. Implementation files produced by Build must appear at repo-root-relative paths outside `openspec/`; only workflow evidence belongs under `build/artifacts/`.

## Validation Evidence

Validation separates static artifact proof, mocked/unit proof, runtime proof, and live LLM proof. Runtime proof must show that the implementation invokes the approved Agent SDK, service, or LLM path and handles output from that path; hardcoded, stubbed, canned, or mock-only responses do not satisfy runtime proof unless mock/demo behavior was explicitly approved.

Live LLM proof is required only when approved artifacts explicitly require live model validation. A supplied LLM config is configuration input, not approval to call the model. When live proof is required, Validation should use project-specific validation commands or build evidence for the approved runtime surface and route auth failures as revisions instead of passing.

Use `design.md` and `coverage_report.md` to mark live scope with exactly one of
these lines:

```text
Live LLM proof: required
Live LLM proof: not required
```

When live proof is required and `validation/live_llm_proof.json` is used, it should record successful non-mock evidence for the approved runtime surface. Auth failures should be recorded as `blocked_auth` and routed as revisions instead of passing validation.

## OpenSpec Vs Codex Harness Files

Some files exist for OpenSpec compatibility, some for the Nitro for Agent/Codex workflow, and some are shared by both.

OpenSpec support files:

```text
openspec/config.yaml
openspec/README.md
openspec/specs/nitro-for-agent-flows/spec.md
openspec/schemas/nitro-for-agent-flow/schema.yaml
openspec/schemas/nitro-for-agent-flow/templates/*
openspec/changes/.gitkeep
```

OpenSpec core change files, also used by Nitro for Agent:

```text
openspec/changes/<change-id>/proposal.md
openspec/changes/<change-id>/tasks.md
openspec/changes/<change-id>/specs/nitro-for-agent-flows/spec.md
```

Nitro for Agent/Codex harness files:

```text
AGENTS.md
.agents/skills/nitro-for-agent-*/
.codex/config.toml
.codex/agents/nitro_for_agent_*.toml
```

Nitro for Agent/Codex change artifacts:

```text
openspec/changes/<change-id>/interview.md
openspec/changes/<change-id>/assumptions.md
openspec/changes/<change-id>/unresolved_questions.md
openspec/changes/<change-id>/design.md
openspec/changes/<change-id>/task_contracts/*.json
openspec/changes/<change-id>/coverage_report.md
openspec/changes/<change-id>/approvals/*.md
openspec/changes/<change-id>/build/*
openspec/changes/<change-id>/validation/*
```

Rule of thumb: OpenSpec needs `proposal.md`, `tasks.md`, and delta specs under `specs/`; Nitro for Agent/Codex uses the broader artifact set to run the interview, design, tasking, build, approval, and validation workflow.

Product implementation files are outside this artifact set and should be referenced from `task_contracts/*.json` using repo-root-relative paths.

## Approval Gates

Approvals are explicit files:

```text
approvals/proposal.md
approvals/design.md
approvals/task-breakdown.md
approvals/validation.md
```

Build must not start until `approvals/task-breakdown.md` exists.

## Helpers

Scaffold a change without OpenSpec:

```bash
printf '%s\n' 'Build a support triage agent.' \
  | python3 .agents/skills/nitro-for-agent-workflow/scripts/init-change.py build-support-triage-agent
```

Validate a change without OpenSpec:

```bash
python3 .agents/skills/nitro-for-agent-workflow/scripts/validate-change.py build-support-triage-agent
```

The validation script also calls `openspec validate` when OpenSpec is installed, but OpenSpec failures are reported as optional warnings rather than hard runtime dependencies.

## Optional OpenSpec Commands

When OpenSpec is installed, use it as a dashboard and validator:

```bash
openspec view
openspec list --json
openspec status --change <change-id> --schema nitro-for-agent-flow --json
openspec show <change-id> --type change --json --no-interactive
openspec validate <change-id> --type change --json --no-interactive
openspec archive <change-id>
```

The harness must remain usable without these commands.

