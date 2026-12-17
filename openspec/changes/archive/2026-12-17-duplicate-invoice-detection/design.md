# Duplicate Invoice Detection Design

Status: ready for design review

## Overview

A loopback-only browser demo in WSL2 lets finance reviewers scan a fictional invoice snapshot, look up an invoice or supplier, and make a disposition in a persistent mock review queue. The design uses IAT Agent SDK 3.1.0 with the installed local Ollama model `qwen3:1.7b`. The model selects the invoice tool and explains its results. Python rules produce the authoritative candidate, risk, and queue data. WSL can reach Ollama and Ollama advertises tool calling for this tag. The approved BYO_LLM transport uses Ollama's loopback-only OpenAI-compatible Chat Completions endpoint through the installed SDK client. Live browser tool-call verification remains pending.

## Requirements Mapping

| Requirement | Design |
| --- | --- |
| Scan, invoice lookup, supplier lookup, clarification | One browser query endpoint, one local model, and one typed invoice tool. Keep a pending clarification in the current browser interaction. |
| Identifier rules, possible matches, and recurring charges | Compare normalized fixture fields with exact period or date and amount rules. Record the rule and matched, conflicting, and missing values. |
| Explainable exposure | Use decimal amounts, status eligibility, one legitimate baseline where applicable, and record-level deduplication. Expose uncertainty alongside currency totals. |
| Mock management review | Upsert stable cases and expose explicit reviewer actions with timestamped audit history. |
| Local Qwen and grounded browser results | Use an explicit local Ollama endpoint and the actual tool events for verification. Surface failures and keep deterministic mode documented without activating it. |

## Architecture

Use a small same-origin ASGI service with a static browser page. Start it from the repo root using Poetry and bind it to `127.0.0.1`. The proposed launch command is `poetry run uvicorn services.app:app --host 127.0.0.1 --port 8000`. Build will verify it from WSL2.

| Planned path | Responsibility |
| --- | --- |
| `services/app.py`, `services/static/` | Browser entrypoint, query and review API, and user interaction. Own the SDK pipeline lifecycle in the asynchronous app lifespan. |
| `services/invoices.py`, `services/review_queue.py` | Pure matching and exposure rules, plus mock queue persistence. |
| `app_agents/lambdas/invoice_review.py` | Thin IAT tool adapter over the invoice rules. |
| `resources/agent-config.yaml`, `resources/fixtures/invoices.json` | Agent configuration and versioned fictional invoice snapshot. |
| `tests/` | Deterministic rule, API, and evidence checks. |

The browser sends a question to `POST /api/query`. The service invokes the SDK pipeline with request-local state. The SDK agent calls the read-only invoice tool. On an accepted result, the service upserts the returned candidates into the mock queue and returns the model's explanation with structured tool evidence. The browser renders financial values, record IDs, confidence, and case status from the tool and queue payload. It escapes all question, note, and model text.

The starting screen contains a question field, an example query, and an action to run it. Results show the snapshot, group count, and estimated exposure by currency. A queue view lists the case ID, supplier, invoice references, amounts and currencies, confidence, review team, and status. A case opens a side-by-side comparison with explicit text for differences, missing values, and the calculation. Reviewer actions submit a status and optional note through a separate review endpoint. Queue and case reads remain available when Ollama is unavailable.

## Graph Quality

The graph intentionally has one straight-through REACT agent node. Its built-in tool loop handles tool selection and the result turn. The tool adapter is callable by the agent and adds no graph node. The tool schema limits operation to scan, invoice, or supplier. For successful scan, invoice, and supplier calls, model middleware sends Qwen a compact copy of the matched evidence with the snapshot, evidence status, and citation IDs. Explicit comparisons keep lookup available while named invoice targets lack evidence, then use the same finalization turn. The tool boundary and final answer check reject unrelated lookup operations and incomplete evidence for named targets. The final evidence turn offers no tools and requests Ollama JSON Schema with outcome `tool_result` and citations restricted to IDs in the actual tool result. The adapter rejects any unexpected finalization tool calls before dispatch. When an invoice turn presents multiple alternatives without an explicit comparison, the middleware asks live Qwen for structured clarification with no tools available and rejects unexpected tool calls before dispatch. The graph retains the complete original tool message for strict grounding and browser rendering. The browser and service carry clarification state and reviewer actions outside graph execution. This design needs no router, second agent, checkpointer, persistent chat memory, or separate tool server.

