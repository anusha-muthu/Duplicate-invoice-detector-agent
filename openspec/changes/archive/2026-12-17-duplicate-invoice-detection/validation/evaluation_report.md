# Formal Evaluation — Local Qwen

**Result:** PASSED

This records the user-authorized Formal Evaluation using the existing three-case live Chrome replay on the validated final Build. The model and browser were not rerun for this report. The principal evidence is the final all-case replay after the comparison guard, with correlation against the raw provider, tool, and grounding trace.

All recorded queries used local Ollama `qwen3:1.7b` through the production Poetry/IAT service in Chrome. The review was a separate browser interaction on an isolated fictional queue. Cloud and deterministic query modes and model stubs were inactive.

[Final Chrome replay and timing table](../build/artifacts/common-finalization.md#final-replay-after-the-comparison-guard), [recorded browser results](../build/artifacts/common-finalization-final-golden-result.json), [provider and tool trace](../build/artifacts/common-finalization-final-golden-trace.jsonl), and [approved Validation proof](live_llm_proof.json).

## GC01 — passed

Full fictional invoice fixture.

- **GC01** — HTTP 200, request `71b3456319124dbea15858f8085f0480`, mode live local qwen3:1.7b, 7.847 s. Browser: Query complete.. Tool calls: `call_mhnueblu` {'operation': 'scan', 'target': '', 'target_kind': ''}.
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

- **GC02.invoice** — HTTP 200, request `cb924b7617034915ba8fb2ca5a93a322`, mode live local qwen3:1.7b, 4.569 s. Browser: Query complete.. Tool calls: `call_syrhha8n` {'target': 'C-401', 'target_kind': 'invoice_id', 'operation': 'invoice'}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, R-09, cited R-08, R-09.
- **GC02.ambiguous** — HTTP 200, request `cfedb91f99af4e1db625eab9085b7ff2`, mode live local qwen3:1.7b, 1.282 s. Browser: Which invoice should I look up? Enter its record ID, invoice ID, or invoice number.. Tool calls: none.
- **GC02.bare** — HTTP 200, request `b02cd6faf25f4dfab25e40cbb0e27655`, mode live local qwen3:1.7b, 5.612 s. Browser: Query complete.. Tool calls: `call_0u5ls8nk` {'target': 'C-401', 'target_kind': '', 'operation': 'invoice'}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, R-09, cited R-08, R-09.
- **GC02.review** — {'mode': 'browser reviewer action', 'case_id': 'CASE-9afe2c3e7273e342', 'status': 'Under review', 'timestamp': '2026-12-17T08:13:22+00:00'}. Tool calls: none.
- **GC02.rescan** — HTTP 200, request `ff8f58133e8d49fdadf4c722f1b09456`, mode live local qwen3:1.7b, 5.347 s. Browser: Query complete.. Tool calls: `call_w27mlo64` {'operation': 'scan', 'target': '', 'target_kind': ''}.
  - Snapshot `fictional-invoices-v1`, result rows R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16, cited R-01, R-02, R-03, R-04, R-05, R-08, R-09, R-10, R-11, R-12, R-13, R-14, R-15, R-16.
  - Displayed EUR 120.25, USD 200.00, 3 uncertain component(s).
- **GC02.persistence** — {'mode': 'browser reviewer action', 'case_id': 'CASE-9afe2c3e7273e342', 'same_case_on_rescan': True, 'status_on_rescan': 'Under review', 'status_after_reload': True, 'note_present': True, 'audit_transition_present': True, 'timestamp': '2026-12-17T08:13:22+00:00', 'same_timestamp': True}. Tool calls: none.

- PASS — initial invoice query is limited to the two linked fixture records.
- PASS — ambiguity prompts before any invoice tool call.
- PASS — bare target resolves to linked C-401 records.
- PASS — review case and timestamped UTC audit persist after rescan and reload.
- PASS — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## GC03 — passed

Fictional supplier SUP-2.

- **GC03** — HTTP 200, request `33148bfd73ce4c10a2053a4271b096fb`, mode live local qwen3:1.7b, 2.825 s. Browser: Query complete.. Tool calls: `call_peycdv1m` {'operation': 'supplier', 'target': 'SUP-2', 'target_kind': 'supplier_id'}.
  - Snapshot `fictional-invoices-v1`, result rows R-08, cited R-08, R-09.

- PASS — supplier lookup returns SUP-2 record and only related cross-supplier evidence.
- PASS — Every required model turn uses a correlated genuine local tool call with grounded Chrome evidence.

## File and artifact checks

- FC01 — passed. Approved YAML, fixture, adapter, and browser service files.
- FC02 — passed. Local review queue and approved live proof attestation.

- Same final Build — passed. All nine current product, fixture, browser, and dependency hashes match both the final all-case replay and approved Validation proof. The machine-readable record contains their SHA-256 values.

The machine-readable report contains redacted request, tool, citation, snapshot, exposure, and review evidence. Archive remains gated.
