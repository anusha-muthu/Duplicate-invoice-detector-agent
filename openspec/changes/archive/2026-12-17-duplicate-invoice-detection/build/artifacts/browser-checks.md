# Browser checks with the Ollama provider unavailable

Ran headless Windows Chrome against the WSL ASGI app bound to loopback, with the production query path and two isolated mock queues. One queue was populated directly from the fictional fixture for the review checks. The other started empty. The query used the real missing-provider path and returned HTTP 503. No model response was injected into either browser session.

| Check | Result |
| --- | --- |
| Page renders a labelled query field, queue heading, and accessible status region | Passed |
| Fixture-seeded cases show their pending status and review team | Passed |
| Loading disables submission, then the native provider error appears while the queue stays visible | Passed |
| A queue case opens with invoice evidence and disposition controls | Passed |
| The saved status and note persist in audit history after a browser reload | Passed |
| An empty queue announces its state and hides the table | Passed |
| A stale update returns HTTP 409 and the browser offers to reload the case | Passed |
| At 390 px, the table scrolls within the layout and the page stays within the viewport | Passed |

The checks cover the browser and mock review paths. WSL-to-Ollama connectivity, SDK initialization with the native provider, and real Qwen query, clarification, and tool-call responses remain blocked or pending. The two temporary ASGI processes were stopped after the checks.
