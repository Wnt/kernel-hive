#!/usr/bin/env python3
"""poslink.py — POS G's `link` command, run on a PERQ disk image from outside.

WHY. A POS .RUN file names every module by its disk address and date, so it has to be
made on the disk it runs from. The guest's own linker does that in minutes of emulated
time and needs a human at the keyboard; this makes the same file while the image is
built. It follows Link.Pas, RunRead.Pas and RunWrite.Pas of POS G.6 and was compared
word for word with what `link` wrote inside the guest (docs/guests/perq.md).

usage: poslink.py IMAGE 'part>dir>program' 'part>dir>out.RUN' > out.RUN
"""

import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posfs

SYSTEM_RUN = "boot>System.7.Run"  # what `link` starts from: the running system
QCODE = 4  # POS G; F.x segments carry 3
FUDGE = 0o2000  # words kept free between the system's globals and the program's


def words(*v):
    return struct.pack(f"<{len(v)}H", *[x & 0xFFFF for x in v])


def read_system(run):
    """-> (header, the system segments as records of a user program, {name: (gdb offset, isn)})"""
    w = struct.unpack(f"<{len(run) // 2}H", run[: len(run) // 2 * 2])
    p, out, known = 11, b"", {}
    while w[p] == 2:
        name, sizes = run[p * 2 + 2 : p * 2 + 10], w[p + 8 : p + 13]
        out += words(1) + name + words(*sizes)
        known[name] = sizes[2:4]
        p += 13
        while w[p] == 3:  # its imports
            p += 7
    return w[:11], out, known


class Linker:
    def __init__(self, volume, folder):
        self.v = volume
        self.folder = folder
        self.head, self.sysrec, self.known = read_system(self.read(SYSTEM_RUN)[0])
        self.offset = (self.head[4] + FUDGE + 255) // 256 * 256
        self.count = self.head[10]
        self.segs = []

    def read(self, path):
        _, d, name, _ = self.v.resolve(path)
        fid = self.v.find(d, name)[0]
        return (self.v.read(fid), fid) if fid else (None, 0)

    def segment(self, name):
        for place in (self.folder, "boot>"):
            data, fid = self.read(place + name + ".SEG")
            if data:
                break
        else:
            raise posfs.PosError(f"{name}.SEG not found")
        if data[1] != QCODE:
            raise posfs.PosError(f"{name}.SEG has Q-code version {data[1]}, not {QCODE}")
        imports, block, gdb = struct.unpack_from("<HHH", data, 112)
        gdb += gdb & 1
        s = {
            "name": data[2:10],
            "root": f"sys:{place}{name}",
            "program": data[0] & 1,
            "hint": (fid, *struct.unpack("<HH", self.v.im.block(fid)[8:12])),
            "sizes": (gdb, 2 * imports, self.offset + 2 * imports, self.count, (block - 1) * 256),
            "imports": [],
        }
        for i in range(imports):
            e = data[block * 512 + i * 110 :][:110]
            file = e[9 : 9 + e[8]].decode("latin1")
            if file.upper().endswith((".PAS", ".FOR")):
                file = file[:-4]
            s["imports"].insert(0, (e[:8], file))
        self.offset += 2 * imports + gdb
        self.count += 1
        self.known[s["name"]] = s["sizes"][2:4]
        self.segs.append(s)

    def link(self, program):
        self.segment(program)
        for s in self.segs:  # grows while it is walked, as in Link.Pas
            for name, file in s["imports"]:
                if name.strip() and name not in self.known:
                    self.segment(file)
        main = self.segs[0]["sizes"]
        h = self.head
        out = words(2, h[1], 0, main[2], self.offset, 16, 4, 4, 4, main[3], self.count)
        out += self.sysrec
        for s in self.segs:
            out += words(2) + s["name"] + words(*s["hint"], *s["sizes"])
            for name, _ in s["imports"]:
                out += words(3) + name + words(*(self.known[name] if name.strip() else main[2:4]))
        out += words(4)
        for s in self.segs:
            root = s["root"].encode("latin1")
            out += words(len(root)) + root + b"\0" * (len(root) & 1)
        return out


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    folder, _, program = argv[2].rpartition(">")
    sys.stdout.buffer.write(Linker(posfs.Volume(argv[1]), folder + ">").link(program))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
