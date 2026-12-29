#!/usr/bin/env python3
"""make-vgabios.py <vgabios-stdvga.bin> <out>: SeaVGABIOS without its wide-screen modes.

GENPMI.DLL of OS/2 has room for 64 VESA modes and traps (c0000005) on the 65th. QEMU's
VGA BIOS leaves out the modes that do not fit into the video memory: 46 are left with
2 MB, 69 with 4 MB. 1280x1024 in 65536 colours needs 4 MB. Without the modes from 0x175 on,
all of them newer than OS/2 Warp 4, 52 are left.
"""

import struct
import sys

ENTRY = struct.Struct("<HHHHBBBBH")  # vgasrc/bochsvga.c, struct bochsvga_mode

rom = bytearray(open(sys.argv[1], "rb").read())
size = rom[2] * 512
if rom[:2] != b"\x55\xaa" or sum(rom[:size]) & 255:
    sys.exit("not a sound option ROM")
at = rom.find(ENTRY.pack(0x100, 4, 640, 400, 8, 8, 16, 0, 0xA000))
if at < 0 or rom.find(ENTRY.pack(0x101, 4, 640, 480, 8, 8, 16, 0, 0xA000)) != at + ENTRY.size:
    sys.exit("no mode table where one was expected")
gone = 0
while 0x100 <= (mode := ENTRY.unpack_from(rom, at)[0]) < 0x200:
    if mode >= 0x175:
        struct.pack_into("<H", rom, at + 4, 0xFFF0)  # wider than the card: the BIOS drops it
        gone += 1
    at += ENTRY.size
rom[size - 1] = (rom[size - 1] - sum(rom[:size])) & 255
open(sys.argv[2], "wb").write(rom)
print(f"{gone} modes dropped")
