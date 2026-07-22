#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time


def path_for(value: str | None) -> Path:
    if value:
        return Path(value).expanduser()
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "logs_2.sqlite"


def file_size(path: Path) -> int:
    try:
        return path.stat().st_size
    except FileNotFoundError:
        return 0


def version() -> str | None:
    binary = shutil.which("codex")
    if not binary:
        return None
    try:
        result = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=5)
        return (result.stdout or result.stderr).strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check whether Codex still writes TRACE logs")
    parser.add_argument("--db")
    parser.add_argument("--minutes", type=int, default=10)
    args = parser.parse_args()
    if args.minutes <= 0:
        parser.error("--minutes must be positive")
    path = path_for(args.db)
    if not path.is_file():
        print(f"error: Codex log database not found: {path}", file=sys.stderr)
        return 1
    try:
        conn = sqlite3.connect(path, timeout=5)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(logs)")}
        if not {"id", "ts", "level"}.issubset(columns):
            raise RuntimeError("unexpected logs schema")
        triggers = {name: sql or "" for name, sql in conn.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='trigger'"
        )}
        cutoff = int(time.time()) - args.minutes * 60
        levels = {str(level): count for level, count in conn.execute(
            "SELECT upper(level), count(*) FROM logs WHERE ts >= ? GROUP BY upper(level)", (cutoff,)
        )}
        recent_total = sum(levels.values())
        trace_count = levels.get("TRACE", 0)
        trace_percentage = round(trace_count * 100 / recent_total, 2) if recent_total else None
        trace_percentage_display = (
            f"{trace_percentage:.2f}%" if trace_percentage is not None else "N/A (no recent logs)"
        )
        blockers = [name for name in ("codex_block_trace_logs", "block_log_inserts") if name in triggers]
        if blockers:
            verdict = "protected-unverifiable"
        elif trace_count:
            verdict = "still-writing-trace"
        elif recent_total:
            verdict = "no-recent-trace"
        else:
            verdict = "no-recent-activity"
        print(json.dumps({
            "database": str(path), "codex_version": version(),
            "window_minutes": args.minutes, "recent_levels": levels,
            "recent_total": recent_total, "trace_count": trace_count,
            "trace_percentage": trace_percentage,
            "trace_percentage_display": trace_percentage_display,
            "blocker_triggers": blockers,
            "selective_trace_blocker": "codex_block_trace_logs" in blockers and
                "NEW.level" in triggers.get("codex_block_trace_logs", ""),
            "database_bytes": file_size(path),
            "wal_bytes": file_size(Path(str(path) + "-wal")), "verdict": verdict,
        }, indent=2, sort_keys=True))
        conn.close()
        return 0
    except (sqlite3.Error, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
