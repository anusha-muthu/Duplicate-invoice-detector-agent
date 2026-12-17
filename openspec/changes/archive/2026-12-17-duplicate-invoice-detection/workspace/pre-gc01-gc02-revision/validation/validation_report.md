# Validation report

**Result: VALIDATION_PASSED.** The evidence is ready for the user's Validation approval. Archive remains gated.

## Scope and checks

- Static artifacts. All six tasks are complete. The task graph, Build evidence, approval records, and change files agree on the implemented scope. Build reports no active blockers.
- Offline behavior. All 18 tests passed through Poetry. The fixture and API tests cover exact matching, conflicts, recurring and uncertain records, decimal exposures, grounded evidence handling, clarification, queue transitions, notes, and persistence. These tests provide unit and integration evidence.
- Dependencies. `poetry check --lock` passed. SHA-256 matched the recorded pre-repair manifest and lockfile values. Installed IAT Agent SDK is 3.1.0 and langchain-openai is 1.5.0.
- Compiled SDK configuration. Instantiating the locked SDK produced `start → invoice_agent → end`, one agent and one read-only `invoice_review` tool. The tool schema allows `scan`, `invoice`, and `supplier`. The sole model is `qwen3:1.7b` at `http://127.0.0.1:11434/v1`. The browser evidence uses that live local runtime with no cloud inference, deterministic fallback, or substituted model response.
- Runtime validation. The trace shows the scan's real tool call, matched original result, and a final request with zero tools and an Ollama JSON Schema requiring `tool_result`. Both grounded answers cite original returned records. Invalid operation, mismatched evidence, and unsupported citation tests still pass.
- Documentation. Toolkitdocs discovered the IAT index, but its fetch failed with DNS error `[Errno -2] Name or service not known`. The installed SDK schema and implementation, compiled graph, and captured request and response evidence verified the relevant behavior.

## Live Chrome evidence

| Check | Request and tool call | Result |
| --- | --- | --- |
| Fresh full scan | `8ae01abaf26d45bc928fbe6aba274590`, `call_5h571qba` | HTTP 200 in 42.654 s. Six candidate groups, EUR 120.25 and USD 200.00 of known exposure, three uncertain components. |
| Rescan after manual review | `da8c2d7b62514ef29c1595c5e353c422`, `call_c56mhnye` | HTTP 200 in 36.354 s. Six stable cases and identical totals. |
| Invoice lookup | `6232d65b4e434817a03585a0033349e8`, `call_sn6oz1gx` | HTTP 200. Invoice C-401 cited R-08 and R-09 from the returned evidence. |
| Supplier lookup | `1eabc9ba7da745e19c67a6bfbc61c627`, `call_dveawbzc` | HTTP 200. Supplier SUP-2 cited R-08 and R-09 from the returned evidence. |
| Clarification follow-up | `4d5c94bfb772453ca09680166e9fab0e`, `call_sjkbqn2z` | HTTP 200. Bare C-401 resolved to an invoice lookup and cited R-08 and R-09. |

The fresh scan and rescan use the repaired adapter. The lookup and clarification rows use preserved live evidence for the non-scan answer paths, which the repair leaves intact. The mock queue was isolated and contained fictional invoices. Chrome saved and reloaded `CASE-9afe2c3e7273e342` under Finance Management with status **Under review**, note “Fictional Validation review,” and exactly one audit event at `2026-12-17T07:09:00+00:00`. The event recorded the move from Pending management review to Under review. The trace preserves the previous failures and the corresponding repair.

See [repaired scan and rescan](../build/artifacts/review-rescan-repaired.md), [lookup evidence](../build/artifacts/lookup-reruns.md), [clarification and earlier diagnosis](../build/artifacts/full-scan-diagnosis.md), and [machine-readable live proof](live_llm_proof.json).

## Python simplicity

The invoice rules and mock queue stay in their existing modules. The model change is a narrowly scoped middleware on the existing agent. It constructs the compact provider request only for an immediately matched, valid scan and keeps the full tool result in graph state for the existing strict grounding checks. It neither rewrites a model answer nor adds independent routing, a second agent, or fabricated evidence. The service owns the loopback client's lifecycle and the browser keeps review writes separate from queries. No Python simplicity revision is required.
