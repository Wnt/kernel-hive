#!/usr/bin/env python3
"""Compose the CPC 6128's program disk: The Advanced OCP Art Studio and Protext on one 178 KB DATA disk.

    amstradcpc-disk.py <artstudio.dsk> <protext.dsk> <out.dsk>

Both source disks are 40-track, 9-sector DATA disks (sectors C1..C9). Files are copied by the AMSDOS
directory, attributes included. Two full-screen pictures and two helper programs stay out, so a visitor
has room to save.
"""

import struct
import sys
from pathlib import Path

TRACKS, SECTORS, BLOCKS = 40, 9, 180
SKIP = {"SUPER   SCR", "SUPER   PAL", "INVES   BAS", "LOADER  BAS"}
PROTEXT = {"DISC2   BAS", "PROTEXT    ", "PROTEXT BIN", "PROTEXT REL"}


def flat(path: str) -> bytes:
    """The disk as TRACKS*SECTORS*512 bytes in logical order."""
    raw = Path(path).read_bytes()
    extended, out, pos = raw[:8] == b"EXTENDED", bytearray(b"\xe5" * (TRACKS * SECTORS * 512)), 256
    for i in range(raw[0x30] * raw[0x31]):
        size = raw[0x34 + i] * 256 if extended else struct.unpack_from("<H", raw, 0x32)[0]
        if not size:
            continue
        track, data = raw[pos + 16], pos + 256
        for k in range(raw[pos + 21]):
            _, _, sector, code, _, _, length = struct.unpack_from("<6BH", raw, pos + 24 + 8 * k)
            length = length if extended else 128 << code
            if track < TRACKS and 0xC1 <= sector <= 0xC9:
                at = (track * SECTORS + sector - 0xC1) * 512
                out[at : at + 512] = raw[data : data + 512]
            data += length
        pos += size
    return bytes(out)


def files(disk: bytes) -> list[tuple[bytes, bytes]]:
    """(name with attribute bits, data) for user 0, in directory order."""
    found: dict[bytes, list[bytes]] = {}
    for at in range(0, 2048, 32):
        entry = disk[at : at + 32]
        if entry[0] == 0:
            found.setdefault(entry[1:12], []).append(entry)
    out = []
    for name, entries in found.items():
        entries.sort(key=lambda e: e[12] + 32 * e[14])
        data = b"".join(b"".join(disk[b * 1024 : b * 1024 + 1024] for b in e[16:] if b)[: e[15] * 128] for e in entries)
        out.append((name, data))
    return out


def build(files_in: list[tuple[bytes, bytes]]) -> tuple[bytes, int]:
    disk, block, slot = bytearray(b"\xe5" * (TRACKS * SECTORS * 512)), 2, 0
    for name, data in files_in:
        for extent, start in enumerate(range(0, max(len(data), 1), 16384)):
            part = data[start : start + 16384]
            blocks = list(range(block, block + (len(part) + 1023) // 1024))
            block += len(blocks)
            if block > BLOCKS or slot == 64:
                sys.exit("the disk is full")
            disk[blocks[0] * 1024 : blocks[0] * 1024 + len(part)] = part
            entry = b"\0" + name + bytes([extent, 0, 0, (len(part) + 127) // 128]) + bytes(blocks).ljust(16, b"\0")
            disk[slot * 32 : slot * 32 + 32] = entry
            slot += 1
    return bytes(disk), BLOCKS - block


def plain(name: bytes) -> str:
    """The name without its attribute bits."""
    return bytes(c & 127 for c in name).decode()


def main(art: str, protext: str, out: str) -> None:
    chosen = [f for f in files(flat(art)) if plain(f[0]) not in SKIP]
    words = [f for f in files(flat(protext)) if plain(f[0]) in PROTEXT]
    assert len(words) == len(PROTEXT), "Protext's files are not on the second disk"
    disk, free = build(words + chosen)
    with open(out, "wb") as f:
        f.write(b"MV - CPCEMU Disk-File\r\nDisk-Info\r\n" + b"kernel-hive".ljust(14))
        f.write(bytes([TRACKS, 1]) + struct.pack("<H", 0x1300))
        f.write(bytes(256 - f.tell()))
        for t in range(TRACKS):
            head = b"Track-Info\r\n" + bytes(4) + bytes([t, 0, 0, 0, 2, SECTORS, 0x4E, 0xE5])
            order = [0xC1, 0xC6, 0xC2, 0xC7, 0xC3, 0xC8, 0xC4, 0xC9, 0xC5]
            head += b"".join(bytes([t, 0, s, 2, 0, 0, 0, 2]) for s in order)
            f.write(head.ljust(256, b"\0"))
            for s in order:
                at = (t * SECTORS + s - 0xC1) * 512
                f.write(disk[at : at + 512])
    print(f"{out}: {len(words) + len(chosen)} files, {free} KB free")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
