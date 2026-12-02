#!/usr/bin/env python3
"""Bridge a research-build database across the v4.5.3 migration-number collision.

The research build (feat/research-council) recorded its own migration as
schema_version row 54 `research_tool_profile`. Upstream v4.5.3 uses 54 for
`watchlist_v2` (watchlist_stocks.group_name + table watchlist_alerts + index).
MigrationRunner::run() only applies versions above MAX(version), so a v4.5.3
build would skip upstream 54 on such a file, and LegacyRootAdoption classifies
it as Incompatible because the watchlist_v2 schema is missing.

This script applies upstream v054_watchlist_v2's DDL exactly (additive, the
same statements as src/storage/sqlite/migrations/v054_watchlist_v2.cpp) and
relabels row 54 to `watchlist_v2`, in one transaction. The research column
coding_agent_runs.research_tool_profile is left as it is; the research build's
migration now runs as v067 and finds the column already there.

Rules:
  * acts only when row 54 is named `research_tool_profile`;
  * does nothing (exit 0) when row 54 is already `watchlist_v2` and its schema
    is complete;
  * refuses (exit 2) on anything else: no row 54, another name, or a
    `watchlist_v2` row whose schema is incomplete;
  * refuses (exit 3) to touch a live Fincept data root while Fincept runs;
  * prints the state before and after; --dry-run changes nothing.

Usage: bridge_research_v54.py /path/to/data/fincept.db [--dry-run]
"""
import argparse
import os
import sqlite3
import subprocess
import sys

RESEARCH_NAME = "research_tool_profile"
UPSTREAM_NAME = "watchlist_v2"

# Verbatim from upstream v054_watchlist_v2.cpp (v4.5.3, 772e253a).
ADD_GROUP_NAME = "ALTER TABLE watchlist_stocks ADD COLUMN group_name TEXT DEFAULT ''"
CREATE_ALERTS = ("CREATE TABLE IF NOT EXISTS watchlist_alerts ("
                 "  id INTEGER PRIMARY KEY AUTOINCREMENT,"
                 "  symbol TEXT NOT NULL,"
                 "  watchlist_id TEXT DEFAULT '',"
                 "  kind TEXT NOT NULL,"
                 "  threshold REAL,"
                 "  ma_period INTEGER DEFAULT 0,"
                 "  enabled INTEGER DEFAULT 1,"
                 "  repeat INTEGER DEFAULT 0,"
                 "  note TEXT DEFAULT '',"
                 "  last_triggered_at TEXT DEFAULT '',"
                 "  trigger_count INTEGER DEFAULT 0,"
                 "  created_at TEXT DEFAULT (datetime('now')),"
                 "  updated_at TEXT DEFAULT (datetime('now'))"
                 ")")
CREATE_ALERTS_INDEX = "CREATE INDEX IF NOT EXISTS idx_watchlist_alerts_symbol ON watchlist_alerts(symbol)"

LIVE_ROOT_PREFIX = os.path.expanduser("~/Library/Application Support/com.fincept.terminal")


class Refused(Exception):
    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


def columns(con, table):
    return [r[1] for r in con.execute(f"PRAGMA table_info({table})")]


def has_table(con, name):
    return con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


def has_index(con, name):
    return con.execute("SELECT 1 FROM sqlite_master WHERE type='index' AND name=?", (name,)).fetchone() is not None


def state(con):
    row54 = con.execute("SELECT name, applied_at FROM schema_version WHERE version=54").fetchone()
    return {
        "max_version": con.execute("SELECT MAX(version) FROM schema_version").fetchone()[0],
        "row54": row54[0] if row54 else None,
        "row54_applied_at": row54[1] if row54 else None,
        "watchlist_stocks.group_name": "group_name" in columns(con, "watchlist_stocks"),
        "table watchlist_alerts": has_table(con, "watchlist_alerts"),
        "index idx_watchlist_alerts_symbol": has_index(con, "idx_watchlist_alerts_symbol"),
        "coding_agent_runs.research_tool_profile": has_table(con, "coding_agent_runs")
        and RESEARCH_NAME in columns(con, "coding_agent_runs"),
        "integrity_check": con.execute("PRAGMA integrity_check").fetchone()[0],
    }


def upstream_schema_complete(st):
    return st["watchlist_stocks.group_name"] and st["table watchlist_alerts"] and st["index idx_watchlist_alerts_symbol"]


def print_state(label, st):
    print(f"[{label}]")
    for k, v in st.items():
        print(f"  {k}: {v}")


def fincept_running():
    try:
        out = subprocess.run(["pgrep", "-x", "FinceptTerminal"], capture_output=True, text=True, timeout=5)
        return out.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return True  # unknown counts as running: never risk the live file


def bridge(path, dry_run=False, check_running=fincept_running):
    real = os.path.realpath(path)
    if not os.path.isfile(real):
        raise Refused(f"No database at {path}")
    if real.startswith(os.path.realpath(os.path.dirname(LIVE_ROOT_PREFIX)) + "/com.fincept.terminal") and check_running():
        raise Refused("Fincept is running and this is a live data root. Quit Fincept first.", 3)

    con = sqlite3.connect(f"file:{real}?mode=rw", uri=True, isolation_level=None, timeout=5)
    try:
        if not has_table(con, "schema_version"):
            raise Refused("No schema_version table: not a Fincept database.")
        before = state(con)
        print_state("before", before)
        if before["integrity_check"] != "ok":
            raise Refused("integrity_check failed before bridging; restore from backup instead.")
        if before["row54"] == UPSTREAM_NAME:
            if upstream_schema_complete(before):
                print("Already bridged: row 54 is watchlist_v2 and its schema is present. Nothing to do.")
                return 0
            raise Refused("Row 54 is watchlist_v2 but its schema is incomplete; refusing to guess.")
        if before["row54"] != RESEARCH_NAME:
            raise Refused(f"Row 54 is {before['row54']!r}, not {RESEARCH_NAME!r}; this is not a research-build database.")
        if not has_table(con, "watchlist_stocks"):
            raise Refused("Table watchlist_stocks is missing; refusing to guess.")
        if dry_run:
            print("Dry run: would add watchlist_stocks.group_name (if missing), create watchlist_alerts and its index, "
                  "and relabel row 54 to watchlist_v2.")
            return 0

        con.execute("BEGIN IMMEDIATE")
        try:
            if "group_name" not in columns(con, "watchlist_stocks"):
                con.execute(ADD_GROUP_NAME)
            con.execute(CREATE_ALERTS)
            con.execute(CREATE_ALERTS_INDEX)
            cur = con.execute("UPDATE schema_version SET name=? WHERE version=54 AND name=?", (UPSTREAM_NAME, RESEARCH_NAME))
            if cur.rowcount != 1:
                raise Refused("Row 54 changed while bridging.")
            con.execute("COMMIT")
        except BaseException:
            con.execute("ROLLBACK")
            raise
        after = state(con)
        print_state("after", after)
        if not (after["row54"] == UPSTREAM_NAME and upstream_schema_complete(after) and after["integrity_check"] == "ok"):
            raise Refused("Post-check failed after bridging.", 4)
        print("Bridged: row 54 is now watchlist_v2 with its schema; research column kept for v067.")
        return 0
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("db", help="path to data/fincept.db")
    ap.add_argument("--dry-run", action="store_true", help="print the state and what would change; change nothing")
    args = ap.parse_args(argv)
    try:
        return bridge(args.db, args.dry_run)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return e.code
    except sqlite3.Error as e:
        print(f"SQLite error: {e}", file=sys.stderr)
        return 5


if __name__ == "__main__":
    sys.exit(main())
