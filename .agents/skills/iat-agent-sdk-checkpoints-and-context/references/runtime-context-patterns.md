# Runtime Context Patterns

The pipeline passes runtime graph invocation config under `configurable`.

Pattern:

```python
config = {
    "configurable": {"thread_id": "my-thread-id"},
    "context": {"request_id": "abc"},
}
```

Important runtime behavior from `pipeline.py`:

- If no runtime config is passed, the SDK creates a default `thread_id`.
- Tools can read `config["configurable"]`.
- Runtime context may be passed separately under `context`.

Preserve `thread_id` semantics for resumable or checkpointed flows.
