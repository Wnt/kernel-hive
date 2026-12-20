"""Print activity: the tap watcher's address map and job tracker
(scripts/retronet/hpm477_print_activity.py) and the gated route that serves its
events (scripts/serve/print_activity_route.py)."""

from __future__ import annotations

import http.client
import json
import socket
import struct
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "serve"))
sys.path.insert(0, str(ROOT / "scripts" / "retronet"))

import hpm477_print_activity as watch  # noqa: E402
import mfp_route  # noqa: E402
import print_activity_route as route  # noqa: E402

PRINTER = "10.99.0.50"
SYN, ACK, FIN, RST, PSH = 0x02, 0x10, 0x01, 0x04, 0x08


def frame(src, sport, dst, dport, flags, payload=b""):
    tcp = struct.pack("!HHIIBBHHH", sport, dport, 1, 1, 5 << 4, flags, 1024, 0, 0) + payload
    ip = struct.pack(
        "!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp), 0, 0, 64, 6, 0, socket.inet_aton(src), socket.inet_aton(dst)
    )
    return b"\x02" * 6 + b"\x04" * 6 + b"\x08\x00" + ip + tcp


def ipp(op):
    body = b"\x02\x00" + struct.pack("!H", op) + b"\x00\x00\x00\x01\x01\x47\x00\x12attributes-charset\x00\x05utf-8"
    return b"POST /ipp/print HTTP/1.1\r\nHost: 10.99.0.50:631\r\nContent-Type: application/ipp\r\n\r\n" + body


class Registry(unittest.TestCase):
    def test_real_registry_maps_every_print_client(self):
        by_ip, addr, tap = watch.load_registry(ROOT / "registry" / "stations")
        self.assertEqual((addr, tap), (PRINTER, "hpm477rn0"))
        self.assertEqual(by_ip["10.99.0.35"], "freebsd411")
        self.assertEqual(by_ip["10.99.0.14"], "solaris")
        self.assertNotIn(PRINTER, by_ip)  # the printer does not print to itself

    def test_rows_without_an_address_or_with_junk_are_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.json").write_text(
                json.dumps({"id": "a", "retronet": {"address": "10.99.0.9", "planes": ["print"]}})
            )
            (p / "b.json").write_text(json.dumps({"id": "b", "retronet": {"planes": ["web"]}}))
            (p / "c.json").write_text("{not json")
            (p / "d.json").write_text(json.dumps({"id": "d"}))
            by_ip, addr, tap = watch.load_registry(p)
        self.assertEqual(by_ip, {"10.99.0.9": "a"})
        self.assertIsNone(addr)
        self.assertIsNone(tap)


class Frames(unittest.TestCase):
    def test_parse(self):
        seg = watch.parse_frame(frame("10.99.0.35", 1022, PRINTER, 515, PSH | ACK, b"\x02raw\n"))
        self.assertEqual(seg, ("10.99.0.35", 1022, PRINTER, 515, PSH | ACK, 5, b"\x02raw\n"))
        self.assertIsNone(watch.parse_frame(b"\x00" * 20))
        self.assertIsNone(watch.parse_frame(b"\x00" * 12 + b"\x86\xdd" + b"\x00" * 60))  # IPv6

    def test_bpf_carries_the_printer_address(self):
        prog = watch.bpf_program("10.99.0.51")
        self.assertEqual(len(prog), 21)
        self.assertEqual([i[3] for i in prog if i[3] == 0x0A630033], [0x0A630033] * 2)

    def test_qualifies(self):
        self.assertTrue(watch.qualifies("raw", b"%!PS"))
        self.assertIsNone(watch.qualifies("raw", b""))
        self.assertTrue(watch.qualifies("lpd", b"\x02raw\n"))
        self.assertFalse(watch.qualifies("lpd", b"\x04raw\n"))  # lpq
        self.assertTrue(watch.qualifies("ipp", ipp(0x0002)))  # Print-Job
        self.assertTrue(watch.qualifies("ipp", ipp(0x0006)))  # Send-Document
        self.assertFalse(watch.qualifies("ipp", ipp(0x000B)))  # Get-Printer-Attributes
        self.assertIsNone(watch.qualifies("ipp", b"POST /ipp HTTP/1.1\r\n"))


