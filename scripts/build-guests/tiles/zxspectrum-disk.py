#!/usr/bin/env python3
"""Compose the ZX Spectrum's Opus Discovery disk (180 KB, single sided) from Tasword Two's tape.

    zxspectrum-disk.py <blank.opd> <tasword.tap> <out.opd>

blank.opd is a disk the Discovery formatted itself (FORMAT 1;"apps"). The disk gets:
  run        what RUN starts on a machine that was just switched on: it loads tasword
  tasword    Tasword Two's BASIC with its tape commands turned into disk commands, as its
             manual told Microdrive owners to do; tascode = its machine code; tutor = its lesson text
"""

import re
import struct
import sys
from pathlib import Path

WORDS = (
    "RND INKEY$ PI FN POINT SCREEN$ ATTR AT TAB VAL$ CODE VAL LEN SIN COS TAN ASN ACS ATN LN EXP INT SQR SGN ABS "
    "PEEK IN USR STR$ CHR$ NOT BIN OR AND <= >= <> LINE THEN TO STEP|DEF FN|CAT|FORMAT|MOVE|ERASE|OPEN #|CLOSE #|"
    "MERGE|VERIFY|BEEP|CIRCLE|INK|PAPER|FLASH|BRIGHT|INVERSE|OVER|OUT|LPRINT|LLIST|STOP|READ|DATA|RESTORE|NEW|"
    "BORDER|CONTINUE|DIM|REM|FOR|GO TO|GO SUB|INPUT|LOAD|LIST|LET|PAUSE|NEXT|POKE|PRINT|PLOT|RUN|SAVE|RANDOMIZE|"
    "IF|CLS|DRAW|CLEAR|RETURN|COPY"
)
_head, _, _tail = WORDS.partition("|")
TOKENS = {w: 165 + i for i, w in enumerate(_head.split(" ") + _tail.split("|"))}
_PATTERN = re.compile(
    r'"[^"]*"|' + "|".join(re.escape(w) for w in sorted(TOKENS, key=len, reverse=True)) + r"|[a-z][a-z0-9$]*|\d+| |."
)


def line(number: int, text: str) -> bytes:
    """One BASIC line. Keywords in capitals; whole numbers only. {xx} in a string is a raw byte."""
    out = b""
    for m in _PATTERN.finditer(text):
        w = m[0]
        if w in TOKENS:
            out += bytes([TOKENS[w]])
        elif w.isdigit():
            out += w.encode() + b"\x0e\x00\x00" + struct.pack("<H", int(w)) + b"\x00"
        elif w[0] == '"':
            out += re.sub(rb"\{(..)\}", lambda x: bytes.fromhex(x[1].decode()), w.encode())
        elif w != " ":
            out += w.encode()
    return struct.pack(">H", number) + struct.pack("<H", len(out) + 1) + out + b"\r"


def tape(path: str) -> dict[tuple[int, str], bytes]:
    """(type, name) -> data of every block with a header on a .tap."""
    raw, pos, head, files = Path(path).read_bytes(), 0, None, {}
    while pos + 2 <= len(raw):
        size = raw[pos] | raw[pos + 1] << 8
        flag, data = raw[pos + 2], raw[pos + 3 : pos + 1 + size]
        pos += 2 + size
        if flag == 0:
            head = data
        elif head:
            name = head[1:11].decode("latin1").strip()
            files[head[0], name] = data
            if head[0] == 0:
                files[-1, name] = data[: head[15] | head[16] << 8]  # the program without its variables
            head = None
    return files


def split(program: bytes) -> dict[int, bytes]:
    lines, pos = {}, 0
    while pos < len(program):
        size = 4 + (program[pos + 2] | program[pos + 3] << 8)
        lines[program[pos] << 8 | program[pos + 1]] = program[pos : pos + size]
        pos += size
    return lines


# Tasword's tape commands, for the disk. Lines set to None go: they verified a tape.
TASWORD = {
    15: 'POKE 23609,2: CLEAR 31999: GO SUB 4000: LOAD *1;"tascode"CODE : LET a=USR 59081: GO TO 10',
    700: 'CLS : SAVE *1;"tasword" LINE 15: SAVE *1;"tascode"CODE 54784,10751: GO TO 10',
    1030: "SAVE *1;a$CODE b,a: CLS",
    1050: "GO TO 25",
    2010: "CAT 1",
    2020: 'LET j0=0: LET i=16: GO SUB 6000: IF a$="" THEN GO TO 2020',
    2030: "LET b=FN p(62216): LOAD *1;a$CODE (a+b): GO TO 10",
    **dict.fromkeys((710, 770, 780, 790, 800, 900, 1100, 1110)),
}


def code(data: bytes, at: int) -> tuple[int, bytes, int, int]:
    return 3, data, at, 32768


def basic(program: bytes, variables: bytes, start: int) -> tuple[int, bytes, int, int]:
    return 0, program + variables, start, len(program)


def main(blank: str, tasword: str, out: str) -> None:
    disk = bytearray(Path(blank).read_bytes())
    if len(disk) != 184320 or disk[0x106:0x10A] != b"apps":
        sys.exit('the first file is not a 180 KB disk formatted as "apps"')
    tas = tape(tasword)

    lines = split(tas[-1, "tasword"])
    for number, text in TASWORD.items():
        assert number in lines, number
        if text is None:
            del lines[number]
        else:
            lines[number] = line(number, text)
    program = b"".join(lines[k] for k in sorted(lines))
    variables = tas[0, "tasword"][len(tas[-1, "tasword"]) :]

    files = {
        "run": basic(line(10, 'LOAD *1;"tasword"'), b"", 10),
        "tasword": basic(program, variables, 15),
        "tascode": code(tas[3, "tasword"], 54784),
        "tutor": code(tas[3, "tutor"], 32000),
    }
    block, entry = 7, 0x110
    end = bytes(disk[0x110:0x120])
    for name, (kind, data, p1, p2) in files.items():
        body = struct.pack("<BHHH", kind, len(data), p1, p2) + data
        last = block + (len(body) - 1) // 256
        at = (block + 1) * 256  # the directory does not count the boot sector
        disk[at : at + len(body)] = body
        disk[entry : entry + 16] = struct.pack("<BBHH", (len(body) - 1) & 255, 0, block, last) + name.ljust(10).encode()
        block, entry = last + 1, entry + 16
    disk[entry : entry + 16] = end
    Path(out).write_bytes(disk)
    print(f"{out}: {len(files)} files, {720 - block} of 720 blocks free")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
