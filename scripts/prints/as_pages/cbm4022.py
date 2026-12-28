"""The language of the Commodore CBM 4022, drawn as pages.

Codes, secondary addresses, letter cell and line spacing are those of the "CBM Printer User's
Manual, Model 4022" (Commodore, 1980). The printer has the IEEE-488 bus, where the secondary
address says what a byte is: text, a format for numbers, the lines of a page, a letter of
one's own. So each byte comes with its address before it (VICE_PRINTER_RAW_SA in our VICE).
The shapes of the letters are read from the printer's own firmware, which is not in this repository
(scripts/build-guests/tiles/cbm-apps.py fetches it); without it the letters are left out.
"""

from __future__ import annotations

import contextlib
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from as_pages.needles import ACROSS, FORM, sheet

ROM = Path("/data/vms/streamhost/assets/cbm8032/media/cbm4022-901490-01.bin")
#: Where its 192 shapes begin, six columns each, the top dot in bit 7.
SHAPES = 0x400
CELL, TALL = 6, 7

#: Steps of 1/144 inch: six lines to the inch, until the computer says otherwise.
SPACING = 24
#: The manual names no place for the first line. One line below the fold.
TOP = 24
MOST_PAGES = 20
OWN = 254  # the code of the letter one can define

TEXT, FORMATTED, FORMAT, PAGE, TELL, LETTER, LINES, LOWER, UPPER, SILENT, RESET = range(11)
_FIELD = re.compile(r"\x12(.)|(A+)|(S?\$*[9Z]*(?:\.[9Z]*)?-?)", re.DOTALL)


def _shapes() -> dict[int, bytes]:
    """Code -> six columns, the top dot in bit 6; the codes of the set with small letters have 256 added."""
    try:
        rom = ROM.read_bytes()[SHAPES : SHAPES + 192 * CELL]
    except OSError:
        return {}
    if len(rom) != 192 * CELL:
        return {}
    glyph = [bytes(bits >> 1 for bits in rom[i : i + CELL]) for i in range(0, len(rom), CELL)]
    # The ROM has: capitals, signs, graphics, more graphics, small letters, odd ones; 32 of each.
    capitals, signs, marks, lines, small, odd = (list(range(i, i + 32)) for i in range(0, 192, 32))
    upper = [signs, capitals, marks, None, lines, marks, [*lines[:31], marks[30]]]
    shifted = [small[0], *capitals[1:27], *small[27:]]
    others = [*lines[:9], odd[9], *lines[10:]]
    lower = [
        signs,
        [capitals[0], *small[1:27], *capitals[27:]],
        shifted,
        None,
        others,
        shifted,
        [*others[:31], small[30]],
    ]
    table = {}
    for base, sets in ((32, upper), (32 + 256, lower)):
        for i, one in enumerate(sets):
            for j, n in enumerate(one or ()):
                table[base + i * 32 + j] = glyph[n]
    return table


def number(field: str, data: str) -> str:
    """A number in a field such as $$$.99 or S999-. Raises InvalidOperation for what is no number."""
    value = Decimal(data.replace(" ", "") or "0")
    if not value.is_finite() or abs(value.adjusted()) > 99:
        raise InvalidOperation
    sign, trailing = field.startswith("S"), field.endswith("-") and not field.startswith("S")
    whole, dot, part = field.strip("S-").partition(".")
    size = abs(value).quantize(Decimal(1).scaleb(-len(part)), ROUND_HALF_UP)
    digits, _, rest = f"{size:f}".partition(".")
    digits = digits.lstrip("0")
    dollars, places = whole.count("$"), whole.replace("$", "")
    if dollars and not places and (dollars > 1 or dot):
        room, float_ = dollars - 1, True
    else:
        room, float_ = len(places), False
    wide = len(whole) + len(dot) + len(part) + sign + trailing
    if len(digits) > room:
        return "*" * wide
    forced = len(places) - places.index("Z") if "Z" in places else 0
    digits = digits.rjust(forced, "0")
    if not digits and not dot:
        digits = "0"
    text = (f"${digits}".rjust(dollars) if float_ else "$" * bool(dollars) + digits.rjust(room)) + dot + rest
    if sign:
        text = ("-" if value < 0 else "+") + text
    if trailing:
        text += "-" if value < 0 else " "
    return text


def formatted(form: str, data: str) -> str:
    """Data, its fields parted by CHR$(29), as the format says. Raises InvalidOperation when it cannot."""
    fields = data.split("\x1d")
    out, at = [], 0
    while at < len(form):
        found = _FIELD.match(form, at)
        if not found or not found[0]:
            out.append(form[at])
            at += 1
            continue
        at = found.end()
        if found[1]:
            out.append(found[1])
            continue
        one = fields.pop(0) if fields else ""
        if found[2]:
            out.append(one.lstrip(" ")[: len(found[2])].ljust(len(found[2])))
        else:
            out.append(number(found[3], one) if one.strip() else " " * len(found[3]))
    return "".join(out)


