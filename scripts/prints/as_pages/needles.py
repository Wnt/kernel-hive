"""The paper of Commodore's small needle printers: 480 dots to a line at 60 to the inch, eight
inches in the middle of a form 9.5 inches wide and 11 inches long, drawn at 144 to the inch."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from functools import cache
from itertools import product

from png import png

ACROSS = 480
#: The form in steps of 1/144 inch, which are the picture's lines.
FORM = 1584
WIDE, LEFT, STEP = 1368, 108, 2.4
#: The wire is 0.3 mm thick, 1.7 of the picture's dots; the ribbon makes it a little more.
WIRE = 2.0


@cache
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


def sheet(form: Mapping[int, Sequence[int]]) -> bytes:
    """A PNG of one form: step from its top -> 480 dots, each 0 or 1. A dot is two steps high."""
    table, edge, empty = _ink(), b"\xff" * LEFT, bytes(ACROSS)
    rows = [b"\xff" * WIDE] * FORM
    for y in {y + down for y in form for down in (0, 1) if y + down < FORM}:
        line = bytes(a | b for a, b in zip(form.get(y, empty), form.get(y - 1, empty), strict=True))
        rows[y] = edge + b"".join(table[line[i : i + 5]] for i in range(0, ACROSS, 5)) + edge
    return png(WIDE, rows, bits=8)
