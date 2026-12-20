"""/mfp/<station>/api/state shared between pages (scripts/serve/mfp_state_cache.py): one request upstream
at a time per unit, an OK answer reused for FRESH_S, dropped by an action; and through the route."""

from __future__ import annotations

import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "serve"))

import mfp_state_cache  # noqa: E402

from test_mfp_route import Base, FakeUnit  # noqa: E402


class Cache(unittest.TestCase):
    def setUp(self):
        self.t = [100.0]
        self.asked = []
        self.answer = (200, b'{"n": 1}')

        def fetch(port):
            self.asked.append(port)
            if isinstance(self.answer, Exception):
                raise self.answer
            return self.answer

        self.cache = mfp_state_cache.StateCache(fetch, clock=lambda: self.t[0], fresh_s=1.0)

    def test_an_ok_answer_serves_every_caller_for_a_moment(self):
        self.assertEqual(self.cache.get(1), (200, b'{"n": 1}'))
        self.t[0] += 0.5
        self.cache.get(1)
        self.assertEqual(self.asked, [1])
        self.t[0] += 0.6
        self.cache.get(1)
        self.assertEqual(self.asked, [1, 1])
        self.cache.get(2)  # each unit its own
        self.assertEqual(self.asked, [1, 1, 2])

    def test_an_action_drops_it(self):
        self.cache.get(1)
        self.cache.drop(1)
        self.cache.get(1)
        self.assertEqual(self.asked, [1, 1])

    def test_a_failure_is_not_reused_later(self):
        self.answer = (502, b"{}")
        self.cache.get(1)
        self.t[0] += 0.1
        self.cache.get(1)
        self.assertEqual(self.asked, [1, 1])
        self.answer = OSError("down")
        with self.assertRaises(OSError):
            self.cache.get(1)

    def test_callers_during_a_slow_answer_share_it(self):
        gate = threading.Event()
        calls = []

        def slow(port):
            calls.append(port)
            gate.wait(5)
            return (200, b"{}")

        cache = mfp_state_cache.StateCache(slow, fresh_s=0.0)  # nothing reused by age: only by sharing
        got = []
        threads = [threading.Thread(target=lambda: got.append(cache.get(7))) for _ in range(8)]
        threads[0].start()
        while not calls:
            time.sleep(0.005)
        for th in threads[1:]:
            th.start()
        time.sleep(0.05)
        gate.set()
        for th in threads:
            th.join(5)
        self.assertEqual(len(got), 8)
        self.assertEqual(calls, [7])  # eight pages, one upstream request


class ThroughTheRoute(Base):
    def test_pages_polling_together_ask_the_unit_once(self):
        for _ in range(5):
            code, _, _ = self.call("GET", "/mfp/hpm477/api/state")
            self.assertEqual(code, 200)
        self.assertEqual([s[1] for s in FakeUnit.seen].count("/api/state"), 1)

    def test_an_action_makes_the_next_read_fresh(self):
        self.call("GET", "/mfp/hpm477/api/state")
        self.call("POST", "/mfp/hpm477/api/key", {"key": "home"})
        self.call("GET", "/mfp/hpm477/api/state")
        self.assertEqual([s[1] for s in FakeUnit.seen].count("/api/state"), 2)


if __name__ == "__main__":
    unittest.main()
