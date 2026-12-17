# Graph Patterns

Straight-through flow:

```yaml
primary:
  start: [sanitize]
  sanitize: [prompt]
  prompt: [llm]
  llm: [formatter]
  formatter: [end]
```

Fan-out and fan-in:

```yaml
primary:
  start: [one, two]
  one: [merge]
  two: [merge]
  merge: [end]
```

Reusable subgraph:

```yaml
worker:
  start: [fetch]
  fetch: [rank]

primary:
  start: [worker]
  worker: [publish]
  publish: [end]
```

Keep graph labels stable because the same names are reused in `graph_states` and `checkpointers`.
