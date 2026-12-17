---
name: iat-rag-ingestion-sdk-pipeline-authoring
description: Create, modify, troubleshoot, or review config-driven IAT ingestion pipelines, including standalone jobs and ingestion within Agent or Service applications. Generate YAML, async runner wiring, focused tests, and run guidance using current SDK documentation.
---

# Build IAT Ingestion Pipeline

Build ingestion pipelines as config-driven deliverables, not ad hoc Python scripts.

For version-sensitive ingestion SDK behavior, prefer current `toolkitdocs`, the installed SDK package, and observed local behavior over historical skill text. Keep the workflow principles in this skill stable, but re-discover mutable SDK facts each run when possible.

## Discovery and readiness

Inspect existing configuration, runners, project layout, and dependencies first. Use `iat-toolkitdocs-setup` to confirm session-ready documentation access, then discover current ingestion setup, configuration, and Known Issues pages. If current docs are unavailable, explain the limitation and stop unless the user accepts it.

Collect the minimum pipeline requirements below before selecting dependencies. Read `~/.agents/skills/iat-agent-service-project-init/references/sdk-compatibility.md` and invoke `iat-rag-ingestion-sdk-environment-setup` before generating pipeline code. Reuse a verified environment and existing setup decisions; do not run a second bootstrap for a controller-managed application.

A failed install or missing validator prerequisite is a readiness blocker, not a successful scaffold. Surface it before generation unless the user explicitly requests scaffolding with unvalidated SDK behavior.

## Workflow

1. Discover docs and existing application conventions; resolve only missing, high-impact requirements.
2. Establish the target environment and compatible SDK requirements, then verify setup.
3. Present the consolidated pipeline summary below and obtain approval before file changes. An existing approved application plan satisfies this gate when it covers the same pipeline, outputs, dependencies, and validation; ask only about material uncovered decisions.
4. Create or update the YAML, thin async runner, focused tests, and operational README together, preserving unrelated content.
5. Validate after material configuration edits and run relevant tests in the project environment. Report static, mocked, and live evidence separately.

Standalone ingestion does not require an Agent graph or Service API. Add endpoints only when requirements call for them; use the Service SDK skills for that boundary. Determine execution duration, status, and restart needs before adding background processing or job infrastructure. A Service endpoint can invoke a separately configured ingestion runner without importing its SDK. Return completed status only after awaited work succeeds; define failure/status handling before using background execution. Check the selected SDK’s pool, checkpointer, and cleanup ownership before allowing concurrent runs.

For a pipeline used by retrieval, agree on the target table, ID/content/metadata columns, embedding model/dimensions/representation, and lexical indexing needs. Preserve the existing store contract. Establish repeated-run behavior and error reporting; do not promise duplicate prevention or durable resume from stage-status tracking alone.

## Intake Rules

Do not ask exhaustive configuration questionnaires.

Ask only for details that are:
- not discoverable from the repo or docs
- required to avoid a wrong pipeline shape
- high-impact for runtime behavior

Keep the intake user-friendly and guided:
- when the repo is empty, nearly empty, or does not make the pipeline shape obvious, switch into a guided intake flow instead of asking broad open-ended questions
- ask step by step, resolving one decision area at a time or one small related group at a time
- for each question, provide relevant options the user can choose from
- when the client supports structured choices, use structured-choice style questions instead of free-form questioning
- when structured choice UI is not available, present the same options as concise text bullets with a recommended default
- always allow the user to answer manually when their case is not covered by the listed options
- do not ask vague prompts such as “tell me your requirements” when concrete options can be offered instead
- default to a placeholder-safe scaffold path unless the user explicitly wants a runtime-ready configuration
- do not front-load concrete DB connection details when placeholders are sufficient for scaffold generation
- ask for concrete DB details early only when they materially change the pipeline shape, when the source type is `OracleDb`, when lexical/hybrid setup depends on the real target, or when the user explicitly wants runtime-ready validation

Before generating any ingestion pipeline, explicitly confirm these four intake items when they are not already unambiguously provided:
- whether lexical indexing is needed for hybrid search
- whether DB passwords/secrets should come from OCI Vault or environment variables, and reflect that choice in config placeholders and `secret_store`
- the source type
- the file types or content format being ingested

