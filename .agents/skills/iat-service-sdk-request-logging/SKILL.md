---
name: iat-service-sdk-request-logging
description: Use this skill when a router in iat-service-sdk should persist incoming requests to OCI Object Storage through RequestLoggingMixin, when wiring request storage config through additional_kwargs, or when debugging request logging behavior. Trigger it for audit logging, request archival, payload persistence, or bucket-path formatting work tied to SDK routers.
---

# IAT Service SDK Request Logging

Use this skill when a router should store request payloads in OCI Object Storage through the SDK mixin.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Read `references/request-logging-reference.md`.
2. Confirm the router already has or can accept `BackgroundTasks` and `Request`.
3. Confirm request storage config and app config fields are available at composition time.
4. Wire the config through `additional_kwargs`.
5. Add focused tests for the path formatting or mixin integration points if the environment supports them.

## Required pattern

- Inherit from both `IATRouter` and `RequestLoggingMixin`.
- Accept `background_tasks: BackgroundTasks` and `full_request: Request` in `__call__`.
- Pull `request_storage_cfg` from `self.additional_kwargs`.
- Read the request id from `full_request.state.request_id`.
- Call `await self.request_storage_background_job(...)`.
- Supply `app_config_config` with all required keys.

## Default choices

- Keep request storage as a background task.
- Use the SDK path formatting and bucket creation flow rather than custom storage code.
- Treat logging failures as non-fatal unless the task explicitly requires stronger guarantees.

## Validation loop

1. Confirm the router inherits `RequestLoggingMixin`.
2. Confirm `request_storage_cfg` is provided through `additional_kwargs`.
3. Confirm `app_config_config` contains `app_id`, `pipeline_id`, `client_id`, `is_data_stored`, and `is_data_isolated`.
4. Confirm the path template placeholders match the provided arguments.
5. Verify behavior for both isolated and shared storage paths.

## Gotchas

- Logging failures are swallowed after being logged.
- Bucket creation happens lazily on first use when the bucket is missing.
- Timeout and retry behavior is limited and only wraps the background storage call.

Read `references/gotchas.md` before changing failure semantics.
