"""`wave.sh alloc --dry-run` claims nothing and writes nothing; without it the claims are taken."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WAVE_ENV = REPO / ".wave.env"
WAVE_SH = str(REPO / "scripts/dev/wave.sh")
ALLOC_SH = str(REPO / "scripts/dev/wave.d/alloc.sh")


def wave_env() -> bytes | None:
    return WAVE_ENV.read_bytes() if WAVE_ENV.exists() else None


class WaveAlloc(unittest.TestCase):
    """Against a stand-in for labhost: its own claims, a small registry, the repo's own kh-claim and scripts."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.box = Path(tmp.name)
        (self.box / "bin").mkdir()
        claim = self.box / "bin/kh-claim"
        claim.write_text(f'#!/bin/bash\nexec bash "{REPO}/scripts/lib/kh-claim.sh" "$@"\n')
        labrun = self.box / "labrun"
        labrun.write_text('#!/bin/bash\nexec bash "$@"\n')
        claim.chmod(0o755)
        labrun.chmod(0o755)
        registry = self.box / "repo/registry"
        (registry / "stations").mkdir(parents=True)
        station = {"stream": {"slot": 120}, "retronet": {"address": "10.99.0.10"}}
        (registry / "stations/one.json").write_text(json.dumps(station))
        (registry / "registry-v1.json").write_text((REPO / "registry/registry-v1.json").read_text())
        self.ledger = registry / "local.env"
        self.ledger.write_text('RETRONET_DHCP_RESERVATIONS="02:00:00:00:00:01=10.99.0.11"\n')
        (self.box / "repo/scripts").symlink_to(REPO / "scripts")

    def run_as(self, session: str, *command: str) -> subprocess.CompletedProcess[str]:
        env = {
            **os.environ,
            "PATH": f"{self.box}/bin:{os.environ['PATH']}",
            "KH_SESSION": session,
            "KH_CLAIMS_ROOT": str(self.box / "claims"),
            "KH_WAVE_REPO": str(self.box / "repo"),
            "KH_WAVE_LABRUN": str(self.box / "labrun"),
        }
        env.pop("KH_WAVE_STATE_DIR", None)
        return subprocess.run(command, env=env, capture_output=True, text=True, check=False)

    def dry_run(self) -> subprocess.CompletedProcess[str]:
        return self.run_as("wave-a", "bash", WAVE_SH, "alloc", "new", "--retronet", "--x11warp", "--dry-run")

    def claims(self) -> list[str]:
        root = self.box / "claims"
        return sorted(str(d.relative_to(root)) for d in root.glob("*/*"))

    def test_dry_run_leaves_no_trace(self) -> None:
        env, ledger = wave_env(), self.ledger.read_text()
        out = self.dry_run()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("WAVE_SLOT=121", out.stdout)
        self.assertIn("WAVE_RN_ADDRESS=10.99.0.12", out.stdout)
        self.assertIn("PLAN: claim slot 121", out.stderr)
        self.assertEqual(self.claims(), [])
        self.assertEqual(self.ledger.read_text(), ledger)
        self.assertEqual(wave_env(), env)

    def test_dry_run_names_the_holder(self) -> None:
        self.assertEqual(self.run_as("wave-b", "kh-claim", "take", "tap", "newrn0").returncode, 0)
        out = self.dry_run()
        self.assertEqual(out.returncode, 1)
        self.assertIn("tap newrn0 is held by someone else — wave-b", out.stderr)
        self.assertEqual(self.claims(), ["tap/newrn0"])

    def test_without_dry_run_the_claims_are_taken(self) -> None:
        out = self.run_as("wave-a", "bash", ALLOC_SH, "new", "wave-a", "0", "1", "1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(self.claims(), ["display/:21", "port/54121", "port/6021", "slot/121", "vmid/121"])
        again = self.dry_run()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("PLAN: slot 121 is already mine", again.stderr)


if __name__ == "__main__":
    unittest.main()
