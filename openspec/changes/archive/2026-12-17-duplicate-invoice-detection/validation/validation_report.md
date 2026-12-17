# Validation report

**VALIDATION_PASSED.** The repaired comparison guard and fresh same-Build Chrome replay satisfy the approved scope. The revised Validation gate awaits user approval before formal Evaluation.

## Deterministic and SDK checks

- All six Build tasks are complete and Build reports no active blockers. All nine product, fixture, browser, and dependency SHA-256 digests matched the live replay record.
- All 24 offline tests passed through the locked Poetry environment. The lock check passed. IAT Agent SDK 3.1.0 compiled the approved `start → invoice_agent → end` graph with one invoice agent and one read-only `invoice_review` tool.
- The sole model remains local `qwen3:1.7b` at `http://127.0.0.1:11434/v1` with the existing 90-second SDK timeout. Cloud and deterministic modes stayed inactive.
- Toolkitdocs fetching failed with DNS error `[Errno -2] Name or service not known`. The installed SDK, graph compilation, and captured provider requests verified the relevant behavior.

## Prior comparison finding resolved

An independent probe used the installed SDK request types and genuine invoice tool results. For `Compare A-101 and C-401.`, supplier-only, scan-only, mixed supplier/invoice, and unrelated invoice histories each raised a grounding error at both the request and final-acceptance boundaries. One valid named lookup kept tools available, and its premature answer was rejected. Both requested invoice results allowed the tool-free finalization turn and a grounded answer. [Prior finding](../workspace/common-finalization-comparison-finding/validation_report.md)

## Live Chrome Build evidence

| Check | Request | Actual tool call | Browser result |
| --- | --- | --- | --- |
| Focused GC03 SUP-2 | `576b70ce2fa246d7a4add92f6032b232` | `call_aeurfqkx` | 5.615 s. Grounded R-08 and linked R-09. |
| GC01 | `71b3456319124dbea15858f8085f0480` | `call_mhnueblu` | 7.847 s. Six cases, EUR 120.25 and USD 200.00, three uncertain components. |
| GC02 invoice | `cb924b7617034915ba8fb2ca5a93a322` | `call_syrhha8n` | 4.569 s. C-401 cited R-08 and R-09. |
| GC02 ambiguity | `cfedb91f99af4e1db625eab9085b7ff2` | None | 1.282 s. No tools advertised or dispatched, and no queue write. |
| GC02 bare identifier | `b02cd6faf25f4dfab25e40cbb0e27655` | `call_0u5ls8nk` | 5.612 s. C-401 cited R-08 and R-09. |
| GC02 rescan | `ff8f58133e8d49fdadf4c722f1b09456` | `call_w27mlo64` | 5.347 s. Six stable cases, same exposure. |
| GC03 SUP-2 | `33148bfd73ce4c10a2053a4271b096fb` | `call_peycdv1m` | 2.825 s. Grounded direct R-08 and linked R-09. |

The traced final provider requests offered zero tools and a strict `tool_result` schema. Every accepted citation appeared in the original matching evidence. Chrome retained `CASE-9afe2c3e7273e342`, its note, **Under review** status, and UTC audit timestamp `2026-12-17T08:13:22+00:00` after rescan and reload. [Final Build evidence](../build/artifacts/common-finalization.md#final-replay-after-the-comparison-guard) · [Live proof](live_llm_proof.json)

## Python simplicity

The adapter shares one comparison completeness check at the provider request and final grounding boundaries. It retains the original evidence, delegates actual tool execution to the existing SDK agent, and applies the same tool-free structured finalization mechanism for matched scan, invoice, and supplier results. The repair introduces no graph route, agent, state store, or parallel source of review data. No simplicity revision is required.
