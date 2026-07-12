---
name: codex-trace-log-control-end
description: Remove the selective TRACE blocking trigger from Codex's logs_2.sqlite database. Use when asked to end, undo, revoke, disable, or roll back the Codex TRACE-log write workaround and restore normal TRACE writes.
---

# End Codex TRACE Log Control

Run this Skill's sole entry point:

```bash
python3 scripts/end.py
```

Pass `--db PATH` only when the user requests a non-default database. Resolve the default from `$CODEX_HOME/logs_2.sqlite`, then `~/.codex/logs_2.sqlite`.

Report the JSON result. Remove only the known selective trigger and the article's legacy `block_log_inserts` trigger. A busy checkpoint does not mean removal failed. Do not delete existing logs.
