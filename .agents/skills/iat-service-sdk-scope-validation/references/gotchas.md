# Gotchas

- Missing scope returns `Missing scope in request headers`.
- Missing `app_id` returns `Missing app_id in request payload`.
- Invalid scope strings must contain exactly one `:` separator.
- The decorator's helper functions use heuristics over args and kwargs; unusual router signatures may bypass validation.
