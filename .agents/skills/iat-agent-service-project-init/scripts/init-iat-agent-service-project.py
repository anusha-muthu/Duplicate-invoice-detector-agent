#!/usr/bin/env python3
"""Initialize the standard IAT service and agent project layout."""

from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import importlib.util
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Sequence


# Keep this profile in sync with the published combined SDK profile documented
# beside this helper.  The bootstrap must not create a project whose declared
# Python range lets Poetry select unsupported future Python versions.
SUPPORTED_PYTHON_MINORS = ((3, 11), (3, 12), (3, 13))
PYTHON_RANGE_CANDIDATES = tuple((3, minor) for minor in range(8, 17))


class Summary:
    def __init__(self) -> None:
        self.created = 0
        self.skipped = 0

    def log_created(self, path: Path, is_dir: bool = False) -> None:
        suffix = "/" if is_dir else ""
        print(f"created: {path}{suffix}")
        self.created += 1

    def log_skipped(self, path: Path) -> None:
        print(f"skipped: {path}")
        self.skipped += 1


def installed(module: str) -> bool:
    """Return whether an importable SDK module is available to this Python."""
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        return False


def report_environment_readiness() -> bool:
    """Print the mandatory IAT preflight and return whether Agent SDK work can run."""
    python_ready = sys.version_info >= (3, 11)
    agent_sdk_ready = installed("iat_agent")
    service_sdk_ready = installed("iat_service")

    print("IAT environment readiness:")
    print(
        "python: %s (%s; requires Python 3.11 or newer)" %
        ("ready" if python_ready else "not ready", sys.version.split()[0])
    )
    print("iat-agent-sdk: %s" % ("ready" if agent_sdk_ready else "not installed"))
    print("iat-service-sdk: %s" % ("ready" if service_sdk_ready else "not installed"))
    if python_ready and agent_sdk_ready:
        print("environment status: ready for IAT Agent SDK work")
        return True

    missing = []
    if not python_ready:
        missing.append("Python 3.11 or newer")
    if not agent_sdk_ready:
        missing.append("iat-agent-sdk")
    print("environment status: not ready (missing %s)" % ", ".join(missing))
    print(
        "Poetry bootstrap remains opt-in: obtain explicit user approval before "
        "installing dependencies."
    )
    return False


def check_sdk_environment(sdks: Sequence[str]) -> int:
    """Check imports in the caller-selected runtime without creating project files."""
    modules = {
        "agent": ("iat-agent-sdk", "iat_agent.pipelines.pipeline"),
        "service": ("iat-service-sdk", "iat_service.iat_app"),
        "ingestion": ("iat-rag-ingestion-sdk", "iat_rag_ingestion.core.core"),
        "retrieval": ("iat-rag-retrieval-sdk", "iat_rag_retrieval.retriever"),
    }
    print("Python: %s (%s)" % (sys.version.split()[0], sys.executable))
    ready = True
    for sdk in dict.fromkeys(sdks):
        distribution, module = modules[sdk]
        try:
            importlib.import_module(module)
            version = importlib.metadata.version(distribution)
            python_range = importlib.metadata.metadata(distribution).get("Requires-Python", "not declared")
            print("%s: importable, version=%s, Requires-Python=%s" % (distribution, version, python_range))
        except Exception as error:
            ready = False
            print("%s: unavailable (%s)" % (distribution, type(error).__name__))
    print("Public API import checks only; confirm Python/dependency compatibility with package metadata and the project resolver.")
    return 0 if ready else 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a combined IAT Service SDK and Agent SDK project."
    )
    parser.add_argument(
        "--project",
        default=".",
        help="Project directory to initialize. Defaults to the current directory.",
    )
    parser.add_argument(
        "--bootstrap-poetry",
        action="store_true",
        help="Create a new Poetry project and install supplied dependencies.",
    )
    parser.add_argument(
        "--requires-python",
        help="Python requirement range for a new Poetry project.",
    )
    parser.add_argument(
        "--dependency",
        action="append",
        default=[],
        help="Dependency requirement to add with Poetry. Repeat as needed.",
    )
    parser.add_argument(
        "--check-only", action="store_true",
        help="Check selected SDK imports in this interpreter without scaffolding or installation.",
    )
    parser.add_argument(
        "--sdk", action="append", choices=["agent", "service", "ingestion", "retrieval"],
        help="SDK to check; repeat with --check-only. Defaults to Agent and Service.",
    )
    parser.add_argument(
        "--environment-only", action="store_true",
        help="With --bootstrap-poetry, prepare dependencies without application scaffolding.",
    )
    parser.add_argument("--source-name", help="Optional Poetry package source name.")
    parser.add_argument("--source-url", help="Optional Poetry package source URL.")
    return parser.parse_args()


