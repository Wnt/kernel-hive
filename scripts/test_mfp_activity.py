"""/mfp/<station>/api/activity (scripts/serve/mfp_activity.py): the printer's mechanism events.

The engine log is a real file the test appends to the way the engine peer does
(bursts of JSON lines, the job set-up command 0x5029 among status traffic); the
tracker is ticked by hand with a fake clock. The route half goes through the
same shim as test_mfp_route.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "serve"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mfp_activity  # noqa: E402

import test_mfp_route  # noqa: E402

# One page, as the live station logged it on 2026-12-20 (records trimmed, order kept).
JOB = [
    {"cmd": ["5029 action 0x5029"], "dir": "fmt>eng", "n": 1009},
    {"cmd": ["0001 poll status 0"], "dir": "fmt>eng", "n": 1010},
    {"cmds": ["0001"], "dir": "eng>fmt", "n": 1011, "type": "ACK"},
    {"dir": "page", "event": "reserved", "n": 1039, "slot": 3},
    {"dir": "page", "event": "picked", "n": 1055, "slot": 3, "vns": 98459844606},
    {"dir": "page", "event": "top", "n": 1055, "top_at": 99459844606, "vns": 98459844606},
    {"dir": "jam", "event": "sheet-picked", "n": 1057, "sheet": 2, "slot": 3, "vns": 98463481370},
]
JOB_END = [
    {"dir": "page", "event": "video-ended", "n": 1082, "side": 1, "slot": 3, "vns": 99580115222},
    {"dir": "page", "event": "delivered", "kind": "P", "n": 1082, "sides": 1, "slot": 3, "vns": 102480115222},
    {"dir": "page", "event": "released", "n": 1094, "slot": 3, "vns": 102600385843},
]


def lines(recs):
    return "".join(json.dumps(r) + "\n" for r in recs)


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class TrackerTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.path = os.path.join(d, "eng.jsonl")
        with open(self.path, "w") as f:
            f.write(lines([{"dir": "start", "n": 0}] + JOB + JOB_END))  # history: never replayed
        self.clock = Clock()
        self.state = {"scanner": {"feeder": {"sheets": 0}}, "scan": {}}
        self.tr = mfp_activity.Tracker(
            "hpm477", lambda: self.state, path=self.path, clock=self.clock, start_thread=False
        )
        self.addCleanup(self.tr.close)

    def append(self, recs):
        with open(self.path, "a") as f:
            f.write(lines(recs))

    def step(self, dt=0.25):
        self.clock.t += dt
        self.tr.tick()

    def test_without_since_only_the_cursor(self):
        self.step()
        self.append(JOB)
        self.step()
        out = self.tr.ask(None)
        self.assertEqual(out["events"], [])
        self.assertEqual(out["seq"], 4)

    def test_a_job_in_order_with_host_time(self):
        self.step()  # opens at the end: the history is not news
        self.assertEqual(self.tr.ask(0)["events"], [])
        self.append(JOB)
        self.step()
        t1 = self.clock.t
        self.append(JOB_END)
        self.step(3.0)
        evs = self.tr.ask(0)["events"]
        want = ["wake", "reserve", "pick", "top", "image-end", "deliver", "release"]
        self.assertEqual([e["kind"] for e in evs], want)
        self.assertEqual([e["seq"] for e in evs], list(range(1, 8)))
        self.assertEqual(evs[0]["t"], t1)
        self.assertEqual(evs[2]["slot"], 3)
        self.assertAlmostEqual(evs[3]["t"], t1 + 1.0, places=3)  # /TOP: top_at is 1 s of vns after the pick
        self.assertEqual(evs[5]["sides"], 1)
        # inside one burst: spread back by vns, never before the previous read
        self.assertEqual(evs[-1]["t"], self.clock.t)
        self.assertAlmostEqual(evs[-2]["t"], self.clock.t - 0.120270621, places=3)
        self.assertEqual(evs[-3]["t"], t1)  # 3.02 s of vns back would be before the last read: clamped
        self.assertEqual([e["kind"] for e in self.tr.ask(evs[3]["seq"])["events"]], ["image-end", "deliver", "release"])

    def test_doors_trays_jams_and_power(self):
        self.step()
        self.append(
            [
                {"dir": "jam", "event": "door-open", "door": "front", "vns": 1},
                {"dir": "jam", "event": "door-closed", "door": "front", "vns": 2},
                {"dir": "jam", "event": "tray-pulled", "tray": 2, "vns": 3},
                {"dir": "jam", "event": "jam-raised", "kind": "output", "vns": 4},
                {"dir": "jam", "event": "jam-cleared", "vns": 5},
                {"dir": "end", "n": 9},
            ]
        )
        self.step()
        evs = self.tr.ask(0)["events"]
        self.assertEqual(
            [(e["kind"], e.get("door"), e.get("open"), e.get("out")) for e in evs],
            [
                ("door", "front", True, None),
                ("door", "front", False, None),
                ("tray", None, None, True),
                ("jam", None, None, None),
                ("jam-clear", None, None, None),
                ("power-off", None, None, None),
            ],
        )

    def test_a_new_engine_run_is_read_from_its_start(self):
        self.step()
        os.replace(self.path, self.path + ".prev")
        with open(self.path, "w") as f:
            f.write(lines([{"dir": "start", "n": 0}]))
        self.step()
        self.assertEqual([e["kind"] for e in self.tr.ask(0)["events"]], ["power-on"])

    def test_bounded(self):
        self.step()
        with open(self.path, "ab") as f:  # a burst bigger than one read: skipped, not buffered
            f.write(b"x" * (mfp_activity.READ_CAP + 10) + b"\n")
        self.step()
        self.append(JOB)
        self.step()
        self.assertEqual(self.tr.ask(0)["events"][0]["kind"], "wake")
        for _ in range(mfp_activity.RING + 50):
            self.append([{"dir": "page", "event": "top", "vns": 1}])
            self.step()
        self.assertEqual(len(self.tr.ask(0)["events"]), mfp_activity.RING)
        with open(self.path, "ab") as f:  # a partial line never grows past its cap
            f.write(b"y" * (mfp_activity.LINE_CAP * 2))
        self.step()
        self.assertLessEqual(len(self.tr.buf), mfp_activity.LINE_CAP)

    def test_reset_when_the_cursor_is_not_ours(self):
        self.step()
        self.assertTrue(self.tr.ask(99)["reset"])

    def test_scanner_from_state(self):
        self.step()
        self.state = {"scanner": {"feeder": {"sheets": 3}}, "scan": {}}
        self.step(2)
        self.state = {"scanner": {"feeder": {"sheets": 3}}, "scan": {"state": "running", "source": "feeder"}}
        self.step(2)
        self.state = {"scanner": {"feeder": {"sheets": 2}}, "scan": {"state": "running", "source": "feeder"}}
        self.step(2)
        self.state = {"scanner": {"feeder": {"sheets": 0}}, "scan": {"state": "done"}}
        self.step(2)
        self.state = {"scanner": {"feeder": {"sheets": 9}}, "scan": {}}
        self.step(2)
        self.state = {"scanner": {"feeder": {"sheets": 0}}, "scan": {}}
        self.step(2)
        got = [(e["kind"], e.get("source"), e.get("sheets")) for e in self.tr.ask(0)["events"]]
        self.assertEqual(
            got,
            [
                ("adf-load", None, 3),
                ("scan-start", "feeder", None),
                ("adf-feed", None, None),
                ("adf-feed", None, None),
                ("adf-feed", None, None),
                ("scan-end", None, None),
                ("adf-load", None, 9),
                ("adf-load", None, 0),
            ],
        )

    def test_parse_since(self):
        self.assertEqual(mfp_activity.parse_since("since=12"), (12, None))
        self.assertEqual(mfp_activity.parse_since("x=1"), (None, None))
        self.assertIsNotNone(mfp_activity.parse_since("since=-1")[1])
        self.assertIsNotNone(mfp_activity.parse_since("since=" + "9" * 20)[1])


class Route(test_mfp_route.Base):
    def setUp(self):
        super().setUp()
        d = tempfile.mkdtemp()
        run = Path(d, "kh-hpm477", "unit", "live", "run")
        run.mkdir(parents=True)
        (run / "eng.jsonl").write_text("")
        old = mfp_activity.UNIT_ROOT
        mfp_activity.UNIT_ROOT = d
        mfp_activity._TRACKERS.clear()
        self.addCleanup(setattr, mfp_activity, "UNIT_ROOT", old)
        self.addCleanup(mfp_activity._TRACKERS.clear)

    def test_visitor_gets_the_feed(self):
        code, body, hdr = self.call("GET", "/mfp/hpm477/api/activity")
        self.assertEqual(code, 200)
        doc = json.loads(body)
        self.assertEqual((doc["seq"], doc["events"]), (0, []))
        self.assertIn("now", doc)
        self.assertEqual(hdr["Content-Type"], "application/json")
        self.assertEqual(json.loads(self.call("GET", "/mfp/hpm477/api/activity?since=0")[1])["events"], [])
        # the front end's own event log stays unrouted
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0")[0], 404)

    def test_gate_and_validation(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/activity", tok="tw")[0], 403)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/activity", tok=None)[0], 401)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/activity?since=x")[0], 400)
        self.assertEqual(self.call("GET", "/mfp/noprinter/api/activity")[0], 404)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/activity", body={})[0], 404)

    def test_rate_limited(self):
        burst = int(test_mfp_route.mfp_route.LIMITS["activity"][1])
        codes = [self.call("GET", "/mfp/hpm477/api/activity")[0] for _ in range(burst + 1)]
        self.assertEqual(codes[:burst], [200] * burst)
        self.assertEqual(codes[-1], 429)


if __name__ == "__main__":
    unittest.main()
