"""Our own load tests are not visitors (scripts/serve/loadtest.py)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import loadtest  # noqa: E402
import visits  # noqa: E402

SECRET = "s" * 43


class FakeHandler:
    command = "GET"
    public = True

    def __init__(self, headers=None, body=({}, None)):
        self.headers, self.asked = headers or {}, body
        self.sent, self.code, self.body = {}, 0, None

    def read_json_body(self, _cap):
        return self.asked

    def _send(self, code, body, ctype, cache=True, extra=None):
        self.code, self.body, self.sent = code, body, extra or {}


class LoadTestTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "loadtest.token"
        self.file.write_text(SECRET + "\n")
        self.enterContext(mock.patch.object(loadtest, "LOADTEST_TOKEN", self.file))

    def test_only_the_secret_makes_a_test(self):
        self.assertTrue(loadtest.is_test({loadtest.HEADER: SECRET}))
        for said in ({}, {loadtest.HEADER: ""}, {loadtest.HEADER: SECRET[:-1]}, {loadtest.HEADER: "ä" * 43}):
            self.assertFalse(loadtest.is_test(said))
        for text in ("", "short"):
            self.file.write_text(text)
            self.assertFalse(loadtest.is_test({loadtest.HEADER: text or "x"}))
        self.file.unlink()
        self.assertFalse(loadtest.is_test({loadtest.HEADER: SECRET}))

    def test_its_reports_are_read_and_dropped(self):
        handler = FakeHandler({loadtest.HEADER: SECRET})
        self.assertTrue(loadtest.drops(handler, "/usage"))
        self.assertEqual((handler.code, json.loads(handler.body)["counted"]), (200, False))
        self.assertFalse(loadtest.drops(handler, "/turn"))
        self.assertFalse(loadtest.drops(FakeHandler(), "/usage"))

    def test_its_visits_are_not_counted(self):
        door = visits.Door(mock.Mock(), "gallery.example.com")
        door.note(FakeHandler({loadtest.HEADER: SECRET, "User-Agent": "x"}), "guest:a", "guest", "")
        door.store.seen.assert_not_called()
        door.note(FakeHandler({"User-Agent": "x"}), "guest:a", "guest", "")
        door.store.seen.assert_called_once()


if __name__ == "__main__":
    unittest.main()
