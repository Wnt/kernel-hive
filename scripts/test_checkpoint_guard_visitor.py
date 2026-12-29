#!/usr/bin/env python3
"""checkpoint-guard must not take a station away from the visitor who is using it.

The real bash functions, a temporary stations root, a fake kh-viewers; never a station.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from test_checkpoint_guard_rollback import GuardFixture, sh

CONNECTED = "BUSY faketile: a visitor is connected"
JUST_LEFT = "BUSY faketile: a visitor left 42 s ago"


class RollbackAsksWhoIsThere(unittest.TestCase):
    def run_rollback(self, says: str, **more: str):
        with tempfile.TemporaryDirectory() as tmp:
            f = GuardFixture(tmp, backups=None)
            f.write_journal([f.add_backup()])
            env = {**f.env(), "CPG_VIEWERS": str(f.viewers(says)), "CPG_ROLLBACK_CONFIRM": "1", **more}
            r = sh("cpg_rollback faketile", env, tmp)
            return r, f.disk.read_bytes(), f.journal.exists()

    def test_refuses_and_changes_nothing(self) -> None:
        for says in (CONNECTED, JUST_LEFT, "", "free othertile"):
            with self.subTest(says=says):
                r, disk, journal = self.run_rollback(says)
                self.assertEqual(r.returncode, 6, r.stderr)
                self.assertIn("somebody may be using", r.stderr)
                self.assertEqual(disk, b"CURRENT-DISK-CONTENT")
                self.assertTrue(journal)

    def test_no_tool_is_not_free(self) -> None:
        r, disk, _ = self.run_rollback("", CPG_VIEWERS="/nonexistent/kh-viewers")
        self.assertEqual(r.returncode, 6, r.stderr)
        self.assertEqual(disk, b"CURRENT-DISK-CONTENT")

    def test_free_or_forced_goes_on(self) -> None:
        for says, more in (("free faketile", {}), (CONNECTED, {"CPG_FORCE": "1"})):
            with self.subTest(says=says):
                r, disk, _ = self.run_rollback(says, **more)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(disk, b"PRE-RECAPTURE-DISK")


class ACloneHasNoVisitors(unittest.TestCase):
    """The path decides, not a switch: the station dir and every disk below the sandbox."""

    def asks(self, disk_outside: bool = False, dir_outside: bool = False) -> bool:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as museum:
            f = GuardFixture(museum if dir_outside else tmp, backups=None)
            disk = f.disk
            if disk_outside:  # a link in the clone to the museum's own disk
                real = Path(museum) / "real.qcow2"
                real.write_bytes(b"MUSEUM")
                disk.unlink()
                disk.symlink_to(real)
            env = {**f.env(), "CPG_VIEWERS": str(f.viewers(CONNECTED)), "CPG_SANDBOX_ROOT": tmp}
            script = f'STATION=faketile; ST_DIR="{f.dir}"; ST_DISKS="{disk}"; _cpg_nobody_here'
            r = sh(script, env, tmp)
            self.assertIn(r.returncode, (0, 6), r.stderr)
            return r.returncode == 6

    def test_clone_is_not_asked_about(self) -> None:
        self.assertFalse(self.asks())

    def test_a_museum_disk_or_dir_is(self) -> None:
        self.assertTrue(self.asks(disk_outside=True))
        self.assertTrue(self.asks(dir_outside=True))


class CaptureAsksWhoIsThere(unittest.TestCase):
    """The steps that touch a guest are replaced by an echo of their names."""

    STUBS = """
      _cpg_have_label() { return 0; }
      _cpg_lease_hold() { :; }
      cpg_backup() { echo backup; [ -z "$COMES_IN" ] || printf '#!/bin/bash\\necho BUSY\\n' >"$CPG_VIEWERS"; }
      cpg_capture_and_prove() { echo capture; }
      cpg_promote() { echo promote; }
      cpg_finish() { echo finish; }
      cpg_reference() { echo reference; }
      _cpg_qmp() { echo "qmp $1"; }
    """

    def run_guard(self, call: str, state: str, says: str, comes_in: str = ""):
        with tempfile.TemporaryDirectory() as tmp:
            f = GuardFixture(tmp, backups=None)
            f.journal.write_text(f.journal.read_text().replace('"done"', f'"{state}"'))
            env = {**f.env(), "CPG_VIEWERS": str(f.viewers(says)), "COMES_IN": comes_in, "CPG_SETTLE": "0"}
            # The test for the socket is the guard's own; a real one makes it pass.
            sock = f"import socket; socket.socket(socket.AF_UNIX).bind('{f.dir.name}/qmp.sock')"
            r = sh(f'(cd "{f.root}" && python3 -c "{sock}")\n{self.STUBS}\n{call} faketile', env, tmp)
            return r, f.journal.read_text()

    def test_recapture_refuses_before_the_backup(self) -> None:
        r, journal = self.run_guard("cpg_recapture", "done", CONNECTED)
        self.assertEqual(r.returncode, 6, r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertIn('"state": "done"', journal)

    def test_a_visitor_who_comes_in_during_the_backup_stops_it(self) -> None:
        r, journal = self.run_guard("cpg_recapture", "done", "free faketile", comes_in="1")
        self.assertEqual(r.returncode, 6, r.stderr)
        self.assertEqual(r.stdout, "backup\n")
        self.assertIn('"state": "refused"', journal)

    def test_recapture_goes_on_when_free(self) -> None:
        r, _ = self.run_guard("cpg_recapture", "done", "free faketile")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["backup", "capture", "promote", "finish"])

    def test_resume_refuses_before_it_loads_anything(self) -> None:
        r, _ = self.run_guard("cpg_resume", "promoting", CONNECTED)
        self.assertEqual(r.returncode, 6, r.stderr)
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
