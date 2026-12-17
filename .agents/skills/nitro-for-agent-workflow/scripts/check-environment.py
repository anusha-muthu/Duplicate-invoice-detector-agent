#!/usr/bin/env python3
"""Run the lightweight, read-only IAT environment preflight."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path


IAT_DOCS_URL = "IAT:https://iip.oraclecorp.com/docs/iat/latest/llms.txt"
TOOLKITDOCS_MCP_ARGS = ("--urls", IAT_DOCS_URL, "--follow-redirects")
NITRO_FOR_AGENT_DOCS_BASE_URL = "https://iip.oraclecorp.com/docs/nitro-for-agent-extension"
MINIMUM_PYTHON = (3, 11)
IAT_NAME = re.compile(r"(?:iat|orca)", re.IGNORECASE)
PACKAGE_NAME = re.compile(r"^\s*([A-Za-z0-9_.-]+)")
PROJECT_MARKERS = {
    "pyproject.toml", "poetry.lock", "uv.lock", "requirements.txt",
    "requirements-dev.txt", "setup.py", "setup.cfg", "tox.ini",
}
HARNESS_ONLY = {".agents", ".codex", ".nitro", "openspec", "AGENTS.md", "INSTRUCTIONS.md", "README.md", "requirements-template.md", "VERSION", "orca-plugin-specs.json"}
GIT_METADATA = {".git", ".gitignore"}
STARTER_DIRECTORIES = {"resources", "tests"}
MANAGED_STATE = Path(".nitro/nitro-for-agent/project-state.json")


def managed_project_state(project_root: Path) -> tuple[dict | None, str | None]:
    path = project_root / MANAGED_STATE
    if not path.is_file():
        return None, "managed project state is missing; run $nitro-for-agent-adopt or the printed repair command"
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        return None, "managed project state is not valid UTF-8 JSON"
    if state.get("schemaVersion") != 1 or state.get("origin") not in {"greenfield", "adopted"}:
        return None, "managed project state has an unsupported schema or origin"
    if state.get("readiness") != {"status": "ready"}:
        return None, "managed project setup is incomplete; repeat the same Nitro for Agent adoption or setup request"
    layout = state.get("layout")
    if not isinstance(layout, dict) or set(layout) != {"agentRoot", "serviceRoot", "resourceRoot", "testRoot"}:
        return None, "managed project state has an invalid layout mapping"
    root = project_root.resolve()
    for role, relative in layout.items():
        if relative is None:
            continue
        path = Path(relative) if isinstance(relative, str) else Path("/")
        resolved = (root / path).resolve()
        if path.is_absolute() or ".." in path.parts or root not in resolved.parents or not resolved.is_dir():
            return None, f"managed project layout {role} does not reference a safe existing directory"
    return state, None


def is_user_requirement_file(path: Path) -> bool:
    return path.is_file() and path.suffix == ".md" and "requirement" in path.stem.casefold()


def has_non_template_content(path: Path, template: Path) -> bool:
    """Recognize exact installed starter templates or comment-only placeholders."""
    try:
        if template.is_file():
            return path.read_bytes() != template.read_bytes()
        return any(line.strip() and not line.lstrip().startswith("#") for line in path.read_text(encoding="utf-8").splitlines())
    except (OSError, UnicodeDecodeError):
        return True


def is_nitro_starter_entry(entry: Path) -> bool:
    if entry.name in HARNESS_ONLY or entry.name in GIT_METADATA or is_user_requirement_file(entry):
        return True
    templates = entry.parent / ".agents" / "skills" / "iat-agent-service-project-init" / "templates"
    if entry.is_dir() and entry.name in STARTER_DIRECTORIES:
        return not any(has_non_template_content(path, templates / entry.name / path.relative_to(entry)) for path in entry.rglob("*") if path.is_file())
    if entry.is_dir() and entry.name == "app_agents":
        starter_files = {path.relative_to(entry).as_posix() for path in entry.rglob("*") if path.is_file()}
        return starter_files <= {"main.py", "lambdas/.gitkeep"} and not any(
            has_non_template_content(entry / relative, templates / "agents" / relative) for relative in starter_files
        )
    if entry.is_dir() and entry.name == "services":
        return {path.relative_to(entry).as_posix() for path in entry.rglob("*") if path.is_file()} == {"app.py"} and not has_non_template_content(entry / "app.py", templates / "services" / "app.py")
    return False


def classify_project(project_root: Path) -> tuple[str, str]:
    """Classify without modifying the project or treating harness files as source."""
    if not project_root.exists():
        return "greenfield", "project directory does not exist"
    entries = list(project_root.iterdir())
    if not entries:
        return "greenfield", "project directory is empty"
    if any((project_root / marker).exists() for marker in PROJECT_MARKERS):
        return "brownfield", "existing project manifest or lockfile detected"
    meaningful = [entry for entry in entries if not is_nitro_starter_entry(entry)]
    if not meaningful:
        return "greenfield", "only Nitro for Agent starter files and requirement inputs are present"
    return "brownfield", "existing project files detected"


def add_iat_requirement(candidates: set[str], value: str) -> None:
    match = PACKAGE_NAME.match(value)
    if match and IAT_NAME.search(match.group(1)):
        candidates.add(match.group(1))


def declared_iat_packages(project_root: Path) -> list[str]:
    candidates: set[str] = set()
    pyproject = project_root / "pyproject.toml"
    if pyproject.is_file():
        content = pyproject.read_text(encoding="utf-8")
        for line in content.splitlines():
            assignment = re.match(r"\s*([A-Za-z0-9_.-]+)\s*=", line)
            if assignment:
                add_iat_requirement(candidates, assignment.group(1))
        for quoted in re.findall(r"['\"]([^'\"]+)['\"]", content):
            add_iat_requirement(candidates, quoted)
    for requirements in (project_root / "requirements.txt", project_root / "requirements-dev.txt"):
        if requirements.is_file():
            for line in requirements.read_text(encoding="utf-8").splitlines():
                if not line.lstrip().startswith("#"):
                    add_iat_requirement(candidates, line)
    return sorted(candidates, key=str.casefold)


def poetry_project(project_root: Path) -> bool:
    pyproject = project_root / "pyproject.toml"
    return (project_root / "poetry.lock").is_file() or (pyproject.is_file() and "[tool.poetry]" in pyproject.read_text(encoding="utf-8"))


def installed_version(project_root: Path, distribution: str) -> str | None:
    if poetry_project(project_root):
        if not shutil.which("poetry"):
            return None
        code = f"import importlib.metadata; print(importlib.metadata.version({distribution!r}))"
        result = subprocess.run(
            ["poetry", "run", "python", "-c", code],
            cwd=project_root,
            text=True,
            capture_output=True,
            check=False,
        )
        return result.stdout.strip() if result.returncode == 0 else None
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return None


def package_checks(project_root: Path) -> tuple[list[dict[str, object]], list[str]]:
    packages = []
    missing = []
    for name in declared_iat_packages(project_root):
        version = installed_version(project_root, name)
        if version is None:
            missing.append(name)
        packages.append({"name": name, "installed_version": version, "installed": version is not None})
    return packages, missing


def package_manager(project_root: Path) -> str | None:
    if poetry_project(project_root) and shutil.which("poetry"):
        return "poetry"
    if (project_root / "uv.lock").is_file() and shutil.which("uv"):
        return "uv"
    if (project_root / "requirements.txt").is_file() and Path(sys.executable).is_file():
        return "pip"
    if (project_root / "pyproject.toml").is_file() and Path(sys.executable).is_file():
        return "python"
    return None


def toolkitdocs_available() -> bool:
    return shutil.which("toolkitdocs") is not None


def toolkitdocs_configured(project_root: Path) -> bool:
    path = project_root / ".codex" / "config.toml"
    if not path.is_file():
        return False
    try:
        toolkit = tomllib.loads(path.read_text(encoding="utf-8")).get("mcp_servers", {}).get("toolkitdocs", {})
    except (OSError, UnicodeError, tomllib.TOMLDecodeError, AttributeError):
        return False
    return (
        isinstance(toolkit, dict)
        and toolkit.get("command") == "toolkitdocs"
        and toolkit.get("enabled") is True
        and isinstance(toolkit.get("args"), list)
        and all(argument in toolkit["args"] for argument in TOOLKITDOCS_MCP_ARGS)
    )


def python_supported(version: tuple[int, int] | None = None) -> bool:
    return (version or sys.version_info[:2]) >= MINIMUM_PYTHON


def prerequisites_reference(project_root: Path) -> str:
    version_path = project_root / "VERSION"
    if version_path.is_file():
        version = version_path.read_text(encoding="utf-8").strip()
        if re.fullmatch(r"\d+\.\d+\.\d+", version):
            return f"{NITRO_FOR_AGENT_DOCS_BASE_URL}/v{version}/get-started/prerequisites/"
    return "the Prerequisites page for this Nitro for Agent extension version"


def write_report(change_dir: Path, report: dict[str, object]) -> Path:
    report_path = change_dir / "workspace" / "environment_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Environment Preflight",
        "",
        f"- Status: `{report['status']}`",
        f"- Project mode: `{report['project_mode']}` ({report['project_mode_reason']})",
        f"- Installation origin: `{report['installation_origin'] or 'unavailable'}`",
        f"- Managed layout: `{json.dumps(report['layout'], sort_keys=True) if report['layout'] else 'unavailable'}`",
        f"- Version policy: `{report['version_policy']}`",
        f"- Python: `{report['python_version']}` ({report['python_executable']}; requires Python 3.11 or later)",
        f"- Package manager: `{report['package_manager'] or 'not detected'}`",
        f"- toolkitdocs command: `{'available' if report['toolkitdocs_available'] else 'missing'}`",
        f"- toolkitdocs MCP config: `{'configured' if report['toolkitdocs_configured'] else 'missing or incomplete'}`",
    ]
    if not report["iat_packages"]:
        lines.extend(["", "## IAT requirements", "", "- No declared IAT package was found; use toolkitdocs to establish the project requirement before technical phases."])
    if report["project_mode"] == "brownfield":
        lines.extend(["", "## Brownfield policy", "", "- Preserve existing IAT SDK constraints and lockfiles. Upgrade only after explicit user migration approval."])
    else:
        lines.extend(["", "## Greenfield policy", "", "- Resolve the latest supported IAT SDK requirements from toolkitdocs, obtain bootstrap approval, and rerun this preflight."])
    if report["missing_packages"]:
        lines.extend(["", "## Missing IAT packages", "", *[f"- `{name}`" for name in report["missing_packages"]]])
    if not report["toolkitdocs_available"] or not report["toolkitdocs_configured"]:
        lines.extend(["", "toolkitdocs must be installed and configured before technical phases can run. Session-level MCP availability is checked by the controller."])
    if report["status"] != "ready":
        lines.extend(["", "## Next actions", ""])
        if report.get("managed_state_error"):
            lines.append(f"- {report['managed_state_error']}.")
        if not report["toolkitdocs_available"] or not report["toolkitdocs_configured"]:
            if not report["toolkitdocs_available"]:
                lines.append("- The `toolkitdocs` executable is missing from `PATH`. Install or restore it, then run `toolkitdocs --help`.")
            if not report["toolkitdocs_configured"]:
                lines.append("- The project-local toolkitdocs MCP configuration is missing or incomplete. Restore the `[mcp_servers.toolkitdocs]` block in `.codex/config.toml` from the generated template.")
            lines.append("- Restart Codex from the project root, then run `codex mcp list` and confirm that `toolkitdocs` is visible.")
            lines.append(f"- Setup instructions: {prerequisites_reference(change_dir.parents[2])}")
        if not report["iat_packages"] and report["project_mode"] == "greenfield":
            lines.append("- This fresh project has no declared IAT packages yet. After toolkitdocs is available, continue the workflow so it can resolve current requirements and ask for Poetry bootstrap approval.")
        elif report["missing_packages"]:
            lines.append("- Restore the declared IAT packages in the existing project. Do not change its dependency constraints or lockfile unless you explicitly approve a migration.")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("change_id")
    parser.add_argument("--project-root", type=Path, default=None)
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    harness_root = script_dir.parents[3]
    project_root = (args.project_root or harness_root).resolve()
    change_dir = project_root / "openspec" / "changes" / args.change_id
    if not change_dir.is_dir():
        print(f"missing change directory: {change_dir}", file=sys.stderr)
        return 2

    packages, missing_packages = package_checks(project_root)
    managed_state, managed_state_error = managed_project_state(project_root)
    project_mode, project_mode_reason = classify_project(project_root)
    manager = package_manager(project_root)
    docs_available = toolkitdocs_available()
    docs_configured = toolkitdocs_configured(project_root)
    python_ok = python_supported()
    if managed_state_error:
        status = "managed_state_required"
    elif not python_ok:
        status = "unsupported_python"
    elif poetry_project(project_root) and not shutil.which("poetry"):
        status = "blocked_poetry"
    elif not packages:
        status = "needs_requirements"
    elif not docs_available or not docs_configured:
        status = "blocked_toolkitdocs"
    elif missing_packages:
        status = "needs_install"
    else:
        status = "ready"
    report = {
        "status": status,
        "project_mode": project_mode,
        "project_mode_reason": project_mode_reason,
        "version_policy": "latest_toolkitdocs" if project_mode == "greenfield" else "preserve_existing",
        "installation_origin": managed_state["origin"] if managed_state else None,
        "layout": managed_state["layout"] if managed_state else None,
        "managed_state_error": managed_state_error,
        "python_executable": sys.executable,
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "package_manager": manager,
        "iat_packages": packages,
        "missing_packages": missing_packages,
        "toolkitdocs_available": docs_available,
        "toolkitdocs_configured": docs_configured,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    report_path = write_report(change_dir, report)
    print(json.dumps({**report, "report": str(report_path)}, indent=2))
    return 0 if status == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
