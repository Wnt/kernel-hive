#!/usr/bin/env python3
"""apple2gs-apps.py: put AppleWorks GS 1.1 on the Apple IIGS station's hard disk.

    apple2gs-apps.py <hive.hdv> <media dir>    install, in place (work on a copy)

The disk is edited host-side, so the installer's disk swaps are not needed. It reads and
writes ProDOS volumes itself: AppleWorks GS is a forked file (storage type 5), which the
usual host tools drop. The media dir holds the four .po images named in MEDIA, from the
archive.org items e2gs_0901, _0902, _0903 and _0955; they are never committed.

Printer.Setup is replaced with the ImageWriter one: without a printer driver that exists,
every document window opens with a "driver is unavailable" dialog.
"""

import hashlib
import struct
import sys
from pathlib import Path

MEDIA = {
    "system": (
        "0901_AppleWorks_GS_V1.1_System_Disk.po",
        "21de847db2a003519d80a88cd290f31ce279b8ad8511fdfae8f0d0709ed9d934",
    ),
    "program": (
        "0902_AppleWorks_GS_v1.1_Programm-disk.po",
        "988ac801b41312e8bbbe59862e139313e8928e5fd5fdf0a7f3e76c035cc616b3",
    ),
    "utilities": (
        "0903_AppleWorks_GS_v1.1_Utilities_Disk.po",
        "4cecc6a9ebf4013e8e62ed255a2ebb32a5ce6cbe5202cf8a8514c2469b6f0952",
    ),
    "tools": (
        "0955_AppleWorks_GS_v1.1_Tools_Disk.po",
        "d2f993b8c5238aa01580ee688e6cd17deb3e76ae26fa8aac87c3c0cfd4868a90",
    ),
}
COPIES = [
    ("program", "/AppleWorks.GS", "/AppleWorks"),
    ("program", "/AWGS.Config", "/AppleWorks"),
    ("utilities", "/Dictionaries/Dictionary", "/AppleWorks"),
    ("utilities", "/Dictionaries/User.Dictionary", "/AppleWorks"),
    ("system", "/System/Tools/Tool025", "/System/Tools"),
    ("system", "/System/Tools/Tool026", "/System/Tools"),
    ("system", "/System/Tools/Tool029", "/System/Tools"),
    ("tools", "/System/Drivers/ImageWriter", "/System/Drivers"),
    ("system", "/System/Drivers/Printer", "/System/Drivers"),
    ("system", "/Icons/AWGS.Icons", "/Icons"),
]
SEEDLING, SAPLING, TREE, FORKED, DIRECTORY = 1, 2, 3, 5, 13
ENTRY, PER_BLOCK, BLOCK = 39, 13, 512
STAMP = bytes.fromhex("7a2a0012")  # a date for the new folder; any valid one will do


def u16(b, at):
    return struct.unpack_from("<H", b, at)[0]


def u24(b, at):
    return int.from_bytes(b[at : at + 3], "little")


