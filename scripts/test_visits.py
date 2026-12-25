"""The visitor counts of serve/visits.py."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
import visits

T0 = 1_800_000_000
WHO = {"kind": "visitor", "country": "FI", "device": "phone"}


class VisitsTest(unittest.TestCase):
    def setUp(self):
        self.now = T0
        self.v = visits.Visits(":memory:", clock=lambda: self.now)

    def beat(self, who, secs=0, **more):
        self.now += secs
        self.v.seen(who, **{**WHO, **more})

    def test_time_goes_to_the_machine_one_is_at(self):
        self.beat("a")
        self.beat("a", 30, station="win95")
        for _ in range(4):
            self.beat("a", 15, station="win95")
        self.beat("a", 5)  # the page's own beat, still at the machine
        self.beat("a", 600)  # away, then back in the hall
        self.v.seen("a", **WHO, counts={"win95": (3, 40)})
        got = self.v.report(6)
        self.assertEqual(got["stations"], [{"name": "win95", "visitors": 1, "seconds": 95, "clicks": 3, "keys": 40}])
        self.assertEqual((got["totals"]["visits"], got["totals"]["medianSeconds"]), (1, 695))
        self.assertEqual(got["now"], {"visitors": 1, "atMachines": 0})
        self.assertEqual(sum(p["keys"] for p in got["points"]), 40)

    def test_a_pause_makes_a_new_visit_of_the_same_visitor(self):
        self.beat("a", source="youtube.com")
        self.beat("a", visits.NEW_VISIT_SECS + 1, country="SE")
        self.beat("b")
        got = self.v.report(6)
        self.assertEqual((got["totals"]["visits"], got["totals"]["visitors"]), (3, 2))
        self.assertEqual(got["countries"], [{"name": "FI", "visitors": 2}, {"name": "SE", "visitors": 1}])
        self.assertIn({"name": "youtube.com", "visitors": 1}, got["sources"])

    def test_admins_and_robots_are_left_out(self):
        self.beat("a", kind="admin", station="win95")
        self.beat("p")
        self.beat("p", kind="robot")
        self.beat("p", 15, station="win95")  # says no more that it is one
        got = self.v.report(24)
        self.assertEqual((got["totals"]["visitors"], got["stations"], got["now"]["visitors"]), (0, [], 0))
        self.assertEqual(got["leftOut"], {"admin": 1, "robot": 1})

    def test_every_range_covers_its_time_with_equal_bars(self):
        self.beat("a", waiting=True)
        for hours, step in visits.RANGES.items():
            got = self.v.report(hours)
            self.assertAlmostEqual(len(got["points"]), hours * 3600 / step, delta=1)
            self.assertEqual(sum(p["visitors"] for p in got["points"]), 1)
            self.assertEqual(got["totals"]["waited"], 1)

    def test_no_name_or_address_is_kept(self):
        self.beat("user:jonni")
        self.assertNotIn("jonni", "\n".join(self.v._db.iterdump()))

    def test_what_a_browser_says(self):
        self.assertEqual(visits.host_of("www.YouTube.com", "x"), "youtube.com")
        for bad in (None, 3, "x", "a b", "https://a/b", "x" * 99):
            self.assertEqual(visits.host_of(bad, "x"), "")
        phone = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15E148 Safari"
        self.assertEqual(visits.device_of(phone), "phone")
        self.assertEqual(visits.device_of("Mozilla/5.0 (Linux; Android 15; SM-X910) Chrome Safari"), "tablet")
        self.assertEqual(visits.device_of("Mozilla/5.0 (X11; Linux x86_64) Firefox"), "computer")
        self.assertEqual(visits.kind_of("guest", phone, "human"), "visitor")
        self.assertEqual(visits.kind_of("guest", phone, "probe"), "robot")
        self.assertEqual(visits.kind_of("guest", "Googlebot/2.1", None), "robot")
        self.assertEqual(visits.kind_of("admin", phone, None), "admin")

    def test_counts_are_numbers_only(self):
        body = {"stations": {"win95": {"clicks": 2, "keys": "x"}, "BAD ID": {"clicks": 1}, "amiga": 3}}
        self.assertEqual(visits.counts_of(body), {"win95": (2, 0)})
        self.assertEqual(visits.counts_of({"stations": [1]}), {})


if __name__ == "__main__":
    unittest.main()
