# Branching Examples

The repo tests compiled conditional edges such as:

- `__start__ -> default_branch`
- `__start__ -> one_branch`
- `__start__ -> two_branch`

This means branch destinations need to be statically discoverable from config.

Authoring sequence:

1. Define router return keys.
2. Set `is_conditional: True`.
3. Add `conditional_mapping`.
4. Make sure each destination exists and has downstream adjacency.
