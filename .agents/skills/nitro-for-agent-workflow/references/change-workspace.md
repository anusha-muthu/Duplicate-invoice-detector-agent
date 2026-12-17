# Change Workspace

`openspec/changes/<change-id>/` is the inspectable boundary for one Nitro for Agent run.
OpenSpec-compatible files record planning and approvals. `workspace/` is
created for generated scratch and handoffs; `logs/` and `state/` are optional
directories for runtime evidence and resumable state.

## Directory Roles

- `input.json`: machine-readable snapshot of the initial request and change id.
- `workspace/`: generated scratch, handoffs, or evidence for this change; not
  the default final implementation location.
- `build/`: Build progress, blockers, and implementation evidence.
- `logs/` (optional): command output, smoke-test logs, or model/tool traces worth keeping.
- `state/` (optional): resumable internal state, not approval or validation evidence.
- `validation/`: validation reports, findings, revision routing, and final evidence.

Task contracts declare final implementation files through `outputs`. Prefer
repo-root implementation paths such as `app_agents/`, `services/`, `resources/`,
or `tests/`. Use `workspace/...` only for generated handoff or evidence
artifacts owned by the change.
