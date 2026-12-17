# Intake And Approval

Use this flow before generating or modifying ingestion pipeline files.

## Principles

- Infer repo and SDK facts before asking the user.
- Ask only for missing or high-impact details.
- Use one consolidated approval, not per-section approvals.
- If the user is unsure about a concept, explain it briefly from toolkitdocs, then continue.
- Prefer guided, options-first intake over open-ended questioning.
- In empty or low-context repos, assume the user benefits from a step-by-step setup flow with concrete choices.
- Default to placeholder-safe scaffolding unless the user explicitly wants a runtime-ready pipeline.
- Do not ask for concrete DB connection details early unless they change pipeline shape or are required for runtime-ready validation.
- If the user chooses runtime-ready validation, call out that success still depends on reachable infrastructure such as network access, wallet/config files, valid credentials, and a reachable Oracle DB target.

## Intake Style

- Ask one decision area at a time, or one small related group at a time.
- For each question, provide 2-4 realistic options plus a recommended default when one is sensible.
- If the client supports structured choice input, use structured-choice questions as the default intake format.
- If structured choice input is not available, present the same choices as short text bullets.
- Always let the user answer manually if none of the options fit.
- Avoid broad prompts like “what ingestion pipeline do you want?” when you can instead ask for source type, content format, and indexing choices directly.

## What To Infer First

- Existing config file naming and locations
- Existing Python entrypoint patterns
- Existing database labels and source names
- Existing chunking/indexing conventions in the repo
- Whether lexical indexing, contextual metadata, or parser-specific config already exist

## What To Ask

Ask only if the answer is not discoverable and would change the generated pipeline.

When there is little or no repo context, start with a guided intake sequence like this:
1. Build readiness: scaffold-safe or runtime-ready
2. Source type
3. File type or content format
4. Parsing mode
5. Chunking strategy only if the default may be risky
6. Lexical indexing choice
7. Secret strategy
8. Source-specific details such as directory path, bucket name, namespace, query, or DB columns
9. Concrete DB details only for runtime-ready pipelines or when the actual target changes the design

Suggested choice sets:

- Build readiness:
  `scaffold-safe placeholders`, `runtime-ready configuration`
- Source type:
  `LocalStorage`, `ObjectStorage`, `OracleDb`
- Content format:
  `PDF`, `HTML`, `TXT/Markdown`, `mixed documents`
- Parsing mode:
  `standard parsing`, `contextual retrieval`
- Chunking:
  `recursive`, `semantic`, `fixed`
- Lexical indexing:
  `enable hybrid search`, `vector search only`
- Secret strategy:
  `environment variables`, `OCI Vault`, `direct placeholders`

### Ingestion

- Source type if not already stated
- Source table, bucket, directory, or query details if ambiguous
- Input content column(s) for DB ingestion
- ID column if needed for stable DB ordering

### Parsing

- Source content format if ambiguous
- Whether standard parsing is enough or contextual retrieval is desired
- Whether custom parser mapping is needed

### Chunking

- Chunking strategy if not specified
- Chunk size and overlap only if the default would be risky

### Indexing

- Whether lexical indexing should be enabled
- Destination database label if multiple valid targets exist
- Destination table if not inferable
- Ask for concrete DB connectivity details only when the user chose runtime-ready validation or when lexical/hybrid setup depends on the real target
- For runtime-ready builds, remind the user that validation may still fail if the machine cannot reach the DB or required wallet/config artifacts are missing

### Output files

- Default the YAML path to `resources/ingestion_config.iat.ingestion.yaml`
- Default the entrypoint path to `run_ingestion.py`
- Ask about alternative paths only if repo conventions already point elsewhere or the user explicitly requests different names

## Approval Summary Shape

For standalone work without an existing approval covering the pipeline, present a single summary before changing files. In controller-managed work, check the approved application plan against the same details:

- Whether the build is scaffold-safe or runtime-ready
- Any runtime-ready dependency on reachable infra such as DB/network/wallet access
- Source and input mapping
- Parsing mode
- Parser context-generation config, if enabled
- Chunking settings
- Indexing and lexical indexing
- Required placeholders callout listing each `__REQUIRED_...__` value that will appear in the YAML and what the user will need to supply
- Database/table targets
- Output files to create or update
- Validation commands to run
- Assumptions and placeholders

Reuse an existing approval when it covers the same pipeline, outputs, dependencies, and validation. Obtain approval for material changes or decisions it does not cover; do not request a second approval for unchanged, already approved work.
