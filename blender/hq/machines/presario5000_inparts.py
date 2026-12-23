"""Parts inside the Presario 5000 tower: system board with cooler, processor and memory, graphics card, power supply,
drives and cables. Own frame of the case as in presario5000_case.py. Sources: presario5000.sources.md, "Inside".
"""

import math

import geo

from machines import presario5000_layout as lay
from machines.ibm5160_boards import Kit as BoardKit
from machines.ibm5160_boards import smooth

BX, BY, BZ = 69.0, -16.0, 21.5  # component face, rear edge and lower edge of the system board
BOARD = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # a to the front, b up, parts towards the open side
CARD = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # a to the front, h out of the slot, parts downwards
CARD_Z = BZ + lay.PCI[0]


class Kit(BoardKit):
    def __init__(self, arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        super().__init__({"xt": arts["pin"]}, origin, axes)

    def slab(self, x0, x1, y0, y1, z0, z1, col):
        """Closed box between limits."""
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)
        return self

    def print(self, name, at, right, up, w, h):
        """Printed rectangle round `at`; it is seen from the side where `right` points right and `up` up."""
        c, r, u = (geo.Vector(q) for q in (at, right, up))
        self.quad(
            [
                c - r * w / 2 - u * h / 2,
                c + r * w / 2 - u * h / 2,
                c + r * w / 2 + u * h / 2,
                c - r * w / 2 + u * h / 2,
            ],
            name,
        )

    def flat(self, pts, sides, w, n=6):
        """Flat cable whose width turns on its way: one direction in `sides` for each point."""
        path, turn = smooth(pts, n), smooth(sides, n)
        u0, v0, u1, v1 = self.rects["ribbon"][0]
        u = (u0 + u1) / 2
        for lift in (-0.45, 0.45):
            rows = []
            for i, (p, s) in enumerate(zip(path, turn, strict=True)):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                half = (s - d * s.dot(d)).normalized() * w / 2
                out = d.cross(half).normalized() * lift
                rows.append(self._add([p - half + out, p + half + out]))
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q if lift > 0 else q[::-1], uv if lift > 0 else uv[::-1])

    def torus(self, big, r, col, n=14, k=6):
        """Ring lying on the board."""
        rings = []
        for i in range(n):
            t = 2 * math.pi * i / n
            rings.append(
                self._add(
                    [
                        ((big + r * math.cos(q)) * math.cos(t), (big + r * math.cos(q)) * math.sin(t), r * math.sin(q))
                        for q in [2 * math.pi * j / k for j in range(k)]
                    ]
                )
            )
        for i in range(n):
            a, b = rings[i], rings[(i + 1) % n]
            for j in range(k):
                self.poly([a + j, b + j, b + (j + 1) % k, a + (j + 1) % k], col)

    def shroud(self, u, v, h, col, cols, rows=2):
        """Open pin header: four walls, a floor and its pins. u, v are the outer sizes, the pins run along v."""
        for s in (-1, 1):
            self.slab(s * u / 2 - (1 if s > 0 else 0), s * u / 2 + (0 if s > 0 else 1), -v / 2, v / 2, 0, h, col)
            self.slab(-u / 2, u / 2, s * v / 2 - (1 if s > 0 else 0), s * v / 2 + (0 if s > 0 else 1), 0, h, col)
        self.box(u - 1, v - 1, 1.5, col)
        for i in range(cols):
            for j in range(rows):
                self.box(0.6, 0.6, h - 1.5, "gold", (j - (rows - 1) / 2) * 2.54, (i - (cols - 1) / 2) * 2.54, 0.5)


def board_kit(arts):
    return Kit(arts, (BX, BY, BZ), BOARD)


# --- system board ---------------------------------------------------------------------------


