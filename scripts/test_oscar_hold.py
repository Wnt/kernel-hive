"""The relay that keeps a sleeping station's ICQ connection: bytes, order and endings."""

import os
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

RELAY = Path(__file__).resolve().parent / "retronet/oscarhold/oscar_hold.py"


def free_port() -> int:
    with socket.create_server(("127.0.0.1", 0)) as s:
        return s.getsockname()[1]


class Relay(unittest.TestCase):
    def setUp(self):
        self.server = socket.create_server(("127.0.0.1", 0))
        self.server.settimeout(5)
        self.addCleanup(self.server.close)
        self.port = free_port()
        env = {
            **os.environ,
            "OSCAR_HOLD_PORT": str(self.port),
            "OSCAR_HOLD_SERVER": f"127.0.0.1:{self.server.getsockname()[1]}",
        }
        self.relay = subprocess.Popen([sys.executable, str(RELAY)], env=env, stdout=subprocess.DEVNULL)
        self.addCleanup(self.relay.wait)
        self.addCleanup(self.relay.terminate)

    def pair(self):
        for _ in range(100):
            try:
                machine = socket.create_connection(("127.0.0.1", self.port), 5)
                break
            except ConnectionRefusedError:
                time.sleep(0.05)
        far, _ = self.server.accept()
        far.settimeout(5)
        self.addCleanup(machine.close)
        self.addCleanup(far.close)
        return machine, far

    def test_both_ways_and_the_last_words_of_the_server(self):
        machine, far = self.pair()
        machine.sendall(b"hi")
        self.assertEqual(far.recv(9), b"hi")
        far.sendall(b"bye")
        far.close()
        self.assertEqual(machine.recv(9), b"bye")
        self.assertEqual(machine.recv(9), b"")

    def test_the_server_learns_that_the_machine_left(self):
        machine, far = self.pair()
        machine.close()
        self.assertEqual(far.recv(9), b"")


if __name__ == "__main__":
    unittest.main()
