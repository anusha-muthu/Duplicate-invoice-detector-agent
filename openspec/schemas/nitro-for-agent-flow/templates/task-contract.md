# Task Contract Template

Write one JSON file per task in `task_contracts/<task_id>.json`.

`outputs` must be implementation paths relative to the project root. Do not use absolute paths, `openspec/`, `openspec/changes/`, or `build/artifacts/` as implementation outputs.

```json
{
  "task_id": "task_001",
  "title": "Implement configuration skeleton",
  "objective": "Create the minimal working artifact for this task.",
  "inputs": ["proposal.md", "design.md", "specs/nitro-for-agent-flows/spec.md"],
  "outputs": ["resources/agent-config.yaml"],
  "dependencies": [],
  "source_refs": ["proposal.md#Functional Requirements"],
  "iat_skills": ["iat-agent-sdk-config-authoring"],
  "acceptance_checks": ["Observable acceptance check"],
  "validation_commands": [],
  "notes": "Implementation guidance."
}
```
