---
name: iat-toolkitdocs-setup
description: Install, verify, configure, or troubleshoot the toolkitdocs MCP server for standalone IAT skills. Use when users ask to connect IAT skills to IAT docs, set up IAT docs MCP, verify toolkitdocs availability, register toolkitdocs with Codex, troubleshoot missing toolkitdocs tools, or prepare standalone ORCA/Codex IAT skill usage without the A4A harness.
---

# IAT Toolkitdocs Setup

Use this skill to make IAT documentation available to standalone IAT skills through `toolkitdocs`.

Read `references/toolkitdocs-workflow.md` before changing MCP configuration or diagnosing a missing docs connection.

## Default docs source

Use the latest IAT docs index unless the user explicitly supplies another source:

```text
IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt
```

Keep `/latest/llms.txt` as the configured source. Do not replace it with a pinned version URL in MCP registration.

## Python helper

Use the bundled helper for repeatable checks:

The helper requires Python 3.9 or newer.

```bash
python ~/.agents/skills/iat-toolkitdocs-setup/scripts/setup-toolkitdocs.py --client codex --check-only
```

To install and register toolkitdocs for Codex:

```bash
python ~/.agents/skills/iat-toolkitdocs-setup/scripts/setup-toolkitdocs.py --client codex --install --register
```

The helper supports:

- `--check-only`
- `--install`
- `--client codex`
- `--register`
- `--docs-url <name:url>`

For non-Codex clients, use the helper to verify `uv` and `toolkitdocs`, then print the MCP stdio command shape. Do not pretend the helper can configure every client.

## Setup states

Use these states consistently:

- `session-ready`: toolkitdocs MCP tools are callable in the current assistant session.
- `configured-but-session-stale`: client registration exists with the required IAT URL, but the current session cannot see toolkitdocs tools yet. Ask the user to restart the assistant client.
- `not-configured`: toolkitdocs is missing, the MCP server is not registered, or the configured docs URL is incomplete.
- `setup-blocked`: installation, registration, or verification failed because of a real blocker such as missing `uv`, package install failure, proxy/certificate failure, or MCP command failure.

## Docs-first use

When toolkitdocs is `session-ready`, fetch the IAT docs index first, then fetch only the relevant SDK pages for the task.

Use toolkitdocs as the preferred source for version-sensitive SDK behavior, schema/config changes, generated YAML, MCP/tool configuration, and ingestion pipeline authoring.

If toolkitdocs is unavailable, clearly state what could not be verified from current docs and use local repo code or installed package metadata only when that is acceptable for the task.
