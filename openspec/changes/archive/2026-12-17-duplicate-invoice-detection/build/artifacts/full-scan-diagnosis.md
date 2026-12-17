# Full scan diagnosis

The Chrome form submitted “Scan the full invoice snapshot for possible duplicate invoices.” The production request used local Ollama on loopback, IAT Agent SDK 3.1.0, and the fictional invoice fixture. Observation recorded model inputs and outputs, tool execution, and the grounding decision without modifying the production checks. Chrome's review queue was isolated for the run.

## Original request

Request `1580257dbaba4011981247119ea2b808` returned HTTP 503 after 131.851 seconds. Ollama reported a 4,096-token runtime context for the loaded local `qwen3:1.7b` model.

| Stage | Elapsed | Actual result |
| --- | ---: | --- |
| Qwen tool selection | 39.839 s | Model returned an `invoice_review` call with ID `call_fet409r4` and arguments `{"operation":"scan","target":"","target_kind":""}`. Its text was empty at the tool-call turn. Token counts were 384 input and 638 output. |
| Invoice tool execution | 0.162 ms | `fictional-invoices-v1`, outcome `evidence`, 16 records and 6 cases. Known exposure was EUR 120.25 and USD 200.00, with 3 uncertain components excluded. The model-facing tool message was 16,956 UTF-8 bytes. |
| Qwen response after the tool | 90.007 s | The second Chat Completions request timed out with `APITimeoutError` after sending the full tool message. No final model text returned. |
| Grounding | — | This request stopped before grounding. An earlier Chrome scan had returned HTTP 502, but its exact grounding reason was unavailable. |

The [original event trace](full-scan-baseline.jsonl) records the real tool arguments, full result, model response at the tool-call turn, subsequent timeout, and timing.

## Diagnostic read-window extension

For request `eb9ce9fbf37246498d393e7b056a96e8`, an observation-only transport hook raised the read window to 150 seconds. The model selected the same scan arguments in 62.581 seconds (call `call_2yzr3yvn`), and the tool produced the same full result in 0.086 ms. The second model request timed out again after 150.017 seconds. Chrome received HTTP 503 after 216.046 seconds. Grounding again received no final response. The application timeout was left at 90 seconds.

The [extended baseline trace](full-scan-baseline-extended.jsonl) contains the tool call, result, and timing. Neither run reproduced the historical HTTP 502, so no specific grounding rejection can be attributed to that earlier request.

## Correction

The scan agent sends Qwen a compact copy of a successful scan tool message with the operation, snapshot, outcome and eligible citation IDs. The original tool-call message, full evidence payload and grounding checks remain in the graph. Targeted lookup and clarification model inputs retain their existing format. No model, dependency, source, timeout, or mode was changed.

## Grounding rejection captured in Chrome

Request `a3d1acdcd52147638d28d9e41a35f9c0` returned HTTP 502 after 72.039 seconds. Qwen took 35.126 seconds to call `invoice_review` as `call_w14g1m1h` with `{"target_kind":"snapshot","operation":"scan","target":""}`. Scan requires both target fields to be empty. The tool returned `{"snapshot_id":"fictional-invoices-v1","operation":"scan","cases":[],"records":[],"outcome":"invalid_arguments"}` in under a millisecond.

Qwen's second turn took 32.151 seconds and returned `{"outcome":"clarify_invoice","record_ids":[]}`. The specific grounding failure was **“The invoice tool result did not support the requested operation.”** The successful-scan compaction was never applied to this invalid result. The [invalid-argument event trace](full-scan-invalid-arguments.jsonl) records the original responses and timings.

The system prompt now includes the exact full-scan tool call with both target fields empty, including when the user says “snapshot.” The tool and grounding still reject invalid results.

## Corrected full scan in Chrome

The same full-scan question returned HTTP 200 in **67.044 seconds**. Request `2565b3cf570746d8bbdf260e88931066` displayed “Query complete.” Chrome showed six candidate groups, EUR 120.25 and USD 200.00 of known unpaid exposure, and three uncertain components excluded from the totals. The browser check matched the displayed trace with the full tool payload and all cited record IDs.

