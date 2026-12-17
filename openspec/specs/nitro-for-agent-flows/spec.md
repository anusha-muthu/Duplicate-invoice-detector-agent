# Nitro for Agent Workflow Specification

## Purpose

Nitro for Agent defines a file-first workflow for planning, building, evaluating, revising, and archiving agentic work through OpenSpec-compatible artifacts.

## Requirements

### Requirement: File-First Nitro for Agent Changes

The system SHALL store each Nitro for Agent run as an OpenSpec-compatible change directory under `openspec/changes/<change-id>/`.

#### Scenario: New change starts

- GIVEN a user starts a Nitro for Agent workflow
- WHEN the workflow initializes the change
- THEN it creates an OpenSpec-compatible change scaffold
- AND it stores proposal, spec, design, task, approval, build, and validation artifacts in that change directory.

### Requirement: OpenSpec Optionality

The system SHALL work without OpenSpec CLI installed.

#### Scenario: OpenSpec is missing

- GIVEN OpenSpec CLI is not installed
- WHEN the user starts, continues, approves, validates files, builds, runs validation, or archives a Nitro for Agent change
- THEN the workflow uses local files and bundled helper scripts
- AND it does not require `openspec init` or any OpenSpec command.

### Requirement: Artifact-State Workflow

The system SHALL infer workflow progress from canonical artifacts.

#### Scenario: Workflow resumes

- GIVEN an existing Nitro for Agent change directory
- WHEN `$nitro-for-agent-workflow continue <change-id>` runs
- THEN it inspects artifact presence, approvals, task checkboxes, blockers, and validation outputs
- AND it chooses the next safe action from those artifacts.

### Requirement: Root Implementation Outputs

The system SHALL keep product implementation files outside OpenSpec workflow state.

#### Scenario: Build writes implementation at project root

- GIVEN approved task contracts with explicit repo-root-relative implementation outputs
- WHEN Build executes the task contracts
- THEN product implementation files are created or modified at those repo-root-relative paths
- AND workflow evidence is recorded under `openspec/changes/<change-id>/build/`.

#### Scenario: Task outputs point into workflow state

- GIVEN a task contract output is missing, absolute, or under `openspec/`, `openspec/changes/`, or `build/artifacts/`
- WHEN Build validates task contract outputs
- THEN Build stops before editing implementation files
- AND it writes `build/blockers.md` requesting Task Breakdown revision.

#### Scenario: Build artifacts are evidence only

- GIVEN Build needs to store logs, generated reports, or temporary validation attachments
- WHEN it writes those files under `build/artifacts/`
- THEN those files are treated as workflow evidence
- AND they are not treated as product implementation outputs.

### Requirement: Simple Design Preference

The system SHOULD prefer the simplest IAT Agent SDK graph topology that satisfies the approved requirements.

#### Scenario: Simple tool-using assistant

- GIVEN an approved request for a simple assistant that should use tools or MCPs only when needed
- WHEN Design creates the preliminary Agent SDK graph
- THEN it should prefer one agent with the required tools and MCPs over explicit router lambdas or multiple agents
- AND it should rely on agent tool selection unless deterministic branching is required.

#### Scenario: Complex graph is justified

- GIVEN a design uses multiple agents, multiple custom lambdas, conditional routers, fan-out/fan-in, or subgraphs
- WHEN Design writes the Architecture section
- THEN it briefly explains why the simpler straight-through topology is insufficient.

### Requirement: IAT-Only Controller Scope

The system SHALL use `$nitro-for-agent-workflow` only for agentic applications, LLM/model-based applications, or guardrail/safety applications whose primary runtime is IAT Agent SDK.

#### Scenario: Qualified IAT agent request starts controller

- GIVEN a user explicitly requests an IAT Agent SDK agentic application
- WHEN Codex handles the request
- THEN `$nitro-for-agent-workflow` is used as the parent controller
- AND phase artifact work follows the workflow delegation rules.

#### Scenario: Agentic request without IAT wording starts controller

- GIVEN a user requests an agentic application without naming IAT
- WHEN Codex handles the request
- THEN the Scope Gate accepts it as IAT Agent SDK work
- AND the Proposal records the inferred IAT runtime.

#### Scenario: Broad routing starts scope assessment

- GIVEN a user mentions Nitro for Agent, IAT, Agent SDK, agentic work, an LLM/model, OpenAI/GPT, or guardrails/safety
- WHEN Codex handles the request
- THEN `$nitro-for-agent-workflow` receives the request for scope assessment
- AND it does not create workflow artifacts before the Scope Gate decides.

#### Scenario: LLM request defaults to IAT

- GIVEN a routed request asks for an LLM/model-based application, such as one calling an OCI Generative AI LLM
- WHEN the Scope Gate evaluates the request
- THEN it accepts the request as an IAT Agent SDK application without requiring the user to name IAT
- AND it records the inferred IAT runtime in the Proposal.

#### Scenario: Guardrail request defaults to IAT

- GIVEN a routed request asks for an agent guardrail, safety policy, or model-output control
- WHEN the Scope Gate evaluates the request
- THEN it accepts the request as an IAT Agent SDK application
- AND it records the inferred IAT runtime in the Proposal.

