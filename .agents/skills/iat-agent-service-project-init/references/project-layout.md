# Project Layout

The scaffold creates this structure:

```text
user-project/
├── .gitignore
├── app_agents/
│   ├── lambdas/
│   └── main.py
├── services/
│   ├── routers/
│   └── app.py
├── resources/
│   ├── agent-config.yaml
│   └── service-config.yaml
└── AGENTS.md
```

With opt-in Poetry bootstrap on a fresh project, the helper also creates these dependency artifacts:

```text
user-project/
├── pyproject.toml
├── poetry.lock
└── .venv/
```

Poetry bootstrap is intended for the combined Agent SDK + Service SDK profile. Obtain current Python and dependency requirements from `toolkitdocs` before invoking it, and obtain explicit user approval before it writes dependencies or installs packages. Existing `pyproject.toml` and `poetry.lock` files are preserved; the helper does not migrate or upgrade existing projects.

Intent:

- `app_agents/`: starter code for agent-side implementation
- `services/`: starter code for service-side implementation
- `resources/`: declarative configuration entrypoints
- global `~/.agents` and `~/.codex`: external tool locations used after project initialization

`app_agents/` avoids shadowing the third-party Python package named `agents`.
Existing projects are never renamed.
