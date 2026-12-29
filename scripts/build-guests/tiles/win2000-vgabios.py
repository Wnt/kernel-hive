#!/usr/bin/env python3
"""Give QEMU's stdvga BIOS the 1600x1024 mode of the SGI 1600SW.

win2000-vgabios.py <in: /opt/qemu-station/share/kvm/vgabios-stdvga.bin> <out>

VBEMP offers Windows 2000 the modes of the VGA BIOS, and the stock one has no
1600x1024. The three 1600x900 entries (16, 24 and 32 bpp) become it.
docs/guests/win2000.md.
"""

import struct
import sys


def patch(rom: bytes) -> bytes:
    b = bytearray(rom)
    for bpp in (16, 24, 32):
        old = struct.pack("<HHHB", 6, 1600, 900, bpp)  # memory model is 16 bits wide
        if b.count(old) != 1:
            raise SystemExit(f"win2000-vgabios: {b.count(old)} entries for 1600x900x{bpp}, expected 1")
        i = b.index(old)
        b[i : i + 7] = struct.pack("<HHHB", 6, 1600, 1024, bpp)
    b[-1] = (b[-1] - sum(b)) & 0xFF  # an option ROM sums to zero
    return bytes(b)


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        out = patch(f.read())
    with open(sys.argv[2], "wb") as f:
        f.write(out)
