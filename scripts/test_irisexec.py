"""exec_kind iris_serial against a stand-in console: Iris's telnet listener, a
getty that asks for a login and a terminal, root's csh, then a real /bin/sh on a
pseudo-terminal."""

import contextlib
import fcntl
import os
import re
import select
import socket
import subprocess
import sys
import tempfile
import termios
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))
import irisexec  # noqa: E402

HANDSHAKE = b"\xff\xfb\x01\xff\xfb\x03\xff\xfb\x00\xff\xfd\x00"


class FakeConsole(threading.Thread):
    """One serial line. Like the real one it outlives its clients."""

    def __init__(self, password=None, deaf=0, shell="/bin/sh"):
        super().__init__(daemon=True)
        self.password, self.deaf, self.shell = password, deaf, shell
        self.srv = socket.create_server(("127.0.0.1", 0))
        self.port = self.srv.getsockname()[1]
        self.state, self.typed, self.logins = "login", b"", 0
        self.master = self.proc = self.client = None

    def say(self, data):
        if self.client:
            with contextlib.suppress(OSError):
                self.client.sendall(data.replace(b"\xff", b"\xff\xff"))

    def prompt(self):
        self.say(b"\r\n\n" + b"IRIS console login: ")

    def run(self):
        while True:
            fds = [self.srv] + [f for f in (self.client, self.master) if f is not None]
            for fd in select.select(fds, [], [], 0.1)[0]:
                if fd is self.srv:
                    self.client = self.srv.accept()[0]
                    self.client.sendall(HANDSHAKE)
                elif fd is self.client:
                    try:
                        data = fd.recv(4096)
                    except OSError:
                        data = b""
                    if not data:
                        self.client.close()
                        self.client = None
                        break
                    self.feed(data)
                elif fd is self.master:
                    try:
                        data = os.read(fd, 4096)
                    except OSError:
                        data = b""
                    if not data:
                        self.hang_up()
                        break
                    self.say(data)
            if self.proc and self.proc.poll() is not None and not select.select([self.master], [], [], 0)[0]:
                self.hang_up()

    def hang_up(self):
        os.close(self.master)
        self.proc.wait()
        self.master = self.proc = None
        self.state = "login"
        self.prompt()

    def feed(self, data):
        if self.master is not None:
            os.write(self.master, data)
            return
        for byte in data:
            if byte != 13:
                self.typed += bytes([byte])
                if self.state != "password":
                    self.say(bytes([byte]))
                continue
            line, self.typed = self.typed.decode("latin1"), b""
            self.say(b"\r\n")
            self.enter(line)

    def enter(self, line):
        if self.state == "login":
            if self.deaf:
                self.deaf -= 1
            elif line != "root":
                self.prompt()
            elif self.password is not None:
                self.state = "password"
                self.say(b"Password:")
            else:
                self.welcome()
        elif self.state == "password":
            if line == self.password:
                self.welcome()
            else:
                self.state = "login"
                self.say(b"Login incorrect\r\n")
                self.prompt()
        elif self.state == "term":
            self.state = "csh"
            self.say(b"IRIS 1# ")
        elif line.startswith("exec "):
            self.spawn()
        elif line == "exit":
            self.state = "login"
            self.prompt()
        else:
            self.say((b"Variable syntax.\r\n" if "$?" in line else b"") + b"IRIS 2# ")

    def welcome(self):
        self.logins += 1
        self.state = "term"
        self.say(b"IRIX Release 6.5\r\nLast login: ")
        time.sleep(0.2)  # the line may stop anywhere, and this looks like a prompt
        self.say(b"Sun Dec 27\r\n### a line of the day # \r\nTERM = (vt100) ")

    def spawn(self):
        self.state = "sh"
        self.master, slave = os.openpty()

        def session():
            os.setsid()
            fcntl.ioctl(0, termios.TIOCSCTTY, 0)

        env = {"PATH": os.environ["PATH"], "PS1": "# ", "HOME": "/nonexistent"}
        self.proc = subprocess.Popen(
            [self.shell, "-i"], stdin=slave, stdout=slave, stderr=slave, env=env, preexec_fn=session
        )
        os.close(slave)


