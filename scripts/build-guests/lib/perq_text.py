#!/usr/bin/env python3
"""perq_text.py — make the `perq` station's disk: POS G.7 plus period software for documents.

WHY. The PERQ was sold for documents, and G.7 as distributed carries two text editors
(`edit`, `pepper`) but nothing that sets type. PERQemu's release has what is missing on
its other two disk images, and this moves it over:

  f1.prqm     Mint 2B(7), Peter Hibbard's document formatter (CMU): sets text, maths,
              tables and drawings in proportional type, and shows the pages on the screen
  g6mic.prqm  3Prose (PERQ Systems, 1983), a formatter for plain text, and the drawing
              program DP, whose pictures Mint can place in a document

usage: perq_text.py DISKS_DIR EXTRAS_DIR OUT.prqm

DISKS_DIR is the release's Disks/ (read only), EXTRAS_DIR the files written for the
museum (Default.Profile, …). The same input gives the same bytes.

MINT ON G.7. Mint was compiled for POS F and only its .SEG files survive. POS G added
Q-codes and removed one Mint does not use, so the code itself runs; what moved is the
interface of three system modules. MINT_EDITS is the whole difference.
"""

import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posboot
import posfs
import poslink

MINT_FROM, MINT_TO = "extra>utils>Mint>", "accent>Mint>"
APPS_TO = "boot>Apps>"

# Modules G.7 has itself (same interface), the old linker, transfer scripts, the unformatted
# reference manual and what is left over from CMU's own runs.
MINT_SKIP = re.compile(
    r"(popupcurs|realfunctions|fileutils|io|rs232baud|controlstore|clock|linker|linkx)\.seg"
    r"|linker\.\w+|mint\.run|read\.me|csdx\.bin|(get|put)\w+\.cmd|refman.*|refer(\d+|\w)(\..*)?",
    re.IGNORECASE,
)

APPS_FROM = ("boot>prose>", "boot>dp>")
APPS = ["3Prose.seg", "DP.Seg", "DPHelp", "DP.Commands", "Circle.Bin"]
APPS += [f"{n}.SEG" for n in ("PopWindow", "FindSymbols", "AllocSupport", "Magnifier", "PressSupport")]
# The Canon laser printer: CPrint for text, ScreenDump for what the screen shows
APPS += ["CIOCX.Bin", "CIOSidCX.Bin", "Can40.Kst", "Can40p.Kst", "FGO.Kst"]
APPS += ["CPrint.seg", "ModCPrint.seg", "CPrintSwitch.Seg", "Canon.seg", "CanonBlock.seg", "CanonUtils.seg"]
APPS += ["EServeDefs.Seg", "InFile.Seg", "ScreenDump.Seg"]
PRINTER = "SIDCX.seg"

PROFILE = "boot>Default.Profile"
PROFILE_LINES = [
    (b"#Login", f"    /SetSearch=sys:{APPS_TO} /SetSearch=sys:{MINT_TO}\r\n#SID CanonCX\r\n"),
    (
        b"EDIT [file]",
        """run' PEPPER    F F 8  PEPPER [file]        Edit -file- with word wrap and windows\r
run' MINT      F F 8  MINT                 Set a document in type and show its pages\r
run' 3PROSE    F F 8  3PROSE [file]        Format the plain text of -file-\r
run' DP        F F 8  DP                   Draw pictures\r
""",
    ),
]

CALL, LGA, LDG, ENABLE, RAISE = 234, 194, 192, 242, 243  # CALLXB, LGAB, LDGB, ENABLE, QRAISE
# file -> [(bytes as compiled for F, bytes for G, how many there are)]; operands are
# (import number, routine | variable | exception number)
MINT_EDITS = {
    # IO_Unit gained DevInterrupt as routine 0, everything else moved up one
    "dp.io.seg": [([CALL, 5, 0], [CALL, 5, 1], 7)],
    # Screen gained SVarLine (routine 18) and the variables SScreenW … SNumTitleChars
    "report.seg": [([CALL, 7, 18], [CALL, 7, 19], 4), ([CALL, 4, 0], [CALL, 4, 1], 1)],
    "popold.seg": [([LGA, 5, 0], [LGA, 5, 1], 27), ([CALL, 8, 7], [CALL, 8, 8], 3)],
    "popup.new.seg": [
        ([LGA, 5, 0], [LGA, 5, 1], 27),
        ([CALL, 8, 7], [CALL, 8, 8], 3),
        ([CALL, 8, 0], [CALL, 8, 1], 1),
    ],
    "osinterface.seg": [([LGA, 1, 0], [LGA, 1, 1], 3), ([LDG, 1, 4], [LDG, 1, 11], 4)],
    # the exception CursOutSide went from 28 to 29
    "mint.scr.seg": [([ENABLE, 1, 0, 28], [ENABLE, 1, 0, 29], 1), ([RAISE, 1, 0, 28], [RAISE, 1, 0, 29], 1)],
}
# Window titles became String[255] (128 words on the stack, 41 before). The two routines
# that pass one grow by two bytes per title, so they move into the slack behind the code.
TITLE_ROUTINES = [("OSITITLE", 1), ("OSISCREENINIT", 2)]
ATPB = 188  # add a signed byte to the stack pointer


