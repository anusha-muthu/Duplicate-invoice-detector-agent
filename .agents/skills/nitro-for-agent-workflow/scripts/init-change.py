#!/usr/bin/env python3
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def usage() -> None:
    print("usage: python .agents/skills/nitro-for-agent-workflow/scripts/init-change.py <change-id>", file=sys.stderr)


def main() -> int:
    if len(sys.argv) != 2:
        usage()
        return 2

    change_id = sys.argv[1]
    if not change_id or change_id.startswith(".") or "/" in change_id or "\\" in change_id or not re.fullmatch(r"[A-Za-z0-9._-]+", change_id):
        print(f"invalid change id: {change_id}", file=sys.stderr)
        print("use letters, numbers, dots, underscores, or dashes; do not start with a dot", file=sys.stderr)
        return 2

    script_dir = Path(__file__).resolve().parent
    root_dir = script_dir.parents[3]
    change_dir = root_dir / "openspec" / "changes" / change_id
    template_dir = root_dir / "openspec" / "schemas" / "nitro-for-agent-flow" / "templates"

    if change_dir.exists():
        print(f"change already exists: openspec/changes/{change_id}", file=sys.stderr)
        return 1

    initial_request = "" if sys.stdin.isatty() else sys.stdin.read()
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for template in ["interview.md", "proposal.md", "spec.md", "assumptions.md", "unresolved_questions.md"]:
        if not (template_dir / template).is_file():
            print(f"missing template: openspec/schemas/nitro-for-agent-flow/templates/{template}", file=sys.stderr)
            return 1

    for directory in [
        change_dir / "specs" / "nitro-for-agent-flows",
        change_dir / "task_contracts",
        change_dir / "approvals",
        change_dir / "workspace",
        change_dir / "build" / "artifacts",
        change_dir / "validation",
    ]:
        directory.mkdir(parents=True, exist_ok=True)

    (change_dir / ".openspec.yaml").write_text(
        f"schema: nitro-for-agent-flow\nchange: {change_id}\ncreated_at: {created_at}\nstatus: active\n",
        encoding="utf-8",
    )

    request_text = initial_request if initial_request else "TBD"
    (change_dir / "input.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "change_id": change_id,
                "created_at": created_at,
                "initial_request": request_text,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    interview = (template_dir / "interview.md").read_text(encoding="utf-8")
    (change_dir / "interview.md").write_text(interview.replace("{{INITIAL_REQUEST}}", request_text), encoding="utf-8")
    (change_dir / "proposal.md").write_bytes((template_dir / "proposal.md").read_bytes())
    (change_dir / "specs" / "nitro-for-agent-flows" / "spec.md").write_bytes((template_dir / "spec.md").read_bytes())
    (change_dir / "assumptions.md").write_bytes((template_dir / "assumptions.md").read_bytes())
    (change_dir / "unresolved_questions.md").write_bytes((template_dir / "unresolved_questions.md").read_bytes())
    (change_dir / "build" / "blockers.md").write_text("# Build Blockers\n\nActive blockers: none\n", encoding="utf-8")
    (change_dir / "workspace" / "delegation_state.md").write_text(
        "# Delegation State\n\nNo phase delegation has started.\n",
        encoding="utf-8",
    )

    print(f"created openspec/changes/{change_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
