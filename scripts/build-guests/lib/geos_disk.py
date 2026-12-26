#!/usr/bin/env python3
"""Makes a GEOS disk for one 1541 drive out of files of other GEOS disks.

    geos_disk.py OUT.D64 NAME SOURCE.D64:FILE[,FILE...] ...

GEOS 2.0 came on four diskettes, and an owner with one drive made a disk with what was
needed for the work at hand: the deskTop, the programs, the drivers, some fonts. This
does that. Files land in the order given, which is the order on the deskTop's note pad.
A GEOS file has an info block, and a "VLIR" file is an index of up to 127 records, so a
plain file copier loses most of it.
"""

from __future__ import annotations

import sys
from pathlib import Path

SIZE = 174848
DIRECTORY = 18
INTERLEAVE = 8  # what GEOS's own disk routines like
BORDER = (19, 8)  # the block for files laid beside the note pad


def sectors(track: int) -> int:
    return 21 if track < 18 else 19 if track < 25 else 18 if track < 31 else 17


def at(track: int, sector: int) -> int:
    if not (1 <= track <= 35 and 0 <= sector < sectors(track)):
        raise ValueError(f"no block {track},{sector} on a 1541 disk")
    return (sum(sectors(t) for t in range(1, track)) + sector) * 256


class Disk:
    def __init__(self, image: bytes):
        if len(image) != SIZE:
            raise ValueError("not a 35-track .d64")
        self.image = bytearray(image)

    def block(self, track: int, sector: int) -> bytes:
        return bytes(self.image[at(track, sector) :][:256])

    def chain(self, track: int, sector: int) -> list[bytes]:
        """The blocks of a file, each with its link; the last one says how much of it counts."""
        found = []
        while track:
            found.append(self.block(track, sector))
            track, sector = found[-1][:2]
            if len(found) > 683:
                raise ValueError("a chain that goes round")
        return found

    def entry(self, name: str) -> bytes:
        for block in self.chain(DIRECTORY, 1):
            for i in range(2, 256, 32):
                entry = block[i : i + 30]
                if entry[0] and entry[3:19].rstrip(b"\xa0") == name.encode("ascii"):
                    return entry
        raise KeyError(f"no file {name!r}")


class NewDisk(Disk):
    def __init__(self, name: str):
        super().__init__(bytes(SIZE))
        self.free = {(t, s) for t in range(1, 36) for s in range(sectors(t))}
        self.free -= {(DIRECTORY, s) for s in range(sectors(DIRECTORY))} | {BORDER}
        self.last = (1, 0)
        self.name = name.encode("ascii").ljust(16, b"\xa0")[:16]
        self.entries: list[bytes] = []

    def take(self) -> tuple[int, int]:
        """The next block: some sectors on from the last one, else on another track."""
        track, sector = self.last
        order = [track] + [t for t in range(1, 36) if t != track]
        for t in order:
            for i in range(sectors(t)):
                spot = (t, (sector + INTERLEAVE + i) % sectors(t))
                if spot in self.free:
                    self.free.remove(spot)
                    self.last = spot
                    return spot
        raise ValueError("the disk is full")

    def write(self, blocks: list[bytes]) -> tuple[int, int]:
        spots = [self.take() for _ in blocks]
        for i, (spot, block) in enumerate(zip(spots, blocks, strict=True)):
            link = bytes(spots[i + 1]) if i + 1 < len(spots) else block[:2]
            self.image[at(*spot) : at(*spot) + 256] = link + block[2:]
        return spots[0]

    def copy(self, source: Disk, name: str):
        entry = bytearray(source.entry(name))
        before = len(self.free)
        entry[19:21] = bytes(self.write([source.block(*entry[19:21])]))
        if entry[21] == 1:  # VLIR
            index = bytearray(source.block(*entry[1:3]))
            for i in range(2, 256, 2):
                if index[i]:
                    index[i : i + 2] = bytes(self.write(source.chain(*index[i : i + 2])))
            entry[1:3] = bytes(self.write([bytes(index)]))
        else:
            entry[1:3] = bytes(self.write(source.chain(*entry[1:3])))
        used = before - len(self.free)
        entry[28:30] = used.to_bytes(2, "little")
        self.entries.append(bytes(entry))

    def finish(self) -> bytes:
        header = bytearray(256)
        header[:4] = bytes((DIRECTORY, 1, 0x41, 0))
        pages = [self.entries[i : i + 8] for i in range(0, len(self.entries), 8)] or [[]]
        spots = [(DIRECTORY, 1 + i * 3) for i in range(len(pages))]
        for track in range(1, 36):
            have = [s for s in range(sectors(track)) if (track, s) in self.free]
            if track == DIRECTORY:
                have = [s for s in range(1, sectors(track)) if (track, s) not in spots]
            header[track * 4] = len(have)
            header[track * 4 + 1 : track * 4 + 4] = sum(1 << s for s in have).to_bytes(3, "little")
        header[0x90:0xAB] = self.name + b"\xa0\xa0KH\xa02A\xa0\xa0\xa0\xa0"
        header[0xAB:0xAD] = bytes(BORDER)
        header[0xAD:0xBD] = b"GEOS format V1.0"
        self.image[at(DIRECTORY, 0) : at(DIRECTORY, 0) + 256] = header
        for i, (spot, page) in enumerate(zip(spots, pages, strict=True)):
            block = bytearray(256)
            block[:2] = bytes(spots[i + 1]) if i + 1 < len(spots) else b"\0\xff"
            for j, entry in enumerate(page):
                block[2 + j * 32 : 32 + j * 32] = entry
            self.image[at(*spot) : at(*spot) + 256] = block
        self.image[at(*BORDER) : at(*BORDER) + 2] = b"\0\xff"
        return bytes(self.image)


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    disk = NewDisk(sys.argv[2])
    for word in sys.argv[3:]:
        path, _, names = word.rpartition(":")
        source = Disk(Path(path).read_bytes())
        for name in names.split(","):
            disk.copy(source, name)
    Path(sys.argv[1]).write_bytes(disk.finish())
    print(f"{sys.argv[1]}: {len(disk.entries)} files, {len(disk.free)} blocks free")


if __name__ == "__main__":
    main()
