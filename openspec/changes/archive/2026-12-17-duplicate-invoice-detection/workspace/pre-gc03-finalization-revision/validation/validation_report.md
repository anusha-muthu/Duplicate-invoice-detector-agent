# Validation report

**VALIDATION_PASSED.** GC01 and GC02 passed on the revised live local path. The prior GC03 pass is preserved as historical evidence. User approval of this Validation gate is pending.

## Static, SDK, and offline checks

- All six Build tasks are complete. The task graph, coverage, Build results, and approved scope support the revised evidence, and Build reports no active blockers.
- All 21 tests passed through the locked Poetry environment. The suite covers rules, evidence and exposure, queue and audit persistence, API behavior, clarification, and strict rejection of invalid tool output and citations. These tests provide offline evidence.
- `poetry check --lock` passed. The manifest and lock digests match the recorded original values. Installed IAT Agent SDK 3.1.0 instantiated the approved `start → invoice_agent → end` graph with one invoice agent, one invoice tool, and request-local messages. The operation enum contains exactly scan, invoice, and supplier.
- The sole configured model is local `qwen3:1.7b` at `http://127.0.0.1:11434/v1`. The SDK timeout remains 90 seconds; the recorded browser watchdog remains 225 seconds. The observed requests used `reasoning_effort: none`, local inference, and the live tool path. Cloud and deterministic fallback were inactive.
- Toolkitdocs source discovery succeeded, but fetching the current IAT index failed with `[Errno -2] Name or service not known`. Verification used the installed SDK schema and implementation, graph compilation, and the captured provider exchanges.

## Chrome and provider evidence

| Check | Browser time | Request | Tool call | Result |
| --- | ---: | --- | --- | --- |
| GC01 cold scan | 13.929 s | `2dda9640207b47bab0804c80adbee197` | `call_niy6bm4n` | HTTP 200. Six pending cases, EUR 120.25, USD 200.00, and three uncertain components. |
| GC02 direct invoice | 4.557 s | `fa98f5af2b6e4415a76eb34ee9c1b7c4` | `call_1txmwoer` | HTTP 200. C-401 grounded in R-08 and R-09. |
| GC02 ambiguity | 1.267 s | `e346335a76474505939284f9f8886151` | None | HTTP 200. Qwen returned `clarify_invoice` with no citations; Chrome displayed the prompt to choose. |
| GC02 bare C-401 | 5.067 s | `c71bc375e0c24576b6a120126c407bd6` | `call_p0cfww3d` | HTTP 200. Invoice lookup grounded in R-08 and R-09. |
| GC02 grounded rescan | 6.124 s | `3b79f22573304ad3abf8a9195ecbc628` | `call_h2od6ndo` | HTTP 200. Same six case IDs and exposure totals. |
| GC03 supplier | Historical 44.791 s | `ceae8278ef2f4154928882e38026682f` | `call_fdk74d3g` | Prior HTTP 200. Preserved from the approved earlier Evaluation, outside the rerun scope. |

The ambiguity provider call advertised zero tools. The model emitted zero tool calls, the trace shows zero tool dispatches, and the recorded queue evidence shows no mutation. The next request resolved bare C-401 through a genuine invoice tool call. For the scan, rescan, and both invoice lookups, the model-facing schema limited citations to IDs from the actual matching result. The raw original results retained complete cases and invoice records, and the grounding events matched the recorded call IDs and supported citations.

Chrome saved **Under review** with the fictional note on `CASE-9afe2c3e7273e342`. The case, status, note, audit transition, and UTC timestamp `2026-12-17T07:45:59+00:00` persisted through the live rescan and browser reload.

[Build timing and browser evidence](../build/artifacts/gc01-gc02-revision.md) · [Machine-readable live proof](live_llm_proof.json) · [Prior GC03 report](../workspace/pre-gc01-gc02-revision/validation/evaluation_report.md#gc03--passed)

## Python simplicity

The revised middleware selects the request shape before calling the existing model handler. It asks live Qwen to clarify ambiguity, validates unexpected calls before dispatch, and restricts evidence citations using the existing structured-response binding. It retains the original tool message and existing grounding checks. The module uses the approved agent loop and requires no additional agent, graph route, model, or duplicate invoice rules. The loopback service and reviewer actions continue to use the existing client and queue lifecycle. No simplicity revision is required.
