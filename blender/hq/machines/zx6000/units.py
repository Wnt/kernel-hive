"""Modules inside the zx6000: card cage with its riser and graphics card, disks and their backplane, DVD drive, power supplies, fans,
air cover, lamp board, cables. Tower frame: x to the right, front at -y, z up; most of it is drawn in the frame a = -y, b = z, c = -x.
Sizes read off photographs of an open zx6000 (Commons, 31 to 34, 46, 47, 50, 52, 53). Depths across the tower are ESTIMATES."""

import math

from machines.gateway import boards as gateway_boards
from machines.zx6000 import layout as lay
from machines.dc5800.units import bx, pic
from machines.dl380g9.board import FACING_FRONT, FACING_REAR
from machines.zx6000.board import A, B, Kit
from machines.zx6000.front import CARRIERS

UNDER = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # board seen from below: a = -y, b = -x, parts hang down


def tray(k, a0, a1, b0, b1, c0, c1, col, t=1.0, open_=()):
    """Folded box: floor at c1 (towards the viewer) and four walls, those named in `open_` left out."""
    bx(k, a0, a1, b0, b1, c1 - t, c1, col)
    for n, w in (
        ("rear", (a0, a0 + t, b0, b1)),
        ("front", (a1 - t, a1, b0, b1)),
        ("low", (a0, a1, b0, b0 + t)),
        ("high", (a0, a1, b1 - t, b1)),
    ):
        if n not in open_:
            bx(k, *w, c0, c1 - t, col)


CAGE = (-309.0, 42.0, 39.6, 167.0)


# --- card cage ---------------------------------------------------------------------------------------------------


def cage(m, arts):
    k = Kit(arts)
    a0, a1, b0, b1 = CAGE
    bx(k, a0, -73, b1 - 1, b1, -39, 40.4, "sheet")  # wall behind the riser, open where its plug comes through
    bx(k, 33, a1, b1 - 1, b1, -39, 40.4, "sheet")
    bx(k, -73, 33, b1 - 1, b1, 16, 40.4, "sheet")
    bx(k, -130, -80, b1, b1 + 1.0, 8, 34, "lavender")  # lever that lifts the cage off its plug
    bx(k, a0, a1, b0, b0 + 1, -39, 40.4, "sheet")
    bx(k, a1 - 1, a1, b0, b0 + 14, -39, 40.4, "sheet")  # front wall: three bars, open between
    for c in (-39, -18, 4, 26):
        bx(k, a1 - 1, a1, b0 + 14, b1, c, c + 8, "sheet")
    r = riser(arts)
    return [q.make("bits_cage", m["inside"]) for q in (k, r)]


def cage_side(m, arts):
    """The hinged side of the cage with HP's instructions on it."""
    k = Kit(arts)
    a0, a1, b0, b1 = CAGE
    bx(k, a0, a1, b0, b1, 40.4, 41.4, "sheet")
    pic(k, "cagelabel", (-143, 102.5, 41.46), A, B, 326, 121)
    # lavender pull with its finger hole
    bx(k, -122, -64, 133, 168, 41.5, 43.2, "lavender")
    k.at(-93, 154, 43.2).tube([(12.4, 0), (12.4, 0.6), (10.4, 0.6), (10.4, 0.05, "dark"), (0.3, 0.05)], "lavd", "z", 28)
    bx(k, -198.5, -191.5, 44, 104, 41.48, 41.6, "redpcb")
    bx(k, 6, 32, 154, 163, 41.5, 42.4, "steel")
    return [k.make("bits_cageside", m["inside"])]


