---
name: codex-trace-log-control-check
description: Inspect Codex's logs_2.sqlite and determine from recent database evidence whether Codex still emits TRACE logs. Use when asked whether the Codex SSD logging bug is fixed, whether TRACE writes continue, or whether the workaround trigger is active.
---

# Check Codex TRACE Logging

Run this Skill's sole entry point:

```bash
python3 scripts/check.py
```

Pass `--minutes N` to change the 10-minute evidence window and `--db PATH` for a non-default database. Report the version, recent level counts, recent total, TRACE count and percentage, trigger state, database/WAL sizes, and verdict. Treat `trace_percentage: null` as undefined because the window contains no logs.

Interpret verdicts precisely:

- `still-writing-trace`: recent TRACE rows prove the behavior persists.
- `no-recent-trace`: recent non-TRACE activity without a blocker is evidence of a fix; require a normal Codex turn in the window before treating it as conclusive.
- `protected-unverifiable`: a blocker is active, so absence of TRACE cannot prove an upstream fix.
- `no-recent-activity`: run a normal Codex turn and check again.

Do not infer a fix from version number alone. Do not change triggers or delete logs.
