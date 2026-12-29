#!/usr/bin/env python3
"""box-repo.sh runs as root on the dev user's checkout: what it writes must go back to that user."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "dev" / "box-repo.sh"
WHO = ("AUTHOR_NAME", "AUTHOR_EMAIL", "COMMITTER_NAME", "COMMITTER_EMAIL")


class BoxRepoOwner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = Path(tmp.name)
        self.box, bin_dir = self.top / "box", self.top / "bin"
        bin_dir.mkdir()
        # The "box" is this machine, and chown only notes what it is given.
        self.stub(bin_dir / "ssh", 'for last; do :; done\nexec bash -c "$last"')
        self.stub(bin_dir / "chown", f'printf "%s\\n" "$@" >> {self.top}/chowned')
        self.env = {
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "HOME": str(self.top),
            "BOX_REPO_DIR": str(self.box),
            "BOX_REPO_SSH_KEY": "",
            "GIT_CONFIG_NOSYSTEM": "1",
            **{f"GIT_{who}": "test@example.com" for who in WHO},
        }
        self.git("init", "-q", "-b", "main", str(self.top / "origin"))
        self.commit("old.txt")
        self.git("clone", "-q", str(self.top / "origin"), str(self.box))

    @staticmethod
    def stub(path, body):
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def git(self, *args):
        subprocess.run(["git", *args], env=self.env, check=True, capture_output=True)

    def commit(self, name):
        origin = self.top / "origin"
        (origin / name).parent.mkdir(parents=True, exist_ok=True)
        (origin / name).write_text(name)
        self.git("-C", str(origin), "add", "-A")
        self.git("-C", str(origin), "commit", "-q", "-m", name)

    def run_script(self, cmd):
        return subprocess.run([str(SCRIPT), cmd], env=self.env, check=True, capture_output=True, text=True).stdout

    def test_sync_gives_back_what_it_wrote(self):
        self.commit("new/deep/file with space.txt")
        self.assertIn("worktree  clean", self.run_script("sync"))
        given = (self.top / "chowned").read_text().splitlines()
        for path in (
            f"--reference={self.box}",
            f"{self.box}/.git",
            "new/deep/file with space.txt",
            "new",
            "new/deep",
            "old.txt",
        ):
            self.assertIn(path, given)

    def test_status_writes_nothing(self):
        self.run_script("status")
        os.utime(self.box / "old.txt", (1, 1))  # git would like to note the new time in the index
        index = self.box / ".git" / "index"
        before = (index.stat().st_ino, index.read_bytes())
        self.run_script("status")
        self.assertEqual(before, (index.stat().st_ino, index.read_bytes()))

    def test_an_index_that_somebody_else_writes_stays_readable(self):
        self.run_script("status")
        os.utime(self.box / "old.txt", (1, 1))
        subprocess.run(
            ["bash", "-c", f"umask 077; git -C {self.box} status"], env=self.env, check=True, capture_output=True
        )
        self.assertEqual(0o644, (self.box / ".git" / "index").stat().st_mode & 0o777)


if __name__ == "__main__":
    unittest.main()
