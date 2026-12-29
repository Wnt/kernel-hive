"""exec_kind dz_sh: the telnet stream, and a login on a line that is a real shell."""

import os
import socket
import sys
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))
import dzsh  # noqa: E402


class TestTelnet(unittest.TestCase):
    def test_negotiation_is_dropped_also_when_split(self):
        a, b = socket.socketpair()
        t = dzsh.Telnet(a)
        got = b""
        for part in (b"\xff\xfb", b"\x01log", b"in\0: \xff", b"\xfd\x03x"):
            b.sendall(part)
            if part != b"\xff\xfb":
                got += t.recv(100)
        self.assertEqual(got, b"login: x")
        b.close()
        self.assertEqual(t.recv(100), b"")
        a.close()


class TestLogin(unittest.TestCase):
    def test_a_password_prompt_is_an_error(self):
        srv = socket.create_server(("127.0.0.1", 0))

        def getty():
            con, _ = srv.accept()
            con.recv(100)
            con.sendall(b"\r\nlogin: ")
            con.recv(100)
            con.sendall(b"\r\nPassword:")
            con.recv(100)
            con.close()

        threading.Thread(target=getty, daemon=True).start()
        rc, out, diag = dzsh.run("-", srv.getsockname()[1], "root", "id", 5)
        self.assertEqual((rc, out), (125, b""))
        self.assertIn("did not reach a shell", diag)
        srv.close()


if __name__ == "__main__":
    unittest.main()