| Stage | Elapsed | Actual result |
| --- | ---: | --- |
| Qwen tool selection | 32.273 s | `invoice_review` call `call_143ynlgm` with `{"operation":"scan","target":"","target_kind":""}` |
| Invoice tool execution | 0.113 ms | Complete fixture result with 16 records and six cases. The graph kept the full result. Qwen received a 192-byte summary, down from 16,956 bytes. |
| Qwen response after the tool | 32.400 s | `{"outcome":"tool_result","record_ids":["R-01","R-02","R-03","R-04","R-05","R-08","R-09","R-10","R-11","R-12","R-13","R-14","R-15","R-16"]}`. Token counts were 548 input and 368 output. |
| Grounding | 0.237 ms | Accepted the returned citations against the original complete invoice-tool message. |

The [corrected event trace](full-scan-fixed.jsonl) contains the actual model messages and complete tool evidence.

## Previously passing flows on the corrected configuration

| Flow | Browser result |
| --- | --- |
| Invoice lookup | HTTP 200. Request `103825e3baa24eaebb9f99284eee53a9` matched call `call_jhb9sd10` for invoice ID `C-401`. Chrome displayed grounded citations `R-08` and `R-09` from `fictional-invoices-v1`. |
| Supplier lookup | HTTP 200. Request `190ff4cb49d649d18e0b3f92cd237b20` matched call `call_h21iidjv` for supplier ID `SUP-2`. Chrome displayed grounded citations `R-08` and `R-09` from `fictional-invoices-v1`. |
| Clarification prompt with two invoice IDs, first regression attempt | HTTP 502. Request `affb6e5bf66a47c3bf0ad90f336ebad3` produced no tool calls. Grounding rejected the model reply with “The model did not return the documented evidence response.” The browser could not start the follow-up. |
| Clarification prompt and follow-up, second regression attempt | Prompt request `068770cd95da4c57a121d1707549caec` returned HTTP 200 and asked for the intended invoice. Follow-up request `61361af158c2493cbaafa2fe7769f9b9` used bare `C-401`. Qwen called `invoice_review` as `call_6x85fct1` with `{"operation":"scan","target":"C-401","target_kind":"invoice_number"}`. The tool returned `invalid_arguments`, and grounding returned HTTP 502. [Clarification regression trace](clarification-regression.jsonl). |

The browser now carries the validated pending lookup type into the model's follow-up message, for example `Look up this invoice target: C-401`. The browser still submits a bare target, and the model still chooses the tool and returns grounded citations. Standalone scan and lookup prompts use the same code path as the successful browser runs above.

The lookup-type hint corrected the operation, but follow-up request `c20407ea296545a3a8fc640b0c3cb555` still returned HTTP 502. Qwen called `invoice_review` as `call_30vjwawe` with `{"operation":"invoice","target":"C-401","target_kind":"invoice_number"}`. The tool returned `not_found`, and Qwen replied `{"outcome":"clarify_invoice","record_ids":[]}`. Grounding reported “The model did not cite records from the invoice tool result.” The [field regression trace](clarification-field-regression.jsonl) records this attempt.

The follow-up prompt now distinguishes the browser's explicitly selected identifier field from a bare target. For a bare target, it tells Qwen to use the tool's existing cross-field lookup by leaving `target_kind` empty. The tool resolves the identifier, and the grounding checks still require actual cited evidence.

## Corrected clarification round trip

On the same local model, Chrome obtained the clarification prompt (request `00d376ea748345cd8d72cdd384fee350`) and submitted bare `C-401`. Follow-up request `4d5c94bfb772453ca09680166e9fab0e` returned HTTP 200 and displayed “Query complete.” Qwen called `invoice_review` as `call_sjkbqn2z` with `{"operation":"invoice","target":"C-401","target_kind":""}`. The original tool result returned `R-08` and `R-09` from `fictional-invoices-v1`. Chrome displayed the matching tool ID, model, snapshot, and both grounded citations. See the [clarification trace](clarification-grounded.jsonl).

All four requested browser query cases have passing live proof. The last change applies only to requests that carry browser clarification context. All 17 offline tests passed and Poetry verified the unchanged dependency lock.
