# Scope Validation Reference

Scope format:

```text
action:app_id
```

Examples:

- `admin:sg`
- `read:ubp`

Decorator for request-side validation:

```python
from iat_service.decorators import validate_scope


@validate_scope(required_actions=["admin", "write"])
async def __call__(self, request: CreateConfigRequest, full_request: Request):
    ...
```

Decorator for response-side validation:

```python
@validate_scope(required_actions=["read"], validate_on_response=True)
async def __call__(self, config_id: str, full_request: Request):
    return response_with_app_id
```

Direct validator usage:

```python
validator = ScopeValidator(logger=self.logger)
result = validator.validate_request_scope(request=full_request, payload=request.model_dump())
if not result.is_valid:
    raise_scope_validation_error(result)
```
