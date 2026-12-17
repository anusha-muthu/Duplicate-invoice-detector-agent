# Test Patterns

Router-focused unit test pattern:

```python
from logging import Logger

from fastapi import APIRouter

from iat_service.models import IATRouterArgs


def test_example_router():
    router = APIRouter()
    router_args = IATRouterArgs(path="/example/", methods=["GET"], response_model=ExampleResponse)
    example_router = ExampleRouter(
        router=router,
        router_args=router_args,
        logger=Logger(__name__),
        additional_kwargs={"salutation": "Dr."},
    )

    result = example_router(ExampleRequest(first_name="Richard", last_name="Feynman"))
    assert result == ExampleResponse(full_name="Dr. Richard Feynman")
```

Validator-focused unit tests should instantiate the validator directly and verify return objects or raised exceptions.
