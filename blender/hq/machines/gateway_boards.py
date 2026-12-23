"""Circuit boards of the Gateway 2000 P5-133: main board with processor, cooler and memory, and the graphics card.
Places come from gateway_layout.py, sources from gateway.sources.md, "Inside". Tower frame of gateway_case.py.
"""

import math

import geo

from machines import gateway_layout as lay
from machines import ibm5160_boards

MAIN = ((63.8, 403.0, 17.3), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # a to the front, h up, parts towards the open side
CARD = ((63.8, 403.0, 117.8), ((0, -1, 0), (-1, 0, 0), (0, 0, -1)))  # a to the front, u away from the board, parts down


class Kit(ibm5160_boards.Kit):
    """The board kit with this machine's atlas, and the few shapes it lacks."""

    def __init__(self, arts, frame=((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))):
        super().__init__({"xt": arts["gwin"]}, *frame)

    def pack(self, w, t, z, nx, ny, name, turn):
        """Flat pack on gull-wing legs, round the present place."""
        base = self.m.copy()
        self.box(w, t, 3.0, "chip", z=0.4, taper=0.35)
        for dx, dy, deg, ln, n in (
            (0, -t / 2, 0, w, nx),
            (0, t / 2, 180, w, nx),
            (-w / 2, 0, -90, t, ny),
            (w / 2, 0, 90, t, ny),
        ):
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            q = [
                (-ln / 2 + 0.6, -2.0, 0.08),
                (ln / 2 - 0.6, -2.0, 0.08),
                (ln / 2 - 0.6, 0.2, 1.9),
                (-ln / 2 + 0.6, 0.2, 1.9),
            ]
            self.quad([(dx + c * x - s * y, dy + s * x + c * y, zz) for x, y, zz in q], f"legs{n}")
        c, s = round(math.cos(math.radians(turn))), round(math.sin(math.radians(turn)))
        a, b = (t / 2 - 0.4, w / 2 - 0.4) if turn % 180 else (w / 2 - 0.4, t / 2 - 0.4)
        self.quad([(c * x - s * y, s * x + c * y, 3.43) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))], name)
        self.m = base

    def small(self, ln, wide, n, name):
        """Small outline chip, its rows below and above."""
        self.box(ln, wide - 0.6, 2.0, "chip", z=0.2)
        self.label(name, ln, wide - 0.6, z=2.22)
        for s in (1, -1):
            x, y = ln / 2 - 0.4, wide / 2 - 0.4
            self.quad(
                [
                    (-s * x, -s * (y + 1.4), 0.06),
                    (s * x, -s * (y + 1.4), 0.06),
                    (s * x, -s * y, 1.2),
                    (-s * x, -s * y, 1.2),
                ],
                f"legs{n}",
            )

    def coin(self, r, z, name, n=20):
        """Round print: the disc inside a square picture."""
        u0, v0, u1, v1 = self.rects[name][0]
        ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        k = self._add([(r * x, r * y, z) for x, y in ring])
        self.poly(
            [k + i for i in range(n)], [(u0 + (u1 - u0) * (x + 1) / 2, v0 + (v1 - v0) * (y + 1) / 2) for x, y in ring]
        )

    def twist(self, pts, sides, w, name, n=5):
        """Ribbon cable whose width turns from one side vector to the next."""
        path, turn = ibm5160_boards.smooth(pts, n), ibm5160_boards.smooth(sides, n)
        u0, v0, u1, v1 = self.rects[name][0]
        u = (u0 + u1) / 2
        for lift in (0.0, 0.9):
            rows = []
            for i, p in enumerate(path):
                half = turn[i].normalized() * (w / 2)
                d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
                rows.append(
                    self._add(
                        [p - half + d.cross(half).normalized() * lift, p + half + d.cross(half).normalized() * lift]
                    )
                )
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q if lift else q[::-1], uv if lift else uv[::-1])

    def fan(self, w, deep, r, hub, blades, face, z=0.0, col="fan"):
        """Square fan lying on z, its label at the lower end when `face` is -1."""
        n = 32
        sq = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            k = (w / 2) / max(abs(math.cos(a)), abs(math.sin(a)))
            sq.append((k * math.cos(a), k * math.sin(a)))
        ring = [
            (r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)
        ]
        lo, hi = ([self._add([(x, y, zz) for x, y in q]) for q in (sq, ring)] for zz in (z, z + deep))
        for i in range(n):
            j = (i + 1) % n
            self.poly([hi[0] + i, hi[0] + j, hi[1] + j, hi[1] + i], col)
            self.poly([lo[0] + j, lo[0] + i, lo[1] + i, lo[1] + j], col)
            self.poly([lo[0] + i, lo[0] + j, hi[0] + j, hi[0] + i], col)
            self.poly([lo[1] + j, lo[1] + i, hi[1] + i, hi[1] + j], "blade")
        self.tube([(hub, z + 1.2), (hub, z + deep - 1.2)], "blade", "z", 20)
        for i in range(blades):
            rows = []
            for f in (0.0, 0.5, 1.0):
                q = hub * 0.98 + (r - 1.0 - hub) * f
                a, half = 2 * math.pi * i / blades + 0.35 * f, math.pi / blades * 0.86
                rows.append(
                    [
                        (q * math.cos(a - half), q * math.sin(a - half), z + deep * 0.8),
                        (q * math.cos(a + half), q * math.sin(a + half), z + deep * 0.22),
                    ]
                )
            k = self._add([p for row in rows for p in row])
            for f in (0, 2):
                idx = [k + f, k + f + 1, k + f + 3, k + f + 2]
                self.poly(idx, "blade")
                self.poly(idx[::-1], "blade")
        for x in (-1, 1):
            for y in (-1, 1):
                for zz in (z - 0.6, z + deep):
                    self.box(3.2, 3.2, 0.6, "pin", x * (w / 2 - 4.4), y * (w / 2 - 4.4), zz, floor=True)


