---
name: iat-agent-service-project-init
description: Use this skill when initializing a repository for combined IAT Service SDK and Agent SDK development, scaffolding the standard shared project structure, and creating AGENTS.md plus starter service and agent config files. Trigger it for repo bootstrap, project setup, or first-time workspace initialization before using the current Service SDK or Agent SDK skills.
---

# IAT Agent Service Project Init

Use this skill when the task is to scaffold a project for the current combined IAT Service SDK and Agent SDK workflow. The default dependency profile is both SDKs together.

Read and follow:

```text
~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md
```

## Default workflow

1. Read `references/init-usage.md` and `references/project-layout.md`.
2. For the combined Agent/Service scaffold, report environment readiness using the bundled helper's default command; it checks the Python version and whether `iat_agent` (Agent SDK) and `iat_service` (Service SDK) are importable in the Python that runs it. This check is mandatory, including scaffold-only requests.
3. If the preflight reports **not ready**, explicitly tell the user which prerequisite is missing. Do not imply that scaffolding installed it. Offer the opt-in Poetry bootstrap only after obtaining explicit user approval for dependency writes and installation.
4. Default the target path to the current project unless the user specifies another path.
5. For the combined scaffold, run the bundled Python helper:

Use Python 3.11 or newer.

```bash
python3 ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py --project .
```

6. Do not recreate the scaffold manually if the Python helper is available.
7. Summarize the environment status and what was created or skipped.
8. Recommend the next IAT skills based on the Service SDK or Agent SDK workflow in `references/iat-skill-family-workflow.md`.

## Standalone SDK environment support

The helper also supports read-only `--check-only` with repeated `--sdk agent|service|ingestion|retrieval` selections, and approved fresh Poetry bootstrap with `--environment-only`. See `references/init-usage.md` for their boundaries. Use these modes for standalone ingestion/retrieval instead of the default combined scaffold. They do not change Nitro CLI's role as N4A's project installer.

## Optional Poetry bootstrap

Scaffolding is the default and does not create a Python environment. Poetry bootstrap is opt-in: before using it, obtain the current combined Agent SDK + Service SDK requirements from `toolkitdocs` and read `references/combined-sdk-profile.md` for the supported Python range. Dependency writes and installation require explicit user approval. A failed mandatory preflight is an alert, not consent to bootstrap.

For a fresh project only, invoke the helper with the discovered values:

```bash
python3 ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py \
  --project . \
  --bootstrap-poetry \
  --requires-python '>=3.11,<3.14' \
  --dependency '<current Agent SDK requirement from toolkitdocs>' \
  --dependency '<current Service SDK requirement from toolkitdocs>'
```

Optionally pass `--source-name` and `--source-url` together when the discovered requirements need a package source. Bootstrap creates `pyproject.toml`, `poetry.lock`, and a project-local `.venv`. It never migrates, upgrades, or overwrites an existing manifest or lockfile; it simply preserves them and skips dependency mutation.

## Required behavior

The following requirements, defaults, and validation loop apply to the default combined scaffold. For `--check-only`, validate only the selected public API imports/metadata and confirm no project writes. For `--environment-only`, inspect dependency setup or its reported skip and rerun selected SDK checks; do not require Agent SDK, `AGENTS.md`, or application folders unless the selected application needs them.

- Initialize the repo non-destructively.
- Skip existing files and continue.
- Create starter placeholders for service and agent development.
- Keep Poetry work opt-in and require explicit user approval before dependency writes or installation.
- Always report the mandatory Python and IAT SDK preflight. Treat `iat-agent-sdk` as the minimum required SDK; report Service SDK status separately for the combined profile.

## Default choices

- Use `.` as the target project path unless the user requests another location.
- Generate both service and agent scaffolding by default.
- Treat this as the bootstrap for the current Service SDK + Agent SDK layout, not as the universal init flow for every future IAT SDK.

## Validation loop

1. Confirm `AGENTS.md` exists.
2. Confirm `app_agents/`, `app_agents/lambdas/`, `services/`, `services/routers/`, and `resources/` exist with starter files.
3. Confirm existing files were preserved unless the user explicitly asked for overwrite behavior.
4. Report created versus skipped paths.

## Next skills

- For Service SDK work, recommend:
  - `iat-service-sdk-new-service`
  - `iat-service-sdk-app-wiring`
  - `iat-service-sdk-router-development`
- For Agent SDK work, recommend:
  - `iat-agent-sdk-config-authoring`
  - `iat-agent-sdk-graph-topology-design`
  - `iat-agent-sdk-graph-state-modeling`

## Gotchas

- Do not delete or overwrite existing project files in the default flow.
- Do not automatically migrate or alter existing Poetry projects.
- The scaffold creates a project starting point only; users still need the other IAT skills to flesh out real SDK configs and code.

Read `references/gotchas.md` before handling conflicting files or modifying an already-initialized repo.
