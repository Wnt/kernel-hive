"""The MPS-803's pages: codes, line spacing, and data that means harm."""

import struct
import sys
import time
import unittest
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "prints"))
from as_pages import mps803  # noqa: E402


def dots(printer: mps803.Printer) -> dict[int, set[int]]:
    """Dot line below the first one of the first page -> columns with ink."""
    return {
        page * mps803.FORM + y - mps803.TOP: {x for x, dot in enumerate(row) if dot}
        for page, form in enumerate(printer.forms)
        for y, row in form.items()
    }


class Mps803(unittest.TestCase):
    def setUp(self):
        # A made-up letter shape, one full column at the left, for every code.
        self.rom = mock.patch.object(mps803, "_shapes", lambda: {c: b"\x7f\0\0\0\0\0" for c in range(512)})
        self.rom.start()
        self.addCleanup(self.rom.stop)

    def printed(self, data: bytes) -> dict[int, set[int]]:
        printer = mps803.Printer()
        printer.feed(data)
        printer.pages()
        return dots(printer)

    def test_dot_graphics_leave_no_gap_and_letters_do(self):
        self.assertEqual(sorted(self.printed(b"\x08\xff\r\xff\r")), list(range(14)))
        self.assertEqual(sorted(self.printed(b"A\rA\r")), [*range(7), *range(12, 19)])

    def test_the_top_dot_is_bit_0(self):
        self.assertEqual(self.printed(b"\x08\x81\xc0\r"), {0: {0}, 6: {1}})

    def test_repeat_and_places(self):
        self.assertEqual(self.printed(b"\x08\x1a\x05\x81\r")[0], set(range(5)))
        self.assertEqual(self.printed(b"\x1b\x10\x01\x00\x08\x81\r")[0], {256})
        self.assertEqual(self.printed(b"\x1040A\r")[0], {240})

    def test_a_tab_is_not_text(self):
        # The bytes after 16 and 27 may look like codes of their own.
        self.assertEqual(self.printed(b"\x1b\x10\x00\x0d\x08\x81\r")[0], {13})

    def test_double_width_and_reverse(self):
        self.assertEqual(self.printed(b"\x0eA\r")[0], {0, 1})
        self.assertEqual(self.printed(b"\x12A\r")[0], {1, 2, 3, 4, 5})

    def test_a_long_line_goes_on_below(self):
        self.assertEqual(sorted(self.printed(b"A" * 81 + b"\r")), [*range(7), *range(12, 19)])

    def test_a_last_line_without_a_return_is_printed(self):
        self.assertEqual(self.printed(b"A")[0], {0})

    def test_nothing_makes_no_page(self):
        self.assertEqual(mps803.pages(b"\r\r\r\x91"), [])

    def test_a_page_is_the_whole_form(self):
        first, second = mps803.pages(b"A\r" * 67)
        self.assertEqual(struct.unpack(">II", first[16:24]), (1368, 1584))
        at = first.index(b"IDAT")
        rows = zlib.decompress(first[at + 4 : at + 4 + struct.unpack(">I", first[at - 4 : at])[0]])
        line = rows[2 * mps803.TOP * 1369 + 1 :]
        self.assertEqual(line[:108], b"\xff" * 108)  # the margin with the holes
        self.assertLess(line[109], 64)
        self.assertNotEqual(first, second)

    def test_a_page_of_geos_is_one_form(self):
        # What its driver sends: 94 rows of 8 lines as lines of 7 dots, and feeds up to the next form.
        page = b"\x11\x0f\x08\xff\r" * 108 + b"\n" * 5 + b"\x0f"
        self.assertEqual([len(mps803.pages(page * n)) for n in (1, 2, 3)], [1, 2, 3])

    def test_a_page_of_geos_that_still_comes_is_not_finished(self):
        page = b"\x11\x0f\x08\xff\r" * 3 + b"\n" * 110 + b"\x0f"
        self.assertFalse(mps803.unfinished(page))
        for cut in (3, 4, 9, len(page) - 1):
            self.assertTrue(mps803.unfinished(page[:cut]), cut)
        # From BASIC a line of dots is a whole printout, also when nothing switched them off.
        for whole in (b"", b"HELLO\r", b"\x08\xff\xff\r", b"\x0eWIDE\x0f\r"):
            self.assertFalse(mps803.unfinished(whole), whole)

    def test_what_means_harm_ends(self):
        began = time.monotonic()
        self.assertEqual(len(mps803.pages(b"\x08" + b"\x1a\x00\xff" * 200_000)), mps803.MOST_PAGES)
        mps803.pages(b"\r" * 200_000 + b"A")
        for cut in (b"\x10", b"\x104", b"\x1b", b"\x1b\x10", b"\x1b\x10\xff\xffA", b"\x08\x1a", b"\x08\x1a\x05"):
            mps803.pages(cut)
        self.assertLess(time.monotonic() - began, 60)


class WithoutRom(unittest.TestCase):
    def test_dots_print_and_letters_do_not(self):
        with mock.patch.object(mps803, "ROM", Path("/nonexistent")):
            self.assertEqual(mps803.pages(b"A\r"), [])
            self.assertEqual(len(mps803.pages(b"\x08\xff\r")), 1)


if __name__ == "__main__":
    unittest.main()
