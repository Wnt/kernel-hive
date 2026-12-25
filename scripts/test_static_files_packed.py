"""The page's code and documents are sent packed to browsers that take it."""

from __future__ import annotations

import gzip
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import static_files  # noqa: E402

CODE = b"export const hall = 'open';\n" * 200
NAME = "/assets/index-0a1b2c3d.js"


class FakeHandler:
    command = "GET"

    def __init__(self, headers):
        self.headers = headers
        self.sent = {}
        self.body = None
        self.wfile = io.BytesIO()

    def _send(self, code, body, ctype, cache=True, extra=None):
        self.code, self.body = code, body
        self.sent = {"Content-Type": ctype, **(extra or {})}

    def send_response(self, code):
        self.code = code

    def send_header(self, name, value):
        self.sent[name] = value

    def end_headers(self):
        pass


class PackedTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, static_files, "WEBROOT", static_files.WEBROOT)
        self.addCleanup(static_files._PACKED.clear)
        static_files.WEBROOT = Path(tmp.name).resolve()
        for name, data in ((NAME, CODE), ("/small.json", b"{}"), ("/a.webp", CODE)):
            path = static_files.WEBROOT / name[1:]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def get(self, path, **headers):
        handler = FakeHandler({name.replace("_", "-"): value for name, value in headers.items()})
        static_files.serve_static(handler, path)
        return handler

    def test_code_is_packed_for_a_browser_that_takes_it(self):
        handler = self.get(NAME, Accept_Encoding="gzip, deflate, br")
        self.assertEqual(handler.sent["Content-Encoding"], "gzip")
        self.assertEqual(handler.sent["Vary"], "Accept-Encoding")
        self.assertEqual(gzip.decompress(handler.body), CODE)
        self.assertLess(len(handler.body), len(CODE) // 3)

    def test_others_get_it_as_it_is(self):
        for headers in ({}, {"Accept_Encoding": "br"}, {"Accept_Encoding": "gzip;q=0"}):
            handler = self.get(NAME, **headers)
            self.assertNotIn("Content-Encoding", handler.sent)
            self.assertEqual(handler.sent["Vary"], "Accept-Encoding")
            self.assertEqual(handler.body, CODE)

    def test_the_two_have_their_own_validators(self):
        plain = self.get(NAME).sent["ETag"]
        packed = self.get(NAME, Accept_Encoding="gzip").sent["ETag"]
        self.assertNotEqual(plain, packed)
        self.assertEqual(self.get(NAME, Accept_Encoding="gzip", If_None_Match=packed).code, 304)
        self.assertEqual(self.get(NAME, Accept_Encoding="gzip", If_None_Match=plain).code, 200)

    def test_a_part_is_a_part_of_the_file_itself(self):
        handler = self.get(NAME, Accept_Encoding="gzip", Range="bytes=0-5")
        self.assertEqual((handler.code, handler.wfile.getvalue()), (206, CODE[:6]))
        self.assertNotIn("Content-Encoding", handler.sent)

    def test_small_files_and_pictures_stay_as_they_are(self):
        for path in ("/small.json", "/a.webp"):
            self.assertNotIn("Content-Encoding", self.get(path, Accept_Encoding="gzip").sent)

    def test_a_new_deploy_is_packed_anew(self):
        self.get(NAME, Accept_Encoding="gzip")
        (static_files.WEBROOT / NAME[1:]).write_bytes(CODE + b"// new\n")
        self.assertTrue(gzip.decompress(self.get(NAME, Accept_Encoding="gzip").body).endswith(b"// new\n"))


if __name__ == "__main__":
    unittest.main()
