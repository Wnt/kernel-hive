"""streamhost/stations/openvms/pause-follow.py against two QMP servers of the test's own."""

import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "streamhost", "stations", "openvms", "pause-follow.py")


class FakeQemu:
    """Serves one QMP client at a time, as QEMU does, and remembers its state."""

    def __init__(self, path):
        self.running, self.client = True, None
        self.server = socket.socket(socket.AF_UNIX)
        self.server.bind(path)
        self.server.listen(4)
        threading.Thread(target=self.serve, daemon=True).start()

    def send(self, message):
        self.client.sendall(json.dumps(message).encode() + b"\r\n")

    def serve(self):
        while True:
            try:
                self.client, _ = self.server.accept()
            except OSError:
                return
            with self.client, self.client.makefile("rb") as lines:
                self.send({"QMP": {}})
                for line in lines:
                    name = json.loads(line)["execute"]
                    if name in ("stop", "cont"):
                        self.running = name == "cont"
                        self.send({"event": "RESUME" if self.running else "STOP"})
                    self.send({"return": {"running": self.running} if name == "query-status" else {}})

    def change(self, running):
        self.running = running
        self.send({"event": "RESUME" if running else "STOP"})


class PauseFollow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        paths = [os.path.join(tmp.name, name) for name in ("display", "vms")]
        self.display, self.vms = (FakeQemu(p) for p in paths)
        for fake in (self.display, self.vms):
            self.addCleanup(fake.server.close)
        self.tool = subprocess.Popen([sys.executable, "-I", TOOL, *paths], stdout=subprocess.DEVNULL)
        self.addCleanup(self.tool.wait)
        self.addCleanup(self.tool.kill)
        self.until(lambda: self.display.client is not None and self.vms.client is not None)
        time.sleep(0.2)

    def until(self, condition, seconds=3.0):
        end = time.monotonic() + seconds
        while not condition():
            self.assertLess(time.monotonic(), end, "nothing happened")
            time.sleep(0.01)

    def test_the_machine_stops_and_runs_with_its_display(self):
        for running in (False, True, False, True):
            self.display.change(running)
            self.until(lambda want=running: self.vms.running == want)

    def test_a_difference_is_repaired_without_an_event(self):
        self.vms.running = False
        self.until(lambda: self.vms.running, seconds=8.0)

    def test_the_machine_is_left_running_when_the_follower_ends(self):
        self.display.change(False)
        self.until(lambda: not self.vms.running)
        self.tool.send_signal(signal.SIGTERM)
        self.until(lambda: self.vms.running)


if __name__ == "__main__":
    unittest.main()