## Preliminary Agent SDK Configuration

The installed SDK's BYO LLM and LambdaConfig definitions support the provider and tool wiring below. The earlier toolkitdocs lookup confirmed Ollama support. Toolkitdocs source discovery succeeded during Design and the model tag revision. The latest documentation fetch returned a DNS error. The installed IAT skills and Agent SDK 3.1.0 source were used to check the configuration shape. [IAT Agent SDK model configuration](https://iip.oraclecorp.com/docs/iat/v26.11.0/libraries/agent-sdk/how-to/byo-llm/index.html.md)

```yaml
# Build validates SDK syntax and tool schema against Agent SDK 3.1.0.
# Keep the reviewed graph topology and single tool binding.
chain_type: LANG_GRAPH_V2

llms:
  local_qwen:
    llm_type: BYO_LLM
    provider: openai
    model: "qwen3:1.7b"
    endpoint: "$DUPLICATE_INVOICE_OLLAMA_URL" # The loader appends /v1 after validating the loopback origin.
    api_key: ollama
    timeout: 90
    max_retries: 0
    model_kwargs:
      temperature: 0
      max_tokens: 768
      reasoning_effort: "none"
      use_responses_api: false
      openai_proxy: ""

prompts:
  invoice_prompt:
    prompt_type: ROLE_PROMPT
    prompt_order: [SYSTEM, PLACEHOLDER]
    prompt_snippets:
      SYSTEM: >-
        Help finance reviewers find potential duplicate invoices.
        Use invoice_review for scans and lookups. For a full snapshot scan,
        use {{"operation":"scan","target":"","target_kind":""}}.
        Clarify an ambiguous target.
        Use only the tool result as evidence. Cite the returned record IDs
        and explain the relevant match, conflict, or absence of candidates.
        Management records the disposition. Describe the demo scope for
        requests outside invoice duplicate review.
      PLACEHOLDER: "{messages}"

lambdas:
  invoice_review:
    name: invoice_review
    description: >-
      Read fictional invoice evidence. Use scan for the snapshot, invoice
      for a record ID, invoice ID or number, and supplier for an ID or name.
    lambda_class: app_agents.lambdas.invoice_review.InvoiceReview
    lambda_schema:
      members_annotations:
        operation: app_agents.lambdas.invoice_review.InvoiceOperation
        target: str
        target_kind: str

agents:
  invoice_agent:
    agent_type: REACT
    llm: local_qwen
    prompt: invoice_prompt
    tools: [invoice_review]
    agent_kwargs:
      middleware:
        - middleware_class: app_agents.lambdas.invoice_review.CompactInvoiceScan

graphs:
  duplicate_invoice_review:
    primary:
      start: [invoice_agent]
      invoice_agent: [end]

graph_states:
  duplicate_invoice_review:
    primary:
      name: InvoiceReviewState
      members_annotations:
        messages: "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]"
```

The approved graph and tool binding form the Build contract. Build validates ConfigCrate loading, label references, adapter argument types, environment resolution, invocation, and actual tool messages. Build may refine SDK syntax and non-material configuration details. A node, route, tool topology, or orchestration change requires a Design or Task Breakdown revision.

## Graph Mermaid Diagram

```mermaid
flowchart TD
    graph_start((start)) --> node_invoice_agent["invoice_agent"]
    node_invoice_agent --> graph_end((end))
```

## Data And State

**Invoice fixture.** Include a snapshot ID and a list of fictional records. Each record has a unique `record_id`, optional `invoice_id`, `invoice_number`, supplier ID and name, invoice date, optional billing period, decimal amount, currency, and accounting status. Dates and periods use documented ISO forms. Preserve display values and mark missing fields explicitly. The fixture covers a clean repeated ID, a repeated ID across suppliers with conflicting amounts or currencies, distinct IDs that qualify, recurring charges, a missing field, a valid paid record paired with an eligible unpaid record, voided and ineligible rows, and suppliers that share a display name.

