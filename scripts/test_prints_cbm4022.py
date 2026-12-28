"""The CBM 4022's pages: codes, secondary addresses, formats, and data that means harm."""

import contextlib
import random
import sys
import time
import unittest
from decimal import InvalidOperation
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "prints"))
from as_pages import cbm4022  # noqa: E402

LINE, TOP = cbm4022.SPACING, cbm4022.TOP


def to(address: int, data: bytes) -> bytes:
    return b"".join(bytes((address, c)) for c in data)


class Cbm4022(unittest.TestCase):
    def setUp(self):
        # A made-up letter: its first column has the seven dots, and a small one's second column too.
        shapes = {c: b"\x7f\0\0\0\0\0" if c < 256 else b"\x7f\x7f\0\0\0\0" for c in range(512)}
        rom = mock.patch.object(cbm4022, "_shapes", lambda: shapes)
        rom.start()
        self.addCleanup(rom.stop)

    def printed(self, *data: bytes) -> dict[int, set[int]]:
        """Step below the first line's top -> columns with ink, for the top dots of each line."""
        printer = cbm4022.Printer()
        printer.feed(b"".join(data))
        printer.pages()
        lines = {}
        for at, dots in printer.ink.items():
            if at - 2 not in printer.ink:
                lines[at - TOP] = {x for x, dot in enumerate(dots) if dot}
        return lines

    def text(self, *data: bytes) -> str:
        with mock.patch.object(cbm4022.Printer, "letter", lambda self, code, _: seen.append(chr(code))):
            seen: list[str] = []
            self.printed(*data)
        return "".join(seen)

    def test_lines_and_columns(self):
        self.assertEqual(self.printed(to(0, b"AB\rA\r")), {0: {0, 6}, LINE: {0}})

    def test_small_letters_by_code_and_by_address(self):
        self.assertEqual(self.printed(to(0, b"A\x11A\x91A\rA\r")), {0: {0, 6, 7, 12}, LINE: {0}})
        self.assertEqual(self.printed(to(7, b"A\rA\r")), {0: {0, 1}, LINE: {0, 1}})
        self.assertEqual(self.printed(to(7, b"\r"), to(0, b"A\r"), to(8, b"\r"), to(0, b"A\r")), {0: {0, 1}, LINE: {0}})

    def test_each_enhance_makes_wider_until_the_line_ends(self):
        self.assertEqual(self.printed(to(0, b"\x01A\x01A\x81A\rA\r")), {0: {0, 1, 12, 13, 14, 30}, LINE: {0}})

    def test_reverse_and_the_codes_in_quotes(self):
        self.assertEqual(self.printed(to(0, b"\x12A\x92A\r"))[0], {1, 2, 3, 4, 5, 6})
        self.assertEqual(self.text(to(0, b'"\x11\x93"\x11A\r')), '"Q\xd3"A')

    def test_a_long_line_goes_on_below(self):
        self.assertEqual(sorted(self.printed(to(0, b"A" * 81 + b"\r"))), [0, LINE])

    def test_a_return_without_a_feed_prints_over(self):
        self.assertEqual(self.printed(to(0, b"A\x8d A\r")), {0: {0, 6}})

    def test_line_spacing_may_be_any_number(self):
        self.assertEqual(sorted(self.printed(to(6, b"\x90\r"), to(0, b"A\rA\r"))), [0, 144])
        self.assertEqual(sorted(self.printed(to(6, b"\x0d\r"), to(0, b"A\r\rA\r"))), [0, 26])

    def test_a_letter_of_ones_own(self):
        own = to(5, bytes((0x40, 0, 0x0D, 0, 0, 0x40)) + b"\r")
        self.assertEqual(self.printed(own, to(0, b"\xfe\r"))[0], {0, 5})

    def test_pages(self):
        lines = self.printed(to(3, b" 20 \r"), to(0, b"\x93" + b"A\r" * 15))
        self.assertEqual(sorted(lines), [LINE * n for n in [*range(3, 17), 23]])
        self.assertEqual(sorted(self.printed(to(0, b"\x93A\r\x13A\r"))), [LINE * 3, LINE * 66])

    def test_formats_of_the_manual(self):
        for form, data, want in (
            ("99", "77", "77"),
            ("$9999", "99", "$  99"),
            ("$99.99", "77", "$77.00"),
            ("$99.99-", "-77", "$77.00-"),
            ("$99.99-", "77", "$77.00 "),
            ("S$99.99", "77", "+$77.00"),
            ("ZZZZ", "77", "0077"),
            ("ZZZ.99", "77", "077.00"),
            ("999.99", "77", " 77.00"),
            ("S.999", "1.5E-02", "+.015"),
            ("Z.999-", "-1.5E-02", "0.015-"),
            ("$$$.99", ".05", "  $.05"),
            (".99", "77", "***"),
        ):
            self.assertEqual(cbm4022.number(form, data), want, (form, data))
        self.assertEqual(cbm4022.formatted("AAA AAA \x12|99", "ABCD\x1d\xa0\x1d 7 "), "ABC \xa0   | 7")
        self.assertRaises(InvalidOperation, cbm4022.formatted, "99", "SEVEN")

    def test_a_format_that_does_not_fit_prints_the_data(self):
        self.assertEqual(self.text(to(2, b"99\r"), to(1, b"SEVEN\r")), "SEVEN")
        self.assertEqual(self.text(to(2, b"99\r"), to(1, b" 7 \r")), " 7")
        self.assertEqual(self.text(to(1, b"AS IT IS\r")), "AS IT IS")

    def test_nothing_makes_no_page(self):
        self.assertEqual(cbm4022.pages(to(0, b"\r\r\x13") + b"\0"), [])

    def test_an_open_line_is_not_the_end(self):
        self.assertTrue(cbm4022.unfinished(to(0, b"A")))
        self.assertFalse(cbm4022.unfinished(to(0, b"A\r")))

    def test_harm(self):
        chance = random.Random(4022)
        began = time.time()
        for _ in range(20):
            data = bytes(chance.choice((chance.randrange(11), chance.randrange(256))) for _ in range(20000))
            self.assertLessEqual(len(cbm4022.pages(data)), cbm4022.MOST_PAGES)
        for field in ("$" * 80, "9" * 80, "Z" * 40 + "." + "Z" * 39):
            for value in ("1E99", "1E-99", "9" * 200, "NaN", "1E999999999", "-0", "."):
                with contextlib.suppress(InvalidOperation):
                    self.assertEqual(len(cbm4022.number(field, value)), 80)
        self.assertLess(time.time() - began, 60)


if __name__ == "__main__":
    unittest.main()
