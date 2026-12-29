#!/usr/bin/env python3
"""Focused regression tests for the read-only labctl health/assert helpers."""

import contextlib
import importlib.machinery
import io
import json
import os
import pathlib
import signal
import subprocess
import tempfile
import types
import unittest
from unittest import mock

LABCTL = importlib.machinery.SourceFileLoader(
    "labctl_under_test",
    str(pathlib.Path(__file__).resolve().parents[1] / "labctl"),
).load_module()
# labctl puts labctl.d on sys.path; a helper is patched in the module that calls it.
common, health, vision = (importlib.import_module(m) for m in ("common", "health", "vision"))


def journal_line(message, stamp):
    return json.dumps({"MESSAGE": message, "__REALTIME_TIMESTAMP": str(stamp)})


class LabctlHealthTest(unittest.TestCase):
    def test_journal_health_uses_only_current_daemon_invocation(self):
        lines = [
            journal_line("[streamhost] tile=helenos qmp=old", 1),
            journal_line("[streamhost] encoder up", 2),
            journal_line("[transport] SESSION_ACCEPTED addr=old", 3),
            journal_line("[streamhost] tile=helenos qmp=current", 10),
            journal_line("[capture] rss-guard ON: qemu pid=7 anon=26 MB, trip at +2048 MB", 11),
            journal_line("[streamhost] encoder up", 12),
            journal_line("[transport] SESSION_ACCEPTED addr=a", 13),
            journal_line("[transport] SESSION_ACCEPTED addr=b", 14),
            journal_line("[transport] SESSION_ENDED", 15),
            journal_line("[encode] enc latency (snap->AU) us: p50=1", 16),
        ]
        result = types.SimpleNamespace(returncode=0, stdout="\n".join(lines), stderr="")
        with mock.patch.object(health.subprocess, "run", return_value=result):
            state = health.journal_health("helenos")
        self.assertTrue(state["encoder_up"])
        self.assertEqual(state["sessions"], 1)
        self.assertEqual(state["guard_base_mb"], 26)
        self.assertEqual(state["guard_mb"], 2048)
        self.assertEqual(state["last_damage_us"], 16)

    def test_journal_match_is_the_current_run_or_the_boot(self):
        run = "0a" * 16
        boot = ["-u", "streamhost@irix.service", "-b"]
        for out, match in ((run + "\n", ["_SYSTEMD_INVOCATION_ID=" + run]), ("\n", boot)):
            with mock.patch.object(health.subprocess, "run", return_value=types.SimpleNamespace(stdout=out)):
                self.assertEqual(health.journal_match("irix"), match)

    def test_env_reader_never_sources_shell(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as env:
            env.write("SH_QEMU_RSS_GUARD_MB=512\n")
            env.write("BAD=$(touch /tmp/must-not-run)\n")
            path = env.name
        values = common.read_env(path)
        pathlib.Path(path).unlink()
        self.assertEqual(values["SH_QEMU_RSS_GUARD_MB"], "512")
        self.assertEqual(values["BAD"], "$(touch /tmp/must-not-run)")

    def test_a_dead_emulator_is_an_error_and_a_paused_one_is_not(self):
        emulator_error = health.emulator_error
        self.assertIsNone(emulator_error({}))
        child = subprocess.Popen(["sleep", "61"])
        with tempfile.TemporaryDirectory() as d:
            pidfile = os.path.join(d, "mame.pid")
            env = {"SH_IDLE_PAUSE_PIDFILE": pidfile, "SH_IDLE_PAUSE_PROC_MATCH": "sleep 61"}
            try:
                self.assertIn("not running", emulator_error(env))
                pathlib.Path(pidfile).write_text(f"{child.pid}\n")
                child.send_signal(signal.SIGSTOP)
                self.assertIsNone(emulator_error(env))
                self.assertIn("something else", emulator_error({**env, "SH_IDLE_PAUSE_PROC_MATCH": "assets/fuel/iris"}))
            finally:
                child.kill()
            os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOWAIT)  # a zombie by now
            self.assertIn("not running", emulator_error(env))
            child.wait()
            self.assertIn("not running", emulator_error(env))

    def test_age_format(self):
        self.assertEqual(health.age_text(None), "?")
        self.assertEqual(health.age_text(8.8), "8s")
        self.assertEqual(health.age_text(125), "2m05s")
        self.assertEqual(health.age_text(7380), "2h03m")

    def test_assert_capture_does_not_resume_guest(self):
        ok = types.SimpleNamespace(returncode=0, stdout='{"found":true}\n', stderr="")

        def fake_capture(_name, _conf, out, resume=True):
            self.assertFalse(resume)
            pathlib.Path(out).write_bytes(b"png")

        with (
            mock.patch.object(vision, "tile_conf", return_value={"qmp": "/fake"}),
            mock.patch.object(vision, "capture_png_any", side_effect=fake_capture),
            mock.patch.object(vision, "run_vision", return_value=ok),
            mock.patch.object(common, "ensure_running") as ensure,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            vision.cmd_assert(["helenos", "--text", "HelenOS"])
        ensure.assert_not_called()


class LabctlPauseTest(unittest.TestCase):
    """The non-QEMU arm of idle auto-pause: an x11/shm tile is SIGSTOPped by
    pidfile, so labctl must thaw it with SIGCONT rather than HMP 'cont'."""

    def setUp(self):
        lease = mock.patch.object(common, "hold_lease")
        lease.start()
        self.addCleanup(lease.stop)

    def pidfile(self, body):
        with tempfile.NamedTemporaryFile("w", delete=False) as fh:
            fh.write(body)
            return fh.name

    def test_proc_stopped_reads_kernel_state(self):
        # This process is running, so it must not read as stopped — and comm is
        # parsed after the ')' so spaces/parens in it cannot shift the columns.
        path = self.pidfile(f"{os.getpid()}\n")
        pid, stopped = common.proc_stopped(path)
        pathlib.Path(path).unlink()
        self.assertIsNotNone(pid)
        self.assertFalse(stopped)

    def test_proc_stopped_tolerates_unusable_pidfiles(self):
        for body in ("", "not-a-pid\n", "999999999\n"):
            path = self.pidfile(body)
            self.assertEqual(common.proc_stopped(path), (None, False), body)
            pathlib.Path(path).unlink()

    def test_ensure_running_sigconts_a_stopped_emulator(self):
        conf = {"qmp": None, "dir": "/nonexistent"}
        with (
            mock.patch.object(common, "pause_pidfile", return_value="/fake.pid"),
            mock.patch.object(common, "proc_stopped", side_effect=[(4242, True), (4242, False)]),
            mock.patch.object(common.os, "kill") as kill,
            mock.patch.object(common, "hmp") as hmp,
        ):
            common.ensure_running(conf, "irix")
        kill.assert_called_once_with(4242, signal.SIGCONT)
        hmp.assert_not_called()

    def test_ensure_running_leaves_a_running_emulator_alone(self):
        conf = {"qmp": None, "dir": "/nonexistent"}
        with (
            mock.patch.object(common, "pause_pidfile", return_value="/fake.pid"),
            mock.patch.object(common, "proc_stopped", return_value=(4242, False)),
            mock.patch.object(common.os, "kill") as kill,
        ):
            common.ensure_running(conf, "irix")
        kill.assert_not_called()

    def test_ensure_running_still_uses_qmp_on_qemu_tiles(self):
        with (
            mock.patch.object(common, "hmp") as hmp,
            mock.patch.object(common.os, "kill") as kill,
        ):
            common.ensure_running({"qmp": "/fake.sock"}, "helenos", verify=False)
        hmp.assert_called_once()
        self.assertEqual(hmp.call_args[0][1], "cont")
        kill.assert_not_called()


if __name__ == "__main__":
    unittest.main()
