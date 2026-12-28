#!/usr/bin/env python3
"""suexec.py against a stand-in telnetd: a real pty, a login prompt, csh, and an su that asks."""

import os
import pty
import socket
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "labctl.d"))

import suexec  # noqa: E402

LOGIN = """printf 'login: '; read name
[ "$name" = me ] || exit 1
echo 'Last login: today'; PATH=%s:$PATH; export PATH
exec /bin/sh -c 'PS1="localhost> " exec /bin/sh -i'
"""
SU = """#!/bin/sh
stty -echo; printf 'Password:'; read p; stty echo; echo
PS1='localhost# ' exec /bin/sh -i
"""


class TelnetD:
    """One login per connection. It negotiates an option and cuts lines like a BSD tty."""

    def __init__(self, bin_dir: str):
        self.login = LOGIN % bin_dir
        self.longest = 0
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self) -> None:
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self.session, args=(conn,), daemon=True).start()

    def session(self, conn: socket.socket) -> None:
        pid, fd = pty.fork()
        if pid == 0:
            os.execv("/bin/sh", ["sh", "-c", self.login])
        conn.sendall(b"\xff\xfd\x18\xff\xfb\x01")
        threading.Thread(target=self.output, args=(conn, fd), daemon=True).start()
        while data := self.receive(conn):
            data = data.replace(b"\xff\xfc\x18", b"").replace(b"\xff\xfe\x01", b"").replace(b"\r\n", b"\n")
            self.longest = max([self.longest, *map(len, data.split(b"\n"))])
            os.write(fd, data)

    @staticmethod
    def receive(conn: socket.socket) -> bytes:
        try:
            return conn.recv(4096)
        except OSError:
            return b""

    def output(self, conn: socket.socket, fd: int) -> None:
        try:
            while data := os.read(fd, 4096):
                conn.sendall(data.replace(b"\xff", b"\xff\xff"))
        except OSError:
            pass
        conn.close()


class SuExec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        for name, text in {"su": SU, "whoami": "#!/bin/sh\necho root\n"}.items():
            path = Path(cls.dir.name, name)
            path.write_text(text)
            path.chmod(0o755)
        cls.guest = TelnetD(cls.dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.guest.sock.close()
        cls.dir.cleanup()

    def run_it(self, cmd, timeout=20, user="me"):
        return suexec.run("127.0.0.1", self.guest.port, user, cmd, timeout)

    def test_output_and_code(self):
        self.assertEqual(self.run_it("echo hi; exit 3"), (3, b"hi\n", ""))
        self.assertEqual(self.run_it("true"), (0, b"", ""))

    def test_quotes_newlines_and_a_long_command(self):
        self.assertEqual(self.run_it("echo \"it's\" '$HOME'\necho two")[1], b"it's $HOME\ntwo\n")
        self.assertEqual(self.run_it("echo " + "'\"'" * 500)[1], b'"' * 500 + b"\n")
        self.assertLess(self.guest.longest, 255)

    def test_much_output_and_a_background_child(self):
        code, out, _ = self.run_it(
            "i=0; while [ $i -lt 400 ]; do echo 1234567890123456789012345678901234567890123456789; "
            "i=`expr $i + 1`; done"
        )
        self.assertEqual((code, len(out)), (0, 20000))
        self.assertEqual(self.run_it("sleep 30 & echo khok", 10)[:2], (0, b"khok\n"))

    def test_faults(self):
        self.assertEqual(self.run_it("echo a; sleep 9", 1)[:2], (124, b"a\n"))
        self.assertEqual(self.run_it("echo a", user="nobody")[0], 125)
        self.assertEqual(suexec.run("127.0.0.1", 1, "me", "true")[0], 125)


if __name__ == "__main__":
    unittest.main()
