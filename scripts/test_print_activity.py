"""Print activity: the registry's address map (scripts/serve/print_senders.py) and
the gated route that answers one station's print jobs from the printer's own
front end (scripts/serve/print_activity_route.py; emulator delivery station-6)."""

from __future__ import annotations

import http.client
import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "serve"))

import mfp_route  # noqa: E402
import print_activity_route as route  # noqa: E402
import print_senders  # noqa: E402

PRINTER = "10.99.0.50"
REG = print_senders.Senders(ROOT / "registry" / "stations")


class Registry(unittest.TestCase):
    def test_real_registry_maps_every_print_client(self):
        by_ip = print_senders.load_registry(ROOT / "registry" / "stations")
        self.assertEqual(by_ip["10.99.0.35"], "freebsd411")
        self.assertEqual(by_ip["10.99.0.14"], "solaris")
        self.assertEqual(by_ip["10.99.0.23"], "macos753")
        self.assertEqual(by_ip["10.99.0.44"], "macos9")
        self.assertEqual(by_ip["10.99.0.45"], "macosx")
        self.assertNotIn(PRINTER, by_ip)  # the printer does not print to itself
        self.assertNotIn("10.99.0.1", by_ip)  # labhost is no station

    def test_rows_without_an_address_or_with_junk_are_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.json").write_text(
                json.dumps({"id": "a", "retronet": {"address": "10.99.0.9", "planes": ["print"]}})
            )
            (p / "b.json").write_text(json.dumps({"id": "b", "retronet": {"planes": ["web"]}}))
            (p / "c.json").write_text("{not json")
            (p / "d.json").write_text(json.dumps({"id": "d"}))
            (p / "e.json").write_text(json.dumps({"id": "e", "retronet": {"address": "not an address"}}))
            self.assertEqual(print_senders.load_registry(p), {"10.99.0.9": "a"})

    def test_rereads_when_a_file_changes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.json").write_text(json.dumps({"id": "a", "retronet": {"address": "10.99.0.9"}}))
            t = [0.0]
            s = print_senders.Senders(p, clock=lambda: t[0])
            self.assertEqual(s.station("10.99.0.9"), "a")
            (p / "a.json").write_text(json.dumps({"id": "b", "retronet": {"address": "10.99.0.9"}}) + " ")
            self.assertEqual(s.station("10.99.0.9"), "a")  # not before REREAD_S
            t[0] += print_senders.REREAD_S
            self.assertEqual(s.station("10.99.0.9"), "b")

    def test_annotate_adds_station_beside_every_sender(self):
        doc = {
            "tray": [{"serial": 1, "sender": "10.99.0.35"}, {"serial": 2, "sender": None}],
            "jobs": [{"id": 1, "sender": "10.99.0.1"}],
        }
        print_senders.annotate(doc, REG)
        self.assertEqual(doc["tray"][0]["station"], "freebsd411")
        self.assertNotIn("station", doc["tray"][1])
        self.assertIsNone(doc["jobs"][0]["station"])


def job(i, sender, state="done", pages=(), opened="2026-12-20T20:00:00", **kw):
    return {"id": i, "sender": sender, "state": state, "pages": list(pages), "proto": "raw", "sides": len(pages),
            "opened": opened, "user": "<script>", "name": "x" * 500, **kw}  # fmt: skip


class Pure(unittest.TestCase):
    def test_merge_takes_open_states_from_printing(self):
        jobs, jammed, offline = route.merge(
            {"jobs": [job(1, "10.99.0.14", "waiting"), job(2, "10.99.0.35", "done", [3])]},
            {"printing": [{"id": 1, "state": "printing", "sender": "10.99.0.14"}], "engine": {"jammed": True}},
        )
        self.assertEqual([(j["id"], j["state"]) for j in jobs], [(1, "printing"), (2, "done")])
        self.assertEqual((jammed, offline), (True, False))
        self.assertEqual(route.merge(None, None), ([], False, True))
        self.assertEqual(route.merge({"jobs": "junk"}, {"printing": None})[0], [])

    def test_answer_is_one_stations_jobs_without_guest_text(self):
        jobs = [job(1, "10.99.0.14", "done", [1, 2]), job(2, "10.99.0.35", "printing"), job(3, "10.99.0.14", "bogus")]
        a = route.answer(jobs, False, False, "solaris", REG)
        self.assertEqual(
            a["jobs"],
            [
                {"key": "2026-12-20T20:00:00#1", "state": "done", "proto": "raw", "sides": 2, "pages": 2,
                 "opened": "2026-12-20T20:00:00"},
                {"key": "2026-12-20T20:00:00#3", "state": "unknown", "proto": "raw", "sides": 0, "pages": 0,
                 "opened": "2026-12-20T20:00:00"},
            ],
        )  # fmt: skip
        self.assertNotIn("<script>", json.dumps(a))
        self.assertEqual(route.answer(jobs, False, False, "freebsd411", REG)["jobs"][0]["state"], "printing")
        self.assertEqual(route.answer(jobs, False, True, "nt4", REG), {"printer": "hpm477", "jobs": [],
                         "jammed": False, "seq": 0, "events": [], "offline": True})  # fmt: skip

    def test_answer_keeps_the_newest(self):
        jobs = [job(i, "10.99.0.14") for i in range(1, 12)]
        keys = [j["key"] for j in route.answer(jobs, False, False, "solaris", REG)["jobs"]]
        self.assertEqual(len(keys), route.JOBS_MAX)
        self.assertTrue(keys[-1].endswith("#11"))


