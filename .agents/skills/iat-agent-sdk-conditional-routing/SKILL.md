---
name: iat-agent-sdk-conditional-routing
description: "Use this skill when implementing or fixing conditional routing in the IAT Agent SDK, especially lambdas marked `is_conditional: True`, string-returning branch decisions, `conditional_mapping`, and graph edges that compile into LangGraph conditional routes. Trigger it for router lambdas, branch-to-node or branch-to-subgraph flow, and runtime graph behavior where execution should diverge based on state or tool output."
---

# IAT Agent SDK Conditional Routing

Use this skill when a lambda acts as a router and selects the next node or subgraph.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/conditional-routing-reference.md` and `references/branching-examples.md`.
2. Identify the router lambda, its return keys, and the graph edge that points to it.
3. Confirm each router return key has an exact match in `conditional_mapping`.
4. Confirm each mapped destination exists and has the intended downstream flow.
5. Re-check compiled branch behavior after the change.

## Required pattern

- Conditional routing is declared on the lambda with `is_conditional: True`.
- The router must return a string branch key.
- `conditional_mapping` maps branch keys to node labels, subgraph labels, or `end`.
- The parent node points to the router label in `graphs`.

## Default choices

- Use string-returning router lambdas for branch decisions.
- Keep branch keys stable unless the task explicitly changes routing semantics.
- Map to explicit destinations rather than relying on implicit fallthrough.

## Validation loop

1. Confirm the router lambda is marked `is_conditional: True`.
2. Confirm router output keys exactly match `conditional_mapping` keys.
3. Confirm every mapped destination exists.
4. Confirm each branch destination has the intended downstream adjacency.
5. Confirm compiled flow still matches requested branch behavior.

## Compilation behavior

- In `langgraph_graph.py`, a child label that points to a conditional lambda produces conditional edges rather than a normal visible node edge.
- Treat the router as routing logic, not as an ordinary sequential step.

## Gotchas

- The router lambda is treated specially during compilation and is not handled like a normal visible sequential node.
- If the lambda returns a key not present in `conditional_mapping`, routing fails at execution time.
- Mapping to an undefined label can look like a graph compile problem when the real issue is routing config.

Read `references/gotchas.md` before changing router return values or branch destinations.
