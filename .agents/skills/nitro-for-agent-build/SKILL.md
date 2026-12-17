---
name: nitro-for-agent-build
description: Nitro for Agent Build helper. Use after Task Breakdown approval to execute task contracts, update tasks.md, and write build progress or blockers.
---

# Nitro for Agent Build Skill

Run only the Build phase for one change directory.

## Inputs

Read:

- `proposal.md`
- `specs/nitro-for-agent-flows/spec.md`
- `design.md`
- `tasks.md`
- `task_graph.json`
- `task_contracts/*.json`
- `coverage_report.md`
- `approvals/task-breakdown.md`
- `build/blockers.md` if present

Before proceeding, verify `approvals/task-breakdown.md` exists.

## IAT Source Of Truth

Use installed IAT/ORCA skills and the `toolkitdocs` MCP server before implementing version-sensitive IAT Agent SDK behavior. Follow task contract `iat_skills`, validation commands, and acceptance checks when present.

Before diagnosing or repairing an IAT SDK behavior, configuration, runtime, or integration failure, use `toolkitdocs` to search the current documentation applicable to the project’s IAT version, including its **Known Issues** section, before selecting a fix.

If IAT skills or `toolkitdocs` are unavailable for SDK-specific implementation details, stop and write the limitation to `build/blockers.md` instead of inventing APIs.

Treat any preliminary Agent SDK configuration in `design.md` as approved design intent, not blindly copyable implementation. Build must validate and refine SDK syntax, graph labels that do not affect wiring, `graph_states`, conditional routing declarations, memory/checkpointer wiring, tool/MCP references, and any generated mermaid evidence for the current SDK. If the final implementation needs material graph changes such as added or removed nodes, changed routing, changed agent/tool topology, or new orchestration, stop and write `build/blockers.md` requesting Design or Task Breakdown revision instead of implementing the changed graph silently.

If `design.md` or `coverage_report.md` says `Live LLM proof: required`, Build must implement the approved runtime surface using the current IAT skills and docs. Do not satisfy runtime-path or live proof requirements with hardcoded, stubbed, or mock-only responses unless the approved artifacts explicitly changed the scope to mock/demo behavior. Do not make live model calls unless approved artifacts or the parent prompt explicitly authorize them. If the required live path is blocked by auth, dependencies, or runtime access, write `build/blockers.md` instead of marking the task complete.

## Outputs

Write:

- implementation artifacts at task-contract `outputs`, which must be repo-root-relative paths outside `openspec/`
- `build/progress_log.md`
- `build/build_result.json`
- `build/blockers.md` if blocked, or `Active blockers: none` if clear
- updated task checkboxes in `tasks.md` when tasks are complete

`build/artifacts/` is only for build evidence, generated reports, logs, or temporary validation attachments. It is not an implementation fallback.

For greenfield work, create new Python lambda modules at `app_agents/lambdas/<module>.py`; do not create `app_agents/lambdas.py`. An existing root-level `app_agents/lambdas.py` is valid in a brownfield project and must not be moved or flagged; follow that existing layout unless the user explicitly requests migration.

## Behavior

Before implementation, read `.nitro/nitro-for-agent/project-state.json` and validate task outputs
against its recorded layout. Missing or invalid state, or a task that silently introduces a
parallel canonical application root, is a blocker owned by Task Breakdown. Do not normalize or
move the project layout.

- Execute tasks in dependency order.
- Use each task contract's inputs, outputs, acceptance checks, and validation commands.
- In a Poetry project, prefix commands that import project or IAT packages with `poetry run`. Do not use Codex's own Python as project-runtime evidence.
- Before editing implementation files, validate that each task contract names explicit repo-root-relative `outputs` outside `openspec/`, `openspec/changes/`, and `build/artifacts/`. If outputs are missing, absolute, or point into those workflow locations, stop and write `build/blockers.md` requesting Task Breakdown revision.
- Before starting implementation, create or update `build/progress_log.md` with the build start time, task ids, and current status.
- After every completed task, immediately update that task's checkbox in `tasks.md` from `[ ]` to `[x]` before starting the next task.
- After every completed task, immediately append evidence to `build/progress_log.md`, including task id, files changed, acceptance checks, validation commands run, and result.
- After every completed, failed, or blocked task, immediately update `build/build_result.json` with `task_id`, status, and evidence, error, or blocker pointers.
- Leave unfinished tasks unchecked in `tasks.md`.
- Do not report Build as ready unless every completed task is marked in `tasks.md`, `build/progress_log.md` contains evidence, and `build/build_result.json` contains structured evidence.
- If a task cannot be completed safely, stop, write `build/blockers.md`, and return control to `$nitro-for-agent-workflow`.

## Hard Rules

- Do not start Build without Task Breakdown approval.
- Do not write validation artifacts.
- Do not write approval files.
- Do not continue to the next task before updating `tasks.md` and `build/progress_log.md` for the task just completed.
- Return a concise summary and the next parent action.
