"""/mfp/<station>/... (scripts/serve/mfp_route.py): the allowlist, the gate, the validators.

Real HTTP on both sides: a fake unit front end on a loopback port records what
reaches it, and a shim handler (the three methods the real server's handler
offers this module) fronts mfp_route.dispatch. What is proven here is that the
upstream sees ONLY validated, re-serialised bodies on allowlisted paths.
"""

from __future__ import annotations

import http.client
import json
import socket
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "serve"))

import mfp_route  # noqa: E402
import print_senders  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\nfake"
JPG = b"\xff\xd8\xff\xe0fake"


class FakeUnit(BaseHTTPRequestHandler):
    seen: list = []

    def log_message(self, *a):
        pass

    def _out(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Upstream-Secret", "leak")
        self.end_headers()
        self.wfile.write(body)

    events: list = []

    def do_GET(self):
        self.seen.append(("GET", self.path, None))
        if self.path.startswith("/api/events?"):
            return self._out(200, json.dumps(self.events).encode())
        if self.path == "/api/jobs":
            jobs = {"jobs": [{"id": 1, "sender": "10.99.0.35", "name": "<b>x</b>"}]}
            return self._out(200, json.dumps(jobs).encode())
        if self.path == "/api/pages":
            return self._out(200, json.dumps({"tray": [{"serial": 1, "sender": "10.99.0.14"}, {"serial": 2}]}).encode())
        if self.path.endswith(".png"):
            return self._out(200, PNG, "image/png")
        if self.path.endswith(".jpg"):
            return self._out(200, JPG, "image/jpeg")
        self._out(200, b'{"power": "on"}')

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.seen.append(("POST", self.path, raw))
        if self.path == "/api/take":
            return self._out(200, b'{"taken": [{"serial": 1, "sender": "10.99.0.14"}]}')
        self._out(200, b'{"ok": true}')


class Users:
    def __init__(self):
        self.by_token = {
            "tv": {"id": "v", "role": "viewer"},
            "ta": {"id": "a", "role": "admin"},
            "tw": {"id": "w", "role": "walkin"},
        }

    def user_for_token(self, tok):
        return self.by_token.get(tok)


def make_shim(port_holder, tiles, buckets, public=True):
    class Shim(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype, cache=True, extra=None):
            body = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def read_json_body(self, cap):
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0:
                return None, (411, "Content-Length required")
            if n > cap:
                return None, (413, "too big")
            try:
                return json.loads(self.rfile.read(n)), None
            except ValueError:
                return None, (400, "invalid JSON")

        def _go(self, method):
            self.close_connection = True
            mfp_route.dispatch(
                self,
                self.path.split("?")[0],
                method,
                Users(),
                lambda h: (h.headers.get("Cookie") or "").replace("s=", ""),
                lambda: tiles,
                buckets,
            )

        do_GET = lambda self: self._go("GET")  # noqa: E731
        do_POST = lambda self: self._go("POST")  # noqa: E731

    Shim.public = public
    return Shim


class Base(unittest.TestCase):
    public = True

    @classmethod
    def setUpClass(cls):
        cls.unit = ThreadingHTTPServer(("127.0.0.1", 0), FakeUnit)
        threading.Thread(target=cls.unit.serve_forever, daemon=True).start()
        cls.unit_port = cls.unit.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.unit.shutdown()
        cls.unit.server_close()

    def setUp(self):
        FakeUnit.seen = []
        self.t = [0.0]
        self.buckets = mfp_route.Buckets(clock=lambda: self.t[0])
        tiles = {"hpm477": {"udpPort": 1, "mfpPort": self.unit_port}, "noprinter": {"udpPort": 2}}
        self.front = ThreadingHTTPServer(("127.0.0.1", 0), make_shim(None, tiles, self.buckets, self.public))
        threading.Thread(target=self.front.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.front.server_close)
        self.addCleanup(self.front.shutdown)

    def call(self, method, path, body=None, tok="tv", raw=None):
        c = http.client.HTTPConnection("127.0.0.1", self.front.server_address[1], timeout=10)
        h = {"Cookie": f"s={tok}"} if tok else {}
        data = raw if raw is not None else (json.dumps(body) if body is not None else None)
        c.request(method, path, body=data, headers=h)
        r = c.getresponse()
        out = (r.status, r.read(), dict(r.getheaders()))
        c.close()
        return out


class VisitorAllowlist(Base):
    def test_get_endpoints_forward_with_fixed_headers(self):
        for path, ctype in (
            ("api/state", "application/json"),
            ("api/pages", "application/json"),
            ("api/screen.png", "image/png"),
            ("pages/p000001-cmyk.png", "image/png"),
        ):
            code, _, hdr = self.call("GET", f"/mfp/hpm477/{path}")
            self.assertEqual(code, 200, path)
            self.assertEqual(hdr["Content-Type"], ctype)
            self.assertNotIn("X-Upstream-Secret", hdr)
        self.assertEqual([s[1] for s in FakeUnit.seen][-1], "/pages/p000001-cmyk.png")

    def test_query_string_is_not_forwarded(self):
        self.call("GET", "/mfp/hpm477/api/state?since=1&x=../..")
        self.assertEqual(FakeUnit.seen[-1][1], "/api/state")

    def test_valid_posts_forward_a_reserialised_body(self):
        ok = [
            ("api/touch", {"x": 10, "y": 20}),
            ("api/touch", {"x": 0, "y": 0, "x2": 479, "y2": 271}),
            ("api/key", {"key": "home"}),
            ("api/door", {"name": "front", "open": True}),
            ("api/tray", {"tray": 2, "out": False}),
            ("api/paper", {"tray": 1, "level": 100}),
            ("api/remove", {"what": "all"}),
            ("api/phone", {"cord": True}),
            ("api/take", {}),
            ("api/feeder", {"sheets": 3}),
        ]
        for path, body in ok:
            self.t[0] += 10  # a fresh bucket each, this test is not about rates
            code, _, _ = self.call("POST", f"/mfp/hpm477/{path}", body)
            self.assertEqual(code, 200, (path, body))
            self.assertEqual(FakeUnit.seen[-1][1], "/" + path)
            self.assertEqual(json.loads(FakeUnit.seen[-1][2]), body)

    def test_unrouted_paths_are_404_for_everyone(self):
        for tok in ("tv", "ta"):
            for m, p in (
                ("POST", "api/shutdown"),
                ("POST", "api/events"),
                ("POST", "api/jobs"),
                ("POST", "api/pace"),
                ("GET", "device/"),
                ("GET", ""),
                ("GET", "api/state/extra"),
                ("POST", "api/state"),
                ("GET", "api/touch"),
            ):
                code, _, _ = self.call(m, f"/mfp/hpm477/{p}", {} if m == "POST" else None, tok=tok)
                self.assertEqual(code, 404, (tok, m, p))
        self.assertEqual(FakeUnit.seen, [])

    def test_every_printer_feature_is_open_to_viewer_and_admin(self):
        posts = {
            "api/power": {"on": True},
            "api/jam": {"kind": "output"},
            "api/supplies": {"profile": "toner-low"},
            "api/snmp": {"s": 5},
            "api/scan": {"dest": "copy"},
            "api/glass": {"original": "letter"},
            "api/phone": {"ring": 2, "cng": True},
        }
        for tok in ("tv", "ta"):
            for path, body in posts.items():
                self.t[0] += 10
                self.assertEqual(self.call("POST", f"/mfp/hpm477/{path}", body, tok=tok)[0], 200, (tok, path))
            self.t[0] += 10
            self.assertEqual(self.call("POST", "/mfp/hpm477/api/print", raw=b"%!PS\n", tok=tok)[0], 200)
            self.assertEqual(self.call("GET", "/mfp/hpm477/api/line", tok=tok)[0], 200)
            for path in ("api/originals", "api/scans", "originals/chart.png", "scans/scan-0001-1.jpg"):
                self.assertEqual(self.call("GET", f"/mfp/hpm477/{path}", tok=tok)[0], 200, (tok, path))


class Gate(Base):
    def test_no_session_and_wrong_roles(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/state", tok=None)[0], 401)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/state", tok="nope")[0], 401)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/state", tok="tw")[0], 403)
        self.assertEqual(FakeUnit.seen, [])

    def test_bad_station(self):
        for st in ("nosuch", "noprinter", "HPM477", "..", "hpm477%00"):
            self.assertEqual(self.call("GET", f"/mfp/{st}/api/state")[0], 404, st)
        self.assertEqual(self.call("GET", "/mfp/hpm477")[0], 404)
        self.assertEqual(FakeUnit.seen, [])

    def test_default_port_backs_a_row_without_the_field(self):
        tiles = {"hpm477": {"udpPort": 1}}
        self.assertEqual(mfp_route._port_for("hpm477", tiles), 31477)
        self.assertIsNone(mfp_route._port_for("hpm477", {}))
        self.assertIsNone(mfp_route._port_for("other", {"other": {"mfpPort": 80}}))

    def test_dead_upstream_is_502(self):
        c = mfp_route._fetch
        try:
            mfp_route._fetch = lambda *a, **k: (_ for _ in ()).throw(ConnectionRefusedError())
            self.assertEqual(self.call("GET", "/mfp/hpm477/api/state")[0], 502)
        finally:
            mfp_route._fetch = c


