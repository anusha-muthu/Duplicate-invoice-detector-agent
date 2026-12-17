# IAT Skill Family Workflow

This file is the assistant-facing guide for selecting IAT skills for new and existing applications.

Read this file when a project uses the IAT SDKs and you need to decide which IAT skills to apply.

Agent, Service, Ingestion, and Retrieval are composable application capabilities. Standalone ingestion and retrieval do not require an Agent application. The existing project-init helper scaffolds only the combined Agent/Service layout; use it only when that layout is needed.

## Goal

Use the IAT skills to build with established IAT patterns instead of inventing custom project structure, service wiring, or agent configuration.

## Start Here

1. Inspect the project and identify the requested capabilities before choosing dependencies or scaffolding. Infer existing conventions and ask only for missing decisions that affect the application.
2. Run the Toolkitdocs Preflight below for SDK-specific behavior.
3. Read [SDK dependency selection](sdk-compatibility.md) when adding Ingestion or Retrieval dependencies.
4. Select the relevant skill families below. Use `iat-agent-service-project-init` only for the combined Agent/Service scaffold; standalone ingestion/retrieval should preserve existing layout or create only the files needed for their task.
5. When N4A owns the application, honor its managed layout and bootstrap path. These skills provide component implementation guidance; they do not replace the controller or its approvals.
6. Prefer the smallest correct change when extending an existing IAT project.

## Toolkitdocs Preflight

Standalone IAT skills should use `toolkitdocs` MCP to fetch current IAT docs when SDK behavior may have changed.

Use `iat-toolkitdocs-setup` and read `~/.agents/skills/iat-toolkitdocs-setup/references/toolkitdocs-workflow.md` when installing, verifying, registering, or troubleshooting docs access.

Default docs source:

