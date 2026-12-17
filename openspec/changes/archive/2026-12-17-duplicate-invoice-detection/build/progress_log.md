# Build Progress

Started 2026-12-17T04:32:39Z after verifying all six approved task contracts and explicit repo-relative output paths against the recorded layout.

- task_001 in progress
- task_002 through task_006 pending
- WSL-to-Ollama connectivity and live Qwen tool calls pending

- 2026-12-17T04:34:26+00:00 task_001 completed. Poetry unittest discovery for test_invoices.py passed 5 tests for scoping, overlap, conflicts, exact matching and exposure totals. Files: resources/fixtures/invoices.json, services/invoices.py, tests/test_invoices.py.

- 2026-12-17T04:34:53+00:00 task_002 completed. Poetry unittest discovery for test_review_queue.py passed 2 tests for case reuse, review history, UTC records and stale revision protection. Files: services/review_queue.py, tests/test_review_queue.py.

- 2026-12-17T04:36:27+00:00 task_003 blocked. Poetry add for pinned 3.1.0 Ollama extra failed to connect to Artifactory in normal and escalated runs. Existing Poetry manifest and lock preserved. Files: .

- task_001 follow-up. Added normalized invoice-number and identifier comparison evidence, and attributed payable amounts once across overlapping queue cases. The combined invoice and queue unittest discovery passed 7 tests.
- task_003 dependency checks. Executed `poetry add 'iat-agent-sdk[ollama]==3.1.0' --source artifactory` in normal and escalated runs. Both failed with the Artifactory connection error in build/blockers.md. An elevated Artifactory HTTP HEAD probe returned curl 6. `poetry check --lock` passed for the preserved lock.
- task_004 partially implemented and blocked. Wrote resources/agent-config.yaml, app_agents/lambdas/invoice_review.py and tests/test_agent_config.py. `poetry run python -m unittest discover -s tests -p test_agent_config.py` passed 3 offline tests. A `poetry run python` probe of IATAgentPipeline.instantiate first identified the installed SDK's required Ollama max_tokens argument. After adding it, instantiation reached provider selection and returned the missing-Ollama-support ImportError. No inference was requested.
- Task_005 and task_006 remain pending under their approved dependencies. WSL-to-Ollama connectivity and live browser tool-call proof remain pending.

## Dependency-independent continuation

Started 2026-12-17T05:33:42Z with user authorization to proceed on task_005 and task_006 startup documentation while the provider-dependent part of task_004 is blocked. Verified that all approved contracts name explicit repository-relative outputs outside OpenSpec, and that the browser files match the recorded service/test roots. SDK initialization and live Qwen proof remain pending. Hook exit 127 remains unresolved and nonblocking for the checks that ran directly.

- 2026-12-17T05:40:01+00:00 task_005 completed for the approved dependency-independent scope. Files: services/app.py, services/static/index.html, services/static/app.js, services/static/styles.css, tests/test_app.py. The loopback browser and review API use the existing adapter on the normal query path, leave initialization pending while the provider is missing, and expose only the mock queue for dispositions. Five offline ASGI tests passed via `poetry run python -m unittest discover -s tests -p test_app.py -v`. The sandboxed TestClient thread did not wake; the same checks passed outside the sandbox. The controller passed eight separate real Chrome checks against the WSL app without model injection or inference; see [browser evidence](artifacts/browser-checks.md). Successful Qwen-backed responses remain pending under task_006.
- 2026-12-17T05:40:01+00:00 task_006 startup and review instructions written in README.md. Live verification remains blocked by the missing provider, pending SDK initialization, and unproven WSL-to-Ollama connectivity. No model validation passed. The unresolved hook exit 127 did not block these required checks.

- Final continuation checks: `poetry run python -m unittest discover -s tests` passed all 15 offline tests, `poetry check --lock` passed, and both task-graph and Build-evidence validators passed. No native Ollama initialization or inference was attempted.

- 2026-12-17T06:09:04.923624+00:00 Resumed tasks 004, 005 and 006 for the approved loopback Ollama compatibility endpoint. Dependency installation is superseded, and live browser proof remains pending.

- task_003 complete for the approved compatibility transport. Poetry lock verification passed and exact manifest/lockfile digests matched pre-build values.
- task_004 complete. Updated resources/agent-config.yaml and app_agents/lambdas/invoice_review.py. IAT Agent SDK 3.1.0 constructed the unchanged graph using the local compatibility client with the native package absent. Loopback validation and model binding passed offline. This did not exercise inference.
- task_005 rechecked after services/app.py adopted direct sync and async loopback clients. All 15 unit and API tests passed.
- task_006 remains blocked. Real Chrome queries verified actual invoice, supplier, and clarification follow-up tool calls with grounded browser results. The first scan failed response grounding (HTTP 502) and the retry timed out at the browser wait limit. See build/artifacts/live-loopback-browser.md.

