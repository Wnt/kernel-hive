"""The offer proxy tells the bridge which listener an offer came in on.

cd scripts/serve && python3 -m unittest test_webrtc
"""

from __future__ import annotations

import importlib
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent


class OfferListenerTest(unittest.TestCase):
    def setUp(self):
        self.paths = paths = []

        class Bridge(BaseHTTPRequestHandler):
            def do_POST(self):
                paths.append(self.path)
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"{}")

            def log_message(self, *args):
                pass

        self.bridge = HTTPServer(("127.0.0.1", 0), Bridge)
        threading.Thread(target=self.bridge.serve_forever, daemon=True).start()
        self.addCleanup(self.bridge.server_close)
        self.addCleanup(self.bridge.shutdown)
        env = {"WEBROOT": "/tmp", "SIGNAL_CONFIG": "/tmp/tiles.json", "CERT": "", "KEY": ""}
        path = [str(HERE), *sys.path]
        with mock.patch.dict(os.environ, env), mock.patch.object(sys, "path", path), mock.patch.dict(sys.modules):
            for name in ("config", "static_files", "webrtc"):
                sys.modules.pop(name, None)
            self.webrtc = importlib.import_module("webrtc")
        self.webrtc.WEBRTC_BRIDGE_UPSTREAM = f"http://127.0.0.1:{self.bridge.server_port}"

    def offer(self, public):
        replies = []
        handler = SimpleNamespace(
            public=public,
            _read_json_body=lambda _max: ({"type": "offer", "sdp": "v=0", "via": "lan"}, None),
            _send=lambda status, body, *_args, **_kw: replies.append((status, body)),
        )
        self.webrtc.handle_offer(handler, "win95", lambda: {"win95": {}})
        self.assertEqual(replies, [(200, json.dumps({}).encode())])
        return self.paths[-1]

    def test_the_listener_is_named(self):
        self.assertEqual(self.offer(public=True), "/offer/win95?via=public")
        self.assertEqual(self.offer(public=False), "/offer/win95?via=lan")


if __name__ == "__main__":
    unittest.main()
