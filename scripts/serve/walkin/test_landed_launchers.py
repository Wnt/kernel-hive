"""Every landed walk-in station can still be copied from its station's launcher.

A launcher is changed for the station's own sake, and the copies are read from the
same file. Run it after any change to a launcher named in registry/walkin/:

    cd scripts && python3 -m unittest serve.walkin.test_landed_launchers
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from unittest import mock

from . import derive
from . import spec as spec_mod

REPO = Path(__file__).resolve().parents[3]
# An emulator pinned by its absolute path is on the box, not where the tests run.
EXISTS = mock.patch.object(derive.Path, "exists", lambda self: True)


class LandedLauncherTests(unittest.TestCase):
    def each(self):
        for path in sorted((REPO / "registry" / "walkin").glob("*.json")):
            spec = spec_mod.load_spec(path)
            base = derive.read_launcher(spec, REPO)
            plan = derive.plan_for(spec, 1, 256)
            with self.subTest(station=spec.station), EXISTS:
                yield spec, plan, derive.derive_argv(base, plan, spec)

    def test_a_copy_opens_no_socket_outside_its_own_folder(self):
        # The museum's telephone exchange listens at the stations' modem sockets.
        for _, plan, argv in self.each():
            for path in re.findall(r"(?:path=|unix:)([^,\s]+)", " ".join(argv)):
                self.assertTrue(path.startswith(f"{plan.root}/"), path)

    def test_a_copy_names_nothing_of_the_main_station(self):
        for spec, _, argv in self.each():
            self.assertNotIn(f"/stations/{spec.station}/", " ".join(argv))


if __name__ == "__main__":
    unittest.main()
