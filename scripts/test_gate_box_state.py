"""The push gate's box-state stage never passes a comparison it did not make.

A worktree made on the workstation has a `.git` that names a path labhost does
not have. `box-install.sh --repo <worktree>` run there got no answer from git,
so the rows git lists (launchers, source, registry) were not in its table, its
report named no difference, and the gate read that as "live already carries the
bytes of this tree". A push that touched such a row passed whatever was live.

Here labhost is a temporary directory and `ssh` a script that runs the command
in place, with box-install's answers as labhost gives them.
"""

from __future__ import annotations

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STAGE = Path(os.environ.get("BOX_STATE_STAGE", REPO / "scripts/lib/pre-push-box-state.sh"))
LABEL = "launcher/win2008/qemu-streamhost.sh"
PUSHED = "streamhost/stations/win2008/qemu-streamhost.sh"

# `true` answers the probe; the plan of the box checkout is $PLAN; box-install
# on any other tree answers what it answers when git cannot open that tree.
FAKE_SSH = r"""#!/usr/bin/env bash
while [[ "$1" == -* ]]; do [[ "$1" == -o ]] && shift; shift; done
shift
cmd="$*"
case "$cmd" in
  *@@plan@@*) echo "sha=$DEPLOYED"; echo "@@plan@@"; cat "$PLAN" ;;
  *"box-install.sh --repo"*)
    echo "box-install: @ from /a/worktree → $BOX_SYNC_BOX_ROOT"
    echo "  same 0 · changed 0 · new 0 · skipped 0 · refused 0 · box-only 0" ;;
  *"test -e "*) exit 0 ;;
  *) [[ "${HASH_DOWN:-0}" == 1 && "$cmd" == *md5sum* ]] && exit 255
     exec bash -c "$cmd" ;;
esac
"""


class BoxStateStage(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.box = self.tmp / "streamhost"
        ssh = self.tmp / "bin/ssh"
        ssh.parent.mkdir()
        ssh.write_text(FAKE_SSH)
        ssh.chmod(ssh.stat().st_mode | stat.S_IXUSR)
        self.head = self.git("rev-parse", "HEAD").strip()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout

    def live(self, rel: str, text: str) -> None:
        path = self.box / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def stage(self, label: str = LABEL, changed: str = PUSHED, plan: str | None = None, **env: str):
        (self.tmp / "plan").write_text(
            plan
            if plan is not None
            else f"box-install: main@{self.head[:9]} from /data/kernel-hive → {self.box}\n"
            "  same 300 · changed 1 · new 0 · skipped 0 · refused 0 · box-only 0\n"
            f"  changed  {label}\n"
        )
        return subprocess.run(
            ["bash", "-c", 'set -uo pipefail; fail=0; FAILED_STAGES=(); . "$1"; exit "$fail"', "-", str(STAGE)],
            cwd=REPO,
            capture_output=True,
            text=True,
            env=dict(
                os.environ,
                PATH=f"{self.tmp / 'bin'}:{os.environ['PATH']}",
                PLAN=str(self.tmp / "plan"),
                DEPLOYED=self.head,
                CHANGED=changed,
                BOX_SYNC_BOX_ROOT=str(self.box),
                BOX_GATE_CHECKOUT=str(REPO),
                GATE_FULL="0",
                **env,
            ),
        )

    def test_a_live_file_edited_by_hand_blocks_the_push_that_touches_it(self) -> None:
        self.live("stations/win2008/qemu-streamhost.sh", "edited on the box\n")
        done = self.stage()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(LABEL, done.stdout)

    def test_the_bytes_of_the_pushed_commit_are_accounted_for_from_any_checkout(self) -> None:
        self.live("stations/win2008/qemu-streamhost.sh", self.git("show", f"HEAD:{PUSHED}"))
        done = self.stage()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("live already carries the bytes of this commit", done.stdout)

    def test_a_comparison_that_gets_no_answer_fails_and_says_so(self) -> None:
        self.live("stations/win2008/qemu-streamhost.sh", self.git("show", f"HEAD:{PUSHED}"))
        done = self.stage(HASH_DOWN="1")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("could not be read", done.stdout)

    def test_a_missing_live_file_is_not_the_same_as_an_equal_one(self) -> None:
        done = self.stage()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_a_plan_that_compared_nothing_is_not_a_clean_box(self) -> None:
        done = self.stage(
            plan=f"box-install: @ from /data/kernel-hive → {self.box}\n"
            "  same 0 · changed 0 · new 0 · skipped 0 · refused 0 · box-only 0\n"
        )
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("compared nothing", done.stdout)

    def test_a_row_outside_the_push_only_warns(self) -> None:
        self.live("stations/win2008/qemu-streamhost.sh", "edited on the box\n")
        done = self.stage(changed="docs/README.md")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("not in this push", done.stdout)


class BoxInstallRefusesWhatItCannotRead(unittest.TestCase):
    """The same hole at its source: no git, or no such row, is not "no difference"."""

    TEXT = (REPO / "scripts/host/box-install.sh").read_text()

    def test_it_stops_before_the_table_when_git_cannot_open_the_tree(self) -> None:
        self.assertLess(self.TEXT.index("git cannot open"), self.TEXT.index("box_sync_load_pairs"))

    def test_an_asked_label_without_a_row_is_refused(self) -> None:
        self.assertIn("no such row", self.TEXT)


if __name__ == "__main__":
    unittest.main()
