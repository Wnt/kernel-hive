"""An emulator sends the machine's own pixels: the hall draws the tube (docs/lab/ADD-NEW-OS-PLAYBOOK.md).

VICE turns its CRT filter on by itself, so every VICE station must turn it off
for each video chip it shows.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

STATIONS = Path(__file__).resolve().parent.parent / "streamhost" / "stations"

# Still to do: its own change turns the filter off, and takes the name from here.
PENDING = {"cbm8032"}


class CleanEmulatorPicture(unittest.TestCase):
    def test_vice_draws_without_its_crt_filter(self) -> None:
        checked = 0
        for fixture in sorted(STATIONS.glob("*/station.env.fixture")):
            if fixture.parent.name in PENDING:
                continue
            for args in re.findall(r"^VICE_NATIVE_ARGS=(.*)$", fixture.read_text(), re.M):
                checked += 1
                with self.subTest(station=fixture.parent.name):
                    self.assertRegex(args, r"-(VICII|VDC|VIC|TED|CRTC)filter 0\b")
                    self.assertNotRegex(args, r"-\w+filter [1-9]")
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()