class PageNames(Base):
    def test_traversal_and_odd_names_are_refused(self):
        for name in (
            "..%2f..%2fetc%2fpasswd",
            "../x.png",
            "%2e%2e/x.png",
            "a/b.png",
            ".hidden.png",
            "x.png.txt",
            "x.jpg",
            "x..png/..",
            "a" * 200 + ".png",
            "",
        ):
            # the real server unquotes before routing; the shim does not, so decode here
            from urllib.parse import unquote

            code, _, _ = self.call("GET", "/mfp/hpm477/pages/" + unquote(name))
            self.assertEqual(code, 404, name)
        self.assertEqual(FakeUnit.seen, [])


class Bodies(Base):
    def post(self, path, body, **kw):
        return self.call("POST", f"/mfp/hpm477/{path}", body, **kw)[0]

    def test_invalid_bodies_are_400_and_never_forwarded(self):
        bad = [
            ("api/touch", {"x": 480, "y": 0}),
            ("api/touch", {"x": 0, "y": 272}),
            ("api/touch", {"x": -1, "y": 0}),
            ("api/touch", {"x": "1", "y": 0}),
            ("api/touch", {"x": True, "y": 0}),
            ("api/touch", {"x": 1.5, "y": 0}),
            ("api/touch", {"x": 1}),
            ("api/touch", {"x": 1, "y": 1, "x2": 5}),
            ("api/touch", {"x": 1, "y": 1, "extra": 1}),
            ("api/touch", [1, 2]),
            ("api/key", {"key": "power"}),
            ("api/key", {"key": ["home"]}),
            ("api/door", {"name": "roof", "open": True}),
            ("api/door", {"name": "front", "open": "yes"}),
            ("api/tray", {"tray": 1, "out": True}),
            ("api/paper", {"tray": 3, "level": 5}),
            ("api/paper", {"tray": 1, "level": 101}),
            ("api/remove", {"what": "; rm -rf"}),
            ("api/feeder", {"sheets": 51}),
            ("api/feeder", {"sheets": -1}),
            ("api/phone", {}),
            ("api/phone", {"cord": 1}),
            ("api/take", {"all": True}),
        ]
        for path, body in bad:
            self.t[0] += 10
            self.assertEqual(self.post(path, body), 400, (path, body))
        self.assertEqual(FakeUnit.seen, [])

    def test_feature_bodies_validated_too(self):
        bad = [
            ("api/power", {"on": "1"}),
            ("api/jam", {"kind": "nonsense"}),
            ("api/jam", {"kind": "pickup", "point": "after-fuser"}),
            ("api/supplies", {"profile": "free"}),
            ("api/snmp", {"s": 9999}),
            ("api/scan", {"dest": "usb"}),
            ("api/scan", {"dest": "folder"}),
            ("api/scan", {"dest": "email"}),
            ("api/scan", {}),
            ("api/phone", {"ring": 21}),
            ("api/phone", {"cng": "yes"}),
        ]
        for path, body in bad:
            self.t[0] += 10
            self.assertEqual(self.post(path, body), 400, (path, body))
        for path, body in (
            ("api/jam", {"kind": "fuser", "page": 2, "point": "after-fuser"}),
            ("api/power", {"on": True}),
            ("api/snmp", {"s": 0}),
            ("api/scan", {"dest": "copy"}),
            ("api/supplies", {"profile": "toner-low"}),
        ):
            self.t[0] += 10
            self.assertEqual(self.post(path, body), 200, (path, body))

    def test_not_json_missing_or_oversized(self):
        c = lambda raw: self.call("POST", "/mfp/hpm477/api/touch", raw=raw)[0]  # noqa: E731
        self.assertEqual(c("{not json"), 400)
        self.t[0] += 10
        self.assertEqual(c(None), 411)
        self.t[0] += 10
        self.assertEqual(c(json.dumps({"x": 1, "y": 1, "pad": "a" * 2000})), 413)
        self.assertEqual(FakeUnit.seen, [])

    def test_print_forwards_raw_within_cap(self):
        code, _, _ = self.call("POST", "/mfp/hpm477/api/print", raw=b"\x1b%-12345X data")
        self.assertEqual(code, 200)
        self.assertEqual(FakeUnit.seen[-1][2], b"\x1b%-12345X data")
        self.t[0] += 10
        big = b"x" * (mfp_route.PRINT_CAP + 1)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/print", raw=big)[0], 413)


