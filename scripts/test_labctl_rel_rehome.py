"""`labctl reset` tells a relative-pointer daemon that loadvm moved the cursor,
and never signals a daemon that would die of it (SIGUSR2's default action)."""

import os
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))

import guest  # noqa: E402

WAITER = "import signal,sys; {arm}; print('up', flush=True); sys.stdin.read()"
HANDLES = "signal.signal(signal.SIGUSR2, lambda *a: print('rehomed', flush=True))"


class TestRehome(unittest.TestCase):
    def rehome(self, arm):
        p = subprocess.Popen(
            [sys.executable, "-c", WAITER.format(arm=arm)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )
        self.assertEqual(p.stdout.readline().strip(), "up")
        shown = subprocess.CompletedProcess([], 0, stdout=f"{p.pid}\n", stderr="")
        with mock.patch.object(guest.subprocess, "run", return_value=shown):
            sent = guest.rehome_pointer_bridge("aux")
        said = p.stdout.readline().strip() if sent else ""
        p.communicate("")
        return sent, said, p.returncode

    def test_a_listening_daemon_is_told(self):
        self.assertEqual(self.rehome(HANDLES), (True, "rehomed", 0))

    def test_a_daemon_without_the_handler_survives(self):
        self.assertEqual(self.rehome("pass"), (False, "", 0))


if __name__ == "__main__":
    unittest.main()
