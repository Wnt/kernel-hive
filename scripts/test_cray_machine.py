"""The Cray's keeper (scripts/cray/cray-machine.py) never waits for a terminal, and
`labctl health` sees a machine that hangs behind terminals that stream well."""

import importlib.util
import json
import os
import socket
import sys
import tempfile
import threading
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))

from health import machine_error  # noqa: E402

spec = importlib.util.spec_from_file_location("cray_machine", os.path.join(HERE, "cray", "cray-machine.py"))
cray = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cray)


class Screen:
    """As much of pyte's screen as the keeper reads: one cell that never changes."""

    cell = types.SimpleNamespace(data="A", bold=False, reverse=False)
    cursor = types.SimpleNamespace(x=0, y=0)
    display = ["A"]

    def __init__(self, cols, rows):
        self.buffer = [[self.cell] * cols] * rows


class ByteStream:
    def __init__(self, screen):
        pass

    def feed(self, data):
        pass


PYTE = types.SimpleNamespace(Screen=Screen, ByteStream=ByteStream)


def within(secs, work):
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(secs)
    return not t.is_alive()


def drain(sock):
    out = b""
    sock.settimeout(0.3)
    try:
        while True:
            out += sock.recv(65536)
    except TimeoutError:
        return out


class Terminals(unittest.TestCase):
    def setUp(self):
        self.console = cray.Console(PYTE)
        self.handle = cray.Machine.terminal(types.SimpleNamespace(ready=False), self.console)

    def join(self):
        ours, theirs = socket.socketpair(socket.AF_UNIX)
        n = len(self.console.terminals)
        threading.Thread(target=self.handle, args=(theirs,), daemon=True).start()
        while len(self.console.terminals) == n:
            time.sleep(0.01)
        self.addCleanup(ours.close)
        ours.sendall(b"\0")
        while not self.console.pulse:
            time.sleep(0.01)
        return ours

    def flood(self):
        for _ in range(20000):
            self.console.show(b"x")  # small writes fill a unix socket soonest

    def test_a_stopped_terminal_does_not_hold_the_machine(self):
        self.join()  # reads nothing, though its last heartbeat is fresh
        self.assertTrue(within(20, self.flood), "the line waits for a terminal")
        self.assertTrue(within(2, self.console.text), "the console's lock is held")
        self.assertTrue(within(2, self.console.redraw), "the machine's start waits")

    def test_it_gets_the_picture_when_it_wakes(self):
        t = self.join()
        self.flood()
        drain(t)
        self.console.show(b"lost")
        self.assertNotIn(b"lost", drain(t))
        t.sendall(b"\0")
        self.assertTrue(drain(t).startswith(b"\x1b[0m\x1b[2J"))
        self.console.show(b"new")
        self.assertEqual(drain(t), b"new")

    def test_another_terminal_goes_on(self):
        self.join()
        self.flood()
        other = self.join()
        drain(other)
        self.console.show(b"new")
        self.assertEqual(drain(other), b"new")

    def test_a_terminal_that_leaves(self):
        self.join().close()
        end = time.time() + 5
        while self.console.terminals and time.time() < end:
            time.sleep(0.01)
        self.assertEqual(self.console.terminals, [])


class Health(unittest.TestCase):
    def ask(self, answer):
        with tempfile.TemporaryDirectory() as d, socket.socket(socket.AF_UNIX) as srv:
            srv.bind(os.path.join(d, "ctl.sock"))
            srv.listen(1)

            def serve():
                c, _ = srv.accept()
                c.recv(100)
                c.sendall(answer)
                c.close()

            threading.Thread(target=serve, daemon=True).start()
            return machine_error({"CRAY_CONSOLE": "kernel", "CRAY_RUN": d})

    def test_only_the_cray_is_asked(self):
        self.assertIsNone(machine_error({"SH_STATION": "beos"}))

    def test_states(self):
        self.assertIsNone(self.ask(json.dumps({"ready": True, "starting_s": 0}).encode() + b"\n"))
        self.assertIsNone(self.ask(b'{"ready": false, "starting_s": 40}\n'))
        self.assertIn("starting", self.ask(b'{"ready": false, "starting_s": 1500}\n'))
        self.assertIn("does not answer", self.ask(b""))

    def test_no_keeper(self):
        self.assertIn("does not answer", machine_error({"CRAY_CONSOLE": "kernel", "CRAY_RUN": "/nonexistent"}))


if __name__ == "__main__":
    unittest.main()
