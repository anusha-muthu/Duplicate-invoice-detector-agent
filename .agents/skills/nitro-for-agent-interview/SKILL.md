---
name: nitro-for-agent-interview
description: Nitro for Agent Interview and proposal helper. Use to ask one blocking question at a time or to create/revise interview.md, proposal.md, assumptions.md, and unresolved_questions.md for one change.
---

# Nitro for Agent Interview Skill

Run only the Interview and Proposal preparation phase for one change directory.

## Inputs

Read:

- `interview.md`
- `proposal.md` if present
- `assumptions.md` if present
- `unresolved_questions.md` if present
- user-provided prompt, requirement, notes, or revision request

## Behavior

- For IAT technical unknowns, consult the `toolkitdocs` MCP first when the answer may be available in current IAT docs. Do not ask the user technical questions that current docs can answer.
- Ask exactly one blocking question when an unknown affects proposal-level behavior.
- Include why the question matters, a recommended answer, options, and impact.
- Record answered questions and decisions in `interview.md`.
- Record safe defaults in `assumptions.md` only for very low-risk details.
- Record non-blocking deferred questions in `unresolved_questions.md` only with explicit justification.
- Create or revise `proposal.md` only when no proposal-level blocking questions remain.

## Blocking Criteria

Treat an unknown as blocking when the answer changes any proposal-level contract:

- user-visible behavior
- accepted inputs
- generated outputs
- tool selection or routing behavior
- acceptance criteria
- validation expectations
- required integrations
- human approval or human-in-the-loop behavior
- security, privacy, or data handling behavior

If the user or developer supplies a real LLM configuration and expects the built
agent to use it, treat live LLM validation approval as a blocking question unless
the request already explicitly authorizes live model calls. A valid config proves
the target is available to configure; it is not by itself approval to spend
credentials, call the model, or replace live behavior with hardcoded responses.

When any blocking unknown exists, write exactly one active question in `interview.md`, stop, and return control to `$nitro-for-agent-workflow`. Do not create or revise `proposal.md` in that pass.

Prefer asking over assuming. Only proceed without a question when the requirement already defines the behavior clearly enough for proposal approval.

If `toolkitdocs` is unavailable and the missing current IAT behavior affects proposal-level feasibility or acceptance criteria, record that limitation and ask one blocking question instead of inventing SDK-specific behavior.

## Deferrable Questions

Use `unresolved_questions.md` only for questions that are very non-blocking.

A question is deferrable only when all of these are true:

- It does not change proposal-level requirements or acceptance criteria.
- A safe default exists.
- The safe default is recorded in `assumptions.md`.
- The phase that should resolve it is clear.

Write each deferred question in this structured format:

```md
### DQ001: <question>

Why non-blocking: <reason>
Default assumption: <safe default recorded in assumptions.md>
Resolve by phase: Design | Tasks | Build
Affects user-visible behavior: no
```

Do not use free-form bullets for deferred questions.

## Proposal Structure

Use these sections:

- Why
- What Changes
- Impact
- Summary
- Problem Statement
- Target Users
- Goals
- Non-Goals
- Functional Requirements
- Non-Functional Requirements
- Inputs And Outputs
- Constraints
- Success Metrics
- Acceptance Criteria

## Outputs

Write only:

- `interview.md`
- `proposal.md`
- `assumptions.md`
- `unresolved_questions.md`

## Hard Rules

- Do not write approvals.
- Do not write `design.md`, `tasks.md`, task contracts, build artifacts, or validation artifacts.
- Do not move user-visible behavior questions to `unresolved_questions.md`.
- Return a concise summary and the next parent action.
