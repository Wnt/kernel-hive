"""win311's clone command line, derived from its real launcher and registry file."""

from __future__ import annotations

import json
import unittest
from unittest import mock

from . import derive, deviceset
from . import spec as spec_mod
from .test_walkin import REPO


class Win311DerivationTests(unittest.TestCase):
    """The three new schema keys, against the real win311 launcher and file."""

    def setUp(self):
        path = REPO / "registry" / "walkin" / "win311.json"
        if not path.exists():
            self.skipTest("win311 has not landed yet")
        self.spec = spec_mod.load_spec(path)
        self.base = derive.read_launcher(self.spec, REPO)
        self.plan = derive.plan_for(self.spec, 1, 256)
        on_the_box = mock.patch.object(derive.Path, "exists", lambda _path: True)  # the pinned binary
        on_the_box.start()
        self.addCleanup(on_the_box.stop)
        self.argv = derive.derive_argv(self.base, self.plan, self.spec)

    def test_both_goldens_land_in_the_clone_under_their_own_names(self):
        names = [disk.name for disk in self.plan.disks]
        self.assertEqual(names, ["win311-golden.qcow2", "games-golden.qcow2"])
        joined = " ".join(self.argv)
        for disk in self.plan.disks:
            self.assertIn(f"file={disk}", joined)

    def test_the_second_drive_keeps_its_index(self):
        # index=1 is part of the device set; only file= moved.
        self.assertIn("index=1", " ".join(self.argv))

    def test_the_chardev_backend_moves_and_the_device_set_does_not(self):
        self.assertIn(f"path={self.plan.root}/serial.sock", " ".join(self.argv))
        deviceset.assert_same_device_set(self.base.argv, self.argv, expect_binary=self.argv[0])
        self.assertEqual(deviceset.signature(self.base.argv), deviceset.signature(self.argv))

    def test_the_declared_invariants_survive(self):
        derive.assert_invariants(self.spec, self.argv)
        self.assertIn("-bios", self.argv)

    def test_a_lost_invariant_is_named(self):
        stripped = [tok for tok in self.argv if "bios-256k-int16if.bin" not in tok and tok != "-bios"]
        with self.assertRaises(derive.InvariantError) as caught:
            derive.assert_invariants(self.spec, stripped)
        self.assertIn("bios-256k-int16if.bin", str(caught.exception))

    def test_a_seed_count_that_disagrees_with_the_launcher_is_refused(self):
        doc = json.loads((REPO / "registry" / "walkin" / "win311.json").read_text())
        doc["seed"] = {"disks": [doc["seed"]["disks"][0]], "readOnly": True}
        one_disk = spec_mod.parse_spec(doc, "test")
        with self.assertRaises(derive.InvariantError):
            derive.derive_argv(self.base, derive.plan_for(one_disk, 1, 256), one_disk)

    def test_netdev_id_is_an_assertion_not_a_rename(self):
        doc = json.loads((REPO / "registry" / "walkin" / "win311.json").read_text())
        doc["overrides"]["netdev"]["id"] = "n7"
        renamed = spec_mod.parse_spec(doc, "test")
        with self.assertRaises(deviceset.DeviceSetError):
            derive.derive_argv(self.base, derive.plan_for(renamed, 1, 256), renamed)


if __name__ == "__main__":
    unittest.main()
