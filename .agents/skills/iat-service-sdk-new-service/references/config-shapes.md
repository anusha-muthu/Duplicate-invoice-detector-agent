# Config Shapes

Smallest direct-Python setup:

```python
config = IATServiceConfig(dbs={"fake_db": None}, routers={})
```

Config-driven router registration can use fully qualified names:

```python
cfg = {
    "dbs": {"fake_db": None},
    "routers": {
        "example": {
            "label": "example",
            "router_class": "iat_service.example_app.ExampleRouter",
            "router_args": {
                "path": "/iat/v1/example",
                "methods": ["GET"],
                "response_model": "iat_service.example_app.ExampleResponse",
            },
        }
    },
    "iat_healthcheck_prefix": "/iat/v1",
}
```

Use config-driven strings when:

- the service already loads YAML or JSON
- the task is specifically about declarative router config

Prefer direct class references when:

- bootstrapping a brand new service
- minimizing moving parts
- debugging route wiring
