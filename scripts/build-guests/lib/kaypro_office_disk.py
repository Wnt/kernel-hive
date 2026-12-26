#!/usr/bin/env python3
"""Compose the Kaypro II's drive B: WordStar 3.3 and Perfect Calc 1.00 on one disk.

The WordStar disk is full, so WordStar could not save a letter on it. Its installer
(WordStar is installed for the Kaypro already) and a leftover temporary file go;
Perfect Calc, the spreadsheet sold with the machine, takes part of the room.
usage: kaypro_office_disk.py wordstar.imd perfectcalc.imd out.imd
"""

import hashlib
import sys
from pathlib import Path

import cpmfs

WORDSTAR_SHA256 = "7cfe1b6015867a91bd2fda467b99e827c9f239b63033be1973a41d2d826da642"
CALC_SHA256 = "f1800a20e11785d402a24cb4c0bfa4b7c0dee600469900f8caa9a8b00c20c429"
DROP = ("WINSTALL.COM", "WS.INS", "WS.$$$")
CALC = ("PC.COM", "PC.OVL")


def pinned(path: str, digest: str) -> bytes:
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected source hash: {path}")
    return data


def logical(image: bytes) -> tuple[dict, bytearray]:
    """The tracks, and cylinders 1 to 39 (cylinder 0 is the boot track)."""
    tracks = cpmfs.imd_read(image)
    return tracks, bytearray(b"".join(tracks[c, 0] for c in range(1, 40)))


def compose(wordstar: bytes, calc: bytes) -> bytes:
    tracks, disk = logical(wordstar)
    source = cpmfs.read_files(logical(calc)[1], cpmfs.KAYPRO_II)
    cpmfs.remove(disk, cpmfs.KAYPRO_II, DROP)
    for name in CALC:
        cpmfs.add(disk, cpmfs.KAYPRO_II, name, source[name])
    for cylinder in range(1, 40):
        tracks[cylinder, 0] = bytes(disk[(cylinder - 1) * 5120 : cylinder * 5120])
    return cpmfs.imd_write(wordstar, tracks)


if __name__ == "__main__":
    image = compose(pinned(sys.argv[1], WORDSTAR_SHA256), pinned(sys.argv[2], CALC_SHA256))
    Path(sys.argv[3]).write_bytes(image)
    print(hashlib.sha256(image).hexdigest(), sys.argv[3])
