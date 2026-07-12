---
name: codex-trace-log-control-start
description: Enable selective blocking of TRACE rows in Codex's logs_2.sqlite database. Use when asked to stop, disable, or prevent Codex TRACE log writes or protect an SSD from Codex SQLite/WAL TRACE write amplification.
---

# Start Codex TRACE Log Control

Run this Skill's sole entry point:

```bash
python3 scripts/start.py
```

Pass `--db PATH` only when the user requests a non-default database. Resolve the default from `$CODEX_HOME/logs_2.sqlite`, then `~/.codex/logs_2.sqlite`.

Report the JSON result. The trigger must block only case-insensitive `TRACE`; preserve DEBUG, INFO, WARN, and ERROR. A busy checkpoint does not mean trigger installation failed. Do not delete existing logs.
