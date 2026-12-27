#!/usr/bin/env python3
"""posboot.py — POS G's `makeboot`, run on a PERQ disk image from outside, and `link /System` for one module.

WHY. The keys Ctrl+Shift+P print the screen in every POS program, through a module named
SID (screen image dump) inside the system itself. The one POS G.7 ships with says that no
printer is connected. PERQ Systems' installation script for the Canon laser printer
(`extra>canon>shell.cmd` on g6mic.prqm) links a new system with SIDCX in its place and then
runs `makeboot`; this does the same to a disk image, so the station needs no session at the
keyboard. It follows MakeBoot.Pas of POS G.6.

A system segment keeps its number and place, and what is new goes behind the last one. So
every program on the disk that was linked before still runs. The code that is new stays on
the disk until it is called, as if it had been swapped out. The memory below 128 K words is
full to the last few blocks, and with two more of them taken the system stops before the login.

usage: posboot.py IMAGE    build System.7.a.Boot of the disk anew and compare it with the one there
"""

import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posfs
from poslink import SYSTEM_RUN, words

BOOT, CONFIG, FONT = "boot>System.7.a.Boot", "boot>System.7.Config", "boot>Fix13.Kst"
BOOT_KIND = 15  # file type of a boot file
SAT, SIT, FONTSEG, SCREEN, CURSOR, IO, NAMES, FIRST = range(1, 9)  # segment numbers
SEGMENTS, ENTRIES = 96, 128
SCREEN_BLOCKS, IO_BLOCKS, MEMORY = 192, 8, 512  # portrait; the image is a quarter megabyte
DATA, HERE, FULL, ABSENT = 0x10, 0x40, 0x20, 1  # flags of a SAT entry
MOBILITY = {"UM": 0, "US": 1, "LS": 2, "SW": 3}
LOADED = 4


