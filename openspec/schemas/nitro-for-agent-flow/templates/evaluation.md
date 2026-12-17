# Evaluation Report

Evaluation execution is optional but highly recommended after Validation is approved.

## Decision

State whether Evaluation passed, failed, was skipped, or is blocked with a supported status.
Supported statuses: `passed`, `skipped`, `blocked_config_input`, `blocked_auth`, `blocked_config`, `blocked_runtime`, `failed`.

## Evaluation Plan Reviewed

- evaluation_plan.md

## Golden Test Results

- Record each case ID, redacted input reference, assertions, result, and redacted response/trace evidence.

## Rubric Results

- Record output-quality checks against the approved rubric.

## Runtime Checks

- Record the runtime surface/entrypoint, redacted command/request evidence, response/trace evidence, complete request-to-response attestation, config readiness, config references, override variable names, auth/session status, and `mock_or_stub` attestation.

## File/Artifact Checks

- Record required file, config, log, or output checks.

## Blockers Or Failures

- List missing values, missing examples, missing rubric criteria, auth issues, runtime failures, or quality failures.

## Secret Handling

- Do not include credential values, tokens, authorization headers, private endpoint query strings, or raw sensitive prompts/responses. Record only redacted evidence and environment-variable or secret-manager reference names.
