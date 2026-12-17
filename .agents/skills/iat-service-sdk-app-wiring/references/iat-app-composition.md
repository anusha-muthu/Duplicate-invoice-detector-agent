# IATApp Composition

`IATApp` is the composition root.

It does all of the following during construction:

- configures logging
- creates DB objects from `IATServiceConfig.dbs`
- registers `ping` and `healthcheck` routers
- creates the FastAPI app with prefixed docs and OpenAPI URLs
- constructs routers and includes them in the app router
- installs default and custom middleware
- installs default and custom exception handlers
- initializes Redis cache client
- initializes tracing

Use it like this:

```python
app = IATApp(
    config=iat_service_config,
    router_args=list(iat_service_config.routers.values()),
    middlewares=[],
    shutdown_hooks={},
    health_checks_calls={},
    exception_handlers=[],
    app_prefix_path=iat_service_config.iat_healthcheck_prefix,
)
```
