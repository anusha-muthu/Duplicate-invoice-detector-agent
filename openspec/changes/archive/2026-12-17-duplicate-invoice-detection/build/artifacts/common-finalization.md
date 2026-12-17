# Common invoice-tool finalization

The previous formal Evaluation rejected GC03 because Qwen returned final outcome `evidence` after obtaining genuine supplier evidence. The earlier Chrome request and replay are preserved in the [prior Evaluation](../../workspace/pre-gc03-finalization-revision/validation/evaluation_report.md#gc03--failed).

The adapter now uses the same tool-free structured final reply after matched successful scan, invoice, and supplier tool evidence. The final schema limits the outcome to `tool_result` and citations to the actual available evidence IDs. Unexpected tool calls are rejected before dispatch on the finalization turn. The compact model copy keeps the original complete tool result in graph state for grounding. Genuine additional lookups for an explicit comparison remain in the lookup phase until the named evidence has returned.

## Focused GC03 Chrome regression

Chrome returned HTTP 200 in 6.362 seconds for request `e0af026bf4b3458190912248234e3314`. The live local `qwen3:1.7b` tool call `call_8bvdgo5x` looked up `SUP-2` with operation `supplier`. The original result contained supplier row `R-08` and linked case evidence for `R-08` and `R-09`. Qwen received zero available tools on the final turn and returned `{"outcome":"tool_result","record_ids":["R-08","R-09"]}`. Chrome displayed the correlated grounded evidence. See the [focused live trace](common-finalization-focused-gc03-trace.jsonl).

The offline regression confirms the bounded citation schema, the unmodified original result, strict rejection of invalid outcomes and invented IDs, and rejection of unexpected finalization tool calls. All 22 offline tests and Poetry lock validation passed.

## Same-Build golden replay in Chrome

The focused GC03 check passed first. The following fresh sequence used the same final product, fixture, browser, and dependency file hashes. Model requests ran only through the live local Ollama path.

| Step | Browser seconds | Request | Actual tool calls |
| --- | ---: | --- | --- |
| GC01 | 8.103 | `b1a87ec7652e48ca81f3bfbd7bd74ef0` | `call_i9lx8mkw` |
| GC02.invoice | 4.812 | `d652c2ccca7b407b948923d27e677fdd` | `call_qkgrgjai` |
| GC02.ambiguous | 1.536 | `0a90d847606142c5a884fcf939c977c1` | None |
| GC02.bare | 5.331 | `40074b163d93411b97ff9914cfbe1abc` | `call_bu95t309` |
| GC02.rescan | 5.323 | `dd2632b658c54dd397a1b87f6a38ea35` | `call_246fj9e1` |
| GC03 | 4.069 | `848d8af23473490cb17780169a1ef0f8` | `call_m1zj9y8m` |

- **GC01 passed.** Full scan returned six candidate groups, EUR 120.25 and USD 200.00 in known exposure, and three uncertain components.
- **GC02 passed.** The direct and bare C-401 lookups cited R-08 and R-09. The ambiguity turn offered no tools and performed no lookup. The mock reviewer action and live rescan preserved all six case IDs, the Under review status, the saved note, and the audit timestamp `2026-12-17T08:05:41+00:00` after Chrome reload.
- **GC03 passed.** The same-Build SUP-2 result cited direct row R-08 and linked row R-09. The actual final Qwen request offered zero tools and required `tool_result`, and grounding accepted the result from the original invoice tool message.

The [browser assertions](common-finalization-golden-result.json) and [real provider/tool trace](common-finalization-golden-trace.jsonl) record all steps and the identical product hashes. This is a Build replay for revised Validation. Formal Evaluation runs after approval of the revised Validation gate.

## Final replay after the comparison guard

Independent Validation caught a comparison-scope issue outside the golden cases. Unrelated SUP-2 evidence could close tool access for an explicit comparison of A-101 and C-401. The revised guard checks both the provider request boundary and final grounding, rejects non-invoice or unrelated evidence, and requires all recognized named targets before accepting a comparison answer. The [finding](../../workspace/common-finalization-comparison-finding/validation_report.md) and previous passing replay are retained separately.

The focused GC03 check passed again in 5.615 seconds. Request `576b70ce2fa246d7a4add92f6032b232`, call `call_aeurfqkx`. Chrome showed `tool_result` grounded in R-08 and linked R-09. The [focused trace](common-finalization-final-focused-gc03-trace.jsonl) confirms the final provider request offered zero tools and constrained the outcome to `tool_result`.

| Final Chrome step | Seconds | Request | Observed tool calls |
| --- | ---: | --- | --- |
| GC01 | 7.847 | `71b3456319124dbea15858f8085f0480` | `call_mhnueblu` |
| GC02.invoice | 4.569 | `cb924b7617034915ba8fb2ca5a93a322` | `call_syrhha8n` |
| GC02.ambiguous | 1.282 | `cfedb91f99af4e1db625eab9085b7ff2` | None |
| GC02.bare | 5.612 | `b02cd6faf25f4dfab25e40cbb0e27655` | `call_0u5ls8nk` |
| GC02.rescan | 5.347 | `ff8f58133e8d49fdadf4c722f1b09456` | `call_w27mlo64` |
| GC03 | 2.825 | `33148bfd73ce4c10a2053a4271b096fb` | `call_peycdv1m` |

GC01, GC02, and GC03 passed on the exact same verified Build after the focused check. The rescan and reload retained the same GC02 case, note, `Under review` status, and UTC audit timestamp `2026-12-17T08:13:22+00:00`. The [browser assertions](common-finalization-final-golden-result.json) and [complete local provider/tool trace](common-finalization-final-golden-trace.jsonl) record the results. All 24 offline tests and Poetry lock validation passed.
