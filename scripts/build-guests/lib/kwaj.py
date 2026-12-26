#!/usr/bin/env python3
"""Expand Microsoft KWAJ files (the "$" files of DOS setup disks), LZSS method.

usage: kwaj.py SRC_DIR OUT_DIR    every file: expanded under its stored name, or copied
"""

import struct
import sys
from pathlib import Path

MAGIC = b"KWAJ\x88\xf0\x27\xd1"


def lzss(data: bytes) -> bytes:
    window = bytearray(b" " * 4096)
    position = 4096 - 18
    output = bytearray()
    cursor = 0

    def put(value):
        nonlocal position
        output.append(value)
        window[position] = value
        position = (position + 1) & 4095

    while cursor < len(data):
        flags = data[cursor]
        cursor += 1
        for bit in range(8):
            if cursor >= len(data):
                break
            if flags >> bit & 1:
                put(data[cursor])
                cursor += 1
            elif cursor + 1 < len(data):
                low, high = data[cursor : cursor + 2]
                cursor += 2
                start = low | (high & 0xF0) << 4
                for step in range((high & 15) + 3):
                    put(window[(start + step) & 4095])
            else:
                cursor = len(data)
    return bytes(output)


def expand(data: bytes) -> tuple[str | None, bytes]:
    """(stored name, contents); the length in the header must match."""
    if data[:8] != MAGIC:
        return None, data
    method, offset, flags = struct.unpack_from("<HHH", data, 8)
    if method != 2:
        raise ValueError(f"KWAJ method {method}")
    cursor = 14
    length = None
    if flags & 1:
        (length,) = struct.unpack_from("<I", data, cursor)
        cursor += 4
    cursor += 2 * bool(flags & 2)
    if flags & 4:
        cursor += 2 + struct.unpack_from("<H", data, cursor)[0]
    parts = []
    for bit in (8, 16):
        if flags & bit:
            end = data.index(0, cursor)
            parts.append(data[cursor:end].decode("ascii"))
            cursor = end + 1
    contents = lzss(data[offset:])
    if length is not None:
        if len(contents) < length:
            raise ValueError("short KWAJ file")
        contents = contents[:length]
    return ".".join(parts) or None, contents


if __name__ == "__main__":
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted(source.iterdir()):
        if path.is_file():
            name, contents = expand(path.read_bytes())
            (target / (name or path.name)).write_bytes(contents)
