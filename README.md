# Duplicate invoice detection

The demo uses a fictional invoice snapshot and a local IAT agent with Ollama `qwen3:1.7b`. Review decisions and audit notes are stored separately from invoice records in the mock queue at `.local/invoice-review-queue.json`. The queue stays accessible while the model is unavailable.

## Start the browser and queue

Run from the project root:

```bash
poetry run uvicorn services.app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/`. Submit a scan or target an invoice or supplier. In the queue, open a case to compare source records, examine unpaid exposure, or save a disposition with an optional note. A rescan reuses matching case IDs. A stale review must be refreshed before it can be updated.

## Local model and pending verification

IAT Agent SDK 3.1.0 uses its existing OpenAI-compatible client to send requests directly to local Ollama at `http://127.0.0.1:11434/v1/chat/completions`. The demo uses only local Qwen and reports model unavailability as an error. Deterministic query handling remains an inactive fallback.

WSL mirrored networking reaches Ollama at `http://127.0.0.1:11434`. Ollama lists the local `qwen3:1.7b` tag with the `tools` capability. Set the verified loopback origin and check the model list:

```bash
export DUPLICATE_INVOICE_OLLAMA_URL=http://127.0.0.1:11434
curl --noproxy '*' --fail --silent --show-error --connect-timeout 4 --max-time 8 \
  "${DUPLICATE_INVOICE_OLLAMA_URL%/}/api/tags"
```

Confirm `qwen3:1.7b` is listed, then start the browser service with the environment variable exported. Live browser proof requires a scan, an invoice lookup, a supplier lookup, and a clarification follow-up. Correlate the browser request and displayed evidence with the actual tool call, model tag, typed arguments, and source record IDs.

Run offline tests with `poetry run python -m unittest discover -s tests`. These tests verify the application behavior that is independent of Ollama. Live browser proof remains pending until the required local requests succeed.
