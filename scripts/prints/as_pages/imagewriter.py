"""The Apple ImageWriter (1983, a C. Itoh 8510): what a computer sends it, as pages.

The codes, the pitches and the letters are those of the "Imagewriter User's Manual, Part I: Reference"
(Apple 030-0730-B): chapters 4 and 5, appendixes B and D. The codes know nothing of the Macintosh.

A page is 9.5 x 11 inch pin-feed paper at 144 dots an inch, the step of the printer's own paper
feed. Across, the printer has eight pitches; a dot is laid at half a page dot's precision and as
wide as the wire that struck it, so all of them come out in their true width.

Not drawn: vertical tabs, the national letters, and the proportional letters' own shapes (they
are the fixed ones, set close). They are read, so nothing of them is printed as text.
"""

from __future__ import annotations

from operator import itemgetter

import png

from .imagewriter_letters import FONT, SLASHED

DPI = 144
WIDE, HIGH = int(9.5 * DPI), 11 * DPI
#: The head's position 0: the 8.5 inch sheet begins half an inch in, and the 8 inch line a quarter further.
LEFT = int(0.75 * DPI)
LINE = 8  # inches
#: The first line lies half an inch below the perforation: the Macintosh driver counts on paper set so (its print record
#: says rPage 0,0 and rPaper -36,-20 at 72 x 80 dots an inch, which is also LEFT).
START = DPI // 2
#: Dots an inch of each pitch. The last two are the proportional ones.
PITCHES = {110: 72, 78: 80, 69: 96, 101: 107, 113: 120, 81: 136, 112: 144, 80: 160}
PROPORTIONAL = (144, 160)
#: How much one printout may be: the data is a stranger's.
MOST_PAGES, MOST_LINES, MOST_LETTERS = 20, 8_000, 200_000

_WIRE = [bytes(value >> wire & 1 for value in range(256)) for wire in range(8)]
_GREY = bytes([255, 100, 100, 0]) + bytes(252)
#: Codes with that many characters after them which change nothing on this paper; K, a and H are the ImageWriter II's.
_SKIP = {ord("K"): 1, ord("a"): 1, ord("H"): 4}


def _columns(dpi: int, half: int) -> itemgetter:
    """For every page dot of the line: which of the printer's columns its left (0) or right half lies in."""
    return itemgetter(*(int((2 * x + half + 0.5) * dpi / (2 * DPI)) for x in range(LINE * DPI)))


_HALVES = {dpi: (_columns(dpi, 0), _columns(dpi, 1)) for dpi in PITCHES.values()}


