# Checkpointer Reference

Current pipeline checkpointing uses `memory` backends and `checkpointers` references.

Memory backend pattern:

```yaml
memory:
  memory_cp:
    type: "memory"
  oci_cache_cp:
    type: "oci_cache"
    connection:
      host: "localhost"
      port: 6380
      db: 0
      ttl_seconds: 200
      auth:
        username: "user1"
        password: "oracle"
```

Graph checkpointer pattern:

```yaml
checkpointers:
  calculator_graph:
    primary: oci_cache_cp
```

Allowed values for graph and agent checkpointers:

- string memory label
- `null` or omitted
- `false`

Disallowed value:

- `true`

Relevant files:

- `iat-svc/libs/iat-agent-sdk/iat_agent/interfaces/interfaces.py`
- `iat-svc/libs/iat-agent-sdk/resources/checkpointer.yaml`
