"""Pages that come as PNG files, one after the other, from a printer's own renderer in the guest.

The renderer read what a visitor made, so nothing of its files is passed on as it came: the
header must say a grey picture of 8 bits of a size a page can have, the dots must be exactly
that many, and the file is made anew around them.
"""

from __future__ import annotations

import struct
import zlib

import png

MARK = b"\x89PNG\r\n\x1a\n"
MOST_PAGES = 20
WIDEST, HIGHEST = 1700, 2200


def pages(data: bytes) -> list[bytes]:
    made: list[bytes] = []
    at = data.find(MARK)
    while at >= 0 and len(made) < MOST_PAGES:
        after = data.find(MARK, at + 1)
        page = _page(data[at + len(MARK) : after if after >= 0 else len(data)])
        if page:
            made.append(page)
        at = after
    return made


def _page(data: bytes) -> bytes | None:
    """One picture written anew, or None when it is not a whole one of the kind expected."""
    size, dots, at = None, [], 0
    while at + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, at)
        body = data[at + 8 : at + 8 + length]
        if len(body) != length:
            return None
        if kind == b"IHDR" and length == 13 and size is None:
            size = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            dots.append(body)
        elif kind == b"IEND":
            break
        at += 12 + length
    else:
        return None
    if size is None or size[2:] != (8, 0, 0, 0, 0):
        return None
    wide, high = size[:2]
    if not (0 < wide <= WIDEST and 0 < high <= HIGHEST):
        return None
    whole = (wide + 1) * high
    unpack = zlib.decompressobj()
    try:
        raw = unpack.decompress(b"".join(dots), whole + 1)
    except zlib.error:
        return None
    # The first byte of a row names its filter; there are five.
    if len(raw) != whole or max(raw[:: wide + 1]) > 4:
        return None
    return png.file(wide, high, 8, raw)
