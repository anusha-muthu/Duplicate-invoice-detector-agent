# Router Patterns

Basic GET router:

```python
from typing import Annotated

from fastapi import Query
from pydantic import Field

from iat_service.models import IATRequest, IATResponse
from iat_service.router import IATRouter


class ExampleRequest(IATRequest):
    first_name: str = Field(description="First name")
    last_name: str = Field(description="Last name")


class ExampleResponse(IATResponse):
    full_name: str = Field(description="Full name")


class ExampleRouter(IATRouter):
    def __call__(self, request: Annotated[ExampleRequest, Query()]):
        salutation = self.additional_kwargs.get("salutation", "")
        self.logger.info("Processing example request")
        return ExampleResponse(full_name=f"{salutation} {request.first_name} {request.last_name}".strip())
```

Router registration:

```python
IATAppRouters(
    label="example",
    router_class=ExampleRouter,
    db_label="fake_db",
    router_args=IATRouterArgs(path="/iat/v1/example", methods=["GET"], response_model=ExampleResponse),
    additional_kwargs={"salutation": "Dr."},
    extensible_components={},
)
```

Use `self.db` when the endpoint needs the router's primary DB connection.

Use `self.additional_kwargs` when the endpoint needs shared helpers, clients, or configs that are created once during app composition.
