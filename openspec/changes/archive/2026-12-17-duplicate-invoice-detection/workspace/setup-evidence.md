# Setup evidence

- Nitro registered `app_agents/`, `resources/`, `services/`, and `tests/` after the approved layout preview. Managed-project verification passed.
- The Poetry bootstrap created `pyproject.toml`, `poetry.toml`, `poetry.lock`, and `.venv` using the approved SDK versions. Dependency installation succeeded. The helper's final `poetry install` attempted to install the repository itself and exited with `No file/folder found for package nitro-demo`. `poetry install --no-root` succeeded against the lockfile.
- Nitro environment preflight reported `ready`. The public-API import check through `poetry run python` confirmed IAT Agent SDK 3.1.0 and IAT Service SDK 1.1.28 with Python 3.12.3. Poetry 2.5.3 is available at `/tmp/nitro-demo-poetry/bin/poetry` for this setup.
- `ollama.exe list` succeeded from WSL and listed `qwen3:4b` and `qwen3:4b-prework-base` with the same model ID, plus `qwen3:1.7b` and other tags. The installed model tag for this project remains to be selected if local inference is feasible.
- WSL2 is using NAT. Probes of the Ollama API at WSL localhost and the Windows host gateway on port 11434 both failed with curl exit 7. The startup checks did not request inference or contact any cloud model.

## Local Ollama retry

- Selected the installed `qwen3:4b` tag (model ID `ecd2f678d7dc`).
- Windows Ollama 0.40.22 initially listened on Windows localhost only. A temporary second Ollama process listened on the WSL adapter at `http://172.28.128.1:11434`. Windows received HTTP 200 from that listener's `/api/version` endpoint.
- From WSL, `curl --noproxy '*' --fail --silent --show-error --connect-timeout 4 --max-time 8 http://172.28.128.1:11434/api/version` failed with `curl: (28) Failed to connect to 172.28.128.1 port 11434 after 4068 ms: Timeout was reached`.
- Stopped the temporary listener after probing. No firewall rules were changed. No model inference or browser tool invocation was verified. The user instructed that deterministic mode remain a documented fallback only if the retry fails.

## WSL mirrored networking retry

- A WSL probe outside the Codex sandbox reached `http://127.0.0.1:11434`. Ollama `/api/version` returned `0.40.22`. `/api/tags` listed the local `qwen3:4b` tag with tool support. This resolves the earlier WSL connectivity blocker.
- Restored Poetry 2.5.3 in a temporary directory. The environment check confirmed IAT Agent SDK 3.1.0 and IAT Service SDK 1.1.28. `poetry check --lock` passed. The project manifest and lockfile were preserved.
- With the loopback endpoint set, IAT pipeline initialization through `poetry run` failed with `ImportError: ollama support is not installed`. The native `langchain_ollama` module was absent. A fresh Poetry dry run for the approved extra failed to connect to Artifactory, and a direct WSL probe confirmed a DNS resolution failure for that host. The toolkitdocs index fetch also failed with a DNS error.
- Live browser verification remains pending for the scan, invoice lookup, supplier lookup, and clarification follow-up. The SDK stopped before inference. Cloud and deterministic query modes remained inactive.

## Local model tag revision

- The user directed a switch to `qwen3:1.7b` in the design and product configuration. This supersedes the earlier `qwen3:4b` selection in the proposal and design approvals.
- WSL reached `http://127.0.0.1:11434/api/tags`. Ollama listed `qwen3:1.7b` as local and advertised `completion`, `tools`, and `thinking`.
- IAT Agent SDK remains pinned at 3.1.0. The missing `langchain_ollama` dependency still blocks initialization. Live validation remains pending until real browser tool calls pass. Cloud and deterministic query modes remain inactive.

## Loopback compatibility endpoint revision

- The user approved the existing IAT SDK 3.1.0 `BYO_LLM` OpenAI-compatible client for Ollama's loopback-only Chat Completions endpoint. This supersedes the native provider transport and its separately approved install attempt. The dependency files were verified unchanged.
- Ollama's `/v1/models` listed local `qwen3:1.7b`. The installed SDK initialized the approved graph with the native provider absent. Client construction and tool schema binding were offline checks.
