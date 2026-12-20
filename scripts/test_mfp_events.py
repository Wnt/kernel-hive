"""/mfp/<station>/api/jobs and api/events (emulator delivery station-6): the sender's station on the job
records (print_senders.py) and the bounded long-poll (scripts/serve/mfp_events.py). The harness is
test_mfp_route.py's: a fake front end, a shim handler."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "serve"))

import mfp_events  # noqa: E402
import mfp_route  # noqa: E402
import print_senders  # noqa: E402

from test_mfp_route import Base, FakeUnit  # noqa: E402


class Jobs(Base):
    """station-6 (E6): the job records name their sender; the route adds the station at that address."""

    def setUp(self):
        super().setUp()
        saved = print_senders.SENDERS
        print_senders.SENDERS = print_senders.Senders(Path(__file__).resolve().parents[1] / "registry" / "stations")
        self.addCleanup(setattr, print_senders, "SENDERS", saved)

    def test_jobs_pages_and_take_carry_the_senders_station(self):
        code, body, hdr = self.call("GET", "/mfp/hpm477/api/jobs")
        self.assertEqual((code, hdr["Content-Type"]), (200, "application/json"))
        self.assertEqual(json.loads(body)["jobs"][0]["station"], "freebsd411")
        self.assertEqual(json.loads(body)["jobs"][0]["name"], "<b>x</b>")  # data, escaped by the page
        tray = json.loads(self.call("GET", "/mfp/hpm477/api/pages")[1])["tray"]
        self.assertEqual([r.get("station") for r in tray], ["solaris", None])
        taken = json.loads(self.call("POST", "/mfp/hpm477/api/take", {})[1])["taken"]
        self.assertEqual(taken[0]["station"], "solaris")

    def test_jobs_is_for_viewers_not_walkins(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/jobs", tok="tw")[0], 403)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/jobs", tok=None)[0], 401)


class Events(Base):
    """GET api/events?since=N&wait=S (station-6): validated, wait capped, waiters bounded, answer cut."""

    def setUp(self):
        super().setUp()
        FakeUnit.events = [{"seq": i, "run": 0, "event": {"dir": "page", "wall": 1.5}} for i in range(3)]

    def test_forwards_validated_parameters(self):
        code, body, _ = self.call("GET", "/mfp/hpm477/api/events?since=2&wait=0")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)[0]["event"]["wall"], 1.5)
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=2&wait=0")
        self.call("GET", "/mfp/hpm477/api/events")
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=0&wait=0")

    def test_wait_is_capped(self):
        self.call("GET", "/mfp/hpm477/api/events?since=0&wait=600")
        self.assertEqual(FakeUnit.seen[-1][1], f"/api/events?since=0&wait={mfp_events.EVENTS_WAIT_MAX}")

    def test_bad_parameters_are_400_and_never_forwarded(self):
        for q in ("since=-1", "since=1.5", "wait=x", "since=", "wait=1e3", "since=1&evil=1", "since=1%0a",
                  "since=" + "9" * 13):  # fmt: skip
            n = len(FakeUnit.seen)
            self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?" + q)[0], 400, q)
            self.assertEqual(len(FakeUnit.seen), n, q)

    def test_the_answer_is_cut_to_the_newest(self):
        FakeUnit.events = [{"seq": i, "run": 0, "event": {}} for i in range(mfp_events.EVENTS_MAX + 50)]
        out = json.loads(self.call("GET", "/mfp/hpm477/api/events?since=0")[1])
        self.assertEqual((len(out), out[0]["seq"]), (mfp_events.EVENTS_MAX, 50))

    def test_not_a_list_is_502(self):
        FakeUnit.events = {"seq": 1}
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0")[0], 502)

    def test_past_the_waiter_bound_the_wait_is_dropped(self):
        w = mfp_events.Waiters()
        for _ in range(mfp_events.EVENTS_WAITERS_PER_CALLER):
            self.assertTrue(w.enter("me"))
        self.assertFalse(w.enter("me"))  # this caller's bound
        self.assertTrue(w.enter("you"))
        w.leave("me")
        self.assertTrue(w.enter("me"))
        for i in range(mfp_events.EVENTS_WAITERS):
            w.enter(f"c{i}")
        self.assertFalse(w.enter("new"))  # the bound for everyone
        self.assertEqual(w.count(), mfp_events.EVENTS_WAITERS)
        saved, mfp_events.WAITERS = mfp_events.WAITERS, w
        self.addCleanup(setattr, mfp_events, "WAITERS", saved)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0&wait=20")[0], 200)
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=0&wait=0")
        self.assertEqual(w.count(), mfp_events.EVENTS_WAITERS)  # nothing leaked

    def test_a_waiter_is_released_after_its_answer(self):
        self.call("GET", "/mfp/hpm477/api/events?since=0&wait=3")
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=0&wait=3")
        self.assertEqual(mfp_events.WAITERS.count(), 0)

    def test_rate_limited(self):
        burst = int(mfp_route.LIMITS["events"][1])
        codes = [self.call("GET", "/mfp/hpm477/api/events?since=0")[0] for _ in range(burst + 1)]
        self.assertEqual(codes[-1], 429)

    def test_walkin_is_refused(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0", tok="tw")[0], 403)


if __name__ == "__main__":
    unittest.main()
