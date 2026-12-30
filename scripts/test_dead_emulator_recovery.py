#!/usr/bin/env python3
"""A reset of a paused guest, and the start of a station whose emulator died.

Both run the real scripts against a stand-in for QEMU's QMP socket.
The daemon's half (noticing the death) is tested in streamhost's
capture/guest_lost.rs.
"""

from __future__ import annotations

import contextlib
import json
import os
import socket
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESET = REPO / "scripts/serve/reset-tile.sh"
ENSURE = REPO / "streamhost/scripts/ensure-station-qemu.sh"


class FakeQmp(threading.Thread):
    """Answers every command and records it. A guest that is `off` refuses `cont` until
    it has been reset, as QEMU does after a power-off under -no-shutdown."""

    def __init__(self, path: Path, off: bool = False):
        super().__init__(daemon=True)
        self.seen: list[str] = []
        self.off = off
        self.server = socket.socket(socket.AF_UNIX)
        self.server.bind(str(path))
        self.server.listen(4)

    def run(self):
        while True:
            try:
                conn, _ = self.server.accept()
            except OSError:
                return
            with contextlib.suppress(OSError), conn, conn.makefile("rwb") as f:
                self.serve(f)

    def serve(self, f):
        def send(message):
            f.write((json.dumps(message) + "\r\n").encode())
            f.flush()

        send({"QMP": {}})
        for line in f:
            m = json.loads(line)
            name = m.get("arguments", {}).get("command-line", m["execute"])
            self.seen.append(name)
            if name == "cont":
                if self.off:
                    send({"error": {"class": "GenericError", "desc": "Resetting the Virtual Machine is required"}})
                    continue
                send({"event": "RESUME"})
            if name == "system_reset":
                self.off = False
                send({"event": "RESET"})  # QEMU sends it before or after its answer
                time.sleep(0.1)
            send({"return": "" if m["execute"] == "human-monitor-command" else {}})


class Station(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dir = self.root / "demo"
        self.dir.mkdir()
        self.env = {**os.environ, "STREAMHOST_TILES_DIR": str(self.root)}
        self.env.pop("SH_STATION_RUNTIME", None)
        self.env.pop("SH_QEMU_MODE", None)

    def qmp(self, **kw) -> FakeQmp:
        q = FakeQmp(self.dir / "qmp.sock", **kw)
        self.addCleanup(q.server.close)
        q.start()
        return q


class ResetOfAPausedGuest(Station):
    def reset(self):
        manifest = self.root / "golden-manifest.json"
        row = {"stationDir": "demo", "resetMode": "loadvm", "snapshot": "golden"}
        manifest.write_text(json.dumps({"tiles": {"demo": row}}))
        return subprocess.run(
            ["bash", str(RESET), "demo"],
            env={**self.env, "GOLDEN_MANIFEST": str(manifest)},
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_the_guest_runs_before_the_loadvm_and_after_it(self):
        q = self.qmp()
        r = self.reset()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(q.seen, ["qmp_capabilities", "cont", "loadvm golden", "cont"])

    def test_a_guest_that_cannot_run_on_is_still_restored(self):
        q = self.qmp(off=True)
        r = self.reset()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(q.seen[2:], ["system_reset", "loadvm golden", "cont"])

    def test_what_the_last_visitor_printed_is_emptied(self):
        (self.dir / "station.env").write_text("SH_RESET_EMPTY=printer.png\n")
        paper, other = self.dir / "printer.png", self.root / "other"
        paper.write_bytes(b"A LETTER")
        self.qmp()
        self.assertEqual(self.reset().returncode, 0)
        self.assertEqual(paper.read_bytes(), b"")
        paper.unlink()
        other.write_bytes(b"NOT PAPER")
        paper.symlink_to(other)
        r = self.reset()
        self.assertEqual((r.returncode, other.read_bytes()), (0, b"NOT PAPER"))
        self.assertIn("printer.png was not emptied", r.stderr)


class StartOfAStation(Station):
    def ensure(self) -> bool:
        """Run ensure-station-qemu.sh; was the launcher used?"""
        launcher = self.dir / "qemu-streamhost.sh"
        launcher.write_text(f"#!/bin/bash\ntouch '{self.dir}/launched'\n")
        launcher.chmod(0o755)
        subprocess.run(["bash", str(ENSURE), "demo"], env=self.env, check=True, timeout=30)
        return (self.dir / "launched").exists()

    def test_a_live_emulator_is_left_alone(self):
        self.qmp()
        (self.dir / "qemu.pid").write_text(f"{os.getpid()}\n")
        self.assertFalse(self.ensure())

    def test_an_abort_is_relaunched_even_if_its_pid_was_recycled(self):
        with socket.socket(socket.AF_UNIX) as s:
            s.bind(str(self.dir / "qmp.sock"))  # the file stays, nobody listens
        (self.dir / "qemu.pid").write_text(f"{os.getpid()}\n")
        self.assertTrue(self.ensure())


if __name__ == "__main__":
    unittest.main()
