# Request And Response Models

Prefer SDK base classes:

```python
class MyRequest(IATRequest):
    app_id: str = Field(description="Application id")


class MyResponse(IATResponse):
    status: str = Field(description="Operation status")
```

Why:

- `IATRequest` and `IATResponse` are already configured for camelCase alias generation.
- New service contracts should align with the SDK's default model behavior.

When modifying an existing router:

- change the request model, response model, and `IATRouterArgs.response_model` together
- avoid returning raw dicts when the route already advertises a typed model
