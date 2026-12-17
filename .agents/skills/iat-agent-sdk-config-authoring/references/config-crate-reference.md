# ConfigCrate Reference

Use `iat_agent.interfaces.interfaces.ConfigCrate` as the source of truth for current IAT Agent SDK pipeline configuration.

Current top-level fields:

- `chain_type`
- `llms`
- `prompts`
- `guardrails`
- `lambdas`
- `agents`
- `debug`
- `memory`
- `checkpointers`
- `graphs`
- `embeddings`
- `graph_states`
- `mcps`
- `trace_config`

Schema and runtime construction rules:

- `LANG_GRAPH` and `LANG_GRAPH_V2` require `graph_states.<graph_label>.primary` for every graph label in `graphs`.
- Every graph entry must contain `primary`.
- `checkpointers` values may be a memory backend label string, `null`, or `false`.
- `checkpointers` values must not be boolean `true`.
- Any string checkpointer reference must exist in `memory`.
- Agent `checkpointer` follows the same rules as graph checkpointers.

Prefer code references over README prose when examples differ:

- `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/interfaces.py`
- `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/pipeline.py`
