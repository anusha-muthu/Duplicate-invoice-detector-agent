# Reducer Patterns

Current pipeline YAML commonly uses explicit annotated strings for accumulating messages:

```yaml
messages: "typing.Annotated[list[langchain_core.messages.BaseMessage], langgraph.graph.message.add_messages]"
```

Agent-compatible pattern from the repo:

```yaml
state:
  name: MathAgentState
  members_annotations:
    input: str
    messages: "typing.Annotated[list[langchain_core.messages.BaseMessage], langgraph.graph.message.add_messages]"
    remaining_steps: int
```
