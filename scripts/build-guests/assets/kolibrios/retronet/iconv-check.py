#!/usr/bin/env python3
"""iconv-check.py BUILT : runs the three replaced functions in an emulated processor (uv run --with unicorn)."""

import struct
import sys
from pathlib import Path

from unicorn import UC_ARCH_X86, UC_MODE_32, Uc
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ESP

b = Path(sys.argv[1]).read_bytes()
D = 0x501000


def conv(to, fr, data, cap=4096):
    u = Uc(UC_ARCH_X86, UC_MODE_32)
    u.mem_map(0, 0x400000)
    u.mem_write(0, b)
    u.mem_map(0x500000, 0x20000)
    u.mem_write(0x1AA988, b"\xb8" + struct.pack("<I", 0x500000) + b"\xc3")

    def c(fn, *a):
        sp = 0x51F000
        u.mem_write(sp, struct.pack(f"<{len(a) + 1}I", 0x3FFFF0, *a))
        u.reg_write(UC_X86_REG_ESP, sp)
        u.emu_start(fn, 0x3FFFF0)
        return u.reg_read(UC_X86_REG_EAX)

    u.mem_write(D, to + b"\0")
    u.mem_write(D + 64, fr + b"\0")
    cd = c(0xC4C8B, D, D + 64)
    u.mem_write(D + 256, data)
    u.mem_write(D + 128, struct.pack("<4I", D + 256, len(data), 0x508000, cap))
    r = c(0xC4CE6, cd, D + 128, D + 132, D + 136, D + 140)
    _, left, o, _ = struct.unpack("<4I", u.mem_read(D + 128, 16))
    return r, struct.unpack("<I", u.mem_read(0x500000, 4))[0], left, bytes(u.mem_read(0x508000, o - 0x508000))


U = b"UTF-8"
s = "Ääkköset · “x” € plain"
assert conv(U, b"ISO-8859-1", s.encode("cp1252")) == (0, 0, 0, s.encode())
assert conv(b"ISO-8859-1//TRANSLIT", U, s.encode())[3] == s.encode("cp1252")
for e, n in (("cp1251", b"windows-1251"), ("koi8-r", b"KOI8-R"), ("iso8859-5", b"ISO-8859-5"), ("cp866", b"CP866")):
    r = "Привет, мир"
    assert conv(U, n, r.encode(e))[3] == r.encode(), e
    assert conv(n, U, r.encode())[3] == r.encode(e), e
assert conv(U, U, "aä日".encode()[:-1]) == (0xFFFFFFFF, 22, 2, "aä".encode())
assert conv(U, U, b"a\xffb") == (0xFFFFFFFF, 138, 2, b"a")
assert conv(U, U, "ää".encode(), 3) == (0xFFFFFFFF, 7, 2, "ä".encode())
print("ok")
