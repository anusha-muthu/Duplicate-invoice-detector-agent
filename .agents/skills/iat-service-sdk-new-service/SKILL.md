---
name: iat-service-sdk-new-service
description: Use this skill when creating a new service on top of iat-service-sdk, scaffolding a new IAT FastAPI app, wiring first routers and service config, or turning a service definition into a minimal runnable app. Trigger it for bootstrap tasks, greenfield service setup, or when a repo needs its first SDK-based application skeleton.
---

# IAT Service SDK New Service

Use this skill when the task is to create a new service or a new minimal runnable app on top of `iat-service-sdk`.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/sdk-overview.md` and `references/config-shapes.md`.
2. Start from the smallest runnable service:
   - request and response models
   - one `IATRouter` subclass
   - one `IATAppRouters` definition
   - one `IATServiceConfig`
   - one app factory or exported app object for `uvicorn`
3. Keep business logic inside the router `__call__` method.
4. Keep app composition in a separate app factory or top-level module.
5. Add or update tests after the service shape is in place.

## Required implementation pattern

Follow the SDK's composition model:

- Define models using `IATRequest` and `IATResponse`.
- Implement endpoints by subclassing `IATRouter`.
- Register endpoints with `IATAppRouters` and `IATRouterArgs`.
- Build the application with `IATApp`.
- Pass `app_prefix_path` when the service should expose prefixed `docs`, `openapi.json`, `redoc`, `ping`, and `healthcheck` routes.

Use fully qualified import strings in config only when the task already uses config-driven registration. Otherwise, prefer direct Python class references to keep the initial service smaller.

## Validation loop

1. Confirm the service has exactly one clear entrypoint.
2. Confirm each router has a request/response contract.
3. Confirm the router list passed to `IATApp` matches the intended routes.
4. Confirm `ping` and `healthcheck` paths are correct for the chosen prefix.
5. Run focused tests if the repo environment supports them.

## Gotchas

- `IATApp` adds `ping` and `healthcheck` routes automatically.
- `app_prefix_path` changes docs and OpenAPI URLs too, not just admin endpoints.
- `dbs` values set to `None` become `FakeDB` instances, not missing DBs.
- Config models can resolve class strings to Python classes, but only use that path when configuration-driven wiring is intended.

Read `references/gotchas.md` before changing bootstrapping patterns.
