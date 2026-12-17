# Live Local Qwen Evaluation

**Result:** FAILED

Evaluation ran through Chrome and the approved Poetry/IAT service with local Ollama `qwen3:1.7b`. Each query used live local mode. Chrome used an isolated fictional review queue. The review write and audit checks were blocked when the required C-401 case did not materialize. Cloud and deterministic query modes were inactive.

Toolkitdocs discovery succeeded, but the index fetch failed DNS. The approved configuration, installed runtime, local tag check, and observed model and tool calls established the runtime path.

## GC01 — failed

Full fictional invoice fixture.

- **GC01** — HTTP 503, request `3f47b328e2aa473cace3c6807d650cd6`, mode live local qwen3:1.7b, 91.934 s. Browser: The local Ollama model could not complete the request. Check the endpoint and try again. Request 3f47b328e2aa473cace3c6807d650cd6.. Tool calls: none.
- Local model request failed with `APITimeoutError`; provider stage seconds: [90.048].

The unsuccessful request or missing prerequisite left its dependent assertions unverified.

- FAIL — repeated identifier with conflicting supplier/period/amount remains grouped.
- FAIL — missing fields appear in comparison evidence.
- FAIL — recurring rows R-06 and R-07 excluded from candidate groups.
- FAIL — browser currency totals and uncertainty agree with fixture.
- FAIL — paid and ineligible rows are excluded and only expected records counted.
- FAIL — six cases start pending.
- FAIL — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## GC02 — failed

Fictional invoices C-401 and A-101, bare C-401 follow-up, temporary review queue.

- **GC02.invoice** — HTTP 503, request `ac19d967b24b4a7cbe682d6ca51c2f1b`, mode live local qwen3:1.7b, 90.265 s. Browser: The local Ollama model could not complete the request. Check the endpoint and try again. Request ac19d967b24b4a7cbe682d6ca51c2f1b.. Tool calls: none.
- Local model request failed with `APITimeoutError`; provider stage seconds: [90.012].
- **GC02.ambiguous** — HTTP 502, request `af7750a3ad374a20ba325ac292d8c74d`, mode live local qwen3:1.7b, 264.598 s. Browser: The model response could not be verified against invoice evidence. Request af7750a3ad374a20ba325ac292d8c74d.. Tool calls: `call_b780n7y9` {'operation': 'clarify_invoice', 'target': '', 'target_kind': ''}, `call_4kmr5z4u` {'operation': 'invoice', 'target': '', 'target_kind': ''}, `call_30bqaunk` {'operation': 'clarify_invoice', 'target': '', 'target_kind': ''}, `call_d9b8wcad` {'operation': 'invoice', 'target': 'A-101', 'target_kind': 'invoice_id'}.
- Original ambiguity request exceeded the 225-second browser wait and then completed HTTP 502. The attempted rescan click during the busy period did not dispatch a request.
- Grounding rejection: The invoice tool response did not match a successful model tool call.
  - SDK rejected tool call `call_b780n7y9`: operation: Input should be 'scan', 'invoice' or 'supplier'.
  - SDK rejected tool call `call_30bqaunk`: operation: Input should be 'scan', 'invoice' or 'supplier'.
- **GC02.bare** — {'status': 'blocked', 'reason': 'No genuine invoice clarification prompt', 'mode': 'not executed; prerequisite unavailable'}. Tool calls: none.
- **GC02.review** — {'mode': 'local reviewer action, no model call', 'status': 'blocked', 'reason': 'No genuine C-401 case created in the browser queue'}. Tool calls: none.
- **GC02.rescan** — {'status': 'blocked', 'reason': 'No saved review to rescan, and browser did not dispatch the click while the earlier query was still running.', 'mode': 'not executed; prerequisite unavailable'}. Tool calls: none.
- **GC02.persistence** — {'status': 'blocked', 'reason': 'Review was not saved', 'mode': 'local reviewer action, no model call'}. Tool calls: none.
- **GC02.independent_scan** — HTTP 200, request `0d0c969ac2a641889685d44ab9b8ec1a`, mode live local qwen3:1.7b, 47.444 s. Browser: Query complete.. Tool calls: `call_pqaaaytx` {'operation': 'scan', 'target': '', 'target_kind': ''}.
- Standalone scan in a fresh isolated browser session. It cannot verify rescan persistence because no review could be saved in the original case.
  - Snapshot `fictional-invoices-v1`, result rows R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16, cited R-01, R-02, R-03, R-04, R-05, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16.
  - Chrome verified 6 candidate groups, EUR 120.25, USD 200.00, and 3 uncertain components.

The unsuccessful request or missing prerequisite left its dependent assertions unverified.

- FAIL — initial invoice query is limited to the two linked fixture records.
- FAIL — ambiguity prompts before any invoice tool call.
- FAIL — bare target resolves to linked C-401 records.
- FAIL — review case and timestamped UTC audit persist after rescan and reload.
- FAIL — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## GC03 — passed

Fictional supplier SUP-2.

- **GC03** — HTTP 200, request `ceae8278ef2f4154928882e38026682f`, mode live local qwen3:1.7b, 44.791 s. Browser: Query complete.. Tool calls: `call_fdk74d3g` {'operation': 'supplier', 'target': 'SUP-2', 'target_kind': 'supplier_id'}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, cited R-08, R-09.

- PASS — supplier lookup returns SUP-2 record and only related cross-supplier evidence.
- PASS — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## File and artifact checks

- FC01 — passed. Approved YAML, fixture, adapter, and browser service files.
- FC02 — passed. Local review queue and approved live proof attestation.

The machine-readable report contains redacted request, tool, citation, snapshot, exposure, and review evidence. Archive remains gated.

## Revision routing

Route the failed runtime and clarification behavior to Build. Investigate the local model deadline for the approved scan and direct lookup prompts, and the ambiguity turn that attempted an invalid tool operation and performed a lookup before clarification. Repeat Validation if the implementation changes, then rerun Evaluation.
