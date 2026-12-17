# Common Failures

Missing `primary`:

- Symptom: graph validation failure
- Fix: add `primary` under the graph label

Missing `graph_states` for `LANG_GRAPH` or `LANG_GRAPH_V2`:

- Symptom: configuration validation or graph construction failure
- Fix: add `graph_states.<graph_label>.primary`

Invalid checkpointer value:

- Symptom: validation fails on boolean `true`
- Fix: use a memory label, `null`, or `false`

Undefined label reference:

- Symptom: compile or runtime graph failure
- Fix: define the label or update the reference

Broken conditional routing:

- Symptom: branch never reaches intended destination
- Fix: align lambda return values with `conditional_mapping`
