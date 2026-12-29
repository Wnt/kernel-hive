"""exec_kind sh_tcp end to end: the real guest script behind a real socket."""

import os
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))
import shexec  # noqa: E402

AGENT = os.path.join(HERE, "..", "streamhost", "guest-agents", "unix-inetd", "kh-exec.sh")


class Inetd(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


class TestShExec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        script = os.path.join(cls.tmp.name, "kh-exec")
        with open(AGENT) as src, open(script, "w") as dst:
            dst.write(src.read().replace("@TOKEN@", "tok"))

        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                fd = self.request.fileno()
                subprocess.run(["/bin/sh", script], stdin=fd, stdout=fd, stderr=fd, check=False)

        cls.srv = Inetd(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def call(self, cmd, token="tok", timeout=20.0):
        return shexec.run("127.0.0.1", self.srv.server_address[1], token, cmd, timeout)

    def test_output_and_exit_code(self):
        self.assertEqual(self.call("echo hei; exit 3"), (3, b"hei\n", ""))

    def test_output_is_byte_exact(self):
        self.assertEqual(self.call("printf abc")[1], b"abc")
        self.assertEqual(self.call("printf 'a\\n\\n'")[1], b"a\n\n")
        self.assertEqual(self.call("true"), (0, b"", ""))

    def test_stderr_is_captured(self):
        code, out, _ = self.call("ls /no-such-file")
        self.assertNotEqual(code, 0)
        self.assertIn(b"no-such-file", out)

    def test_quotes_and_syntax_errors_stay_inside_the_command(self):
        self.assertEqual(self.call("""echo "it's" '$HOME'""")[1], b"it's $HOME\n")
        code, _, diag = self.call("if then")
        self.assertNotIn(code, (0, shexec.RC_CHANNEL))
        self.assertEqual(diag, "")

    def test_long_output(self):
        code, out, _ = self.call("yes 0123456789 | head -30000")
        self.assertEqual((code, len(out)), (0, 330000))

    def test_a_background_child_does_not_hold_the_call(self):
        self.assertEqual(self.call("sleep 15 & echo now", timeout=5), (0, b"now\n", ""))

    def test_timeout_is_124(self):
        self.assertEqual(self.call("sleep 4", timeout=1)[0], shexec.RC_TIMEOUT)

    def test_wrong_token_never_reaches_a_shell(self):
        old, shexec.CONNECT_TIMEOUT = shexec.CONNECT_TIMEOUT, 1.0
        try:
            code, out, diag = self.call("id", token="nope")
        finally:
            shexec.CONNECT_TIMEOUT = old
        self.assertEqual((code, out), (shexec.RC_CHANNEL, b""))
        self.assertIn("token", diag)


class LineAgent(socketserver.StreamRequestHandler):
    """What guest-agents/os2/khexec.c does with a call."""

    def handle(self):
        if self.rfile.readline() != b"tok\n":
            return
        self.wfile.write(b"KHX1\n")
        mark, _, cmd = self.rfile.readline().rstrip(b"\n").partition(b" ")
        self.wfile.write(b"ran " + cmd + b"\r\n\n" + mark + b"3\n")


class TestLineFrame(unittest.TestCase):
    def test_one_line_in_and_the_code_out(self):
        with Inetd(("127.0.0.1", 0), LineAgent) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            port = srv.server_address[1]
            got = shexec.run("127.0.0.1", port, "tok", """echo "it's" $x""", 5, shexec.line_frame)
            self.assertEqual(got, (3, b"""ran echo "it's" $x\r\n""", ""))
            self.assertEqual(shexec.run("127.0.0.1", port, "tok", "a\nb", 5, shexec.line_frame)[0], 125)
            srv.shutdown()


class TestToken(unittest.TestCase):
    def test_token_is_read_by_station_name(self):
        with tempfile.NamedTemporaryFile("w", suffix=".env") as fh:
            fh.write("EXEC_TOKEN_OS2=x\nEXEC_TOKEN_NETBSD14='abc'\n")
            fh.flush()
            self.assertEqual(shexec.token_for("netbsd14", fh.name), "abc")
            with self.assertRaises(shexec.ChannelError):
                shexec.token_for("nt4", fh.name)


if __name__ == "__main__":
    unittest.main()
