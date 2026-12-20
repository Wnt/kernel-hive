"""Tests for .claude/hooks/kill_guard.py (rule 5 tripwire)."""

import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "kill_guard.py"
sys.dont_write_bytecode = True  # importing the hook must not leave .claude/hooks/__pycache__
_spec = importlib.util.spec_from_file_location("kill_guard", HOOK)
kg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kg)

BLOCK = [
    "pkill -f qemu",
    "killall qemu-system-x86_64",
    "ssh lab 'pkill -f race-win2000'",
    "ssh -o ControlMaster=no lab 'pkill -x tcpdump'",
    'ssh -n lab "sudo pkill -9 foo"',
    "ssh lab 'cd /x && nice -n 10 pkill foo'",
    "ssh lab 'bash -c \"killall foo\"'",
    "scripts/dev/labrun -c 'pkill -f thing'",
    "scripts/dev/labrun <<'EOF'\nset -e\npkill -f clone\nEOF",
    "kill $(pgrep -f race-nt4)",
    "ssh lab 'kill -9 $(pgrep -f stand-in)'",
    "kill `pgrep -f foo`",
    "pgrep -f foo | xargs kill",
    "ssh lab 'pgrep -f foo | xargs -r kill'",
    "echo hi; pkill foo",
    "timeout 5 pkill foo",
    "FOO=1 pkill bar",
]
ALLOW = [
    "kill 1234",
    "ssh lab 'kill 1234'",
    "pgrep -f qemu",
    "ssh lab 'pgrep -a qemu; ls -l /proc/123/exe'",
    "/usr/bin/pkill -f qemu",
    "ssh lab '/usr/bin/pkill -x tcpdump'",
    "ssh lab 'clone-guard kill-pidfile /data/vms/sandbox/x/qemu.pid'",
    "git grep -n 'pkill' scripts/",
    "grep -rn pkill docs/",
    "git commit -m 'never pkill: use clone-guard'",
    "labctl exec win2000 'pkill notepad'",
    "ssh lab 'labctl exec ubuntu \"pkill gaim\"'",
    "ssh lab 'pct exec 951 -- systemctl restart x'",
    "echo 'do not pkill'",
]


class KillGuard(unittest.TestCase):
    def test_blocks(self):
        for c in BLOCK:
            with self.subTest(c=c):
                self.assertIsNotNone(kg.check(c), c)

    def test_allows(self):
        for c in ALLOW:
            with self.subTest(c=c):
                self.assertIsNone(kg.check(c), c)

    def _run(self, cmd, env=None, tool="Bash"):
        payload = json.dumps({"tool_name": tool, "tool_input": {"command": cmd}})
        e = dict(os.environ, CLAUDE_PROJECT_DIR="/nonexistent")
        e.pop("KH_ALLOW_PKILL", None)
        e.update(env or {})
        return subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True, env=e)

    def test_hook_exit_codes(self):
        r = self._run("ssh lab 'pkill -f x'")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Rule 5", r.stderr)
        self.assertEqual(self._run("kill 12").returncode, 0)
        self.assertEqual(self._run("pkill x", tool="Read").returncode, 0)
        self.assertEqual(self._run("pkill x", env={"KH_ALLOW_PKILL": "1"}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
