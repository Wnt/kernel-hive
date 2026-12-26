"""What the machines sent their printers becomes printouts (scripts/prints/keeper.py)."""

from __future__ import annotations

import os
import struct
import sys
import tempfile
import types
import unittest
import zlib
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

    def test_a_slow_printer_may_take_longer(self):
        slow, usual = self.source(idle=12, longest=3600), self.source(idle=12)
        for now in range(10, 330, 10):
            self.send(b"LINE\n")
            slow.look(now)
        self.assertEqual(self.paper(), [])
        slow.look(340)
        [whole] = self.paper()
        self.assertEqual(whole.count(b"LINE"), 32)
        self.assertEqual(usual.longest, keeper.LONGEST_S)

    def test_a_page_the_machine_stopped_in_is_waited_for(self):
        source = self.source(idle=12, longest=3600, **{"as": "mps803"})
        self.send(b"\x0f\x08\xff\r\x0f\x08\xff")
        source.look(1)
        source.look(1000)
        self.assertFalse((self.root / "out").exists())
        self.send(b"\xff\r\n\x0f")
        source.look(1001)
        source.look(1014)
        self.assertEqual(len(list((self.root / "out" / "vax").iterdir())), 1)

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

    def test_png_pages_are_made_anew_and_a_wrong_one_is_left_out(self):
        from as_pages import pngs

        good = png.png(3, [b"\x00\x80\xff"] * 2, bits=8)
        extra = good[:33] + png._chunk(b"tEXt", b"who") + good[33:]
        fifth = png.file(3, 2, 8, b"\x05abc\0abc")  # there is no fifth filter
        wrong = [
            png.png(8, [b"\xff"] * 2),  # one bit to a dot
            png.png(1701, [bytes(1701)], bits=8),
            png.file(3, 2, 8, bytes(9)),  # more dots than it says
            png.file(3, 2, 8, bytes(7)),
            good[:-20],
            fifth,
            pngs.MARK,
        ]
        self.assertEqual(pngs.pages(b"noise" + good + b"".join(wrong) + extra), [good, good])
        self.assertEqual(pngs.pages(b""), [])
        self.assertEqual(len(pngs.pages(good * 40)), pngs.MOST_PAGES)

    def test_a_line_printed_over_is_one_line(self):
        self.assertEqual(keeper.clean(b"TOTAL\r_____\nBOLD\rBOLD\r\n\rA\r  B\r\fEND\r"), "TOTAL\nBOLD\nA B\fEND")
        self.assertEqual(keeper.clean(b"_____\rTOTAL SUM"), "TOTAL SUM")

    def job(self, name: str, number=1, kind="JOB", text="RESULT\n"):
        def page(what):
            line = f"****A {what} {kind} {number:4}  {name:8}  A TITLE    ROOM  2.30.04 PM  PRINTER3 {what}  A****\n"
            return f"  BIG LETTERS\n\n{line * 4}"

        return f"{page(' START')}\f{text}\r\f{page('  END ')}\f".encode()

    def test_a_file_may_be_in_russian(self):
        source = self.source(code="utf-8")
        self.send("КОНЕЦ\r_____\nИТМ И ВТ\x07 ⏨\u202e".encode() + b"\xd0")
        source.look(1)
        source.look(9)
        self.assertEqual(self.paper(), ["КОНЕЦ\nИТМ И ВТ ⏨".encode()])

    def test_a_pause_before_the_last_line_is_no_end(self):
        source = self.source(code="utf-8", ends=r"\*АЦПУ-0 ", longest=900)
        self.send("СЧЕТ\n".encode())
        source.look(1)
        source.look(60)
        self.assertEqual(self.paper(), [])
        self.send("*АЦПУ-0 *\n".encode())
        source.look(61)
        source.look(64)
        self.assertEqual(self.paper(), ["СЧЕТ\n*АЦПУ-0 *\n".encode()])

    def test_jobs_are_cut_at_their_separator_pages(self):
        source = self.source(cut="jobs", skip="STC")
        whole = self.job("PRIMES#1") + self.job("MF1", 2, "STC") + self.job("HERC01", 3, "TSU")
        self.send(whole[:-30])
        source.look(1)
        self.send(whole[-30:])
        source.look(900)  # a printer may be stopped for as long as it likes
        [first, second] = sorted((self.root / "out" / "vax").iterdir())
        self.assertTrue(first.name.endswith("-PRIMES$1.txt"))
        self.assertTrue(second.name.endswith("-HERC01.txt"))
        self.assertEqual(first.read_bytes().count(b"\f"), 3)
        self.assertTrue(second.read_bytes().startswith(b"  BIG LETTERS\n"))
        self.assertIn(b"\fRESULT\n\f", second.read_bytes())

    def test_a_job_whose_beginning_was_not_seen_is_left_out(self):
        old, seen = self.job("PRIMES").split(b"RESULT")
        self.send(old)
        source = self.source(cut="jobs")
        self.send(b"RESULT" + seen + self.job("NEXT", 2))
        source.look(1)
        [only] = (self.root / "out" / "vax").iterdir()
        self.assertTrue(only.name.endswith("-NEXT.txt"))

    def test_the_repository_s_own_sources_are_sound(self):
        for source in keeper.sources(ROOT / "scripts" / "prints" / "sources", self.root, self.root):
            self.assertRegex(source.name, r"\A[A-Z0-9]{1,8}\Z")
            self.assertIn(source.cut, ("idle", "jobs", "log", "pages"))


