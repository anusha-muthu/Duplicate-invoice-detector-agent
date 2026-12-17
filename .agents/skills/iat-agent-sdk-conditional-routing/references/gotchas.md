# Gotchas

- The router lambda is treated specially during compilation and is not handled like a normal visible sequential node.
- If the lambda returns a key that is not in `conditional_mapping`, routing will fail at execution time.
- Mapping to an undefined label creates broken graph behavior that can look like a graph compile issue rather than a lambda bug.
- Conditional routing patterns differ between current pipeline graphs and older graph-builder examples in the repo.
