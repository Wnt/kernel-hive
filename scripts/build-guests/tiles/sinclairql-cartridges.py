#!/usr/bin/env python3
"""Prepare the Sinclair QL's two program cartridges from Psion's own (QLAY images).

    sinclairql-cartridges.py <quill.mdv> <easel.mdv> <out-quill.mdv> <out-easel.mdv>

As sold, each cartridge has a "boot" file that the QL runs by itself at F1, and it expects to sit in
microdrive 1. The museum's QL starts at its empty BASIC screen with both cartridges in, so:
  - "boot" is called "quill" / "easel" (LRUN mdv1_quill, LRUN mdv2_easel) and the program it starts
    "QUIL1" / "EASE1";
  - Easel looks for its help and printer files in microdrive 2.
Nothing else changes; every sector touched gets a new checksum.
"""

import struct
import sys
from pathlib import Path

SECTORS, SIZE = 255, 686


def checksum(data: bytes) -> bytes:
    return struct.pack("<H", (0x0F0F + sum(data)) & 0xFFFF)


class Cartridge:
    def __init__(self, path: str) -> None:
        self.raw = bytearray(Path(path).read_bytes())
        assert len(self.raw) == SECTORS * SIZE, "not a QLAY image"
        self.at: dict[tuple[int, int], int] = {}
        for i in range(SECTORS):
            o = i * SIZE
            if self.raw[o + 10 : o + 12] == b"\xff\xff" and self.raw[o + 50] == 0xFF:
                self.at.setdefault((self.raw[o + 40], self.raw[o + 41]), o + 52)

    def write(self, file: int, offset: int, data: bytes) -> None:
        for i, byte in enumerate(data):
            o = self.at[file, (offset + i) // 512]
            self.raw[o + (offset + i) % 512] = byte
            self.raw[o + 512 : o + 514] = checksum(self.raw[o : o + 512])

    def read(self, file: int, offset: int, size: int) -> bytes:
        return bytes(self.raw[self.at[file, (offset + i) // 512] + (offset + i) % 512] for i in range(size))

    def number(self, name: str) -> int:
        length = struct.unpack(">I", self.read(0, 0, 4))[0]
        for n in range(1, length // 64):
            entry = self.read(0, n * 64, 64)
            size = struct.unpack(">H", entry[14:16])[0]
            if struct.unpack(">I", entry[:4])[0] and entry[16 : 16 + size].decode() == name:
                return n
        sys.exit(f"no file {name}")

    def rename(self, old: str, new: str) -> int:
        n = self.number(old)
        field = struct.pack(">H", len(new)) + new.encode().ljust(36, b"\0")
        self.write(0, n * 64 + 14, field)
        self.write(n, 14, field)
        return n

    def replace(self, file: int, offset: int, old: bytes, new: bytes) -> None:
        assert len(old) == len(new) and self.read(file, offset, len(old)) == old, (file, offset)
        self.write(file, offset, new)


def main(quill: str, easel: str, out_quill: str, out_easel: str) -> None:
    c = Cartridge(quill)
    c.rename("QUILL", "QUIL1")
    c.replace(c.rename("BOOT", "quill"), 0x131, b"MDV1_QUILL", b"MDV1_QUIL1")
    Path(out_quill).write_bytes(c.raw)
    c = Cartridge(easel)
    program = c.rename("EASEL", "EASE1")
    c.replace(c.rename("BOOT", "easel"), 0x134, b"MDV1_EASEL", b"MDV2_EASE1")
    for offset in (0x2408, 0x2414):
        c.replace(program, offset, b"mdv1_", b"mdv2_")
    Path(out_easel).write_bytes(c.raw)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