class Tracker(unittest.TestCase):
    def setUp(self):
        self.now = [1000.0]
        self.t = watch.Tracker(
            PRINTER, {"10.99.0.35": "freebsd411", "10.99.0.14": "solaris"}, clock=lambda: self.now[0]
        )

    def feed(self, *args):
        return self.t.segment(*watch.parse_frame(frame(*args)))

    def test_raw_job_starts_at_first_byte_and_ends_on_both_fins(self):
        self.assertEqual(self.feed("10.99.0.14", 40000, PRINTER, 9100, SYN), [])
        self.now[0] += 0.5
        (ev,) = self.feed("10.99.0.14", 40000, PRINTER, 9100, PSH | ACK, b"%!PS-Adobe-3.0\n")
        self.assertEqual(
            (ev["phase"], ev["station"], ev["proto"], ev["started_at"]), ("started", "solaris", "raw", 1000000)
        )
        self.assertEqual(self.feed("10.99.0.14", 40000, PRINTER, 9100, FIN | ACK), [])
        self.now[0] += 2
        (done,) = self.feed(PRINTER, 9100, "10.99.0.14", 40000, FIN | ACK)
        self.assertEqual((done["phase"], done["job"], done["bytes"], done["how"]), ("done", ev["job"], 15, "closed"))
        self.assertGreater(done["seq"], ev["seq"])
        self.assertEqual(self.t.flows, {})

    def test_lpq_is_not_a_job(self):
        self.feed("10.99.0.35", 1021, PRINTER, 515, SYN)
        self.assertEqual(self.feed("10.99.0.35", 1021, PRINTER, 515, PSH | ACK, b"\x04raw\n"), [])
        self.assertEqual(self.feed(PRINTER, 515, "10.99.0.35", 1021, RST), [])
        self.assertEqual(self.t.events, [])

    def test_unknown_source_is_ignored(self):
        self.assertEqual(self.feed("10.99.0.1", 5000, PRINTER, 9100, PSH | ACK, b"x"), [])
        self.assertEqual(self.t.flows, {})

    def test_reset_and_idle_close_a_job(self):
        self.feed("10.99.0.35", 1022, PRINTER, 515, PSH | ACK, b"\x02raw\n")
        (done,) = self.feed(PRINTER, 515, "10.99.0.35", 1022, RST)
        self.assertEqual(done["how"], "reset")
        self.feed("10.99.0.35", 1023, PRINTER, 515, PSH | ACK, b"\x02raw\n")
        self.now[0] += watch.IDLE_S + 1
        (idle,) = self.t.sweep()
        self.assertEqual((idle["phase"], idle["how"]), ("done", "idle"))

    def test_events_are_bounded(self):
        for port in range(1, watch.MAX_EVENTS + 50):
            self.feed("10.99.0.14", port, PRINTER, 9100, PSH | ACK, b"x")
            self.feed("10.99.0.14", port, PRINTER, 9100, RST)
        self.assertLessEqual(len(self.t.events), watch.MAX_EVENTS)
        self.assertLessEqual(len(self.t.flows), watch.MAX_FLOWS)


# ---- the route -----------------------------------------------------------------
class Users:
    by_token = {"tv": {"role": "viewer"}, "ta": {"role": "admin"}, "tw": {"role": "walkin"}, "tn": {"role": "anon"}}

    def user_for_token(self, tok):
        return self.by_token.get(tok)


def make_shim(events_path, buckets, public):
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
                self, Users(), lambda h: (h.headers.get("Cookie") or "").replace("s=", ""), qs, events_path, buckets
            )

    Shim.public = public
    return Shim


class Route(unittest.TestCase):
    public = True

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.events = Path(d.name) / "events.json"
        self.events.write_text(
            json.dumps(
                {
                    "printer": "hpm477",
                    "seq": 30,
                    "events": [
                        {"seq": 10, "phase": "started", "job": "j1", "station": "solaris", "proto": "raw"},
                        {"seq": 20, "phase": "started", "job": "j2", "station": "freebsd411", "proto": "lpd"},
                        {"seq": 30, "phase": "done", "job": "j1", "station": "solaris", "proto": "raw"},
                    ],
                }
            )  # fmt: skip
        )
        self.t = [0.0]
        self.buckets = mfp_route.Buckets(clock=lambda: self.t[0])
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), make_shim(self.events, self.buckets, self.public))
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
            code, body = self.get("station=solaris&since=0", tok)
            self.assertEqual(code, 200)
            self.assertEqual([e["seq"] for e in body["events"]], [10, 30])
            self.assertEqual(body["seq"], 30)

    def test_since_filters_and_no_since_answers_only_the_cursor(self):
        self.assertEqual(self.get("station=solaris&since=10")[1]["events"][0]["seq"], 30)
        self.assertEqual(self.get("station=solaris&since=30")[1]["events"], [])
        code, body = self.get("station=solaris")
        self.assertEqual((code, body["seq"], body["events"]), (200, 30, []))

    def test_deny(self):
        self.assertEqual(self.get("station=solaris&since=0", tok=None)[0], 401)
        self.assertEqual(self.get("station=solaris&since=0", tok="bogus")[0], 401)
        self.assertEqual(self.get("station=solaris&since=0", tok="tw")[0], 403)
        self.assertEqual(self.get("station=solaris&since=0", tok="tn")[0], 403)

    def test_bad_parameters(self):
        self.assertEqual(self.get("since=0")[0], 400)
        self.assertEqual(self.get("station=../x&since=0")[0], 400)
        self.assertEqual(self.get("station=solaris&since=-1")[0], 400)
        self.assertEqual(self.get("station=solaris&since=1e9")[0], 400)

    def test_rate_limited_per_caller(self):
        burst = int(route.LIMIT[1])
        codes = [self.get("station=solaris")[0] for _ in range(burst + 1)]
        self.assertEqual(codes[:burst], [200] * burst)
        self.assertEqual(codes[-1], 429)
        self.assertEqual(self.get("station=solaris", tok="ta")[0], 200)  # someone else's bucket

    def test_no_watcher_reads_as_offline(self):
        self.events.unlink()
        code, body = self.get("station=solaris&since=0")
        self.assertEqual((code, body.get("offline"), body["events"]), (200, True, []))

    def test_cache_follows_the_file(self):
        self.get("station=solaris&since=0")
        doc = json.loads(self.events.read_text())
        doc["events"].append({"seq": 40, "phase": "started", "job": "j3", "station": "solaris", "proto": "raw"})
        doc["seq"] = 40
        self.events.write_text(json.dumps(doc) + " ")  # a different size, so a different cache key
        self.assertEqual(self.get("station=solaris&since=30")[1]["events"][0]["job"], "j3")


class RouteLan(Route):
    """The LAN listener has no sessions: open like the rest of the LAN (mfp_route._who)."""

    public = False

    def test_deny(self):
        self.assertEqual(self.get("station=solaris&since=0", tok=None)[0], 200)

    def test_rate_limited_per_caller(self):  # one LAN caller = one address
        codes = [self.get("station=solaris", tok=None)[0] for _ in range(int(route.LIMIT[1]) + 1)]
        self.assertEqual(codes[-1], 429)


if __name__ == "__main__":
    unittest.main()
