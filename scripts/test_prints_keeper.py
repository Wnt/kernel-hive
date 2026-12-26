"""What the machines sent their printers becomes printouts (scripts/prints/keeper.py)."""

from __future__ import annotations

import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "prints"))

import keeper  # noqa: E402
import png  # noqa: E402


class Keeper(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.file = self.root / "lp.txt"
        self.file.write_bytes(b"")

    def source(self, **spec):
        made = keeper.Source(
            "vax", {"file": "lp.txt", "cut": "idle", "name": "LP", **spec}, self.root, self.root / "out"
        )
        made.look(0)
        return made

    def send(self, data: bytes):
        with self.file.open("ab") as f:
            f.write(data)

    def paper(self):
        return [path.read_bytes() for path in sorted((self.root / "out" / "vax").glob("*.txt"))]

    def test_a_printout_ends_when_nothing_more_comes(self):
        source = self.source(idle=2)
        self.send(b"ONE\r\n")
        source.look(1)
        self.send(b"\x07TWO\f")
        source.look(2)
        self.assertFalse((self.root / "out").exists())
        source.look(4.1)
        self.send(b"NEXT")
        source.look(5)
        source.look(8)
        self.assertEqual(self.paper(), [b"ONE\nTWO\f", b"NEXT"])

    def test_a_carriage_control_moves_the_paper_and_is_not_printed(self):
        source = self.source(carriage=True)
        self.send(b"1TITLE\n 1965\n0NEXT\n-LAST\n")
        source.look(1)
        source.look(9)
        self.assertEqual(self.paper(), [b"\fTITLE\n1965\n\nNEXT\n\n\nLAST\n"])

    def test_what_was_printed_before_is_not_printed_again(self):
        self.send(b"OLD")
        source = self.source()
        source.look(9)
        self.assertFalse((self.root / "out").exists())

    def test_a_reset_takes_the_paper_away(self):
        source = self.source()
        self.send(b"A LETTER")
        source.look(1)
        source.look(4)
        self.assertEqual(len(self.paper()), 1)
        self.file.write_bytes(b"HI")
        source.look(5)
        self.assertEqual(self.paper(), [])
        source.look(8)
        self.assertEqual(self.paper(), [b"HI"])

    def test_a_console_is_one_text_that_grows(self):
        self.send(b"boot\nKHREADY\nlogin: ")
        source = self.source(cut="log", drop="KHREADY", lines=3)
        source.look(2)
        self.send(b"root\n#\n")
        source.look(4)
        self.assertEqual(self.paper(), [b"boot\nlogin: ", b"login: root\n#\n"])

    def test_no_link_of_the_emulator_is_followed(self):
        (self.root / "secret").write_bytes(b"SECRET")
        self.file.unlink()
        os.symlink(self.root / "secret", self.file)
        source = self.source(cut="log")
        source.look(5)
        self.assertFalse((self.root / "out").exists())

    def test_pages_are_laid_all_at_once_and_a_bad_one_stops_nothing(self):
        source = self.source(**{"as": "fake"})
        fake = types.SimpleNamespace(pages=lambda data: [png.png(8, [data[:1]] * 2)] * 2)
        with mock.patch.object(keeper.importlib, "import_module", return_value=fake):
            self.send(b"\xaa")
            source.look(1)
            source.look(4)
        source.kind = "nosuch"
        with mock.patch("sys.stderr"):
            self.send(b"\xaa")
            source.look(5)
            source.look(8)
        [folder] = (self.root / "out" / "vax").iterdir()
        self.assertEqual(sorted(path.name for path in folder.iterdir()), ["1.png", "2.png"])
        self.assertTrue((folder / "1.png").read_bytes().startswith(b"\x89PNG"))

    def test_only_the_newest_are_kept(self):
        source = self.source()
        for i in range(13):
            source.print(b"%d" % i)
        self.assertEqual(self.paper()[0], b"3")

    def test_the_repository_s_own_sources_are_sound(self):
        for source in keeper.sources(ROOT / "scripts" / "prints" / "sources", self.root, self.root):
            self.assertRegex(source.name, r"\A[A-Z0-9]{1,8}\Z")
            self.assertIn(source.cut, ("idle", "log"))


if __name__ == "__main__":
    unittest.main()
