# Init Usage

Use `iat-agent-service-project-init` to scaffold a project for the current combined IAT Service SDK and Agent SDK workflow inside the current repository.

Default command:

Use Python 3.11 or newer.

```bash
python3 ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py --project .
```

Expected behavior:

- creates missing project directories
- creates starter files from bundled templates
- skips existing files and continues
- prints a concise created/skipped summary

Use this skill before applying the Service SDK or Agent SDK build skills.

## Mandatory environment preflight

The default combined-scaffold invocation checks the Python version and reports whether the Python interpreter running it can import `iat_agent` and `iat_service`. Python 3.11+ and `iat_agent` are the minimum readiness requirements for IAT Agent SDK work; `iat_service` is reported separately because this scaffold supports the combined profile.

If the check reports that the environment is not ready, tell the user what is missing. Do not treat the scaffold as an installation step. Offer Poetry bootstrap only after they explicitly approve dependency writes and package installation.

## Optional Poetry bootstrap

Poetry is opt-in. The default profile is the combined IAT Agent SDK + IAT Service SDK. Read `combined-sdk-profile.md` for its supported Python range and obtain the current dependency requirements from `toolkitdocs`. Do not use `^3.11`: it includes Python versions beyond the supported profile.

After receiving explicit user approval for dependency writes and installation, bootstrap a fresh project with the resolved values:

```bash
python3 ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py \
  --project . \
  --bootstrap-poetry \
  --requires-python '>=3.11,<3.14' \
  --dependency '<Agent SDK requirement from toolkitdocs>' \
  --dependency '<Service SDK requirement from toolkitdocs>'
```

When required, add both `--source-name <name>` and `--source-url <url>`. This mode runs `poetry init`, configures an in-project `.venv`, adds the supplied dependencies, installs them, and verifies their distributions through `poetry run python`. It creates `pyproject.toml`, `poetry.lock`, and `.venv` only for fresh projects. Existing manifests and lockfiles are preserved and never automatically upgraded or overwritten.

## Checks and environment-only setup

Use `--check-only --sdk ingestion` or `--check-only --sdk retrieval` through the selected project interpreter for standalone SDK checks. Repeat `--sdk` for the application's actual components. Omit `--sdk` to check Agent and Service. This mode checks representative public API imports and installed distribution/Python metadata; it does not create the `--project` directory, install packages, or prove dependency compatibility. The caller must select the environment; the helper does not switch it. Invalid combinations with bootstrap arguments fail before writes.

For an approved fresh Poetry environment that needs no application scaffold, add `--environment-only` to the bootstrap command above and supply only the resolved dependencies required for the application. The existing Python-profile bound still applies. Existing manifests/locks remain preserved, including requirements files, uv locks, and Pipfiles, and no Agent/Service directories or templates are created. Use native package-manager commands for approved changes to an existing environment or a non-Poetry project.
