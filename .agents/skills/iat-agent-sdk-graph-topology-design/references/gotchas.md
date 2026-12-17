# Gotchas

- A label collision between a node and a subgraph can silently change how the compiler interprets the graph.
- Missing `primary` fails validation early, but missing downstream labels may not become obvious until compile or runtime.
- Branching topologies require explicit downstream join edges; fan-out alone does not imply a merge.
- Older graph-builder examples in the repo use a different graph model than current `ConfigCrate` pipeline YAML.
