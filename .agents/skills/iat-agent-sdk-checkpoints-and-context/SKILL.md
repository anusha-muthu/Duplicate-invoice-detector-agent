---
name: iat-agent-sdk-checkpoints-and-context
description: Use this skill when configuring or debugging IAT Agent SDK runtime statefulness, especially `memory` backends, `checkpointers`, agent-level checkpointer references, runtime thread context, and resumable LangGraph execution. Trigger it for persistence, replay, thread continuity, checkpoint inheritance, disabling rules, or when a graph or agent must preserve execution state across invocations.
---

# IAT Agent SDK Checkpoints and Context

Use this skill when the task is about stateful graph execution, memory backends, or runtime thread continuity.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/checkpointer-reference.md` and `references/runtime-context-patterns.md`.
2. Identify the graph, subgraph, or agent that needs explicit checkpoint behavior.
3. Define or confirm memory backends first.
4. Add `checkpointers` or agent `checkpointer` references by label.
5. Re-check runtime `thread_id` handling and inheritance behavior after the change.

## Required pattern

- Define memory backends under `memory`.
- Reference them by label from `checkpointers` or agent `checkpointer`.
- Valid values are string memory label, `null` or omitted, and `false`.
- Boolean `true` is invalid.
- Preserve runtime invocation shape under `configurable`, especially `thread_id`.

## Default choices

- Use explicit checkpointers when runs must be resumed or replayed.
- Use `false` when a graph or subgraph must not inherit checkpointing.
- Use inherited behavior when child graphs should follow parent policy.
- Keep runtime `thread_id` stable for resumable flows.

## Validation loop

1. Confirm every checkpointer reference points to a defined memory label.
2. Confirm no checkpointer field uses `true`.
3. Confirm `false` is used only when disabling inheritance or checkpointing is intentional.
4. Confirm runtime examples and tools preserve `configurable.thread_id`.
5. Confirm graph and agent checkpoint policies match the requested behavior.

## Gotchas

- `false` means explicitly disable checkpointing or inheritance, not merely omit configuration.
- A correct memory backend with a lost `thread_id` can still make resumable behavior appear broken.
- Do not mix current `memory` and `checkpointers` config with legacy `runtime.checkpoint_enabled` graph-builder config unless the task explicitly targets the older graph-builder code.

Read `references/gotchas.md` before changing memory backend references or thread continuity behavior.
