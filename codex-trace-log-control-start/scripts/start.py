#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys

TRIGGER = "codex_block_trace_logs"
LEGACY_TRIGGER = "block_log_inserts"


def path_for(value: str | None) -> Path:
    if value:
        return Path(value).expanduser()
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "logs_2.sqlite"


def main() -> int:
    parser = argparse.ArgumentParser(description="Block only Codex TRACE SQLite rows")
    parser.add_argument("--db")
    args = parser.parse_args()
    path = path_for(args.db)
    if not path.is_file():
        print(f"error: Codex log database not found: {path}", file=sys.stderr)
        return 1
    try:
        conn = sqlite3.connect(path, timeout=5)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(logs)")}
        if not {"id", "ts", "level"}.issubset(columns):
            raise RuntimeError("unexpected logs schema")
        with conn:
            conn.execute(f'DROP TRIGGER IF EXISTS "{TRIGGER}"')
            conn.execute(f'DROP TRIGGER IF EXISTS "{LEGACY_TRIGGER}"')
            conn.execute(f"""
                CREATE TRIGGER {TRIGGER}
                BEFORE INSERT ON logs
                WHEN upper(NEW.level) = 'TRACE'
                BEGIN SELECT RAISE(IGNORE); END
            """)
        busy, frames, done = conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        print(json.dumps({
            "action": "enabled", "database": str(path), "trigger": TRIGGER,
            "blocks": "TRACE only", "checkpoint": "busy" if busy else "ok",
            "wal_frames": frames, "checkpointed_frames": done,
        }, indent=2, sort_keys=True))
        conn.close()
        return 0
    except (sqlite3.Error, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
