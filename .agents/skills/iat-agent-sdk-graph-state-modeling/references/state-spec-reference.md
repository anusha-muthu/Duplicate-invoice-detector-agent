# StateSpec Reference

Current graph state in the pipeline system is defined with `StateSpec` under `graph_states`.

Pattern:

```yaml
graph_states:
  my_graph:
    primary:
      name: MyGraphState
      members_annotations:
        input: str
        output: str
        prompt: str
```

Important rules:

- For `LANG_GRAPH` and `LANG_GRAPH_V2`, every graph must have a corresponding `graph_states` entry.
- `members_annotations` values may be built-in types, fully qualified type strings, or `typing.Annotated[...]` strings.
- Agent state should align with the surrounding graph state when the agent is embedded in a graph.

Relevant files:

- `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/pipeline.py`
- `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/interfaces.py`
- `iat-svc/libs/iat-agent-sdk/resources/checkpointer.yaml`
