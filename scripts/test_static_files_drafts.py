"""The full-quality files of a review draft are saved by the browser, not played."""

from __future__ import annotations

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


class FakeHandler:
    command = "GET"

    def __init__(self, headers=None):
        self.headers = headers or {}
        self.sent = {}
        self.wfile = io.BytesIO()

    def _send(self, code, body, ctype, cache=True, extra=None):
        self.code = code
        self.sent = {"Content-Type": ctype, **(extra or {})}

    def _cors(self):
        pass

    def send_response(self, code):
        self.code = code

    def send_header(self, name, value):
        self.sent[name] = value

    def end_headers(self):
        pass


class DraftDownloadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, static_files, "WEBROOT", static_files.WEBROOT)
        static_files.WEBROOT = Path(tmp.name).resolve()
        for name in ("drafts-0a1b/trailer-full.mp4", "drafts-0a1b/trailer.mp4", "boot/x/boot-full.mp4"):
            path = static_files.WEBROOT / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"0123456789")

    def get(self, path, **headers):
        handler = FakeHandler(headers)
        static_files.serve_static(handler, path)
        return handler

    def test_a_full_quality_draft_is_an_attachment(self):
        handler = self.get("/drafts-0a1b/trailer-full.mp4")
        self.assertEqual(handler.code, 200)
        self.assertEqual(handler.sent["Content-Type"], "video/mp4")
        self.assertEqual(handler.sent["Content-Disposition"], 'attachment; filename="trailer-full.mp4"')

    def test_a_resumed_download_is_one_too(self):
        handler = self.get("/drafts-0a1b/trailer-full.mp4", Range="bytes=4-")
        self.assertEqual((handler.code, handler.wfile.getvalue()), (206, b"456789"))
        self.assertEqual(handler.sent["Content-Disposition"], 'attachment; filename="trailer-full.mp4"')

    def test_everything_else_still_opens_in_the_browser(self):
        for path in ("/drafts-0a1b/trailer.mp4", "/boot/x/boot-full.mp4"):
            handler = self.get(path)
            self.assertEqual(handler.code, 200)
            self.assertNotIn("Content-Disposition", handler.sent)


if __name__ == "__main__":
    unittest.main()
