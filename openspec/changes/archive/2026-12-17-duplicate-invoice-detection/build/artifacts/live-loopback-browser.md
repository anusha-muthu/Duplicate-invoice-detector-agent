# Local Ollama browser checks

Chrome 159 submitted queries through the application's browser form to a loopback ASGI instance in WSL. The instance used the production query path, IAT Agent SDK 3.1.0, local Ollama `qwen3:1.7b`, and an isolated queue containing only the fictional fixture data. The browser harness observed the real response and verified the displayed trace against its request ID, tool-call ID, snapshot, and cited records. Cloud and deterministic modes remained inactive.

| Scenario | Browser result | Request and tool evidence |
| --- | --- | --- |
| Full scan, initial attempt | HTTP 502. The browser displayed “The model response could not be verified against invoice evidence.” | Request `5dd554729706400eb530bf26419c475c`. Browser received no accepted invoice-tool evidence. |
| Invoice lookup | HTTP 200. Chrome displayed “Query complete” and the correlated evidence for snapshot `fictional-invoices-v1`. | Request `dabc0c692578425db47e5a429c9e1fe5`. Call `call_r4edp7bp`. Arguments `{"operation":"invoice","target":"C-401","target_kind":"invoice_id"}`. Returned and cited `R-08` and `R-09`. |
| Supplier lookup | HTTP 200. Chrome displayed “Query complete” and the correlated evidence for snapshot `fictional-invoices-v1`. | Request `c25ec13a4fce41469cdd7a02b334f186`. Call `call_srxm5rvg`. Arguments `{"operation":"supplier","target":"SUP-2","target_kind":"supplier_id"}`. Returned and cited `R-08` and `R-09`. |
| Clarification, initial attempt | HTTP 502. Chrome displayed the grounding error and the clarification follow-up could not start. | Request `212766b9d3424d11b4fdbae13805795d`. Qwen called `invoice_review` as `call_19psnnr7` with `operation=invoice`, `target_kind=invoice_id`, and an empty target. The tool returned `invalid_arguments`. |
| Full scan, retry | Chrome submitted an explicit scan request, then the harness reached its 100-second browser wait limit. | No grounded browser response was observed. |
| Clarification prompt, retry | HTTP 200. Chrome asked which invoice to look up and requested its record ID, invoice ID, or invoice number. | Request `442c45e1b9bb41b0b0916fb5c2cbae57`. The browser accepted a bare invoice ID for the follow-up. |
| Clarification follow-up | HTTP 200 after entering bare `C-401`. Chrome displayed “Query complete” and correlated evidence for snapshot `fictional-invoices-v1`. | Request `d2059f1eeb6d4386ab279c54fb9c998d`. Call `call_5vb8vvox`. Arguments `{"operation":"invoice","target":"C-401","target_kind":"invoice_id"}`. Returned and cited `R-08` and `R-09`. |
| Full scan, after correction | HTTP 200 in 67.044 seconds. Chrome displayed six candidate groups, EUR 120.25 and USD 200.00 in known exposure, three uncertain components, and the grounded citations. | Request `2565b3cf570746d8bbdf260e88931066`. Call `call_143ynlgm`. Arguments `{"operation":"scan","target":"","target_kind":""}`. The tool returned 16 records in `fictional-invoices-v1`. See the [scan diagnosis and timings](full-scan-diagnosis.md). |

Offline SDK initialization, schema binding, and package checks are recorded separately.

The corrected scan, invoice lookup, supplier lookup, and clarification follow-up passed with the local model during the scan diagnosis. See the [final checks and request correlation IDs](full-scan-diagnosis.md).
