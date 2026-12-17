# Validation report

**REVISIONS_REQUIRED.** Live Chrome evidence passed all three golden cases. An independent comparison check found a blocking behavior outside those goldens. Route the repair to Build before requesting Validation approval.

## Deterministic checks

- The 22 Poetry tests and lock check passed. All nine recorded product, fixture, browser, and dependency SHA-256 digests matched the current files.
- Installed IAT Agent SDK 3.1.0 and langchain-openai 1.5.0 compiled the approved `start → invoice_agent → end` graph with one read-only `invoice_review` tool. The operation enum contains scan, invoice, and supplier. The sole model is local `qwen3:1.7b` at `http://127.0.0.1:11434/v1` with the existing 90-second SDK timeout. Cloud and deterministic modes stayed inactive.
- Toolkitdocs source discovery succeeded, but fetching the index failed with DNS error `[Errno -2] Name or service not known`. The installed SDK and trace verified the configuration and message bindings.
- The focused supplier pass and all-case Build replay supply non-mock runtime proof. Offline tests and the independently compiled graph are separate evidence.

## Live Chrome replay

| Check | Request | Tool call | Result |
| --- | --- | --- | --- |
| Focused SUP-2 | `e0af026bf4b3458190912248234e3314` | `call_8bvdgo5x` | HTTP 200 in 6.362 s. Direct R-08 and linked R-09 grounded in the complete original supplier result. |
| GC01 scan | `b1a87ec7652e48ca81f3bfbd7bd74ef0` | `call_i9lx8mkw` | HTTP 200 in 8.103 s. Six groups, EUR 120.25 and USD 200.00, three uncertain components. |
| GC02 invoice | `d652c2ccca7b407b948923d27e677fdd` | `call_qkgrgjai` | HTTP 200 in 4.812 s. C-401 cited R-08 and R-09. |
| GC02 ambiguity | `0a90d847606142c5a884fcf939c977c1` | None | HTTP 200 in 1.536 s. No advertised tools, tool dispatch, citations, or queue write. |
| GC02 bare identifier | `40074b163d93411b97ff9914cfbe1abc` | `call_bu95t309` | HTTP 200 in 5.331 s. C-401 cited R-08 and R-09. |
| GC02 rescan | `dd2632b658c54dd397a1b87f6a38ea35` | `call_246fj9e1` | HTTP 200 in 5.323 s. Six stable case IDs and the same totals. |
| GC03 supplier | `848d8af23473490cb17780169a1ef0f8` | `call_m1zj9y8m` | HTTP 200 in 4.069 s. Real SUP-2 lookup with direct R-08 and linked R-09. |

Each captured finalization request offered zero tools and a strict schema requiring `tool_result`. Accepted cited IDs were present in the corresponding complete tool results. Chrome retained `CASE-9afe2c3e7273e342` under review with its note, audit transition, and UTC timestamp `2026-12-17T08:05:41+00:00` after rescan and reload. [Build replay](../build/artifacts/common-finalization.md) · [Live proof](live_llm_proof.json)

## Blocking finding

`finding_001`. The approved design says an explicit comparison keeps lookup available while requested invoice targets lack evidence. A deterministic SDK request containing the question `Compare A-101 and C-401.` and only a genuine SUP-2 result produced zero bound tools. The following reply `{"outcome":"tool_result","record_ids":["R-08","R-09"]}` also passed grounding. Neither requested invoice was looked up. The comparison check currently runs only when the observed operation set equals `{"invoice"}`.

Apply comparison coverage regardless of the observed operation set and reject an early final response when requested invoice evidence is missing. Cover supplier-only, scan-only, and mixed incomplete histories in offline tests. This is a deterministic correctness finding; it does not reverse the three passing Chrome golden results.

## Python simplicity

The change keeps the existing agent loop and tool. Helpers share the structured-response binding and original-evidence checks across scan, invoice, and supplier. The comparison coverage defect can be fixed in this path without adding graph nodes, agents, or another model. No separate simplicity finding was identified.
