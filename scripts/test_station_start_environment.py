"""A station's emulator does not inherit the daemon's stream-ticket key."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "streamhost" / "scripts"


class StartEnvironmentTest(unittest.TestCase):
    def test_the_launcher_sees_station_settings_but_no_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "st").mkdir()
            seen = root / "seen"
            launcher = root / "st" / "qemu-streamhost.sh"
            launcher.write_text(f'#!/bin/bash\nenv >"{seen}"\n')
            launcher.chmod(0o755)
            env = {
                "PATH": "/usr/bin:/bin",
                "STREAMHOST_TILES_DIR": tmp,
                "SH_SESSION_KEY": "k",
                "SH_FPS": "30",
            }
            command = ["bash", str(SCRIPTS / "ensure-station-qemu.sh"), "st"]
            subprocess.run(command, env=env, capture_output=True, check=False)
            names = {line.partition("=")[0] for line in seen.read_text().splitlines()}
            self.assertIn("SH_FPS", names)
            self.assertNotIn("SH_SESSION_KEY", names)

    def test_every_start_script_drops_it(self) -> None:
        for name in ("ensure-station-qemu.sh", "ensure-station-x11.sh"):
            text = (SCRIPTS / name).read_text()
            self.assertLess(text.index("unset SH_SESSION_KEY"), text.index("systemd-run --scope"), name)


if __name__ == "__main__":
    unittest.main()
