"""What the machines printed, as the 3D hall asks for it (scripts/serve/station_prints.py)."""

from __future__ import annotations

import gzip
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "serve"))

for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import mfp_route  # noqa: E402
import station_prints  # noqa: E402

try:
    import station_access
except ModuleNotFoundError:  # it needs fido2, which only the server's own environment has
    station_access = None


class Asked:
    """As much of a request handler as the route uses."""

    def __init__(self, public=False, headers=None):
        self.public, self.headers, self.command = public, headers or {}, "GET"
        self.client_address = ("10.0.0.1", 1)
        self.wfile, self.code, self.sent = io.BytesIO(), None, {}

    def send_response(self, code):
        self.code = code

    def send_header(self, name, value):
        self.sent[name] = value

    def end_headers(self):
        pass

    def _send(self, code, body, *_a, **_k):
        self.code = code
        self.wfile.write(body if isinstance(body, bytes) else body.encode())


class Prints(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        for at in range(12):
            (self.folder / f"{1798283796100 + at}-JMANDEL.txt").write_bytes(b"\xe4 page\f")
        (self.folder / "1798283796999-JOB.txt.new").write_bytes(b"half")
        (self.folder / "secret.txt").write_bytes(b"no")
        patched = mock.patch.object(station_prints, "ELSEWHERE", {"crayconsole": str(self.folder)})
        patched.start()
        station_prints._listed.clear()
        self.addCleanup(patched.stop)

    def ask(self, path, **asked):
        handler = Asked(**asked)
        station_prints.dispatch(handler, path, None, lambda _h: None, buckets=mfp_route.Buckets())
        return handler

    def test_the_newest_come_last_and_nothing_else_is_listed(self):
        answer = self.ask("/prints/crayconsole")
        listed = json.loads(answer.wfile.getvalue())["prints"]
        self.assertEqual((answer.code, len(listed)), (200, 10))
        self.assertEqual(listed[-1], {"id": "1798283796111-JMANDEL", "size": 7})

    def test_a_printout_is_text_and_may_be_packed(self):
        plain = self.ask("/prints/crayconsole/1798283796111-JMANDEL")
        packed = self.ask("/prints/crayconsole/1798283796111-JMANDEL", headers={"Accept-Encoding": "gzip"})
        self.assertEqual(plain.wfile.getvalue().decode(), "ä page\f")
        self.assertEqual(gzip.decompress(packed.wfile.getvalue()), plain.wfile.getvalue())

    def test_a_second_printer_and_russian(self):
        paper = self.folder / "besm6.consul"
        paper.mkdir()
        (paper / "1798283796200-CONSUL.txt").write_bytes("ДАЙ А0".encode())
        with mock.patch.object(station_prints, "ROOT", str(self.folder)):
            answer = self.ask("/prints/besm6.consul/1798283796200-CONSUL")
        self.assertEqual(answer.wfile.getvalue().decode(), "ДАЙ А0")
        self.assertEqual(self.ask("/prints/..").code, 404)
        with mock.patch.object(station_prints, "SIZE_MAX", 5):
            self.assertEqual(station_prints._text("ДАЙ".encode()[:5]), "ДА")

    @unittest.skipUnless(station_access, "no fido2 here")
    def test_a_closed_machine_keeps_the_paper_of_both_its_printers(self):
        for path in ("/prints/besm6", "/prints/besm6.consul", "/prints/besm6.consul/1798283796200-CONSUL"):
            use = station_access._USES.fullmatch(path)
            self.assertEqual(use.group(use.lastindex), "besm6", path)

    def test_pages_are_pictures(self):
        pages = self.folder / "c64" / "1798283796200-MPS803"
        pages.mkdir(parents=True)
        (pages / "1.png").write_bytes(b"one")
        with mock.patch.object(station_prints, "ROOT", str(self.folder)):
            listed = json.loads(self.ask("/prints/c64").wfile.getvalue())["prints"]
            page = self.ask("/prints/c64/1798283796200-MPS803/1", headers={"Accept-Encoding": "gzip"})
            missing = self.ask("/prints/c64/1798283796200-MPS803/2")
        self.assertEqual(listed, [{"id": "1798283796200-MPS803", "pages": 1}])
        self.assertEqual((page.wfile.getvalue(), page.sent["Content-Type"], missing.code), (b"one", "image/png", 404))

    def test_no_way_out_of_the_folder(self):
        for name in ("secret", "../secret", "1798283796999-JOB.txt", "", "1798283796112-JMANDEL"):
            self.assertEqual(self.ask(f"/prints/crayconsole/{name}").code, 404, name)

    def test_a_machine_that_is_off_has_printed_nothing(self):
        with mock.patch.object(station_prints, "ELSEWHERE", {"crayconsole": str(self.folder / "gone")}):
            self.assertEqual(json.loads(self.ask("/prints/crayconsole").wfile.getvalue()), {"prints": []})

    def test_a_stranger_needs_the_collection_to_be_open(self):
        self.assertEqual(self.ask("/prints/crayconsole", public=True).code, 401)
        with mock.patch.object(mfp_route, "GUESTS", lambda: True):
            self.assertEqual(self.ask("/prints/crayconsole", public=True).code, 200)


if __name__ == "__main__":
    unittest.main()
