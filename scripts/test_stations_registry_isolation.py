"""Isolation rule: every emulator starts unprivileged, or is on the shrinking list."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from stations_registry import validate_isolation as vi
from stations_registry.loading import load


def row(runtime: dict, ident: str = "x") -> dict:
    return {"id": ident, "runtime": runtime}


class IsolationRuleTest(unittest.TestCase):
    def verdict(self, text: str) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "l.sh").write_text(text)
            return vi.isolated(row({"qemu": {"mode": "verbatim", "launcher": "l.sh"}}), Path(tmp))

    def test_launcher_forms(self) -> None:
        self.assertTrue(self.verdict("nohup kh-emu-run x -- qemu-system-i386 \\\n -m 4 &\n"))
        self.assertTrue(self.verdict("kh-emu-run --net inherit \\\n  x -- /opt/a/bin/a &\n"))
        self.assertTrue(self.verdict("systemd-nspawn --private-users=100:65536 -D x\n"))
        self.assertFalse(self.verdict("systemd-nspawn -D x\n"))
        self.assertFalse(self.verdict("# kh-emu-run x -- qemu\nnohup qemu-system-i386 -m 4 &\n"))

    def test_generic_and_shared_launchers(self) -> None:
        self.assertTrue(vi.isolated(row({"qemu": {"mode": "generic", "emitArgs": ["--isolated"]}})))
        self.assertFalse(vi.isolated(row({"qemu": {"mode": "generic", "emitArgs": ["--tile", "x"]}})))
        x11 = {"launcher": "streamhost/stations/mame-native/x11-runtime.sh"}
        shared = row({"x11": x11, "stationEnv": {"SH_EMU_ISOLATION": "1"}})
        self.assertFalse(vi.isolated(shared), "the registry row is a record and never reaches the box")
        text = vi.isolate_fixture(shared, "SH_X=1\n")
        self.assertEqual(vi.isolate_fixture(shared, text), text)
        self.assertIn("\nSH_EMU_ISOLATION=1\n", text)
        self.assertTrue(vi.isolated({**shared, "_fixtureEnv": {"SH_EMU_ISOLATION": "1"}}))

    def test_the_list_only_shrinks(self) -> None:
        done = row({"qemu": {"mode": "generic", "emitArgs": ["--isolated"]}}, "a")
        new = row({"qemu": {"mode": "generic", "emitArgs": []}}, "b")
        errors: list[str] = []
        vi.validate_isolation([done], errors, waiting=set())
        self.assertEqual(errors, [])
        vi.validate_isolation([done, new], errors, waiting={"a", "gone"})
        self.assertEqual(len(errors), 3, errors)

    def test_a_copied_station_is_put_on_the_runner(self) -> None:
        for command in ("qemu-system-i386", "/opt/q/bin/qemu-system-ppc", '"$QEMU"', '"${BEOS_QEMU:-/opt/q/qemu"'):
            text = vi.isolate(row({"qemu": {"mode": "verbatim"}}), f"nohup {command} -m 4 &\n")
            self.assertEqual(text, f"nohup kh-emu-run x -- {command} -m 4 &\n")
            self.assertEqual(vi.isolate(row({}), text), text)
        copied = row({"qemu": {"mode": "generic", "emitArgs": ["--tile", "x", "--fps", "30"]}})
        vi.isolate(copied, "")
        self.assertTrue(vi.isolated(copied))

    def test_every_pending_qemu_launcher_can_be_converted(self) -> None:
        for path in sorted((vi.REPO / "streamhost/stations").glob("*/qemu-streamhost.sh")):
            if path.parent.name in vi.pending() - {"openvms"}:
                self.assertIn("kh-emu-run x -- ", vi.isolate(row({}), path.read_text()), path.parent.name)

    def test_the_repository_passes(self) -> None:
        errors: list[str] = []
        vi.validate_isolation(load()[1], errors)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
