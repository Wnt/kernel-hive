"""vmsexec.py against a stand-in for ssh: the quoting, the status, the open stdin, the faults."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "labctl.d"))
import vmsexec

# Prints what the guest would: the output, an empty line, the marker and $STATUS. It waits
# a moment first and says so if its stdin has ended by then.
FAKE = """
import re, select, sys, time
time.sleep(0.2)
if select.select([sys.stdin], [], [], 0)[0]: print("STDIN ENDED")
mark = re.search(r'"(KHX_[0-9A-F]+_)"$', sys.argv[1])[1]
sys.stdout.write("\\r\\nkhok\\r\\n\\r\\n" + mark + "%s\\r\\n")
"""


def call(status: str, cmd: str = "SHOW TIME", timeout: float = 20.0):
    return vmsexec.run([sys.executable, "-c", FAKE.replace("%s", status)], cmd, timeout)


class VmsExec(unittest.TestCase):
    def test_success_is_odd(self):
        self.assertEqual(call("%X00000001"), (0, b"khok\r\n", ""))

    def test_failure_is_the_low_byte(self):
        self.assertEqual(call("%X1000002C"), (44, b"khok\r\n", "VMS status %X1000002C"))

    def test_reserved_codes_are_not_used(self):
        self.assertEqual([vmsexec.exit_code(s) for s in (0, 124, 0x100, 3)], [1, 1, 1, 0])

    def test_quotes_are_doubled(self):
        self.assertEqual(vmsexec.remote('WRITE X "a"', "M"), '@SYS$MANAGER:KH_EXEC "WRITE X ""a""" "M"')

    def test_no_marker_is_a_channel_fault(self):
        self.assertEqual(call("")[0], 125)

    def test_timeout(self):
        self.assertEqual(call("%X00000001", timeout=0.05)[0], 124)

    def test_one_line_only(self):
        self.assertEqual(call("%X00000001", "a\nb")[0], 125)


if __name__ == "__main__":
    unittest.main()