class PageFiles(unittest.TestCase):
    """An emulator that writes a file a page (PERQemu and its Canon)."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.output = self.root / "work" / "Output"
        self.output.mkdir(parents=True)
        self.page("000", 0)
        spec = {"file": "work/Output", "cut": "pages", "idle": 40, "as": "perqcanon", "name": "CANON"}
        self.made = keeper.Pages("perq", spec, self.root, self.root / "out")
        self.made.look(0)

    def page(self, name: str, white: int, sound: bool = False):
        """A page of 16 by 4 dots, its first `white` ones white, with the emulator's wrong sum at the end."""
        row = (0xFFFF << 16 - white & 0xFFFF).to_bytes(2)
        packed = zlib.compress((b"\0" + row) * 4)
        body = packed if sound else packed[:-4] + b"\1\2\3\4"
        head = png._chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 4, 1, 0, 0, 0, 0))
        data = b"\x89PNG\r\n\x1a\n" + head + png._chunk(b"IDAT", body) + png._chunk(b"IEND", b"")
        (self.output / f"LBP-CX_{name}.png").write_bytes(data)

    def look(self, *times):
        for now in times:
            self.made.look(now)

    def paper(self):
        out = self.root / "out" / "perq"
        return [len(list(folder.iterdir())) for folder in sorted(out.iterdir())] if out.exists() else []

    def test_a_page_is_there_at_once_and_the_next_one_joins_it(self):
        self.assertEqual(self.paper(), [])
        self.page("001", 8)
        self.look(1, 2)
        self.assertEqual(self.paper(), [1])
        self.page("002", 9, sound=True)
        self.look(20, 21)
        self.assertEqual(self.paper(), [2])
        self.page("003", 9)
        self.look(90, 91)
        self.assertEqual(self.paper(), [2, 1])

    def test_the_picture_is_half_as_wide_and_grey(self):
        self.page("001", 9)
        self.look(1, 2)
        [page] = (self.root / "out" / "perq").glob("*/1.png")
        rows = zlib.decompress(page.read_bytes()[41:-16])
        self.assertEqual(rows, (b"\0" + b"\xff" * 4 + b"\x80" + b"\0" * 3) * 2)

    def test_a_reset_takes_the_paper_away(self):
        self.page("001", 8)
        self.look(1, 2)
        self.output.rename(self.root / "old")
        self.output.mkdir()
        self.look(3)
        self.assertEqual(self.paper(), [])
        self.page("000", 8)
        self.look(4, 5)
        self.assertEqual(self.paper(), [1])

    def test_no_link_and_no_foreign_picture_is_drawn(self):
        self.page("001", 8)
        (self.output / "LBP-CX_001.png").rename(self.root / "secret.png")
        os.symlink(self.root / "secret.png", self.output / "LBP-CX_001.png")
        (self.output / "LBP-CX_002.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\xff" * 40)
        (self.output / "LBP-CX_003.png").write_bytes(png.png(16, [b"\0" * 16] * 2, bits=8))
        with mock.patch("sys.stderr"):
            self.look(1, 2, 3)
        self.assertEqual(self.paper(), [])
        self.output.rename(self.root / "old")
        os.symlink(self.root / "old", self.output)
        self.page("004", 8)
        self.look(4, 5)
        self.assertEqual(self.paper(), [])


if __name__ == "__main__":
    unittest.main()
