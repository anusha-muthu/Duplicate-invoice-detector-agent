# Validation Checklist

Run this checklist before finishing any task that creates or edits an IAT ingestion pipeline.

## Approval

- Missing or high-impact details were collected before generation.
- All assumptions and placeholders were shown to the user.
- Approval covers file changes, either in the pipeline summary or an existing approved application plan.

## YAML

- YAML parses without syntax errors.
- Required top-level sections are present for the target SDK version.
- Each source under `ingestion.sources` has the correct `type` and required fields.
- `indexer.vector_store` matches a key in `databases`.
- Chunking configuration is internally consistent.
- Required user-supplied values use the `__REQUIRED_<NAME>__` marker convention unless the user explicitly asked for direct values.
- Each required placeholder has a short inline YAML comment explaining what to replace.
- Secret values are placeholders unless the user explicitly asked otherwise.
- Realistic credentials, tenancy IDs, wallet paths, bucket names, namespaces, queries, or local machine paths were not emitted unless the user explicitly requested direct values.
- File names use the default convention `resources/ingestion_config.iat.ingestion.yaml` and `run_ingestion.py` unless the repo or user explicitly chose another naming scheme.
- Type-strict fields such as integers were not turned into string placeholders when that would break static validation.

## Python entrypoint

- Accepts `--config`.
- Accepts one or more source names.
- Uses `run_ingestion.py` as the default entrypoint filename unless the repo already has an established alternative.
- Uses `IATIngestionPipeline(config_path=...)`.
- Calls `.with_loader(source_name=...)`, `.with_parser()`, `.with_chunker()`, `.with_indexer()`, and awaits the async `.build()` before using the toolkit.
- Runs `await toolkit.process_documents_in_batches()`.
- Keeps pipeline details in YAML rather than hardcoded Python constants.

## Tests

- Pytest coverage was created or updated for any generated or modified ingestion runner behavior unless the user explicitly opted out.
- Tests avoid live OCI, Object Storage, Vault, and Oracle DB dependencies.
- Tests cover the highest-risk behavior that changed, such as CLI parsing, source iteration, config path handling, or config-shape assumptions.
- Mocked SDK interactions still verify the expected builder flow where practical.
- The targeted pytest command was run, or the blocker was stated explicitly.

## README

- `README.md` was created or updated unless the user explicitly opted out.
- README documents the current runner command, config path, and supported source names.
- README reflects the active secret strategy and required placeholders accurately.
- README tells the user to search for `__REQUIRED_` in the YAML to find all values they must fill in.
- README includes the validation command and pytest command.
- README preserves unrelated repository documentation when an existing file was updated.

## Parser context

- If contextual retrieval was requested, the parser context-generation config was added intentionally.
- Any separate context pipeline YAML parses without syntax errors.
- The context pipeline includes the expected prompt, graph, and LLM sections.
- The ingestion YAML references the intended context pipeline artifact.

## Validation commands

Run the validator through the project environment after material YAML edits. The examples show standalone ORCA; use project-local `.agents/skills` under N4A. SDK model validation uses the installed package by default; `--sdk-root` optionally selects source. If SDK validation is unavailable, explicitly choose `--mode jsonschema --schema <matching-schema>` and report the SDK limitation. YAML syntax alone is insufficient.

Static SDK/Pydantic validation only:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/file.iat.ingestion.yaml --mode pydantic
```

Static SDK/Pydantic plus JSON Schema:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/file.iat.ingestion.yaml --schema schemas/iat-ingestion.schema.json --mode both
```

Runtime-ready Pydantic with live DB connectivity:

```bash
python3 ~/.agents/skills/iat-rag-ingestion-sdk-pipeline-authoring/scripts/validate_ingestion_yaml.py path/to/file.iat.ingestion.yaml --mode pydantic --check-db-connectivity
```

- Static validation is the default for scaffold-safe builds and is blocking.
- Live DB connectivity checks are only blocking when the user explicitly requested a runtime-ready build.
- If no schema file is available, static SDK/Pydantic validation alone is acceptable for scaffold generation.

Pytest:

```bash
python3 -m pytest tests -q
```
