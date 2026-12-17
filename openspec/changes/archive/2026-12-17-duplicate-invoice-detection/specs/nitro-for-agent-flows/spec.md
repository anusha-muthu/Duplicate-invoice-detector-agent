# Nitro for Agent Workflow Delta Spec

## ADDED Requirements

### Requirement: Local Invoice Review

The system SHALL offer a local browser demo that scans fictional invoices and supports lookups by submitted record ID, underlying invoice ID, invoice number, supplier ID, or supplier name. It SHALL clarify ambiguous targets and accept a target in the follow-up.

#### Scenario: Management review

- WHEN records share an invoice identifier, including a normalized invoice number where the underlying ID is absent
- THEN the system SHALL open or reuse a management-review case and explain all material differences.
- WHEN identifiers differ but supplier, date or billing period, amount, and currency match
- THEN the system SHALL open or reuse a possible-duplicate management-review case.
- AND date and amount tolerances SHALL be zero. Compare billing periods when both are present and dates otherwise. A matching amount alone SHALL be insufficient.

#### Scenario: Evidence, exposure, and disposition

- WHEN a reviewer inspects results
- THEN the system SHALL show the snapshot, matched, differing and missing fields, confidence, and additional unpaid exposure by currency with calculation evidence.
- AND it SHALL exclude ineligible amounts, account for one legitimate payable where settlement is unproven, and prevent double counting.
- WHEN a reviewer records a disposition
- THEN the system SHALL update the mock queue and timestamped audit history only, preserving notes and decisions across rescans.

### Requirement: Local Qwen and Live Proof

The IAT Agent SDK SHALL use the installed `qwen3:1.7b` model through Ollama's loopback-only OpenAI-compatible Chat Completions endpoint reachable from WSL2. Cloud inference and activation of deterministic mode are outside the approved design. Deterministic query handling remains a documented fallback.

#### Scenario: Successful local model requests

- WHEN the browser submits a full scan, invoice lookup, supplier lookup, or clarification follow-up to the local demo
- THEN live verification SHALL show a real Qwen tool invocation and a browser response grounded in the returned invoice records.

#### Scenario: Local model unavailable

- WHEN WSL2 cannot reach Ollama or local tool calling fails
- THEN the application SHALL surface the error and the workflow SHALL record the exact failure.
- AND live validation SHALL remain pending until a successful browser request proves the model and tool path.