class Printer:
    def __init__(self):
        self.shapes = _shapes()
        self.ink: dict[int, bytearray] = {}  # step from the first fold -> dots
        self.row = TOP
        self.reset()
        self.line = bytearray(ACROSS)
        self.fresh_line()
        self.address = TEXT
        self.heard = bytearray()

    def reset(self):
        """As when it is switched on."""
        self.small = False
        self.spacing, self.form, self.own = SPACING, "", bytes(CELL)
        self.paged, self.long, self.count = False, 66, 0

    def fresh_line(self):
        self.at, self.wide = 0, 1
        self.reverse = self.quoted = False
        self.lower = self.small

    def feed(self, data: bytes):
        """What the computer sent: address and byte in turn."""
        for address, c in zip(data[::2], data[1::2], strict=False):
            if self.row >= FORM * MOST_PAGES:
                return
            if address != self.address:
                self.address = address
                self.heard.clear()
            if address in (LOWER, UPPER):
                self.small = self.lower = address == LOWER
                if c == 13 and not self.at:
                    continue  # PRINT#7 alone chooses the letters and prints nothing
                self.sign(c)
            elif address == TEXT:
                self.sign(c)
            elif address == RESET:
                self.reset()
                self.lower = False
            elif address in (FORMATTED, FORMAT, PAGE, LETTER, LINES):
                self.setting(address, c)

    def setting(self, address: int, c: int):
        """What is not printed as it comes."""
        # The first bytes of a letter and of a line spacing may be anything, also a return.
        ends = c in (10, 13, 141) and not (address == LETTER and len(self.heard) < CELL)
        if address == LINES:
            if not self.heard:
                self.spacing = c
                self.heard.append(c)
            elif ends:
                self.heard.clear()
            return
        if not ends:
            self.heard.append(c)
            if len(self.heard) > 255:
                self.heard.clear()
            return
        said = self.heard.decode("latin-1")
        if address == LETTER:
            self.own = bytes(bits & 0x7F for bits in self.heard[:CELL])
        elif address == FORMAT:
            self.form = said[:80]
        elif address == PAGE:
            if said.isascii() and said.strip().isdigit() and 13 < int(said) < 128:
                self.long = int(said)
        else:
            if self.form:
                with contextlib.suppress(InvalidOperation):  # then it prints the data as they are
                    said = formatted(self.form, said)
            for sign in said.encode("latin-1"):
                self.sign(sign)
            self.sign(c)
        self.heard.clear()

    def sign(self, c: int):
        """A byte of text."""
        if c == 13:
            self.advance()
        elif c == 141:
            self.strike()
            self.fresh_line()
        elif self.quoted and (c < 32 or 128 <= c < 160):
            self.letter(c + 0x40, True)
        elif c == 1:
            self.wide += 1
        elif c == 129:
            self.wide = 1
        elif c == 10:
            at = self.at
            self.advance()
            self.at = at
        elif c in (17, 145):
            self.lower = c == 17
        elif c in (18, 146):
            self.reverse = c == 18
        elif c == 147:
            self.paged, self.count = True, 0
        elif c == 19:
            if self.paged:
                self.paged = False
                self.strike()
                self.row += (self.long - self.count) * self.spacing
                self.fresh_line()
        elif 32 <= c < 128 or c >= 160:
            if c == 34:
                self.quoted = not self.quoted
            self.letter(c, self.reverse)

    def letter(self, code: int, reverse: bool):
        if self.paged and self.count < 3:
            self.row += (3 - self.count) * self.spacing
            self.count = 3
        times = min(self.wide, ACROSS // CELL)
        if self.at + CELL * times > ACROSS:
            state = self.wide, self.reverse, self.quoted, self.lower
            self.advance()
            self.wide, self.reverse, self.quoted, self.lower = state
        shape = self.own if code == OWN else self.shapes.get(code + 256 * self.lower, bytes(CELL))
        for bits in shape:
            for _ in range(times):
                self.line[self.at] |= bits ^ (0x7F if reverse else 0)
                self.at += 1

    def strike(self):
        """The head goes over the paper."""
        if any(self.line):
            for y in range(TALL):
                dots = bytes(bits >> (TALL - 1 - y) & 1 for bits in self.line)
                if any(dots):
                    at = self.row + y * 2
                    under = self.ink.get(at)
                    self.ink[at] = bytearray(map(max, under, dots)) if under else bytearray(dots)
            self.line = bytearray(ACROSS)

    def advance(self):
        self.strike()
        self.row += self.spacing
        self.fresh_line()
        if self.paged:
            self.count += 1
            if self.count >= self.long - 3:
                self.row += (self.long - self.count) * self.spacing
                self.count = 0

    def pages(self) -> list[bytes]:
        self.strike()
        forms: dict[int, dict[int, bytearray]] = {}
        for at, dots in self.ink.items():
            page, y = divmod(at, FORM)
            if page < MOST_PAGES:
                forms.setdefault(page, {})[y] = dots
        return [sheet(forms.get(page, {})) for page in range(max(forms, default=-1) + 1)]


def pages(data: bytes) -> list[bytes]:
    printer = Printer()
    printer.feed(data)
    return printer.pages()


def unfinished(data: bytes) -> bool:
    """Whether a line is still open: a machine nobody looks at is stopped, and goes on later."""
    return data[-1:] not in (b"\r", b"\n", b"\x8d")
