"""Processor board, riser board, cooler, processor and memory of the Deskpro EN SFF, in the unit frame of deskproen_case.py.
Places come from deskproen_layout.py, sources from deskproen.sources.md, "Inside".
"""

import math

import geo

from machines import deskproen_layout as lay
from machines import gateway_boards
from machines.gateway_boards import pins, sheet

MAIN = ((77.7, 33.0, 5.5), ((0, -1, 0), (1, 0, 0), (0, 0, 1)))  # a to the rear, h to the memory side, parts up
RISER = (
    (-138.5, 318.8, 71.2),
    ((0, 0, 1), (-1, 0, 0), (0, -1, 0)),
)  # u to the front, v down, slots towards the drives' side


def spot(a, h, up=0.0):
    """A place on the processor board as a point of the unit."""
    (x, y, z), _ = MAIN
    return x - h, y + a, z + up


class Kit(gateway_boards.Kit):
    def __init__(self, arts, frame=((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))):
        super().__init__({"gwin": arts["dpin"]}, frame)

    def turn(self, name, w, t, z, deg):
        """Label turned by quarter turns round the present place."""
        c, s = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
        a, b = w / 2, t / 2
        self.quad([(c * x - s * y, s * x + c * y, z) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))], name)

    def can2(self, d, h, col="wblack"):
        """Upright capacitor with its scored top."""
        r = d / 2
        self.tube(
            [
                (r * 0.9, 0.3),
                (r, 0.9),
                (r * 0.94, 1.9),
                (r, 2.7),
                (r, h - 0.6),
                (r * 0.88, h, "crystal"),
                (r * 0.8, h - 0.2, "crystal"),
            ],
            col,
            "z",
            14,
        )
        self.coin(r * 0.8, h - 0.16, "cantop", 14)


def ball_grid(k):
    for a, h, side, body, name, deg in lay.BGA:
        k.at(a, h, 0).box(side, side, 1.0, "gmch", z=0.6, floor=True)
        b, c = body / 2, 2.6
        ring = [(-b + c, -b), (b - c, -b), (b, -b + c), (b, b - c), (b - c, b), (-b + c, b), (-b, b - c), (-b, -b + c)]
        lo, hi = (k._add([(x * f, y * f, z) for x, y in ring]) for z, f in ((1.6, 1.0), (2.8, 0.97)))
        for i in range(8):
            j = (i + 1) % 8
            k.poly([lo + i, lo + j, hi + j, hi + i], "chip")
        k.poly([hi + i for i in range(8)], "chip")
        k.turn("q:" + name, body * 0.8, body * 0.8, 2.83, deg)
        s = 1 if name == "gmch" else -1  # gilt corner mark
        x, y = side / 2 - 0.8, side / 2 - 0.8
        n = k._add([(-s * x, y * s, 1.62), (-s * (x - 3.6), y * s, 1.62), (-s * x, (y - 3.6) * s, 1.62)])
        k.poly([n, n + 2, n + 1], "gilt")


