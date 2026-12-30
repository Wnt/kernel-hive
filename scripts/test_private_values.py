"""scripts/lint/private-values.py: what it finds, and that it never prints it."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PATH = Path(__file__).resolve().parent / "lint" / "private-values.py"
_spec = importlib.util.spec_from_file_location("kh_private_values", PATH)
lint = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lint)

EXAMPLE = "SH_HOST_IP=192.0.2.10\nBOT_PASS=changeme\n"
LOCAL = """# a comment=ignored
SH_HOST_IP=198.51.100.7
SH_GALLERY_HOST=public.example.com
BOT_PASS=changeme
UIN=12345
SECRET_PASS="hunter2hunter2"
RESERVATIONS="02:00:00:00:00:aa=10.99.0.10 02:00:00:00:00:bb=10.99.0.11"
"""


def log(*added: str, message: str = "Change", path: str = "a.py") -> list[str]:
    lines = "\n".join(f"+{a}" for a in added)
    head = f"\x01{'c' * 40}\n{message}\n\x02\n\ndiff --git a/{path} b/{path}\n"
    return f"{head}--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n{lines}\n".splitlines(keepends=True)


class TestPrivateValues(unittest.TestCase):
    def setUp(self):
        self.values = lint.private_values(LOCAL, EXAMPLE)

    def test_which_values_are_private(self):
        self.assertEqual(
            self.values,
            {
                "198.51.100.7": "SH_HOST_IP",
                "hunter2hunter2": "SECRET_PASS",
                "02:00:00:00:00:aa": "RESERVATIONS",
                "02:00:00:00:00:bb": "RESERVATIONS",
            },
        )

    def test_an_added_line_and_a_commit_message_are_found_without_the_value(self):
        found = lint.scan(log("ip = '198.51.100.7'", "MAC=02:00:00:00:00:AA"), self.values)
        self.assertEqual(
            found, [f"{'c' * 12} a.py: the value of SH_HOST_IP", f"{'c' * 12} a.py: the value of RESERVATIONS"]
        )
        found = lint.scan(log("x", message="Move from 198.51.100.7."), self.values)
        self.assertEqual(found, [f"{'c' * 12} commit message: the value of SH_HOST_IP"])

    def test_neighbours_and_removed_lines_are_not(self):
        text = log("198.51.100.70", "1198.51.100.7", "198.51.100.7.5", "public.example.com", "10.99.0.10", "12345")
        self.assertEqual(lint.scan([*text, "-198.51.100.7\n"], self.values), [])

    def test_the_exempt_keys_are_left_out_and_every_other_value_is_still_caught(self):
        self.assertEqual(lint.EXEMPT_KEYS, {"DEBIAN22_GALLERY_PASS", "DEBIAN22_ROOT_PASS"})
        local = LOCAL + "DEBIAN22_GALLERY_PASS=lighthouse\nDEBIAN22_ROOT_PASS=windmills\nOTHER_ROOT_PASS=riverbank\n"
        values = lint.private_values(local, EXAMPLE)
        self.assertEqual(set(values), set(self.values) | {"riverbank"})
        self.assertEqual(lint.scan(log("lighthouse windmills"), values), [])
        for value, key in values.items():
            self.assertEqual(lint.scan(log(f"lighthouse {value}"), values), [f"{'c' * 12} a.py: the value of {key}"])

    def test_a_message_that_quotes_a_diff_is_read_to_its_end(self):
        found = lint.scan(log("x", message="Undo\ndiff --git a/b b/b\n198.51.100.7"), self.values)
        self.assertEqual(found, [f"{'c' * 12} commit message: the value of SH_HOST_IP"])


class TestInARepository(unittest.TestCase):
    """The whole program in a throwaway repository, with made-up values."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.server = Path(tmp.name) / "repo", Path(tmp.name) / "server"
        for base in (self.root, self.server):
            (base / "registry").mkdir(parents=True)
        (self.root / "registry/local.env.example").write_text(EXAMPLE)
        (self.root / "registry/local.env").write_text("SMALL_PASS=pebblestone\n")
        (self.server / "registry/local.env").write_text("FULL_PASS=cobblestone\n")
        self.git("init", "-q")
        self.commit("start", "nothing here")
        for name, value in (("ROOT", self.root), ("SERVER", self.server)):
            patch = mock.patch.object(lint, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(lint.Path, "home", return_value=self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def git(self, *args: str) -> None:
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", *who, *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, message: str, text: str) -> None:
        (self.root / "a.txt").write_text(text + "\n")
        self.git("add", "a.txt")
        self.git("commit", "-q", "--no-verify", "-m", message)

    def run_main(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = lint.main(["HEAD"])
        return code, out.getvalue()

    def test_every_file_counts_and_no_value_is_printed(self):
        self.assertEqual(
            self.run_main(), (0, "private-values: ok, 2 private value(s) from 2 file(s) are not in HEAD\n")
        )
        self.commit("one", "a pebblestone")
        self.commit("two", "a Cobblestone")
        self.commit("three", "removed again")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("a.txt: the value of SMALL_PASS", out)
        self.assertIn("a.txt: the value of FULL_PASS", out)
        self.assertNotIn("blestone", out.lower())

    def test_it_warns_without_the_server_s_file(self):
        (self.server / "registry/local.env").unlink()
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("WARNING", out)
        self.assertIn("only 1 value(s)", out)
        (self.root / "registry/local.env").unlink()
        self.assertIn("SKIPPED", self.run_main()[1])


if __name__ == "__main__":
    unittest.main()
