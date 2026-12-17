"""Starter IAT Service SDK application.

This template gives you a small but realistic service bootstrap that follows the
patterns documented for `iat-service-sdk`:

- request and response models are explicit
- endpoint behavior lives in an `IATRouter` subclass
- router registration uses `IATAppRouters` + `IATRouterArgs`
- application composition happens in one place through `IATApp`

Extend this file or split it into `services/routers/`, `services/models/`, and
an app factory module as your service grows.
"""

from typing import Annotated

from fastapi import Query
from pydantic import Field

from iat_service.iat_app import IATApp
from iat_service.models import IATAppRouters, IATRequest, IATResponse, IATRouterArgs, IATServiceConfig
from iat_service.router import IATRouter


class ExampleRequest(IATRequest):
    """Example request model for a simple query-based endpoint."""

    name: str = Field(description="Name to greet")
    include_metadata: bool = Field(
        default=False, description="Whether to include service metadata"
    )


class ExampleResponse(IATResponse):
    """Example response model returned by the router."""

    message: str
    service: str
    sdk: str = "iat-service-sdk"


class ExampleRouter(IATRouter):
    """Minimal router showing the standard IATRouter entrypoint shape."""

    async def __call__(
        self, request: Annotated[ExampleRequest, Query()]
    ) -> ExampleResponse:
        self.logger.info("Handling example request for %s", request.name)

        message = f"Hello {request.name}"
        if request.include_metadata:
            message = f"{message} from the IAT starter service"

        return ExampleResponse(message=message, service="example-service")


def get_service_config() -> IATServiceConfig:
    """Return the top-level service configuration.

    Start small and extend this config as you add DBs, auth, logging, health
    checks, or tracing.
    """

    return IATServiceConfig()


def get_router_definitions() -> list[IATAppRouters]:
    """Return the list of routers registered into the IAT application."""

    return [
        IATAppRouters(
            label="example",
            router_class=ExampleRouter,
            db_label=None,
            router_args=IATRouterArgs(
                path="/example/",
                methods=["GET"],
                response_model=ExampleResponse,
            ),
            additional_kwargs={},
            extensible_components={},
        )
    ]


def get_iat_app() -> IATApp:
    """Compose the IAT application with routers and optional integrations."""

    return IATApp(
        config=get_service_config(),
        router_args=get_router_definitions(),
        middlewares=[],
        shutdown_hooks={},
        health_checks_calls={},
    )


app = get_iat_app().app


def main() -> None:
    """Helpful local entrypoint for users reading the scaffold directly."""

    print(
        "IAT service scaffold ready. Run with: "
        "uvicorn services.app:app --host 0.0.0.0 --port 5000"
    )


if __name__ == "__main__":
    main()
