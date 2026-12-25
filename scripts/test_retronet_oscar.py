"""The OSCAR client's two connections, and the bot's model client, against local servers."""

import os
import socket
import struct
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import UnixStreamServer

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "retronet", "bot"))

import oscar  # noqa: E402
from llmclient import LlmClient  # noqa: E402


class FakeServer:
    """Auth, then BOS up to the cookie; names another address as BOS."""

    def __init__(self, advertise: bytes) -> None:
        self.advertise = advertise
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.cookie = None
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def accept(self) -> oscar.FlapConn:
        c, _ = self.sock.accept()
        c.settimeout(5)
        conn = oscar.FlapConn.__new__(oscar.FlapConn)
        conn.sock, conn.seq, conn._send_lock, conn.peer = c, 0, threading.Lock(), "client"
        conn.send_flap(oscar.FLAP_SIGNON, struct.pack(">I", 1))
        return conn

    def serve(self) -> None:
        auth = self.accept()
        auth.recv_flap()
        auth.wait_snac(oscar.BUCP, (0x0006,))
        auth.send_snac(oscar.BUCP, 0x0007, struct.pack(">H", 3) + b"key")
        auth.wait_snac(oscar.BUCP, (0x0002,))
        auth.send_snac(oscar.BUCP, 0x0003, oscar.tlv(0x0005, self.advertise) + oscar.tlv(0x0006, b"cookie"))
        bos = self.accept()
        _, hello = bos.recv_flap()
        self.cookie = oscar.find_tlv(oscar.parse_tlvs(hello, 4), 0x0006)
        bos.close()


class TestBosAddress(unittest.TestCase):
    def sign_on(self, advertise: bytes) -> bytes:
        srv = FakeServer(advertise)
        client = oscar.OscarClient("127.0.0.1", srv.port, "10000", "x")
        with self.assertRaises((oscar.OscarError, OSError)):  # the fake hangs up after the cookie
            client.connect()
        client.close()
        srv.thread.join(5)
        srv.sock.close()
        return srv.cookie

    def test_second_connection_goes_to_the_configured_server(self):
        other = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(other.close)
        other.settimeout(0.2)
        self.assertEqual(self.sign_on(f"127.0.0.1:{other.getsockname()[1]}".encode()), b"cookie")
        with self.assertRaises(TimeoutError):
            other.accept()

    def test_unreadable_address_does_not_matter(self):
        self.assertEqual(self.sign_on(b"\xff\xfe:notaport"), b"cookie")


class Model(BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply(200, b"{}")

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/v1/chat/completions":
            return self.reply(200, b'{"choices": [{"message": {"content": "hello there"}}]}')
        self.send_response(302)
        self.send_header("Location", "/v1/chat/completions")
        self.end_headers()

    def reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def address_string(self):
        return "client"

    def log_message(self, *a):
        pass


class TestModelClient(unittest.TestCase):
    def serve(self, srv):
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)

    def test_unix_socket(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "llm.sock")
            self.serve(UnixStreamServer(path, Model))
            llm = LlmClient("unix:" + path)
            self.assertTrue(llm.health())
            self.assertEqual(llm.chat([{"role": "user", "content": "hi"}]), "hello there")
        self.assertFalse(LlmClient("unix:/nonexistent/llm.sock").health())

    def test_http_base_and_no_redirect(self):
        srv = HTTPServer(("127.0.0.1", 0), Model)
        self.serve(srv)
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        self.assertEqual(LlmClient(base).chat([]), "hello there")
        llm = LlmClient(base + "/elsewhere")
        self.assertIsNone(llm.chat([]))
        self.assertEqual(llm.stats["error"], 1)


if __name__ == "__main__":
    unittest.main()
