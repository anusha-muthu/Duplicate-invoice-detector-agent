---
name: iat-agent-sdk-graph-topology-design
description: Use this skill when designing or modifying IAT Agent SDK graph topology in YAML, especially `graphs` adjacency lists with `primary`, nested subgraphs, fan-out or fan-in flow, reusable subgraphs, and node ordering for LANG_GRAPH or LANG_GRAPH_V2. Trigger it for execution-flow design, branching graph changes, or graph refactors even if the user asks in terms of pipelines, workflows, or orchestration rather than graph topology.
---

# IAT Agent SDK Graph Topology Design

Use this skill when the task is primarily about graph execution flow rather than node implementation details.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/graph-topology-reference.md` and `references/graph-patterns.md`.
2. Identify the target graph label and confirm whether you are editing `primary` or a subgraph.
3. Trace the current flow from `start` through all branch destinations before making changes.
4. Apply the smallest topology change that produces the requested execution order.
5. Re-check `graph_states`, `checkpointers`, and conditional routes after renaming or inserting labels.

## Topology rules

- Every graph must define `primary`.
- Every subgraph should define `start`.
- Child labels may reference node labels, sibling subgraph labels, or `end`.
- Use lowercase `start` and `end` in current pipeline YAML.
- Keep graph and subgraph labels stable because the same names are reused in `graph_states` and `checkpointers`.

## Default choices

- Prefer straight-through adjacency for simple deterministic flows.
- Prefer explicit fan-out and fan-in edges when branches must merge.
- Prefer reusable subgraphs when the same cluster of steps should be referenced as one unit.
- Use the existing graph label structure rather than flattening or renaming unless the task requires it.

## Validation loop

1. Confirm `primary` exists.
2. Confirm every subgraph has a `start`.
3. Confirm every destination label exists.
4. Confirm no node label collides with a subgraph label unless that behavior is intentional.
5. Confirm the resulting topology matches the requested flow, especially joins and branch exits.

## Interaction with conditional nodes

- If a child label is a lambda marked `is_conditional: True`, the compiler adds conditional edges instead of a normal node edge.
- Ensure all conditional destinations exist as node labels, subgraph labels, or `end`.
- Use the dedicated conditional-routing skill when the task is primarily about router behavior.

## Gotchas

- A node-label and subgraph-label collision can silently change how the compiler interprets the graph.
- Missing downstream labels may not become obvious until compile or runtime.
- Do not mix current `graphs` adjacency lists with legacy `main_graph` or `subgraph_nodes` structures unless the task explicitly targets the older graph-builder code.

Read `references/gotchas.md` before renaming graph labels or restructuring subgraphs.
