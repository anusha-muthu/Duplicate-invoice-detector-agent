---
name: iat-service-sdk-router-development
description: Use this skill when implementing or modifying endpoints built on IATRouter, including adding a new route, changing request or response models, wiring router arguments, using additional_kwargs, or updating business logic inside an iat-service-sdk router. Trigger it for endpoint-focused work even if the user asks in terms of handlers, APIs, or FastAPI routes rather than IATRouter directly.
---

# IAT Service SDK Router Development

Use this skill when the task is primarily about endpoint behavior.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/router-patterns.md`.
2. Read `references/request-response-models.md` whenever creating or changing request or response models, including a new endpoint.
3. Keep changes local to the router, its models, and its registration unless the task explicitly requires broader app changes.
4. Use `self.logger`, `self.db`, and `self.additional_kwargs` rather than introducing parallel dependency wiring.
5. Update tests after router behavior is correct.

## Router rules

- Subclass `IATRouter`.
- Implement endpoint behavior in `__call__`.
- Register paths, methods, response model, and optional status code with `IATRouterArgs`.
- Accept FastAPI-injected parameters directly in `__call__`, for example `Query`, `Body`, `Request`, or `BackgroundTasks`.
- Use `additional_kwargs` for shared per-router objects that should be created outside the request path.

## Default choices

- Prefer one router class per endpoint.
- Prefer explicit request and response models over untyped dicts.
- Prefer direct `additional_kwargs` access over inventing new container abstractions.
- Prefer keeping business logic in the router unless it is clearly reusable elsewhere.

## Validation loop

1. Confirm the route path and HTTP methods are correct.
2. Confirm the request model matches FastAPI parameter binding.
3. Confirm the declared `response_model` matches the actual return value.
4. Confirm injected dependencies come from `db` or `additional_kwargs` rather than globals.
5. Run or add router-focused tests.

## Gotchas

- Router classes use `SingletonMeta`; avoid assuming per-request router instances.
- Websocket registration only happens when the first method is exactly `"WEBSOCKET"`.
- `additional_kwargs` is the intended place for injected router-specific objects.

Read `references/gotchas.md` before changing constructor or lifecycle assumptions.