def for_g(name, data):
    """A POS F segment for POS G: its version byte, and MINT_EDITS."""
    b = bytearray(data)
    if b[1] != 3:
        raise posfs.PosError(f"{name}: Q-code version {b[1]}, not POS F's 3")
    b[1] = poslink.QCODE
    for old, new, count in MINT_EDITS.get(name.lower(), []):
        if b.count(bytes(old)) != count:
            raise posfs.PosError(f"{name}: {b.count(bytes(old))} times {old}, not {count}")
        b = b.replace(bytes(old), bytes(new))
    if name.lower() == "osinterface.seg":
        for routine, titles in TITLE_ROUTINES:
            widen_titles(b, routine, titles)
    return bytes(b)


def widen_titles(b, routine, titles):
    imports, block, _ = struct.unpack_from("<HHH", b, 112)
    table, count = struct.unpack_from("<HH", b, 512)
    table = 512 + 2 * table
    names = block * 512 + imports * 110
    width = 14 if b[0] & 2 else 8  # flag LongIds
    i = [b[names + width * k :][:width].rstrip() for k in range(count)].index(routine.encode())
    start, end = struct.unpack_from("<2H", b, table + 16 * i + 6)
    code = b[512 + start : 512 + end + 1]
    if code.count(bytes([ATPB, 41])) != titles:
        raise posfs.PosError(f"{routine}: not {titles} titles")
    code = code.replace(bytes([ATPB, 41]), bytes([ATPB, 64, ATPB, 64]))
    free = len(b[: block * 512].rstrip(b"\0"))
    free = max(free, table + 16 * count)
    free += (free ^ start) & 1  # string constants sit on even addresses
    if free + len(code) > block * 512:
        raise posfs.PosError(f"{routine}: no room")
    b[free : free + len(code)] = code
    struct.pack_into("<2H", b, table + 16 * i + 6, free - 512, free - 512 + len(code) - 1)


def profile(data):
    """What login does for every user: find the new programs, and name them in the `?` list."""
    for after, new in PROFILE_LINES:
        if data.count(after) != 1:
            raise posfs.PosError(f"{PROFILE}: {data.count(after)} times {after!r}")
        at = data.index(b"\r\n", data.index(after)) + 2
        data = data[:at] + new.encode() + data[at:]
    return data


def listing(volume, folder):
    return sorted(
        (p[len(folder) :], fid)
        for p, fid, kind in volume.files()
        if p.lower().startswith(folder.lower()) and ">" not in p[len(folder) :] and kind != posfs.DIRFILE
    )


def main(argv):
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    disks, extras, out = argv[1:]
    disk = posfs.Volume(os.path.join(disks, "g7.prqm"))
    f1 = posfs.Volume(os.path.join(disks, "f1.prqm"))
    g6 = posfs.Volume(os.path.join(disks, "g6mic.prqm"))

    disk.mkdir(MINT_TO[:-1])
    for name, fid in listing(f1, MINT_FROM):
        if not MINT_SKIP.fullmatch(name):
            data = f1.read(fid)
            disk.put(MINT_TO + name, for_g(name, data) if name.lower().endswith(".seg") else data)
    disk.mkdir(APPS_TO[:-1])
    for folder in APPS_FROM:
        for name, fid in listing(g6, folder):
            disk.put(APPS_TO + name, g6.read(fid))
    for name, fid in listing(g6, "boot>"):
        if name in APPS:
            disk.put(APPS_TO + name, g6.read(fid))
        if name == PRINTER:
            disk.put("boot>SIDCX.SEG", g6.read(fid))
    system = posboot.System(posboot.read(disk, posboot.SYSTEM_RUN))
    for module in ("SIDCX", "AlignMemory"):
        system.install(disk, "sys:boot>" + module)
    system.bind()
    posboot.install(disk, system)
    for folder, program, run in (
        (MINT_TO, "mint.scr", "mint"),
        (APPS_TO, "3Prose", "3Prose"),
        (APPS_TO, "DP", "DP"),
        (APPS_TO, "CPrint", "CPrint"),
        (APPS_TO, "ScreenDump", "ScreenDump"),
    ):
        disk.put(f"{folder}{run}.RUN", poslink.Linker(disk, folder).link(program))
    _, folder, name, _ = disk.resolve(PROFILE)
    disk.put(PROFILE, profile(disk.read(disk.find(folder, name)[0])))
    with open(os.path.join(extras, "files")) as f:
        posfs.apply(disk, f, extras)
    disk.check(("boot", "accent", "user"))
    disk.im.save(out)
    print("free blocks:", posfs.free_blocks(disk))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
