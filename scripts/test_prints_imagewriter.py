"""What a computer sends an ImageWriter becomes pages (scripts/prints/as_pages/imagewriter.py)."""

from __future__ import annotations

import random
import struct
import sys
import time
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "prints"))

from as_pages import imagewriter  # noqa: E402

LEFT, START = imagewriter.LEFT, imagewriter.START


def picture(page: bytes) -> list[bytes]:
    wide, high = struct.unpack(">II", page[16:24])
    size = struct.unpack(">I", page[33:37])[0]
    raw = zlib.decompress(page[41 : 41 + size])
    return [raw[y * (wide + 1) + 1 : (y + 1) * (wide + 1)] for y in range(high)]


def ink(rows: list[bytes]) -> tuple[int, int, int, int]:
    """The box around what is printed: left, top, right, bottom."""
    down = [y for y, row in enumerate(rows) if min(row) < 255]
    over = [x for y in down for x, dot in enumerate(rows[y]) if dot < 255]
    return min(over), down[0], max(over) + 1, down[-1] + 1


class ImageWriter(unittest.TestCase):
    def one(self, data: bytes) -> list[bytes]:
        [page] = imagewriter.pages(data)
        return picture(page)

    def test_a_page_is_the_whole_form(self):
        rows = self.one(b"HELLO\r\n")
        self.assertEqual((len(rows[0]), len(rows)), (1368, 1584))

    def test_nothing_printed_is_no_page(self):
        self.assertEqual(imagewriter.pages(b"\x1bc\x1bE\r\n\r\n\x0c"), [])

    def test_an_inch_is_an_inch_in_every_pitch(self):
        for code, dpi in imagewriter.PITCHES.items():
            dots = b"\x1b%c\x1bG%04d" % (code, dpi) + b"\xff" * dpi
            left, top, right, bottom = ink(self.one(dots))
            self.assertEqual((left, top, bottom), (LEFT, START, START + 16))
            self.assertAlmostEqual(right - left, 144, delta=1)

    def test_graphics_lie_where_the_head_is(self):
        self.assertEqual(ink(self.one(b"\x1bn\x1bT16\r\n\x1bF0072\x1bG0001\x01"))[:2], (LEFT + 144, START + 16))
        self.assertEqual(ink(self.one(b"\x1bn\x1bG0001\x80"))[1], START + 14)
        self.assertEqual(ink(self.one(b"\x1bn\x1bV0036\x01"))[2], LEFT + 72)
        self.assertEqual(ink(self.one(b"\x1bn\x1bg001" + b"\1" * 8))[2], LEFT + 16)

    def test_data_that_looks_like_a_code_is_data(self):
        self.assertEqual(ink(self.one(b"\x1bn\x1bS0004\x1b\x0c\x1bG"))[1:], (START, LEFT + 8, START + 14))

    def test_two_passes_half_a_dot_apart_fill_the_gaps(self):
        rows = self.one(b"\x1bP\x1bT01\x1bG0001\x05\r\n\x1bG0001\x05\r\n")
        self.assertEqual([y for y in range(20) if rows[START + y][LEFT] < 255], [0, 1, 2, 4, 5, 6])

    def test_the_paper_goes_back(self):
        self.assertEqual(ink(self.one(b"\r\n\r\n\x1br\r\n\x1bfA"))[1], START + 24)
        self.assertEqual(ink(self.one(b"\x1br\r\n\r\nA"))[1], START - 48)

    def test_letters_lines_and_margins(self):
        left, top, right, bottom = ink(self.one(b"\x1bNH\r\nH"))
        self.assertEqual((top, bottom), (START, START + 24 + 14))
        self.assertAlmostEqual(right - left, 6 * 144 / 80, delta=1)
        self.assertAlmostEqual(ink(self.one(b"\x1bN\x1bL010H"))[0] - left, 144, delta=1)
        self.assertEqual(ink(self.one(b"\x1bXH"))[3], START + 18)
        wide = ink(self.one(b"\x1bN\x0eH"))
        self.assertAlmostEqual(wide[2] - wide[0], 12 * 144 / 80, delta=1)
        self.assertEqual(self.one(b"\x1bR003A"), self.one(b"AAA"))
        self.assertEqual(self.one(b"\x1bD\x00\x20\xc1"), self.one(b"A"))

    def test_letters_the_computer_sent(self):
        rows = self.one(b"\x1bn\x1b-\x1bI&c\x01\x01\x01\x04\x1b'&\x1b$")
        self.assertEqual(ink(rows), (LEFT, START + 2, LEFT + 6, START + 4))

    def test_a_form_feed_begins_a_page(self):
        self.assertEqual(len(imagewriter.pages(b"A\x0cB\x0c")), 2)
        pages = [ink(picture(page)) for page in imagewriter.pages(b"A\x0cA")]
        self.assertEqual(pages[0], pages[1])
        self.assertEqual(len(imagewriter.pages(b"A" + b"\r\n" * 66 + b"B")), 2)

    def test_no_data_can_ask_for_much(self):
        began = time.monotonic()
        self.assertLessEqual(len(imagewriter.pages(b"A\x0c" * 100_000)), imagewriter.MOST_PAGES)
        imagewriter.pages(b"\x1bV9999\xff" * 40_000)
        imagewriter.pages(b"\x1bR999W\r" * 40_000)
        for data in (
            b"\x1bG9999",
            b"\x1bG",
            b"\x1b",
            b"\x1bI",
            b"\x1b(",
            b"\x1d",
            b"\x1f",
            b"\x1bT",
            b"\x1bIA",
            b"\x1bRx",
        ):
            imagewriter.pages(data)
        self.assertLess(time.monotonic() - began, 120)

    def test_noise_does_not_stop_it(self):
        dice = random.Random(8510)
        for _ in range(60):
            data = b"".join(
                b"\x1b" + bytes([dice.randrange(32, 127)]) + dice.randbytes(dice.randrange(6)) for _ in range(400)
            )
            for page in imagewriter.pages(data):
                self.assertTrue(page.startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