def mainboard(arts):
    k = board_kit(arts)
    w, hh = lay.W, lay.H
    for z, name in ((0.0, "pres"), (-1.6, "pres_b")):
        n = k.at()._add([(0, 0, z), (w, 0, z), (w, hh, z), (0, hh, z)])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] if z == 0 else [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        k.poly([n, n + 1, n + 2, n + 3] if z == 0 else [n + 3, n + 2, n + 1, n], uv if z == 0 else uv[::-1])
        if z == 0:
            for i in range(4):
                p, q = [((0, 0), (w, 0), (w, hh), (0, hh))[j % 4] for j in (i, i + 1)]
                m = k._add([(*p, -1.6), (*q, -1.6), (*q, 0), (*p, 0)])
                k.poly([m, m + 1, m + 2, m + 3], "pcbg")
    length = lay.PCI_A[1] - lay.PCI_A[0]
    for b in lay.PCI:
        k.at(sum(lay.PCI_A) / 2, b).box(length, 8.4, 11.2, "cream", top="pci")
    k.at(sum(lay.AGP_A) / 2, lay.AGP).box(lay.AGP_A[1] - lay.AGP_A[0], 8.4, 12.0, "agp", top="agp")
    k.at(lay.AGP_A[1] + 4, lay.AGP).box(7, 6.4, 15, "agp")  # clip that holds the graphics card
    a0, a1, b = lay.RISER
    k.at((a0 + a1) / 2, b).box(a1 - a0, 9, 14, "slot", top="riser")
    b0, b1 = lay.DIMM_B
    u0, v0, u1, v1 = k.rects["dimmslot"][0]
    for a in lay.DIMMS:
        k.at(a, (b0 + b1) / 2).box(6.8, b1 - b0, 9.4, "slot")
        n = k._add(
            [
                (3.4, -(b1 - b0) / 2, 9.42),
                (3.4, (b1 - b0) / 2, 9.42),
                (-3.4, (b1 - b0) / 2, 9.42),
                (-3.4, -(b1 - b0) / 2, 9.42),
            ]
        )
        k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        for s, q in ((-1, b0), (1, b1)):  # the ejector levers
            k.at(a, q + s * 3).box(7.0, 6, 14, "slot")
            k.at(a, q + s * 6.5, 6).box(4.6, 7, 12, "tan", taper=0.5)
    # regulator: finned heat sink and three ring chokes
    a, b0, b1, n = lay.COMB
    k.at(a + 2, (b0 + b1) / 2, 3).box(5, b1 - b0 + 6, 6, "alu", floor=True)
    for i in range(n):
        b = b0 + (b1 - b0) * i / (n - 1)
        k.at(a, b, 5).box(9, 3.0, 19, "alu", top="alulit", floor=True)
        k.at(a - 3.6, b, 23.9).box(3.6, 4.4, 1.2, "alulit", floor=True)
    for a, b in lay.CORES:
        k.at(a + 2.2, b, 8.6, ry=90).torus(5.6, 2.6, "core")
        k.at(a + 2.2, b + 9.5, 0.2).box(5, 6, 4, "transistor")
    for a, b, d, h in lay.CANS:
        k.at(a, b).can(d, h)
    k.at(62.3, 113.2, 0.2).box(10, 10, 4.4, "transistor")  # power transistor on its tab, two tantalum capacitors
    k.at(68.4, 113.2, 0.2).box(3.4, 10, 1.4, "tin")
    for a in (60.0, 66.2):
        k.at(a, 123.6, 0.1).box(3.2, 6.0, 2.6, "core")
    for i, (a, b, u, v, h, _s, _t) in enumerate(lay.CHIPS):
        k.at(a, b, 0.2).box(u, v, h, "chip", top=f"chip{i}")
    a, b, s = lay.SOUTH
    k.at(a, b, 0.2).box(s, s, 1.0, "sub")
    k.at(a, b, 1.2).box(s - 2.6, s - 2.6, 1.1, "chip", taper=0.4)
    for a, b in lay.CRYSTALS:
        k.at(a, b, 0.3).box(4.4, 10.6, 3.4, "crystal", taper=0.4)
    for a, b, v, col in lay.PLUGS:
        k.at(a, b).box(6, v, 8, col)
        k.at(a, b, 8.02).box(3.6, v - 2.4, 0.02, "black")
    a, b, *_ = lay.ROUND[2]  # small button on its printed half disc
    k.at(a, b, 0.2).box(6, 6, 3, "tin")
    k.at(a, b).tube([(1.7, 3.2), (1.7, 4.6)], "orange", "z", 10)
    for a, b, turn, kind in lay.small():
        u, v = (1.4, 2.6) if turn else (2.6, 1.4)
        k.at(a, b).box(u, v, 0.75, kind)
        for s in (-1, 1):
            k.at(a + (0 if turn else s * 1.35), b + (s * 1.35 if turn else 0)).box(
                u if turn else 0.7, 0.7 if turn else v, 0.8, "tin"
            )
    for a, b in lay.IDE:
        k.at(a, b).shroud(8.6, 58, 9, "plastic" if a < 210 else "black", 20)
    k.at(*lay.FDD).shroud(8.6, 50, 9, "black", 17)
    k.at(*lay.FRONT).shroud(6.4, 23, 7, "black", 8)
    for (a, b), n, u, v in ((lay.ATX, 10, 9.6, 42), (lay.ATX12, 2, 9.6, 9.6)):
        k.at(a, b).box(u, v, 9.6, "nylon")
        for i in range(n):
            for s in (-1, 1):
                k.at(a + s * 2.2, b + (i - (n - 1) / 2) * 4.2, 9.62).box(2.8, 2.8, 0.02, "shadow")
    k.at(*lay.BATTERY).tube([(11.6, 0.2), (11.6, 4.2), (10.4, 4.3)], "black", "z", 24)
    k.at(lay.BATTERY[0] - 12, lay.BATTERY[1]).box(2, 6, 5.6, "brass")
    for a, b in lay.SCREWS:
        k.at(a, b).screw(3.6, 0.0, 2.4)
        k.at(a, b).tube([(3.2, -7.6), (3.2, -1.7)], "zinc", "z", 8)  # stand-off on the tray
    a, b = lay.FAN  # processor socket and the frame that holds the cooler
    k.at(a, b, 0.2).box(39, 39, 4.0, "cream", top="socket")
    for s in (-1, 1):
        k.at(a, b + s * 34, 0.2).box(56, 5, 9, "black", taper=0.5)
        k.at(a + s * 28, b, 0.2).box(5, 64, 7, "black", taper=0.5)
    connector_bodies(k)
    return k


def connector_bodies(k):
    """What stands on the board behind the sockets of the port shield: b from the closed model's heights."""

    def dbody(z, half, col, n, c0, c1):
        """Moulded body with two steel clamps, its legs bent down to the board."""
        b = z - BZ
        k.at(-1.0, b, c0).box(13, 2 * half + 12, c1 - c0, col, floor=True)
        k.at(9.0, b, c0 + 1).box(8, 2 * half - 4, c1 - c0 - 1, col)
        k.at(9.0, b, 0).box(15, 2 * half + 8, 2.4, col)
        for s in (-1, 1):
            k.at(2.0, b + s * (half + 1), 0).box(15, 8, c1 + 0.6, "steel2")
        for i in range(n):
            q = b + (i - (n - 1) / 2) * 2.77
            k.at().wire([(12, q, c1 - 3), (15.0, q, c1 - 4.5), (15.4, q, 0)], 0.4, "pin", 3)

    dbody(221.3, 12.5, "teal", 5, 0.4, 12.6)  # serial port A, under the printer port's upper end
    dbody(204.7, 23.5, "magenta", 13, 18.6, 32.0)
    dbody(149.6, 12.5, "teal", 5, 18.6, 32.0)
    k.at(4, 152.4 - BZ, 0).box(21, 36, 13.5, "black")  # three audio sockets, one block
    k.at(1.5, 250.2 - BZ, 0).box(24, 15, 29.5, "steel2", floor=True)  # both PS/2 sockets, one above the other
    k.at(1.5, 250.2 - BZ + 7.55, 8).box(18, 0.1, 14, "shadow")
    k.at(4, 123.3 - BZ, 0).box(27, 18, 33.0, "steel2", floor=True)  # network over two USB sockets
    k.at(6, 123.3 - BZ, 33.02).box(5, 8, 0.4, "alulit")


def battery(arts):
    k = board_kit(arts)
    k.at(*lay.BATTERY).tube([(9.4, 2.4), (10.0, 2.8), (10.0, 5.2), (9.0, 5.8)], "cells", "z", 28)
    return k


def chipset_sink(arts):
    a, b, s = lay.SINK
    k = board_kit(arts)
    k.at(a, b, 0.2).box(35, 35, 1.6, "sub", floor=True)
    k.at(a, b, 1.8).box(s, s, 2.6, "sink", floor=True)
    for i in range(14):
        for j in range(14):
            if (i, j) not in ((0, 13), (13, 0)):
                k.at(a + (i - 6.5) * s / 14, b + (j - 6.5) * s / 14, 4.4).box(1.7, 1.7, 7.4, "sink")
    for x, y in ((-1, 1), (1, -1)):  # sprung push pins at two corners
        p, q = a + x * (s / 2 + 3.5), b + y * (s / 2 - 4)
        k.at(p - x * 2.6, q, 1.8).box(9, 8, 2.0, "sink", floor=True)
        k.at(p, q).tube(
            [(1.6, -1.6), (1.6, 3.8), (3.2, 3.9), (3.2, 5.0), (2.0, 5.2), (2.0, 7.4), (1.2, 8.0)], "pushpin", "z", 10
        )
    return k


# --- processor, cooler, memory, card --------------------------------------------------------


def processor(arts):
    k = board_kit(arts)
    a, b = lay.FAN
    k.at(a, b, 4.4).box(35, 35, 1.4, "sub", floor=False)
    k.at(a, b, 5.8).box(31, 31, 2.4, "spreader", top="cputop", taper=0.6)
    k.at(a, b, 4.38, ry=180).label("cpupins", 35, 35)
    return k


def cooler(arts):
    """Heat sink with fins set like rays round a core, as they show between the fan's blades."""
    k = board_kit(arts)
    a, b = lay.FAN
    k.at(a, b, 8.3).tube([(17, 0), (17, 2.5), (12, 5), (12, 18.6)], "alu", "z", 24)
    for i in range(40):
        t = 360 * i / 40
        k.at(a, b, 10.8, rz=t).box(18.4, 0.7, 15.8, "alu", x=20.6, floor=True)
    # spring clip across it, with the teal lever on the side of the power supply
    k.at(a, b, 9.2).box(5, 74, 1.4, "steel2", floor=True)
    k.at(a, b - 35.5, 2).box(11, 4.4, 16, "black", floor=True)
    k.at(a + 3, b + 35.5, 8).box(28, 5, 24, "clip", taper=0.6, floor=True)
    k.at(a + 3, b + 40, 24).box(28, 7, 7, "clip", taper=0.4, floor=True)
    return k


def cooler_fan(arts):
    """60 mm fan, nine blades, plain hub 28 mm across."""
    k = board_kit(arts)
    a, b = lay.FAN
    z0, z1, n, half, r = 27.2, 42.2, 32, 30.0, 28.6
    k.at(a, b)
    ways = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    ring = [(r * math.cos(t), r * math.sin(t)) for t in ways]
    edge = [(x * half / max(abs(x), abs(y)), y * half / max(abs(x), abs(y))) for x, y in ring]
    rows = [k._add([(x, y, z) for x, y in pts]) for pts, z in ((edge, z0), (edge, z1), (ring, z1), (ring, z0))]
    for p, q, col in ((0, 1, "fan"), (1, 2, "fanlit"), (2, 3, "fan"), (3, 0, "fan")):
        for i in range(n):
            j = (i + 1) % n
            k.poly([rows[p] + i, rows[p] + j, rows[q] + j, rows[q] + i], col)
    for x in (-1, 1):
        for y in (-1, 1):
            k.at(a + x * 25, b + y * 25, z1).tube(
                [(3.0, 0.02), (3.0, 0.05), (1.5, 0.06, "steel2"), (1.5, 0.3)], "shadow", "z", 10
            )
    k.at(a, b).tube([(14, z0 + 2), (14, z1 - 1.4), (13.2, z1 - 0.6)], "fanlit", "z", 28)
    for i in range(9):  # twisted blades, both sides
        t0 = 2 * math.pi * i / 9
        rows = []
        for q in (13.5, 18.5, 23.5, 27.8):
            t = t0 + (q - 13.5) * 0.012
            rows.append(
                k._add(
                    [
                        (q * math.cos(t), q * math.sin(t), z1 - 1.8),
                        (q * math.cos(t + 0.26), q * math.sin(t + 0.26), z1 - 5.0),
                        (q * math.cos(t + 0.5), q * math.sin(t + 0.5), z1 - 10.5),
                    ]
                )
            )
        for p, q in zip(rows, rows[1:], strict=False):
            for j in (0, 1):
                f = [p + j, q + j, q + j + 1, p + j + 1]
                k.poly(f, "fanlit")
                k.poly(f[::-1], "fan")
    for t in (30, 150, 270):
        k.at(a, b, z0, rz=t).box(17, 3.4, 2.0, "fan", x=21, floor=True)
    for i, col in enumerate(("wred", "wblack", "wyellow")):  # lead to the header beside it
        k.at().lead(
            [
                (a + 26, b + 29 + i, 30),
                (a + 36, b + 32 + i, 20),
                (a + 44, b + 26 + i * 1.6, 8),
                (a + 44, b + 20 + i * 1.6, 5),
            ],
            0.6,
            col,
            4,
            4,
        )
    k.at(a + 44, b + 21.6, 1).box(5, 8, 7, "nylon", floor=True)
    return k


def memory(arts):
    """168-pin module in the first slot, eight chips on its front face."""
    w, h = 133.35, 34.9
    b0 = sum(lay.DIMM_B) / 2 - w / 2
    k = Kit(arts, (BX - 4.0, BY - lay.DIMMS[0] + 0.6, BZ + b0), ((0, -1, 0), (0, 0, -1), (1, 0, 0)))
    k.at(w / 2, h / 2, -1.2).box(w, h, 1.2, "dimmg", top="dimm")
    k.at(w / 2, h / 2, -1.21, ry=180).label("dimm_b", w, h)
    for i in range(8):
        k.at(10.6 + i * 16.0, h - 14.9, 0.1).box(9.6, 15.6, 1.1, "chip")
    return k


def video_card(arts):
    k = Kit(arts, (65.0, -8.5, CARD_Z), CARD)
    pts = [(0, 12), (45.5, 12), (45.5, 0), (123.5, 0), (123.5, 12), (150, 12), (150, 84), (0, 84)]
    for z, name in ((0.0, "video"), (-1.6, "video_b")):
        n = k.at()._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / 150 if z == 0 else 1 - x / 150), v0 + (v1 - v0) * y / 84) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n = k._add([(*p, -1.6), (*q, -1.6), (*q, 0), (*p, 0)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbg")
    k.at(70, 48).box(32, 32, 2.2, "chip")
    k.at(70, 48, 2.2).box(36, 36, 1.8, "alu", floor=True)
    for i in range(9):
        k.at(70, 48 + (i - 4) * 4.2, 4).box(36, 1.2, 6, "alu")
    for x, y in ((108, 64), (108, 36), (132, 64), (132, 36)):
        k.at(x, y, 0.2).box(11, 20, 1.2, "chip")
        for s in (-1, 1):
            k.at(x + s * 6, y, 0.1).box(1, 18, 0.3, "tin")
    for x, y in ((34, 28), (34, 40), (24, 28), (94, 22), (142, 20)):
        k.at(x, y).can(5, 6)
    k.at(6.5, 65.0).box(
        12, 31, 12.4, "blue", floor=True
    )  # body of the monitor socket, and the foot that holds the bracket
    k.at(3, 20).box(7, 8, 1.2, "steel2")
    k.at(-3.2, 100.8, 1.6).box(9.0, 1.0, 13.6, "steel2", floor=True)  # upper end of the bracket, bent under its screw
    return k


# --- power supply ---------------------------------------------------------------------------

PSU = (-38.0, 69.0, -174.0, -2.7, 272.2, 366.0)  # a little higher than its opening: the fan needs it


def psu_box(m, arts):
    x0, x1, y0, y1, z0, z1 = PSU
    s = m["psu"]
    out = [geo.box("psu_side", (1.0, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), s, 0) for x in (x0 + 0.5, x1 - 0.5)]
    out += [
        geo.box("psu_lid", (x1 - x0, y1 - y0, 1.0), ((x0 + x1) / 2, (y0 + y1) / 2, z), s, 0) for z in (z0, z1 - 1.0)
    ]
    out.append(geo.box("psu_end", (x1 - x0, 1.0, z1 - z0), ((x0 + x1) / 2, y0 + 0.5, z0), s, 0))
    k = Kit(arts)
    k.print("psu", (x0 - 0.06, -78.0, 316.0), (0, 1, 0), (0, 0, -1), 104, 76)
    k.print("vents", (46.0, y0 - 0.06, 318.0), (1, 0, 0), (0, 0, 1), 44, 70)
    k.at(-22, y0 - 0.2, 290, rx=90).tube([(9, 0), (9, 1.8), (6, 2.0)], "black", "z", 16)  # bush for the leads
    for y in (-165, -12):
        k.at(x0 - 0.1, y, 352, ry=-90).screw(2.6, 0, 1.4)
    k.at().slab(-30, 50, -40, -39.6, 274, 360, "shadow")  # behind the fan: dark, the circuit inside is not modelled
    return [*out, k.make("bits_psu", m["inside"])]
