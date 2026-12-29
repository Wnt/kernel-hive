"""exec_kind serial_sh end to end: a real shell on a pty behind a unix socket."""

import os
import pty
import select
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))
import serialsh  # noqa: E402

GUEST = "stty -echo intr ^C; PS1= PS2=; export PS1 PS2; exec /bin/sh -i"


class Uart(threading.Thread):
    """What QEMU's -serial unix: does: one client at a time, the guest stays."""

    def __init__(self, path):
        super().__init__(daemon=True)
        self.srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.srv.bind(path)
        self.srv.listen(1)
        self.master, slave = pty.openpty()
        self.guest = subprocess.Popen(
            ["/bin/sh", "-c", GUEST],
            stdin=slave,
            stdout=slave,
            stderr=slave,
            start_new_session=True,
            preexec_fn=lambda: __import__("fcntl").ioctl(0, __import__("termios").TIOCSCTTY, 0),
            env={"PATH": os.environ["PATH"], "TERM": "dumb"},
        )
        os.close(slave)

    def run(self):
        while True:
            con, _ = self.srv.accept()
            while True:
                ready = select.select([con, self.master], [], [])[0]
                if self.master in ready:
                    data = os.read(self.master, 65536)
                    try:
                        con.sendall(data)
                    except OSError:
                        break
                if con in ready:
                    data = con.recv(64)
                    if not data:
                        break
                    os.write(self.master, data)
            con.close()


class TestSerialSh(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.uart = Uart(os.path.join(cls.tmp.name, "serial.sock"))
        cls.uart.start()

    @classmethod
    def tearDownClass(cls):
        os.killpg(cls.uart.guest.pid, signal.SIGKILL)
        cls.uart.guest.wait()
        cls.tmp.cleanup()

    def call(self, cmd, timeout=20.0):
        return serialsh.run(self.tmp.name, cmd, timeout)

    def test_output_stderr_and_exit_code(self):
        self.assertEqual(self.call("echo hei; echo err >&2; exit 3"), (3, b"hei\nerr\n", ""))

    def test_a_last_line_without_a_newline(self):
        self.assertEqual(self.call("printf abc")[1], b"abc")
        self.assertEqual(self.call("true"), (0, b"", ""))

    def test_quotes_and_syntax_errors_stay_inside_the_command(self):
        self.assertEqual(self.call("""echo "it's" '$HOME'""")[1], b"it's $HOME\n")
        self.assertNotIn(self.call("if then")[0], (0, serialsh.RC_CHANNEL))
        self.assertEqual(self.call("echo a\necho b")[1], b"a\nb\n")

    def test_a_long_command_and_a_long_output(self):
        self.assertEqual(self.call("echo " + "a'b'" * 500)[1], b"ab" * 500 + b"\n")
        code, out, _ = self.call("yes 0123456789 | head -2000")
        self.assertEqual((code, len(out)), (0, 22000))

    def test_calls_do_not_see_each_other(self):
        self.call("cd /; KHX=1")
        self.assertNotEqual(self.call("echo $KHX$PWD")[1], b"1/\n")

    def test_a_timeout_is_124_and_frees_the_line(self):
        self.assertEqual(self.call("sleep 30", 1.0)[0], serialsh.RC_TIMEOUT)
        self.assertEqual(self.call("echo hei")[:2], (0, b"hei\n"))

    def test_no_line_is_125(self):
        self.assertEqual(serialsh.run("/nonexistent", "true")[0], serialsh.RC_CHANNEL)


if __name__ == "__main__":
    unittest.main()