class System:
    """System.7.Run: its header, its segments and where their .SEG files are."""

    def __init__(self, run):
        w = struct.unpack(f"<{len(run) // 2}H", run[: len(run) // 2 * 2])
        self.head, self.segs, p = list(w[:11]), [], 11
        while w[p] == 2:
            seg = {"name": run[p * 2 + 2 : p * 2 + 10], "hint": w[p + 5 : p + 8], "imports": []}
            seg["gdb"], seg["xst"], seg["off"], seg["isn"], seg["code"] = w[p + 8 : p + 13]
            p += 13
            while w[p] == 3:
                seg["imports"].append((run[p * 2 + 2 : p * 2 + 10], *w[p + 5 : p + 7]))
                p += 7
            self.segs.append(seg)
        p = 2 * p + 2
        for seg in self.segs:
            n = struct.unpack_from("<H", run, p)[0]
            seg["root"] = run[p + 2 : p + 2 + n].decode("latin1")
            p += 2 + n + (n & 1)

    def bytes(self):
        out = words(*self.head)
        for s in self.segs:
            out += words(2) + s["name"] + words(*s["hint"], s["gdb"], s["xst"], s["off"], s["isn"], s["code"])
            for name, off, isn in s["imports"]:
                out += words(3) + name + words(off, isn)
        out += words(4)
        for s in self.segs:
            root = s["root"].encode("latin1")
            out += words(len(root)) + root + b"\0" * (len(root) & 1)
        return out

    def install(self, volume, root):
        """Take the .SEG file `root` into the system: in the place of its namesake, or as a new last segment."""
        _, folder, name, _ = volume.resolve(root.split(":")[1] + ".SEG")
        fid = volume.find(folder, name)[0]
        data = volume.read(fid)
        seg = next((s for s in self.segs if s["name"] == data[2:10]), None)
        if not seg:
            seg = {"name": data[2:10], "isn": len(self.segs)}
            self.segs.append(seg)
            self.head[10] = len(self.segs)
        imports, block, gdb = struct.unpack_from("<HHH", data, 112)
        end = self.head[4]
        seg.update(root=root, hint=(fid, *struct.unpack("<HH", volume.im.block(fid)[8:12])))
        seg.update(gdb=gdb + (gdb & 1), xst=2 * imports, off=end + 2 * imports, code=(block - 1) * 256)
        self.head[4] = seg["off"] + seg["gdb"]
        seg["swapped"] = True
        seg["wants"] = [data[block * 512 + i * 110 :][:8] for i in reversed(range(imports))]

    def bind(self):
        known = {s["name"]: s for s in self.segs}
        for s in self.segs:
            for name in s.pop("wants", []):
                if name not in known:
                    raise posfs.PosError(f"{s['root']} wants {name.decode()}, which the system lacks")
                s.setdefault("bound", []).append((name, known[name]["off"], known[name]["isn"]))
            # what was there already and moved: its callers must know the new place
            s["imports"] = [
                (name, known[name]["off"] if name in known else off, isn)
                for name, off, isn in s.pop("bound", s.get("imports"))
            ]


def read(volume, path):
    _, folder, name, _ = volume.resolve(path)
    return volume.read(volume.find(folder, name)[0])


def build(volume, system):
    """-> (the boot file, [(segment, its first block in the file)] of what is swapped in from it)"""
    config = {}
    for line in read(volume, CONFIG).decode("latin1").split("\r\n"):
        if line.strip():
            name, kind = line.split()
            config[name[:8].upper().ljust(8).encode()] = MOBILITY[kind]
    font = read(volume, FONT)
    code = []
    for s in system.segs:
        data = read(volume, s["root"].split(":")[1] + ".SEG")
        code.append(data[512 : 512 + s["code"] * 2])

    sat = [(FULL | ABSENT, 0)] * ENTRIES
    sit = [[0, 0, MOBILITY["SW"], 0, 0, 0, 0, 0] for _ in range(SEGMENTS)]
    names = [b" " * 8] * ENTRIES
    chain, swapped, body = [], [], bytearray(4 * 512)  # SAT and SIT are filled in last
    out = []  # segments that start swapped out
    base = 0

    def segment(n, name, size, flags, mobility, data, words45=(0, 0)):
        nonlocal base
        sat[n] = (flags | (base & 255) << 8, base >> 8 | (size - 1) << 7)
        used = 0xFF if flags & HERE else 0
        log = len(body) // 512 if n not in (SAT, SIT) else n - 1
        sit[n] = [0, used, config.get(name, mobility) | LOADED, 0, 0, log, *words45]
        names[n] = name
        chain.append(n)
        base += size
        body.extend(data)

    here = HERE | FULL | DATA
    segment(SAT, b"*SAT*   ", 1, here, 0, b"", (0, 0))
    segment(SIT, b"*SIT*   ", 3, here, 1, b"", (2, 0))
    segment(CURSOR, b"*Cursor*", 2, here, 0, bytes(1024), (1, 0))
    segment(SCREEN, b"*Screen*", SCREEN_BLOCKS, here, 0, b"", (SCREEN_BLOCKS - 1, 0))
    pages = (len(font) + 511) // 512
    segment(FONTSEG, b"*Font*  ", pages, here, 1, font.ljust(pages * 512, b"\0"), (pages - 1, 0))
    never = (0x20, 0x40)  # when the code was written: 1 January of year 0
    for k, (s, text) in enumerate(zip(system.segs, code)):
        if s.get("swapped"):
            out.append((FIRST + k, s["name"], text))
            names[FIRST + k] = s["name"]
            continue
        swapped.append((FIRST + k, len(body) // 512))
        segment(FIRST + k, s["name"], len(text) // 512, HERE | FULL, 1, text, never)
    stack = FIRST + len(system.segs)
    names[stack], names[IO] = b"*Stack* ", b"*IO*    "
    names[NAMES] = b"*Names* "
    swapped.append((NAMES, len(body) // 512))
    segment(NAMES, b"*Names* ", 2, HERE | FULL, 3, b"".join(names), never)

    size = system.head[5] + (system.head[4] + 255) // 256
    top = max([1] + [s["off"] + s["gdb"] - 1 for s in system.segs])
    w = [0] * (size * 256)
    w[0:2] = top, system.head[3]
    for s in system.segs:
        for i, (_, off, isn) in enumerate(s["imports"]):
            at = s["off"] - s["xst"] + 2 * i
            w[at : at + 2] = off, FIRST + isn
    used = max(s["off"] for s in system.segs)
    segment(stack, b"*Stack* ", size, here, 1, words(*w[: (used + 255) // 256 * 256]), (0x1FF, 0))
    sit[stack][2] |= system.head[6] - 1 << 3
    free = MEMORY - IO_BLOCKS - base
    if free < 1:
        raise posfs.PosError("the system is larger than a quarter megabyte")
    segment(stack + 1, b" " * 8, free, ABSENT | FULL | DATA, 3, b"")
    segment(IO, b"*IO*    ", IO_BLOCKS, HERE | DATA, 0, b"", (IO_BLOCKS - 1, 0))
    tail = b""
    for n, name, text in out:  # the boot reads it to where memory is free, and there it is forgotten
        log = (len(body) + len(tail)) // 512
        sat[n] = HERE | FULL | ABSENT, len(text) // 512 - 1 << 7
        sit[n] = [0, 0xFF, config.get(name, 1) | LOADED, 0, 0, log, *never]
        swapped.append((n, log))
        chain.append(n)
        tail += text
    for n, after in zip(chain, chain[1:] + [SAT]):
        sit[n][0] = after
    unused = stack + 2
    for n in range(unused, SEGMENTS):
        sit[n][0] = (n + 1) % SEGMENTS
    program = FIRST + system.head[9]
    sit[0] = [program, stack, program, system.head[1], unused, FIRST, 0, 0]
    body[: 4 * 512] = b"".join(words(*e) for e in sat).ljust(512, b"\0") + b"".join(words(*e) for e in sit)
    return body + tail, swapped


def seal(body, addresses):
    """Tell each segment where on the disk it lies, and append the block that makes the sum of all words 0."""
    for n, address in addresses:
        struct.pack_into("<I", body, 512 + 16 * n + 6, address)
    total = sum(struct.unpack(f"<{len(body) // 2}H", body))
    return bytes(body) + words(-total).ljust(512, b"\0")


def install(volume, system):
    """Write the boot file of this system, and let the disk start from it."""
    body, swapped = build(volume, system)
    _, folder, name, _ = volume.resolve(BOOT)
    old = posfs.pda(volume.find(folder, name)[0])
    volume.put(SYSTEM_RUN, system.bytes())
    volume.put(BOOT, bytes(len(body) + 512))
    fid = volume.find(folder, name)[0]
    data = seal(body, [(n, posfs.pda(volume.lookup(fid, log))) for n, log in swapped])
    for log in range(len(data) // 512):
        volume.im.write(volume.lookup(fid, log), data[log * 512 : log * 512 + 512])
    volume.im.write(fid, words(BOOT_KIND), 16)
    table = volume.im.block(0)
    if table.count(struct.pack("<I", old)) != 1:
        raise posfs.PosError("the disk does not start from " + BOOT)
    volume.im.write(0, table.replace(struct.pack("<I", old), struct.pack("<I", posfs.pda(fid))))


def compare(volume):
    """Words of the disk's own boot file that this would write differently, by block."""
    system = System(read(volume, SYSTEM_RUN))
    if system.bytes() != read(volume, SYSTEM_RUN).ljust(len(system.bytes()), b"\0")[: len(system.bytes())]:
        raise posfs.PosError("System.7.Run does not come out as it went in")
    body, swapped = build(volume, system)
    _, folder, name, _ = volume.resolve(BOOT)
    fid = volume.find(folder, name)[0]
    new = seal(body, [(n, posfs.pda(volume.lookup(fid, log))) for n, log in swapped])
    old = volume.read(fid)
    print(len(old) // 512, "blocks there,", len(new) // 512, "blocks here")
    a, b = (struct.unpack(f"<{len(x) // 2}H", x) for x in (old, new))
    return [(i // 256, i % 256, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    for block, word, there, here in compare(posfs.Volume(argv[1])):
        print(f"block {block} word {word}: {there:04x} there, {here:04x} here")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
