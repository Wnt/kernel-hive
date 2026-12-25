"""What a visitor is told when a claim fails, and how a clone's daemon starts."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from . import clone, naming, routes
from .warm import BrokerError


class Handler:
    command = "POST"

    def __init__(self):
        self.code, self.wfile = None, io.BytesIO()

    def read_json_body(self, cap):
        return {"os": "os2warp"}, None

    def send_response(self, code):
        self.code = code

    def send_header(self, *a):
        pass

    def end_headers(self):
        pass


class FailingBroker:
    access = "open"

    def __init__(self, exc):
        self._exc = exc

    def claim(self, *a):
        raise self._exc


class TestAnswers(unittest.TestCase):
    def claim(self, exc):
        handler, log = Handler(), io.StringIO()
        with redirect_stderr(log):
            routes.dispatch(handler, "/walkin/claim", "POST", FailingBroker(exc), {"id": "u"}, "open")
        return handler.code, json.loads(handler.wfile.getvalue()), log.getvalue()

    def test_the_brokers_own_words_reach_the_visitor(self):
        self.assertEqual(self.claim(BrokerError("walkin_closed"))[:2], (403, {"error": "walkin_closed"}))
        self.assertEqual(self.claim(BrokerError("x is not yours"))[:2], (400, {"error": "x is not yours"}))

    def test_an_internal_failure_stays_in_the_log(self):
        code, doc, log = self.claim(clone.CloneError("/data/vms/walkin/x is missing"))
        self.assertEqual(code, 500)
        self.assertNotIn("/data", json.dumps(doc))
        self.assertIn("/data/vms/walkin/x is missing", log)


class TestTheDaemonOfAClone(unittest.TestCase):
    def test_it_starts_with_the_ticket_key_and_not_without_it(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "os2warp").mkdir()
            (root / "os2warp" / "station.env").write_text("SH_STATION=os2warp\nSH_PORT=54100\n")
            binary = root / "current"
            binary.touch()
            made = SimpleNamespace(
                spec=SimpleNamespace(station="os2warp"),
                plan=SimpleNamespace(root=root, udp_port=54336),
                identity="walkin-os2warp-1",
            )
            with (
                mock.patch.object(clone, "STATIONS_ROOT", root),
                mock.patch.object(clone, "STREAMHOST_BIN", str(binary)),
                mock.patch.object(clone, "_run") as run,
            ):
                clone.spawn_daemon(made)
            argv = run.call_args.args[0]
        files = [a.split("=", 2)[2] for a in argv if a.startswith("--property=EnvironmentFile=")]
        # Last wins in systemd, so the key file comes last; no `-`: it is mandatory.
        self.assertEqual(files, [str(root / "station.env"), clone.TICKET_ENV])
        self.assertFalse(clone.TICKET_ENV.startswith("-"))
        self.assertIn(f"--slice={naming.SLICE}", argv)


if __name__ == "__main__":
    unittest.main()
