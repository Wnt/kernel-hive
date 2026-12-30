"""scripts/lint/ruff-pinned.sh: the right version wherever it is, never another one, and no silent skip."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "lint" / "ruff-pinned.sh"


class TestRuffPinned(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def fake(self, where: str, version: str) -> Path:
        path = self.home / where / "ruff"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"#!/bin/sh\necho 'ruff {version}'\n")
        path.chmod(0o755)
        return path

    def run_it(self) -> subprocess.CompletedProcess[str]:
        env = {
            "HOME": str(self.home),
            "PATH": f"{self.home}/path:{os.defpath}",
            "KH_RUFF_PIN": "9.9.9",
            "PIP_NO_INDEX": "1",
            "UV_OFFLINE": "1",
        }
        return subprocess.run([str(SCRIPT)], env=env, capture_output=True, text=True)

    def test_the_right_version_outside_the_path_wins_over_another_one_in_it(self):
        self.fake("path", "9.9.8")
        good = self.fake(".local/bin", "9.9.9")
        done = self.run_it()
        self.assertEqual((done.returncode, done.stdout.strip()), (0, str(good)))

    def test_none_to_be_had_is_a_failure_that_says_so(self):
        self.fake("path", "9.9.8")
        done = self.run_it()
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("could not get ruff 9.9.9", done.stderr)


if __name__ == "__main__":
    unittest.main()
