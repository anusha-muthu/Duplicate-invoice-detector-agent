# Graph Topology Reference

Current graph topology is defined as adjacency lists under `graphs`.

Shape:

```yaml
graphs:
  graph_label:
    subgraph_label:
      start: [node_a]
      node_a: [node_b]
    primary:
      start: [subgraph_label]
      subgraph_label: [end]
```

Rules:

- Every graph must contain `primary`.
- Every subgraph should define `start`.
- Child labels may point to node labels, sibling subgraph labels, or `end`.
- Use lowercase `start` and `end` in current pipeline YAML.

Compiler behavior from `langgraph_graph.py`:

- If a child label is found in built nodes, it is added as a node.
- If a child label is found in the current graph spec but not nodes, it is built recursively as a subgraph.

Relevant files:

- `iat-svc/libs/iat-agent-sdk/iat_agent/pipelines/langgraph_graph.py`
- `iat-svc/libs/iat-agent-sdk/tests/it/test_branching.py`
- `iat-svc/libs/iat-agent-sdk/tests/it/test_langgraph_graph.py`
