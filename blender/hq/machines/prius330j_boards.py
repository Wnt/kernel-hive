"""Main board, riser board, processor and memory of the FLORA Prius 330J, in the frame of the standing unit (prius330j_case.py):
the board stands along the fixed side, its parts look towards the cover. Places from prius330j_layout.py; what is proven and what is
an ESTIMATE stands in prius330j.sources.md, "Inside".
"""

import math

import geo

from machines import deskproen_boards
from machines import prius330j_layout as lay
from machines.gateway_boards import pins, sheet

MAIN = (lay.ORIGIN, ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))  # a to the front, h upwards, parts towards the cover
RISER = ((0, 0, 132.0), ((0, 1, 0), (1, 0, 0), (0, 0, -1)))  # u to the rear, v towards the main board, parts down
UNIT = ((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


class Kit(deskproen_boards.Kit):
    def __init__(self, arts, frame=UNIT):
        super().__init__({"dpin": arts["pjin"]}, frame)

    def face(self, name, x, y, z, w, t):
        """A print on a side that looks towards the cover, upright once the part lies on the desk: w along z, t along y."""
        self.at()
        self.quad(
            [
                (x, y - t / 2, z - w / 2),
                (x, y - t / 2, z + w / 2),
                (x, y + t / 2, z + w / 2),
                (x, y + t / 2, z - w / 2),
            ],
            name,
        )


def spot(a, h, up=0.0):
    """A place on the main board as a point of the unit."""
    x, y, z = lay.ORIGIN
    return x - up, y - a, z + h


def header(k, a, h, n, long, high=9.0):
    """Box header for a flat cable, its two rows of pins along a."""
    k.at(a, h, 0).box(long, 8.8, 2.0, "wblack", z=0.1)
    for s in (-1, 1):
        k.box(long, 1.1, high, "wblack", y=s * 3.85, z=0.1)
        k.box(1.2, 8.8, high, "wblack", x=s * (long / 2 - 0.6), z=0.1)
    pins(k, lay.grid(a, h, n, 2, 2.54, 2.54), high - 1.6, 1.0)


def rear_bodies(k):
    """Bodies of the rear sockets between the board and the shells of the closed model."""
    kinds = {
        "lan": (19, 14, "steel"),
        "md": (13, 13, "wblack"),
        "db9": (13, 12.6, "wblack"),
        "usb": (17, 15.6, "ivory"),
        "jack": (13, 11, "wblack"),
        "dfp": (15, 11, "wblack"),
        "vga": (13, 12.6, "vga"),
    }
    for h, w, kind in lay.REAR:
        deep, high, col = kinds[kind]
        near = {"lan": 13, "usb": 8.5, "dfp": 2, "jack": 9, "md": 1}.get(kind, 1)  # behind what the closed model shows
        k.at((deep + near) / 2, h, 0).box(deep - near, w, high, col, z=0.2, floor=True)
        if kind in ("db9", "vga"):
            k.at(deep + 2.4, h, 0).box(5, w * 0.72, 5.0, col, z=0.2)


def coil(k, a, h):
    """Ring core with its copper winding."""
    k.at(a, h, 0)
    n = 16
    ring = [
        k._add([(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)])
        for r, z in ((3.6, 2.0), (3.6, 7.0), (6.6, 7.0), (6.6, 2.0))
    ]
    for u, v in zip(ring, ring[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([u + j, u + i, v + i, v + j], "yellowcap")
    for i in range(10):
        c, s = math.cos(math.tau * i / 10), math.sin(math.tau * i / 10)
        k.wire(
            [(r * c, r * s, z) for r, z in ((3.0, 1.2), (3.0, 7.7), (7.2, 7.7), (7.2, 1.2), (3.0, 1.2))],
            0.7,
            "copper",
            5,
        )


def mainboard(m, arts):
    k = Kit(arts, MAIN)
    sheet(k, "main", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    for a, h, side, body, name in lay.BGA:
        k.at(a, h, 0).box(side, side, 1.0, "gmch", z=0.6, top=f"g:{side}", floor=True)
        k.box(body, body, 1.2, "chip", z=1.6, taper=0.4)
        if name == "north":  # low heat sink
            k.box(body + 2, body + 2, 1.6, "wgreen", z=2.8, floor=True)
            for i in range(9):
                k.box(1.4, body + 2, 7.0, "wgreen", x=(i - 4) * 3.5, z=4.4)
    for a, h, w, t, nx, ny in lay.QFP:
        k.at(a, h, 0).pack(w, t, 0, nx, ny, "chipq", 0)
    for a, h, ln, wide, n, _, turn in lay.SOIC:
        k.at(a, h, 0, turn).small(ln, wide, n, f"s:{ln}:{wide}")
    a, h, w, t = lay.ROM
    k.at(a, h, 0).box(w + 3, t + 3, 3.4, "socket", z=0.2)
    k.box(w, t, 0.8, "chip", z=3.4)
    k.box(w * 0.8, t * 0.7, 0.06, "white", z=4.2)
    for a, h, w, t, up in lay.DPAK:
        k.at(a, h, 0).box(w, t, up, "chip", z=0.2, taper=0.3)
        k.box(w * 0.86, 2.0, 1.2, "crystal", y=t / 2 + 0.8, z=0.1)
        for s in (-1, 1):
            k.box(1.0, 2.6, 0.9, "pin", x=s * w * 0.27, y=-t / 2 - 1.0, z=0.1)
    for a, h, d, up in lay.CANS:
        k.at(a, h, 0).can2(d, up)
    for q in lay.COILS:
        coil(k, *q)
    rear_bodies(k)
    for h in lay.IDE[1]:
        header(k, lay.IDE[0], h, 20, 58)
    header(k, *lay.FLOPPY, 17, 50)
    header(k, *lay.PARALLEL, 13, 40)
    a, h = lay.POWER
    k.at(a, h, 0).box(43, 10.4, 1.6, "white", z=0.1)
    for s in (-1, 1):
        k.box(43, 0.9, 10.0, "white", y=s * 4.75, z=0.1)
        k.box(0.9, 10.4, 10.0, "white", x=s * 21, z=0.1)
    pins(k, lay.grid(a, h, 10, 2, 4.2, 4.2), 7.0, 1.0)
    for h in lay.DIMM_H:
        k.at(lay.DIMM_A, h, 0).box(140, 7.0, 9.4, "wblack", z=0.2, top="dimmtop")
        for s in (-1, 1):
            k.at(lay.DIMM_A + s * 70.6, h, 0).box(6.0, 7.6, 14.0, "wblack", z=0.2)
            k.box(4.4, 5.0, 22.0, "ivory", x=s * 3.0, z=2.0)
    k.at(*lay.RISER, 0).box(84.8, 8.8, 11.4, "pci", z=0.2, top="pci")
    a, h = lay.SLOT  # the processor plugs in from the side and lies over the board
    k.at(a, h, 0).box(134, 11, 20, "wblack", z=0.2)
    k.box(126, 0.1, 4.0, "shadow", y=-5.5, z=11.4)
    for x in (100.0, 232.0):  # posts that carry its outer edge
        k.at(x, h - 62, 0).tube([(3.0, 0.1), (3.0, 5.0), (2.4, 5.4)], "wblack", "z", 12)
    a, h = lay.BATTERY
    k.at(a, h, 0).box(23, 8, 1.4, "wblack", z=0.2)
    k.box(5, 3.0, 6.4, "steel", x=11.4, z=0.2)
    for a, h in lay.HOLES:
        k.at(a, h, 0).tube([(3.6, 0.05), (3.6, 0.8), (3.0, 2.0), (2.2, 2.5)], "crystal", "z", 14)
        for x, y in ((0.7, 3.4), (3.4, 0.7)):
            k.box(x, y, 0.05, "shadow", z=2.52)
    return k.make("bits_board", m["inside"])


def battery(m, arts):
    k = Kit(arts, MAIN)
    k.at(*lay.BATTERY, 0).tube([(9.2, 1.8), (10.0, 2.0), (10.0, 4.6), (9.7, 4.9)], "steel", "z", 24)
    k.coin(9.6, 4.93, "cell", 24)
    return k.make("bits_cell", m["inside"])


def processor(m, arts):
    """Pentium II cartridge lying over the board, with fins and a fan on its outer side. Size of the cartridge 140 x 62 x 16.5 mm."""
    k = Kit(arts, MAIN)
    a, h = lay.SLOT
    y = h - 5.6 - 3.0 - 31
    k.at(a, y, 5.6).box(140, 62, 16.5, "shell", taper=0.8, floor=True)
    k.box(126, 7.0, 1.6, "wgreen", y=33.5, z=6.6, floor=True)
    k.box(128, 56, 3.0, "alu", z=16.4)
    for i in range(32):
        k.box(1.2, 56, 15.0, "alu", x=(i - 15.5) * 4.05, z=19.4)
    k.at(a, y, 5.6 + 34.6).fan(52, 9.0, 24.0, 12.0, 7, 1)
    return k.make("bits_cpu", m["inside"])


def memory(m, arts):
    """The one module of 64 MB in the outer socket."""
    k = Kit(arts, MAIN)
    k.at(lay.DIMM_A, lay.DIMM_H[1], 3.4, 0, 0, 90)
    base = k.m.copy()
    for s in (1, -1):
        k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
        k.label("dimm", 133.4, 31.8, y=15.9, z=0.65)
        for j in range(8 if s > 0 else 0):
            k.box(10.2, 22.0, 1.1, "chip", -66.7 + 13 + 14.6 * j + (3.4 if j > 3 else 0), 16.2, 0.7, taper=0.1)
    k.m = base
    k.box(133.4, 31.8, 1.27, "edge", 0, 15.9, -0.635)
    return k.make("bits_ram", m["inside"])


def riser(m, arts):
    k = Kit(arts, RISER)
    u0, v0, u1, v1 = lay.RISER_BOX
    s, (a, b) = lay.SHOULDER, lay.EDGE
    sheet(k, "riser", [(u0, v0), (u1, v0), (u1, s), (b, s), (b, v1), (a, v1), (a, s), (u0, s)], lay.RISER_BOX, "edge")
    for v in lay.CARD_SLOTS:
        k.at(lay.SLOT_U, v, 0).box(84.8, 9.4, 11.4, "pci", z=0.2, top="pci")
    return k.make("bits_riser", m["inside"])
