"""The visitor counts of serve/visits.py."""

import sqlite3
import sys
import tempfile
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

    def way(self, got, link="", site=""):
        return next(w for w in got["ways"] if (w["link"], w["site"]) == (link, site))

    def steps(self, got, **which):
        way = self.way(got, **which)
        return [way[k] for k in ("arrived", "hall", "opened", "used")]

    def test_how_far_the_visitors_of_each_link_and_site_came(self):
        links = {"begin": "Short", "start": "Video"}
        for who in "abc":
            self.beat(who, via="begin", source="youtube.com")
        self.beat("a", 5, hall=True)
        self.beat("b", 5, hall=True)
        self.beat("a", 60, station="win95")
        self.v.seen("a", **WHO, counts={"win95": (1, 0)})
        self.beat("d", source="github.com", station="irix")
        self.beat("e")
        self.beat("r", via="begin", kind="robot")
        got = self.v.report(6, links)
        self.assertEqual(
            [(w["link"], w["name"], w["site"]) for w in got["ways"]],
            [("begin", "Short", ""), ("start", "Video", ""), ("", "", "github.com"), ("", "", "")],
        )
        self.assertEqual(self.steps(got, link="begin"), [3, 2, 1, 1])
        self.assertEqual(self.steps(got, link="start"), [0, 0, 0, 0])
        self.assertEqual(self.steps(got, site="github.com"), [1, 0, 1, 0])
        self.assertEqual(self.steps(got), [1, 0, 0, 0])

    def test_a_visitor_stays_with_what_first_brought_them(self):
        self.beat("a", via="begin")
        self.beat("a", 3 * 86400)
        self.beat("a", 60, via="start", source="github.com")
        got = self.v.report(6, {"begin": "", "start": ""})
        self.assertEqual([w["arrived"] for w in got["ways"]], [1, 0, 0])
        self.assertTrue(self.v.came_by("start"))
        self.assertFalse(self.v.came_by("intro"))

    def test_a_database_from_before_the_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "visits.db"
            db = sqlite3.connect(path)
            db.execute(
                "CREATE TABLE visit(id INTEGER PRIMARY KEY, visitor TEXT NOT NULL, kind TEXT NOT NULL,"
                " start INTEGER NOT NULL, last INTEGER NOT NULL, country TEXT NOT NULL, device TEXT NOT NULL,"
                " source TEXT NOT NULL, waited INTEGER NOT NULL DEFAULT 0)"
            )
            db.execute("INSERT INTO visit VALUES(1, 'x', 'visitor', ?, ?, 'FI', 'phone', 'youtube.com', 0)", (T0, T0))
            db.commit()
            db.close()
            for _ in range(2):
                self.v = visits.Visits(path, clock=lambda: self.now)
                self.beat("a", 1, via="begin", hall=True)
                got = self.v.report(6, {"begin": "Short"})
                self.assertEqual(self.steps(got, link="begin"), [1, 1, 0, 0])
                self.assertEqual(self.steps(got, site="youtube.com"), [1, 0, 0, 0])
                self.v._db.close()

    def test_a_pause_makes_a_new_visit_of_the_same_visitor(self):
        self.beat("a", source="youtube.com")
        self.beat("a", visits.NEW_VISIT_SECS + 1, country="SE")
        self.beat("b")
        got = self.v.report(6)
        self.assertEqual((got["totals"]["visits"], got["totals"]["visitors"]), (3, 2))
        self.assertEqual(got["countries"], [{"name": "FI", "visitors": 2}, {"name": "SE", "visitors": 1}])
        self.assertEqual(self.way(got, site="youtube.com")["arrived"], 1)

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
