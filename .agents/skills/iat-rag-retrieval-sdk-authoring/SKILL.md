---
name: iat-rag-retrieval-sdk-authoring
description: Create, modify, troubleshoot, or test IAT Retrieval SDK applications over existing knowledge stores, including standalone retrieval, direct Agent tools, Service endpoints, hybrid search, and cache integration.
---

# IAT Retrieval SDK Authoring

Build retrieval with the selected SDK's public models and retrievers. A standalone retrieval application does not require an Agent or ingestion pipeline.

## Discover the contract first

Inspect the application, dependencies, database/query conventions, existing tools/endpoints, and tests. Use `iat-toolkitdocs-setup` when needed to establish session-ready toolkitdocs. Discover the applicable Retrieval installation, configuration, core-components, and Known Issues pages from the configured IAT docs index. Read Service or Agent integration pages only for the selected boundary; read hybrid/cache guidance when requested.

For mutable API details, prefer version-applicable documentation and the selected installed SDK's models/runtime over older examples. If current docs are unavailable, explain the limitation and stop unless the user accepts it. Before choosing a repair for SDK failures, check applicable Known Issues.

When adding dependencies, read `~/.agents/skills/iat-agent-service-project-init/references/sdk-compatibility.md`. Reuse the application's package manager and environment. Reuse a suitable pinned Retrieval SDK. Select the latest supported compatible requirement only when adding or explicitly changing it, establishing the Python/source requirements; add Service or Agent SDK only when needed. Explain required dependency changes before installation, preserving existing SDK constraints. Reuse authorization covering those exact changes; otherwise obtain it. Missing packages do not prevent read-only discovery and requirements discussion. Do not claim SDK validation from unvalidated scaffolding.

For a read-only environment check, run the existing initializer through the selected project interpreter with `--check-only --sdk retrieval`. Its path is `~/.agents/skills/iat-agent-service-project-init/scripts/init-iat-agent-service-project.py` for standalone ORCA, or project-local `.agents/skills` under N4A. Repeat `--sdk service` or `--sdk agent` only for the selected integration. This checks public API imports/installed metadata and creates no scaffold; compatibility still comes from metadata and the package resolver. An approved fresh Poetry environment can use that helper's `--bootstrap-poetry --environment-only` with resolved requirements; preserve other managers and existing environments.

## Decide only what requirements leave open

Infer existing answers before asking. Resolve the minimum details that affect implementation:

- Input: query text needing embedding, or an already generated query vector; intended search/filter behavior and result count.
- Store: existing database/table or view, ID/content/score/metadata mappings, embedding model/dimensions/representation, and access-filter requirements. Use secret references rather than resolved credentials.
- Retrieval: a single query by default; concurrent sources, hybrid fusion, or cache only when required.
- Boundary: a standalone function/command, direct Agent tool, or Service endpoint. Prefer a direct tool for one application when ownership/access/lifecycle fit; prefer a service for shared consumers, independent operation, or a required API/access boundary. Explain the choice without forcing either architecture.
- Output and failures: result content/metadata, empty results, query errors, and how callers distinguish them. Determine whether the user wants placeholder-safe code or approved live execution; configuration alone does not authorize database/model calls.

For controller-managed work, use the approved application plan and recorded layout. Return material uncovered decisions to that controller instead of creating another orchestration or approval sequence.

## Implement the chosen path

- Use `RetrievalQueryConfig` with `IATRAGRetriever` for a single retrieval, awaiting `fetch_result_single_retrieval`. Keep SQL and mapping decisions explicit. The Retrieval SDK uses Python models, not an SDK-defined retrieval YAML schema; an existing application may load its own settings from YAML.
- Supply an initialized `iat_common.db.OracleDB` from the application's composition root. The retriever does not generate query embeddings: use the selected embedding provider and match the store contract when text input requires embedding.
- Bind query values through parameters. Resolve table/column identifiers from the approved store schema, not arbitrary request strings. Match SQL aliases to configured result columns, including score and every requested metadata column. When reading an ingestion-created table, inspect its schema rather than assuming default retrieval column names.
- Keep reusable retrieval logic separate from the HTTP/tool adapter only when it is actually shared. Avoid generic repositories, registries, or wrappers around one SDK call.
- For an existing API, preserve its adapter, dependency injection, and database ownership; adopt Service SDK only when the agreed architecture requires it. For a new IAT Service endpoint, use `iat-service-sdk-router-development` and `iat-service-sdk-app-wiring` (or `iat-service-sdk-new-service` for a new service). Use injected `self.db`; register request/response models and route arguments through SDK conventions.
- For an Agent retrieval tool, use `iat-agent-sdk-config-authoring` for tool registration and invocation. Align the registered argument schema's required fields and defaults with the callable, including HTTP adapters. Preserve the chosen runtime's context contract; Service request IDs do not automatically propagate Agent identity or authorization.
- Reuse existing clients where ownership permits. Define who creates and closes database/embedding clients, including error paths. Do not construct a database pool for every request or introduce module-import async initialization.

## Optional concurrent, hybrid, and cache paths

Recheck the selected SDK's actual contracts before implementing these paths:

- Concurrent retrieval needs a non-empty query list with unique, non-null source labels where tasks are keyed by source. Distinguish source failure from an empty successful result.
- Hybrid retrieval combines semantic and lexical results. Current fusion accepts exactly two lists. A cache hit may return a one-item tuple; bypass fusion in that case. Handle failed/`None` results explicitly before fusion and confirm normalization ranges and weighting.
- Current cache insertion uses `CacheInsertionQueryConfig` with `insert_query`, `search_query`, and `params`. A returned cache ID can represent a scheduled write; it is not evidence that persistence completed. Do not promise durable cache storage from scheduling alone.

Keep these choices in the application's existing configuration style and use current docs for version-sensitive fields rather than copying an older SDK README.

## Validate and hand off

Create or update the retrieval implementation, selected adapter, focused tests, and operational run/configuration guidance. Preserve unrelated files; no Agent/ingestion scaffold is needed for standalone retrieval.

Run checks in the project environment (`uv run`, `poetry run`, or the existing environment's equivalent):

1. Verify imports and instantiate the actual SDK query models with the generated settings. Model parsing alone does not prove SQL execution or result-column correctness.
2. Test the real retrieval-to-result mapping with a controlled database boundary, covering non-empty results, empty results, and query failures. Assert metadata and configured columns; mock external DB/model calls, not all retrieval behavior.
3. Test the selected tool/router adapter's input/output and dependency wiring. Invoke the actual registered tool with optional arguments omitted and supplied; verify the intended defaults reach retrieval or its endpoint. For HTTP failures, assert the expected status and confirm the intended backend failure was reached, so input validation cannot masquerade as a database failure. For changed optional behavior, exercise cache hit/miss and hybrid partial failures or fusion as applicable.
4. Check compatibility between query embeddings and the intended store. Without live access, report this as configuration evidence rather than a successful database query.
5. Document the selected dependency/environment, entrypoint or endpoint, store mappings, required non-secret settings/secret references, test command, and any unexecuted checks. Run live database/embedding/model checks only within explicit authorization.

Report static/model, unit/mocked, and live evidence separately. Do not substitute canned search results for the approved retrieval path.
