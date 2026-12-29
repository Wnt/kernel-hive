#!/usr/bin/env python3
"""netsurf-fix.py UNPACKED OUT : NetSurf 3.4 of KolibriOS r8930 with the museum's home page, a character
set conversion that works, a timer that ends and error pages that show.
Needs zig (uv run --with ziglang). UNPACKED is the CD's kolibrios/netsurf/netsurf after unkpck.py."""

import hashlib
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

H = os.path.dirname(os.path.abspath(__file__))
b = bytearray(Path(sys.argv[1]).read_bytes())
LO, HI, OPEN, CLOSE, ICONV, ERRNO = 0xC4090, 0xC4C8B, 0xC4C8B, 0xC4CDC, 0xC4CE6, 0x1AA988
old = b"http://board.kolibrios.org/ucp.php?mode=login\0"
assert b.count(old) == 1, "not the known program"
i = b.find(old)
b[i : i + len(old)] = b"http://search.retronet/".ljust(len(old), b"\0")
# schedule_run returned now - next: below zero, "wait for ever", so a page stopped
# loading until the mouse moved. Now next - now + 1 tick
assert b[0x676BD:0x676C1] == bytes.fromhex("29c289d0")
b[0x676BD:0x676C1] = bytes.fromhex("29d04090")
# poll_fetch gave up on every answer from 400 on with a message whose text pointer it had not set, and the program
# died of it.
# Now such an answer goes the way of a 200, so the server's own "404 Not Found" page shows
assert b[0x8AB6:0x8ABD] == bytes.fromhex("c7459005000000")
b[0x8AB6:0x8ABB] = b"\xe9" + struct.pack("<i", 0x8843 - 0x8ABB)
with tempfile.TemporaryDirectory() as t:
    with open(f"{t}/tables.h", "w") as f:
        for n in ("cp1251", "koi8_r", "cp866", "iso8859_2", "cp1252"):
            r = range(128, 160 if n == "cp1252" else 256)
            v = [ord(bytes([c]).decode(n, "replace")) for c in r]
            v = [c if x == 0xFFFD else x for c, x in zip(r, v)]
            f.write(f"static const u16 t_{n}[] = {{{','.join(map(str, v))}}};\n")
    with open(f"{t}/x.ld", "w") as f:
        f.write(
            f"kh_errno = {ERRNO}; SECTIONS {{ . = {LO}; .t : {{ KEEP(*(.entry)) *(.text*) *(.rodata*) *(.data*) }} "
            f"/DISCARD/ : {{ *(.comment*) *(.note*) *(.eh_frame*) }} }}"
        )
    subprocess.check_call(
        [
            sys.executable,
            "-m",
            "ziglang",
            "cc",
            "-target",
            "x86-freestanding-none",
            "-mcpu=pentium",
            "-Os",
            "-ffreestanding",
            "-fno-pic",
            "-fno-stack-protector",
            "-fno-sanitize=all",
            "-fomit-frame-pointer",
            "-fno-asynchronous-unwind-tables",
            "-nostdlib",
            "-static",
            "-I",
            t,
            "-T",
            f"{t}/x.ld",
            "-Wl,-e,kh_iconv",
            "-o",
            f"{t}/o",
            f"{H}/iconv.c",
        ]
    )
    e = Path(f"{t}/o").read_bytes()


def w(o, f="<I"):
    return struct.unpack_from(f, e, o)[0]


S = [struct.unpack_from("<10I", e, w(32) + 40 * k) for k in range(w(48, "<H"))]
tx = [s for s in S if s[3] == LO]
assert len(tx) == 1 and tx[0][5] <= HI - LO, [hex(x) for s in S for x in (s[3], s[5])]
c = e[tx[0][4] : tx[0][4] + tx[0][5]]
b[LO : LO + len(c)] = c
for at, to in zip((OPEN, CLOSE, ICONV), struct.unpack("<3I", c[:12])):
    b[at : at + 5] = b"\xe9" + struct.pack("<i", to - at - 5)
Path(sys.argv[2]).write_bytes(b)
print(len(c), "bytes", hashlib.sha256(b).hexdigest())
