# Live Local Qwen Evaluation

**Result:** FAILED

Evaluation ran through Chrome and the approved Poetry/IAT service with local Ollama `qwen3:1.7b`. Each query used live local mode. Chrome used an isolated fictional review queue. Cloud and deterministic query modes were inactive.

Toolkitdocs discovery succeeded, but the index fetch failed DNS. The approved configuration, installed runtime, local tag check, and observed model and tool calls established the runtime path.

## GC01 — passed

Full fictional invoice fixture.

- **GC01** — HTTP 200, request `30bbb7d31fb5472fb2aa0c9900c92ddd`, mode live local qwen3:1.7b, 14.194 s. Browser: Query complete.. Tool calls: `call_7r09k992` {'operation': 'scan', 'target': '', 'target_kind': ''}.
  - Snapshot `fictional-invoices-v1`, result rows R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16, cited R-01, R-02, R-03, R-04, R-05, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16.
  - Displayed EUR 120.25, USD 200.00, 3 uncertain component(s).

- PASS — repeated identifier with conflicting supplier/period/amount remains grouped.
- PASS — missing fields appear in comparison evidence.
- PASS — recurring rows R-06 and R-07 excluded from candidate groups.
- PASS — browser currency totals and uncertainty agree with fixture.
- PASS — paid and ineligible rows are excluded and only expected records counted.
- PASS — six cases start pending.
- PASS — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## GC02 — passed

Fictional invoices C-401 and A-101, bare C-401 follow-up, temporary review queue.

- **GC02.invoice** — HTTP 200, request `cd15aebcab864a96bd21fc2ad00e4f09`, mode live local qwen3:1.7b, 4.561 s. Browser: Query complete.. Tool calls: `call_yscvshiw` {'operation': 'invoice', 'target': 'C-401', 'target_kind': 'invoice_id'}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, R-09, cited R-08, R-09.
- **GC02.ambiguous** — HTTP 200, request `efa1a6966bad4d03a71299f6c3b77063`, mode live local qwen3:1.7b, 1.55 s. Browser: Which invoice should I look up? Enter its record ID, invoice ID, or invoice number.. Tool calls: none.
- **GC02.bare** — HTTP 200, request `d7a8477276154a87add9c045fee9a248`, mode live local qwen3:1.7b, 5.144 s. Browser: Query complete.. Tool calls: `call_i7wo3bgq` {'operation': 'invoice', 'target': 'C-401', 'target_kind': ''}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, R-09, cited R-08, R-09.
- **GC02.review** — {'mode': 'browser reviewer action', 'case_id': 'CASE-9afe2c3e7273e342', 'status': 'Under review', 'timestamp': '2026-12-17T08:00:03+00:00'}. Tool calls: none.
- **GC02.rescan** — HTTP 200, request `0a77c41217bb4757b2be483407bc3ae5`, mode live local qwen3:1.7b, 5.824 s. Browser: Query complete.. Tool calls: `call_yst1xau4` {'operation': 'scan', 'target': '', 'target_kind': ''}.
  - Snapshot `fictional-invoices-v1`, result rows R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16, cited R-01, R-02, R-03, R-04, R-05, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16.
  - Displayed EUR 120.25, USD 200.00, 3 uncertain component(s).
- **GC02.persistence** — {'mode': 'browser reviewer action', 'case_id': 'CASE-9afe2c3e7273e342', 'same_case_on_rescan': True, 'status_on_rescan': 'Under review', 'status_after_reload': True, 'note_present': True, 'audit_transition_present': True, 'timestamp': '2026-12-17T08:00:03+00:00', 'same_timestamp': True}. Tool calls: none.

- PASS — initial invoice query is limited to the two linked fixture records.
- PASS — ambiguity prompts before any invoice tool call.
- PASS — bare target resolves to linked C-401 records.
- PASS — review case and timestamped UTC audit persist after rescan and reload.
- PASS — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## GC03 — failed

Fictional supplier SUP-2.

- **GC03** — HTTP 502, request `27bff78adeca4f5ea761420347644933`, mode live local qwen3:1.7b, 8.181 s. Browser: The model response could not be verified against invoice evidence. Request 27bff78adeca4f5ea761420347644933.. Tool calls: `call_ztiao32g` {'operation': 'supplier', 'target': 'SUP-2', 'target_kind': 'supplier_id'}.
- Grounding rejection: The model did not cite records from the invoice tool result.
- The real supplier tool returned evidence and Qwen cited `R-08` and `R-09`, but its final outcome was `evidence` where the application contract requires `tool_result`. Chrome therefore displayed a grounding error instead of a grounded supplier result.

- FAIL — supplier lookup returns SUP-2 record and only related cross-supplier evidence.
- FAIL — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## File and artifact checks

- FC01 — passed. Approved YAML, fixture, adapter, and browser service files.
- FC02 — passed. Local review queue and approved live proof attestation.

- Same final Build — passed. Nine product, fixture, browser, and dependency hashes were compared before and after the three cases. The machine-readable record contains their SHA-256 values.

The machine-readable report contains redacted request, tool, citation, snapshot, exposure, and review evidence. Archive remains gated.

## Revision routing

Return GC03 and the recorded supplier outcome mismatch to Build for revision. Repeat Validation if the implementation changes, then rerun Evaluation.
