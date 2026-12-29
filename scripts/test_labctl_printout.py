"""`labctl reset` takes the last visitor's paper away, as the museum's own reset does."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))

import guest  # noqa: E402


class TestPrintout(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.dir = os.path.join(tmp.name, "demo")
        os.mkdir(self.dir)
        self.paper = os.path.join(self.dir, "printer.png")
        self.write(os.path.join(self.dir, "station.env"), "SH_RESET_EMPTY=printer.png\n")

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def reset(self, says=""):
        done = subprocess.CompletedProcess([], 0, stdout=says, stderr="")
        conf = {"dir": self.dir, "qmp": "none", "reset_mode": "loadvm"}
        err = io.StringIO()
        with (
            mock.patch.object(guest, "tile_conf", return_value=conf),
            mock.patch.object(guest, "is_x11_tile", return_value=False),
            mock.patch.object(guest, "ensure_running"),
            mock.patch.object(guest, "hmp", return_value=done),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            guest.cmd_reset(["demo"])
        return err.getvalue()

    def test_the_paper_goes(self):
        self.write(self.paper, "A LETTER")
        self.assertEqual((self.reset(), self.read(self.paper)), ("", ""))

    def test_nothing_printed_yet(self):
        self.assertEqual(self.reset(), "")

    def test_a_link_is_not_followed(self):
        other = os.path.join(self.root, "other")
        self.write(other, "NOT PAPER")
        os.symlink(other, self.paper)
        self.assertIn("printer.png was not emptied", self.reset())
        self.assertEqual(self.read(other), "NOT PAPER")

    def test_a_reset_that_failed_keeps_the_paper(self):
        self.write(self.paper, "A LETTER")
        with self.assertRaises(SystemExit):
            self.reset("Error: no such snapshot")
        self.assertEqual(self.read(self.paper), "A LETTER")


if __name__ == "__main__":
    unittest.main()
