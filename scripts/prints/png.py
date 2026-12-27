"""PNG files without a library: pages of a printer are small, and this service has none."""

from __future__ import annotations

import struct
import zlib


def _chunk(kind: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def png(wide: int, rows: list[bytes], *, bits: int = 1) -> bytes:
    """A grey picture. bits=1: eight dots to a byte, the leftmost one highest, and a set bit is white;
    bits=8: a byte to a dot, 255 is white. The dots of a page are as high as they are wide:
    a printer with others has them stretched before."""
    return file(wide, len(rows), bits, b"".join(b"\0" + row for row in rows))


def file(wide: int, high: int, bits: int, dots: bytes) -> bytes:
    """The same from rows that have their filter byte before them already."""
    head = _chunk(b"IHDR", struct.pack(">IIBBBBB", wide, high, bits, 0, 0, 0, 0))
    body = zlib.compress(dots, 6)
    return b"\x89PNG\r\n\x1a\n" + head + _chunk(b"IDAT", body) + _chunk(b"IEND", b"")
