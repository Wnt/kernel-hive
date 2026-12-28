"""kh-viewers must never say "free" while a visitor is there (scripts/labctl.d/viewers.py)."""

import os
import pathlib
import sys
import tempfile
import time
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "labctl.d"))
import viewers  # noqa: E402

CAME, LEFT = "[transport] SESSION_ACCEPTED addr=x", "[transport] SESSION_ENDED streams=one"
FRESH, QUIET = "[streamhost] tile=a", "[idle] no sessions for 60s -> guest paused"
RTC = "[webrtc-bridge] WebRTC session lease started"


class Viewers(unittest.TestCase):
    def test_every_end_is_paired_with_a_start(self):
        for lines, busy in [
            # 2026-12-28, freebsd411: one browser, two connections, one closed. The last
            # line is an end, and the visitor stayed for six minutes more.
            ([FRESH, CAME, CAME, LEFT], True),
            ([FRESH, CAME, LEFT], False),
            ([CAME, FRESH], False),
            ([CAME, QUIET], False),
            ([CAME, LEFT], None),
            ([RTC, CAME, LEFT], True),
        ]:
            self.assertIs(viewers.busy_from(reversed(lines)), busy, lines)

    def say(self, connected, left=None, name="a"):
        with tempfile.TemporaryDirectory() as stations:
            os.mkdir(os.path.join(stations, "a"))
            with (
                unittest.mock.patch.object(viewers, "session_activity", return_value=connected),
                unittest.mock.patch.object(viewers, "last_left", return_value=left),
            ):
                return viewers.verdict(name, stations)

    def test_only_a_known_empty_station_is_free(self):
        self.assertEqual(self.say(False), "free a")
        self.assertIn("connected", self.say(True))
        self.assertIn("left 30 s ago", self.say(False, 30))
        self.assertTrue(self.say(None).startswith("BUSY a"))
        self.assertTrue(self.say(False, name="b").startswith("BUSY b: no such station"))

    def test_a_journal_that_fails_is_not_an_empty_station(self):
        with unittest.mock.patch.object(viewers.subprocess, "Popen", side_effect=OSError):
            self.assertIsNone(viewers.session_activity("a"))

    def test_a_fresh_wake_lease_is_work(self):
        with tempfile.TemporaryDirectory() as wake:
            lease = pathlib.Path(wake) / "a.lease"
            self.assertFalse(viewers.at_work("a", wake))
            lease.touch()
            self.assertTrue(viewers.at_work("a", wake))
            os.utime(lease, (time.time() - 100, time.time() - 100))
            self.assertFalse(viewers.at_work("a", wake))


if __name__ == "__main__":
    unittest.main()
