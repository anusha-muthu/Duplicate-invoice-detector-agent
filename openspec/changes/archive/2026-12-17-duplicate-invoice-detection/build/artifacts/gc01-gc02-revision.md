# GC01 and GC02 timing and revision evidence

## Baseline before revision

The same build and browser were used for both prompts in each pair. Before each cold request, Ollama's model list showed that qwen3:1.7b was not resident. Before each warm request, it was resident. Only the local Qwen model was temporarily unloaded between pairs. The direct-lookup pair used the same C-401 ID with a short lookup prompt. The final Chrome replay uses the exact prior golden prompts.

| Probe | Browser seconds | Model tool-selection seconds and output tokens | Final model seconds | Browser outcome |
| --- | ---: | ---: | ---: | --- |
| GC01 cold | 87.519 | 63.720 / 1328 | 20.458 | HTTP 200. Grounded scan. Request `2c075f2cc4864ed59626a0f1a2f55d61`. |
| GC01 warm | 104.003 | 49.691 / 796 | 54.103 | HTTP 502. Final answer included an unreturned ID, R-010. Request `15f9907c3abf49be956a375d1c0b65d5`. |
| GC02 lookup cold | 73.095 | 42.873 / 499 | 30.134 | HTTP 502. Qwen used invoice_number for C-401, the tool found no match, and Qwen used outcome not_found. Request `dee38fbaa3f945d19c9dbc0f02b6354f`. |
| GC02 lookup warm | 93.806 | 46.180 / 562 | 47.485 | HTTP 200. Grounded invoice lookup. Request `c4d4fa4be4f74ecc82c90f845a72d6b7`. |

Cold start was not sufficient to explain the failures. Warm runs also took substantial time generating model output and one warm scan failed strict citation checking. Each measured successful provider stage was below the existing 90-second per-call SDK limit. The earlier Evaluation includes genuine 90-second provider timeouts. The browser app leaves the request open while the SDK runs. The Chrome test watchdog is 225 seconds, above the sum of the two 90-second model turns expected for a scan or single lookup. The revision keeps these limits and measures the result after shortening generation.

See the [baseline trace](gc01-gc02-timing-baseline.jsonl) for exact provider timings, token usage, requests, tool calls, results, and rejected responses.

## Revision

The local request uses Ollama reasoning effort none and a shorter system prompt. Qwen still chooses the live tool call. When an initial invoice request presents multiple alternatives, the adapter offers Qwen no tools and requires a structured invoice clarification. Any unexpected model tool call is rejected before tool dispatch. The next browser turn carries the chosen bare target as a normal invoice lookup. The final scan or single-invoice response schema permits only IDs from the genuine tool result, and the original grounding checks still validate the full graph message.

The [prior passing GC03 evidence](../../workspace/pre-gc01-gc02-revision/validation/evaluation_report.md#gc03--passed) is preserved. GC03 was not re-executed for this scoped revision.

## Final Chrome replay

The final run used the original golden questions, local Qwen, and a separate fictional queue. The full-scan query started with the model unloaded. Subsequent queries were warm. Each revised model request used the shortened prompt and `reasoning_effort: none`. The first revised direct lookup sent a spurious `invoice_id` argument instead of `target` and `target_kind`, and was rejected with HTTP 502 (request `5b4f8fa7a20c486a8c1689a0fe4a70f9`). The literal invoice field in a single-target question is now included as explicit argument guidance. The model still issues the actual call and invalid arguments still fail. See the [first revision trace](gc01-gc02-first-revision-trace.jsonl).

| Step | Browser seconds | Provider stage seconds | Request | Observed live tool calls |
| --- | ---: | --- | --- | --- |
| GC01 | 13.929 | 5.817, 5.180 | `2dda9640207b47bab0804c80adbee197` | `call_niy6bm4n` |
| GC02.invoice | 4.557 | 2.121, 2.300 | `fa98f5af2b6e4415a76eb34ee9c1b7c4` | `call_1txmwoer` |
| GC02.ambiguous | 1.267 | 1.078 | `e346335a76474505939284f9f8886151` | None |
| GC02.bare | 5.067 | 2.484, 2.227 | `c71bc375e0c24576b6a120126c407bd6` | `call_p0cfww3d` |
| GC02.rescan | 6.124 | 1.520, 4.485 | `3b79f22573304ad3abf8a9195ecbc628` | `call_h2od6ndo` |

- **GC01 passed.** Chrome showed six pending groups, EUR 120.25, USD 200.00, and three uncertain components. The known conflicts, missing fields, recurring-only exclusions and eligible payment evidence matched the fixture.
- **GC02 passed.** The direct C-401 lookup and bare C-401 follow-up returned and cited R-08 and R-09. The ambiguity turn had no lookup tools advertised, no model tool call and no queue write. Qwen returned the clarification outcome and Chrome asked which invoice to look up.
- Chrome saved the fictional review note for `CASE-9afe2c3e7273e342`. A genuine rescan preserved all six case IDs and the Under review status. The note and audit transition remained visible after reload, with the same UTC timestamp `2026-12-17T07:45:59+00:00`.
- All 21 offline tests and the Poetry lock check passed. SDK and browser timing bounds stay in place because all revised stages completed within the existing deadlines.

See the [replay assertions and results](gc01-gc02-browser-result.json) and [live tool and model trace](gc01-gc02-browser-trace.jsonl). The rerun uses the approved golden inputs as Build evidence. The earlier Evaluation and GC03 pass are preserved in the revision snapshot.
