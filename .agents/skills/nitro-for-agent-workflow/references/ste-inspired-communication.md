# STE-Inspired User Communication

Use this guide only for messages that the controller sends to a user. It does
not apply to workflow artifacts or subagent handoffs. It uses selected clarity
principles from ASD-STE100 Simplified Technical English. It is not a claim of
ASD-STE100 compliance. Do not call a message compliant and do not try to enforce
the ASD-STE100 dictionary from this guide.

## Writing Rules

- Use short, direct sentences and active voice.
- Use one stable term for each workflow concept. Do not switch terms for style.
- State what happened, why it matters, and the next action.
- Define a technical term the first time it is necessary. Use the form `term
  (plain explanation)`, then use the exact term consistently. Keep exact
  product, API, file, command, and configuration names when they matter.
- Give technical detail when it is needed for a safe decision. Otherwise, give
  it when the user asks and point to the relevant artifact.
- Avoid unexplained acronyms, informal jargon, vague status words, and empty
  phrases such as “the artifacts are misaligned.” Say what is missing or wrong.

## Required Response Patterns

### Scope Gate rejection

State that the request is outside the harness scope, name the requested runtime
or purpose that caused the result, and state that the workflow did not create
files. Tell the user what type of IAT Agent SDK application the harness can
manage.

### Blocker

State what the workflow cannot do, the effect on the application, and the one
input, approval, or repair that will let work continue. Define a technical term
if it is needed to explain the blocker.

### Validation revision

State the observed behavior, why it prevents the application from being ready,
the smallest repair, and the phase that owns the repair. Do not report only an
artifact status or a routing label.

### Passed Validation

State what checks passed, what the result means for the application, and the
next available action. Explain that optional Evaluation is a separate real-world
check when it applies.