def riser(arts):
    """The board under the cage's roof, its slots looking down."""
    r = Kit(arts, (0, 0, lay.RISER_Z), UNDER)
    x0, y0, x1, y1 = lay.RISER_BOX
    gateway_boards.sheet(r, "riser", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lay.RISER_BOX, "edge")
    for a, b in lay.PCI:
        r.at(a, b, 0).box(130, 8.4, 11, "ivory", z=0.1, top="s:pci")
    r.at(*lay.AGP, 0).box(78, 8, 11, "brown", z=0.1, top="s:agp")
    for a, b in ((-138, -14), (-122, 14), (-96, -16)):
        r.at(a, b, 0).box(20, 20, 2.4, "plum", z=0.1, top="agilent")
    x, _, w, _ = lay.RISER
    r.at(x, -30, -1.8).box(w - 12, 15, 9, "wblack", z=-9)
    return r


def card(m, arts):
    """The graphics card: red board, its parts turned to the system board, black cooler with a small fan."""
    c, t = lay.AGP[1], 1.6
    a0, a1, b0, b1 = -304.0, -126.0, 73.0, 149.0
    k = Kit(arts)
    bx(k, a0, a1, b0, b1 - 5, c - t, c, "redpcb")
    pic(k, "card", ((a0 + a1) / 2, (b0 + b1) / 2, c - t - 0.06), (-1, 0, 0), B, a1 - a0, b1 - b0)
    r = Kit(arts, (-(c - t), 0, 0), ((0, 0, 1), (1, 0, 0), (0, 1, 0)))  # parts face +x; a = y
    y0 = -(a0 + a1) / 2
    r.at(y0 + 4, 108, 0).box(52, 50, 3, "sinkb", z=1.8, floor=True)
    for i in range(12):
        for s in (-1, 1):
            r.at(y0 + 4 - 23.6 + i * 4.3, 108 + s * 21.6, 4.8).box(1.4, 6.4, 8.6, "sinkb")
    r.at(y0 + 4, 108, 4.8).fan(36, 9, 16.6, 8, 9, 1, 0, "sinkb")
    r.at(y0 + 4, 108, 4.8).coin(7.8, 9.3, "atifan", 20)
    for a, b in (
        (30, 88),
        (42, 88),
        (54, 90),
        (30, 128),
        (44, 130),
        (60, 130),
        (-52, 86),
        (-64, 88),
        (-76, 92),
        (-56, 132),
        (-72, 132),
    ):
        r.at(y0 + a, b, 0).tube([(4, 0), (4, 8.4), (3.4, 9)], "alu", "z", 12)
        r.tube([(3.4, 9), (0.3, 9)], "alu", "z", 12)
    for i in range(8):
        r.at(y0 - 34 + (i % 4) * 22 + (26 if i % 4 > 1 else 0), 86 + 44 * (i // 4), 0).box(12, 9, 1.4, "chip", z=0.1)
    r.at(y0 + 62, 108, 0).box(38, 32, 5, "wblack", z=0.4)  # small board with a bright cover next to the sockets
    r.box(36, 30, 1.6, "tin", z=5.4)
    r.box(16, 24, 0.05, "labelw", z=7.02)
    return [k.make("bits_card", m["inside"]), r.make("bits_card", m["inside"])]


# --- disks and drives --------------------------------------------------------------------------------------------


def disk(m, arts, i):
    """3.5-inch SCSI disk in its black carrier, behind the closed model's face. i = 0 is SCSI 0, on the right."""
    x = CARRIERS[2 - i]
    k = Kit(arts, (x, 0, 0))
    a0, a1, b0, b1 = 162.0, 308.0, 53.6, 155.2
    bx(k, a0, a1, b0, b1, -12.0, 9.4, "disk")
    bx(k, a0 + 4, a1 - 4, b0 + 3, b1 - 3, 9.4, 11.6, "tin")
    for a, b in (
        (a0 + 8, b0 + 8),
        (a0 + 8, b1 - 8),
        (a1 - 8, b0 + 8),
        (a1 - 8, b1 - 8),
        (a0 + 70, b0 + 7),
        (a0 + 70, b1 - 7),
        (a1 - 26, b0 + 22),
    ):
        k.at(a, b, 11.6).screw(2.8, 0, 0.9)
    pic(k, "disk", (a0 + 74, (b0 + b1) / 2, 11.66), (0, -1, 0), A, 62, 96)
    for b in (b0 - 1.8, b1):
        bx(k, a0 - 4, a1 + 6, b, b + 1.8, -12.4, 12.0, "diskblack")
    bx(k, a1, a1 + 12, b0 - 1.6, b1 + 1.6, -12.2, 11.4, "diskblack")
    for j in range(10):  # bright springs across the front of the carrier
        b = b0 + 2 + 10.0 * j
        bx(k, a1 + 1.4, a1 + 10.6, b, b + 7.6, 11.4, 12.2, "alu")
    k.at(a0 - 3, 104, -8).box(6, 56, 8, "black")
    return [k.make("bits_disk", m["inside"])]


def backplane(m, arts):
    y = -140.0
    box = (-42, 44, 42, 166)
    pts = [(-41.5, 45), (41, 45), (41, 165), (-41.5, 165)]
    r = Kit(arts, (0, y, 0), FACING_REAR)
    gateway_boards.sheet(r, "bp", pts, box, "edge")
    r.at(-2, 120, 0).box(12, 62, 9, "black", z=0.1, top=None)
    r.box(5, 56, 0.05, "dark", z=9.12)
    r.at(24, 64, 0).box(10, 22, 11, "nylon", z=0.1)
    pic(r, "chanb", (22, 104, 0.08), (0, -1, 0), A, 30, 7)
    f = Kit(arts, (0, y - 1.7, 0), FACING_FRONT)
    for x in CARRIERS:
        f.at(x + 4, 104, 0).box(8, 58, 9, "black", z=0.1)
        f.box(3, 52, 0.05, "gilt", z=9.12)
    return [q.make("bits_bp", m["inside"]) for q in (r, f)]


def optical(m, arts):
    """Slim DVD drive in its frame; the yellow strip shows once the front is off."""
    k = Kit(arts)
    a0, a1, b0, b1 = 196.0, 316.0, 325.0, 456.0
    bx(k, a0, a1, b0, b1, 22.6, 39.4, "sheet")
    pic(k, "dvdlabel", ((a0 + a1) / 2 - 2, (b0 + b1) / 2 + 2, 39.46), A, B, 76, 51)
    bx(k, a0 - 6, a0, b0 + 60, b1 - 2, 24, 34, "sheet")
    pic(k, "dvdstrip", (a1 + 7.5, (b0 + b1) / 2, 39.3), A, B, 16, 120)
    bx(k, a1, a1 + 15.4, b0 + 5.5, b1 - 5.5, 38.4, 39.2, "yellow")
    bx(k, a1, a1 + 9, b0 + 2, b1 - 2, 23.4, 36, "wblack")
    return [k.make("bits_dvd", m["inside"])]


def supply(m, arts, upper):
    """650 W supply: plain steel box, a step at the rear with the plug, six-sided air holes."""
    z0, z1 = (319.6, 449.8) if upper else (185.6, 311.0)
    k = Kit(arts)
    a0, a1 = 158.0, 303.0
    bx(k, a0 + 34, a1, z0, z1, -33, 15, "sheet")
    bx(k, a0, a0 + 34, z0, z1, -33, 0, "sheet")
    mid, w = (z0 + z1) / 2, z1 - z0
    pic(k, "mesh2", (a0 + 17, mid, 0.06), (0, -1, 0), A, w - 3, 31)
    pic(k, "mesh2", (a0 - 0.06, mid, -16.5), (0, -1, 0), (0, 0, 1), w - 3, 31)
    bx(k, a0 + 31.4, a0 + 34, mid - 38, mid + 38, 2.0, 12, "black")
    for i in range(9):
        bx(
            k,
            a0 + 30.8,
            a0 + 31.6,
            mid - 32 + 7.4 * i,
            mid - 30.4 + 7.4 * i,
            3.4,
            10.6,
            "gilt" if i not in (3, 4) else "dark",
        )
    pic(k, "psutag", (a0 + 92, mid, 15.06), (0, -1, 0), A, 66, 38)
    for a, b in ((a0 + 44, z0 + 12), (a0 + 44, z1 - 12), (a1 - 24, z0 + 12), (a1 - 24, z1 - 12)):
        k.at(a, b, 15).screw(3.0, 0, 1.0)
    for i in range(7):  # contact springs along the front edge
        bx(k, a1 - 10, a1 - 3, z0 + 9 + 16.4 * i, z0 + 14 + 16.4 * i, 15, 15.8, "brass")
    return [k.make("bits_psu", m["inside"])]


def lamps(m, arts):
    """Green board of the lamps and the power key, behind the front strip."""
    k = Kit(arts, (-25.0, 0, 0))
    x0, y0, x1, y1 = lay.STATUS
    gateway_boards.sheet(k, "status", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lay.STATUS, "edge")
    pic(k, "statustag", (x0 + 5, 252, 0.08), (0, 1, 0), (-1, 0, 0), 26, 7)
    for b in (204.9, 214.9, 225.0, 235.2, 250.2, 265.6, 307.2):
        k.at(x1 - 3, b, 0).box(6, 4.4, 4, "nylon", z=0.1)
    k.at(x1 - 5, 291.6, 0).box(9, 9, 6, "wblack", z=0.1)
    k.at(x0 + 7, 298, 0).box(8, 24, 5, "wblack", z=0.1)
    k.at(x0 + 24, 184, 0).tube([(7.6, 0), (7.6, 6), (2.4, 6.2), (2.4, 5, "dark"), (0.3, 5)], "wblack", "z", 20)
    for b in (190, 240, 282):
        k.at(x0 + 13, b, 0).box(9, 6, 1.8, "chip", z=0.1)
    for a, b in ((x0 + 5, 175), (x0 + 5, 311), (x0 + 5, 225)):
        k.at(a, b, 0).screw(3.2, 0, 1.4)
    return [k.make("bits_lamps", m["inside"])]


# --- air ----------------------------------------------------------------------------------------------------------


def fan(out, arts, a, b, size=80.0, x=-2.0):
    k = Kit(arts, (x, -a, b), FACING_REAR)
    k.at().fan(size - 2, 25, size / 2 - 3, 18, 7, 1, 0, "fan")
    for i in range(3):
        t = math.tau * i / 3 + 0.4
        k.wire(
            [
                (17 * math.cos(t), 17 * math.sin(t), 0.6),
                ((size / 2 - 2) * math.cos(t), (size / 2 - 2) * math.sin(t), 0.6),
            ],
            1.2,
            "fan",
            4,
        )
    n = len(out.v)
    out.v += k.v
    out.f += [[n + i for i in f] for f in k.f]
    out.t += k.t


def grip(k, a, b, c=41.6):
    """Lavender clip that holds the plug of a fan."""
    k.at(a, b, c).box(21, 15, 2.2, "lavender")
    k.box(11, 8, 0.05, "dark", z=2.22)
    for i, col in enumerate(("wred", "wyellow", "wblack")):
        k.box(2.0, 7, 0.4, col, x=(i - 1) * 3.0, z=2.3)


def fans_cpu(m, arts):
    """Fans 1A and 1B, side by side, with the steel duct that leads their air to the processors."""
    k = Kit(arts)
    for b in (416.0, 335.0):
        fan(k, arts, 134, b)
    for b0, b1, b2 in ((376.5, 455, "fan1a"), (296, 375.5, "fan1b")):
        a0 = 37.0
        tray(k, a0, 107, b0, b1, -36, 41.4, "sheet", 1.0, ("rear", "front"))
        pic(k, b2, (a0 + 48, (b0 + b1) / 2 + 8, 41.46), A, B, 26, 24)
        grip(k, a0 + 36, b0 + 11)
    bx(k, 134.4, 140, 297, 455, 34, 41.6, "lavender")
    bx(k, 134.4, 137, 297, 455, -38, -30, "lavender")
    for b in (298, 374, 453):
        bx(k, 134.4, 138, b - 1.6, b + 1.6, -30, 34, "lavender")
    return [k.make("bits_fan1", m["inside"])]


def fan_memory(m, arts):
    k = Kit(arts)
    fan(k, arts, 134, 232)
    bx(k, 134.4, 140, 192, 272, 34, 41.6, "lavender")
    for b in (193, 271):
        bx(k, 134.4, 138, b - 1.6, b + 1.6, -34, 34, "lavender")
    grip(k, 118, 182, 38)
    return [k.make("bits_fan2", m["inside"])]


def fan_cards(m, arts):
    k = Kit(arts)
    fan(k, arts, 112, 104)
    a0, a1, b0, b1 = 52.0, 86.0, 62.0, 160.0
    tray(k, a0, a1 + 28, b0, b1 - 14, 34, 42.2, "lavender", 2.0)
    bx(k, a0 + 34, a1 + 28, b1 - 14, b1, 38, 42.2, "lavender")
    grip(k, a0 + 16, b1 - 7, 38)
    pic(k, "statustag", (a1 + 22, 86, 42.26), (0, 1, 0), (-1, 0, 0), 26, 7)
    # the arrow and the curved arrow pressed into it
    k.at()
    k.wire([(74, 112, 42.6), (74, 96, 42.6)], 1.0, "lavd", 4)
    k.wire([(69, 107, 42.6), (74, 112, 42.6), (79, 107, 42.6)], 1.0, "lavd", 4)
    k.wire(
        [(74 + 7 * math.cos(t), 80 + 7 * math.sin(t), 42.6) for t in (0.6 + 0.5 * i for i in range(10))], 1.0, "lavd", 4
    )
    return [k.make("bits_fan3", m["inside"])]


def air_cover(m, arts):
    """Lavender hood over the processors, open at both ends, with a ramp to the rear over the power pods."""
    k = Kit(arts)
    a0, a1, b0, b1, c = -148.0, 35.0, 297.0, 450.6, 41.4
    tray(k, a0, a1, b0, b1, -20, c, "lavender", 1.6, ("rear", "front"))
    k.at()
    q = [(a0, b0 + 4, c - 0.2), (a0, b1 - 2, c - 0.2), (a0 - 66, b1 - 2, c - 26), (a0 - 66, b0 + 26, c - 26)]
    k.poly(k_ids(k, q)[::-1], "film")
    k.poly(k_ids(k, [(x, y, z - 1.2) for x, y, z in q]), "lavd")
    pic(k, "coverlabel", (-58, 378, c + 0.06), A, B, 152, 118)
    k.at(-75, 387, c + 0.08).tube(
        [(14.6, 0), (14.6, 1.0), (12.0, 1.0), (12.0, 0.1, "dark"), (0.3, 0.1)], "lavender", "z", 30
    )
    return [k.make("bits_air", m["inside"])]


def k_ids(k, pts):
    n = k._add(pts)
    return [n + i for i in range(len(pts))]


# --- cables -------------------------------------------------------------------------------------------------------


def cable_drive(m, arts):
    """Black braided lead from the DVD drive to the system board."""
    k = Kit(arts)
    path = [
        (178, 440, 31),
        (166, 420, 38),
        (160, 380, 40.6),
        (158, 330, 41),
        (146, 298, 40),
        (120, 285.4, 37),
        (70, 281, 34),
        (20, 283, 32),
        (-60, 287, 30),
        (-120, 289, 22),
        (-160, 290, 8),
        (-188, 296, -20),
    ]
    k.lead(path, 4.2, "sleeve", 8, 5)
    k.at(184, 422, 24).box(9, 62, 9, "brown")
    k.at(-194, 297.3, -29.4).box(56, 8, 9, "wblack")
    return [k.make("bits_cable1", m["inside"])]


def cable_power(m, arts):
    """Red and black power leads across the board, and the thick bunch to its main plug."""
    k = Kit(arts)
    for i in range(10):
        t = math.tau * i / 10
        d, e = 3.4 * math.cos(t), 3.4 * math.sin(t)
        k.lead(
            [
                (150, 268 + d, 26 + e),
                (112, 279 + d, 27 + e),
                (60, 268 + e, 24 + d),
                (0, 271 + d, 22 + e),
                (-70, 276 + d, 20 + e),
                (-128, 278 + e, 12 + d),
                (-176, 281 + d, 2 + e),
                (-200, 292 + e, -2 + d),
            ],
            1.05,
            "wred" if i % 2 else "wblack",
            4,
            4,
        )
    x, y, w, *_ = lay.HEADERS[0]
    for i in range(12):
        col = ("wyellow", "wblack", "wpurple", "wblack")[i % 4]
        q = x + (i - 5.5) * w * 0.075
        k.lead(
            [
                (q, y, -26),
                (q, y + 0.4, -12),
                (q + 6, y - 6, -1 + i % 3),
                (96, 283 + (i % 4) * 1.4, 12 + i % 3 * 2),
                (150, 272 + i % 4, 14 + i % 3 * 2),
            ],
            1.0,
            col,
            4,
            4,
        )
    k.at(x, y, -26).box(w - 2, 9, 7, "nylon")
    return [k.make("bits_cable2", m["inside"])]


# --- what stays -----------------------------------------------------------------------------------------------------


def case(m, arts):
    """Sheets of the box that the shut machine hides."""
    k = Kit(arts)
    s = "sheet"
    bx(k, -316, -78, 168.6, 169.6, -30, 38, s)  # floor of the board's room, open where the card cage plugs in
    bx(k, 124, 146, 168.6, 169.6, -30, 38, s)
    bx(k, 146, 326, 168.0, 169.0, -42, 42, s)
    bx(k, 188, 316, 171, 458, 17.4, 18.4, s)  # sheet between the supplies and the drive
    bx(k, 158, 316, 314.4, 315.4, -42, 17.4, s)
    for b0, b1 in ((170, 189), (273, 295)):  # sheet round the fans
        bx(k, 141, 142, b0, b1, -42, 40, s)
    bx(k, 150, 320, 160.4, 166.6, 40.6, 41.6, s)
    bx(k, 150, 320, 42, 48, 40.6, 41.6, s)
    pic(k, "cagetop", (236, 104, 41.0), A, B, 170, 112)
    bx(k, 151, 321, 48, 160.4, 40.2, 40.9, s)
    k.at(262, 98, 41.06).tube([(15, 0), (14.6, 0.8), (0.3, 0.8)], "wblack", "z", 28)
    return [k.make("bits_case", m["inside"])]


def inlets(m, arts):
    """The two power connectors behind the rear wall with their leads."""
    k = Kit(arts)
    for z in (429.3, 393.0):
        bx(k, -325, -288, z - 15, z + 15, 7.4, 33.6, "tin")
        pic(k, "cabtag", (-306, z, 33.66), A, B, 20, 11)
        bx(k, -288, -280, z - 9, z + 9, 13, 28, "wblack")
        k.at().lead(
            [
                (-280, z, 20),
                (-270, z + 4, 20),
                (-262, 448, 0),
                (-250, 455, -30),
                (-160, 456, -34),
                (0, 456, -34),
                (150, 456, -34),
            ],
            2.6,
            "wblack",
            6,
            4,
        )
    return [k.make("bits_inlets", m["inside"])]
