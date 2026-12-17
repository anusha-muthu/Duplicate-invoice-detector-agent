# Exit 127 hook investigation

- The reported exit code was 127. The available warning did not include a hook command, hook event, or stderr that identified a missing executable.
- Checked project and user Codex hook configuration, available Codex and editor logs, session records, `core.hooksPath`, and `.git/hooks`. Git has no configured custom hooks path, and the local hooks directory contains only sample hooks. The available logs did not identify the command.
- No task contract lists a hook as a validation command. The task graph and Nitro change checks ran directly, and Build proceeded to invoice-rule and queue checks. Nothing observed ties the reported hook to a required check. Live Qwen validation has its own pending endpoint and browser evidence requirements.
- The exact hook command remains unverified without the original warning or additional diagnostics from the client that ran it.
