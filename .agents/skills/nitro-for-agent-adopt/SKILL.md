---
name: nitro-for-agent-adopt
description: Add, update, or check Nitro for Agent in an existing project when the user asks in plain language to add, adopt, install, repair, upgrade, check, or verify Nitro for Agent.
---

# Nitro for Agent Adoption

Use this skill for an existing project. The packaged Python runtime owns platform checks, layout discovery, ownership, hashing, conflicts, planning, readiness, recovery, verification, and writes. Do not reproduce those decisions in conversation.

## Check an Existing Project

When the user asks to check or verify Nitro for Agent, do not start adoption or repair automatically.

1. Confirm the current directory is the intended project.
1. Run `python3 "$HOME/.agents/skills/nitro-for-agent-adopt/scripts/run.py" --check-readiness --json`.
1. If readiness passes, run the same bootstrap with `--verify --json`.
1. Explain the readiness and managed-project verification results in plain language, including the named issue and next action when either check fails. Do not show JSON or installed runtime paths.
1. If the project has not been adopted, explain that Nitro for Agent is not installed in this project and offer to run the normal adoption preview.
1. Do not apply, repair, upgrade, or recover project content during a check-only request. In a managed project, the runtime may update operation-lock bookkeeping while checking.

## Add Nitro for Agent

1. Confirm the current directory is the intended existing project.
1. Run `python3 "$HOME/.agents/skills/nitro-for-agent-adopt/scripts/run.py" --dry-run --json`.
1. Follow the reported outcome instead of inferring an operation from the presence of managed state:
   - `current`: run `--check-readiness --json`, then `--verify --json` when readiness passes. Report that Nitro for Agent is already installed and ready only when both checks pass. Do not request approval or apply the plan.
   - `update_available`: report the project version and installed version, explain that no files changed, and ask the user to say `Update Nitro for Agent in this project.` Do not preview or apply the update automatically.
   - `repair_required`: run `--check-readiness --json`, explain only the prerequisite or state repair proven by that result, request approval, then run `--repair-readiness --json`. Do not apply the managed files again.
   - `ready` with operation `adopt`: continue with the adoption procedure below.
   - `blocked`: explain the named issue and stop.
1. For adoption, explain the planned files, shared sections, and recorded application layout in plain language. Do not show JSON, the installed runtime path, or the plan digest.
1. If the result reports an ambiguous layout, ask only which existing directory owns that role, then repeat the preview with the matching root option.
1. If the result reports a file conflict, identify the file and stop. There is no force option.
1. Request one explicit workflow approval for the explained project changes and the runtime's readiness work. Do not claim that toolkitdocs or ORCA needs repair unless a readiness result identifies it. Codex or the operating system may request separate security permission.
1. After approval, run the same bootstrap with `--apply --approved-plan <digest> --json`, preserving every root option used for the approved preview.
1. Translate the result into the installed version, created or adopted files, recorded layout, shared sections, readiness, verification result, and one next action. Do not expose internal commands, paths, digests, or JSON.
1. If the result is `setup_incomplete`, explain the failed prerequisite and tell the user to repeat the same adoption request after correcting it. A repeated request must run `--check-readiness --json`, then `--repair-readiness --json` after approval when repair remains necessary.
1. When verification passes, hand off to `$nitro-for-agent-workflow`.

## Recovery

If the runtime reports `recovery_required`, run `python3 "$HOME/.agents/skills/nitro-for-agent-adopt/scripts/run.py" --recover --dry-run --json`, explain the restore operations, request approval, and apply that recovery digest with `--recover --apply --approved-plan <digest> --json`. Do not begin another adoption or upgrade until recovery succeeds.

## Upgrade

When the user explicitly asks to update or upgrade Nitro for Agent, add `--upgrade` to the dry-run and approved apply commands.

- `current`: check readiness and verify, then report that the project is already current. Do not request approval or apply.
- `repair_required`: follow the readiness-repair path without reconciling the managed files again.
- `refresh`: explain that the installed and project versions match but the installed payload contains revised managed content. List only create, update, and delete actions, request approval, and apply with `--upgrade`.
- `upgrade`: explain the project-to-installed version change and the exact create, update, and delete actions, request approval, and apply with `--upgrade`.
- `blocked`: explain the named conflict or older-runtime problem and stop.

Never describe `unchanged` actions as refreshed, repaired, or reinstalled. Never interpret a repeated add request as approval to update.

## Boundaries

- Never call `nitro-cli new`, `nitro-cli new --force`, or the greenfield IAT project initializer.
- Never move or rename application directories, edit dependency files, or perform Git writes.
- Never bypass a conflict, stale digest, operation lock, platform rejection, or recovery requirement.
- Never ask the user to locate the extension runtime or run its Python entrypoints directly.
- Native Windows, PowerShell, WSL1, native Linux, and projects under `/mnt/<drive>` are unsupported in this release.
