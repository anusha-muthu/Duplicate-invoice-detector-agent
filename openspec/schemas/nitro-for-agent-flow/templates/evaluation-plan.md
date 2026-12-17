# Evaluation Plan

Evaluation planning is required before Task Breakdown approval. Evaluation execution is optional but highly recommended after Validation is approved.

## Requirement Coverage

- Requirement ID and source:
- User-visible assertion(s):
- Golden case ID(s):

## Golden Test Cases

List 1-3 representative real or realistic cases by default. For every case record:

- Case ID:
- Input fixture or payload source (use a redacted reference, never secrets):
- Runtime injection method (CLI stdin, HTTP request, SDK call, or UI action):
- Expected assertions:
- Rubric threshold:
- Live model/tool expectation (required, not required, or not applicable):

## Rubric Checks

- Criterion ID:
- Pass/fail assertion or scoring threshold:
- Evidence to capture (redacted response field, trace id, or artifact path):

## Runtime Checks

- Runtime surface:
- Runtime command or request procedure:
- Expected response/trace evidence:
- Complete request-to-response flow:
- Approved config path(s):
- Required non-secret runtime override environment-variable names:
- Required secret references (environment-variable or secret-manager reference names only):
- Auth/session preflight:
- Runtime-path attestation required: `mock_or_stub: false`

## File/Artifact Checks

- Check ID:
- Path or artifact reference:
- Expected condition:
