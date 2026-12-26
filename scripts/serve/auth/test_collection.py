"""The visitor sign-in switch: what survives a restart, and what it falls back to."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from .collection import AUDIT_KEEP, CollectionSwitch
from .service import AuthError
from .store import AuthStore

ADMIN = {"id": "a1", "role": "admin"}


class TestCollectionSwitch(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "auth-state.json"

    def fresh(self) -> CollectionSwitch:
        return CollectionSwitch(AuthStore(self.path))

    def test_sign_in_is_required_by_default(self):
        self.assertFalse(self.fresh().is_open())

    def test_both_positions_survive_a_restart(self):
        for value in (True, False):
            self.assertEqual(self.fresh().set_open(ADMIN, value), {"open": value})
            self.assertIs(self.fresh().is_open(), value)

    def test_anything_but_true_in_the_file_is_closed(self):
        for block in ("open", 1, {"open": "true"}, {"open": 1}, {}, None):
            self.path.write_text(json.dumps({"collection": block}))
            self.assertFalse(self.fresh().is_open(), block)

    def test_only_a_boolean_moves_it(self):
        switch = self.fresh()
        for value in ("true", 1, None):
            with self.assertRaises(AuthError):
                switch.set_open(ADMIN, value)
        self.assertFalse(switch.is_open())

    def test_who_moved_it_is_kept_and_bounded(self):
        switch = self.fresh()
        for i in range(AUDIT_KEEP + 3):
            switch.set_open(ADMIN, i % 2 == 0)
        audit = json.loads(self.path.read_text())["collection"]["audit"]
        self.assertEqual(len(audit), AUDIT_KEEP)
        self.assertEqual((audit[-1]["admin"], audit[-1]["to"]), ("a1", True))

    def test_a_failed_write_leaves_it_closed(self):
        switch = self.fresh()

        def fail():
            raise OSError("disk full")

        switch.store._write = fail
        with self.assertRaises(OSError):
            switch.set_open(ADMIN, True)
        self.assertFalse(switch.is_open())


if __name__ == "__main__":
    unittest.main()