When the user has not clearly indicated scaffold-only versus runtime-ready intent, explicitly decide or confirm which path applies:
- scaffold-safe: prefer placeholders for DB and environment-specific values, use static validation, and do not require concrete connection details up front
- runtime-ready: collect concrete DB and environment details needed for live validation and execution before finalizing the YAML

Typical sections to cover only when needed:
- ingestion source details
- parser/format details
- chunking strategy/details
- indexing and lexical indexing
- database/table targets
- output file names/locations

In a guided intake, prefer questions like these:
- build readiness: `scaffold-safe placeholders`, `runtime-ready configuration`
- source type: `LocalStorage`, `ObjectStorage`, `OracleDb`
- content format: `PDF`, `HTML`, `TXT/Markdown`, `mixed documents`
- parsing mode: `standard parsing`, `contextual retrieval`
- chunking strategy: `recursive`, `semantic`, `fixed`
- secret strategy: `environment variables`, `OCI Vault`, `direct placeholders in YAML`
- lexical indexing: `enabled`, `disabled`

When multiple intake items are still unknown, ask them in the order that most reduces pipeline-shape ambiguity:
1. build readiness when scaffold-safe versus runtime-ready is unclear
2. source type
3. file type or content format
4. parsing mode
5. chunking strategy when the default may be risky
6. lexical indexing
7. secret strategy
8. source-specific connection or path details
9. concrete DB details only when runtime-ready validation is requested or the real target changes the design
10. output file naming only when repo conventions do not make it obvious

Use `references/intake-and-approval.md` as the intake rubric.

## Approval Gate

Before mutating any file, present one consolidated summary that covers:
- source and input mapping
- parsing mode
- parser context-generation config, if enabled
- chunking settings
- indexing and lexical indexing
- secret source choice for DB credentials (`oci_vault`, environment variables, or direct placeholders when explicitly requested)
- the required placeholders that will appear in the YAML and what each one means
- database/table targets
- output files to create or update
- validation to run after generation, including pytest coverage to add or update
- whether `README.md` will be created or updated
- assumptions and placeholders

Reuse an existing approval that covers this summary; obtain approval for any material change it does not cover.

## Required Outputs

Always keep the pipeline configuration-driven.

Always produce or update:
- one YAML config file for the ingestion pipeline at `resources/ingestion_config.iat.ingestion.yaml` unless the user or repo conventions explicitly require another path
- one Python entrypoint named `run_ingestion.py` that accepts the YAML path and source names, builds the pipeline with `IATIngestionPipeline`, and runs `process_documents_in_batches()`
- pytest unit tests for the generated or modified Python/YAML integration points unless the user explicitly asks to skip tests
- `README.md` unless the user explicitly asks to skip documentation

Do not hardcode source-specific pipeline details in Python when they belong in YAML.
Do not rely on live OCI, Object Storage, Vault, or Oracle DB access in tests; prefer mocks, fixtures, and static YAML assertions.
Do not turn `README.md` into a changelog. Keep it operational: what the pipeline does, what to configure, how to validate it, and how to run it.

## Docs-First Procedure

Before fetching docs, verify toolkitdocs using `iat-toolkitdocs-setup`.

If toolkitdocs is missing, stale, or failing, read `~/.agents/skills/iat-toolkitdocs-setup/references/toolkitdocs-workflow.md` and follow the shared setup states.

Do not reinstall or re-register toolkitdocs when it is already configured correctly and only the current session is stale.
Do not begin intake questions, approval summaries, or file generation until toolkitdocs is `session-ready`, unless the user explicitly accepts proceeding without current docs.

Start with MCP toolkitdocs:
- fetch the IAT `llms.txt`
- fetch the ingestion SDK how-to for setup
- fetch the ingestion SDK configuration guide

Read additional pages only if needed:
- `references/toolkitdocs-pages.md`
- `~/.agents/skills/iat-toolkitdocs-setup/references/toolkitdocs-workflow.md` when MCP setup or troubleshooting is required