class RetronetPrint(Base):
    """A station with `printAddr` is printed to over TCP, not through the front end."""

    def setUp(self):
        super().setUp()
        self.got = []
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        self.addCleanup(srv.close)

        def serve():
            while True:
                try:
                    c, _ = srv.accept()
                except OSError:
                    return
                data = b""
                while chunk := c.recv(65536):
                    data += chunk  # returns once the sender half-closes
                self.got.append(data)
                c.close()

        threading.Thread(target=serve, daemon=True).start()
        old = mfp_route.PRINT_PORT
        mfp_route.PRINT_PORT = srv.getsockname()[1]
        self.addCleanup(setattr, mfp_route, "PRINT_PORT", old)
        self.front.shutdown()
        self.front.server_close()
        tiles = {"hpm477": {"udpPort": 1, "mfpPort": self.unit_port, "printAddr": "127.0.0.1"}}
        self.front = ThreadingHTTPServer(("127.0.0.1", 0), make_shim(None, tiles, self.buckets, self.public))
        threading.Thread(target=self.front.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.front.server_close)
        self.addCleanup(self.front.shutdown)

    def test_job_goes_to_port_9100_and_is_accepted(self):
        code, body, _ = self.call("POST", "/mfp/hpm477/api/print", raw=b"%!PS\nshowpage\n")
        self.assertEqual(code, 202)
        self.assertEqual(json.loads(body), {"accepted": 14})
        for _ in range(100):
            if self.got:
                break
            time.sleep(0.02)
        self.assertEqual(self.got, [b"%!PS\nshowpage\n"])
        self.assertEqual(FakeUnit.seen, [])  # never through the front end

    def test_cap_and_rate_limit_still_apply(self):
        big = b"x" * (mfp_route.PRINT_CAP + 1)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/print", raw=big)[0], 413)
        codes = [self.call("POST", "/mfp/hpm477/api/print", raw=b"%!PS\n")[0] for _ in range(6)]
        self.assertIn(429, codes)

    def test_dead_print_port_is_502(self):
        mfp_route.PRINT_PORT = 1
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/print", raw=b"%!PS\n")[0], 502)

    def test_a_bad_address_in_the_row_falls_back_to_the_front_end(self):
        self.assertIsNone(mfp_route._print_addr("hpm477", {"hpm477": {"printAddr": "evil;host"}}))
        self.assertIsNone(mfp_route._print_addr("hpm477", {"hpm477": {}}))


