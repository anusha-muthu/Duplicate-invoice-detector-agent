---
name: nitro-for-agent-design
description: Nitro for Agent Design helper. Use after proposal approval to create or revise design.md for one OpenSpec-compatible change.
---

# Nitro for Agent Design Skill

Run only the Design phase for one change directory.

## Inputs

Read:

- `proposal.md`
- `approvals/proposal.md`
- `specs/nitro-for-agent-flows/spec.md`
- `assumptions.md`
- `unresolved_questions.md`
- existing `design.md` when revising

Before proceeding, verify `approvals/proposal.md` exists unless the user explicitly asks for a draft design before approval.

## IAT Source Of Truth

Use installed IAT/ORCA skills and the `toolkitdocs` MCP server for IAT Agent SDK design decisions. Prefer current IAT Agent SDK conventions over generic LangChain, LangGraph, or framework patterns.

Consult or apply relevant IAT skills when the design includes:

- ConfigCrate or declarative YAML authoring.
- graph topology and graph state.
- conditional routing.
- memory, checkpointing, or thread context.
- MCP/tool integration.
- validation and debugging strategy.

If IAT skills or `toolkitdocs` are unavailable, state that limitation in `design.md` and avoid inventing SDK-specific APIs.

## Project Layout Defaults

Read `.nitro/nitro-for-agent/project-state.json` before choosing any application path. Use its
validated layout mappings as authoritative. Missing or invalid state blocks Design and routes to
adoption or repair; do not infer roots from directory age or create canonical duplicates.

For newly initialized greenfield projects, use the recorded standard IAT project-init layout:

- `app_agents/` for Agent SDK code.
- `app_agents/lambdas/` for Python lambda modules.
- `services/` for Service SDK code.
- `resources/` for declarative service and agent configuration entrypoints.

Resolve default Agent SDK and Service SDK config paths under the recorded `resourceRoot`.

For greenfield work, plan new Python lambda modules at `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. In brownfield work, preserve an existing root-level `app_agents/lambdas.py` and follow the existing layout unless the user explicitly requests migration.

## Design Structure

Use these sections:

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

In `Validation Strategy`, explicitly state whether live LLM proof is in scope using one exact marker line:

- `Live LLM proof: required`
- `Live LLM proof: not required`

Use `required` only when approved requirements explicitly require live model validation. A supplied config alone is not approval to call the model. When required, name the runtime surface, config reference or model label, and auth-failure reporting path. When approval is unclear, route back through Interview instead of assuming live calls are allowed.

## Preliminary Agent SDK Graph Artifacts

Before Design approval, include both graph planning artifacts directly in `design.md`:

- `Preliminary Agent SDK Configuration`: a fenced `yaml` block with a preliminary current `ConfigCrate` configuration for the proposed graph. Prefer current IAT Agent SDK fields such as `chain_type`, `graphs`, `graph_states`, `agents`, `llms`, `prompts`, `lambdas`, `mcps`, `memory`, and `checkpointers` when applicable. The block must state that Build is responsible for final SDK validation and non-material configuration refinement while preserving the approved graph shape unless a revision is approved.
- `Graph Mermaid Diagram`: a fenced `mermaid` block derived from the preliminary `graphs` adjacency list. Use `flowchart TD` unless the documented graph shape is clearer with another Mermaid orientation.

When rendering Mermaid, do not use raw SDK graph labels as Mermaid node ids. Generate safe synthetic ids and preserve SDK labels as display text. Use `graph_start((start))` and `graph_end((end))` for graph boundary nodes. For other nodes, use a deterministic prefix such as `node_<sanitized_label>` where the sanitized label is lowercase ASCII with non-alphanumeric characters replaced by underscores. If a sanitized id would be a Mermaid keyword or boundary word such as `graph`, `flowchart`, `subgraph`, `end`, `start`, `class`, `style`, `linkStyle`, or `click`, keep the `node_` prefix and put the original SDK label inside brackets, for example `node_end["end"]`.

Use the IAT Agent SDK docs through `toolkitdocs` for current graph, state, routing, and mermaid guidance. When the final SDK pipeline cannot yet be instantiated during Design, generate the mermaid markdown directly from the planned graph topology; Build should later validate or regenerate it from the runnable pipeline when possible.

## Simplicity Bias

Prefer the smallest graph topology that satisfies the approved requirements. For simple assistants, start from a straight-through flow such as `start -> guardrail/precheck -> agent -> end` and add branches only when the requirements need deterministic routing, separate policy boundaries, different credentials, HITL gates, retries, fan-out/fan-in, reusable subgraphs, or stateful multi-step orchestration.

Prefer built-in agent tool selection over explicit router lambdas when the requirement only says to use a tool or MCP when needed and avoid unnecessary tool calls. Prefer one agent with the required tools and MCPs unless separate agents need different prompts, credentials, tool access policies, safety behavior, or state contracts.

Add custom lambdas only for deterministic transforms, SDK-required adapters, external side effects, or branch decisions that cannot be handled cleanly by agent/tool configuration. If the design introduces multiple agents, multiple custom lambdas, conditional routers, fan-out/fan-in, or subgraphs, briefly explain in `Architecture` why the simpler straight-through design is insufficient.

## Graph Quality

Before requesting Design approval, include a `Graph Quality` section that reviews whether the proposed graph is the smallest topology that satisfies the approved requirements. The section must either state that the graph is intentionally simple, or justify each source of graph complexity such as routers, multiple agents, lambdas, fan-out/fan-in, subgraphs, HITL gates, retries, memory, checkpointing, or separate policy boundaries.

The approved `Preliminary Agent SDK Configuration` and `Graph Mermaid Diagram` become the graph contract for Build. Build may refine SDK syntax, labels that do not affect wiring, and configuration details needed for the current SDK, but material graph changes such as added or removed nodes, changed routing, changed agent/tool topology, or new orchestration must be routed back through Design or Tasks for approval instead of being silently accepted later.

## Outputs

Write only:

- `design.md`

## Hard Rules

- Do not write approvals.
- Do not create or edit `tasks.md`, task contracts, build artifacts, or validation artifacts.
- Return a concise summary and the next parent action.
