"""Turns, the load guard, the meters and who may use a machine, over HTTP, against the real server module.

Needs the serving venv (fido2), like test_walkin_wiring.py:
    cd scripts && <venv>/bin/python -m unittest serve.test_capacity_wiring
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import http.client
import importlib.util
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
HAVE_FIDO2 = importlib.util.find_spec("fido2") is not None
ORIGIN = "https://gallery.example.com"
KEY = b"a-test-stream-ticket-key"


class FakeLoad:
    wait = 10.0

    def now(self):
        return {"cpu_used": 50.0, "machines_wait": self.wait}

    clock = staticmethod(time.time)

    def waiting(self):
        return self.wait

    ten_minutes = now

    def history(self, hours):
        return {"hours": hours, "points": []}


@unittest.skipUnless(HAVE_FIDO2, "needs the serving venv (fido2)")
class CapacityWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls._tmp.name)
        (tmp / "webroot").mkdir()
        (tmp / "webroot" / "index.html").write_text("<!doctype html><title>SPA</title>")
        ids = ("win95", "irix", "oldone", "hpm477", "hidden", "win11")
        rows = [{"id": i, "signalEndpoint": f"/signal/{i}.json", "listed": i != "hidden"} for i in ids]
        (tmp / "webroot" / "gallery-manifest.json").write_text(json.dumps({"entries": rows}))
        tiles = {}
        for i in ids:
            (tmp / i).mkdir()
            (tmp / i / "cert_hash_b64.txt").write_text("STATIONHASH\n")
            doc = {"tile": i} if i == "oldone" else {"tile": i, "ticket": 2}
            (tmp / i / "signaling.json").write_text(json.dumps(doc))
            tiles[i] = {"udpPort": 54091, "hashFile": str(tmp / i / "cert_hash_b64.txt")}
        (tmp / "tiles.json").write_text(json.dumps(tiles))
        os.environ.update(
            {
                "WEBROOT": str(tmp / "webroot"),
                "SIGNAL_CONFIG": str(tmp / "tiles.json"),
                "CERT": str(tmp / "leaf.crt"),
                "KEY": str(tmp / "leaf.key"),
                "AUTH_STATE": str(tmp / "auth-state.json"),
                "USAGE_STATS": str(tmp / "usage.json"),
                "ANALYTICS_DB": str(tmp / "analytics.db"),
                "TRACES_DB": str(tmp / "traces.db"),
                "LOGS_DB": str(tmp / "logs.db"),
                "VITALS_DB": str(tmp / "vitals.db"),
                "PUBLIC_HOST": "gallery.example.com",
                "PUBLIC_ORIGIN": ORIGIN,
                "OPS_SOCKET": "",
                "VISITS_DB": str(tmp / "visits.db"),
            }
        )
        spec = importlib.util.spec_from_file_location("osgallery_capacity", HERE / "osgallery-https-server.py")
        cls.server = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.server)
        from auth.service import AuthService  # noqa: PLC0415 - after the env above

        cls.auth = AuthService(
            tmp / "auth-state.json", "gallery.example.com", "OS gallery", ORIGIN, usage=cls.server.USAGE
        )
        cls.server.AUTH, cls.server.STREAM_KEY = cls.auth, KEY
        cls.tokens = {}
        for uid, role in (("v1", "viewer"), ("a1", "admin")):
            cls.auth.store.add_user_with_id(uid, uid, role)
            cls.tokens[role] = cls.auth.store.new_session(uid, "127.0.0.1", "test")
        cls.auth.collection.set_open({"id": "a1"}, True)
        cls.server._bind_collection(cls.auth)
        cls.server.CAPACITY.load = cls.load = FakeLoad()
        cls.server.CAPACITY._state = tmp / "turns.json"
        real, cls.server.CAPACITY.start = cls.server.CAPACITY.start, lambda limits: real(limits, lambda *_: None)
        cls.server._bind_capacity(cls.auth)
        cls.server._bind_stations(cls.auth)
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), cls.server.PublicH)
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls._tmp.cleanup()

    def setUp(self):
        self.server.capacity.TURNS_READY = True
        self.load.wait = 10.0
        self.switch(turns=False, guard=False, waitLimit=30)
        self.server.STATIONS.machines._moved = {}
        self.server.CAPACITY.turns._stations.clear()
        self.server.mfp_route.BUCKETS._state.clear()

    def call(self, path, body=None, who=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_address[1], timeout=10)
        headers = {"Accept": "application/json", "Origin": ORIGIN}
        if who:
            headers["Cookie"] = f"osg_session={self.tokens[who]}" if who in self.tokens else f"osg_visit={who:x<22}"
        conn.request("GET" if body is None else "POST", path, json.dumps(body) if body is not None else None, headers)
        resp = conn.getresponse()
        raw = resp.read().decode()
        conn.close()
        self.cookie = resp.getheader("Set-Cookie") or ""
        try:
            return resp.status, json.loads(raw)
        except ValueError:
            return resp.status, raw

    def test_the_first_address_keeps_who_is_signed_in(self):
        hosts = self.server.hosts
        first = "first.example.com"
        with mock.patch.object(hosts, "PASSKEY_HOST", first), mock.patch.object(hosts, "OLD_HOST_MOVES", True):
            for who, sent in ((None, 302), ("admin", None), ("viewer", None)):
                conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_address[1], timeout=10)
                headers = {"Host": first, "Accept": "text/html"}
                if who:
                    headers["Cookie"] = f"osg_session={self.tokens[who]}"
                conn.request("GET", "/look?a=1", None, headers)
                resp = conn.getresponse()
                there = resp.getheader("Location") or ""
                conn.close()
                self.assertEqual(there, f"{ORIGIN}/look?a=1&came={first}" if sent else "", who)
                self.assertEqual(resp.status == 302, bool(sent), who)

    def switch(self, **asked):
        status, doc = self.call("/auth/capacity/limits", asked, "admin")
        self.assertEqual(status, 200, doc)
        return doc

    def turn(self, who, do="here", station="win95"):
        return self.call("/turn", {"station": station, "do": do}, who)[1]["state"]

    def ticket(self, who, station="win95", query=""):
        """(session end, mode) of the ticket, checked as the station checks it; None when refused."""
        status, doc = self.call(f"/signal/{station}.json{query}", who=who)
        if status != 200:
            self.assertEqual(status, 423, doc)
            return None
        exp, nonce, sig, *tail = doc["path"].split("?")[0].removeprefix("/wt/").split(".")
        text = "|".join(["v2" if tail else "v1", station, exp, nonce, *tail])
        want = base64.urlsafe_b64encode(hmac.new(KEY, text.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
        self.assertEqual(sig, want)
        return (int(tail[0]), tail[1]) if tail else (0, "p")

    def test_off_everything_is_as_before(self):
        for who in ("alice", "bob", "viewer", "admin", None):
            self.assertEqual(self.ticket(who), (0, "p"))
            self.assertEqual(self.ticket(who, query="?watch=1"), (0, "p"))
        self.assertEqual(self.turn("alice"), "free")
        self.assertFalse(self.server.CAPACITY.host_full())

    def test_a_guest_gets_one_cookie_from_the_first_question(self):
        self.call("/auth/state")
        self.assertRegex(self.cookie, r"^osg_visit=[A-Za-z0-9_-]{22}; .*HttpOnly; Secure; SameSite=Lax$")
        for who in ("alice", "viewer"):
            self.call("/auth/state", who=who)
            self.assertEqual(self.cookie, "")

    def test_turns(self):
        self.switch(turns=True)
        until, mode = self.ticket("alice")
        self.assertEqual(mode, "p")
        self.assertAlmostEqual(until, time.time() + 3620, delta=5)
        self.assertEqual(self.ticket("alice")[0], until, "a reconnect does not lengthen the hour")
        self.assertIsNone(self.ticket("bob"))
        self.assertEqual(self.turn("viewer"), "waiting")
        self.assertEqual(self.ticket("admin"), (0, "p"))
        self.assertEqual(self.ticket("bob", "irix")[1], "p")
        for path, body in (("/restore/win95", {}), ("/webrtc/win95/offer", {"type": "offer", "sdp": "x"})):
            self.assertEqual(self.call(path, body, "bob")[0], 423)
            for who in ("alice", "admin"):
                self.assertNotEqual(self.call(path, body, who)[0], 423)

    def test_a_passer_by_watches_and_cannot_type(self):
        self.switch(turns=True)
        self.ticket("alice")
        self.assertEqual(self.ticket("bob", query="?watch=1")[1], "v")
        self.assertEqual(self.turn("carol"), "waiting")
        self.assertEqual(self.call("/auth/capacity/status", {}, "admin")[1]["live"]["waiting"], 1, "bob is not in line")
        self.assertIsNone(self.ticket("bob", "oldone", "?watch=1"), "a daemon that cannot tell gives no picture")
        self.assertEqual(self.ticket("bob", "oldone"), (0, "p"))

    def test_the_printer_is_everybodys(self):
        self.switch(turns=True)
        self.assertEqual([self.ticket(w, "hpm477") for w in ("alice", "bob")], [(0, "p")] * 2)

    def test_the_load_guard(self):
        self.turn("alice")
        self.load.wait = 95.0
        shown = self.switch(guard=True)
        self.assertEqual((shown["hostFull"], shown["waiting"], shown["opensBelow"]), (True, 95.0, 18))
        self.assertIsNone(self.ticket("bob", "irix"))
        self.assertIsNone(self.ticket("bob", "irix", "?watch=1"))
        self.assertEqual(self.call("/restore/irix", {}, "bob")[0], 423)
        self.assertEqual(self.turn("bob", station="irix"), "resting")
        self.assertEqual(self.ticket("alice"), (0, "p"))
        self.assertEqual(self.ticket("bob", query="?watch=1"), (0, "p"))
        self.assertEqual(self.ticket("admin", "irix"), (0, "p"))
        self.assertTrue(self.switch(waitLimit=95)["guard"])
        self.assertEqual(self.switch(guard=False)["waitLimit"], 95)
        self.assertEqual(self.ticket("bob", "irix"), (0, "p"))

    def test_a_machine_heard_in_the_hall_is_awake(self):
        self.load.wait = 95.0
        self.switch(guard=True)
        with mock.patch("station_sounds.sounding", lambda station: station == "irix"):
            self.assertEqual(self.ticket("bob", "irix", "?watch=1"), (0, "p"), "the music goes on")
            self.assertTrue(self.server.CAPACITY.turns.plays("irix", "guest:bob"), "its reset is open too")
            self.assertIsNone(self.ticket("bob", "win95"))
            self.assertEqual(self.ticket("bob", "irix"), (0, "p"), "one may sit down at it")
        self.assertEqual(self.ticket("carol", "irix"), (0, "p"), "bob keeps it awake now")

    def test_only_an_admin_sees_the_meters_and_moves_the_switches(self):
        for leaf, body in (("status", {}), ("history", {"hours": 6}), ("limits", {"turns": True})):
            for who, code in ((None, 401), ("alice", 401), ("viewer", 403), ("admin", 200)):
                self.assertEqual(self.call(f"/auth/capacity/{leaf}", body, who)[0], code, (leaf, who))
        for body in ({}, {"turns": 1}, {"guard": "on"}, {"waitLimit": 2}, {"waitLimit": True}, {"waitLimit": 40.5}):
            self.assertEqual(self.call("/auth/capacity/limits", body, "admin")[0], 400, body)
        self.assertEqual(self.call("/auth/capacity/history", {"hours": 7}, "admin")[0], 400)

    def test_the_switches_survive_a_restart_and_start_off(self):
        from auth.limits import Limits  # noqa: PLC0415

        self.switch(turns=True, guard=True, waitLimit=25)
        again = Limits(self.auth.store).status()
        self.assertEqual(again, {"turns": True, "guard": True, "waitLimit": 25})

        class Empty:
            def snapshot(self):
                return {}

        self.assertEqual(Limits(Empty()).status(), {"turns": False, "guard": False, "waitLimit": 30})

    def test_only_stations_on_display_and_only_sense(self):
        for station in ("hidden", "nosuch", "index", "../x", "walkin-os2warp-1"):
            self.assertEqual(self.call("/turn", {"station": station, "do": "here"}, "alice")[0], 404, station)
        for body in ({}, {"station": "win95"}, {"station": 1, "do": "here"}, {"station": "win95", "do": "x"}, []):
            self.assertIn(self.call("/turn", body, "alice")[0], (400, 411), body)

    def test_turns_are_saved_for_the_next_server(self):
        self.switch(turns=True)
        self.turn("alice")
        self.turn("bob")
        capacity = self.server.CAPACITY
        capacity._after_reading()
        self.assertEqual(capacity._state.stat().st_mode & 0o777, 0o600)
        capacity.turns._stations.clear()
        capacity._restore()
        self.assertEqual((self.turn("bob"), self.turn("alice")), ("waiting", "playing"))
        capacity._state.write_text('{"win95": {"players": 3}}')
        capacity._restore()  # a broken file is a fresh start, not a dead server

    def test_turns_wait_until_the_stations_are_ready(self):
        self.server.capacity.TURNS_READY = False
        self.assertEqual(self.call("/auth/capacity/limits", {"turns": True}, "admin")[0], 409)
        doc = self.switch(turns=False, guard=True)
        self.assertEqual((doc["turnsReady"], doc["turns"], doc["guard"]), (False, False, True))

    def test_visitors_are_counted_by_page_turn_and_input(self):
        def report():
            return self.call("/auth/capacity/visitors", {"hours": 24}, "admin")[1]

        before = report()["totals"]
        self.assertEqual(self.call("/visit", {"from": "youtube.com"}, "zoe")[0], 200)
        self.turn("zoe")
        self.assertEqual(self.call("/usage", {"stations": {"win95": {"clicks": 2, "keys": 5}}}, "zoe")[0], 200)
        self.call("/visit", {"as": "human"}, "admin")
        got = report()
        self.assertEqual(got["totals"]["visitors"], before["visitors"])  # this client sends no User-Agent
        self.assertGreaterEqual(got["leftOut"]["robot"], 1)
        self.assertEqual(got["leftOut"]["admin"], 1)
        self.assertEqual(self.call("/visit", {})[0], 200)
        self.assertIn("osg_visit=", self.cookie)
        self.assertEqual(self.call("/visit", [1], "zoe")[0], 400)
        self.assertEqual(self.call("/auth/capacity/visitors", {"hours": 7}, "admin")[0], 400)
        self.assertEqual(self.call("/auth/capacity/visitors", {"hours": 24}, "viewer")[0], 403)

    def page(self, path, method="GET"):
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_address[1], timeout=10)
        conn.request(method, path, headers={"Accept": "text/html"})
        resp = conn.getresponse()
        body = resp.read().decode()
        conn.close()
        return resp.status, body, resp.getheader("Link"), resp.getheader("Location")

    def links(self, do, link, name=None, who="admin"):
        return self.call("/auth/capacity/links", {"hours": 24, "do": do, "link": link, "name": name}, who)

    def test_the_front_page_has_other_addresses(self):
        front = self.page("/")
        self.assertEqual((front[0], front[2]), (200, f'<{ORIGIN}/>; rel="canonical"'))
        for path in ("/begin", "/Start/", "/hello", "/begin?at=win95", "/Go"):
            self.assertEqual(self.page(path), front, path)
        self.assertEqual(self.page("/begin", "HEAD")[0], 200)
        for path in ("/notalink", "/begin/more"):
            self.assertEqual(self.page(path)[0], 404, path)
        self.assertEqual(self.page("/admin/begin")[3], "/login?next=/admin/begin")
        self.assertEqual(self.call("/begin", {})[0], 401, "an address answers nothing but the page")

    def test_an_admin_adds_names_and_removes_addresses(self):
        for who, code in ((None, 401), ("viewer", 403)):
            self.assertEqual(self.links("add", "look", "Forum", who)[0], code)
        status, doc = self.links("add", "/Look/", " Forum  post ")
        self.assertEqual(status, 200, doc)
        self.assertEqual([w["name"] for w in doc["ways"] if w["link"] == "look"], ["Forum post"])
        self.assertEqual((doc["host"], self.page("/look")[0]), ("gallery.example.com", 200))
        self.assertEqual(self.links("name", "look", "Blog")[0], 200)
        for do, link, name, code in (
            ("add", "look", "x", 400),
            ("add", "visit", "x", 400),
            ("add", "grid", "x", 400),
            ("add", "os", "x", 400),
            ("add", "a/b", "x", 400),
            ("add", "x", "x", 400),
            ("add", "fine", " ", 400),
            ("add", "fine", "x" * 61, 400),
            ("name", "nosuch", "x", 400),
            ("remove", "nosuch", None, 400),
            ("other", "look", "x", 400),
            ("add", 3, "x", 400),
        ):
            self.assertEqual(self.links(do, link, name)[0], code, (do, link))
        from links import Links  # noqa: PLC0415

        self.assertEqual(Links(self.auth.store, self.server.gate).all()["look"], "Blog", "a restart keeps it")
        self.call("/visit", {"via": "look"}, "yan")
        self.assertEqual(self.links("remove", "look")[0], 400, "somebody has come by it")
        self.links("add", "typo", "x")
        self.assertEqual(self.links("remove", "typo")[0], 200)
        self.assertEqual(self.page("/typo")[0], 404)

    def move(self, station, to, who="admin"):
        return self.call("/auth/stations/access", {"station": station, "access": to}, who)

    def uses(self, station, who):
        """The answers to everything one can do with a machine."""
        asked = (
            (f"/signal/{station}.json", None),
            (f"/signal/{station}.json?watch=1", None),
            (f"/webrtc/{station}/offer", {"type": "offer", "sdp": "x"}),
            (f"/restore/{station}", {}),
            (f"/mfp/{station}/api/state", None),
        )
        return [self.call(path, body, who)[0] == 423 for path, body in asked]

    def closed_to(self, who):
        return self.call("/auth/state", who=who)[1]["closedMachines"]

    def test_a_machine_for_invited_visitors(self):
        self.assertEqual(self.uses("win95", "bob"), [False] * 5)
        self.assertEqual(self.move("win95", "invited")[0], 200)
        for who in ("bob", None):
            self.assertEqual(self.uses("win95", who), [True] * 5, who)
            self.assertEqual(self.closed_to(who), {"win11": "invited", "win95": "invited"})
        self.assertEqual(self.turn("bob"), "invited")
        self.assertEqual(self.call("/os/win95", who="bob")[0], 200, "the page is still there")
        for who in ("viewer", "admin"):
            self.assertEqual(self.uses("win95", who), [False] * 5, who)
            self.assertEqual(self.closed_to(who), {})
            self.assertEqual(self.turn(who), "free")
        self.assertEqual(self.uses("irix", "bob"), [False] * 5)

    def test_a_walk_in_is_not_invited(self):
        self.auth.store.add_user_with_id("w1", "w1", "walkin")
        self.tokens["walkin"] = self.auth.store.new_session("w1", "127.0.0.1", "test")
        self.assertIsNone(self.ticket("walkin", "win11"))
        self.assertEqual(self.ticket("walkin", "irix"), (0, "p"))

    def test_windows_11_starts_as_invited_and_can_be_moved(self):
        self.assertIsNone(self.ticket("bob", "win11"))
        self.assertEqual(self.ticket("viewer", "win11"), (0, "p"))
        self.move("win11", "everyone")
        self.assertEqual(self.ticket("bob", "win11"), (0, "p"))

    def test_a_machine_for_nobody(self):
        self.move("win95", "nobody")
        for who in ("bob", None, "viewer", "admin"):
            self.assertEqual(self.uses("win95", who), [True] * 5, who)
            self.assertEqual(self.closed_to(who)["win95"], "nobody")
            self.assertEqual(self.turn(who), "nobody")
        self.move("win95", "everyone")
        self.assertEqual(self.uses("win95", "bob"), [False] * 5)

    def test_only_an_admin_moves_a_machine_and_only_sense(self):
        for who, code in ((None, 401), ("bob", 401), ("viewer", 403)):
            self.assertEqual(self.move("win95", "nobody", who)[0], code)
            self.assertEqual(self.call("/auth/stations/status", {}, who)[0], code)
        for station, to, code in (
            ("nosuch", "nobody", 404),
            (1, "nobody", 404),
            ("win95", "x", 400),
            ("win95", 1, 400),
        ):
            self.assertEqual(self.move(station, to)[0], code, (station, to))
        rows = self.call("/auth/stations/status", {}, "admin")[1]["stations"]
        self.assertEqual({r["id"]: r["access"] for r in rows if r["access"] != "everyone"}, {"win11": "invited"})

    def test_what_a_move_asks_of_the_machine(self):
        asked, real = [], self.server.STATIONS._apply
        self.server.STATIONS._apply = lambda *a: asked.append(a) or True
        try:
            for to in ("invited", "nobody", "invited", "everyone", "nobody", "everyone"):
                self.move("irix", to)
            self.server.STATIONS.reapply()
        finally:
            self.server.STATIONS._apply = real
        self.assertEqual([a[2] for a in asked], ["restart", "stop", "start", "", "stop", "start", ""])
        self.assertEqual(asked[-1], ("win11", "invited", ""), "a restarted gallery ends nobody's session")


if __name__ == "__main__":
    unittest.main()
