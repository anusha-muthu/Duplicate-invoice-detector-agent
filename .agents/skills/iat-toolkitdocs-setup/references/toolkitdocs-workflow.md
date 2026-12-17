# Toolkitdocs Workflow

Use this reference when an IAT task needs current SDK documentation or when `toolkitdocs` MCP setup must be installed, verified, registered, or repaired.

## Required outcome

Standalone IAT skills should be able to fetch current IAT docs through a `toolkitdocs` MCP server.

Default docs source:

```text
IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

Required for Codex setup:

- `uv` available on `PATH`
- `toolkitdocs` executable installed
- Codex MCP server entry named `toolkitdocs`
- the required `IAT:` docs URL configured
- toolkitdocs MCP tools visible in the current Codex session after any required restart

## Preflight decision tree

1. Check whether toolkitdocs MCP tools are visible in the current session.
   - If yes, treat this as `session-ready` and continue to docs discovery.
2. If tools are not visible and the client is Codex, check registration:
   - `codex mcp get toolkitdocs`
   - If the entry exists and includes `IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt`, treat this as `configured-but-session-stale`; do not reinstall or re-register. Ask the user to restart Codex.
   - If the entry is missing or lacks the required IAT URL, treat this as `not-configured`.
3. If setup or verification fails because of missing prerequisites, install errors, proxy/certificate errors, or MCP command failures, treat this as `setup-blocked`.

Do not continue with docs-required implementation until the state is `session-ready`, unless the user explicitly accepts the limitation.

## Python helper

Prefer the installed helper when available:

The helper requires Python 3.9 or newer.
```bash
python ~/.agents/skills/iat-toolkitdocs-setup/scripts/setup-toolkitdocs.py --client codex --check-only
```

Install and register for Codex:

```bash
python ~/.agents/skills/iat-toolkitdocs-setup/scripts/setup-toolkitdocs.py --client codex --install --register
```

Override the docs URL only when the user explicitly requests it:

```bash
python ~/.agents/skills/iat-toolkitdocs-setup/scripts/setup-toolkitdocs.py --client codex --install --register --docs-url IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

## Manual Codex commands

Check registration:

```bash
codex mcp list
codex mcp get toolkitdocs
```

Install toolkitdocs when missing:

```bash
uv tool install toolkitdocs --index https://artifactory.oci.oraclecorp.com/api/pypi/global-release-pypi/simple
```

Register toolkitdocs in Codex:

```bash
codex mcp add toolkitdocs -- toolkitdocs --urls IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

After registration changes, ask the user to restart Codex before checking for toolkitdocs MCP tools again.

## Non-Codex clients

For clients other than Codex:

- verify `uv` and `toolkitdocs`
- provide the MCP command shape:

```text
toolkitdocs --urls IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

- tell the user to register that stdio command using their client's MCP configuration flow
- do not claim client-specific registration was completed unless that client is explicitly supported by the helper

## Docs-first workflow

Use toolkitdocs for:

- version-sensitive SDK behavior
- schema or config changes
- generated YAML
- MCP/tool configuration
- ingestion pipeline authoring
- any task where current IAT SDK docs can change the correct answer

Toolkitdocs is recommended, but not mandatory, for routine service or agent implementation that touches SDK APIs.

Toolkitdocs is not required for purely local refactors where existing repo code is the source of truth.

When docs are needed:

1. Fetch the IAT `llms.txt` index from the configured latest source.
2. Discover relevant pages from the current index.
3. Fetch only the pages needed for the SDK and feature being changed.
4. Prefer current docs over historical skill text for mutable SDK facts.
5. State limitations clearly if docs are unavailable.

For ingestion pipeline authoring, discover ingestion setup, configuration, schema validation, contextual retrieval, and lexical index pages dynamically from the current `latest` docs index rather than using pinned version URLs.

## Common blockers

If install fails with certificate or proxy errors, ask the user to verify that the active shell environment includes the Oracle Artifactory domain in `NO_PROXY`, for example:

```bash
export NO_PROXY="localhost,127.0.0.1,.local,*.us.oracle.com,.oci.oraclecorp.com"
```

Treat unresolved proxy, certificate, package index, or client registration failures as `setup-blocked`.
