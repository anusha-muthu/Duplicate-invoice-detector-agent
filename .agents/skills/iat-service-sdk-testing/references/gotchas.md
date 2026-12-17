# Gotchas

- Do not blindly copy tests that rely on implicit singleton or mutated shared state.
- Prefer injecting `additional_kwargs` explicitly in router tests; some current examples are inconsistent here.
- Where sync and async patterns differ, match the code under test rather than forcing one style globally.