class TestIrisExec(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.set(LOCK_DIR=tmp.name, HISTORY=os.path.join(tmp.name, "history"), QUIET=0.15)

    def set(self, **values):
        for name, value in values.items():
            self.addCleanup(setattr, irisexec, name, getattr(irisexec, name))
            setattr(irisexec, name, value)

    def console(self, **kw):
        con = FakeConsole(**kw)
        con.start()
        return con

    def call(self, con, cmd, timeout=20.0):
        def dial(_dir, port):
            return socket.create_connection(("127.0.0.1", port), 5)

        return irisexec.run(self.dir, con.port, "root", cmd, timeout, dial)

    def test_calls_in_a_row_are_logins_of_their_own(self):
        con = self.console()
        self.assertEqual(self.call(con, "echo hei; exit 3"), (3, b"hei\n", ""))
        self.assertEqual(self.call(con, "cd /; ls /no-such-file")[0] != 0, True)
        self.assertEqual(self.call(con, """echo "it's" '$HOME' a!b"""), (0, b"it's $HOME a!b\n", ""))
        self.assertEqual(con.logins, 3)
        self.assertEqual(con.state, "login")

    def test_output_is_byte_exact(self):
        con = self.console()
        self.assertEqual(self.call(con, "printf 'a\\tb\\n\\n'; printf '\\377\\376x'")[1], b"a\tb\n\n\xff\xfex")

    def test_stderr_syntax_errors_and_many_lines(self):
        con = self.console()
        self.assertIn(b"no-such-file", self.call(con, "ls /no-such-file")[1])
        code, _, diag = self.call(con, "if then")
        self.assertNotIn(code, (0, irisexec.RC_CHANNEL))
        self.assertEqual(diag, "")
        self.assertEqual(self.call(con, "echo a\necho b"), (0, b"a\nb\n", ""))

    def test_long_command_and_long_output(self):
        con = self.console()
        word = "x" * 2000
        self.assertEqual(self.call(con, "echo " + word)[1], word.encode() + b"\n")
        code, out, _ = self.call(con, "yes 0123456789 | head -3000")
        self.assertEqual((code, len(out)), (0, 33000))

    @unittest.skipUnless(os.path.exists("/bin/ksh"), "IRIX 6.5's /bin/sh is a ksh; this host has none")
    def test_a_korn_shell_leaves_no_history(self):
        con = self.console(shell="/bin/ksh")
        self.assertEqual(self.call(con, "sleep 15 & echo hei; exit 3"), (3, b"hei\n", ""))
        code, out, _ = self.call(con, "echo first; sleep 30", timeout=2)
        self.assertEqual((code, out), (irisexec.RC_TIMEOUT, b"first\n"))
        self.assertEqual(self.call(con, "echo next"), (0, b"next\n", ""))
        self.assertFalse(os.path.exists(irisexec.HISTORY))

    def test_a_background_child_does_not_hold_the_call(self):
        self.assertEqual(self.call(self.console(), "sleep 15 & echo now")[:2], (0, b"now\n"))

    def test_timeout_is_124_and_frees_the_line(self):
        con = self.console()
        code, out, diag = self.call(con, "echo first; sleep 30", timeout=2)
        self.assertEqual((code, out), (irisexec.RC_TIMEOUT, b"first\n"))
        self.assertIn("interrupted", diag)
        self.assertEqual(self.call(con, "echo next"), (0, b"next\n", ""))

    def test_a_session_left_behind_is_ended_first(self):
        con = self.console()
        con.spawn()
        self.assertEqual(self.call(con, "echo ok"), (0, b"ok\n", ""))
        self.assertEqual(con.logins, 1)

    def test_a_slow_first_answer(self):
        self.assertEqual(self.call(self.console(deaf=1), "echo ok"), (0, b"ok\n", ""))

    def test_password_from_the_station_dir(self):
        con = self.console(password="harjoitus")
        code, out, diag = self.call(con, "echo ok")
        self.assertEqual((code, out), (irisexec.RC_CHANNEL, b""))
        self.assertIn("refused", diag)
        with open(os.path.join(self.dir, "serial-exec.passwd"), "w") as fh:
            fh.write("harjoitus\n")
        self.assertEqual(self.call(con, "echo ok"), (0, b"ok\n", ""))

    def test_no_getty_is_125(self):
        self.set(PROMPT_WAIT=1.0)
        code, out, diag = self.call(self.console(deaf=99), "echo ok")
        self.assertEqual((code, out), (irisexec.RC_CHANNEL, b""))
        self.assertIn("login prompt", diag)

    def test_control_characters_are_refused(self):
        self.assertEqual(self.call(self.console(), "echo \x03")[0], irisexec.RC_CHANNEL)

    def test_one_client_at_a_time(self):
        self.set(LOCK_WAIT=0.3)
        with irisexec.one_client(self.dir):
            code, _, diag = self.call(self.console(), "echo ok")
        self.assertEqual(code, irisexec.RC_CHANNEL)
        self.assertIn("another labctl exec", diag)
        self.set(LOCK_WAIT=30.0)
        con, got = self.console(), []
        calls = [threading.Thread(target=lambda i=i: got.append((i, self.call(con, f"echo {i}")))) for i in (1, 2)]
        for t in calls:
            t.start()
        for t in calls:
            t.join()
        self.assertEqual(sorted(got), [(i, (0, b"%d\n" % i, "")) for i in (1, 2)])

    def test_no_emulator_is_125(self):
        code, _, diag = irisexec.run(self.dir, 8880, "root", "echo ok")
        self.assertEqual(code, irisexec.RC_CHANNEL)
        self.assertIn("mame.pid", diag)


@unittest.skipUnless(sys.platform == "linux" and os.geteuid() == 0, "needs root and Linux's network namespaces")
class TestNamespace(unittest.TestCase):
    """The way in: a console that listens on another namespace's loopback."""

    CHILD = """
import fcntl, os, socket, struct, sys, time
sys.path.insert(0, sys.argv[1])
os.unshare(os.CLONE_NEWNET)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    fcntl.ioctl(s, 0x8914, struct.pack("16sh14x", b"lo", 1))  # SIOCSIFFLAGS, IFF_UP
import test_irisexec
con = test_irisexec.FakeConsole()
con.start()
print(con.port, flush=True)
time.sleep(120)
"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        for name, value in (("LOCK_DIR", tmp.name), ("HISTORY", tmp.name + "/history"), ("QUIET", 0.15)):
            self.addCleanup(setattr, irisexec, name, getattr(irisexec, name))
            setattr(irisexec, name, value)
        self.child = subprocess.Popen([sys.executable, "-c", self.CHILD, HERE], stdout=subprocess.PIPE, text=True)
        self.addCleanup(self.child.stdout.close)
        self.addCleanup(self.child.wait)
        self.addCleanup(self.child.kill)
        self.port = int(self.child.stdout.readline())

    def pidfile(self, pid):
        with open(os.path.join(self.dir, "mame.pid"), "w") as fh:
            fh.write(f"{pid}\n")

    def test_a_command_goes_in_and_we_come_back_out(self):
        self.pidfile(self.child.pid)
        before = os.readlink("/proc/self/ns/net")
        self.assertEqual(irisexec.run(self.dir, self.port, "root", "echo in; exit 3"), (3, b"in\n", ""))
        self.assertEqual(os.readlink("/proc/self/ns/net"), before)
        held = irisexec.connect(self.dir, self.port)
        with held:
            code, _, diag = irisexec.run(self.dir, self.port, "root", "echo in")
        self.assertEqual(code, irisexec.RC_CHANNEL)
        self.assertIn("another client", diag)

    def test_our_own_namespace_is_refused(self):
        self.pidfile(os.getpid())
        code, _, diag = irisexec.run(self.dir, self.port, "root", "echo in")
        self.assertEqual(code, irisexec.RC_CHANNEL)
        self.assertIn("stale", diag)


class TestTelnet(unittest.TestCase):
    def test_sequences_cut_anywhere(self):
        ours, theirs = socket.socketpair()
        with ours, theirs:
            con = irisexec.Console(ours)
            for byte in HANDSHAKE + b"a\xff\xffb\xff\xff\xff\xfb\x01c":
                theirs.sendall(bytes([byte]))
                con.pump(1)
            self.assertEqual(bytes(con.buf), b"a\xffb\xffc")


class TestParse(unittest.TestCase):
    def test_cr_lf_is_folded_only_when_the_line_adds_it(self):
        self.assertEqual(irisexec.parse(b"KHBm\r\na\r\n\r\nKHEm0.", "m"), (b"a\n", 0))
        self.assertEqual(irisexec.parse(b"KHBm\na\r\n\nKHEm7.", "m"), (b"a\r\n", 7))
        self.assertEqual(irisexec.parse(b"KHBm\npart", "m"), (b"part", None))
        self.assertFalse(re.search(r"KHBm|KHEm", irisexec.frame("true", "m")))


if __name__ == "__main__":
    unittest.main()
