#!/usr/bin/env python3
"""Unit tests for bridge_research_v54.py against scratch databases (no live data)."""
import contextlib
import io
import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bridge_research_v54 as b  # noqa: E402


def make_db(path, row54=b.RESEARCH_NAME, group_name=False, alerts=False, research_col=True):
    con = sqlite3.connect(path)
    con.executescript("""
        CREATE TABLE schema_version (version INTEGER PRIMARY KEY, name TEXT NOT NULL,
                                     applied_at TEXT DEFAULT (datetime('now')));
        CREATE TABLE watchlists (id TEXT PRIMARY KEY, name TEXT);
        CREATE TABLE watchlist_stocks (id INTEGER PRIMARY KEY, watchlist_id TEXT, symbol TEXT);
        CREATE TABLE coding_agent_runs (id TEXT PRIMARY KEY, title TEXT);
    """)
    for v in range(1, 54):
        con.execute("INSERT INTO schema_version (version, name) VALUES (?, ?)", (v, f"m{v:03d}"))
    if row54 is not None:
        con.execute("INSERT INTO schema_version (version, name, applied_at) VALUES (54, ?, '2026-11-11 10:00:00')",
                    (row54,))
    if group_name:
        con.execute(b.ADD_GROUP_NAME)
    if alerts:
        con.execute(b.CREATE_ALERTS)
        con.execute(b.CREATE_ALERTS_INDEX)
    if research_col:
        con.execute("ALTER TABLE coding_agent_runs ADD COLUMN research_tool_profile TEXT NOT NULL DEFAULT ''")
    con.execute("INSERT INTO watchlists VALUES ('w1', 'Core')")
    con.execute("INSERT INTO watchlist_stocks (watchlist_id, symbol) VALUES ('w1', 'ASML')")
    con.execute("INSERT INTO coding_agent_runs (id, title, research_tool_profile) VALUES ('r1', 'ANT', 'public-research-v2')"
                if research_col else "INSERT INTO coding_agent_runs (id, title) VALUES ('r1', 'ANT')")
    con.commit()
    con.close()


def run(path, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = b.main([path] + (["--dry-run"] if kw.get("dry_run") else []))
    return code, out.getvalue(), err.getvalue()


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "fincept.db")

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, sql):
        con = sqlite3.connect(self.db)
        try:
            return con.execute(sql).fetchall()
        finally:
            con.close()

    def test_bridges_research_row(self):
        make_db(self.db)
        code, out, _ = run(self.db)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("SELECT name, applied_at FROM schema_version WHERE version=54"),
                         [("watchlist_v2", "2026-11-11 10:00:00")])
        self.assertIn("group_name", [r[1] for r in self.read("PRAGMA table_info(watchlist_stocks)")])
        self.assertEqual(self.read("SELECT name FROM sqlite_master WHERE name='idx_watchlist_alerts_symbol'"),
                         [("idx_watchlist_alerts_symbol",)])
        # Data untouched; research column and value kept for v067.
        self.assertEqual(self.read("SELECT symbol, group_name FROM watchlist_stocks"), [("ASML", "")])
        self.assertEqual(self.read("SELECT research_tool_profile FROM coding_agent_runs"), [("public-research-v2",)])
        self.assertEqual(self.read("SELECT MAX(version) FROM schema_version"), [(54,)])
        self.assertIn("[before]", out)
        self.assertIn("[after]", out)

    def test_alerts_schema_matches_upstream(self):
        make_db(self.db)
        run(self.db)
        cols = [(r[1], r[2], r[3], r[4]) for r in self.read("PRAGMA table_info(watchlist_alerts)")]
        names = [c[0] for c in cols]
        self.assertEqual(names, ["id", "symbol", "watchlist_id", "kind", "threshold", "ma_period", "enabled",
                                 "repeat", "note", "last_triggered_at", "trigger_count", "created_at", "updated_at"])

    def test_idempotent(self):
        make_db(self.db)
        self.assertEqual(run(self.db)[0], 0)
        code, out, _ = run(self.db)
        self.assertEqual(code, 0)
        self.assertIn("Already bridged", out)

    def test_existing_group_name_column_is_kept(self):
        make_db(self.db, group_name=True)
        code, out, _ = run(self.db)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("SELECT name FROM schema_version WHERE version=54"), [("watchlist_v2",)])

    def test_dry_run_changes_nothing(self):
        make_db(self.db)
        code, out, _ = run(self.db, dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("Dry run", out)
        self.assertEqual(self.read("SELECT name FROM schema_version WHERE version=54"), [(b.RESEARCH_NAME,)])
        self.assertNotIn("group_name", [r[1] for r in self.read("PRAGMA table_info(watchlist_stocks)")])

    def test_refuses_other_row54(self):
        make_db(self.db, row54="something_else")
        code, _, err = run(self.db)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertEqual(self.read("SELECT name FROM schema_version WHERE version=54"), [("something_else",)])

    def test_refuses_missing_row54(self):
        make_db(self.db, row54=None)
        self.assertEqual(run(self.db)[0], 2)

    def test_refuses_incomplete_watchlist_v2(self):
        make_db(self.db, row54="watchlist_v2")
        self.assertEqual(run(self.db)[0], 2)

    def test_upstream_db_is_noop(self):
        make_db(self.db, row54="watchlist_v2", group_name=True, alerts=True, research_col=False)
        code, out, _ = run(self.db)
        self.assertEqual(code, 0)
        self.assertIn("Already bridged", out)

    def test_refuses_missing_file(self):
        self.assertEqual(run(os.path.join(self.tmp.name, "nope.db"))[0], 2)

    def test_refuses_live_root_while_running(self):
        live = os.path.join(os.path.expanduser("~/Library/Application Support"), "com.fincept.terminal", "data",
                            "fincept.db")
        with self.assertRaises(b.Refused) as ctx:
            # isfile() is checked first; fake it so no live file is ever opened.
            orig = os.path.isfile
            os.path.isfile = lambda p: True
            try:
                b.bridge(live, check_running=lambda: True)
            finally:
                os.path.isfile = orig
        self.assertEqual(ctx.exception.code, 3)


if __name__ == "__main__":
    unittest.main()