#### Scenario: Non-agent request is rejected

- GIVEN a routed request has no agentic, LLM/model, or guardrail/safety purpose
- WHEN the Scope Gate evaluates the request
- THEN it rejects the request before creating or altering workflow artifacts
- AND it explains the Nitro for Agent scope.

#### Scenario: Non-IAT framework request is rejected

- GIVEN a user explicitly triggers `$nitro-for-agent-workflow` for a non-IAT agent runtime
- WHEN Codex handles the request
- THEN it rejects the request before creating or altering workflow artifacts
- AND it explains that Nitro for Agent supports only agentic applications implemented with IAT Agent SDK.

#### Scenario: Legacy framework migration targets IAT

- GIVEN a user requests migration from a legacy agent framework
- AND the delivered runtime will be entirely IAT Agent SDK
- AND the legacy framework is removal-only
- WHEN Codex handles the request
- THEN `$nitro-for-agent-workflow` may start
- AND the proposal records the migration boundary.

#### Scenario: Runtime scope changes after admission

- GIVEN a request passed the Scope Gate and its Proposal records IAT Agent SDK scope
- WHEN the user requests a different primary agent runtime
- THEN the controller routes the request to Proposal before downstream work
- AND Build and Validation do not perform a new scope decision.

### Requirement: Environment And Version Preflight

The system SHALL run environment and version preflight immediately after Scope Gate acceptance and before Interview, Proposal, delegation, or technical phases.

#### Scenario: Greenfield uses latest toolkitdocs-supported SDK

- GIVEN the project directory is missing, empty, or contains only harness files
- WHEN preflight runs
- THEN it classifies the project as greenfield
- AND the controller resolves the latest supported IAT SDK requirements through toolkitdocs
- AND it obtains explicit approval before Poetry bootstrap
- AND it reruns preflight before continuing the workflow.

#### Scenario: Brownfield preserves existing SDK versions

- GIVEN the project contains an existing manifest, lockfile, or implementation files
- WHEN preflight runs
- THEN it classifies the project as brownfield
- AND it preserves existing IAT constraints, lockfiles, and installed versions
- AND it blocks missing or incompatible dependencies without upgrading them automatically.

#### Scenario: Brownfield upgrade requires explicit migration

- GIVEN a brownfield project has an existing IAT SDK version
- WHEN the user has not explicitly requested an SDK migration
- THEN the workflow does not upgrade the SDK
- AND any requested upgrade is routed through the normal Proposal workflow.

#### Scenario: Non-ready environment blocks workflow start

- GIVEN preflight reports a non-ready environment
- WHEN the workflow would start Interview or Proposal
- THEN it stops and reports the required repair or bootstrap action
- AND it does not delegate or continue until preflight passes.

### Requirement: Explicit Approval Gates

The system SHALL require file-backed approvals before gated phases.

#### Scenario: Task breakdown is ready

- GIVEN `tasks.md`, `task_contracts/*.json`, `coverage_report.md`, and `evaluation_plan.md` exist
- WHEN Build would start
- THEN the workflow requires `approvals/task-breakdown.md`
- AND it does not infer approval from silence.

### Requirement: Evaluation Planning

The system SHALL plan optional post-Validation Evaluation during Task Breakdown.

#### Scenario: Task breakdown includes evaluation plan

- GIVEN Design has been approved
- WHEN Task Breakdown is produced
- THEN it writes `evaluation_plan.md`
- AND the plan covers requirement coverage, golden test cases, rubric checks, runtime checks, and file/artifact checks.

### Requirement: Validation Revision Routing

The system SHALL route failed validation findings to the owning phase.

#### Scenario: Validation finds blocking issues

- GIVEN Build has produced progress evidence
- WHEN validation finds blocking issues
- THEN it writes `validation/validation_findings.json`, `validation/revision_plan.json`, and `validation/revision_requests.md`
- AND the workflow asks for approval before routing revisions to interview, proposal, specs, design, tasks, or build.

### Requirement: Optional Evaluation

The system SHALL offer optional Evaluation only after Validation passes and Validation is approved.

#### Scenario: Evaluation is offered after validation approval

- GIVEN `validation/revision_plan.json` has `status = VALIDATION_PASSED`
- AND `approvals/validation.md` exists
- WHEN `validation/evaluation_result.json` is missing
- THEN the workflow asks whether to run optional but highly recommended Evaluation.

### Requirement: End-To-End Evaluation Runtime Path

The system SHALL require passed Evaluation runtime checks to exercise the complete approved request-to-response path.

#### Scenario: Evaluation verifies the complete runtime path

- GIVEN Evaluation is approved and the runtime configuration is ready
- WHEN a golden case is executed
- THEN the request enters through the approved public entrypoint
- AND it traverses the configured agent/service/SDK path and applicable model, tool, or MCP calls
- AND the response is returned to the caller
- AND the result records the entrypoint, redacted invocation evidence, and `end_to_end_request_response_verified: true`
- AND mock-only or stub-only execution cannot produce a passed result.
