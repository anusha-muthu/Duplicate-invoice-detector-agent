# Gotchas

- The repo contains both current `ConfigCrate` pipeline config and older graph-builder config; mixing `graphs` with `state_pool` or `main_graph` is a common source of mistakes.
- `LANG_GRAPH` and `LANG_GRAPH_V2` require `graph_states` for every graph label, but `LANG_CHAIN` does not use those state definitions the same way.
- `checkpointers` rejects boolean `true`; use a memory label, `null`, or `false`.
- Label mismatches across `llms`, `prompts`, `lambdas`, `agents`, `graphs`, and `memory` are one of the most common configuration failures.
