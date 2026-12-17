# Repaired Chrome scan, review, and rescan

Chrome 159 ran the production query path with IAT Agent SDK 3.1.0 and local Ollama `qwen3:1.7b` over loopback. The isolated queue began empty and contained only fictional cases.

The failure traces showed Qwen emitting a second tool call with `operation: tool_result`, then copying the tool's `evidence` outcome in a separate attempt. The repair constrains the invoice tool operation to scan, invoice, or supplier. For a valid scan, the outbound answer turn advertises zero tools and Ollama receives a JSON schema whose answer outcome is `tool_result`. The compact model input names the scan payload's status `evidence_status`; the original SDK tool message and grounding checks still determine which citations are valid.

| Run | Browser request and actual tool call | Browser elapsed | Tool selection | Tool execution | Final model turn | Grounding |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fresh scan | `8ae01abaf26d45bc928fbe6aba274590`, `call_5h571qba` | 42.654 s | 12.693 s | 0.634 ms | 28.206 s | 0.149 ms |
| Rescan after review | `da8c2d7b62514ef29c1595c5e353c422`, `call_c56mhnye` | 36.354 s | 8.377 s | 0.085 ms | 27.728 s | 0.477 ms |

Both queries returned HTTP 200. Qwen performed one valid scan call each with blank target fields and produced a schema-valid `tool_result` with citations present in the original result. Chrome displayed six candidate groups, EUR 120.25 and USD 200.00 known exposure, and three uncertain components.

The browser opened `CASE-9afe2c3e7273e342`, assigned to Finance Management, and saved the note “Fictional Validation review” with the disposition “Under review.” The fresh rescan preserved all six case IDs. After Chrome reloaded the queue, the same case displayed its status and note. The returned audit retained exactly one event with prior status “Pending management review,” new status “Under review,” and timestamp `2026-12-17T07:09:00+00:00`.

The [raw repaired trace](review-rescan-repaired.jsonl) records the actual tool arguments, both complete results, model response JSON, outgoing tool exposure and answer schema, and stage timings. The [earlier failed attempts](review-rescan.md) are retained for comparison.
