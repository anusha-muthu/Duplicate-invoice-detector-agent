---
name: iat-agent-sdk-config-authoring
description: Use this skill when creating or editing declarative IAT Agent SDK configuration, especially YAML that instantiates ConfigCrate with chain_type, llms, prompts, lambdas, agents, memory, checkpointers, graphs, graph_states, guardrails, embeddings, mcps, or trace_config. Trigger it for config-driven agent work, label-wiring changes, and LangChain or LangGraph setup even if the user asks for pipeline YAML, agent config, or graph config rather than ConfigCrate by name.
---

# IAT Agent SDK Config Authoring

Use this skill when the task is to create or modify current IAT Agent SDK configuration built around `ConfigCrate`.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/config-crate-reference.md` and `references/config-patterns.md`.
2. Confirm the task is using current pipeline config, not older graph-builder config.
3. Identify the active `chain_type` before adding graph-only or stateful features.
4. Add or update foundational sections first:
   - `llms`
   - `prompts`
   - `lambdas`
   - `agents`
   - `memory`
5. Add `graphs` only after referenced labels exist.
6. Add `graph_states` and `checkpointers` only when the chain type and memory model require them.
7. Add any additional steps depending on your use case and only when necessary, like `mcps`, `guardrails`, `checkpointers`, etc.
8. Re-check every cross-reference by exact label.

## Required authoring pattern

- Build config around `ConfigCrate` fields, not ad hoc section names.
- Keep section names exact: `chain_type`, `llms`, `prompts`, `guardrails`, `lambdas`, `agents`, `memory`, `checkpointers`, `graphs`, `embeddings`, `graph_states`, `mcps`, `trace_config`.
- Prefer code-level model definitions in:
  - `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/interfaces.py`
  - `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/pipeline.py`
- Use `README.md` and `resources/*.yaml` as examples, but prefer the interface models when examples diverge.

## Python entrypoints

When configuration work also creates a Python loader, pipeline driver, or service-hosted pipeline, read [Pipeline invocation and lifecycle](references/pipeline-runtime.md). Verify the selected SDK's runtime argument contracts and resource ownership as well as YAML validity.

## Default choices

- Use `LANG_CHAIN` for non-graph chain execution.
- Use `LANG_GRAPH` or `LANG_GRAPH_V2` for graph execution; both use the same LangGraph backend.
- For `LANG_GRAPH` and `LANG_GRAPH_V2`, define matching `graph_states` for every graph label.
- Reuse existing labels rather than creating near-duplicates.
- Add `checkpointers` only after memory backends exist.

## Validation loop

1. Confirm the config is current `ConfigCrate` pipeline YAML, not legacy graph-builder YAML.
2. Confirm every graph defines `primary`.
3. Confirm `LANG_GRAPH` and `LANG_GRAPH_V2` graphs have matching `graph_states`.
4. Confirm all label references resolve across `llms`, `prompts`, `lambdas`, `agents`, `graphs`, and `memory`.
5. Confirm `checkpointers` use only string, `null`, or `false`.

## Pattern examples

Use the examples in `references/config-patterns.md` as the default baseline for new config work.

## Gotchas

- Do not invent alternate schema names.
- Do not mix current `ConfigCrate` pipeline YAML with legacy `state_pool`, `main_graph`, or `runtime` shapes unless the task explicitly targets the older graph-builder code.
- Boolean `true` is invalid for `checkpointers` and agent `checkpointer`.

Read `references/gotchas.md` before changing config shape or mixing patterns.