class RateLimit(Base):
    def test_touch_burst_then_429_then_refill(self):
        codes = [self.call("POST", "/mfp/hpm477/api/touch", {"x": 1, "y": 1})[0] for _ in range(25)]
        self.assertEqual(codes[:20], [200] * 20)
        self.assertEqual(set(codes[20:]), {429})
        self.t[0] += 0.5  # 10/s -> 5 tokens
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/touch", {"x": 1, "y": 1})[0], 200)

    def test_classes_and_sessions_are_independent_and_hw_is_tighter(self):
        hw = [self.call("POST", "/mfp/hpm477/api/take", {})[0] for _ in range(12)]
        self.assertEqual(hw.count(200), 8)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/touch", {"x": 1, "y": 1})[0], 200)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/state")[0], 200)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/take", {}, tok="ta")[0], 200)

    def test_429_says_when_to_retry(self):
        for _ in range(9):
            r = self.call("POST", "/mfp/hpm477/api/take", {})
        self.assertEqual(r[0], 429)
        self.assertEqual(r[2]["Retry-After"], "1")


class LanListener(Base):
    public = False

    def test_every_routed_endpoint_is_open_like_the_lan(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/state", tok=None)[0], 200)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/power", {"on": True}, tok=None)[0], 200)
        self.assertEqual(self.call("POST", "/mfp/hpm477/api/pace", {"pace": 1}, tok=None)[0], 404)


