# Parser Context

Use this reference only when the user wants contextual retrieval, auto-captured document context, or a parser prompt.

## When To Use

Use parser context-generation only when the user explicitly wants one of these:

- contextual retrieval
- LLM-generated document context
- chunk enrichment from document-level context
- parser prompt or context prompt

Do not add it to ordinary ingestion pipelines by default.

## Required Artifacts

When enabled, generate or update:

- the ingestion YAML
- a separate context pipeline YAML for the prompt, graph, and LLM config

## Ingestion YAML Requirements

Add parser contextual embedding configuration that points to the context pipeline artifact used by the repo or task.

Also ensure the user-facing summary calls out:

- that contextual retrieval is enabled
- that chunk text will be augmented with generated context
- any required metadata or source prerequisites

## Context Pipeline Requirements

The separate context pipeline YAML should define:

- the LLM configuration
- the prompt used to generate retrieval-oriented document context
- the graph wiring between prompt and LLM

Keep the prompt retrieval-oriented, concise, and grounded in the source text.

## Validation Checklist

Before finishing:

- context pipeline YAML parses cleanly
- prompt, graph, and LLM sections are present
- ingestion YAML references the intended context pipeline artifact
- the approval summary explicitly mentions that parser context-generation was enabled
