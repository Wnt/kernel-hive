#!/usr/bin/env python3
"""Put Spectravideo's WordStar 3.30 on the SV-328 or SVI-738 CP/M disk.

Spectravideo sold MicroPro's programs for the SV-328, WordStar already set up for its
80-column console. The SVI-738's console takes the same VT52 codes, but starts with 40
columns: there WordStar's own start and exit hooks (INISUB and UNISUB in MicroPro's
patch area) switch CP/M's I/O byte to the 80-column screen and back.

usage: svi_wordstar.py svi328|svi738 disk.in SVWSMAIL.IMD disk.out
"""

import hashlib
import sys
from pathlib import Path

import cpmfs

WORDSTAR_SHA256 = "f0c1492ebd2a19d8b3b4b1755378bd700e0f82e4d54d19d7990a873f92154fab"
INPUT_SHA256 = {
    "svi328": "ccb36857bead40a119acced4ff179325eb90ca28a66dd0faf7a4b6c9d9fe2dfa",
    "svi738": "5fa4b35a894410753ad2488e6bf044719ca6426d18750f9ec53a52cb2a2363ac",
}
SINGLE_SIDED = cpmfs.Layout(1024, 157, 64)
FILES = ("WS.COM", "WSMSGS.OVR", "WSOVLY1.OVR")
# Assembler sources of the SV-328 system disk; the programs built from them stay.
SV328_SOURCES = ("BIOS.ASM", "DEBLOCK.ASM", "IRS232.MAC", "XMIT.MAC", "RECV.MAC")
# The I/O byte's console field: 3 is UC1:, the 80-column screen, and 1 is CRT:.
SHOW_80 = bytes.fromhex("3a0300 f603 320300 c9")
SHOW_40 = bytes.fromhex("3a0300 e6fc f601 320300 c9")


def pinned(path: str, digest: str) -> bytes:
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected source hash: {path}")
    return data


def patch_738(program: bytes) -> bytes:
    """WS.COM for the SVI-738; addresses are as loaded, at 0100h."""
    code = bytearray(program)
    for address, old, new in (
        (0x18A, b"Spectravideo SVI-605", b"Spectravideo SVI-738"),
        (0x287, bytes.fromhex("0000c9 0000c9"), bytes.fromhex("c3cb02 c3dc02")),
        (0x2CB, bytes(len(SHOW_80)), SHOW_80),
        (0x2DC, bytes(len(SHOW_40)), SHOW_40),
    ):
        at = address - 0x100
        if code[at : at + len(old)] != old:
            raise ValueError(f"WS.COM differs at {address:04X}h")
        code[at : at + len(new)] = new
    return bytes(code)


def install(disk: bytearray, layout: cpmfs.Layout, wordstar: bytes, machine: str) -> None:
    tracks = cpmfs.imd_read(wordstar)
    source = cpmfs.read_files(b"".join(tracks[c, 0] for c in range(3, 40)), SINGLE_SIDED)
    if machine == "svi328":
        cpmfs.remove(disk, layout, SV328_SOURCES)
    welcome = cpmfs.read_files(disk, layout)["WELCOME.TXT"].split(b"\x1a")[0]
    title, rest = welcome.split(b"\r\n", 1)
    cpmfs.remove(disk, layout, ["WELCOME.TXT"])
    text = title + b"\r\n\r\nWS LETTER.TXT opens a letter in WordStar.\r\n" + rest.lstrip() + b"\x1a"
    cpmfs.add(disk, layout, "WELCOME.TXT", text)
    for name in FILES:
        data = source[name]
        if name == "WS.COM" and machine == "svi738":
            data = patch_738(data)
        cpmfs.add(disk, layout, name, data)


def compose(machine: str, image: bytes, wordstar: bytes) -> bytes:
    if machine == "svi738":
        boot = 3 * 9 * 512
        disk = bytearray(image[boot:])
        install(disk, cpmfs.SVI_738, wordstar, machine)
        return image[:boot] + bytes(disk)
    tracks = cpmfs.imd_read(image)
    order = [(c, 0) for c in range(3, 40)] + [(c, 1) for c in range(40)]
    disk = bytearray(b"".join(tracks[key] for key in order))
    install(disk, cpmfs.SVI_328, wordstar, machine)
    size = len(tracks[order[0]])
    tracks.update({key: bytes(disk[i * size : (i + 1) * size]) for i, key in enumerate(order)})
    return cpmfs.imd_write(image, tracks)


if __name__ == "__main__":
    machine = sys.argv[1]
    image = pinned(sys.argv[2], INPUT_SHA256[machine])
    result = compose(machine, image, pinned(sys.argv[3], WORDSTAR_SHA256))
    Path(sys.argv[4]).write_bytes(result)
    print(hashlib.sha256(result).hexdigest(), sys.argv[4])
