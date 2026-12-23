"""Circuit boards inside the BeBox: main board with its loose parts, and the I/O board. Places: bebox_layout.py.
Sources: bebox.sources.md, "Inside".
"""

import math

from machines import bebox_layout as lay
from machines import ibm5160_boards as xt

BOARD = ((lay.BX, lay.YA, lay.ZH), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # a to the front, h up, parts to the left
IO = (lay.IO_AT, ((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # u to the right, v up, parts to the front


class Kit(xt.Kit):
    def tape(self, name, pts, w, n=6):
        """Flat cable painted on both faces: pts = [(place, direction of its width)]; the red edge lies on that side."""
        path = xt.smooth([p for p, _ in pts], n)
        side = [s.normalized() * (w / 2) for s in xt.smooth([s for _, s in pts], n)]
        u0, v0, u1, v1 = self.rects[name][0]
        u = (u0 + u1) / 2
        for lift in (0.0, 0.8):
            rows = []
            for i, (p, s) in enumerate(zip(path, side, strict=True)):
                d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
                out = d.cross(s).normalized() * lift
                rows.append(self._add([p - s + out, p + s + out]))
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q if lift else q[::-1], uv if lift else uv[::-1])

    def skirt(self, w, d, sides="xy", n=None, z=1.9, out=1.5):
        """Rows of legs round a flat chip: slanting strips from the body down to the pads."""
        u0, v0, u1, v1 = self.rects["leads"][0]
        a, b = w / 2 - 0.1, d / 2 - 0.1
        for turn, half, off in (
            *(((0, a, b), (2, a, b)) if "x" in sides else ()),
            *(((1, b, a), (3, b, a)) if "y" in sides else ()),
        ):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
            m = min(60, n or round(2 * half / (0.5 if half > 13 else 1.0)))
            pts = [(-half, -off - out, 0.08), (half, -off - out, 0.08), (half, -off, z), (-half, -off, z)]
            self.quad([(x * c - y * s, x * s + y * c, q) for x, y, q in pts], (u0, v0, u0 + (u1 - u0) * m / 60, v1))

    def flat(self, a, h, w, d, top, height, sides="xy", n=None, body="chip"):
        """Flat chip with legs."""
        self.at(a, h, 0).box(w, d, height - 0.4, body, z=0.4, top=top, taper=0.25)
        self.skirt(w, d, sides, n, height * 0.55)


def slab(k, pts, name, box, edge="pcbg", th=1.6):
    """A board printed on both sides, parts side at z = 0; box = (x0, y0, x1, y1) of its picture."""
    x0, y0, x1, y1 = box
    for z, n in ((0.0, name), (-th, name + "_b")):
        k.at()
        i = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[n][0]
        uv = [
            (u0 + (u1 - u0) * (t if z == 0 else 1 - t), v0 + (v1 - v0) * (y - y0) / (y1 - y0))
            for x, y in pts
            for t in [(x - x0) / (x1 - x0)]
        ]
        idx = list(range(i, i + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n = k._add([(*p, -th), (*q, -th), (*q, 0), (*p, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def bead(k, u, v, wa, wh, kind):
    k.at(u, v, 0, 0 if wa > wh else 90).box(
        max(wa, wh), min(wa, wh), 1.0 if kind != "tan" else 1.6, "solder", z=0.05, top="s:" + kind
    )


def main_board(m, arts):
    k = Kit(arts, *BOARD)
    slab(k, lay.OUTLINE, "main", (lay.A0, lay.H0, lay.A1, lay.H1))
    for a, h in lay.CPUS:
        k.flat(a, h, 32, 32, "cputop", 3.8, n=60)
    tops = {"pciset": "pciset", "qfp100": "qfp100", "uart": "uart"}
    for n, (a, h, w, d, nx, _ny, z) in lay.QFP.items():
        k.flat(a, h, w, d, tops.get(n, "plcc"), z, n=None if nx > 40 else nx)
    k.flat(*lay.SCSI_CTRL, 14, 20, "scsictrl", 2.8)
    for n, (a, h, w, d, *_) in lay.SOCKETS.items():
        k.at(a, h, 0).box(w, d, 7.6 if n != "flash" else 6.4, "plccsock", z=0.2, top=n)
    a, h, w, d = lay.BRIDGE
    k.at(a, h, 0).box(w - 1, d - 1, 0.9, "solder", z=0)
    k.box(w, d, 1.8, "ceramic", z=0.9, top="bridge")
    k.box(8.4, 8.4, 0.7, "blue", z=2.7)
    k.at(*lay.DIP, 0, 90).dip(18, 7.62)
    k.at(lay.DIP[0] + 8.6, lay.DIP[1], 4.25).tube([(2.6, 0), (2.6, 0.06)], "worange", "z", 14)
    for a, h, w, d, n, up in lay.SOIC:
        k.flat(a, h, w, d, "soic" if w > d else "plcc", 1.9, "x" if up else "y", n)
    for a, h in lay.CANS:
        k.at(a, h, 0).box(6.4, 6.4, 1.0, "black", z=0.1)
        k.tube([(2.9, 1.1), (2.9, 6.0), (2.5, 6.4)], "captop", "z", 12)
        k.box(4.4, 1.7, 0.05, "black", y=1.4, z=6.4)
    for a, h in lay.FUSES:
        k.at(a, h, 0).box(10.0, 23.6, 5.0, "holder", z=0.2)
        for s in (-1, 1):
            k.at(a, h + s * 7.6, 7.2).tube([(2.9, -2.6), (2.9, 2.6)], "pin", "y", 12)
            k.at(a, h + s * 7.6, 5.2).box(7.4, 4.6, 3.0, "plate")
        k.at(a, h, 7.2).tube([(2.5, -5.2), (2.5, 5.2)], "glass", "y", 12)
    a, h = lay.CRYSTAL
    k.at(a, h, 0).box(11, 4.4, 3.4, "crystal", z=0.3, taper=0.5)
    a, h = lay.PGA
    pins = 45.0
    x0, y0, x1, y1 = k.rects["pga"][0]
    for cx, cy, w, d in ((0, 18.4, pins, 8.2), (0, -18.4, pins, 8.2), (-18.4, 0, 8.2, 28.6), (18.4, 0, 8.2, 28.6)):
        k.at(a, h, 0).box(w, d, 4.4, "isa", x=cx, y=cy, z=0.4)
        r = [(cx - w / 2) / pins + 0.5, (cy - d / 2) / pins + 0.5, (cx + w / 2) / pins + 0.5, (cy + d / 2) / pins + 0.5]
        q = [
            (cx - w / 2, cy - d / 2, 4.84),
            (cx + w / 2, cy - d / 2, 4.84),
            (cx + w / 2, cy + d / 2, 4.84),
            (cx - w / 2, cy + d / 2, 4.84),
        ]
        k.quad(q, (x0 + (x1 - x0) * r[0], y0 + (y1 - y0) * r[1], x0 + (x1 - x0) * r[2], y0 + (y1 - y0) * r[3]))
    for a, h in lay.ISA:
        k.at(a, h, 0).box(137, 9.0, 14.2, "isa", z=0.4, top="isa")
    for a, h in lay.PCI:
        k.at(a, h, 0).box(84.8, 9.0, 13.6, "pci", z=0.4, top="pci")
    for a, h in lay.SIMM:
        k.at(a, h, 0).box(116, 8.0, 8.0, "simmsock", z=0.3, top="simmsocket")
        for s in (-1, 1):  # end towers with their steel latches
            k.box(4.2, 7.0, 10.0, "simmsock", x=s * 55.6, z=8.3, taper=0.4)
            k.box(5.2, 1.0, 8.4, "pin", x=s * 54.6, y=2.6, z=8.5)
    a, h = lay.POWER
    k.at(a, h, 0).box(9.6, 49, 3.4, "nylon", z=0.2)
    k.box(1.6, 48, 10.0, "nylon", x=-4.0, z=3.6)
    for i in range(12):
        k.at(a, h + (i - 5.5) * 3.96, 0).box(1.1, 1.1, 12.6, "pin")
    for a, h, pins in lay.HEADERS.values():
        k.at(a, h, 0).box(8.9, pins * 1.27 + 7.6, 9.0, "chip", z=0.2, top=f"header{pins}")
    for a, h in lay.DIODES:
        k.at(a, h, 0, 90).axial(5.0, 1.35, 11.4, "black", z=1.8)
        k.at(a, h + 1.6, 1.8).tube([(1.42, 0), (1.42, 0.6)], "white", "y", 8)
    a, h = lay.SPREADER
    k.at(a, h, 0).box(15.4, 12.0, 0.4, "solder", z=0.05)
    k.at(a, h, 0.5).tube([(2.2, 0), (2.2, 0.05)], "blackhole", "z", 14)
    a, h = lay.REGULATOR
    k.at(a, h, 0).box(15.0, 10.6, 0.5, "solder", z=0.05)
    k.box(10.2, 9.4, 4.4, "transistor", z=0.5, y=-7.5, taper=0.3)
    k.box(10.2, 6.6, 1.3, "plate", z=0.55, y=0.4)
    for i in range(3):
        k.box(1.2, 5, 0.8, "pin", x=(i - 1) * 2.54, y=-14.4, z=0.3)
    k.at(a, h + 0.8, 1.8).screw(3.0)
    for a, h in lay.RECTIFIERS:
        k.at(a, h, 0).box(4.0, 4.6, 2.3, "black", z=0.2, taper=0.3)
        for s in (-1, 1):
            k.box(2.0, 1.6, 1.0, "solder", y=s * 3.0, z=0.05)
    a, h = lay.SPEAKER
    k.at(a, h, 0).box(9.0, 5.4, 2.6, "black", z=0.1)
    for s in (-1, 1):
        k.box(6.0, 0.64, 0.64, "gold", x=5.5, y=s * 1.27, z=1.3)
    a, h, ln = lay.RISER
    k.at(a, h, 0).box(8.4, ln, 9.6, "riser", z=0.2)
    k.box(1.8, ln - 6, 0.06, "blackhole", z=9.8)
    for kind, wa, wh, places in lay.SMALL:
        for a, h in places:
            bead(k, a, h, wa, wh, kind)
    for a, h in lay.HOLES[:3]:
        k.at(a, h, 0.05).screw(3.0, h=2.0)
    # sockets of the rear strip stand on the board's edge: SCSI-2, parallel, keyboard, mouse of the I/O side
    for z, ln, x0, x1 in ((318.6, 46, 73.4, 84.8), (260.0, 52, 69.6, 84.8), (218.0, 17, 66.4, 84.8)):
        k.at(-33.5, z - lay.ZH, 0).box(
            21.0, ln, x1 - x0, "conngrey" if ln > 20 else "black", z=lay.BX - x1 - 0.1 + 1.4, floor=True
        )
    return k.make("bits_main", m["inside"])


def heat_sink(m, arts, i):
    """Black pin heat sink glued to the processor: a plate cut both ways into 6 by 7 fins."""
    k = Kit(arts, *BOARD)
    a, h = lay.CPUS[i]
    k.at(a, h, 3.86).box(33, 33, 2.4, "sink", floor=True)
    for x in range(6):
        for y in range(7):
            k.at(a + (x - 2.5) * 5.7, h + (y - 3) * 4.95, 6.2).box(4.0, 2.5, 8.6, "sink", taper=0.15)
    return k.make("bits_sink", m["inside"])


def memory(m, arts, i):
    """72-pin module standing in its socket, chips on both faces."""
    k = Kit(arts, *BOARD)
    a, h = lay.SIMM[i]
    k.at(a, h, 5.0, rx=90)  # now x along the module, y away from the board
    for s in (0, 1):
        z = 0.64 if s else -0.64
        q = [(-54, 0, z), (54, 0, z), (54, 25.4, z), (-54, 25.4, z)]
        k.quad(q if s else [q[1], q[0], q[3], q[2]], "simm")
    for p, q in (((-54, 0), (54, 0)), ((54, 0), (54, 25.4)), ((54, 25.4), (-54, 25.4)), ((-54, 25.4), (-54, 0))):
        n = k._add([(*p, -0.64), (*q, -0.64), (*q, 0.64), (*p, 0.64)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbg")
    keep = k.m.copy()
    for c in range(8):  # two groups of four, as on the modules in the photo
        x = -44.5 + 12.2 * c + (3.6 if c > 3 else 0)
        k.m = keep
        k.box(8.9, 17.2, 1.9, "chip", x=x, y=14.2, z=0.7, taper=0.2)
        k.m = keep @ xt.Matrix.Rotation(math.pi, 4, "Y")
        k.box(8.9, 17.2, 1.9, "chip", x=x, y=14.2, z=0.7, taper=0.2)
    return k.make("bits_ram", m["inside"])


def video_card(m, arts):
    """PCI display card, parts downwards. The print side is seen in VP; the parts side is in no photo (ESTIMATE)."""
    w, h = lay.CARD
    a = lay.YA - 444.4 + 1.8  # rear edge, just inside the bracket
    k = Kit(arts, (lay.BX - 5.0, lay.YA - a, lay.ZH + lay.PCI[1][1] + 0.8), ((0, -1, 0), (-1, 0, 0), (0, 0, -1)))
    slab(k, [(0, 12), (42.5, 12), (42.5, 0), (125.5, 0), (125.5, 12), (w, 12), (w, h), (0, h)], "video", (0, 0, w, h))
    for x, y, bx, by, top in lay.CARD_FLAT:
        k.flat(x, y, bx, by, top, 3.0, "xy" if bx > 20 else "y")
    for x, y in lay.CARD_CANS:
        k.at(x, y).can(5, 6)
    k.at(6.4, lay.BX - 5.0 - 50.7).box(12, 31, 12.4, "blue", floor=True)  # body of the display socket
    return k.make("bits_video", m["inside"])


def battery(m, arts):
    """Lithium cell; its black holder and clip come with it."""
    k = Kit(arts, *BOARD)
    a, h = lay.BATTERY
    k.at(a, h, 0.1).tube([(11.8, 0), (11.8, 4.4), (10.6, 4.5)], "black", "z", 32)
    k.box(9.0, 7.0, 4.4, "black", y=11.5)
    k.tube([(10.0, 4.5), (10.0, 5.4), (9.6, 5.7)], "plate", "z", 32)
    k.box(3.0, 21, 0.5, "pin", y=3.2, z=5.8)
    return k.make("bits_battery", m["inside"])


def io_board(m, arts):
    k = Kit(arts, *IO)
    w, h = lay.IO
    slab(k, [(0, 0), (w, 0), (w, h), (0, h)], "io", (0, 0, w, h))
    for u, v, bw, bh, n, _ in lay.IO_SOIC:
        k.flat(u, v, bw, bh, "soic", 1.9, "x", n)
    for kind, (u0, v0), (du, dv), n, wa, wh in lay.IO_ROWS:
        for i in range(n):
            bead(k, u0 + du * i, v0 + dv * i, wa, wh, kind)
    for u, v in lay.IO_SCREWS:
        k.at(u, v, 0.05).screw(3.2, h=2.0)
    for x, z, n in lay.IO_JOINTS:  # rounded solder of the lugs
        s = {9: 12.5, 15: 16.6, 37: 31.7}[n]
        for d in (-s, s):
            k.at(x - lay.IO_AT[0] + d, z - lay.IO_AT[2], 0).tube([(2.2, 0), (1.7, 0.9), (0.7, 1.4)], "solder", "z", 10)
    for u, v in lay.IO_LUGS:
        k.at(u, v, 0).tube([(2.3, 0), (1.8, 0.9), (0.7, 1.4)], "solder", "z", 10)
    u, v = lay.IO_PLUG
    k.at(u, v, 0).box(6.0, 13.6, 8.0, "white", z=0.1)
    k.at(w - 3.4, lay.RISER[1] + lay.ZH - lay.IO_AT[2], -1.6, rx=180).box(
        8, 72, 8, "riser"
    )  # contacts for the main board's connector

    # bodies of the connectors behind the board, up to the rear panel
    def back(x, z, bw, bh, col):
        k.at(x - lay.IO_AT[0], z - lay.IO_AT[2], -1.6 - 11.6).box(bw, bh, 11.6, col, floor=True)

    for x, z, n in lay.IO_JOINTS:
        back(x, z, {9: 31, 15: 39, 37: 69}[n], 12.4, "conngrey")
    for i in range(3):
        back(50.8 - 15.15 * i, 245.7, 13.8, 13, "black")
    back(50.8, 225.7, 13.8, 13, "black")
    for z in (286.5, 262.0, 237.4, 212.8):
        back(-39.1, z, 20, 18.6, "black")
    for x in (-65.5, -88.3):
        back(x, 272.9, 10, 24, "black")
        back(x, 294.3, 10, 10, "black")
    return k.make("bits_io", m["inside"])