**Matching and evidence.**

1. Build an exact identifier from a trimmed, case-normalized underlying invoice ID, or from the invoice number with safe separators normalized when the ID is absent. Keep record IDs and invoice numbers independently searchable. Group all records with the same chosen identifier and use **Duplicate detected — pending management review**, even when their other fields conflict.
2. For different identifiers, require proven supplier identity, exact period when both have periods or exact invoice date otherwise, equal decimal amount, and equal currency. Use supplier ID when available. An exact normalized supplier name can resolve a missing supplier ID only when the fixture makes that mapping unambiguous. Conflicting supplier IDs, unknown identity, or a missing required match field prevent a possible-match link. Compare with zero date and amount tolerance.
3. Form possible groups from connected qualifying record pairs. Preserve the links so an indirect grouping never appears as proof of a direct pairwise match. A group can overlap a repeated-ID case. Display only the related cases and counterpart records in a targeted lookup. For each group present the supporting links, raw fields, rule, differences, and missing values with **Possible duplicate — management review required** when applicable.
4. Use high confidence for repeated identifiers with complete, consistent evidence, and moderate confidence for fully supported possible matches or repeated-ID groups with missing supporting data. Use low confidence for repeated-ID groups with material conflicts or possible groups whose links do not support all record pairs. Confidence describes the strength of evidence. The review status depends on the review queue.

**Exposure.** Use only eligible unpaid records with a valid currency and positive decimal amount. A valid paid record can establish settlement for a consistent same-currency obligation but its amount contributes zero to additional unpaid exposure. With one established obligation and no qualifying paid record, reserve one expected legitimate payable. Choose the baseline by earliest reliable invoice date, then stable record ID, and show the choice and eligible rows counted. Voided and other ineligible records contribute zero and cannot establish settlement. An unknown status, unresolvable payable amount, or conflicts that make the obligation or currency uncertain yield an unavailable estimate for the affected component. Partition the linked evidence into components for aggregation, count each eligible record at most once, and preserve each case's links. Where overlapping evidence leaves the number of obligations ambiguous, show the component as uncertain and exclude it from the numeric subtotal instead of summing competing case estimates. Display known subtotals by currency and the count and reason for uncertain components. No cross-currency conversion applies.

**Mock queue.** Derive a stable case key from the matching rule and sorted source record IDs, with the repeated identifier included for its case type. Show the source snapshot in the case evidence. On a repeat scan update evidence for existing keys and preserve the status and audit history. A detected case starts **Pending management review** and is assigned to **Finance Management**. The reviewer can set **Under review**, **Confirmed duplicate**, or **Misclassified by the agent**, with an optional note. Store cases and events in local JSON outside the static and fixture directories. Serialize read-modify-write operations in the demo's single process and write by atomic replacement. Check the case's review revision on updates so a stale tab cannot overwrite a decision. Each explicit transition records case ID, prior and new status, optional note, and UTC timestamp. Review writes affect mock state only.

**Clarification.** The tool returns typed outcomes for evidence, no related candidates, missing record or supplier, ambiguous target, and invalid arguments. If the question names multiple choices without requesting a comparison, ask which one to check before a targeted lookup. For ambiguous names carry a bounded pending lookup type and canonical choices in the current browser interaction and accept a bare ID or name on the next turn. Include the pending invoice or supplier lookup type with that target in the message to the model. Explicit comparison requests may perform one targeted read per invoice through the same tool. Only the submitted user query and necessary clarification state enter the graph.

## Tooling And Integrations