class Volume:
    def __init__(self, path):
        self.path, self.raw = Path(path), bytearray(Path(path).read_bytes())
        self.start = struct.unpack_from("<I", self.raw, 24)[0] if self.raw[:4] == b"2IMG" else 0
        header = self.block(2)
        self.bitmap, self.total = u16(header, 39), u16(header, 41)
        self.next_free = self.bitmap + self.total // 4096 + 1
        self.parent = {}

    def at(self, n):
        return self.start + n * BLOCK

    def block(self, n):
        return bytes(self.raw[self.at(n) : self.at(n) + BLOCK])

    def write(self, n, data):
        self.raw[self.at(n) : self.at(n) + BLOCK] = bytes(data).ljust(BLOCK, b"\0")

    def alloc(self):
        for n in range(self.next_free, self.total):
            at, bit = self.at(self.bitmap) + n // 8, 0x80 >> (n & 7)
            if self.raw[at] & bit:
                self.raw[at] &= ~bit & 255
                self.next_free = n + 1
                return n
        sys.exit("apple2gs-apps: the volume is full")

    def chain(self, key):
        while key:
            yield key
            key = u16(self.block(key), 2)

    def find(self, path):
        """The key block of what is at path, and where its directory entry is."""
        key, where = 2, None
        for part in filter(None, path.upper().split("/")):
            where = None
            for n in self.chain(key):
                d = self.block(n)
                for i in range(PER_BLOCK):
                    e = d[4 + i * ENTRY : 4 + (i + 1) * ENTRY]
                    if e[0] >> 4 not in (0, 14, 15) and e[1 : 1 + (e[0] & 15)].decode("latin1").upper() == part:
                        where = (n, i, e)
            if where is None:
                sys.exit(f"apple2gs-apps: no {path} on {self.path.name}")
            key = u16(where[2], 17)
        return key, where

    def index(self, n):
        b = self.block(n)
        return [lo | hi << 8 for lo, hi in zip(b[:256], b[256:])]

    def read(self, kind, key, size):
        if kind == SEEDLING:
            return self.block(key)[:size]
        if kind == SAPLING:
            blocks = self.index(key)
        else:
            blocks = [b for m in self.index(key)[:128] for b in (self.index(m) if m else [0] * 256)]
        return b"".join(self.block(b) if b else bytes(BLOCK) for b in blocks[: (size + BLOCK - 1) // BLOCK])[:size]

    def put(self, data):
        """Store data; returns its storage type, key block and block count."""
        blocks = []
        for i in range(max(1, (len(data) + BLOCK - 1) // BLOCK)):
            blocks.append(self.alloc())
            self.write(blocks[-1], data[i * BLOCK : (i + 1) * BLOCK])

        def index(pointers):
            n = self.alloc()
            self.write(n, bytes(p & 255 for p in pointers).ljust(256, b"\0") + bytes(p >> 8 for p in pointers))
            return n

        if len(blocks) == 1:
            return SEEDLING, blocks[0], 1
        if len(blocks) <= 256:
            return SAPLING, index(blocks), len(blocks) + 1
        masters = [index(blocks[i : i + 256]) for i in range(0, len(blocks), 256)]
        return TREE, index(masters), len(blocks) + len(masters) + 1

    def add_entry(self, key, entry):
        last = key
        for n in self.chain(key):
            last = n
            for i in range(PER_BLOCK):
                at = self.at(n) + 4 + i * ENTRY
                if self.raw[at] >> 4 == 0:
                    e = bytearray(entry)
                    struct.pack_into("<H", e, 37, key)
                    self.raw[at : at + ENTRY] = e
                    count = self.at(key) + 37
                    struct.pack_into("<H", self.raw, count, u16(self.raw, count) + 1)
                    return n, i
        if key == 2:
            sys.exit("apple2gs-apps: the root directory is full")
        new = self.alloc()
        self.write(new, struct.pack("<HH", last, 0))
        struct.pack_into("<H", self.raw, self.at(last) + 2, new)
        n, i, _ = self.parent[key]
        at = self.at(n) + 4 + i * ENTRY
        struct.pack_into("<H", self.raw, at + 19, u16(self.raw, at + 19) + 1)
        self.raw[at + 21 : at + 24] = (u24(self.raw, at + 21) + BLOCK).to_bytes(3, "little")
        return self.add_entry(key, entry)

    def mkdir(self, name):
        """A folder in the root, with GS/OS's lower-case bits set in its name."""
        key = self.alloc()
        lower = 0x8000 | sum(0x4000 >> i for i, c in enumerate(name) if c.islower())
        tag = lambda kind: bytes([kind << 4 | len(name)]) + name.upper().encode()  # noqa: E731
        e = bytearray(ENTRY)
        e[: len(name) + 1] = tag(DIRECTORY)
        e[16] = 0x0F
        struct.pack_into("<HH", e, 17, key, 1)
        e[21:24], e[24:28], e[33:37] = BLOCK.to_bytes(3, "little"), STAMP, STAMP
        struct.pack_into("<H", e, 28, lower)
        e[30] = 0xC3
        n, i = self.add_entry(2, e)
        h = bytearray(BLOCK)
        h[4 : 5 + len(name)] = tag(14)
        h[20], h[28:32], h[34], h[35], h[36] = 0x75, STAMP, 0xC3, ENTRY, PER_BLOCK
        struct.pack_into("<HBB", h, 39, n, i + 1, ENTRY)
        self.write(key, h)

    def copy(self, source, path, folder):
        key, self.parent_entry = self.find(folder)
        self.parent[key] = self.parent_entry
        _, (_, _, e) = source.find(path)
        new, kind, start = bytearray(e), e[0] >> 4, u16(e, 17)
        if kind == FORKED:
            x, total = bytearray(source.block(start)), 1
            for o in (0, 256):
                data = source.read(x[o] & 15, u16(x, o + 1), u24(x, o + 5)) if x[o] & 15 else b""
                x[o], first, used = self.put(data)
                struct.pack_into("<HH", x, o + 1, first, used)
                total += used
            n = self.alloc()
            self.write(n, x)
            struct.pack_into("<HH", new, 17, n, total)
        else:
            kind, first, used = self.put(source.read(kind, start, u24(e, 21)))
            new[0] = kind << 4 | e[0] & 15
            struct.pack_into("<HH", new, 17, first, used)
        self.add_entry(key, new)

    def replace(self, source, path, target):
        """New contents for a file that fits in one block."""
        _, (_, _, a) = source.find(path)
        _, (n, i, b) = self.find(target)
        if not a[0] >> 4 == b[0] >> 4 == SEEDLING:
            sys.exit(f"apple2gs-apps: {target} is larger than one block")
        self.write(u16(b, 17), source.block(u16(a, 17)))
        at = self.at(n) + 4 + i * ENTRY
        self.raw[at + 21 : at + 24] = a[21:24]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    media = {}
    for key, (name, digest) in MEDIA.items():
        p = Path(sys.argv[2]) / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            sys.exit(f"apple2gs-apps: {p} is missing or not sha256 {digest}")
        media[key] = Volume(p)
    disk = Volume(sys.argv[1])
    disk.mkdir("AppleWorks")
    for key, path, folder in COPIES:
        disk.copy(media[key], path, folder)
    disk.replace(media["tools"], "/System/Drivers/IW.PSetup", "/System/Drivers/Printer.Setup")
    disk.path.write_bytes(disk.raw)


if __name__ == "__main__":
    main()
