"""gexec.py against a stand-in for warpnet.c: the token, the result, the faults."""

import base64
import os
import socket
import subprocess
import sys
import threading
import unittest

GEXEC = os.path.join(os.path.dirname(__file__), "../streamhost/guest-agents/solaris/gexec.py")


def call(reply: bytes, *cmd: str, token: str = ""):
    """(exit code, stdout, stderr, what the agent was sent)"""
    server = socket.create_server(("127.0.0.1", 0))
    got = []

    def agent():
        conn, _ = server.accept()
        want = 2 if token else 1
        data = b""
        while data.count(b"\n") < want:
            data += conn.recv(4096)
        got.append(data)
        conn.sendall(reply)
        conn.close()

    threading.Thread(target=agent, daemon=True).start()
    env = {**os.environ, "GEXEC_HOST": "127.0.0.1", "GEXEC_TOKEN": token}
    port = str(server.getsockname()[1])
    r = subprocess.run([sys.executable, GEXEC, port, *cmd], env=env, capture_output=True, timeout=20)
    server.close()
    return r.returncode, r.stdout, r.stderr, b"".join(got)


class Gexec(unittest.TestCase):
    def test_output_and_code(self):
        reply = b"O " + base64.b64encode(b"hi\r\n") + b"\nX 3\n.\n"
        self.assertEqual(call(reply, "echo hi"), (3, b"hi\r\n", b"", b"E echo hi\n"))

    def test_token_goes_first(self):
        self.assertEqual(call(b"O \nX 0\n.\n", "ver", token="t")[3], b"K t\nE ver\n")

    def test_closed_connection_is_no_result(self):
        code, out, err, _ = call(b"", "ver")
        self.assertEqual((code, out), (125, b""))
        self.assertIn(b"closed", err)

    def test_one_line_only(self):
        env = {**os.environ, "GEXEC_HOST": "127.0.0.1"}
        r = subprocess.run([sys.executable, GEXEC, "1", "a\nb"], env=env, capture_output=True)
        self.assertEqual(r.returncode, 125)


if __name__ == "__main__":
    unittest.main()