- Use one local tool with `scan`, `invoice`, and `supplier` operations. The service validates arguments, canonicalizes lookup targets, and scopes records. Use blank target fields for scans and validate allowed target kinds before looking up invoices or suppliers. Keep queue mutations outside the tool and agent call surface.
- Use IAT Agent SDK 3.1.0's existing `BYO_LLM` OpenAI-compatible client against Ollama's local `/v1/chat/completions` API. Ollama ignores the local `ollama` API key placeholder and uses its own configured context size. The approved path uses the existing dependency set.
- Set `DUPLICATE_INVOICE_OLLAMA_URL` to the verified WSL loopback endpoint `http://127.0.0.1:11434` and use the exact installed tag `qwen3:1.7b`. The loader validates the loopback HTTP origin and appends `/v1`. The backend connects directly without proxying or following redirects. Cloud models remain inactive.
- Use the pipeline result's actual assistant and tool messages to correlate the model tool request with the operation, lookup target, and structured result. A recognized scan or lookup with no successful invoice tool response is a query error. The browser renders factual rows and money directly from the tool result and surfaces a grounding error if a model reply cites records outside that result.
- Document deterministic query handling as an inactive fallback. The approved demo has no automatic switch.

## Error Handling

Show progress while the request runs. Present an empty result with the snapshot or the targeted object, distinguish missing targets, and display choices for ambiguity. Provide retryable feedback if Ollama is unreachable or times out. A connection, authentication, tool execution, or result-shape failure produces an error rather than an empty result. Record the exact sanitized diagnostic in local evidence, distinguish auth errors from transport or tool failures, and preserve existing queue cases. An invalid or stale review update leaves the queue unchanged and instructs the reviewer to refresh. Ordinary browser results and audit controls use accessible text labels and keyboard focus.

## Validation Strategy

Live LLM proof: required

| Check | Status after compatibility endpoint approval |
| --- | --- |
| WSL to local Ollama | **Verified.** `http://127.0.0.1:11434/api/tags` lists installed `qwen3:1.7b` as a local model and includes `tools` in its capabilities. |
| Local compatibility endpoint | **Verified for metadata.** Ollama's `/v1/models` lists `qwen3:1.7b`. The native provider dependency is outside the approved transport. |
| Browser to IAT to Qwen to invoice tool to browser | **Verified for the four query scenarios.** Chrome recorded actual full-scan, invoice, supplier, and clarification follow-up tool calls and grounded displayed results. |

First run deterministic fixture and API checks for identifier conflicts, threshold boundaries, recurring charges, unknown values, duplicate-group overlap, paid and ineligible statuses, per-currency exposure, targeted lookup, ambiguity, empty and not-found results, and queue reuse and audit persistence. Verify browser loading, error, empty, clarification, and review states. Use `poetry run` for SDK checks. Unit and configuration checks can show readiness of their own surfaces.

For live proof, record a successful WSL probe to the configured local Ollama endpoint and confirmation that it serves `qwen3:1.7b`. Use the real browser entrypoint to submit a full scan, a fixture invoice lookup, and a fixture supplier lookup. For each browser request capture a request correlation ID, resolved local model tag, actual model tool-call ID and typed arguments, matching tool result IDs, snapshot, and the displayed response. Verify the explanation's identifiers and material claims against tool results. Exercise a clarification round trip with a bare target. Mark model validation complete only after successful real tool invocation and grounded browser response for the required operations.

If connectivity is blocked, preserve the exact connection error and mark the live checks pending. Record distinct failures for missing local configuration, unavailable model, authentication failure, missing tool invocation, tool failure, and ungrounded output in the validation report and `validation/live_llm_proof.json` when Validation runs. For explicit auth failures classify `blocked_auth`. A direct service call, mocked model, or static YAML check cannot satisfy live proof. Future Evaluation runs through the same browser after Nitro Validation approval.

## Risks And Tradeoffs

- Exact date and amount rules make decisions reproducible and may miss near matches. Explain the tolerance and show which date basis was used.
- A conflicted identifier remains reviewable even when the evidence cannot support a numeric exposure estimate.
- Live validation depends on reliable invoice tool calls from `qwen3:1.7b` through the browser workflow.

## Open Questions

- Live browser behavior with `qwen3:1.7b` remains pending until all required cases pass.
