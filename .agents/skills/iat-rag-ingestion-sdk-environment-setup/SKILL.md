---
name: iat-rag-ingestion-sdk-environment-setup
description: Prepare or verify an IAT Ingestion SDK environment using the existing project tooling, compatible Python and SDK requirements, and the approved package source. Use Poetry bootstrap only when Poetry is the selected manager.
---

# Set Up IAT Ingestion Environment

Inspect the existing manifest/requirements, lockfile, selected environment, and package manager. Read `~/.agents/skills/iat-agent-service-project-init/references/sdk-compatibility.md` before selecting requirements or installing packages. That guide owns version selection, preservation of existing Agent versions, approval, and isolated-environment decisions.

Use current toolkitdocs installation/Known Issues guidance, package metadata, and the existing manager's resolver to establish compatible Python and SDK requirements. Do not guess versions or reject a compatible interpreter based on an older example. Missing packages do not prevent discovery and requirements discussion.

## Check the selected environment

Use an already existing project interpreter. If the environment is absent, report that before invoking a package-manager wrapper that might create or sync one. Run the existing helper through that runtime, for example:

```bash
uv run --no-sync python ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py --check-only --sdk ingestion
```

For Poetry use `poetry run python`; for another environment use its selected interpreter. Resolve the script from the installation actually in use: standalone ORCA commonly uses `~/.agents/skills`, while N4A uses project-local `.agents/skills`.

The check creates no application files or environments and installs nothing. It reports only the requested SDK's public API importability, installed distribution version, and Python metadata; it does not prove dependency resolution or runtime connectivity. Repeat `--sdk` when checking an approved combination. Do not add an Agent application merely because ingestion depends on Agent SDK internally.

## Prepare only when needed

- Reuse a verified environment and existing authorization for the exact dependency changes. Do not bootstrap again when the controller has already prepared it.
- Preserve the existing manager's manifests, lockfiles, package-source conventions, and project layout. Add approved compatible requirements through that manager; do not introduce Poetry metadata into uv or requirements-based projects.
- Use the approved package source discovered for the selected requirements. The usual Oracle index is `https://artifactory.oci.oraclecorp.com/api/pypi/global-release-pypi/simple`; reuse an existing source entry.
- Include `iat-rag-ingestion-sdk`, `pyyaml` for YAML validation, and `pytest` using the project's test-dependency convention. Align helper packages to SDK constraints rather than forcing their newest versions.
- For an approved fresh Poetry environment, the existing helper can prepare dependencies without the combined Agent/Service scaffold:

```bash
python3 ~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py \
  --project . --bootstrap-poetry --environment-only \
  --requires-python '<compatible Python range>' \
  --dependency '<resolved compatible Ingestion requirement>' \
  --dependency '<compatible PyYAML requirement>' \
  --dependency '<compatible pytest requirement>'
```

The helper's current bootstrap Python profile is documented in `~/.agents/skills/iat-agent-service-project-init/references/combined-sdk-profile.md`. It remains a limit of this helper, not a universal SDK compatibility rule. Use the established manager's commands if the required environment lies outside it.

Pass `--source-name` and `--source-url` together when needed. The Poetry helper skips mutation when a manifest or lockfile exists; skipping does not mean requested dependencies were installed. For existing Poetry projects, use approved native dependency commands instead. No machine-level tool installation is implied.

## Verify and report

Rerun the import check in the selected environment after setup. Confirm the selected interpreter matches SDK/application constraints and that the manager resolved the approved requirements. Verify `yaml` imports for validation and that tests can use `pytest`.

Report declared, resolved, installed/importable, and runtime-verified states separately. Failed resolution, unavailable sources, or missing imports are readiness blockers; do not present declarations or scaffold files as a working environment. Keep pipeline files and operational README updates in the pipeline-authoring skill.
