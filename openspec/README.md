# OpenSpec Compatibility

This directory makes Nitro for Agent changes compatible with OpenSpec conventions while keeping OpenSpec optional.

Use `openspec/changes/<change-id>/` for active Nitro for Agent work. The Nitro for Agent workflow can create, continue, validate, and archive changes by reading and writing files directly.

Optional OpenSpec commands:

```bash
openspec view
openspec status --change <change-id> --schema nitro-for-agent-flow --json
openspec show <change-id> --type change --json --no-interactive
openspec validate <change-id> --type change --json --no-interactive
openspec archive <change-id>
```

OpenSpec-compatible delta specs live at `openspec/changes/<change-id>/specs/nitro-for-agent-flows/spec.md` and should use `## ADDED Requirements` with at least one `#### Scenario:` block.
