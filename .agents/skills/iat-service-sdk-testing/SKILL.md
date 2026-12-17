---
name: iat-service-sdk-testing
description: Use this skill when adding or updating tests for iat-service-sdk code, including unit or integration coverage for routers, app wiring, scope validation, request logging mixins, or other SDK-based service behavior. Trigger it for test creation, regression coverage, or validating behavior changes in SDK-based services.
---

# IAT Service SDK Testing

Use this skill when the task includes test creation or modification for SDK-based services.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/test-patterns.md`.
2. Read `references/example-test-cases.md` if the task maps to a common SDK feature.
3. Prefer the smallest test scope that verifies the target behavior.
4. Align test assertions to actual runtime implementation, not only README examples.
5. Run the narrowest relevant test target available in the environment.

## Testing rules

- Prefer unit tests under `tests/unit/` for validator logic, model behavior, and isolated router behavior.
- Use integration tests under `tests/it/` only when validating composed app behavior or actual HTTP interactions.
- Reuse the repo's style of constructing `APIRouter`, `IATRouterArgs`, and concrete routers for router-focused tests.
- For scope validation, test success, missing data, malformed scope, required action mismatch, and app_id mismatch.

## Default choices

- Test pure helpers directly when possible.
- Mock external systems instead of requiring OCI or real DB access for unit tests.
- Add one focused assertion set per behavior change rather than broad snapshot-style tests.

## Validation loop

1. Confirm the test would fail without the code change.
2. Confirm assertions match the real implementation contract.
3. Confirm mocks cover only external dependencies.
4. Run the narrowest relevant tests.
5. If an existing test appears inconsistent with implementation, prefer implementation-driven expectations and note the discrepancy.

## Gotchas

- Some existing examples and tests do not perfectly match current runtime semantics.
- Router singleton behavior can leak state between tests if instance state is mutated.
- Base router typing suggests async behavior, but current repo examples also use sync overrides.

Read `references/gotchas.md` before copying an existing test pattern verbatim.