def satisfies_python_clause(version: tuple[int, int], clause: str) -> bool:
    """Evaluate the Poetry range forms accepted by the bootstrap profile."""
    clause = clause.strip()
    if not clause:
        return True
    match = re.fullmatch(r"(\^|~=|==|!=|>=|<=|>|<)?\s*(\d+)(?:\.(\d+))?(?:\.\d+)?", clause)
    if not match:
        raise ValueError("unsupported Python range clause: %s" % clause)
    operator, major_text, minor_text = match.groups()
    target = (int(major_text), int(minor_text or 0))
    operator = operator or "=="
    if operator == "^":
        return version >= target and version < (target[0] + 1, 0)
    if operator == "~=":
        return version >= target and version < (target[0] + 1, 0)
    comparisons = {
        "==": version == target,
        "!=": version != target,
        ">=": version >= target,
        "<=": version <= target,
        ">": version > target,
        "<": version < target,
    }
    return comparisons[operator]


def validate_supported_python_range(requirement: str) -> Optional[str]:
    """Reject ranges that include Python versions outside the SDK profile."""
    try:
        allowed = [
            version
            for version in PYTHON_RANGE_CANDIDATES
            if all(satisfies_python_clause(version, clause) for clause in requirement.split(","))
        ]
    except ValueError as error:
        return "%s; use an explicit range such as >=3.11,<3.14." % error
    if not allowed:
        return "--requires-python %r has no supported Python versions; use >=3.11,<3.14." % requirement
    unsupported = [version for version in allowed if version not in SUPPORTED_PYTHON_MINORS]
    if unsupported:
        return (
            "--requires-python %r includes Python versions unsupported by the combined IAT SDK profile; "
            "use a range contained within >=3.11,<3.14."
        ) % requirement
    return None


def validate_poetry_args(args: argparse.Namespace) -> Optional[str]:
    poetry_args_used = (
        args.requires_python is not None
        or bool(args.dependency)
        or args.source_name is not None
        or args.source_url is not None
    )
    if poetry_args_used and not args.bootstrap_poetry:
        return (
            "Poetry-specific arguments require --bootstrap-poetry. "
            "Run scaffold-only mode without them, or add --bootstrap-poetry."
        )
    if not args.bootstrap_poetry:
        return None
    if not args.requires_python or not args.requires_python.strip():
        return "--bootstrap-poetry requires --requires-python <range>."
    python_range_error = validate_supported_python_range(args.requires_python)
    if python_range_error:
        return python_range_error
    if not args.dependency:
        return "--bootstrap-poetry requires at least one --dependency <requirement>."
    if any(not dependency.strip() for dependency in args.dependency):
        return "--dependency values must not be blank."
    if bool(args.source_name) != bool(args.source_url):
        return "--source-name and --source-url must be supplied together."
    if args.source_name is not None and not args.source_name.strip():
        return "--source-name must not be blank."
    if args.source_url is not None and not args.source_url.strip():
        return "--source-url must not be blank."
    return None


def ensure_dir(path: Path, summary: Summary) -> None:
    if path.is_dir():
        return
    path.mkdir(parents=True, exist_ok=True)
    summary.log_created(path, is_dir=True)


def copy_file_if_missing(src: Path, dest: Path, summary: Summary) -> None:
    if dest.exists() or dest.is_symlink():
        summary.log_skipped(dest)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    summary.log_created(dest)


def sanitized_project_name(project_dir: Path) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", project_dir.name.lower()).strip("-")
    return name or "iat-project"


def distribution_name(requirement: str) -> str:
    """Return the distribution name from a Poetry requirement without extra deps."""
    match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", requirement)
    if not match:
        raise ValueError("Cannot determine distribution name from --dependency: %s" % requirement)
    return match.group(1)


def command_text(command: Sequence[str]) -> str:
    return shlex.join(list(command))


def run_poetry(command: List[str], project_dir: Path) -> bool:
    print("running: %s" % command_text(command))
    result = subprocess.run(command, cwd=project_dir, check=False)
    if result.returncode:
        print(
            "Poetry command failed (exit %s): %s" %
            (result.returncode, command_text(command)),
            file=sys.stderr,
        )
        return False
    return True


def print_poetry_summary(project_dir: Path, summary: Summary, dependencies: List[str], result: str) -> None:
    print()
    print("Poetry bootstrap summary:")
    print("scaffold files: created=%s, skipped=%s" % (summary.created, summary.skipped))
    print(
        "pyproject.toml: %s" %
        ("present" if (project_dir / "pyproject.toml").exists() else "absent")
    )
    print("poetry.lock: %s" % ("present" if (project_dir / "poetry.lock").exists() else "absent"))
    print(".venv: %s" % ("present" if (project_dir / ".venv").exists() else "absent"))
    print("dependencies: %s" % ", ".join(dependencies))
    print("verification: %s" % result)


def bootstrap_poetry(args: argparse.Namespace, project_dir: Path, summary: Summary) -> int:
    manifest = project_dir / "pyproject.toml"
    lockfile = project_dir / "poetry.lock"
    existing_metadata = [manifest, lockfile]
    if args.environment_only:
        existing_metadata.extend(project_dir / name for name in (
            "uv.lock", "Pipfile", "Pipfile.lock", "setup.py", "setup.cfg",
        ))
        existing_metadata.extend(project_dir.glob("requirements*.txt"))
    preserved = next((path.name for path in existing_metadata if path.exists()), None)
    if preserved:
        print("Poetry bootstrap skipped: existing %s is preserved." % preserved)
        print_poetry_summary(project_dir, summary, args.dependency, "skipped (existing project files)")
        return 0
    if shutil.which("poetry") is None:
        print("Poetry bootstrap failed: poetry was not found on PATH.", file=sys.stderr)
        print_poetry_summary(project_dir, summary, args.dependency, "not run (Poetry unavailable)")
        return 1

    commands = [
        [
            "poetry", "init", "--name", sanitized_project_name(project_dir),
            "--python", args.requires_python, "--no-interaction",
        ],
        ["poetry", "config", "virtualenvs.in-project", "true", "--local"],
    ]
    if args.source_name:
        commands.append(["poetry", "source", "add", args.source_name, args.source_url])
    for dependency in args.dependency:
        command = ["poetry", "add", dependency]
        if args.source_name:
            command.extend(["--source", args.source_name])
        commands.append(command)
    commands.append(["poetry", "install"])

    for command in commands:
        if not run_poetry(command, project_dir):
            print_poetry_summary(project_dir, summary, args.dependency, "failed")
            return 1
    for dependency in args.dependency:
        try:
            distribution = distribution_name(dependency)
        except ValueError as error:
            print(str(error), file=sys.stderr)
            print_poetry_summary(project_dir, summary, args.dependency, "failed")
            return 1
        command = [
            "poetry", "run", "python", "-c",
            "import importlib.metadata; print(importlib.metadata.version(%r))" % distribution,
        ]
        if not run_poetry(command, project_dir):
            print_poetry_summary(project_dir, summary, args.dependency, "failed")
            return 1
    print_poetry_summary(project_dir, summary, args.dependency, "succeeded")
    return 0


def main() -> int:
    args = parse_args()

    if args.check_only:
        if any((args.bootstrap_poetry, args.environment_only, args.requires_python,
                args.dependency, args.source_name, args.source_url)):
            print("error: --check-only cannot be combined with bootstrap arguments", file=sys.stderr)
            return 2
        return check_sdk_environment(args.sdk or ["agent", "service"])
    if args.sdk or (args.environment_only and not args.bootstrap_poetry):
        print("error: --sdk requires --check-only; --environment-only requires --bootstrap-poetry", file=sys.stderr)
        return 2

    # Always show the preflight, including invalid bootstrap requests. Do not
    # block non-destructive scaffolding: the caller must report a failed check
    # and obtain approval before opting into dependency installation.
    if not args.environment_only:
        report_environment_readiness()

    validation_error = validate_poetry_args(args)
    if validation_error:
        print("error: %s" % validation_error, file=sys.stderr)
        return 2

    script_dir = Path(__file__).resolve().parent
    templates_dir = script_dir.parent / "templates"
    project_dir = Path(args.project).expanduser()
    project_dir.mkdir(parents=True, exist_ok=True)
    project_dir = project_dir.resolve()

    summary = Summary()
    if args.environment_only:
        return bootstrap_poetry(args, project_dir, summary)

    ensure_dir(project_dir / "app_agents" / "lambdas", summary)
    ensure_dir(project_dir / "services" / "routers", summary)
    ensure_dir(project_dir / "resources", summary)

    copy_file_if_missing(templates_dir / "AGENTS.md", project_dir / "AGENTS.md", summary)
    copy_file_if_missing(templates_dir / "gitignore", project_dir / ".gitignore", summary)
    copy_file_if_missing(templates_dir / "agents" / "main.py", project_dir / "app_agents" / "main.py", summary)
    copy_file_if_missing(templates_dir / "services" / "app.py", project_dir / "services" / "app.py", summary)
    copy_file_if_missing(
        templates_dir / "resources" / "agent-config.yaml",
        project_dir / "resources" / "agent-config.yaml",
        summary,
    )
    copy_file_if_missing(
        templates_dir / "resources" / "service-config.yaml",
        project_dir / "resources" / "service-config.yaml",
        summary,
    )

    print()
    print("IAT project initialization complete.")
    print(f"created count: {summary.created}")
    print(f"skipped count: {summary.skipped}")
    if args.bootstrap_poetry:
        return bootstrap_poetry(args, project_dir, summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