- 2026-12-17T06:27:37.355881+00:00 task_006 diagnostic: Chrome request 1580257dbaba4011981247119ea2b808 invoked actual scan call call_fet409r4 and returned a 16,956-byte tool message to Qwen. The second model call hit the 90-second SDK timeout. Grounding did not run because no final message returned.
- task_004 retained its existing grounding checks. Scan-only model context compaction in app_agents/lambdas/invoice_review.py and resources/agent-config.yaml preserves the original message for browser evidence. tests/test_agent_config.py covers original scan content, tool call ID, targeted lookup identity, and unchanged grounding. All 16 offline tests passed.
- task_006 full scan passed in 67.044 seconds through Chrome request 2565b3cf570746d8bbdf260e88931066, tool call call_143ynlgm. The browser displayed six groups and the expected per-currency totals using the complete grounded tool result. See build/artifacts/full-scan-diagnosis.md.
- task_006 browser query evidence: invoice lookup and supplier lookup passed after scan compaction. The clarification follow-up passed after carrying its pending target type and using the existing cross-field lookup for bare identifiers. Tool call call_sjkbqn2z grounded the follow-up in R-08 and R-09. All four requested query scenarios passed. See build/artifacts/full-scan-diagnosis.md. All 17 offline tests and the Poetry lock check passed.

- Validation request preflight preserved the successful historical query evidence and reran the 17 offline tests and Poetry lock check, which passed. task_006 Build review/rescan is blocked: two fresh Chrome scan requests returned 502 even after successful scan-tool selection. The first issued an additional call with invalid operation `tool_result`. The second returned outcome `evidence` in place of `tool_result`. No live queue review/rescan completed. See [capture](artifacts/review-rescan.md).
- Nitro change validator exited 1 on the active task_006 Build blocker. Task graph and Build evidence checks passed. Proposal criterion 1 failed on the fresh browser scans, criterion 3's live review/rescan sequence was incomplete, and criterion 4's fresh scan proof covered tool invocation only. The earlier passing live evidence remains linked in build_result.json. Formal Validation and archive remain pending.
- Independent Chrome invoice and supplier lookups passed with actual local tool calls call_sn6oz1gx and call_dveawbzc, each citing R-08 and R-09 from the returned snapshot. Raw model responses and stage timings are in build/artifacts/lookup-reruns.jsonl. The compiled IAT SDK 3.1.0 graph matched the approved one-agent/one-tool shape. The task_006 Build blocker remains on the fresh scan and review/rescan sequence.

- 2026-12-17T07:05:42.680910+00:00 task_006 repair authorized. The fresh failure traces show authentic model-generated extra tool calls and wrong answer fields. The scan middleware will separate tool selection from the final Ollama JSON reply. Operation and grounding validation stay strict.

- task_004 repair limits the IAT invoice tool to its three documented operations and uses a tool-free, schema-constrained answer turn only after a matched successful scan. The tool result and strict grounding remain intact. All 18 offline tests and Poetry lock validation passed.
- task_006 completed. Chrome scan 8ae01abaf26d45bc928fbe6aba274590 and rescan da8c2d7b62514ef29c1595c5e353c422 both passed with actual invoice tool calls. All six case IDs remained stable, and CASE-9afe2c3e7273e342 retained Under review and its audit record after browser reload. See build/artifacts/review-rescan-repaired.md.

- Reopened task_004 and task_006 for the user-approved GC01/GC02 correction. The prior Validation approval and Evaluation, including the passing GC03 supplier result, are preserved together as historical evidence in workspace/pre-gc01-gc02-revision/. Build remains active until revised Chrome proof.

- task_004 completed. Shortened the local Qwen prompt and set reasoning effort none, gated ambiguous alternatives to a live no-tool clarification response, and restricted final citations to real evidence. Explicit invoice field hints use the existing operation/target/target_kind contract. All 21 offline tests and Poetry lock check passed.
- task_006 completed. GC01 cold scan passed in 13.929 seconds. GC02 direct lookup, no-tool clarification, bare C-401 lookup, review, and live rescan and reload all passed. The case and audit timestamp persisted. Preserved GC03 prior pass. See build/artifacts/gc01-gc02-revision.md.

- 2026-12-17T08:01:38+00:00 Formal Evaluation on the same revised Build passed GC01 and GC02, and failed GC03. Returned GC03 to Build revision. Chrome request 27bff78adeca4f5ea761420347644933 returned HTTP 502 after Qwen returned outcome evidence instead of tool_result. The real supplier call was call_ztiao32g. See validation/evaluation_report.md and build/blockers.md.

- Reopened task_004 and task_006 for the shared tool-free finalization revision. Prior formal Evaluation and Validation approval are preserved in workspace/pre-gc03-finalization-revision/. Focused GC03 Chrome verification precedes the all-case replay.

- task_004 completed. Common tool-free finalization covers successful scans, invoices and suppliers, and waits for genuine requested comparison evidence before closing tool access. Unexpected finalization tool calls are rejected before dispatch. All 22 offline tests and the Poetry lock check passed.
- task_006 completed. Focused SUP-2 passed, then GC01, GC02 and GC03 passed a single Chrome replay on identical product hashes with live local qwen3:1.7b. The supplier response grounded R-08 and R-09, and the GC02 audit persisted after rescan and reload. See build/artifacts/common-finalization.md.

- 2026-12-17T08:09:26.927823+00:00 Validation routed finding_001 to Build. A valid supplier tool response could prematurely finalize an invoice comparison. Scope reopened to require all named invoice targets before finalization and reject wrong-operation or prematurely ended comparisons.

- task_004 completed after fixing finding_001. Named comparisons reject non-invoice or unrelated evidence and require all requested invoice lookups before finalization and application acceptance. The original grounding and one-agent graph are preserved. All 24 offline tests and lock check passed.
- task_006 completed. Focused GC03 then GC01, GC02, and GC03 passed in Chrome after the comparison fix on identical product hashes. See build/artifacts/common-finalization.md.
