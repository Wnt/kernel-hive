"""`streamhost-station.sh --pin-machine`: a launcher that names its machine with `-M` keeps it."""

from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "streamhost/scripts/streamhost-station.sh").read_text()
MATCH = re.search(r"^pin_machine_file\(\) \{.*?^\}$", SOURCE, re.M | re.S)
FUNCTION = MATCH.group(0) if MATCH else ""


def pin(text: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        launcher = Path(tmp) / "qemu-streamhost.sh"
        launcher.write_text(text)
        subprocess.run(["bash", "-c", f'{FUNCTION}\npin_machine_file "$1"', "_", str(launcher)], check=True)
        return launcher.read_text()


class PinMachineTest(unittest.TestCase):
    def test_a_machine_named_with_m_is_left_alone(self) -> None:
        for text in ("qemu -M C3700 -smp 1 -m 1024\n", "qemu \\\n  -M pseries -smp 1\n"):
            self.assertEqual(pin(text), text)

    def test_no_machine_gets_the_pc_type(self) -> None:
        self.assertEqual(pin("qemu -smp 1 -m 64\n"), "qemu -smp 1 -machine pc-i440fx-11.0 -m 64\n")
        self.assertIn("-machine pc-i440fx-11.0", pin("# not -M here\nqemu -smp 1\n"))

    def test_the_pc_alias_is_versioned(self) -> None:
        self.assertEqual(pin("qemu -machine pc,acpi=off -smp 1\n"), "qemu -machine pc-i440fx-11.0,acpi=off -smp 1\n")


if __name__ == "__main__":
    unittest.main()