# ---- the route over HTTP: a fake front end, a shim handler -----------------------
class FakeFront(BaseHTTPRequestHandler):
    jobs: dict = {}
    state: dict = {}
    hits: list = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.hits.append(self.path)
        body = json.dumps(self.jobs if self.path == "/api/jobs" else self.state).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Users:
    by_token = {"tv": {"role": "viewer"}, "ta": {"role": "admin"}, "tw": {"role": "walkin"}, "tn": {"role": "anon"}}

    def user_for_token(self, tok):
        return self.by_token.get(tok)


def make_shim(tiles, snapshot, buckets, public):
    class Shim(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype, cache=True, extra=None):
            body = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.close_connection = True
            qs = parse_qs(urlparse(self.path).query)
            route.dispatch(
                self, Users(), lambda h: (h.headers.get("Cookie") or "").replace("s=", ""), qs, lambda: tiles,
                snapshot, buckets,
            )  # fmt: skip

    Shim.public = public
    return Shim


class Route(unittest.TestCase):
    public = True

    def setUp(self):
        FakeFront.jobs = {"jobs": [job(1, "10.99.0.14", "done", [1]), job(2, "10.99.0.35", "receiving")]}
        FakeFront.state = {"printing": [{"id": 2, "state": "waiting", "sender": "10.99.0.35"}], "engine": {}}
        FakeFront.hits = []
        self.front = ThreadingHTTPServer(("127.0.0.1", 0), FakeFront)
        threading.Thread(target=self.front.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.front.server_close)
        self.addCleanup(self.front.shutdown)
        self.t = [0.0]
        self.buckets = mfp_route.Buckets(clock=lambda: self.t[0])
        self.snapshot = route.Snapshot(clock=lambda: self.t[0])
        self.tiles = {"hpm477": {"mfpPort": self.front.server_address[1]}}
        saved = print_senders.SENDERS
        print_senders.SENDERS = REG
        self.addCleanup(setattr, print_senders, "SENDERS", saved)
        self.srv = ThreadingHTTPServer(
            ("127.0.0.1", 0), make_shim(self.tiles, self.snapshot, self.buckets, self.public)
        )
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def get(self, query, tok="tv"):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=10)
        c.request("GET", "/print-activity?" + query, headers={"Cookie": f"s={tok}"} if tok else {})
        r = c.getresponse()
        body = json.loads(r.read() or b"{}")
        c.close()
        return r.status, body

    def test_viewer_and_admin_get_their_station_only(self):
        for tok in ("tv", "ta"):
            code, body = self.get("station=freebsd411", tok)
            self.assertEqual(code, 200)
            self.assertEqual([(j["state"], j["proto"]) for j in body["jobs"]], [("waiting", "raw")])
        self.assertEqual([j["pages"] for j in self.get("station=solaris")[1]["jobs"]], [1])
        self.assertEqual(self.get("station=nt4")[1]["jobs"], [])

    def test_an_old_pages_since_is_accepted(self):
        self.assertEqual(self.get("station=solaris&since=12")[0], 200)

    def test_the_front_end_is_asked_once_per_snapshot(self):
        for _ in range(4):
            self.get("station=solaris")
        self.assertEqual(sorted(FakeFront.hits), ["/api/jobs", "/api/state"])
        self.t[0] += route.SNAPSHOT_S
        self.get("station=solaris")
        self.assertEqual(len(FakeFront.hits), 4)

    def test_deny(self):
        self.assertEqual(self.get("station=solaris", tok=None)[0], 401)
        self.assertEqual(self.get("station=solaris", tok="bogus")[0], 401)
        self.assertEqual(self.get("station=solaris", tok="tw")[0], 403)
        self.assertEqual(self.get("station=solaris", tok="tn")[0], 403)

    def test_a_visitor_without_an_account_while_the_collection_needs_none(self):
        """mfp_route.GUESTS: one gate for this route and for /mfp."""
        self.addCleanup(setattr, mfp_route, "GUESTS", mfp_route.GUESTS)
        mfp_route.GUESTS = lambda: True
        burst = int(route.LIMIT[1])
        # Whatever cookie they send, one address is one caller.
        codes = [self.get("station=solaris", tok=tok)[0] for tok in [None, "bogus", "tw"] * burst]
        self.assertEqual(codes[:burst], [200] * burst)
        self.assertEqual(set(codes[burst:]), {429})

    def test_bad_parameters(self):
        self.assertEqual(self.get("since=0")[0], 400)
        self.assertEqual(self.get("station=../x")[0], 400)
        self.assertEqual(self.get("station=solaris&since=-1")[0], 400)
        self.assertEqual(self.get("station=solaris&since=1e9")[0], 400)

    def test_rate_limited_per_caller(self):
        burst = int(route.LIMIT[1])
        codes = [self.get("station=solaris")[0] for _ in range(burst + 1)]
        self.assertEqual(codes[:burst], [200] * burst)
        self.assertEqual(codes[-1], 429)
        self.assertEqual(self.get("station=solaris", tok="ta")[0], 200)  # someone else's bucket

    def test_no_front_end_reads_as_offline(self):
        self.tiles["hpm477"]["mfpPort"] = 1  # not a port the route will use
        code, body = self.get("station=solaris")
        self.assertEqual((code, body.get("offline"), body["jobs"]), (200, True, []))


class RouteLan(Route):
    """The LAN listener has no sessions: open like the rest of the LAN (mfp_route._who)."""

    public = False

    def test_deny(self):
        self.assertEqual(self.get("station=solaris", tok=None)[0], 200)

    def test_rate_limited_per_caller(self):  # one LAN caller = one address
        codes = [self.get("station=solaris", tok=None)[0] for _ in range(int(route.LIMIT[1]) + 1)]
        self.assertEqual(codes[-1], 429)


if __name__ == "__main__":
    unittest.main()
