# Gotchas

- `IATApp` always registers admin endpoints for `ping` and `healthcheck`.
- `app_prefix_path` affects `docs_url`, `openapi_url`, and `redoc_url` in addition to admin routes.
- `IATServiceConfig.dbs` maps `None` values to `FakeDB` through `IATApp.get_dbs`.
- Tracing and Redis initialization happen during `IATApp` construction, so boot failures can come from app startup code outside router logic.
