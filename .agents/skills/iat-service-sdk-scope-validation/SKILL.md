---
name: iat-service-sdk-scope-validation
description: Use this skill when adding or modifying cross-client scope validation for iat-service-sdk endpoints, especially protecting routes with x-api-scope, validating app_id against request or response payloads, or debugging scope validation behavior. Trigger it for authorization work involving validate_scope, ScopeValidator, app_id checks, or multi-tenant route protection.
---

# IAT Service SDK Scope Validation

Use this skill when endpoint access should be constrained by API Gateway scope values.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/scope-validation-reference.md`.
2. If changing an existing route, inspect the router signature before adding the decorator.
3. For mutating routes, validate against the request payload.
4. For read routes where `app_id` comes from fetched data, validate on the response.
5. Add or update focused tests covering success and failure paths.

## Preferred approach

Use the decorator first:

```python
@validate_scope(required_actions=["admin"])
```

Use `validate_on_response=True` for GET flows where `app_id` is only known after the read completes.

Use `ScopeValidator` directly only when the decorator cannot cleanly fit the router signature or control flow.

## Preconditions

- The request or response must expose `app_id` under that exact field name.
- The request context must expose a FastAPI `Request` object in a way the decorator can find.
- The caller must send the scope header, defaulting to `x-api-scope`.

## Validation loop

1. Confirm the intended required actions.
2. Confirm the router signature exposes both the payload and `Request` object when needed.
3. Confirm scope format matches `action:app_id`.
4. Confirm failure path raises the expected HTTP exception.
5. Run tests that cover missing scope, missing app_id, action mismatch, and app_id mismatch.

## Gotchas

- The decorator can log a warning and proceed without validation if it cannot extract the request or payload.
- `app_id_field` is exposed by the decorator API, but current request-to-dict conversion still assumes `app_id`.
- Validation failures raise `HTTPException` with a default 403 status.

Read `references/gotchas.md` before generalizing decorator behavior.
