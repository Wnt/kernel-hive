"""The Commodore MPS-803's language, drawn as pages.

Codes, dot pitch (1/60 by 1/72 inch), wire and line spacing are those of the "MPS-803 Printer
User's Guide" (Commodore, 1984; the codes in chapter 3, the numbers in appendix A). The shapes
of the letters are the printer's own: they are read from its ROM, which comes with VICE on the
museum's machine and is not in this repository. Without it a page of dots still prints, and
letters are left out.
"""

from __future__ import annotations

from itertools import product
from pathlib import Path

from png import png

ROM = Path("/data/vms/streamhost/assets/c64/vice-native/share/vice/PRINTER/mps803-D7811G-111-U32053A.bin")
#: Where the 160 shapes begin in it, six columns each, the top dot in bit 0.
SHAPES = 0xC3F

ACROSS, CELL, TALL = 480, 6, 7
#: A form is 11 inches at 1/72, with the perforation every so many dot lines; a line of
#: letters is 1/6 inch, and dot graphics leave no gap between the lines.
FORM, LETTER_LINE = 792, 12
#: The paper is set by hand, and the manual names no place for the first line. GEOS prints 752
#: of the 792 lines and then feeds the rest: half of what it leaves is above the page.
TOP = 20
MOST_PAGES = 20

#: 144 dots to the inch on a form 9.5 inches wide, the printed 8 inches in its middle.
WIDE, LEFT, STEP = 1368, 108, 2.4
#: The wire is 0.3 mm thick, 1.7 of the picture's dots; the ribbon makes it a little more.
WIRE = 2.0


def _ink() -> dict[bytes, bytes]:
    """Five dots of a line, which are twelve of the picture: 0s and 1s -> greys."""
    table = {}
    for dots in product((0, 1), repeat=5):
        grey = [0.0] * 12
        for i, dot in enumerate(dots):
            start = i * STEP + (STEP - WIRE) / 2
            for x in range(12):
                grey[x] += dot * max(0.0, min(start + WIRE, x + 1) - max(start, x))
        table[bytes(dots)] = bytes(255 - round(225 * much) for much in grey)
    return table


def _shapes() -> dict[int, bytes]:
    """Code -> six columns; the codes of the set with lower case have 256 added."""
    try:
        rom = ROM.read_bytes()[SHAPES : SHAPES + 160 * CELL]
    except OSError:
        return {}
    if len(rom) != 160 * CELL:
        return {}
    glyph = [rom[i : i + CELL] for i in range(0, len(rom), CELL)]
    # The ROM has: signs, capitals, small letters, graphics, more graphics; 32 of each.
    signs, capitals, small, marks, lines = (list(range(i, i + 32)) for i in range(0, 160, 32))
    upper = [signs, capitals, lines, None, marks, lines, marks[:31] + [lines[30]]]
    ends = [small[0], *capitals[1:27], *lines[27:30], small[27], small[28]]
    odd = marks[:]
    odd[9], odd[26] = small[29], small[30]
    lower = [signs, [capitals[0], *small[1:27], *capitals[27:]], ends, None, odd, ends, odd[:31] + [small[27]]]
    table = {}
    for base, sets in ((32, upper), (32 + 256, lower)):
        for i, one in enumerate(sets):
            for j, n in enumerate(one or ()):
                table[base + i * 32 + j] = glyph[n]
    return table


class Printer:
    def __init__(self):
        self.shapes = _shapes()
        self.forms: list[dict[int, bytearray]] = []
        self.row = TOP
        self.line = bytearray(ACROSS)
        self.at = 0
        self.dots = self.wide = self.lower = self.reverse = self.quoted = False

    def feed(self, data: bytes):
        """What the computer sent. Every code is of a known length, and one cut short is dropped."""
        i = 0
        while i < len(data) and self.row < FORM * MOST_PAGES:
            c = data[i]
            i += 1
            if self.dots and c & 0x80:
                self.column(c)
            elif c == 13:
                self.quoted = self.reverse = self.lower = False
                self.advance()
            elif self.quoted and not self.dots and (c < 32 or 128 <= c < 160):
                self.letter(c + 0x40 if c < 32 else c - 0x20, not self.reverse)
            elif c == 10:
                self.advance()
            elif c == 8:
                self.dots = True
            elif c in (14, 15):
                self.wide, self.dots = c == 14, False
            elif c in (17, 145):
                self.lower = c == 17
            elif c in (18, 146):
                self.reverse = c == 18
            elif c == 16:
                if data[i : i + 2].isdigit():
                    self.at = min(int(data[i : i + 2]) * CELL, ACROSS)
                i += 2
            elif c == 27:
                if data[i : i + 1] == b"\x10":
                    self.at = min(int.from_bytes(data[i + 1 : i + 3].ljust(2, b"\0"), "big"), ACROSS)
                    i += 3
            elif c == 26:
                if self.dots and data[i + 1 : i + 2] >= b"\x80":
                    for _ in range(data[i] or 256):
                        self.column(data[i + 1])
                i += 2
            elif not self.dots and (32 <= c < 128 or c >= 160):
                if c == 34:
                    self.quoted = not self.quoted
                self.letter(c, self.reverse)

    def column(self, bits: int):
        """Seven dots above each other."""
        if self.at >= ACROSS:
            self.advance()
        self.line[self.at] |= bits & 0x7F
        self.at += 1

    def letter(self, code: int, reverse: bool):
        times = 2 if self.wide else 1
        if self.at + CELL * times > ACROSS:
            self.advance()
        for bits in self.shapes.get(code + 256 * self.lower, bytes(CELL)):
            for _ in range(times):
                self.line[self.at] |= bits & 0x7F ^ (0x7F if reverse else 0)
                self.at += 1

    def advance(self):
        """Prints the line, and feeds the paper."""
        if any(self.line) and self.row < FORM * MOST_PAGES:
            for y in range(TALL):
                row = bytearray(bits >> y & 1 for bits in self.line)
                if any(row):
                    page, y = divmod(self.row + y, FORM)
                    while len(self.forms) <= page:
                        self.forms.append({})
                    self.forms[page][y] = row
            self.line = bytearray(ACROSS)
        self.at = 0
        self.row += TALL if self.dots else LETTER_LINE

    def pages(self) -> list[bytes]:
        if any(self.line):
            self.advance()
        table, white, edge = _ink(), b"\xff" * WIDE, b"\xff" * LEFT
        found = []
        for form in self.forms[:MOST_PAGES]:
            rows = []
            for y in range(FORM):
                row = white
                if y in form:
                    line = bytes(form[y])
                    row = edge + b"".join(table[line[i : i + 5]] for i in range(0, ACROSS, 5)) + edge
                rows += (row, row)
            found.append(png(WIDE, rows, bits=8))
        return found


def pages(data: bytes) -> list[bytes]:
    printer = Printer()
    printer.feed(data)
    return printer.pages()


def unfinished(data: bytes) -> bool:
    """Whether GEOS is in the middle of a page: a machine nobody looks at is stopped, and goes on later.

    Its driver begins every line of dots with 15 and 8, and sends a last 15 when the page is out.
    """
    return data[data.rfind(b"\x0f") + 1 :].startswith(b"\x08") and b"\x0f" in data