When editing repo code that already contains IAT ingestion models or examples, align the generated YAML and entrypoint with the local codebase as well as the docs.

## Concept Explanations

If the user is unsure about concepts such as contextual retrieval, metadata augmentation, parser context generation, lexical indexing, or source/destination table constraints:
- explain the concept briefly using the relevant toolkitdocs page
- keep the explanation tied to the current task
- avoid long tutorial content
- continue the intake flow immediately after the explanation

## Parser Modes

Support two parser modes:
- standard parsing
- contextual retrieval with parser context generation

Default to standard parsing.

Only add parser context-generation configuration when the user asks for contextual retrieval, auto-captured context, parser prompts, or equivalent behavior.

If contextual retrieval is needed:
- add the parser contextual embedding configuration to the ingestion YAML
- generate or update a separate context pipeline YAML that contains the LLM, prompt, and graph settings
- use `references/parser-context.md` and toolkitdocs as the source of truth

Do not scaffold parser context-generation config for ordinary ingestion requests.

## Entry Point Pattern

Default to an async entrypoint that:
- parses `--config`
- parses one or more `--sources`
- loops over each source
- builds the pipeline with `.with_loader(source_name=...)`, `.with_parser()`, `.with_chunker()`, `.with_indexer()`, and `await builder.build()` when supported by the selected SDK; current `.build()` is async
- calls `await toolkit.process_documents_in_batches()`

Keep the entrypoint thin. Put configuration in YAML, not Python constants.
Default the entrypoint filename to `run_ingestion.py`.

## YAML Rules

Use the SDK configuration model and current docs as the source of truth.

Use one placeholder convention everywhere in generated ingestion YAML:
- any required user-supplied value must use an uppercase ASCII sentinel wrapped in double underscores, such as `__REQUIRED_DB_USER__`
- each required placeholder must include a short inline YAML comment explaining what the user should replace
- placeholders must be obvious at a glance and searchable via `__REQUIRED_`
- do not use realistic sample secrets, tenancy IDs, wallet paths, bucket names, namespaces, queries, or local machine paths unless the user explicitly asked for direct values
- for type-strict fields such as integers, booleans, or enums, do not force string placeholders when that would break static SDK validation; prefer a safe literal default plus an inline replacement comment when needed

Treat these as placeholder candidates by default when they are user- or environment-specific:
- credentials or secret references
- OCI tenancy, compartment, auth, or config-file values
- database connection identifiers and wallet/config paths
- source directories, bucket names, namespaces, queries, and similar environment-specific inputs

Keep literal values only when they are safe documented defaults, stable repo labels, or values the user explicitly confirmed should be emitted directly.

Check at minimum:
- top-level sections required by the SDK are present
- `ingestion.sources.*.type` matches supported source types
- `indexer.vector_store` points to a key under `databases`
- chunking strategy fields match the selected strategy
- optional metadata files or lexical profiles point to real, intended artifacts

Prefer placeholders over real secrets.
When placeholders are used, prefer this pattern:

```yaml
dsn: "__REQUIRED_DB_DSN__" # Replace with Oracle DB DSN or wallet alias when used
user: "__REQUIRED_DB_USER__" # Replace with Oracle DB schema user
password: "__REQUIRED_DB_PASSWORD__" # Replace with Oracle DB password or secret reference
directory_path: "__REQUIRED_SOURCE_DIRECTORY__" # Replace with the directory to ingest
```

For typed fields that cannot safely use string placeholders during static validation, prefer patterns like:

```yaml
port: 1521 # Replace with the Oracle DB listener port for your environment
```

Use `resources/ingestion_config.iat.ingestion.yaml` as the default generated YAML path.
Use `run_ingestion.py` as the default generated entrypoint filename.
Only deviate from those defaults when the repository already has a clear competing convention or the user explicitly requests a different name.

If the repo uses schema-based editor support, keep or add the recommended naming convention:
- `resources/ingestion_config.iat.ingestion.yaml`
- `*.iat.ingestion.yaml`
- `*.iat.ingestion.yml`

## Validation Hook

