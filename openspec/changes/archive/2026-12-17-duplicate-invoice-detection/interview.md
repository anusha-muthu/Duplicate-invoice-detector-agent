# Interview

## Initial Request

Implement the IAT Agent SDK duplicate invoice detection demo described in duplicate_invoice_detection.md. The user approved the revised plan. Repeated identifiers always create management-review cases, even with conflicting fields. For differing identifiers, require matching supplier, date or billing period, amount, and currency, with zero date and amount tolerance. Use exact billing periods when both are present and invoice dates otherwise. Show field-level evidence and leave disposition to management. Try local Qwen tool calling and use the documented deterministic fallback if needed.


## Blocking Questions

### Q001. Which local Ollama target, if any, should the demo use?

Why this matters: Windows Ollama lists several Qwen tags, including `qwen3:4b`, `qwen3:4b-prework-base`, and `qwen3:1.7b`. The two 4B tags refer to the same model ID. From WSL2, port 11434 refused connections both on localhost and at the Windows gateway. IAT supports Ollama, and validating model-driven tool calls requires a reachable endpoint and a selected tag. [IAT Agent SDK model configuration](https://iip.oraclecorp.com/docs/iat/v26.11.0/libraries/agent-sdk/how-to/byo-llm/index.html.md)

Recommended answer: Use deterministic query handling for this demo unless a working local Ollama endpoint is available from WSL2.

Options: Use deterministic query handling now, or supply the exact Qwen tag and a local Ollama endpoint reachable from WSL2. Use `qwen3:4b` if it is the intended model and the endpoint is available.

Impact: Both options use the same browser interface, invoice rules, and review queue. A reachable Ollama target lets validation also check that Qwen invokes the invoice tool and grounds its answers in the results.

Status: answered

Answer: Retry only with local Ollama. Use the installed `qwen3:4b` tag and a Windows host address reachable from WSL. Verify browser tool invocation and grounded responses when the demo is built. If the retry fails, report the exact error and retain deterministic mode as a documented fallback with no automatic switch.

## Decisions

- A repeated invoice identifier always creates a case for management review. Conflicting invoice fields appear in the evidence.
- For differing identifiers, require supporting matches on supplier identity, date or billing period, amount, and currency. Use exact billing periods when both are present and invoice dates otherwise. Compare dates and amounts with zero tolerance. Amount alone is insufficient, including for recurring charges in separate periods.
- Explain matched, differing, and missing fields. Management makes the final decision.

## Transcript

- The local retry reached Ollama from Windows but timed out from WSL. See [setup evidence](workspace/setup-evidence.md) for the exact command and error.
