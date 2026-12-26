#!/usr/bin/env python3
"""The trace store's heavy reads: bounded in time, shared, and off the intake's lock."""

from __future__ import annotations

import contextlib
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))

import traces
import traces_reads
import traces_schema

NOW = int(time.time() * 1000)
ENDLESS = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM n) SELECT count(*) FROM n"


def batch(i: int, name: str = "page.load", cls: str = "human", build: str = "main@aaaaaaa") -> dict:
    resource = {"session.id": f"sess-{i}", "kh.class": cls, "kh.bundle": build}
    span = {"t": f"{i:032x}", "s": f"{i:016x}", "p": None, "n": name, "kd": "internal", "k": "ok"}
    return {"resource": resource, "spans": [{**span, "st": NOW + i, "d": 5, "h": 0}]}


class StoreCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "traces.db"
        self.store = traces.TraceStore(self.path)


class Bounded(StoreCase):
    def test_a_read_is_stopped_at_its_limit(self):
        began = time.monotonic()
        with self.assertRaises(traces_reads.TooSlow), traces_reads.bounded(self.path, 0.1) as cur:
            cur.execute(ENDLESS).fetchone()
        self.assertLess(time.monotonic() - began, 5)

    def test_another_database_error_is_not_called_slow(self):
        with self.assertRaises(sqlite3.OperationalError), traces_reads.bounded(self.path, 1) as cur:
            cur.execute("SELECT nothing FROM nowhere")

    def test_the_read_cannot_write(self):
        with self.assertRaises(sqlite3.OperationalError), traces_reads.bounded(self.path, 1) as cur:
            cur.execute("DELETE FROM trace")


class Shared(unittest.TestCase):
    def setUp(self):
        self.reads = traces_reads.SharedReads()
        self.runs = 0
        self.gate = threading.Event()

    def read(self) -> dict:
        self.runs += 1
        self.gate.wait(5)
        return {"run": self.runs}

    def test_the_same_question_asked_by_many_runs_once(self):
        got: list[dict] = []
        asks = [threading.Thread(target=lambda: got.append(self.reads.ask(("q",), self.read))) for _ in range(8)]
        for t in asks:
            t.start()
        while not self.runs:
            time.sleep(0.005)
        time.sleep(0.1)
        self.gate.set()
        for t in asks:
            t.join(5)
        self.assertEqual(got, [{"run": 1}] * 8)

    def test_an_answer_is_kept_only_as_long_as_asked(self):
        self.gate.set()
        self.assertEqual([self.reads.ask(("a",), self.read)["run"] for _ in range(2)], [1, 2])
        self.assertEqual([self.reads.ask(("b",), self.read, 60)["run"] for _ in range(2)], [3, 3])

    def test_a_failure_is_not_started_over_by_a_reload(self):
        def fail() -> dict:
            self.runs += 1
            raise traces_reads.TooSlow("stopped")

        for _ in range(3):
            with self.assertRaises(traces_reads.TooSlow):
                self.reads.ask(("q",), fail)
        self.assertEqual(self.runs, 1)

    def test_a_failure_is_forgotten_after_its_time(self):
        with mock.patch.object(traces_reads, "FAILURE_KEPT_SECS", 0.0), self.assertRaises(ZeroDivisionError):
            self.reads.ask(("q",), lambda: {"x": 1 // 0})
        self.gate.set()
        self.assertEqual(self.reads.ask(("q",), self.read), {"run": 1})

    def test_different_questions_wait_for_a_turn(self):
        peak = [0, 0]
        lock = threading.Lock()

        def read() -> dict:
            with lock:
                peak[0] += 1
                peak[1] = max(peak)
            time.sleep(0.03)
            with lock:
                peak[0] -= 1
            return {}

        asks = [threading.Thread(target=self.reads.ask, args=((i,), read)) for i in range(8)]
        for t in asks:
            t.start()
        for t in asks:
            t.join(5)
        self.assertEqual(peak[1], traces_reads.AT_ONCE)


class Store(StoreCase):
    def test_spans_are_taken_in_while_a_read_is_running(self):
        """The fault itself: a slow filter bar used to hold the intake's lock."""
        inside, go = threading.Event(), threading.Event()
        real = traces_reads.bounded

        @contextlib.contextmanager
        def held(path, seconds):
            with real(path, seconds) as cur:
                inside.set()
                go.wait(5)
                yield cur

        with mock.patch.object(traces_reads, "bounded", held):
            slow = threading.Thread(target=self.store.facets, args=(0,))
            slow.start()
            self.assertTrue(inside.wait(5))
            taken = threading.Thread(target=self.store.record, args=(batch(1),))
            taken.start()
            taken.join(2)
            blocked = taken.is_alive()
            go.set()
            slow.join(5)
        self.assertFalse(blocked)
        self.assertIsNotNone(self.store.trace(f"{1:032x}"))

    def test_the_facets_add_up_across_the_other_columns(self):
        self.store.record(batch(1))
        self.store.record(batch(2, build="main@bbbbbbb"))
        self.store.record(batch(3, name="os.open", cls="probe"))
        got = self.store.facets(0)
        self.assertEqual(got["names"], [{"value": "page.load", "n": 2}, {"value": "os.open", "n": 1}])
        self.assertEqual(got["classes"], [{"value": "human", "n": 2}, {"value": "probe", "n": 1}])
        self.assertEqual({b["value"]: b["n"] for b in got["builds"]}, {"main@aaaaaaa": 2, "main@bbbbbbb": 1})

    def test_the_facets_leave_out_what_is_older_than_asked(self):
        self.store.record(batch(1))
        self.store.record(batch(2, name="os.open"))
        self.assertEqual(self.store.facets(NOW + 2)["names"], [{"value": "os.open", "n": 1}])


class Indexes(StoreCase):
    def plan(self, sql: str) -> str:
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        return " ".join(r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sql))

    def test_the_pages_reads_use_them(self):
        traces_schema.build_read_indexes(self.path)
        traces_schema.build_read_indexes(self.path)  # every start of the server runs it
        page = self.plan("SELECT trace_id,build FROM trace WHERE class='human' ORDER BY started_ms DESC LIMIT 100")
        self.assertIn("trace_class", page)
        self.assertNotIn("TEMP B-TREE", page)
        bar = self.plan(
            "SELECT root_name,class,status,build,count(*) FROM trace WHERE started_ms>=1 "
            "GROUP BY class,status,root_name,build"
        )
        self.assertIn("COVERING INDEX trace_facets", bar)
        self.assertNotIn("TEMP B-TREE", bar)


if __name__ == "__main__":
    unittest.main()
