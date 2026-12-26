"""Who may use each machine: what survives a restart, and what it falls back to."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from .machines import AUDIT_KEEP, DEFAULTS, MachineAccess
from .service import AuthError
from .store import AuthStore

ADMIN = {"id": "a1", "role": "admin"}


class TestMachineAccess(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "auth-state.json"

    def fresh(self) -> MachineAccess:
        return MachineAccess(AuthStore(self.path))

    def test_every_position_survives_a_restart(self):
        self.assertEqual(self.fresh().restricted(), dict.fromkeys(DEFAULTS, "invited"))
        for to in ("nobody", "invited", "everyone"):
            for station in ("win95", *DEFAULTS):
                self.fresh().change(ADMIN, station, to)
                self.assertEqual(self.fresh().of(station), to)
        self.assertEqual(self.fresh().restricted(), {})

    def test_who_is_kept_out(self):
        machines = self.fresh()
        machines.change(ADMIN, "irix", "nobody")
        for role, invited, nobody in (
            ("admin", "", "nobody"),
            ("viewer", "", "nobody"),
            ("walkin", "invited", "nobody"),
            (None, "invited", "nobody"),
        ):
            user = role and {"id": "u", "role": role}
            got = [machines.refusal(s, user) for s in ("win95", "win11", "irix")]
            self.assertEqual(got, ["", invited, nobody], role)

    def test_what_cannot_be_read_is_closed(self):
        self.path.write_text(json.dumps({"machines": {"moved": {"win95": {"to": "x"}, "irix": 1, "vax": {}}}}))
        self.assertEqual({self.fresh().of(s) for s in ("win95", "irix", "vax")}, {"nobody"})
        for block in ("x", 1, None, {"moved": []}):
            self.path.write_text(json.dumps({"machines": block}))
            self.assertEqual(self.fresh().restricted(), dict.fromkeys(DEFAULTS, "invited"), block)

    def test_only_a_known_position_and_who_moved_it_is_kept(self):
        machines = self.fresh()
        for to in (True, "x", None):
            with self.assertRaises(AuthError):
                machines.change(ADMIN, "win95", to)
        for i in range(AUDIT_KEEP + 3):
            machines.change(ADMIN, "win95", ("nobody", "everyone")[i % 2])
        audit = json.loads(self.path.read_text())["machines"]["audit"]
        self.assertEqual(len(audit), AUDIT_KEEP)
        self.assertEqual((audit[-1]["admin"], audit[-1]["station"], audit[-1]["to"]), ("a1", "win95", "nobody"))

    def test_a_failed_write_leaves_the_narrower_position(self):
        machines = self.fresh()

        def fail(*_args):
            raise OSError("disk full")

        machines.store._write = fail
        with self.assertRaises(OSError):
            machines.change(ADMIN, "win95", "nobody")
        self.assertEqual(machines.of("win95"), "nobody")
        with self.assertRaises(OSError):
            machines.change(ADMIN, "win11", "everyone")
        self.assertEqual(machines.of("win11"), "invited")


if __name__ == "__main__":
    unittest.main()