def flat_headers(k):
    """Connectors that lie on the board's edge, with their pins bent down."""
    for a, name in lay.IDE:
        k.at(a, 4.0, 0).box(57, 11.0, 8.8, "wblack", z=0.3, floor=True)
        for x, _ in lay.grid(0, 0, 20, 1, 2.54, 0):
            for y, z in ((12.0, 2.8), (14.6, 5.4)):
                k.at(a + x, 0, 0).wire([(0, 9.4, z), (0, y, z), (0, y + 0.2, -0.4)], 0.36, "gilt")
    a, h = lay.FLOPPY
    k.at(a, h, 0).box(11.0, 49.6, 8.8, "wblack", z=0.3, floor=True)
    for _, y in lay.grid(0, 0, 1, 17, 0, 2.54):
        for x, z in ((8.2, 2.8), (10.8, 5.4)):
            k.at(a, h + y, 0).wire([(5.4, 0, z), (x, 0, z), (x + 0.2, 0, -0.4)], 0.36, "gilt")
    a, n, pitch = lay.POWER
    k.at(a, 8.5, 0).box(30, 15, 10.6, "white", z=0.3, floor=True)
    for x, _ in lay.grid(0, 0, n // 2, 1, pitch, 0):
        for y, z in ((18.0, 3.4), (22.2, 7.6)):
            k.at(a + x, 0, 0).wire([(0, 15.6, z), (0, y, z), (0, y + 0.2, -0.4)], 0.5, "pin")


def rear_bodies(k):
    """Bodies of the rear connectors, between the board and the shells of the closed model."""
    end = 316.6
    for h, w, kind in lay.REAR:
        deep, high, col = {
            "jack": (14, 9.6, "wblack"),
            "lpt": (13, 12.6, "wblack"),
            "lan": (15.6, 13.6, "steel"),
            "db9": (13, 12.6, "wblack"),
            "usb": (15, 15.6, "ivory"),
            "vga": (13, 12.6, "vga"),
            "md": (13, 13.6, "wblack"),
        }[kind]
        if kind == "jack" and h < 10:
            col = "ivory"
        k.at(end - deep / 2, h, 0).box(deep, w, high, col, z=0.3)
        if kind in ("lpt", "db9", "vga"):
            k.at(end - deep - 2.4, h, 0).box(5, w * 0.72, 5.0, col, z=0.3)
        if kind == "lan":  # two lamps in the housing
            for s in (-1, 1):
                k.at(end - deep - 0.5, h + s * 5.4, 0).box(
                    1.2, 3, 2.6, "yellow" if s < 0 else "wgreen", z=9.4, floor=True
                )
    for h in lay.FRONT_JACKS:
        k.at(6.4, h, 0).box(13.4, 11.4, 5.4, "wblack", z=-3.4 + 3.6)
        k.at(-0.4, h, 1.6, 0, -90).tube([(3.0, 0), (3.0, 1.4), (1.9, 1.5, "hole"), (1.8, 1.4)], "wblack", "z", 14)


def sockets(k):
    for h in lay.DIMM_H:
        k.at(lay.DIMM_A, h, 0).box(140, 7.0, 9.4, "wblack", z=0.2, top="dimmtop")
        for s in (-1, 1):  # latches of ivory plastic at both ends
            k.at(lay.DIMM_A + s * 70.6, h, 0).box(8.0, 7.6, 14.0, "wblack", z=0.2)
            k.box(5.0, 5.0, 23.0, "ivory", x=s * 3.4, z=2.0)
            k.box(9.4, 5.6, 3.0, "ivory", x=s * 5.0, z=25.0, floor=True)
    k.at(*lay.RISER, 0).box(84.8, 9.4, 11.4, "pci", z=0.2, top="mainslot")
    a, h, w, t = lay.SOCKET
    k.at(a, h, 0).box(w, t, 4.6, "ivory", z=0.3, top="socket")
    k.at(a + w / 2 + 3.0, h, 0).box(6, t - 4, 3.4, "ivory", z=0.3)
    k.at(a - w / 2 - 1.6, h + 2, 0).box(1.6, t, 1.6, "steel", z=2.4)  # lever of the socket and its green tab
    k.at(a, h + 37.5, 0).box(11.0, 12.0, 2.4, "lever", z=8.0, floor=True)
    k.box(5.0, 16.0, 2.0, "lever", y=-13.0, z=7.4, floor=True)


def small(k):
    for a, h, w, t, up, way in lay.DPAK:
        turn = {"+a": -90, "-a": 90, "+h": 0, "-h": 180}[way]
        if turn % 180:
            w, t = t, w
        k.at(a, h, 0, turn).box(w, t, up, "chip", z=0.2, taper=0.3)
        k.box(w * 0.86, 2.0, 1.2, "crystal", y=t / 2 + 0.8, z=0.1)
        for s in (-1, 1):
            k.box(1.0, 2.6, 0.9, "pin", x=s * w * 0.27, y=-t / 2 - 1.0, z=0.1)
    for a, h, w, t, up in lay.BLOCKS:
        k.at(a, h, 0).box(w, t, up, "wblack", z=0.2, taper=0.2)
    a, h = lay.AMP  # sound amplifier, lying down, its metal tab with two holes towards the front
    k.at(a + 1.2, h, 0).box(5.6, 24, 4.2, "wblack", z=0.4, floor=True)
    k.at(a + 1.2, h, 4.62).turn("amp", 20, 5.0, 0, 90)
    k.at(a - 5.6, h, 0).box(8.0, 24, 1.4, "alu", z=0.4)
    for s in (-1, 1):
        k.at(a - 6.0, h + s * 9.4, 1.8).tube([(1.6, 0), (1.6, 0.03)], "hole", "z", 12)
    for i in range(10):
        k.at(a + 5.2, h + (i - 4.5) * 2.3, 0).box(2.6 + 1.8 * (i % 2), 0.8, 0.9, "pin", z=0.2)
    for a, h, d, up in lay.CANS:
        k.at(a, h, 0).can2(d, up, "brown" if d > 12 else "wblack")
    for a, h in lay.SMD_CANS:
        k.at(a, h, 0).box(6.6, 6.6, 1.0, "wblack", z=0.1)
        k.tube([(2.9, 1.0), (3.1, 4.0), (2.7, 4.4)], "crystal", "z", 12)
        k.coin(2.6, 4.44, "cantop", 12)
    a, h, w, t = lay.PLCC
    k.at(a, h, 0).box(w + 1.4, t + 1.4, 1.4, "pin", z=0.2, taper=0.4)
    k.box(w, t, 2.6, "chip", z=0.5, top="bios")
    a, h = lay.CMOS
    k.at(a, h, 0).box(6, 6, 3.4, "steel", z=0.2)
    k.tube([(1.7, 3.5), (1.7, 5.4), (1.4, 5.8)], "yellow", "z", 12)
    a, h = lay.BATTERY
    k.at(a, h, 0).box(17, 5.0, 1.0, "wblack", z=0.2)
    for s in (-1, 1):
        k.box(6.4, 1.2, 5.4, "steel", y=s * 11.0, z=0.2)
        k.box(5.4, 2.4, 0.6, "steel", y=s * 11.2, z=5.2, floor=True)
    # coil wound with red wire on its core
    a, h = lay.COIL
    k.at(a, h, 0)
    for i in range(9):
        t = 2 * math.pi * i / 9
        c, s = math.cos(t), math.sin(t)
        p = [(r * c, r * s, z) for r, z in ((3.0, 1.6), (3.0, 7.0), (6.8, 7.0), (6.8, 1.6), (3.0, 1.6))]
        k.wire(p, 0.75, "wred", 5)
    n = 18
    ring = [
        k._add([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
        for r, z in ((3.6, 2.0), (3.6, 6.6), (6.2, 6.6), (6.2, 2.0))
    ]
    for u, v in zip(ring, ring[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([u + j, u + i, v + i, v + j], "yellow")
    a, h = lay.FAN_PLUG
    k.at(a - 2.6, h, 0).box(4.6, 9.4, 3.2, "white", z=0.2)
    k.at(a - 4.6, h, 0).box(1.0, 9.4, 8.6, "white", z=0.2)
    a, h = lay.LOCK
    k.at(a, h, 0).box(10.6, 6.0, 1.8, "white", z=0.2)  # its plug is on the lead
    pins(k, lay.grid(a, h, 2, 1, 2.54, 0), 6.0, 0.1)
    a, h = lay.SPEAKER
    k.at(a, h, 0).box(5.6, 8.4, 6.0, "white", z=0.2)
    a, h, w, t = lay.SERIAL
    k.at(a, h, 0).box(w, t, 5.6, "wblack", z=0.2)
    a, h = lay.JUMPER
    k.at(a, h, 0).box(5.0, 2.5, 2.5, "wblack", z=0.1)
    pins(k, lay.grid(a, h, 2, 1, 2.54, 0), 8.4, 0.1)
    for a, h, r in lay.HOLES:
        if r > 2:
            k.at(a, h, 0).tube([(4.2, 0.05), (4.2, 0.8), (3.6, 2.2), (2.6, 2.7)], "crystal", "z", 14)
            for x, y in ((0.7, 4.0), (4.0, 0.7)):
                k.box(x, y, 0.05, "shadow", z=2.72)


def mainboard(m, arts):
    k = Kit(arts, MAIN)
    sheet(k, "main", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    ball_grid(k)
    for a, h, w, t, nx, ny, name, deg, _ in lay.QFP:
        k.at(a, h, 0).pack(w, t, 0, nx, ny, "q:" + name, deg)
    for a, h, ln, wide, n, _p, turn, label, _ in lay.SOIC:
        k.at(a, h, 0, turn + (180 if label else 0)).small(ln, wide, n, f"s:{label}:{ln}:{wide}")
    flat_headers(k)
    rear_bodies(k)
    sockets(k)
    small(k)
    return k.make("bits_board", m["inside"])


def battery(m, arts):
    k = Kit(arts, MAIN)
    k.at(*lay.BATTERY, 0).tube([(9.2, 1.6), (10.0, 1.8), (10.0, 4.4), (9.7, 4.7)], "steel", "z", 24)
    k.coin(9.6, 4.73, "cell", 24)
    return k.make("bits_cell", m["inside"])


def processor(m, arts):
    """Pentium III in its plastic carrier with the bare chip on top, as in the frames of the second machine (tYIxP5Ndxp4)."""
    k = Kit(arts, MAIN)
    a, h = lay.SOCKET[:2]
    k.at(a, h, 5.0).box(49.5, 49.5, 1.3, "cpu", floor=True)
    k.box(11.2, 9.4, 0.9, "die", z=1.3)
    for x in (-1, 1):  # rubber feet that carry the cooler
        for y in (-1, 1):
            k.at(a + x * 18.6, h + y * 18.6, 6.3).tube([(3.9, 0), (3.9, 0.9)], "foam", "z", 12)
    for x, y in lay.grid(a, h, 19, 19, 2.54, 2.54):
        i, j = round(abs(x - a) / 2.54), round(abs(y - h) / 2.54)
        if max(i, j) > 3 and (i + j) % 2:
            k.at(x, y, 2.6).box(0.6, 0.6, 2.4, "gilt", floor=True)
    return k.make("bits_cpu", m["inside"])


def cooler(m, arts):
    """Aluminium sink under a white frame with a 60 mm fan; the heights are an ESTIMATE, the plan is measured."""
    k = Kit(arts, MAIN)
    a, h, w, t = lay.COOLER
    k.at(a, h, 7.3).box(62, 62, 4.0, "alu", floor=True)
    for i in range(16):
        k.box(1.2, 62, 17.0, "alu", x=(i - 7.5) * 4.0, z=4.0)
    z = 29.6
    for s in (-1, 1):  # frame round the sink: long sides carry the slots, legs reach down to the socket
        k.at(a, h + s * (t / 2 - 3.0), z).box(w, 6.0, 4.0, "frame", floor=True)
        k.at(a + s * (w / 2 - 5.8), h, z).box(11.6, t - 12.0, 4.0, "frame", floor=True)
        for q in (-1, 1):
            k.at(a + s * (w / 2 - 5.8), h + q * 12.0, z).box(3.0, 17.0, 0.08, "shadow", z=4.0)
            k.at(a + s * (w / 2 - 5.6), h + q * (t / 2 - 6.0), z).tube(
                [(3.4, 4.0), (3.4, 5.4), (2.4, 6.0)], "crystal", "z", 12
            )
            for u, v in ((0.6, 3.6), (3.6, 0.6)):
                k.box(u, v, 0.05, "shadow", z=6.02)
        k.at(a + s * (w / 2 - 6), h, 9.0).box(2.4, 40, 21.0, "frame", floor=True)
    k.at(a - 1.4, h + 0.6, z + 4.0).fan(60, 11.0, 28.4, 14.0, 9, 1)
    p, q = lay.FAN_PLUG
    for s, c in ((-1, "wred"), (1, "wblack")):
        k.at().lead(
            [
                (a + 28, h - 18 + s, z + 6),
                (a + 38, h - 21 + s, z + 2),
                (a + 45, h - 26 + s, 23),
                (a + 55, h - 36 + s, 20),
                (p - 4, q + 34 + s, 14),
                (p + 9, q + 14 + s, 10),
                (p + 13, q + s * 1.3, 7.4),
                (p + 8, q + s * 1.3, 5.4),
            ],
            0.75,
            c,
            5,
            5,
        )
    k.at(p + 3.2, q, 3.6).box(9.6, 8.6, 5.0, "brown", floor=True)
    return k.make("bits_cooler", m["inside"])


def memory(m, arts, i):
    """Module of 168 contacts, upright in socket 2 or 1; chips on one side."""
    k = Kit(arts, MAIN)
    k.at(lay.DIMM_A, lay.DIMM_H[i], 3.4, 0, 0, 90)
    base = k.m.copy()
    for s in (1, -1):
        k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
        k.label("dimm", 133.4, 31.8, y=15.9, z=0.65)
        for j in range(8 if s > 0 else 0):
            k.box(10.2, 22.0, 1.1, "chip", -66.7 + 13 + 14.6 * j + (3.4 if j > 3 else 0), 16.2, 0.7, taper=0.1)
    k.m = base
    k.box(133.4, 31.8, 1.27, "edge", 0, 15.9, -0.635)
    return k.make(f"bits_ram{i}", m["inside"])


def riser(m, arts):
    k = Kit(arts, RISER)
    u0, v0, u1, v1 = lay.RISER_BOX
    (a0, a1), (b0, b1) = lay.EDGE
    s = lay.SHOULDER
    pts = [
        (u0, v0),
        (u1, v0),
        (u1, s),
        (b1, s),
        (b1, v1),
        (b0, v1),
        (b0, s),
        (a1, s),
        (a1, v1),
        (a0, v1),
        (a0, s),
        (u0, s),
    ]
    sheet(k, "riser", pts, lay.RISER_BOX, "edge")
    for v in lay.SLOTS_V:
        k.at(lay.SLOT_U, v, 0).box(84.8, 9.4, 11.4, "pci", z=0.2, top="pci")
    for u, v, w, t, up, col in lay.RISER_PARTS:
        k.at(u, v, 0).box(w, t, up, col, z=0.2, taper=0.2)
    k.at(-14.5, 36.0, 0).box(11.0, 2.4, 0.06, "shadow", z=5.2)
    k.at(-26.8, 49.4, 0).tube([(4.6, 0.05), (4.6, 1.0), (3.8, 2.4), (2.6, 2.9)], "crystal", "z", 16)
    for u, v in ((4.4, 0.8), (0.8, 4.4)):
        k.box(u, v, 0.05, "shadow", z=2.92)
    return k.make("bits_riser", m["inside"])
