# Gotchas

- `app_config_config` is treated as a dict and must contain all expected keys.
- Missing placeholders in the storage path template can fail at runtime during `.format(...)`.
- `_get_oci_object_storage_client` can return `None` after logging an exception, so downstream failures may appear indirect.
