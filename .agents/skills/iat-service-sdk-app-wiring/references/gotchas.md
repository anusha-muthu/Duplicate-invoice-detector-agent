# Gotchas

- `health_checks_calls = {**health_checks_calls, **default_health_check_calls}` means DB labels can override same-named custom health checks.
- `prepare_shutdown_hook` also injects DB close hooks with `force=True`.
- Failures attributed to router wiring may actually come from tracing or Redis initialization during app construction.
