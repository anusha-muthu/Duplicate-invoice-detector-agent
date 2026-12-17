# Gotchas

- Missing state fields often surface as downstream graph behavior bugs rather than immediate YAML errors.
- Message accumulation usually needs the explicit `add_messages` annotation in current pipeline configs.
- Agent state and graph state can drift apart if one is updated without the other.
- The repo contains both `StateSpec`-based current configs and `StateBuilder`-based legacy configs; they are related but not interchangeable.
