"""What PERQemu's Canon LBP-CX prints: one PNG file a page, 300 dots to the inch, and one after another here.

The emulator writes the files by hand and gets the sum at the end of the picture wrong, so
browsers and libraries may refuse them. They are drawn anew at half the size, in greys.
"""

from __future__ import annotations

import struct
import zlib

import png

SIGNATURE = b"\x89PNG\r\n\x1a\n"
#: The printer knows Letter, Legal, A4 and B5.
WIDEST, HIGHEST, MOST_PAGES = 2560, 4300, 40
#: The grey of two by two dots, by how many of them are white.
GREY = bytes((0, 64, 128, 192, 255)).ljust(256, b"\xff")


def _picture(data: bytes, at: int) -> tuple[tuple[int, int] | None, bytes, int]:
    """-> (width and height, the packed picture, where the next file begins)"""
    size, packed = None, []
    while at + 12 <= len(data):
        n, kind = struct.unpack_from(">I4s", data, at)
        body = data[at + 8 : at + 8 + n]
        at += 12 + n
        if kind == b"IHDR" and n == 13 and body[8:] == b"\x01\0\0\0\0":
            size = struct.unpack_from(">II", body)
        elif kind == b"IDAT":
            packed.append(body)
        elif kind == b"IEND":
            break
    return size, b"".join(packed), at


def _page(wide: int, high: int, packed: bytes) -> bytes:
    step = (wide + 7) // 8 + 1
    # Raw deflate, from behind the two bytes of the head: so the wrong sum is not looked at.
    dots = zlib.decompressobj(-15).decompress(packed[2:], step * high)
    if len(dots) < step * high or any(dots[::step]):
        raise ValueError("a page of an unknown kind")
    # A byte has four pairs of dots: how many of each are white, for all the bytes of a row at once.
    ones = [bytes((b >> shift & 3).bit_count() for b in range(256)) for shift in (6, 4, 2, 0)]
    rows = []
    for y in range(0, high - 1, 2):
        upper = dots[y * step + 1 : (y + 1) * step]
        lower = dots[(y + 1) * step + 1 : (y + 2) * step]
        row = bytearray(4 * (step - 1))
        for i, one in enumerate(ones):
            both = int.from_bytes(upper.translate(one)) + int.from_bytes(lower.translate(one))
            row[i::4] = both.to_bytes(step - 1).translate(GREY)
        rows.append(bytes(row[: wide // 2]))
    return png.png(wide // 2, rows, bits=8)


def pages(data: bytes) -> list[bytes]:
    made, at = [], 0
    while len(made) < MOST_PAGES and data[at : at + 8] == SIGNATURE:
        size, packed, at = _picture(data, at + 8)
        if not size or not (8 <= size[0] <= WIDEST and 2 <= size[1] <= HIGHEST):
            raise ValueError(f"a page of {size} dots")
        made.append(_page(*size, packed))
    return made
