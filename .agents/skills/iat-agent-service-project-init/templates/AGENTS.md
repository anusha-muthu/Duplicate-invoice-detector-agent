# IAT Project Guidance

This repository is scaffolded for IAT-based development.

Read and follow this installed IAT workflow guide when deciding which IAT skills to use:

```text
~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md
```

For SDK-specific facts that may change across IAT releases, use IAT skills together with `toolkitdocs` MCP. If toolkitdocs is missing or stale, use:

```text
~/.agents/skills/iat-toolkitdocs-setup/references/toolkitdocs-workflow.md
```

## Project layout

- `app_agents/main.py`: agent-side Python entrypoint
- `app_agents/lambdas/`: agent-side lambda implementations
- `services/`: service-side Python app and router implementations
- `resources/agent-config.yaml`: starter IAT Agent SDK config
- `resources/service-config.yaml`: starter IAT Service SDK config

## Working rules

- Keep the project structure stable unless the user explicitly asks to change it.
- Add agent-side logic under `app_agents/` and `app_agents/lambdas/`.
- Add service-side logic under `services/` and `services/routers/`.
- Treat the resource YAML files as the starting point for declarative SDK configuration.
- Use globally installed ORCA skills from `~/.agents` and related tooling locations rather than creating project-local skill copies.
- Prefer current IAT docs from `toolkitdocs` for SDK schemas, generated YAML, MCP/tool setup, and version-sensitive behavior.
- This scaffold is for the current combined Service SDK and Agent SDK layout. If future IAT SDKs define their own init flows, use the SDK-specific bootstrap for those projects.
- Before IAT work, always check environment readiness with the initializer helper. Python 3.11+ and an importable `iat_agent` are the minimum requirements; report `iat_service` status separately for combined projects.
- Poetry bootstrap is opt-in. Before invoking it, resolve the current Python range and combined Agent SDK + Service SDK requirements through `toolkitdocs`; never hardcode them in project guidance.
- Obtain explicit user approval before Poetry writes dependencies or installs packages. Pass the resolved requirements through `--requires-python` and repeatable `--dependency` arguments.
- Preserve existing `pyproject.toml` and `poetry.lock` files. Never migrate, overwrite, or auto-upgrade an existing Poetry project; bootstrap only creates a fresh project-local `.venv`.

## Recommended IAT skills

- Use the workflow guide above to choose the right Service SDK or Agent SDK skills.
- For service requests, prefer the Service SDK skill family.
- For agent or graph requests, prefer the Agent SDK skill family.

## Notes

- The scaffold is intentionally minimal.
- Extend the placeholder files rather than replacing the whole structure unless the user asks for a different layout. `app_agents` deliberately avoids the third-party `agents` import namespace.
