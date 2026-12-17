# Pipeline invocation and lifecycle

Use the project's declared SDK requirement and resolved installed version when selecting runtime guidance. Keep dependency version selection in the project's dependency manifest and lockfile rather than repeating release numbers in this reference. Use matching IAT documentation as the source of truth for imports, invocation APIs, argument types, and returned values; resolve these from the installed SDK when the documentation does not cover that version.

## Request-local context

Follow the [IAT runtime-context guide](https://iip.oraclecorp.com/docs/iat/latest/libraries/agent-sdk/how-to/tools-and-integrations/pass-runtime-context-to-tools/) for request-specific values and tool access. Allocate a fresh context dictionary per request; do not share a mutable current-request holder or cache between requests. Keep request isolation through allocation and read-only application use. Verify any alternative context type against the actual SDK consumers, including prompt middleware, before passing it across the SDK boundary.

## Pipeline ownership

Follow the [IAT tracing lifecycle guide](https://iip.oraclecorp.com/docs/iat/latest/libraries/agent-sdk/how-to/tracing-and-debugging/langfuse-tracing/) for the supported context-manager and cleanup APIs. For a per-call or short-lived pipeline, keep ownership through invocation and output validation, and guarantee cleanup on success and on exceptions. For a reused pipeline, initialize once and clean up once at application shutdown.

In an ASGI service, create and dispose the pipeline in the application's asynchronous lifespan. Do not start an event loop or create a loop-bound pipeline at module import. Preserve existing SDK lifecycle hooks when composing an application lifespan.

## Compatibility checks

Check generated values against the real SDK consumer, not only method signatures or config schemas. Where live calls are excluded, test pure middleware/tool adapters directly and isolate external construction boundaries explicitly. Verify SDK-bound context compatibility, request isolation, and cleanup on successful execution, invocation failure and output-validation failure. Such checks do not prove model delegation, skill adherence or live integrations.
