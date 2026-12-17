# Example Test Cases

Scope validation:

- valid `admin:sg` scope against payload `app_id="sg"`
- missing scope header
- missing `app_id`
- malformed scope string
- valid app_id with disallowed action
- GET validation using response payload

App wiring:

- prefixed `ping` and `healthcheck` paths
- custom health check merged into admin endpoint dependencies
- shutdown hook invocation for custom resources

Request logging:

- shared vs isolated path formatting
- skip when `is_data_stored` is false
- bucket creation on missing bucket
