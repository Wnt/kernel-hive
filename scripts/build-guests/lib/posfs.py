#!/usr/bin/env python3
"""posfs.py — read and write files on a PERQ POS disk image (.prqm; writing: Shugart only).

WHY. POS has no network and PERQemu no shared folder, so software for the
`perq` station has to be placed on the disk image itself. This follows what
POS's own AllocDisk / FileAccess / FileDir modules do (their Pascal source is
on the f15dev.prqm image), so POS's Scavenger finds nothing to repair.

usage:
  posfs.py ls    IMAGE [PREFIX]
  posfs.py get   IMAGE 'part>dir>file' OUTFILE
  posfs.py getall IMAGE 'part>dir>' OUTDIR
  posfs.py apply IMAGE NEWIMAGE < script    (one operation per line)
      mkdir part>dir
      put   HOSTFILE part>dir>file          (replaces an existing file)
      text  HOSTFILE part>dir>file          (LF becomes POS's CR LF)
      rm    part>dir>file

Layout: a sector is a 16-byte header (SerialNum = physical address of the file's
first block, LogBlock, Filler, NextAdr, PrevAdr) and 512 bytes of data. Headers
hold PHYSICAL addresses, the tables in the data hold LOGICAL ones, and logical
block 0 is physical sector 30 (the boot track).
"""

import os
import struct
import sys
import zlib

BOOT = 30  # physical sectors before logical block 0
SECTORS, HEADS = 30, 8
BOOT_SECTORS = {30: BOOT, 24: 48, 16: 32}  # by sectors per track: Shugart, Micropolis, MFM
DIRECT, INDIRECT = 64, 32
HASHFRAME = 31  # directory blocks per hash frame
DIRFILE = 3
STAMP = 0xA9ADC4B8  # any valid POS TimeStamp; replaced from the partition's own files


class PosError(Exception):
    pass


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def lda(lbn):
    return 0xC0000000 | lbn << 8


def unlda(v):
    return (v >> 8) & 0x7FFFF if v else 0


