# Conditional Routing Reference

Conditional routing is driven by lambda config.

Pattern:

```yaml
lambdas:
  router:
    name: router
    config: {}
    description: "Routes by category"
    lambda_schema:
      members_annotations:
        input: str
    lambda_class: my_module.Router
    is_conditional: True
    conditional_mapping:
      branch_a: node_a
      branch_b: node_b
      default: end
```

Graph usage:

```yaml
graphs:
  my_graph:
    primary:
      start: [router]
      node_a: [end]
      node_b: [end]
```

Contract:

- The lambda must return a string branch key.
- The branch key must match a key in `conditional_mapping`.
- Each mapped destination must exist as a node label, subgraph label, or `end`.

Relevant files:

- `iat-svc/libs/iat-agent-sdk/iat_agent/pipelines/langgraph_graph.py`
- `iat-svc/libs/iat-agent-sdk/tests/it/test_langgraph_graph.py`