class Printer:
    def __init__(self, data: bytes):
        self.data, self.at = data, 0
        self.rows: dict[int, int] = {}  # paper row -> its dots, a byte each: 1 left half, 2 right half
        self.y = self.top = START  # 1/144 inch from the top of the first page
        self.lines = self.letters = 0
        self.own: dict[int, list[int]] = {}  # letters that the computer sent
        self.reset()

    def reset(self):
        self.dpi, self.feed, self.back = 96, 24, False
        self.margin = 0.0  # inches
        self.wide = self.bold = self.under = False
        self.own_font, self.gap = 0, 1
        self.auto_feed = self.full_feeds = self.bit8 = self.slashed = False
        self.returns = True  # a line feed returns the head as well
        self.tabs: set[float] = set()
        self.clear()

    def clear(self):
        self.line = bytearray(LINE * self.dpi)
        self.ninth = bytearray(LINE * self.dpi)
        self.x = round(self.margin * self.dpi)

    # ---- the paper ------------------------------------------------------

    def strike(self):
        """Prints what the line holds; the head stays."""
        for shift, columns in ((0, self.line), (8, self.ninth)):
            if not any(columns):
                continue
            self.lines += 1
            for wire in range(8 if not shift else 1):
                dots = columns.translate(_WIRE[wire])
                if any(dots):
                    self.lay(self.y + 2 * (shift + wire), int.from_bytes(dots, "little"))
        self.line, self.ninth = bytearray(len(self.line)), bytearray(len(self.ninth))

    def lay(self, y: int, dots: int):
        if round(self.dpi / 72) > 1:
            dots |= dots << 8
        spread = dots.to_bytes(len(self.line) + 1, "little")
        left, right = (int.from_bytes(bytes(half(spread)), "little") for half in _HALVES[self.dpi])
        row = left | right << 1
        for part in (y, y + 1):
            self.rows[part] = self.rows.get(part, 0) | row

    def move(self, steps: int):
        self.strike()
        self.y = max(0, self.y + (-steps if self.back else steps))

    def pitch(self, dpi: int):
        self.strike()
        at = self.x / self.dpi
        self.dpi = dpi
        self.clear()
        self.x = round(at * dpi)

    def home(self):
        self.x = round(self.margin * self.dpi)

    def new_line(self):
        self.move(self.feed)
        if self.returns:
            self.home()

    # ---- the line -------------------------------------------------------

    def put(self, columns: bytes):
        """Graphics: eight wires, a byte a column. What goes past the line's end is lost."""
        shown = columns[: max(0, len(self.line) - self.x)]
        here = slice(self.x, self.x + len(shown))
        both = int.from_bytes(self.line[here], "little") | int.from_bytes(shown, "little")
        self.line[here] = both.to_bytes(len(shown), "little")
        self.x += len(columns)

    def letter(self, code: int):
        if self.own_font == 2:
            code |= 128
        elif not self.bit8:
            code &= 127
        columns = self.own.get(code) if self.own_font else SLASHED if self.slashed and code == 48 else FONT.get(code)
        self.letters += 1
        if columns is None:
            return
        if self.dpi in PROPORTIONAL and not self.own_font:
            used = [i for i, column in enumerate(columns) if column] or [0, 3]
            columns = [dot for column in columns[used[0] : used[-1] + 1] for dot in (column, 0)]
            columns += [0] * (self.gap + 1)
        if self.wide:
            columns = [column for column in columns for _ in (0, 1)]
        if self.x + len(columns) > len(self.line):
            self.strike()
            self.home()
            if self.full_feeds:
                self.new_line()
        before = 0
        for i, column in enumerate(columns[: max(0, len(self.line) - self.x)], self.x):
            dots = column | (before if self.bold else 0) | (0x100 if self.under else 0)
            self.line[i] |= dots & 255
            self.ninth[i] |= dots >> 8
            before = column
        self.x += len(columns)

    # ---- what comes in --------------------------------------------------

    def take(self, count: int) -> bytes:
        got = self.data[self.at : self.at + count]
        self.at += len(got)
        return got

    def number(self, digits: int) -> int:
        text = self.take(digits).replace(b" ", b"0")
        return int(text) if text.isdigit() else 0

    def run(self):
        end, bottom = len(self.data), MOST_PAGES * HIGH
        while self.at < end and self.y < bottom and self.lines < MOST_LINES and self.letters < MOST_LETTERS:
            code = self.data[self.at]
            self.at += 1
            if code == 27:
                self.escape((self.take(1) or b"\0")[0] & 127)
            elif code & 127 >= 32 or self.bit8 and code >= 128:
                self.letter(code)
            else:
                self.control(code & 127)
        self.strike()

    def control(self, code: int):
        if code == 13:
            self.strike()
            self.home()
            if self.auto_feed:
                self.new_line()
        elif code == 10:
            self.new_line()
        elif code == 12:
            self.strike()
            self.y = self.top + ((self.y - self.top) // HIGH + 1) * HIGH
            self.home()
        elif code == 8:
            self.x = max(0, self.x - (16 if self.wide else 8))
        elif code == 9:
            ahead = [tab for tab in self.tabs if tab * self.dpi > self.x]
            if ahead:
                self.x = round(min(ahead) * self.dpi)
        elif code in (14, 15):
            self.wide = code == 14
        elif code == 24:
            self.clear()
        elif code == 31:
            lines = (self.take(1) or b"0")[0] - 48
            if 1 <= lines <= 15:
                self.move(lines * self.feed)
                self.home()
        elif code == 29:  # a table of vertical tabs, up to its end mark
            if self.take(1) != b"0":
                mark = self.data.find(b"\x1e", self.at, self.at + 400)
                self.at = mark + 1 if mark >= 0 else self.at

    def escape(self, code: int):
        name = chr(code)
        if code in PITCHES:
            self.pitch(PITCHES[code])
        elif name in "GS":
            self.put(self.take(self.number(4)))
        elif name == "g":
            self.put(self.take(self.number(3) * 8))
        elif name == "V":
            count = self.number(4)
            self.put(self.take(1) * count)
        elif name == "R":
            count = self.number(3)
            for code in self.take(1) * count:
                self.letter(code)
        elif name == "F":
            self.x = round(self.margin * self.dpi) + self.number(4)
        elif name == "L":
            self.margin = self.number(3) * (16 if self.dpi in PROPORTIONAL else 8) / self.dpi
            if not any(self.line) and not any(self.ninth):
                self.home()
        elif name == "T":
            self.feed = self.number(2) or self.feed
        elif name in "AB":
            self.feed = 24 if name == "A" else 18
        elif name in "fr":
            self.back = name == "r"
        elif name in "XY":
            self.under = name == "X"
        elif name in '!"':
            self.bold = name == "!"
        elif name == "s":
            self.gap = self.number(1)
        elif name in "123456":
            self.x += int(name)
        elif name == "l":
            self.returns = self.take(1) != b"1"
        elif name in "DZ":
            self.switches(self.take(2), name == "D")
        elif name in "('*$)0uIvc":
            self.rare(name)
        else:
            self.take(_SKIP.get(code, 0))

    def switches(self, which: bytes, on: bool):
        """ESC D closes the switches whose bits are set, ESC Z opens them."""
        first, second = (which + b"\0\0")[:2]
        if first & 0x80:
            self.auto_feed = on
        if first & 0x20:
            self.full_feeds = on
        if second & 0x01:
            self.slashed = on
        if second & 0x20:
            self.bit8 = not on

    def rare(self, name: str):
        if name in "'*$":
            self.own_font = "$'*".index(name)
        elif name in "()":
            end = self.data.find(b".", self.at, self.at + 32 * 4)
            stops = self.take(end + 1 - self.at)[:-1].split(b",") if end >= 0 else []
            letter = 1 / 10 if self.dpi in PROPORTIONAL else 8 / self.dpi
            places = {self.margin + (int(stop) - 1) * letter for stop in stops if stop.strip().isdigit()}
            self.tabs = self.tabs | places if name == "(" else self.tabs - places
        elif name == "0":
            self.tabs = set()
        elif name == "u":
            self.tabs = set(sorted({*self.tabs, self.x / self.dpi})[:33])
        elif name == "v":
            self.top = self.y
        elif name == "c":
            self.strike()
            self.reset()
        elif name == "I":
            while (code := (self.take(1) or b"\4")[0]) != 4:
                size = (self.take(1) or b"\0")[0]
                low = size >= 97  # drawn with the lower eight wires
                count = size - (96 if low else 64)
                if not 1 <= count <= 16:
                    break
                self.own[code] = [value << low for value in self.take(count)]

    # ---- the pages ------------------------------------------------------

    def pages(self) -> list[bytes]:
        struck = [y for y, row in self.rows.items() if row]
        if not struck:
            return []
        made = []
        before, blank = b"\xff" * LEFT, b"\xff" * WIDE
        after = b"\xff" * (WIDE - LEFT - LINE * DPI)
        for page in range(min(max(struck) // HIGH + 1, MOST_PAGES)):
            rows = []
            for y in range(page * HIGH, (page + 1) * HIGH):
                row = self.rows.get(y)
                rows.append(
                    before + row.to_bytes(LINE * DPI, "little").translate(_GREY) + after if row else blank,
                )
            made.append(png.png(WIDE, rows, bits=8))
        return made


def pages(data: bytes) -> list[bytes]:
    printer = Printer(data)
    printer.run()
    return printer.pages()
