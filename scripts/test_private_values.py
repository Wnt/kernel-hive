"""scripts/lint/private-values.py: what it finds, and that it never prints it."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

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


def log(*added: str, message: str = "Change", path: str = "a.py") -> str:
    lines = "\n".join(f"+{a}" for a in added)
    head = f"\x01{'c' * 40}\n{message}\n\ndiff --git a/{path} b/{path}\n"
    return f"{head}--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n{lines}\n"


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
        self.assertEqual(lint.scan(text + "-198.51.100.7\n", self.values), [])

    def test_the_exempt_key_is_left_out_and_every_other_value_is_still_caught(self):
        self.assertEqual(lint.EXEMPT_KEYS, {"DEBIAN22_GALLERY_PASS"})
        local = LOCAL + "DEBIAN22_GALLERY_PASS=lighthouse\nDEBIAN22_ROOT_PASS=windmills\nOTHER_GALLERY_PASS=riverbank\n"
        values = lint.private_values(local, EXAMPLE)
        self.assertEqual(set(values), set(self.values) | {"windmills", "riverbank"})
        self.assertEqual(lint.scan(log("lighthouse"), values), [])
        for value, key in values.items():
            self.assertEqual(lint.scan(log(f"lighthouse {value}"), values), [f"{'c' * 12} a.py: the value of {key}"])


if __name__ == "__main__":
    unittest.main()
