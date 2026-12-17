# Debugging Checklist

Use this sequence when debugging current IAT Agent SDK config.

1. Identify whether the config is current pipeline config or older graph-builder config.
2. Check top-level structure:
   - `chain_type`
   - `graphs`
   - `primary` under every graph
   - `graph_states` for every graph when using `LANG_GRAPH` or `LANG_GRAPH_V2`
3. Check cross-section label references:
   - `llms`
   - `prompts`
   - `lambdas`
   - `agents`
   - `memory`
   - `checkpointers`
4. Check graph state compatibility and message annotations.
5. Check conditional routing outputs and destinations.
6. Check checkpointer value types and memory label references.

Prefer the smallest repair that restores established IAT patterns.
