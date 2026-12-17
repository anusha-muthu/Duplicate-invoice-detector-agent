# Middleware, Health Checks, And Shutdown

Default middleware installed by the SDK:

- `GZipMiddleware`
- `TracingMiddleware`

Default admin routes installed by the SDK:

- `GET {prefix}/ping`
- `GET {prefix}/healthcheck`

Health checks:

- DB health checks are derived from configured DB objects.
- Custom checks are passed through `health_checks_calls`.

Shutdown:

- DB close hooks are generated automatically.
- Custom hooks are merged in through `shutdown_hooks`.
- `IATApp.shutdown` supports async and sync callables.