def sheet(k, name, pts, box, edge="edge"):
    """Printed board through the outline `pts`, 1.6 mm thick, upper face at z = 0; `box` is what the picture covers."""
    a0, h0, a1, h1 = box
    for z, pic in ((0.0, name), (-1.6, name + "_b")):
        k.at()
        u0, v0, u1, v1 = k.rects[pic][0]
        n = k._add([(x, y, z) for x, y in pts])
        uv = [
            (u0 + (u1 - u0) * ((x - a0) if z == 0 else (a1 - x)) / (a1 - a0), v0 + (v1 - v0) * (y - h0) / (h1 - h0))
            for x, y in pts
        ]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for (x, y), (p, q) in zip(pts, [*pts[1:], pts[0]], strict=True):
        n = k._add([(x, y, -1.6), (p, q, -1.6), (p, q, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def pins(k, places, h, z=0.0, col="gilt"):
    for a, y in places:
        k.at(a, y, z).box(0.64, 0.64, h, col)


def ports(k):
    """Bodies of the connectors at the rear, two storeys high."""
    for h, ln, top in ((285.0, 33, 27.5), (223.1, 54, 31.0)):
        k.at(6.2, h, 0).box(19, ln, top, "wblack", z=0.3)
        k.at(-2.2, h, 0).box(2.4, ln + 5, top - 1.5, "plate", z=1)
        for i in range(int(ln / 3.4)):  # comb of the insulator over the bent pins
            k.at(14.6, h + (i - (int(ln / 3.4) - 1) / 2) * 3.3, 0).box(4.6, 1.9, top - 3.5, "chip", z=0.4)
        for s in (-1, 1):
            k.at(4, h + s * (ln / 2 + 1.8), 0).box(13, 3.4, 6, "plate", z=0.2)
    k.at(3.4, 260.1, 0).box(21, 14.6, 28.5, "steel", z=0.3)
    k.at(14.2, 260.1, 3).box(0.8, 9, 19, "shadow", z=0)


def sockets(k):
    for h in lay.PCI_H:
        k.at(lay.PCI_A, h, 0).box(lay.PCI_L, 9.0, 11.6, "pci", z=0.2, top="pci")
    for h in lay.ISA_H:
        k.at(lay.ISA_A, h, 0).box(lay.ISA_L, 9.0, 15.0, "wblack", z=0.2, top="isa")
    a, h, ln = lay.COAST
    k.at(a, h, 0).box(ln, 9.2, 15.2, "coast", z=0.2, top="coasttop")
    for s in (-1, 1):
        k.at(a + s * (ln / 2 - 1.5), h, 0).box(3, 9.2, 19.5, "coast", z=0.2)
    for a in lay.SIMM_A:
        k.at(a, lay.SIMM_H, 0, 90).box(lay.SIMM_L, 7.6, 6.6, "simm", z=0.2, top="simmtop")
        for s in (-1, 1):  # end posts with their spring latches
            k.box(5.2, 7.6, 15.0, "simm", x=s * (lay.SIMM_L / 2 - 1.4), z=0.2)
            k.box(1.0, 4.4, 14.0, "steel", x=s * (lay.SIMM_L / 2 + 1.6), z=3.0)
    a, h, w, t = lay.SOCKET
    k.at(a, h, 0).box(w, t, 5.2, "zif", z=0.3)
    k.at(a + 5, h, 0).box(49.5, 49.5, 2.2, "zif2", z=5.4)
    k.at(a - w / 2 + 3.5, h, 0).box(7, t, 6.6, "zif", z=0.3)
    k.at(a - w / 2 - 1.6, h + 4, 0).box(1.6, t - 4, 1.6, "steel", z=4.6)
    k.at(a - w / 2 - 1.6, h - 22, 0).box(2.2, 10, 3.2, "zif", z=4.0)


def headers(k):
    for a, h, name in lay.IDE:
        k.at(a, h, 0).box(9.2, 58, 9.0, "wblack", z=0.2, top=name)
    a, h = lay.FLOPPY
    k.at(a, h, 0).box(9.2, 50.4, 9.0, "simm", z=0.2, top="floppytop")
    a, h, ln = lay.FRONT
    k.at(a - 1.4, h, 0).box(2.6, ln, 2.6, "wblack", z=0.1)
    pins(k, lay.grid(a - 1.4, h, 1, 26, 2.54, 2.54), 8.6, 0.1)
    a, h = lay.POWER
    k.at(a, h, 0).box(44, 11.6, 9.4, "nylon", z=0.2, top="powertop")
    for a, h in lay.JUMPERS:
        k.at(a, h, 0).box(5.1, 7.6, 2.5, "wblack", z=0.1)
        pins(k, lay.grid(a, h, 2, 3, 2.54, 2.54), 8.4, 0.1)
        for i in (-1, 1):
            k.at(a + i * 1.27, h - i * 1.27, 0).box(2.3, 4.9, 6.2, "wblack", z=2.8)
    pins(k, lay.grid(235, 7.5, 2, 3, 2.54, 2.54), 8.4, 0.1)


def discretes(k):
    for a, h, w, t, turn in lay.TANT:
        k.at(a, h, 0, turn).box(w, t, 3.2, "tant", z=0.2, taper=0.2)
    for a, h in lay.SMD_CANS:
        k.at(a, h, 0).box(6.6, 6.6, 1.2, "wblack", z=0.1)
        k.tube([(2.9, 1.2), (3.1, 5.4), (2.7, 5.8)], "crystal", "z", 12)
        k.label("cantop", 3.6, 3.6, z=5.83)
    for a, h in lay.BIG_CANS:
        k.at(a, h, 0).tube(
            [(6.1, 0.4), (6.4, 1.2), (6.0, 2.2), (6.4, 3.0), (6.4, 20.0), (5.6, 20.6)], "maroon", "z", 16
        )
        k.coin(5.5, 20.65, "bigcan", 16)
    for a, h in lay.FERRITES:
        k.at(a, h, 0).box(6.2, 2.6, 2.8, "ferrite", z=0.1)
    k.at(205.2, 267, 0).box(13.4, 13.4, 9.6, "ferrite", z=0.4, taper=0.5)
    k.box(12.4, 11.6, 0.2, "chip", z=10.0, top="coil")
    k.at(203, 253, 0).box(8.4, 8.4, 5.2, "ferrite", z=0.3, taper=0.5)
    k.at(217, 268, 0, 90).axial(7.6, 2.4, 12, "wblack", n=8)
    k.at(219, 253, 0).box(4.4, 10.2, 15.0, "transistor", z=2.0)  # upright transistor of the 3.3 volt regulator
    k.at(221.6, 253, 0).box(1.2, 10.2, 21.0, "steel", z=2.0)
    a, h, w, t = lay.FLASH
    k.at(a, h, 0).box(w + 1.6, t + 1.6, 1.4, "pin", z=0.2, taper=0.5)
    k.box(w, t, 2.6, "flash", z=0.5, top="flash")
    a, h = lay.BATTERY
    k.at(a, h, 0).tube([(12.0, 0.2), (12.0, 3.4), (11.2, 3.5)], "wblack", "z", 20)
    for s in (-1, 1):
        k.box(4.0, 6.4, 6.6, "steel", x=s * 12.4, z=0.2)
    k.at(195, 158, 0).box(4.6, 11.4, 3.6, "crystal", z=0.4, taper=0.6)
    k.at(227.4, 38, 0).box(2.9, 7.0, 2.7, "crystal", z=0.4, taper=0.5)
    for a, h in lay.HOLES:
        k.at(a, h, 0).tube([(4.6, 0.05), (4.6, 0.7), (3.7, 0.8), (3.3, 2.4), (2.4, 2.9)], "brassy", "z", 14)
        for q in (0.7, 4.2):
            k.box(q, 4.9 - q, 0.05, "shadow", z=2.92)


def board(m, arts):
    k = Kit(arts, MAIN)
    sheet(k, "main", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    for a, h, w, t, nx, ny, name, turn, _ in lay.QFP:
        k.at(a, h, 0).pack(w, t, 0, nx, ny, "q:" + name, turn)
    for a, h, ln, wide, n, _p, turn, label, _ in lay.SOIC:
        k.at(a, h, 0, turn).small(ln, wide, n, f"s:{label}:{ln}")
    ports(k)
    sockets(k)
    headers(k)
    discretes(k)
    return k.make("bits_board", m["inside"])


def battery(m, arts):
    k = Kit(arts, MAIN)
    k.at(*lay.BATTERY, 0).tube([(9.4, 3.5), (10.0, 3.8), (10.0, 6.0), (9.7, 6.3)], "steel", "z", 24)
    k.coin(9.6, 6.33, "cell", 24)
    return k.make("bits_cell", m["inside"])


def processor(m, arts):
    """Pentium in its ceramic case with a metal lid; no photo shows it without the cooler: plain, an ESTIMATE."""
    k = Kit(arts, MAIN)
    k.at(*lay.CPU, 7.7).box(49.4, 49.4, 2.8, "maroon", taper=0.3, floor=True)
    for a, h in lay.grid(*lay.CPU, 19, 19, 2.54, 2.54):
        i, j = round(abs(a - lay.CPU[0]) / 2.54), round(abs(h - lay.CPU[1]) / 2.54)
        if max(i, j) > 5:
            k.at(a, h, 5.4).box(0.5, 0.5, 2.4, "gilt", floor=True)
    return k.make("bits_cpu", m["inside"])


def cooler(m, arts):
    k = Kit(arts, MAIN)
    a, h = lay.CPU
    k.at(a, h, 10.6).box(50, 50, 3.0, "sink", floor=True)
    for i in range(12):
        k.box(50, 1.5, 9.4, "sink", y=(i - 5.5) * 4.4, z=3.0)
    k.at(a, h, 23.2).fan(50, 10.5, 23.4, 11.6, 7, 1)
    k.coin(11.4, 10.6, "coolhub")
    k.at(a - 30.5, h, 6.2).box(1.0, 9, 9, "steel")  # spring clip over the lug of the socket
    k.at(a - 27.5, h, 14.4).box(6.5, 7, 0.8, "steel", floor=True)
    for s, c in ((-1, "wred"), (1, "wblack")):
        k.at().lead(
            [
                (a + 6 + s, h + 23, 31),
                (a + 9 + s, h + 6, 38),
                (a + 20, h - 16 + s, 40),
                (a + 42, h - 18 + s, 44),
                (a + 60, h - 2 + s, 52),
                (a + 68, h + 10 + s, 54),
            ],
            0.8,
            c,
            5,
            5,
        )
    k.at(a + 73, h + 14, 48).box(12, 21, 9, "nylon", floor=True)
    for i in range(4):
        k.box(0.1, 3.2, 3.2, "shadow", 6.05, (i - 1.5) * 5.08, 2.8, floor=True)
    return k.make("bits_cooler", m["inside"])


def memory(m, arts, i):
    """One 72-pin module, chips on both sides."""
    k = Kit(arts, MAIN)
    a = lay.SIMM_A[i]
    k.at(a, lay.SIMM_H, 3.4, 90, 0, 90)
    base = k.m.copy()
    for s in (1, -1):
        k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
        k.label("simm", 108, 25.4, y=12.7, z=0.65)
        for j in range(8):
            x = -54 + 8.4 + 11.9 * j + (5.6 if j > 3 else 0)
            k.box(7.5, 17.1, 2.9, "chip", x, 14.2, 0.7, taper=0.2)
            u0, v0, u1, v1 = k.rects["soj"][0]
            n = k._add([(x + 3.5, 6.0, 3.62), (x + 3.5, 22.4, 3.62), (x - 3.5, 22.4, 3.62), (x - 3.5, 6.0, 3.62)])
            k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    k.m = base
    k.box(108, 25.4, 1.28, "edge", 0, 12.7, -0.64)
    return k.make(f"bits_ram{i}", m["inside"])


def graphics(m, arts):
    """ATI 3D Rage II+ card; its bracket and sockets come from the closed model."""
    k = Kit(arts, CARD)
    a0, u0, a1, u1 = lay.CARD
    (b0, b1), (c0, c1), low = lay.CARD_EDGE
    pts = [
        (a0, u0),
        (b0, u0),
        (b0, low + 0.8),
        (b0 + 0.8, low),
        (b1, low),
        (b1, u0 - 1),
        (c0, u0 - 1),
        (c0, low),
        (c1 - 0.8, low),
        (c1, low + 0.8),
        (c1, u0),
        (a1, u0),
        (a1, u1),
        (a0, u1),
    ]
    sheet(k, "card", pts, (a0, low, a1, u1), "edge")
    for a, u, w, t, nx, ny, name, turn, _ in lay.CARD_QFP:
        k.at(a, u, 0).pack(w, t, 0, nx, ny, "q:" + name, turn)
    for a, u, ln, wide, n, _p, turn, label, _ in lay.CARD_SOIC:
        k.at(a, u, 0, turn).small(ln, wide, n, f"s:{label}:{ln}")
    k.at(*lay.CARD_BIOS, 0).box(42, 17.5, 3.8, "socket", z=0.2)
    k.box(36.6, 13.6, 3.6, "chip", z=4.4, top="bios")
    for s in (-1, 1):
        for i in range(16):
            k.box(0.9, 0.9, 3.4, "pin", (i - 7.5) * 2.4, s * 7.3, 3.4)
    for a, u in lay.CARD_CANS:
        k.at(a, u, 0).box(5.4, 5.4, 1.0, "wblack", z=0.1)
        k.tube([(2.4, 1.0), (2.6, 5.0), (2.2, 5.4)], "crystal", "z", 12)
        k.label("cantop", 3.0, 3.0, z=5.43)
    a, u, n = lay.CARD_HEADER
    k.at(a, u + 2.4, 0).box(n * 2.54 + 1, 5.0, 6.0, "wblack", z=0.2)
    for i in range(n):
        for z in (1.8, 4.4):
            k.at(a + (i - (n - 1) / 2) * 2.54, u - 3.4, z).box(0.64, 7.0, 0.64, "gilt", floor=True)
    k.at(13.0, 82, 0).box(13, 20.6, 5.6, "osc", z=0.4, taper=0.5, top="osctop")
    k.at(64.5, 69, 0).box(10.4, 4.4, 3.6, "crystal", z=0.3, taper=0.6)
    k.at(147, 102.4, 0).box(2.5, 7.6, 8.0, "wblack", z=0.2)
    # rear ends of the sockets: picture, S-video and phono
    k.at(4.5, 32.1, 0).box(16.6, 31, 11.4, "wblack", z=0.2)
    k.at(3.6, 59.5, 0).box(15.0, 14.0, 13.0, "steel", z=0.2)
    k.at(2.8, 84.4, 0).box(13.0, 11.0, 11.4, "steel", z=0.2)
    return k.make("bits_card", m["inside"])
