# Independent Chrome lookup rechecks

Both cases used the production Chrome form and IAT Agent SDK 3.1.0 with local Ollama `qwen3:1.7b`. Chrome displayed the correlated request ID, tool call ID, snapshot and grounded evidence after HTTP 200. The trace contains the complete tool results and final model messages.

| Case | Browser elapsed | Request and tool call | Stage timing | Final model response |
| --- | ---: | --- | --- | --- |
| Invoice lookup | 85.913 s | `6232d65b4e434817a03585a0033349e8`, `call_sn6oz1gx`, `{"operation":"invoice","target":"C-401","target_kind":"invoice_id"}` | Tool selection 23.836 s, tool execution 0.079 ms, final turn 58.389 s, grounding 0.071 ms | `{"outcome":"tool_result","record_ids":["R-08","R-09"]}` |
| Supplier lookup | 110.305 s | `1eabc9ba7da745e19c67a6bfbc61c627`, `call_dveawbzc`, `{"target":"SUP-2","target_kind":"supplier_id","operation":"supplier"}` | Tool selection 68.800 s, tool execution 0.072 ms, final turn 41.304 s, grounding 0.070 ms | `{"outcome":"tool_result","record_ids":["R-08","R-09"]}` |

[Raw tool, model, and timing trace](lookup-reruns.jsonl). These lookup passes do not cover the blocked full scan and review/rescan sequence.
