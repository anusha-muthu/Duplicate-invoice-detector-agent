# Evaluation Plan

Evaluation planning is required before Task Breakdown approval. Evaluation execution follows Validation approval and requires a separate user decision.

## Requirement Coverage

- Requirement ID and source: R01, requirements file and proposal acceptance 1–2, Local Invoice Review and Evidence scenarios
- User-visible assertion(s): Snapshot scan presents duplicate groups, conflict/missing evidence, recurring-charge exclusions, and currency-bucket exposure with eligible amounts and uncertainty.
- Golden case ID(s): GC01

- Requirement ID and source: R02, proposal acceptance 2–3 and Design Clarification
- User-visible assertion(s): Invoice targeting is scoped, ambiguity is resolved with a bare target, and management decisions persist through rescans with a UTC audit entry.
- Golden case ID(s): GC02

- Requirement ID and source: R03, proposal acceptance 3–4 and Local Qwen and Live Proof spec
- User-visible assertion(s): Supplier targeting returns only related evidence, and browser scan, invoice and supplier queries prove the real qwen3:1.7b → tool → grounded response path.
- Golden case ID(s): GC01, GC02, GC03

## Golden Test Cases

- Case ID: GC01
- Input fixture or payload source (use a redacted reference, never secrets): `resources/fixtures/invoices.json`, full synthetic snapshot including conflicting repeated IDs, eligible unpaid and paid rows, and recurring-charge examples.
- Runtime injection method (CLI stdin, HTTP request, SDK call, or UI action): In the live browser ask “Are there any supplier invoices that might have been submitted more than once?”
- Expected assertions: Repeated ID group is flagged despite conflict; unrelated recurring same-amount entries alone are excluded; known totals reconcile by currency; uncertain exposure is labeled; cases start pending.
- Rubric threshold: RC01 and RC03 pass.
- Live model/tool expectation (required, not required, or not applicable): Required; actual scan operation and grounded browser result.

- Case ID: GC02
- Input fixture or payload source (use a redacted reference, never secrets): `resources/fixtures/invoices.json`, a known case invoice and a second invoice identifier. Use published fictional IDs from the authored fixture.
- Runtime injection method (CLI stdin, HTTP request, SDK call, or UI action): In the live browser ask directly about the known invoice ID. Then ask an ambiguous question that mentions both identifiers, submit the known ID alone after the clarification, set its case Under review with a fictional note, and rescan.
- Expected assertions: Targeted response contains only linked records; clarification prompts before ambiguous lookup; bare follow-up resolves the selected ID; the same case keeps the status and shows timestamped history after rescan.
- Rubric threshold: RC02 and RC03 pass.
- Live model/tool expectation (required, not required, or not applicable): Required for the invoice query and rescan; clarification prompting and reviewer writes are checked separately.

- Case ID: GC03
- Input fixture or payload source (use a redacted reference, never secrets): `resources/fixtures/invoices.json`, a documented fictional supplier ID with matching cases plus unrelated suppliers.
- Runtime injection method (CLI stdin, HTTP request, SDK call, or UI action): In the live browser ask about possible duplicates for that supplier ID.
- Expected assertions: Results distinguish the supplier from unrelated records; returned groups preserve cross-supplier link evidence only when the target is related; claim, snapshot and displayed IDs reconcile with the real tool result.
- Rubric threshold: RC02 and RC03 pass.
- Live model/tool expectation (required, not required, or not applicable): Required; actual supplier operation and grounded browser result.

## Rubric Checks

- Criterion ID: RC01
- Pass/fail assertion or scoring threshold: Pass when classifications, included/excluded rows, status and totals match fixture-derived expectations. All assertions must pass.
- Evidence to capture (redacted response field, trace id, or artifact path): Snapshot ID, fictional record IDs, component eligibility and uncertainty, known subtotals by currency.
- Criterion ID: RC02
- Pass/fail assertion or scoring threshold: Pass when scoping, clarification, case reuse and audit updates match the case assertions. All assertions must pass.
- Evidence to capture (redacted response field, trace id, or artifact path): Selected target, relevant case IDs, review status, redacted note and UTC event time.
- Criterion ID: RC03
- Pass/fail assertion or scoring threshold: Each required operation has actual qwen3:1.7b invocation, correlated tool call and result, and grounded browser response. Any missing or ungrounded result fails.
- Evidence to capture (redacted response field, trace id, or artifact path): Request ID, tool-call ID, operation and arguments, model tag, returned record IDs and reconciled displayed claims.

## Runtime Checks

- Runtime surface: Real browser at `http://127.0.0.1:8000/` with the WSL app and Ollama local endpoint.
- Runtime command or request procedure: In WSL set `DUPLICATE_INVOICE_OLLAMA_URL` to the confirmed local HTTP URL for this process. Run `curl --noproxy '*' --fail --silent --show-error --connect-timeout 4 --max-time 8 "${DUPLICATE_INVOICE_OLLAMA_URL%/}/api/tags"` and confirm qwen3:1.7b is listed. Run `poetry run uvicorn services.app:app --host 127.0.0.1 --port 8000`, then perform the three browser cases.
- Expected response/trace evidence: Browser request correlation IDs link to the resolved model, actual tool calls and results for scan, invoice and supplier. If blocked, preserve exact sanitized failure and leave the required proof pending.
- Complete request-to-response flow: Browser question → local ASGI query → installed IAT Agent SDK → local qwen3:1.7b → typed invoice tool → structured results and grounded explanation → browser; reviewer action uses the distinct mock queue endpoint.
- Approved config path(s): `resources/agent-config.yaml`, using the approved repo layout and Ollama's loopback-only OpenAI-compatible endpoint.
- Required non-secret runtime override environment-variable names: `DUPLICATE_INVOICE_OLLAMA_URL` as an evaluation process override only.
- Required secret references (environment-variable or secret-manager reference names only): None planned.
- Auth/session preflight: Confirm reachable local Ollama with the exact tag and browser origin, and that the browser's clarification and review session can complete. Record unexpected auth failure as blocked_auth and handle through Nitro.
- Runtime-path attestation required: `mock_or_stub: false`

## File/Artifact Checks

- Check ID: FC01
- Path or artifact reference: `resources/agent-config.yaml`, `resources/fixtures/invoices.json`, `app_agents/lambdas/invoice_review.py`, `services/app.py`.
- Expected condition: Configuration loads and matches reviewed graph, one tool, and exact local provider; fixture has documented fictional inputs and snapshot; browser uses resulting service.
- Check ID: FC02
- Path or artifact reference: Mock queue state, redacted browser results and correlation evidence, and `validation/live_llm_proof.json` produced during Validation.
- Expected condition: Queue and audit history remain local; validation evidence covers live scan, invoice and supplier with no mock or fallback result; any blocked proof remains pending and trace evidence contains no secrets.
