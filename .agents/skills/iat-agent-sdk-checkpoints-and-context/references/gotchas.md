# Gotchas

- `checkpointers` and agent `checkpointer` reject boolean `true`, which is easy to assume would mean enabled.
- A string checkpointer value must reference an existing memory backend label.
- `false` means explicitly disable checkpointing or inheritance, not merely omit configuration.
- Losing `thread_id` across invocations can make resumable behavior appear broken even when checkpoint storage is correct.
