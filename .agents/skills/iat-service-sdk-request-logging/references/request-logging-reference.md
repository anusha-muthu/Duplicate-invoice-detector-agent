# Request Logging Reference

Router pattern:

```python
from fastapi import BackgroundTasks, Request

from iat_service.mixin import RequestLoggingMixin
from iat_service.router import IATRouter


class SampleRouter(IATRouter, RequestLoggingMixin):
    async def __call__(self, request: SampleRequest, background_tasks: BackgroundTasks, full_request: Request):
        request_storage_cfg = self.additional_kwargs.get("request_storage_cfg")
        request_id = full_request.state.request_id
        app_config_config = {
            "app_id": request.app_id,
            "pipeline_id": request.pipeline_id,
            "client_id": request.client_id,
            "is_data_stored": True,
            "is_data_isolated": False,
        }
        await self.request_storage_background_job(
            background_tasks=background_tasks,
            request_body=request.model_dump(),
            request_id=request_id,
            request_storage_cfg=request_storage_cfg,
            app_config_config=app_config_config,
        )
        return {"status": "ok"}
```

`RequestLoggingMixinConfig` requires:

- `auth_config`
- `namespace`
- `compartment_id`
- `bucket`
- `request_storage_path_template`
- `request_storage_client_isolated_path_template`
- `auth_signer`
