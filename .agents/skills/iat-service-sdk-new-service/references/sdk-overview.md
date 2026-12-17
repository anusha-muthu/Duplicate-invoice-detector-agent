# SDK Overview

The service SDK centers on four types:

- `IATRequest` and `IATResponse` for request and response models
- `IATRouter` for endpoint logic
- `IATAppRouters` and `IATRouterArgs` for route registration
- `IATApp` for composing routers, DBs, middleware, health checks, shutdown hooks, tracing, and cache initialization

Minimal service shape:

```python
from typing import Annotated

from fastapi import Query
from pydantic import Field

from iat_service.iat_app import IATApp
from iat_service.models import IATAppRouters, IATRequest, IATResponse, IATRouterArgs, IATServiceConfig
from iat_service.router import IATRouter


class GreetingRequest(IATRequest):
    first_name: str = Field(description="First name")
    last_name: str = Field(description="Last name")


class GreetingResponse(IATResponse):
    full_name: str = Field(description="Full name")


class GreetingRouter(IATRouter):
    def __call__(self, request: Annotated[GreetingRequest, Query()]):
        return GreetingResponse(full_name=f"{request.first_name} {request.last_name}")


config = IATServiceConfig(dbs={"fake_db": None})
routers = [
    IATAppRouters(
        label="greeting",
        router_class=GreetingRouter,
        db_label="fake_db",
        router_args=IATRouterArgs(path="/iat/v1/greeting", methods=["GET"], response_model=GreetingResponse),
        additional_kwargs={},
        extensible_components={},
    )
]

app = IATApp(
    config=config,
    router_args=routers,
    middlewares=[],
    shutdown_hooks={},
    health_checks_calls={},
    app_prefix_path="/iat/v1",
)
```

`uvicorn` targets:

- `module:app.app` when exporting the `IATApp` instance
- `module:get_iat_app` when exposing an app factory that returns the FastAPI app object
