"""The museum's public addresses (scripts/serve/hosts.py)."""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import hosts  # noqa: E402
import http_guard  # noqa: E402

MAIN, FIRST, OTHER = "museum.example.com", "gallery.example.com", "museum.example.net"
PAGE = "text/html,application/xhtml+xml"


class HostsTest(unittest.TestCase):
    def setUp(self):
        self.set(PUBLIC_HOST=MAIN, PUBLIC_ORIGIN=f"https://{MAIN}", PASSKEY_HOST=FIRST)
        self.set(ALIASES=(OTHER,), OLD_HOST_MOVES=True)

    def set(self, **values):
        for name, value in values.items():
            patch = mock.patch.object(hosts, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def moved(self, host, target="/", accept=PAGE, signed_in=False):
        return hosts.moved({"Host": host, "Accept": accept}, target, lambda: signed_in)

    def test_the_main_address_and_strangers_answer_themselves(self):
        for host in (MAIN, f"{MAIN}:443", "127.0.0.1:8081", "", "elsewhere.example.org", "["):
            self.assertEqual(self.moved(host, "/os/win95?x=1"), "", host)

    def test_the_others_send_on_with_path_and_query(self):
        to = f"https://{MAIN}"
        for target, there in (
            ("/", f"{to}/?came={OTHER}"),
            ("/go", f"{to}/go?came={OTHER}"),
            ("/os/win95?a=%26b&utm_source=x", f"{to}/os/win95?a=%26b&utm_source=x&came={OTHER}"),
        ):
            for host in (OTHER, OTHER.upper(), f"www.{OTHER}", f"{OTHER}."):
                self.assertEqual(self.moved(host, target), there)
        self.assertEqual(self.moved(f"www.{MAIN}", "/go?a=1"), f"{to}/go?a=1")
        self.assertEqual(self.moved(OTHER, "/robots.txt", accept="*/*"), f"{to}/robots.txt")
        self.assertEqual(self.moved(OTHER, "/login"), f"{to}/login")

    def test_nothing_in_the_target_can_name_another_host(self):
        for target in ("@evil.example", "http://evil.example/x", "//evil.example/x", ".evil.example"):
            self.assertRegex(self.moved(OTHER, target), rf"^https://{MAIN}/")

    def test_the_first_address_sends_on_pages_of_visitors_only(self):
        self.assertEqual(self.moved(FIRST, "/go"), f"https://{MAIN}/go?came={FIRST}")
        self.assertEqual(self.moved(FIRST, "/go", signed_in=True), "")
        self.assertEqual(self.moved(FIRST, "/assets/a.js", accept="*/*"), "")
        for path in ("/login", "/link", "/account", "/admin", "/admin/visitors", "/auth/state"):
            self.assertEqual(self.moved(FIRST, path), "", path)
        self.set(OLD_HOST_MOVES=False)
        self.assertEqual(self.moved(FIRST, "/go"), "")

    def test_one_address_alone_never_sends_on(self):
        self.set(PASSKEY_HOST=MAIN, ALIASES=())
        self.assertEqual(self.moved(MAIN), "")
        self.assertEqual(hosts.origins(), (f"https://{MAIN}",))

    def test_a_write_comes_from_the_address_it_is_sent_to(self):
        def ok(host, origin):
            return http_guard.same_origin({"Host": host, "Origin": f"https://{origin}"}, True)

        self.assertTrue(ok(MAIN, MAIN) and ok(FIRST, FIRST))
        for host, origin in ((MAIN, FIRST), (FIRST, MAIN), (OTHER, OTHER), (MAIN, OTHER), (MAIN, "x." + MAIN)):
            self.assertFalse(ok(host, origin), (host, origin))

    def test_who_sent_a_visitor(self):
        self.assertEqual(
            [hosts.sent_by(x) for x in (OTHER, f"www.{OTHER}", "evil.example", None)], [OTHER, OTHER, "", ""]
        )

    def test_the_passkeys_name_both_addresses(self):
        sent = []

        class Call:
            headers = {"Host": FIRST}
            path = hosts.WELL_KNOWN

            def _send(self, *a, **k):
                sent.append((a, k))

        self.assertTrue(hosts.answer(Call(), hosts.WELL_KNOWN, lambda: None))
        code, body, ctype = sent[0][0]
        self.assertEqual((code, ctype), (200, "application/json"))
        self.assertEqual(json.loads(body), {"origins": [f"https://{MAIN}", f"https://{FIRST}"]})


if __name__ == "__main__":
    unittest.main()