Locate the script in the active skill installation (standalone ORCA commonly uses `~/.agents/skills`; N4A uses project-local `.agents/skills`). Run it through the project environment, for example `poetry run python` or `uv run --no-sync python`. It uses the installed SDK by default; pass `--sdk-root` only for a source checkout. After every material YAML edit, run:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/pipeline.iat.ingestion.yaml
```

If the SDK is unavailable but a matching JSON Schema is available, explicitly use `--mode jsonschema --schema <schema-path>` and report the SDK-model limitation. Default `auto` never reports success from syntax alone.

The default validator behavior is scaffold-safe:

- it checks YAML syntax first and rejects empty or non-mapping documents
- it validates installed SDK/Pydantic models while replacing the database-registration boundary; logging setup and external metadata file checks from ConfigManager are not executed
- it adds JSON Schema validation automatically when a schema file is available
- when no schema file is available, static SDK/Pydantic validation alone is acceptable for scaffold generation

Treat this validator split as local workflow behavior, not a permanent SDK contract. If future SDK releases change validation behavior, prefer the latest toolkitdocs and observed local SDK behavior over older skill wording, while preserving the scaffold-safe workflow unless the user explicitly wants runtime-ready checks.

When the user explicitly wants a runtime-ready validation and has supplied real, reachable DB details, run:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/pipeline.iat.ingestion.yaml --check-db-connectivity --mode pydantic
```

Use `--mode both` when a JSON schema file is available:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/pipeline.iat.ingestion.yaml --schema schemas/iat-ingestion.schema.json --mode both
```

Validation order:
- parse YAML syntax first
- validate with the installed SDK Pydantic models, or explicitly selected source
- validate with JSON Schema when a schema file is available and `jsonschema` is installed

Treat these validation tiers differently:
- static validation failures are blocking and must be fixed before moving on
- live DB connectivity failures are blocking only when the user explicitly requested runtime-ready validation with real credentials and network-reachable infrastructure
- placeholder-safe scaffolds should use the default static validation path rather than being blocked on external connectivity

If a separate parser context pipeline YAML is generated:
- validate its YAML syntax
- verify the required prompt, graph, and LLM sections are present
- use the checklist in `references/parser-context.md`

Treat blocking validation failures as blocking. Fix the YAML before moving on.

If the issue is still unresolved after local troubleshooting, validation fixes, and targeted test/debug attempts:
- tell the user to reach out in the Slack channel `#iip-iat-users`
- instruct them to include the exact error message and the relevant config/runtime context
- present this as the last fallback, not the first troubleshooting step

After generating or modifying code:
- run the targeted pytest tests for the ingestion runner/config behavior
- if no tests exist yet, create focused tests for CLI argument parsing, source iteration, and config-file expectations
- keep tests hermetic by mocking `IATIngestionPipeline` or related SDK calls instead of reaching external systems

When `README.md` is in scope:
- create it if it does not exist
- preserve unrelated repo documentation when a README already exists
- document the config path, runner command, source names, validation command, pytest command, and required placeholders or secret inputs
- tell the user to search the YAML for `__REQUIRED_` to find all values they must replace
- reflect the active secret strategy (`oci_vault`, `env_var`, or direct placeholders) accurately

## Repo Integration Rules

When working inside this repository:
- reuse existing config file names, CLI patterns, and builder flow if they already exist
- preserve public configuration shapes unless the user explicitly asks for a breaking change
- keep source, parser, chunker, and indexer changes scoped unless the task requires cross-cutting edits
- prefer placeholders for config secrets and machine-specific paths

## References

Use these bundled resources as needed:
- `references/toolkitdocs-pages.md`: which toolkitdocs pages to fetch for common ingestion tasks
- `references/toolkitdocs-setup.md`: pointer to the shared `iat-toolkitdocs-setup` workflow
- `references/intake-and-approval.md`: what to ask, what to infer, and how to summarize before approval
- `references/parser-context.md`: when and how to add parser context-generation config
- `references/validation-checklist.md`: YAML and entrypoint checks to apply before finishing
- `scripts/validate_ingestion_yaml.py`: local validator for YAML syntax, Pydantic model validation, and optional JSON Schema validation
