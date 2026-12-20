"""/mfp/<station>/api/activity (scripts/serve/mfp_activity.py): the printer's mechanism events.

The source is the front end's /api/events (emulator delivery station-7: engine
page/jam records plus engine-start/stop and the scanner model's motors, each
with a host `wall`), faked here as a list the test appends to; the tracker is
ticked by hand with a fake clock. The route half goes through the same shim as
test_mfp_route.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "serve"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mfp_activity  # noqa: E402

import test_mfp_route  # noqa: E402

# One page from a 9100 job, as the station-7 front end lists it (rig, 2026-12-20; trimmed, order kept).
JOB = [
    {"dir": "engine", "event": "engine-start", "source": "derived", "wall": 1000.10},
    {"dir": "page", "event": "picked", "slot": 3, "vns": 98459844606, "wall": 1000.10},
    {"dir": "page", "event": "top", "top_at": 99459844606, "vns": 98459844606, "wall": 1000.10},
    {"dir": "jam", "event": "sheet-picked", "sheet": 2, "slot": 3, "vns": 98463481370, "wall": 1000.12},
    {"dir": "page", "event": "video-ended", "side": 1, "slot": 3, "vns": 99580115222, "wall": 1001.3},
    {"dir": "page", "event": "delivered", "sides": 1, "slot": 3, "vns": 102480115222, "wall": 1006.5},
    {"dir": "engine", "event": "engine-stop", "why": "idle", "source": "derived", "wall": 1010.5},
]


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class Front:
    """The front end's /api/events and /api/state, in memory."""

    def __init__(self):
        self.events = [{"seq": i, "run": 0, "event": {"dir": "page", "event": "picked", "wall": 1.0}} for i in range(5)]
        self.state = {"events_seq": 5, "supervisor_pid": 100, "scanner": {"feeder": {"sheets": 0}}}
        self.up = True
        self.asked = []
        self.junk = []

    def add(self, recs):
        for r in recs:
            self.events.append({"seq": len(self.events), "run": 0, "event": dict(r)})
        self.state["events_seq"] = len(self.events)

    def fetch_events(self, since, wait):
        self.asked.append((since, wait))
        if not self.up:
            return None
        out, self.junk = [e for e in self.events if e["seq"] >= since] + self.junk, []
        return out

    def fetch_state(self):
        return self.state if self.up else None


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.front = Front()
        self.tr = mfp_activity.Tracker(
            "hpm477", self.front.fetch_state, self.front.fetch_events, clock=self.clock, start_thread=False
        )

    def step(self, dt=1.0):
        self.clock.t += dt
        self.tr.tick()

    def test_starts_at_the_present_and_without_since_answers_the_cursor(self):
        self.step()
        self.assertEqual(self.tr.ask(0)["events"], [])  # the front end's past is not news
        self.assertEqual(self.front.asked[-1], (5, mfp_activity.WAIT))
        self.front.add(JOB)
        self.step()
        out = self.tr.ask(None)
        self.assertEqual((out["events"], out["seq"]), ([], 6))  # sheet-picked has no sound

    def test_a_job_in_order_with_the_front_ends_host_time(self):
        self.step()
        self.front.add(JOB)
        self.step(12)
        evs = self.tr.ask(0)["events"]
        want = ["engine-start", "pick", "top", "image-end", "deliver", "engine-stop"]
        self.assertEqual([e["kind"] for e in evs], want)
        self.assertEqual([e["t"] for e in evs], [1000.1, 1000.1, 1001.1, 1001.3, 1006.5, 1010.5])  # top: +top_at
        self.assertEqual((evs[1]["slot"], evs[4]["sides"], evs[5]["why"]), (3, 1, "idle"))
        self.assertEqual([e["kind"] for e in self.tr.ask(evs[3]["seq"])["events"]], ["deliver", "engine-stop"])
        self.step()
        self.assertEqual(len(self.tr.ask(0)["events"]), 6)  # read once only

    def test_scanner_moves_doors_trays_jams(self):
        self.step()
        self.front.add(
            [
                {"dir": "scanner", "event": "carriage-start", "wall": 1001.0},
                {"dir": "scanner", "event": "carriage-stop", "wall": 1004.0},
                {"dir": "scanner", "event": "feeder-start", "wall": 1005.0},
                {"dir": "scanner", "event": "feeder-sheet", "sheet": 1, "wall": 1006.0},
                {"dir": "scanner", "event": "feeder-stop", "wall": 1007.0},
                {"dir": "jam", "event": "door-open", "door": "front", "vns": 1, "wall": 1008.0},
                {"dir": "jam", "event": "door-closed", "door": "front", "vns": 2, "wall": 1009.0},
                {"dir": "jam", "event": "tray-pulled", "tray": 2, "vns": 3, "wall": 1009.5},
                {"dir": "jam", "event": "jam-raised", "kind": "output", "vns": 4, "wall": 1010.0},
                {"dir": "engine", "event": "engine-stop", "why": "bogus", "wall": 1010.0},
                {"dir": "start", "wall": 1011.0},
                {"dir": "scanner", "event": "laser-fire", "wall": 1012.0},
            ]
        )
        self.step()
        got = [
            (e["kind"], e.get("door"), e.get("open"), e.get("sheet"), e.get("why")) for e in self.tr.ask(0)["events"]
        ]
        self.assertEqual(
            got,
            [
                ("carriage-start", None, None, None, None),
                ("carriage-stop", None, None, None, None),
                ("feeder-start", None, None, None, None),
                ("adf-feed", None, None, 1, None),
                ("feeder-stop", None, None, None, None),
                ("door", "front", True, None, None),
                ("door", "front", False, None, None),
                ("tray", None, None, None, None),
                ("jam", None, None, None, None),
                ("engine-stop", None, None, None, None),
                ("power-on", None, None, None, None),
            ],
        )

    def test_a_wall_far_from_now_is_not_trusted(self):
        self.step()
        self.front.add([{"dir": "engine", "event": "engine-start", "wall": 5.0}, {"dir": "start"}])
        self.step()
        self.assertEqual([e["t"] for e in self.tr.ask(0)["events"]], [self.clock.t, self.clock.t])

    def test_a_new_launch_numbering_again(self):
        self.step()
        self.front.events = []
        self.front.state.update(events_seq=0, supervisor_pid=200)  # a new launch, its state read before its first event
        self.front.add([{"dir": "start", "wall": 1001.0}])
        self.front.state["events_seq"] = 0
        self.clock.t += mfp_activity.STATE_EVERY
        self.tr.read_state()
        self.tr.read_events()
        self.assertEqual([e["kind"] for e in self.tr.ask(0)["events"]], ["power-on"])

    def test_a_stale_state_answer_never_replays(self):
        """Live, 2026-12-20: the shared state answer lags the events by up to a second; its lower events_seq
        stepped the cursor back and every event of a copy came twice."""
        self.step()
        self.front.add(JOB[:3])
        self.step()
        self.front.state["events_seq"] = 5  # the cached answer from before the job
        self.clock.t += mfp_activity.STATE_EVERY
        self.tr.tick()
        self.tr.tick()
        self.assertEqual([e["kind"] for e in self.tr.ask(0)["events"]], ["engine-start", "pick", "top"])

    def test_bounded_and_junk(self):
        self.step()
        self.front.junk = [{"seq": "x", "event": {}}, {"seq": 999, "event": "not a dict"}, "junk", None]
        self.step()
        self.assertEqual((self.tr.cursor, self.tr.ask(0)["events"]), (5, []))
        for i in range(mfp_activity.RING + 50):
            self.front.add([{"dir": "page", "event": "picked", "wall": 1000.0 + i / 100}])
            self.step(0.01)
        self.assertEqual(len(self.tr.ask(0)["events"]), mfp_activity.RING)

    def test_front_end_down(self):
        self.front.up = False
        self.step()
        self.assertIsNone(self.tr.cursor)
        self.assertFalse(self.tr.read_events())
        self.front.up = True
        self.step(2)
        self.assertEqual(self.tr.cursor, 5)

    def test_reset_when_the_cursor_is_not_ours(self):
        self.step()
        self.assertTrue(self.tr.ask(99)["reset"])

    def test_feeder_loads_from_state(self):
        self.step()
        for sheets in (3, 2, 0, 9, 0):
            self.front.state["scanner"] = {"feeder": {"sheets": sheets}}
            self.clock.t += mfp_activity.STATE_EVERY
            self.tr.read_state()
        got = [(e["kind"], e.get("sheets")) for e in self.tr.ask(0)["events"]]
        self.assertEqual(got, [("adf-load", 3), ("adf-load", 9), ("adf-load", 0)])  # 3->2->0 is feeding

    def test_parse_since(self):
        self.assertEqual(mfp_activity.parse_since("since=12"), (12, None))
        self.assertEqual(mfp_activity.parse_since("x=1"), (None, None))
        self.assertIsNotNone(mfp_activity.parse_since("since=-1")[1])
        self.assertIsNotNone(mfp_activity.parse_since("since=" + "9" * 20)[1])


class Route(test_mfp_route.Base):
    def setUp(self):
        super().setUp()
        mfp_activity._TRACKERS.clear()
        self.addCleanup(mfp_activity._TRACKERS.clear)

    def test_visitor_gets_the_feed(self):
        code, body, hdr = self.call("GET", "/mfp/hpm477/api/activity")
        self.assertEqual(code, 200)
        doc = json.loads(body)
        self.assertEqual((doc["seq"], doc["events"]), (0, []))
        self.assertIn("now", doc)
        self.assertEqual(hdr["Content-Type"], "application/json")
        self.assertEqual(json.loads(self.call("GET", "/mfp/hpm477/api/activity?since=0")[1])["events"], [])
        # the front end's own /api/events is routed since station-6: test_mfp_route.Events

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
