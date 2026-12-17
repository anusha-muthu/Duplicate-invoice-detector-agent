---
name: iat-agent-sdk-config-debug-and-review
description: Use this skill when diagnosing broken IAT Agent SDK configuration, especially YAML parse issues, ConfigCrate validation failures, missing labels across sections, invalid graph topology, incompatible graph state, unresolved annotations, bad conditional routing, or checkpointer and memory mismatches. Trigger it for config repair, validation errors, graph compile failures, or any task where an existing agent SDK config must be reviewed and fixed with minimal behavioral change.
---

# IAT Agent SDK Config Debug and Review

Use this skill when an existing Agent SDK config must be reviewed and repaired with minimal behavioral drift.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/debugging-checklist.md` and `references/common-failures.md`.
2. Identify whether the task is using current pipeline config or older graph-builder config.
3. Validate top-level structure before debugging deeper behavior.
4. Check cross-section label references before changing graph logic.
5. Apply the smallest fix that restores established IAT patterns.

## Debugging rules

- Start from code and tests, not guesses.
- Validate current pipeline configs against `ConfigCrate` rules.
- For `LANG_GRAPH` and `LANG_GRAPH_V2`, confirm every graph has matching `graph_states`.
- Validate graph and agent checkpointer values against `memory` labels.
- Validate conditional router outputs against `conditional_mapping`.

## Default choices

- Prefer minimal config corrections over broad refactors.
- Do not rename labels unless a real mismatch requires it.
- Do not migrate between current and legacy config systems unless explicitly asked.
- Prefer the pattern already used in adjacent config when two shapes appear possible.

## Validation loop

1. Confirm the config system is identified correctly.
2. Confirm all top-level validation rules are checked.
3. Confirm all cross-references are checked.
4. Confirm graph state, routing, and checkpoint semantics are checked.
5. Confirm the fix is minimal and consistent with nearby IAT patterns.

## Output expectations

When using this skill, produce:
- the exact failing section or label
- the rule being violated
- the minimal correction
- any residual risk such as untested branch behavior or unresolved runtime assumptions

## Gotchas

- Many apparent graph bugs are really label-resolution mistakes across sections.
- The same repo contains both current and legacy config systems, so a valid-looking YAML fragment may still be wrong for the code path being edited.
- Checkpointer misconfiguration often shows up as runtime memory or resume failure rather than a clean validation error.

Read `references/gotchas.md` before migrating config patterns or broadening a fix.
