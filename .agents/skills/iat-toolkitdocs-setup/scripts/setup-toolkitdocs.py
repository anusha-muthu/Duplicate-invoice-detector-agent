#!/usr/bin/env python3
"""Install, verify, and register toolkitdocs for IAT skills."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys


DOCS_URL = "IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt"
ARTIFACTORY_INDEX = (
    "https://artifactory.oci.oraclecorp.com/api/pypi/global-release-pypi/simple"
)


def log(message: str) -> None:
    print(message)


def fail(message: str) -> None:
    log(f"setup-blocked: {message}")
    raise SystemExit(2)


def command_output(args: list[str]) -> tuple[int, str]:
    completed = subprocess.run(
        args,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return completed.returncode, completed.stdout


def run_checked(args: list[str], failure_message: str) -> None:
    completed = subprocess.run(args, check=False)
    if completed.returncode != 0:
        fail(failure_message)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install, verify, and register toolkitdocs for IAT skills."
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Check current state without installing or registering.",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Install toolkitdocs with uv when missing.",
    )
    parser.add_argument(
        "--client",
        default="codex",
        help="MCP client to configure. Supported automated client: codex.",
    )
    parser.add_argument(
        "--register",
        action="store_true",
        help="Register toolkitdocs with the selected client when supported.",
    )
    parser.add_argument(
        "--docs-url",
        default=DOCS_URL,
        metavar="<name:url>",
        help="Docs URL argument for toolkitdocs.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.check_only and (args.install or args.register):
        fail("--check-only cannot be combined with --install or --register")

    uv_path = shutil.which("uv")
    if uv_path is None:
        if args.install:
            fail("uv is not on PATH. Install uv first, then rerun this helper.")
        log("not-configured: uv is not on PATH")
        log("Install uv first, then install toolkitdocs.")
        return 1

    toolkitdocs_path = shutil.which("toolkitdocs")
    toolkitdocs_ready = toolkitdocs_path is not None
    if toolkitdocs_ready:
        log(f"toolkitdocs executable: {toolkitdocs_path}")
    else:
        log("toolkitdocs executable: missing")

    if not toolkitdocs_ready and args.install:
        log("Installing toolkitdocs with uv...")
        run_checked(
            [
                uv_path,
                "tool",
                "install",
                "toolkitdocs",
                "--index",
                ARTIFACTORY_INDEX,
            ],
            "toolkitdocs install failed",
        )
        toolkitdocs_path = shutil.which("toolkitdocs")
        if toolkitdocs_path is None:
            fail("toolkitdocs install completed but executable is still not on PATH")
        toolkitdocs_ready = True
        log(f"toolkitdocs executable: {toolkitdocs_path}")

    if args.client != "codex":
        if toolkitdocs_ready:
            log("toolkitdocs is installed.")
        else:
            log("not-configured: toolkitdocs is not installed.")
        log("Automated registration is only supported for Codex.")
        log("Register this MCP stdio command in your client:")
        log(f"toolkitdocs --urls {args.docs_url}")
        return 0 if toolkitdocs_ready else 1

    codex_path = shutil.which("codex")
    if codex_path is None:
        fail("codex command is not on PATH; cannot inspect or update Codex MCP registration")

    _, registration = command_output([codex_path, "mcp", "get", "toolkitdocs"])
    if args.docs_url in registration:
        if not toolkitdocs_ready:
            log(
                "not-configured: Codex MCP registration exists, but toolkitdocs is not installed or not on PATH."
            )
            log("Run with --install, then restart Codex if toolkitdocs tools are not visible.")
            return 1
        log("configured-but-session-stale: Codex MCP registration exists with required docs URL.")
        log("If toolkitdocs tools are not visible in the current session, restart Codex and check again.")
        return 0

    if args.register:
        if not toolkitdocs_ready:
            fail("toolkitdocs is not installed; rerun with --install --register")
        log("Registering toolkitdocs with Codex...")
        run_checked(
            [
                codex_path,
                "mcp",
                "add",
                "toolkitdocs",
                "--",
                "toolkitdocs",
                "--urls",
                args.docs_url,
            ],
            "codex mcp add failed",
        )
        log(
            "configured-but-session-stale: toolkitdocs was registered. Restart Codex, then verify toolkitdocs MCP tools are visible."
        )
        return 0

    log("not-configured: Codex MCP registration for toolkitdocs is missing or does not include:")
    log(args.docs_url)
    log("Run with --install --register to configure Codex, or register manually:")
    log(f"codex mcp add toolkitdocs -- toolkitdocs --urls {args.docs_url}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
