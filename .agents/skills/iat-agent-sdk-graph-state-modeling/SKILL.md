---
name: iat-agent-sdk-graph-state-modeling
description: Use this skill when defining or modifying IAT Agent SDK graph state for LANG_GRAPH or LANG_GRAPH_V2, especially `graph_states`, `StateSpec.members_annotations`, TypedDict-compatible fields, reducer annotations like add_messages, and compatibility between graph state, subgraph state, and agent state. Trigger it for state-schema design, message accumulation, state merge semantics, or graph execution bugs caused by missing or wrong state fields.
---

# IAT Agent SDK Graph State Modeling

Use this skill when the task is to define or repair graph state used by current LangGraph execution.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/state-spec-reference.md` and `references/reducer-patterns.md`.
2. Identify the graph label and whether the change affects `primary`, a subgraph, or an embedded agent.
3. Trace which state fields are read and written by nodes, tools, and agents.
4. Add or adjust only the fields needed by the flow.
5. Re-check reducer annotations, graph state compatibility, and agent state alignment.

## Required pattern

- Current pipeline state is defined under `graph_states` using `StateSpec`.
- For `LANG_GRAPH` and `LANG_GRAPH_V2`, every graph in `graphs` must have a corresponding `graph_states` entry.
- `members_annotations` values may be built-in types, fully qualified type strings, or `typing.Annotated[...]` strings.
- If a field is produced by one node and consumed later, declare it explicitly in state.

## Default choices

- Prefer explicit scalar fields over implicit shape.
- Use the established `add_messages` annotation pattern for message accumulation.
- Keep agent state aligned with the surrounding graph state when an agent sits inside a graph.
- Preserve state names and field names unless the task requires a real rename.

## Validation loop

1. Confirm every required graph label has a state entry.
2. Confirm `members_annotations` match actual data used by nodes and agents.
3. Confirm message fields use the established reducer pattern.
4. Confirm graph state and agent state remain compatible.
5. Confirm no required field used by the flow is missing from state.

## Legacy versus current pattern

- Current pipeline config uses `StateSpec` and explicit annotation strings.
- Older graph-builder code under `iat_agent/graph/` uses reducer-oriented fields such as `type` and `reducer`.
- Do not convert one pattern into the other unless the task explicitly targets a migration.

## Gotchas

- Missing state fields often show up as downstream graph behavior bugs rather than immediate YAML errors.
- Message accumulation usually needs the explicit `add_messages` annotation in current pipeline configs.
- Agent state and graph state can drift apart if one changes without the other.

Read `references/gotchas.md` before changing state fields or reducer annotations.