def pda(lbn):
    p = lbn + BOOT
    cyl, rest = divmod(p, SECTORS * HEADS)
    return cyl << 8 | (rest // SECTORS) << 5 | rest % SECTORS


def unpda(v):
    return ((v >> 8) * HEADS + (v >> 5 & 7)) * SECTORS + (v & 31) - BOOT if v else 0


class Image:
    def __init__(self, path):
        with open(path, "rb") as f:
            b = f.read()
        if b[:4] != b"PRQM" or zlib.crc32(b[:-4]) != struct.unpack(">I", b[-4:])[0]:
            raise PosError(f"{path}: not an intact PRQM image")
        self.dir = list(struct.unpack(">8I", b[6:38]))
        d = self.dir
        self.head, self.front = b[:6], b[38 : d[6]]
        info = b[d[4] : d[4] + d[5]]
        o = 9
        for _ in range(3):
            o = info.index(b"\0", o) + 1
        cyls, heads, sectors, size, hsize = struct.unpack(">HBHHB", info[o + 2 : o + 10])
        if (size, hsize) != (512, 16) or sectors not in BOOT_SECTORS:
            raise PosError(f"{path}: not a disk POS boots from")
        self.shugart = (heads, sectors) == (HEADS, SECTORS)
        raw = b[d[6] : d[6] + d[7]]
        self.rec = 6 + hsize + size
        self.data = bytearray(zlib.decompress(raw, -15))
        if len(self.data) != cyls * heads * sectors * self.rec:
            raise PosError(f"{path}: short data section")
        self.at = {}
        for k in range(len(self.data) // self.rec):
            c, h, s = struct.unpack_from(">HBH", self.data, k * self.rec)
            self.at[(c * heads + h) * sectors + s - BOOT_SECTORS[sectors]] = k * self.rec + 6

    def save(self, path):
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        z = c.compress(bytes(self.data)) + c.flush()
        self.dir[7] = len(z)
        b = self.head + struct.pack(">8I", *self.dir) + self.front + z
        with open(path, "wb") as f:
            f.write(b + struct.pack(">I", zlib.crc32(b)))

    # --- one block -----------------------------------------------------------
    def block(self, n):
        o = self.at[n] + 16
        return bytes(self.data[o : o + 512])

    def write(self, n, data, off=0):
        o = self.at[n] + 16 + off
        if off + len(data) > 512:
            raise PosError("write past the end of a block")
        self.data[o : o + len(data)] = data

    def header(self, n):
        """[serial, logblock, filler, next, prev] with addresses as lbns."""
        if not self.shugart:
            raise PosError("physical addresses are only known for the Shugart disk: read only")
        s, log, fill, nxt, prv = struct.unpack_from("<IhHII", self.data, self.at[n])
        return [unpda(s), log, fill, unpda(nxt), unpda(prv)]

    def set_header(self, n, serial, log, fill, nxt, prv):
        adr = [pda(x) if x else 0 for x in (serial, nxt, prv)]
        struct.pack_into("<IhHII", self.data, self.at[n], adr[0], log, fill, adr[1], adr[2])


class Volume:
    def __init__(self, path):
        self.im = Image(path)
        dib = self.im.block(0)
        self.parts = {}
        for i in range(64):
            pib = unlda(u32(dib, 244 + 4 * i))
            if pib:
                name = self.im.block(pib)[228:236].decode("latin1").strip().lower()
                self.parts[name] = pib

    # --- free list (AllocDisk.Pas) --------------------------------------------
    def alloc(self, pib):
        im, p = self.im, self.im.block(pib)
        head, free = unlda(u32(p, 0)), u32(p, 8)
        _, _, fill, nxt, _ = im.header(head)
        if not nxt or im.header(nxt)[4] != head:
            raise PosError("partition full, or its free list is inconsistent")
        nn = im.header(nxt)[3]
        im.set_header(nxt, 0, 0, nn, nn, 0)
        im.write(pib, struct.pack("<I", lda(nxt)))
        im.write(pib, struct.pack("<I", free - 1), 8)
        return head, fill

    def release(self, pib, blocks):
        im, p = self.im, self.im.block(pib)
        tail = unlda(u32(p, 4))
        for n in blocks:
            t = im.header(tail)
            im.set_header(tail, 0, 0, t[2], n, t[4])
            im.set_header(n, 0, 0, 0, 0, tail)
            tail = n
        im.write(pib, struct.pack("<I", lda(tail)), 4)
        im.write(pib, struct.pack("<I", u32(p, 8) + len(blocks)), 8)

    # --- files (FileAccess.Pas) -----------------------------------------------
    @staticmethod
    def index(log):
        """logical block -> (block that holds its address, slot)"""
        if log >= 0:
            if log < DIRECT:
                return -1, 104 + 4 * log
            return -4 - (log - DIRECT) // 128, 4 * ((log - DIRECT) % 128)
        if -36 < log <= -4:
            return -1, 360 + 4 * (-log - 4)
        raise PosError("file needs double indirect blocks — not supported")

    def lookup(self, fid, log):
        if log == -1:
            return fid
        holder, slot = self.index(log)
        b = self.lookup(fid, holder)
        return unlda(u32(self.im.block(b), slot)) if b else 0

    def new_file(self, pib, name, ftype):
        fid, fill = self.alloc(pib)
        im = self.im
        im.set_header(fid, fid, -1, fill, 0, 0)
        im.write(fid, bytes(512))
        nm = name.encode("ascii")
        fields = struct.pack("<HHIIIHHBB", 0, 0x9000, *[self.stamp(pib)] * 3, ftype, 0, 0, 0)
        im.write(fid, fields + bytes([len(nm)]) + nm)
        # SegKind permanent, one block in use, last positive and negative block = -1
        im.write(fid, struct.pack("<HHhIhI", 1, 1, -1, lda(fid), -1, lda(fid)), 496)
        return fid

    def stamp(self, pib):
        root = self.im.block(unlda(u32(self.im.block(pib), 12)))
        return u32(root, 4) or STAMP

    def add_block(self, pib, fid, log):
        """Allocate logical block `log` and link it into the chain and the index."""
        im = self.im
        holder, slot = self.index(log)
        h = self.lookup(fid, holder) or self.add_block(pib, fid, holder)
        n, fill = self.alloc(pib)
        im.write(n, bytes(512))
        near = fid
        if log >= 0:  # ascending through NextAdr
            last = unlda(u32(im.block(fid), 502))
            if im.header(last)[1] < log:
                near = last
            while im.header(near)[3] and im.header(im.header(near)[3])[1] < log:
                near = im.header(near)[3]
            after = im.header(near)[3]
            im.set_header(n, fid, log, fill, after, near)
        else:  # descending through PrevAdr
            while im.header(near)[4] and im.header(im.header(near)[4])[1] > log:
                near = im.header(near)[4]
            after = im.header(near)[4]
            im.set_header(n, fid, log, fill, near, after)
        a = im.header(near)
        a[3 if log >= 0 else 4] = n
        im.set_header(near, *a)
        if after:
            a = im.header(after)
            a[4 if log >= 0 else 3] = n
            im.set_header(after, *a)
        else:
            im.write(fid, struct.pack("<hI", log, lda(n)), 500 if log >= 0 else 506)
        im.write(h, struct.pack("<I", lda(n)), slot)
        im.write(fid, struct.pack("<H", u16(im.block(fid), 498) + 1), 498)
        return n

    def read(self, fid):
        fib = self.im.block(fid)
        size, bits = u16(fib, 0), u16(fib, 2) & 0x1FFF
        out = bytearray()
        for log in range(size):
            n = self.lookup(fid, log)
            out += self.im.block(n) if n else bytes(512)
        return bytes(out[: len(out) - (512 - bits // 8)])

    # --- directories (FileDir.Pas) ----------------------------------------------
    def find(self, dirid, name):
        """(fid, block, offset) of a name; fid 0 = absent and block/offset the slot,
        block None when the slot's directory block does not exist yet."""
        up = name.upper()
        log, slot = sum(map(ord, up)) % HASHFRAME, None
        while True:
            n = self.lookup(dirid, log)
            if not n:
                return (0, *(slot or (log, None, 0)))
            b, used = self.im.block(n), False
            for o in range(0, 512, 32):
                if b[o] & 1:
                    used = True
                    if b[o + 7 : o + 7 + b[o + 6]].decode("latin1").upper() == up:
                        return unlda(u32(b, o + 2)), log, n, o
                elif slot is None:
                    slot = (log, n, o)
            if not used:
                return (0, *slot)
            log += HASHFRAME

    def resolve(self, path):
        """'part>a>b' -> (pib, directory id, 'b', 'a>b')"""
        bits = path.split(">")
        if len(bits) < 2 or bits[0].lower() not in self.parts:
            raise PosError(f"{path}: want partition>…>file, partitions {sorted(self.parts)}")
        pib = self.parts[bits[0].lower()]
        d = unlda(u32(self.im.block(pib), 12))
        for part in bits[1:-1]:
            d = self.find(d, part + ".DR")[0]
            if not d:
                raise PosError(f"{path}: no directory {part}")
        if len(bits[-1]) > 25:
            raise PosError(f"{path}: name longer than 25 characters")
        return pib, d, bits[-1], ">".join(bits[1:])

    def enter(self, pib, dirid, name, fid):
        got, log, n, o = self.find(dirid, name)
        if got:
            raise PosError(f"{name} is already there")
        if n is None:
            n = self.add_block(pib, dirid, log)
        nm = name.encode("ascii")
        self.im.write(n, struct.pack("<HIB", 1, lda(fid), len(nm)) + nm.ljust(25, b"\0"), o)

    def mkdir(self, path):
        pib, d, name, full = self.resolve(path)
        if not self.find(d, name + ".DR")[0]:
            self.enter(pib, d, name + ".DR", self.new_file(pib, full + ".DR", DIRFILE))

    def rm(self, path):
        pib, d, name, _ = self.resolve(path)
        fid, _, n, o = self.find(d, name)
        if not fid:
            raise PosError(f"{path}: no such file")
        chain = [fid]
        for way in (3, 4):
            x = self.im.header(fid)[way]
            while x:
                chain.append(x)
                x = self.im.header(x)[way]
        self.im.write(n, b"\0", o)
        self.release(pib, chain)

    def put(self, path, data):
        pib, d, name, full = self.resolve(path)
        if self.find(d, name)[0]:
            self.rm(path)
        fid = self.new_file(pib, full, 0)
        blocks = (len(data) + 511) // 512
        for i in range(blocks):
            self.im.write(self.add_block(pib, fid, i), data[i * 512 : i * 512 + 512])
        bits = (len(data) - (blocks - 1) * 512) * 8 if blocks else 0
        self.im.write(fid, struct.pack("<HH", blocks, 0x8000 | bits))
        self.enter(pib, d, name, fid)

    def walk(self, dirid, prefix):
        last = struct.unpack_from("<h", self.im.block(dirid), 500)[0]
        for n in filter(None, (self.lookup(dirid, log) for log in range(last + 1))):
            b = self.im.block(n)
            for o in range(0, 512, 32):
                if b[o] & 1:
                    name = b[o + 7 : o + 7 + b[o + 6]].decode("latin1")
                    fid = unlda(u32(b, o + 2))
                    kind = u16(self.im.block(fid), 16)
                    yield prefix + name, fid, kind
                    if kind == DIRFILE and name.upper() != "ROOT.DR":
                        yield from self.walk(fid, prefix + name[:-3] + ">")

    def files(self):
        for name, pib in self.parts.items():
            yield from self.walk(unlda(u32(self.im.block(pib), 12)), name + ">")

    def check(self, names):
        """In these partitions, free lists and file chains are linked both ways and cover no block twice.

        Returns how far each partition's free count is off its free list. POS calls the
        count a hint, and g7.prqm ships with it 118 too high on `boot`. Its `paging` list is
        broken as shipped (POS swapped there and was switched off), hence `names`."""
        seen, drift = set(), {}
        for name in names:
            p = self.im.block(self.parts[name])
            n, prev, count = unlda(u32(p, 0)), 0, 0
            while n:
                h = self.im.header(n)
                if h[4] != prev or n in seen:
                    raise PosError(f"{name}: free list broken at block {n}")
                seen.add(n)
                prev, n, count = n, h[3], count + 1
            if prev != unlda(u32(p, 4)):
                raise PosError(f"{name}: free list does not end at its tail")
            drift[name] = u32(p, 8) - count
        for path, fid, _ in self.files():
            if path.split(">")[0] not in names:
                continue
            n, last, count = fid, -2, 0
            while n:
                h = self.im.header(n)
                if n in seen or h[0] != fid or h[1] <= last or self.lookup(fid, h[1]) != n:
                    raise PosError(f"{path}: block chain broken at {n}")
                seen.add(n)
                last, n, count = h[1], h[3], count + 1
        return drift


def free_blocks(v):
    return " ".join(f"{k}={u32(v.im.block(p), 8)}" for k, p in v.parts.items())


def apply(v, lines, base=""):
    for line in lines:
        w = line.split("#", 1)[0].split()
        if not w:
            continue
        if w[0] == "mkdir":
            v.mkdir(w[1])
        elif w[0] == "rm":
            v.rm(w[1])
        elif w[0] in ("put", "text"):
            with open(os.path.join(base, w[1]), "rb") as f:
                data = f.read()
            if w[0] == "text":
                data = data.replace(b"\r", b"").replace(b"\n", b"\r\n")
            v.put(w[2], data)
        else:
            raise PosError(f"unknown operation: {line.strip()}")


def main(argv):
    if len(argv) < 3 or argv[1] not in ("ls", "get", "getall", "apply"):
        print(__doc__, file=sys.stderr)
        return 2
    v = Volume(argv[2])
    if argv[1] == "ls":
        for path, fid, _ in v.files():
            if path.lower().startswith(argv[3].lower() if len(argv) > 3 else ""):
                print(f"{u16(v.im.block(fid), 0):6} {path}")
        print("free blocks:", free_blocks(v))
    elif argv[1] == "get":
        _, d, name, _ = v.resolve(argv[3])
        fid = v.find(d, name)[0]
        if not fid:
            raise PosError(f"{argv[3]}: no such file")
        with open(argv[4], "wb") as f:
            f.write(v.read(fid))
    elif argv[1] == "getall":
        want = argv[3].lower()
        for path, fid, kind in v.files():
            rest = path[len(want) :]
            if path.lower().startswith(want) and kind != DIRFILE and ">" not in rest:
                with open(os.path.join(argv[4], rest.replace("/", "_")), "wb") as f:
                    f.write(v.read(fid))
    else:
        ops = sys.stdin.read().splitlines()
        named = " ".join(ops).lower().split()
        touched = [p for p in v.parts if any(w.startswith(p + ">") for w in named)]
        before = v.check(touched)
        apply(v, ops)
        if v.check(touched) != before:
            raise PosError("free counts drifted from the free lists")
        v.im.save(argv[3])
        Volume(argv[3]).check(touched)
        print("free blocks:", free_blocks(v))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except PosError as e:
        print(f"posfs: {e}", file=sys.stderr)
        sys.exit(1)
