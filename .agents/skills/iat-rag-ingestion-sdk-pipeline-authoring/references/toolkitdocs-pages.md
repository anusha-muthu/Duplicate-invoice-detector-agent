# Toolkitdocs Pages

Fetch these pages from the IAT toolkitdocs source when building or updating an ingestion pipeline.

Start from the configured latest docs index:

```text
IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

Do not hardcode a pinned IAT docs version. Discover the current page URLs from the latest `llms.txt` index.

## Core pages

- latest `llms.txt`
- the current ingestion SDK setup or how-to page
- the current ingestion SDK configuration guide

## Validation and editor support

- the current configuration schema validator setup page

## Optional pages

Read these only when the user asks for the feature or seems unsure about the concept:

- Extend ingestion components:
  discover the current extend-ingestion-toolkit page from `llms.txt`
- Contextual metadata for embeddings and parser context generation:
  discover the current enrich-vector-embedding or contextual retrieval page from `llms.txt`
- Oracle Text lexical index:
  discover the current Oracle Text lexical index page from `llms.txt`

## Minimum fetch sequence

1. Fetch `llms.txt` to confirm the active versioned doc set.
2. Fetch the ingestion setup how-to for the end-to-end flow and entrypoint pattern.
3. Fetch the ingestion configuration guide for the schema details.
4. Fetch the schema-validator setup page when naming files or adding editor validation support.
5. Fetch the contextual retrieval page when the request mentions parser prompts, auto-captured context, or contextual retrieval.