class Scanner(Base):
    """E4 (delivery station-5): the library, the glass, the feeder's documents, scans to the browser, copy."""

    def post(self, path, body, **kw):
        self.t[0] += 10
        return self.call("POST", f"/mfp/hpm477/{path}", body, **kw)[0]

    def test_scanner_files_by_strict_name_with_their_content_type(self):
        for path, ctype, up in (
            ("api/originals", "application/json", "/api/originals"),
            ("api/scans", "application/json", "/api/scans"),
            ("originals/photo.png", "image/png", "/originals/photo.png"),
            ("scans/scan-0003-1.jpg", "image/jpeg", "/scans/scan-0003-1.jpg"),
            ("scans/scan-12345678-120.jpg", "image/jpeg", "/scans/scan-12345678-120.jpg"),
        ):
            code, _, hdr = self.call("GET", f"/mfp/hpm477/{path}")
            self.assertEqual((code, hdr["Content-Type"]), (200, ctype), path)
            self.assertEqual(FakeUnit.seen[-1][1], up)
            self.assertNotIn("X-Upstream-Secret", hdr)

    def test_odd_scanner_names_are_404_and_never_forwarded(self):
        for path in (
            "originals/secret.png",
            "originals/chart.ppm",
            "originals/chart.png.png",
            "originals/../pages/x.png",
            "originals/",
            "originals/Chart.png",
            "scans/index.json",
            "scans/scan-1-1.jpg",
            "scans/scan-0001-1.jpeg",
            "scans/prove-x/prove-1.jpg",
            "scans/../scans/scan-0001-1.jpg",
            "scans/scan-0001-1.jpg/x",
            "scans/scan-0001-1.png",
            "pages/scan-0001-1.jpg",
            "api/originals/x",
        ):
            self.assertEqual(self.call("GET", f"/mfp/hpm477/{path}")[0], 404, path)
        self.assertEqual(FakeUnit.seen, [])

    def test_glass_and_feeder_documents_forward_reserialised(self):
        ok = [
            ("api/glass", {"original": "letter"}, {"original": "letter"}),
            ("api/glass", {"original": None}, {"original": None}),
            ("api/feeder", {"documents": ["chart", "table", "photo"]}, None),
            (
                "api/feeder",
                {
                    "documents": [
                        {"front": "letter", "back": "drawing"},
                        {"front": "target"},
                        {"front": "chart", "back": None},
                    ]
                },
                {"documents": [{"front": "letter", "back": "drawing"}, {"front": "target"}, {"front": "chart"}]},
            ),
            ("api/feeder", {"documents": ["target"] * 50}, None),
            ("api/feeder", {"sheets": 0}, None),
        ]
        for path, body, want in ok:
            self.assertEqual(self.post(path, body), 200, (path, body))
            self.assertEqual(FakeUnit.seen[-1][1], "/" + path)
            self.assertEqual(json.loads(FakeUnit.seen[-1][2]), want or body)

    def test_scan_bodies(self):
        ok = [
            ({"dest": "copy"}, {"dest": "copy"}),
            (
                {"dest": "browser"},
                {"dest": "browser", "source": "glass", "color": "color", "res": 75, "duplex": False},
            ),
            (
                {"dest": "browser", "source": "feeder", "color": "grey", "res": 300, "duplex": True},
                {"dest": "browser", "source": "feeder", "color": "grey", "res": 300, "duplex": True},
            ),
            (
                {"dest": "browser", "source": "glass", "color": "color", "res": 200, "duplex": False},
                {"dest": "browser", "source": "glass", "color": "color", "res": 200, "duplex": False},
            ),
        ]
        for body, want in ok:
            self.assertEqual(self.post("api/scan", body), 200, body)
            self.assertEqual(json.loads(FakeUnit.seen[-1][2]), want)

    def test_bad_scanner_bodies_are_400_and_never_forwarded(self):
        bad = [
            ("api/glass", {}),
            ("api/glass", {"original": "passwd"}),
            ("api/glass", {"original": "../letter"}),
            ("api/glass", {"original": ""}),
            ("api/glass", {"original": ["letter"]}),
            ("api/glass", {"original": "letter", "path": "/etc/passwd"}),
            ("api/feeder", {"documents": []}),
            ("api/feeder", {"documents": ["chart"] * 51}),
            ("api/feeder", {"documents": "chart"}),
            ("api/feeder", {"documents": ["nope"]}),
            ("api/feeder", {"documents": [{"back": "chart"}]}),
            ("api/feeder", {"documents": [{"front": "chart", "back": "nope"}]}),
            ("api/feeder", {"documents": [{"front": "chart", "side": "x"}]}),
            ("api/feeder", {"documents": [1]}),
            ("api/feeder", {"documents": ["chart"], "sheets": 1}),
            ("api/scan", {"dest": "copy", "res": 75}),
            ("api/scan", {"dest": "browser", "res": 150}),
            ("api/scan", {"dest": "browser", "res": "75"}),
            ("api/scan", {"dest": "browser", "res": True}),
            ("api/scan", {"dest": "browser", "source": "usb"}),
            ("api/scan", {"dest": "browser", "color": "sepia"}),
            ("api/scan", {"dest": "browser", "duplex": "yes"}),
            ("api/scan", {"dest": "browser", "source": "glass", "duplex": True}),
            ("api/scan", {"dest": "browser", "to": "me@example.com"}),
        ]
        for path, body in bad:
            self.assertEqual(self.post(path, body), 400, (path, body))
        self.assertEqual(FakeUnit.seen, [])

    def test_a_full_feeder_fits_the_body_cap_and_more_is_413(self):
        full = {"documents": [{"front": "drawing", "back": "drawing"}] * 50}
        self.assertLess(mfp_route.JSON_CAP, len(json.dumps(full)))
        self.assertEqual(self.post("api/feeder", full), 200)
        self.assertEqual(self.post("api/glass", {"original": "chart", "pad": "a" * 2000}), 413)

    def test_scan_is_rate_limited_tightly(self):
        codes = [self.call("POST", "/mfp/hpm477/api/scan", {"dest": "copy"})[0] for _ in range(5)]
        self.assertEqual(codes, [200, 200, 200, 429, 429])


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
        self.assertEqual(FakeUnit.seen[-1][1], f"/api/events?since=0&wait={mfp_route.EVENTS_WAIT_MAX}")

    def test_bad_parameters_are_400_and_never_forwarded(self):
        for q in ("since=-1", "since=1.5", "wait=x", "since=", "wait=1e3", "since=1&evil=1", "since=1%0a",
                  "since=" + "9" * 13):  # fmt: skip
            n = len(FakeUnit.seen)
            self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?" + q)[0], 400, q)
            self.assertEqual(len(FakeUnit.seen), n, q)

    def test_the_answer_is_cut_to_the_newest(self):
        FakeUnit.events = [{"seq": i, "run": 0, "event": {}} for i in range(mfp_route.EVENTS_MAX + 50)]
        out = json.loads(self.call("GET", "/mfp/hpm477/api/events?since=0")[1])
        self.assertEqual((len(out), out[0]["seq"]), (mfp_route.EVENTS_MAX, 50))

    def test_not_a_list_is_502(self):
        FakeUnit.events = {"seq": 1}
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0")[0], 502)

    def test_past_the_waiter_bound_the_wait_is_dropped(self):
        w = mfp_route.Waiters()
        for _ in range(mfp_route.EVENTS_WAITERS_PER_CALLER):
            self.assertTrue(w.enter("me"))
        self.assertFalse(w.enter("me"))  # this caller's bound
        self.assertTrue(w.enter("you"))
        w.leave("me")
        self.assertTrue(w.enter("me"))
        for i in range(mfp_route.EVENTS_WAITERS):
            w.enter(f"c{i}")
        self.assertFalse(w.enter("new"))  # the bound for everyone
        self.assertEqual(w.count(), mfp_route.EVENTS_WAITERS)
        saved, mfp_route.WAITERS = mfp_route.WAITERS, w
        self.addCleanup(setattr, mfp_route, "WAITERS", saved)
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0&wait=20")[0], 200)
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=0&wait=0")
        self.assertEqual(w.count(), mfp_route.EVENTS_WAITERS)  # nothing leaked

    def test_a_waiter_is_released_after_its_answer(self):
        self.call("GET", "/mfp/hpm477/api/events?since=0&wait=3")
        self.assertEqual(FakeUnit.seen[-1][1], "/api/events?since=0&wait=3")
        self.assertEqual(mfp_route.WAITERS.count(), 0)

    def test_rate_limited(self):
        burst = int(mfp_route.LIMITS["events"][1])
        codes = [self.call("GET", "/mfp/hpm477/api/events?since=0")[0] for _ in range(burst + 1)]
        self.assertEqual(codes[-1], 429)

    def test_walkin_is_refused(self):
        self.assertEqual(self.call("GET", "/mfp/hpm477/api/events?since=0", tok="tw")[0], 403)


if __name__ == "__main__":
    unittest.main()
