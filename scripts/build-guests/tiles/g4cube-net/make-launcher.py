#!/usr/bin/env python3
"""make-launcher.py OUT SCRIPT : a static PowerPC Mach-O that only runs /bin/sh SCRIPT, through execve.

Mac OS X 10.1 opens no shell script as an application, its AppleScript has no
"do shell script", and the guest has no compiler.
"""

import struct
import sys

out, script = sys.argv[1:]
BASE, CODE, DATA, SIZE = 0x1000, 0x400, 0x600, 0x1000
sh, path = b"/bin/sh\0", script.encode() + b"\0"
argv = BASE + DATA
a_sh = argv + 12
a_path = a_sh + len(sh)
data = struct.pack(">3I", a_sh, a_path, 0) + sh + path


def load(r, v):
    return [15 << 26 | r << 21 | v >> 16, 24 << 26 | r << 21 | r << 16 | v & 0xFFFF]  # lis, ori


SC, NOP = 0x44000002, 0x60000000
code = [
    32 << 26 | 5 << 21 | 1 << 16,  # lwz  r5,0(r1)     argc
    14 << 26 | 5 << 21 | 5 << 16 | 2,  # addi r5,r5,2
    21 << 26 | 5 << 21 | 5 << 16 | 2 << 11 | 29 << 1,  # slwi r5,r5,2
    31 << 26 | 5 << 21 | 1 << 16 | 5 << 11 | 266 << 1,  # add  r5,r1,r5     environ
    *load(3, a_sh),
    *load(4, argv),
    14 << 26 | 59,
    SC,
    NOP,  # execve
    14 << 26 | 3 << 21 | 1,
    14 << 26 | 1,
    SC,
    NOP,
]  # exit(1)
seg = struct.pack(">2I16s8I", 1, 56, b"__TEXT", BASE, SIZE, 0, SIZE, 7, 7, 0, 0)
thread = struct.pack(">4I40I", 5, 176, 1, 40, BASE + CODE, *[0] * 39)
head = struct.pack(">7I", 0xFEEDFACE, 18, 0, 2, 2, len(seg + thread), 1) + seg + thread
img = bytearray(SIZE)
img[: len(head)] = head
img[CODE : CODE + 4 * len(code)] = struct.pack(f">{len(code)}I", *code)
img[DATA : DATA + len(data)] = data
with open(out, "wb") as f:
    f.write(img)
