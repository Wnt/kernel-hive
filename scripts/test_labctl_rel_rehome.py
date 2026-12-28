"""`labctl reset` tells a relative-pointer daemon that loadvm moved the cursor,
and never signals a daemon that would die of it (SIGUSR2's default action).
The museum's own reset (serve/reset-tile.sh) decides by the same rule."""

import os
import re
import subprocess
import sys
import tempfile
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


class TestWhichStations(unittest.TestCase):
    # station.env, and whether its daemon drives a relative mouse
    STATIONS = (
        ("SH_INPUT_BACKEND=dbus-rel\n", True),
        ("SH_POINTER=rel\n", True),  # qnx, chokanji, msdoswin1: they were never told
        ("SH_POINTER=rel\nSH_INPUT_BACKEND=dbus\n", True),
        ("SH_POINTER=abs\n", False),
        ("SH_INPUT_BACKEND=dbus-rel\nSH_INPUT_BACKEND=ramabs\n", False),  # oberon: the last line counts
        ("SH_POINTER=rel\nSH_INPUT_BACKEND=gallery-hid\n", False),
        ("", False),
    )

    def test_both_resets_agree(self):
        with open(os.path.join(HERE, "serve", "reset-tile.sh")) as f:
            script = f.read()
        rule = re.search(r"^envval\(\).*?\n", script, re.M).group(0)
        rule += re.search(r"^relative_pointer\(\) \{\n.*?^\}\n", script, re.M | re.S).group(0)
        for text, relative in self.STATIONS:
            with self.subTest(text), tempfile.NamedTemporaryFile("w", suffix=".env") as env:
                env.write(text)
                env.flush()
                self.assertEqual(guest.relative_pointer(guest.read_env(env.name)), relative)
                shell = subprocess.run(["bash", "-c", rule + "relative_pointer"], env={**os.environ, "ENVF": env.name})
                self.assertEqual(shell.returncode == 0, relative)


if __name__ == "__main__":
    unittest.main()
