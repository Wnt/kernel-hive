"""A machine goes back to its golden an hour after its last use, once."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SERVE = Path(__file__).resolve().parent / "serve"
if str(SERVE) not in sys.path:
    sys.path.append(str(SERVE))
import idle_reset  # noqa: E402

NOW = 1_800_000_000.0


class IdleResets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        for name, value in {"WAKE_DIR": self.dir, "STATIONS": self.dir, "LOG": self.dir / "log"}.items():
            self.addCleanup(setattr, idle_reset, name, getattr(idle_reset, name))
            setattr(idle_reset, name, value)
        self.now = NOW
        self.resets = []
        self.rc = 0
        self.stopped, self.out_of_use = set(), set()
        self.it = idle_reset.IdleReset(
            lambda: {"win95": None, "beos": None, "irix": None},
            self.reset,
            lambda s: s not in self.stopped,
            lambda s: s in self.out_of_use,
            idle=3600.0,
            clock=lambda: self.now,
            sleep=lambda _s: None,
        )
        self.it.host_busy = lambda: False

    def reset(self, station):
        self.resets.append(station)
        if self.rc == 0:
            (self.dir / f"{station}.input").unlink()
        return {"rc": self.rc, "detail": "OK\nfine"}

    def use(self, station, ago):
        self.it.used(station, self.now - ago)

    def log(self):
        return (self.dir / "log").read_text()

    def test_once_after_an_hour_without_input(self):
        self.use("win95", 3599)
        self.assertIsNone(self.it.round())
        self.now += 2
        self.assertEqual(self.it.round(), "win95")
        self.now += 7200
        self.assertIsNone(self.it.round())
        self.assertEqual(self.resets, ["win95"])
        self.assertIn("win95: unused for 60 min", self.log())
        self.assertIn("OK | fine", self.log())

    def test_a_machine_nobody_used_is_left_alone(self):
        self.assertIsNone(self.it.round())
        self.assertEqual(self.resets, [])

    def test_one_at_a_time_and_the_longest_unused_first(self):
        self.use("win95", 4000)
        self.use("beos", 9000)
        self.assertEqual([self.it.round(), self.it.round(), self.it.round()], ["beos", "win95", None])

    def test_stopped_withdrawn_and_driven_machines_are_left_alone(self):
        for station in ("win95", "beos", "irix"):
            self.use(station, 4000)
        self.stopped.add("win95")
        self.out_of_use.add("beos")
        lease = self.dir / "irix.lease"
        lease.touch()
        os.utime(lease, (self.now - 10, self.now - 10))
        self.assertIsNone(self.it.round())
        self.assertEqual(self.resets, [])
        self.now += 100  # the lease has lapsed
        self.assertEqual(self.it.round(), "irix")

    def test_a_busy_host_makes_them_wait(self):
        self.use("win95", 4000)
        self.it.host_busy = lambda: True
        self.assertIsNone(self.it.round())
        self.assertIsNone(self.it.round())
        self.assertEqual(self.log().count("the host is busy"), 1)
        self.it.host_busy = lambda: False
        self.assertEqual(self.it.round(), "win95")

    def test_somebody_who_comes_back_at_the_last_moment_keeps_the_machine(self):
        self.use("win95", 4000)
        self.it._wake = lambda station: self.use(station, 0)
        self.it.round()
        self.assertEqual(self.resets, [])

    def test_a_failing_reset_is_tried_three_times_and_again_after_the_next_use(self):
        self.rc = 5
        self.use("win95", 4000)
        for _ in range(6):
            self.it.round()
            self.it.round()
            self.now += idle_reset.RETRY_SECS
        self.assertEqual(self.resets, ["win95"] * 3)
        self.assertIn("given up", self.log())
        self.use("win95", 3700)
        self.assertEqual(self.it.round(), "win95")

    def test_the_printer_is_used_by_what_it_prints(self):
        def event(wall, **more):
            return {"seq": 0, "run": 0, "event": {"wall": wall, **more}}

        launch = [event(100.0, dir="start"), event(100.0, dir="jam", event="slot-cancelled")]
        self.assertIsNone(idle_reset.last_print(launch))
        self.assertEqual(idle_reset.last_print([*launch, event(150.0, dir="page")]), 150.0)
        self.assertIsNone(idle_reset.last_print([event(50.0, dir="page"), *launch]))

    def test_only_a_machine_that_restores_in_process_is_woken_for_it(self):
        yes = {"MAME_NATIVE_DRIVER": "apple2ee", "MAME_NATIVE_CHECKPOINT": "1"}
        self.assertTrue(idle_reset._in_process(yes))
        self.assertTrue(idle_reset._in_process({"SH_RESET_INPROCESS_CHECKPOINT": "golden"}))
        self.assertFalse(idle_reset._in_process({**yes, "SH_MAME_RESET_INPROCESS": "0"}))
        self.assertFalse(idle_reset._in_process({**yes, "MAME_NATIVE_CHECKPOINT": "0"}))
        self.assertFalse(idle_reset._in_process({}))


class ResetScript(unittest.TestCase):
    """reset-tile.sh settles the use a good reset has undone."""

    def run_it(self, unit_rc: int, touched_during: bool = False) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "m.json").write_text('{"tiles": {"x": {"stationDir": "x", "resetMode": "restart"}}}')
            used = root / "x.input"
            used.touch()
            os.utime(used, (1e9, 1e9))
            systemctl = root / "systemctl"
            touch = f"sleep 0.05; touch {used}; " if touched_during else ""
            systemctl.write_text(f"#!/bin/bash\n{touch}exit {unit_rc}\n")
            systemctl.chmod(0o755)
            env = {
                **os.environ,
                "PATH": f"{root}:{os.environ['PATH']}",
                "GOLDEN_MANIFEST": str(root / "m.json"),
                "STREAMHOST_TILES_DIR": tmp,
                "OPS_WAKE_DIR": tmp,
            }
            done = subprocess.run(
                ["bash", str(SERVE / "reset-tile.sh"), "x"], env=env, capture_output=True, check=False
            )
            self.assertEqual(done.returncode, 5 if unit_rc else 0, done.stderr)
            return used.exists()

    def test_a_good_reset_settles_it(self):
        self.assertFalse(self.run_it(0))

    def test_a_failed_one_does_not(self):
        self.assertTrue(self.run_it(1))

    def test_a_use_during_the_reset_counts(self):
        self.assertTrue(self.run_it(0, touched_during=True))


if __name__ == "__main__":
    unittest.main()
