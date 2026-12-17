# Gotchas

- `IATRouter` registers the route during construction; changing constructor behavior can break route registration.
- Because routers are singletons, mutable instance state can leak across requests.
- If a route returns a different shape than `response_model`, FastAPI response validation can fail outside the router body.
