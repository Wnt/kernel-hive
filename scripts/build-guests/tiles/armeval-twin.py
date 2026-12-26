#!/usr/bin/env python3
"""Compose the armeval disc: Acorn's Disc 3 plus $.Twin from Disc 1 (ADFS old map, .adl).

usage: armeval-twin.py disc3.adl disc1.adl out.adl
"""

import sys

ROOT = 512  # the root directory
FIRST = ROOT + 5  # its first entry; 26 bytes each, at most 47


def pos(sector):
    """Offset in the file. ADFS L numbers side 0 (sectors 0-1279) first, then side 1;
    an .adl file interleaves the two sides by track."""
    track, rest = divmod(sector, 16)
    return ((track * 2 if track < 80 else (track - 80) * 2 + 1) * 16 + rest) * 256


def checksum(sector):
    total = 255
    for i in range(254, -1, -1):
        if total > 255:
            total = (total & 255) + 1
        total += sector[i]
    return total & 255


def entries(disc):
    return [disc[FIRST + 26 * i : FIRST + 26 * (i + 1)] for i in range(47) if disc[FIRST + 26 * i]]


def main(disc3, disc1, out):
    with open(disc3, "rb") as f:
        disc = bytearray(f.read())
    with open(disc1, "rb") as f:
        source = f.read()
    for image in (disc, source):
        if checksum(image[:256]) != image[255] or checksum(image[256:512]) != image[511]:
            sys.exit("bad map checksum")
    twin = next(e for e in entries(source) if bytes(c & 127 for c in e[:4]) == b"Twin")
    size = int.from_bytes(twin[18:22], "little")
    start = int.from_bytes(twin[22:25], "little")
    need = (size + 255) // 256
    count = len(entries(disc))
    free = int.from_bytes(disc[0:3], "little")
    length = int.from_bytes(disc[256:259], "little")
    if count >= 47 or disc[0x1FE] != 3 or length < need:
        sys.exit("no room")
    for i in range(need):
        disc[pos(free + i) : pos(free + i) + 256] = source[pos(start + i) : pos(start + i) + 256]
    entry = bytearray(twin)
    entry[22:25] = free.to_bytes(3, "little")
    disc[FIRST + 26 * count : FIRST + 26 * (count + 1)] = entry
    disc[0:3] = (free + need).to_bytes(3, "little")
    disc[256:259] = (length - need).to_bytes(3, "little")
    disc[255] = checksum(disc[:256])
    disc[511] = checksum(disc[256:512])
    with open(out, "wb") as f:
        f.write(disc)
    print(f"Twin at sector {free}, {size} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:])