```text
IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

Keep `/latest/llms.txt` as the configured source. Do not replace it with a pinned version URL.

Toolkitdocs is required for:

- version-sensitive SDK behavior
- schema or config changes
- generated YAML
- MCP/tool configuration
- ingestion pipeline and retrieval authoring

Toolkitdocs is recommended for routine Service SDK or Agent SDK work when the implementation touches SDK APIs.

Toolkitdocs is not required for purely local refactors where existing repo code is the source of truth.

If toolkitdocs is unavailable for a docs-required task, clearly state that current IAT docs could not be verified and stop unless the user explicitly accepts proceeding with that limitation.

## Choose The SDK

### Use Service SDK skills when the request is about

- a REST API or FastAPI service
- routers or endpoints
- request or response models
- application wiring, middleware, health checks, or shutdown hooks
- route-level scope validation
- request logging
- service tests

Typical requests:

- build an API
- add an endpoint
- wire the service app
- protect a route
- log incoming requests
- add service tests

### Use Agent SDK skills when the request is about

- an AI agent or graph workflow
- declarative YAML config
- `graphs`, `graph_states`, `memory`, `checkpointers`, `agents`, or `lambdas`
- graph topology or branching
- graph state modeling
- conditional routing
- checkpointing or runtime thread continuity
- debugging broken agent config with minimal drift

Typical requests:

- create an agent
- create or edit agent YAML
- design a graph
- fix graph state
- add conditional routing
- enable checkpointing
- debug agent config

### Use Ingestion SDK skills when the request is about

Loading documents, parsing, chunking, embedding, vector/lexical indexing, or configuring an ingestion runner. Start with `iat-rag-ingestion-sdk-pipeline-authoring`; it coordinates docs discovery, intake, and environment setup through `iat-rag-ingestion-sdk-environment-setup`.

### Use Retrieval SDK skills when the request is about

Querying an existing knowledge store, mapping retrieved content/metadata, semantic or hybrid search, or retrieval caching. Use `iat-rag-retrieval-sdk-authoring` for a standalone function/application, Agent tool, or Service endpoint.

### Compose capabilities from requirements

- Ingestion alone: generate the pipeline and its execution command; add no Agent or service unless needed.
- Retrieval alone: query the existing store; add no ingestion pipeline or Agent unless needed.
- Retrieval in one Agent application: prefer a direct tool when shared ownership, access, and lifecycle fit.
- Retrieval shared across consumers or requiring an API boundary: use Service SDK and expose the endpoint as an Agent tool when applicable.
- Ingestion endpoints: determine expected duration, concurrency, status visibility, and restart requirements before choosing synchronous processing, background work, or durable jobs. An in-process background task is not a durable job queue. Do not add infrastructure solely because an endpoint was mentioned.

## Skill Sets To Use

### Service SDK skill set

Use these skills depending on the request:

- `iat-service-sdk-new-service`
  Use when creating a new IAT service, bootstrapping the app, or adding the first router.

- `iat-service-sdk-app-wiring`
  Use when composing the application root, adding routers, middleware, DB wiring, health checks, or lifecycle hooks.

- `iat-service-sdk-router-development`
  Use when implementing or changing API routes, request models, response models, or router behavior.

- `iat-service-sdk-scope-validation`
  Use when protecting endpoints with scope validation or `app_id` checks.

- `iat-service-sdk-request-logging`
  Use when persisting incoming requests to OCI Object Storage through the SDK logging pattern.

- `iat-service-sdk-testing`
  Use when adding or updating tests for service behavior, routers, scope validation, logging, or app wiring.

### Agent SDK skill set

Use these skills depending on the request:

- `iat-agent-sdk-from-agentspec`
  Use when translating AgentSpec JSON, YAML, or PyAgentSpec code into IAT.

- `iat-agent-sdk-from-wayflow`
  Use when translating a Wayflow implementation into IAT.

- `iat-agent-sdk-from-langgraph`
  Use when translating native LangGraph graphs, state, nodes, routing, persistence, or runtime behavior into IAT.

- `iat-agent-sdk-config-authoring`
  Use when creating or editing declarative Agent SDK YAML based on `ConfigCrate`.

- `iat-agent-sdk-graph-topology-design`
  Use when designing or modifying graph flow, subgraphs, fan-out, fan-in, or execution order.

- `iat-agent-sdk-graph-state-modeling`
  Use when defining or repairing graph state, state fields, reducer annotations, or agent-state compatibility.

- `iat-agent-sdk-conditional-routing`
  Use when implementing or fixing router lambdas, branch mappings, or conditional graph behavior.

- `iat-agent-sdk-checkpoints-and-context`
  Use when configuring `memory`, `checkpointers`, runtime thread continuity, or resumable execution.

- `iat-agent-sdk-config-debug-and-review`
  Use when an existing config is broken and needs the smallest correct repair.

### Ingestion and Retrieval skill sets

- `iat-rag-ingestion-sdk-environment-setup`: verify or prepare the ingestion environment after requirements and compatibility discovery.
- `iat-rag-ingestion-sdk-pipeline-authoring`: create, modify, troubleshoot, and validate config-driven ingestion pipelines.
- `iat-rag-retrieval-sdk-authoring`: create, modify, troubleshoot, and test retrieval logic and its selected integration.

## Recommended Order Of Work

### For a new combined Agent/Service project starting with the service

1. `iat-agent-service-project-init`
2. `iat-service-sdk-new-service`
3. `iat-service-sdk-app-wiring`
4. `iat-service-sdk-router-development`
5. `iat-service-sdk-scope-validation` or `iat-service-sdk-request-logging` as needed
6. `iat-service-sdk-testing`

### For a new combined Agent/Service project starting with the agent

1. `iat-agent-service-project-init`
2. `iat-agent-sdk-config-authoring`
3. `iat-agent-sdk-graph-topology-design`
4. `iat-agent-sdk-graph-state-modeling`
5. `iat-agent-sdk-conditional-routing` or `iat-agent-sdk-checkpoints-and-context` as needed
6. `iat-agent-sdk-config-debug-and-review` when repairing existing config

### For an existing IAT project

- Do not restructure the project unless the user explicitly asks for it.
- Identify the requested Agent, Service, Ingestion, and Retrieval capabilities and their existing integration boundaries.
- Use the smallest matching IAT skill family.
- Prefer the debugging or validation skills when the task is to repair existing behavior rather than build something new.

## Working Rules

- Preserve established IAT conventions.
- Do not replace IAT patterns with generic framework patterns.
- Prefer current IAT docs from toolkitdocs for mutable SDK behavior.
- Keep changes small and targeted.
- Reuse existing labels, config sections, and project structure whenever possible.
- Compose the relevant skill families without duplicating database ownership, dependency setup, or application orchestration.
