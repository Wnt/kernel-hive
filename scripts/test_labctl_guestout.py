"""`labctl exec` prints a guest's text and shows its control characters."""

import os
import subprocess
import sys
import unittest

LABCTL_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "labctl.d")
sys.path.insert(0, LABCTL_D)

from guestout import Printable, split_raw  # noqa: E402


def show(*chunks):
    p = Printable()
    return "".join(p.feed(c) for c in chunks) + p.feed(b"", final=True)


class TestPrintable(unittest.TestCase):
    def test_text_is_unchanged(self):
        for s in ("uname\tSunOS 4.1.4\n", "C:\\>dir\r\nfile\r\n", "äö €\n", ""):
            self.assertEqual(show(s.encode()), s)

    def test_controls_are_shown(self):
        self.assertEqual(show(b"\x1b[2Jx\x07\x00\x7f"), "\\x1b[2Jx\\x07\\x00\\x7f")
        self.assertEqual(show("\x9b31m\u202e".encode()), "\\x9b31m\\u202e")

    def test_lone_cr_is_shown_and_crlf_is_not(self):
        self.assertEqual(show(b"ok\rno\r\n"), "ok\\x0dno\r\n")
        self.assertEqual(show(b"a\r", b"\nb\r"), "a\r\nb\\x0d")

    def test_split_and_invalid_utf8(self):
        self.assertEqual(show(b"\xc3", b"\xa4\xff\n"), "ä\\xff\n")


class TestRunPrintable(unittest.TestCase):
    def test_raw_flag(self):
        self.assertEqual(split_raw(["--raw", "t", "c"]), (True, ["t", "c"]))
        self.assertEqual(split_raw(["t", "--raw", "c"]), (True, ["t", "c"]))
        self.assertEqual(split_raw(["t", "c", "--raw"]), (False, ["t", "c", "--raw"]))

    def test_child_output_streams_and_exit_code(self):
        code = (
            "import sys, subprocess; sys.path.insert(0, sys.argv[1]); from guestout import run_printable\n"
            "def f():\n"
            "    print('own\\x1b')\n"
            "    sys.stdout.flush()\n"
            "    sub = 'import sys; print(chr(7)); sys.stderr.write(chr(27))'\n"
            "    subprocess.run([sys.executable, '-c', sub])\n"
            "    sys.exit(7)\n"
            "sys.exit(run_printable(f))\n"
        )
        r = subprocess.run([sys.executable, "-c", code, LABCTL_D], capture_output=True)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (7, b"own\\x1b\n\\x07\n", b"\\x1b"))


if __name__ == "__main__":
    unittest.main()
