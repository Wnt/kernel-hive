"""What holds for every request and response (scripts/serve/http_guard.py), and
the reset button that leans on it (scripts/serve/restore.py)."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import socket
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import hosts  # noqa: E402
import http_guard  # noqa: E402
import mfp_route  # noqa: E402
import restore  # noqa: E402

ORIGIN = "https://gallery.example.com"


class TestTargets(unittest.TestCase):
    def test_a_path_with_two_readings_is_refused(self):
        for target in (
            "/assets/../fleet-table.json",
            "/assets/%2e%2e/fleet-table.json",
            "/assets/%2E./x",
            "/..",
            "/./x",
            "/a%2fb",
            "/a%2Fb",
            "/a%5Cb",
            "/a\\b",
            "/a%00",
            "/a%0d%0ab",
            "/a%7f",
            "http://[",
        ):
            self.assertTrue(http_guard.bad_target(target), target)

    def test_every_ordinary_address_passes(self):
        for target in (
            "/",
            "/os/win95",
            "/assets/index-a1..b2.js",
            "/hall/0123456789ab/hq/a.b.glb",
            "/clientcmd?since=1&x=../../%2e%2e%2f",
            "/posters/%C3%A4.webp",
            "/walkin/play/os2warp?a=%5C",
            "/ui/",
        ):
            self.assertFalse(http_guard.bad_target(target), target)


class TestOrigin(unittest.TestCase):
    def ok(self, origin, public, required=False, host="192.0.2.10:8443"):
        headers = {"Host": host, **({"Origin": origin} if origin else {})}
        with mock.patch.object(hosts, "PUBLIC_ORIGIN", ORIGIN):
            return http_guard.same_origin(headers, public, required)

    def test_public(self):
        self.assertTrue(self.ok(ORIGIN, True))
        self.assertTrue(self.ok(None, True))
        self.assertFalse(self.ok(None, True, required=True))
        for bad in ("https://elsewhere.example.com", "null", ORIGIN + ".example.net", "http://gallery.example.com"):
            self.assertFalse(self.ok(bad, True), bad)

    def test_lan(self):
        self.assertTrue(self.ok("https://192.0.2.10:8443", False))
        self.assertTrue(self.ok("http://localhost:5173", False))
        self.assertTrue(self.ok(None, False))
        for bad in ("https://elsewhere.example.com", "null", "http://192.0.2.11", "http://["):
            self.assertFalse(self.ok(bad, False), bad)


class TestPolicy(unittest.TestCase):
    PAGE = b'<head><script>\nboot();\n</script><script type="module" src="/a.js"></script></head>'

    def test_the_inline_scripts_of_the_served_bytes_are_allowed_and_no_others(self):
        policy = http_guard.page_policy(self.PAGE, "/", "")
        digest = base64.b64encode(hashlib.sha256(b"\nboot();\n").digest()).decode()
        self.assertIn(f"'sha256-{digest}'", policy)
        self.assertEqual(policy.count("'sha256-"), 1)
        script_src = policy.split("script-src")[1].split(";")[0]
        self.assertNotIn("unsafe-inline", script_src)

    def test_eval_follows_the_operators_switch_and_never_reaches_admin(self):
        for on in (True, False):
            with mock.patch.object(http_guard, "OSG_ADMIN_EVAL", on):
                self.assertEqual("'unsafe-eval'" in http_guard.page_policy(b"", "/os/win95", "x"), on)
                for path in ("/admin", "/admin/walkin", "/login", "/account", "/link"):
                    self.assertNotIn("'unsafe-eval'", http_guard.page_policy(b"", path, "x"))

    def test_the_real_page_has_no_inline_event_handler(self):
        page = (Path(__file__).resolve().parents[1] / "spa" / "index.html").read_text()
        self.assertNotRegex(page, r"<[a-z][^>]*\son[a-z]+\s*=")


class Handler(http_guard.GuardedHandler):
    hits: list = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.hits.append(self.path)
        self._send(200, "ok", "text/plain")

    def do_POST(self):
        self.hits.append(self.path)
        self._send(200, "ok", "text/plain")


class PublicHandler(Handler):
    public = True


class TestConnections(unittest.TestCase):
    """Raw sockets: two requests in one write, and what came of the second."""

    def serve(self, cls):
        Handler.hits.clear()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), cls)
        threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv.server_address

    def exchange(self, first: str, cls=Handler) -> bytes:
        with socket.create_connection(self.serve(cls), timeout=5) as s:
            s.sendall((first + "GET /second HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n").encode())
            out = b""
            while chunk := s.recv(65536):
                out += chunk
        return out

    def test_a_plain_get_keeps_the_connection(self):
        out = self.exchange("GET /first HTTP/1.1\r\nHost: x\r\n\r\n")
        self.assertEqual(Handler.hits, ["/first", "/second"])
        self.assertEqual(out.count(b"HTTP/1.1 200"), 2)

    def test_everything_else_is_the_last_request_on_its_connection(self):
        for first in (
            "OPTIONS /x HTTP/1.1\r\nHost: x\r\n\r\n",
            "OPTIONS /x HTTP/1.1\r\nHost: x\r\nContent-Length: 200\r\n\r\n",
            "GET /x HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n\r\n",
            "GET /x HTTP/1.1\r\nHost: x\r\nContent-Length: 200\r\n\r\n",
            "GET /x HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n",
            "POST /x HTTP/1.1\r\nHost: x\r\nContent-Length: 200\r\n\r\n",
            "PUT /x HTTP/1.1\r\nHost: x\r\nContent-Length: 200\r\n\r\n",
            "GET /a/../b HTTP/1.1\r\nHost: x\r\n\r\n",
        ):
            with self.subTest(first=first):
                out = self.exchange(first)
                self.assertNotIn("/second", Handler.hits)
                self.assertEqual(out.count(b"HTTP/1.1 "), 1)
                self.assertEqual(out.lower().count(b"\r\nconnection: close"), 1)

    def test_every_answer_carries_the_headers(self):
        out = self.exchange("PUT /x HTTP/1.1\r\nHost: x\r\n\r\n", PublicHandler)
        self.assertIn(b"X-Content-Type-Options: nosniff", out)
        self.assertIn(b"X-Frame-Options: SAMEORIGIN", out)
        self.assertIn(b"Strict-Transport-Security: max-age=", out)
        self.assertNotIn(b"Strict-Transport-Security", self.exchange("GET /x HTTP/1.1\r\nHost: x\r\n\r\n"))


class RestoreCall:
    def __init__(self, public=True, origin=ORIGIN, ip="198.51.100.7", operator=None):
        self.public = public
        self.client_address = ("127.0.0.1" if public else ip, 1)
        self.headers = {"Host": "192.0.2.10", "X-Forwarded-For": ip, **({"Origin": origin} if origin else {})}
        self.operator = operator
        self.code, self.doc, self.extra = None, None, {}

    def _admin_identity(self):
        return self.operator

    def _send(self, code, body, ctype, cache=True, extra=None):
        self.code, self.doc, self.extra = code, json.loads(body), extra or {}


class TestRestore(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        d = Path(self.dir.name)
        (d / "golden.json").write_text(json.dumps({"tiles": {f"s{n}": {} for n in range(9)}}))
        (d / "reset.sh").write_text('echo "internal detail $1"; [ "$1" != s8 ]\n')
        self.t = [0.0]
        for target, name, value in (
            (hosts, "PUBLIC_ORIGIN", ORIGIN),
            (restore, "GOLDEN_MANIFEST", d / "golden.json"),
            (restore, "RESET_SCRIPT", d / "reset.sh"),
            (restore, "TURNS", restore.Turns(clock=lambda: self.t[0])),
            (mfp_route, "BUCKETS", mfp_route.Buckets(clock=lambda: self.t[0])),
        ):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def reset(self, osid="s1", **kw):
        call = RestoreCall(**kw)
        with redirect_stderr(io.StringIO()):
            restore.handle_restore(call, osid)
        return call

    def test_a_visitor_learns_the_verdict_and_nothing_else(self):
        self.assertEqual(self.reset().doc, {"ok": True, "osId": "s1"})
        failed = self.reset("s8")
        self.assertEqual((failed.code, failed.doc), (500, {"ok": False, "osId": "s8"}))

    def test_the_operator_sees_the_scripts_line(self):
        self.assertIn("internal detail s1", self.reset(public=False, operator="token@127.0.0.1").doc["detail"])

    def test_a_public_reset_comes_from_the_gallerys_own_page(self):
        self.assertEqual(self.reset(origin=None).code, 403)
        self.assertEqual(self.reset(origin="https://elsewhere.example.com").code, 403)

    def test_one_station_rests_between_two_public_resets(self):
        self.assertEqual(self.reset().code, 200)
        again = self.reset(ip="198.51.100.8")
        self.assertEqual(again.code, 429)
        self.assertIn("Retry-After", again.extra)
        self.assertEqual(self.reset("s2", ip="198.51.100.8").code, 200)
        # The LAN's scripts reset as often as they need.
        self.assertEqual(self.reset(public=False, origin=None).code, 200)
        self.t[0] += 60
        self.assertEqual(self.reset().code, 200)

    def test_one_address_has_a_budget_over_all_stations(self):
        codes = [self.reset(f"s{n}").code for n in range(7)]
        self.assertEqual(codes, [200] * 5 + [429] * 2)
        self.assertEqual(self.reset("s6", ip="198.51.100.9").code, 200)

    def test_two_resets_of_one_station_never_overlap(self):
        self.assertTrue(restore.TURNS.take("s1", 0.0))
        self.assertEqual(self.reset(public=False, origin=None).code, 429)
        restore.TURNS.give("s1")
        self.assertEqual(self.reset(public=False, origin=None).code, 200)


if __name__ == "__main__":
    unittest.main()
