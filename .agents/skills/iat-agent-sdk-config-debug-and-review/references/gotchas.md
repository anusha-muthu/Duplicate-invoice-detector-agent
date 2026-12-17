# Gotchas

- Many failures blamed on graph logic are really label-resolution mistakes across sections.
- The same repo contains two config systems, so a valid-looking YAML fragment may still be wrong for the code path being edited.
- Annotation issues can look like runtime graph bugs if state fields are missing or typed incorrectly.
- Checkpointer misconfiguration often appears as runtime memory or resume failure rather than a straightforward validation problem.
