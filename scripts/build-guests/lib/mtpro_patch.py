#!/usr/bin/env python3
"""Repair the start of Master Tracks Pro 3.6 (docs/guests/atarist.md): mtpro_patch.py IN.PRG OUT.PRG

The program puts its own handlers behind four VDI vectors (vex_curv, vex_motv, vex_butv,
vex_timv). Each handler ends with a jump through the old vector, but the program stores the
old vector only after the VDI call has returned. A timer tick in between jumps to address 0:
"Panic: Illegal Instruction, pc=00000030". It does so on stock Hatari too.

Here all four variables point to an RTS before the first call, so an early tick just returns.
The room comes from five stack clean-ups that the function does not need: it ends with UNLK.
"""

import hashlib
import struct
import sys

IN_SHA = "2cbed19919a04c189ce111a05ae8f2eee46682dbf456d3d38b7c45a45496eaa9"
HEADER = 28
START, END = 0xF626, 0xF690  # in the text segment: from the first vex_ call to the next part
RTS = 0x962C  # the RTS at the end of the timer handler
OLD_VECTORS = (-0xDD2, -0xDDA, -0xDDE, -0xDCA)  # from A4: curv, motv, butv, timv
CLEANUPS = (0xF636, 0xF64A, 0xF65E, 0xF676, 0xF68C)  # LEA n(A7),A7
PC_RELATIVE = (0xF62A, 0xF63E, 0xF652, 0xF66A, 0xF67A)  # PEA d(PC)


def patched_part(text: bytes) -> bytes:
    """The same code between START and END, with the variables set first."""
    out = bytearray(struct.pack(">Hh", 0x41FA, RTS - (START + 2)))  # LEA rts(PC),A0
    for var in OLD_VECTORS:
        out += struct.pack(">Hh", 0x2948, var)  # MOVE.L A0,var(A4)
    at = START
    while at < END:
        word = struct.unpack_from(">H", text, at)[0]
        if at in CLEANUPS:
            if word != 0x4FEF:
                raise ValueError(f"no stack clean-up at {at:#x}")
            at += 4
        elif at in PC_RELATIVE:
            if word != 0x487A:
                raise ValueError(f"no PEA d(PC) at {at:#x}")
            target = at + 2 + struct.unpack_from(">h", text, at + 2)[0]
            out += struct.pack(">Hh", word, target - (START + len(out) + 2))
            at += 4
        else:
            out += text[at : at + 2]
            at += 2
    if len(out) != END - START:
        raise ValueError("the part changed its length")
    return bytes(out)


def patch(program: bytes) -> bytes:
    if hashlib.sha256(program).hexdigest() != IN_SHA:
        raise ValueError("not the MTPRO36.PRG this patch was made for")
    part = patched_part(program[HEADER:])
    return program[: HEADER + START] + part + program[HEADER + END :]


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: mtpro_patch.py IN.PRG OUT.PRG", file=sys.stderr)
        return 2
    with open(argv[1], "rb") as f:
        program = f.read()
    with open(argv[2], "wb") as f:
        f.write(patch(program))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
