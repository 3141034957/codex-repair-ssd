---
name: codex-trace-log-control-check
description: Inspect Codex's logs_2.sqlite and determine from recent database evidence whether Codex still emits TRACE logs. Use when asked whether the Codex SSD logging bug is fixed, whether TRACE writes continue, or whether the workaround trigger is active.
---

# Check Codex TRACE Logging

Run this Skill's sole entry point:

```bash
python3 scripts/check.py
```

Pass `--minutes N` to change the 10-minute evidence window and `--db PATH` for a non-default database.

Always report every item below, including when a blocker is active:

- Codex version and time window
- Recent counts by level
- Recent total
- TRACE count
- TRACE percentage, using `trace_percentage_display` verbatim
- Trigger state
- Database and WAL sizes
- Verdict

Never omit TRACE percentage for `protected-unverifiable`. The percentage still describes retained rows in the recent window; the verdict only means those rows cannot prove whether upstream Codex is fixed. If the window has no logs, report `N/A (no recent logs)` rather than inventing a percentage.

Interpret verdicts precisely:

- `still-writing-trace`: recent TRACE rows prove the behavior persists.
- `no-recent-trace`: recent non-TRACE activity without a blocker is evidence of a fix; require a normal Codex turn in the window before treating it as conclusive.
- `protected-unverifiable`: a blocker is active, so absence of TRACE cannot prove an upstream fix.
- `no-recent-activity`: run a normal Codex turn and check again.

Do not infer a fix from version number alone. Do not change triggers or delete logs.
