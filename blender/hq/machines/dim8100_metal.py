"""Sheet metal, power supply, cooling, drives and cables inside the Dell Dimension 8100, in the tower's own frame.
Places are in dim8100_layout.py; sources: dim8100.sources.md, "Inside"."""

import math

from machines import dim8100_layout as lay
from machines import ibm5160_boards as kits

FAN = (-16.2, 215.1)
CD_TOP = (401.0, 351.5)
MOLEX = ((-50, 183, 371.5), (-50, 183, 322.0), (-62, 160, 164.5))


# --- chassis --------------------------------------------------------------------------------


def chassis(k):
    y0, y1 = 8.0, 412.0
    # bottom: the art runs front to the right, right-hand wall up
    k.bx(-92.5, 92.5, y0, y1, 1.0, 2.0, "zinc", zp=None)
    k.quad([(-92.5, y1, 2), (-92.5, y0, 2), (92.5, y0, 2), (92.5, y1, 2)], "floor")
    k.bx(95.5, 96.5, y0, y1, 2, 438, "zinc")
    # top: its left rear quarter belongs to the power supply
    k.bx(-92.5, 92.5, y0, 197, 437.5, 438.5, "zinc")
    k.bx(-86, 1.0, 197, 262, 437.5, 438.5, "zinc")
    k.bx(1.0, 92.5, 197, y1, 437.5, 438.5, "zinc")
    k.bx(-94, -88, y0, 197, 433, 437, "zinc")
    k.bx(0.6, 1.6, 263, 410, 428, 437.5, "zinc")
    k.bx(-95, -94, 10, 24, 3, 436, "zinc")  # upright at the front, with the slots for the cover's hooks
    k.bx(-94, -80, 9, 10, 3, 256, "zinc")
    for z in (34, 96, 190, 330):
        k.bx(-95.2, -94.9, 13, 18, z, z + 16, "black")
    for y in (70, 145, 220, 300, 380):
        k.bx(-94.2, -88, y, y + 11, 6, 6.6, "black")
    k.bx(-20, 20, 9, 32, 438.5, 441, "wgreen")  # release tab of the front panel
    k.bx(-14, 14, 9, 13, 441, 442, "wgreen")
    # drive cage
    c0, c1, z0, z1 = lay.CAGE
    k.bx(-79, -78, c0, c1, z0, z1, "zinc", xn="cage")
    k.bx(78, 79, c0, c1, z0, z1, "zinc")
    k.bx(-78, 78, c0, c1, 406.4, 407.4, "zinc")
    k.bx(-78, 78, c0, c1, z0, z0 + 1, "zinc")
    k.bx(-86, -79, c0, c1 - 20, z1 - 1, z1, "zinc")
    k.bx(79, 95.5, c0, c1, z0, z0 + 1, "zinc")
    # nylon stand-offs of the system board and pressed ribs on the right-hand wall
    for z in (28, 178, 378):
        for y in (176, 270, 380):
            for s in (0,):
                k.at(95.5, y, z + s, 0, -90).tube([(4.5, 0), (3.2, 2.4), (3.2, 6.6)], "zincdark", "z", 10)
    k.at()
    for z in (60, 150, 300):
        k.bx(94.6, 95.5, 24, 140, z, z + 9, "zinc")
    # spare drive rails kept in the lower front corner
    for i in range(4):
        z = 24 + i * 29
        k.bx(-86, 30, 12, 15, z, z + 21, "black")
        k.bx(-86, 30, 15, 34, z + 9, z + 12, "black")
        for x in (-82, -34, 14):
            k.bx(x, x + 12, 15, 29, z, z + 21, "black", yn=None)
    # clips that hold the fan, seat of the duct
    fx, fz = FAN
    for s in (-1, 1):
        k.bx(fx - 14, fx + 14, 386, 411, fz + s * 48.6 - 1, fz + s * 48.6 + 1, "zinc")


# --- power supply -----------------------------------------------------------------------------


def supply(k):
    x0, x1, y0, y1, z0, z1 = lay.PSU_BOX
    k.bx(x0, x1, y0, y1, z0, z1, "psu")
    py0, py1, pz0, pz1 = lay.PSU_PLATE
    k.bx(-96.4, -95.4, py0, py1, pz0, pz1, "zinc", xn="psu_plate")
    k.bx(-95.4, -90, py1 - 1, py1, pz0, pz1, "zinc")
    k.bx(-95.4, -88, py0, py1, pz0, pz0 + 1, "zinc")
    k.bx(-92.5, 0.5, 263, y1, 437.5, 438.5, "zinc")
    k.bx(-95.4, -88, 198, y1, 432, 437.5, "zinc")
    k.bx(-0.5, 0.5, 263, y1, z1 - 4, 437.5, "zinc")
    # front of the box: field of slits, the bush of the leads
    for i in range(9):
        k.bx(-82 + 0, -46, y0 - 0.15, y0, 292 + 8 * i, 295.4 + 8 * i, "black")
    k.bx(-40, -14, y0 - 2, y0, 340, 366, "black")
    k.bx(x1, x1 + 0.3, 300, 380, 306, 352, "psu", xp="psu_label")
    for y, z in ((276, 281), (276, 423), (405, 281), (405, 423)):
        k.at(x1, y, z, 0, 90).tube([(3.2, 0), (3.2, 1.2), (2, 2)], "steel", "z", 10)
    k.at()
    for i in range(12):  # slits towards the system board
        k.bx(x1, x1 + 0.15, 290 + 9 * i, 294 + 9 * i, 368, 416, "black")
    k.bx(x0 + 2, x1 - 2, y0 + 0.4, y1 - 0.4, z0 - 0.3, z0, "psu")


# --- cooling ----------------------------------------------------------------------------------


def duct(k):
    """Green moulding from the fan over the cooler: curved outer wall, two flat sides, a low lip in front."""
    z0, z1 = lay.DUCT_Z
    pts = []
    for q in kits.smooth([(x, y, 0) for y, x in lay.DUCT], 5):
        pts.append((q.x, q.y))
    t = 2.0
    inner = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        inner.append((x - dy / n * t, y + dx / n * t))
    cx, cy = 0, 340
    if math.dist(inner[3], (cx, cy)) > math.dist(pts[3], (cx, cy)):
        inner = [(2 * p[0] - q[0], 2 * p[1] - q[1]) for p, q in zip(pts, inner, strict=True)]
    for ring, turned in ((pts, False), (inner, True)):
        n = k._add([(x, y, z) for x, y in ring for z in (z0, z1)])
        for i in range(len(ring) - 1):
            f = [n + 2 * i, n + 2 * i + 2, n + 2 * i + 3, n + 2 * i + 1]
            k.poly(f[::-1] if turned else f, "duct")
    # upper and lower side with a waist towards the board
    side = [*pts, (28, 300), (28, 384)]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(side, side[1:] + side[:1], strict=True)) > 0:
        side.reverse()
    for z, th in ((z0, t), (z1 - t, t)):
        n = k._add([(x, y, z) for x, y in side] + [(x, y, z + th) for x, y in side])
        m = len(side)
        k.poly([n + i for i in range(m)], "duct")
        k.poly([n + m + i for i in reversed(range(m))], "duct")
        for i in range(m):
            j = (i + 1) % m
            k.poly([n + i, n + m + i, n + m + j, n + j], "duct")
    k.bx(-34, 18, 244, 271, z0, z0 + 30, "duct", yp=None, xp=None)  # low lip that takes in cool air
    k.bx(-74, -64, 372, 385, 204, 226, "black")  # catch
    k.bx(-68, -64, 340, 384, z0 + 4, z0 + 9, "duct")


def fan(k):
    cx, cz = FAN
    y0, y1 = 387.0, 410.0
    r, h, n = 43.0, 46.0, 32
    ring = [(math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    square = [(c / max(abs(c), abs(s)) * h, s / max(abs(c), abs(s)) * h) for c, s in ring]
    rows = []
    for y in (y0, y1):
        rows.append(
            (k._add([(cx + r * c, y, cz + r * s) for c, s in ring]), k._add([(cx + a, y, cz + b) for a, b in square]))
        )
    for i in range(n):
        j = (i + 1) % n
        (a, b), (c, d) = rows
        k.poly([a + i, b + i, b + j, a + j][::-1], "black")
        k.poly([c + i, d + i, d + j, c + j], "black")
        k.poly([a + i, a + j, c + j, c + i][::-1], "black")
        k.poly([b + i, b + j, d + j, d + i], "black")
    k.at(cx, y0 + 3, cz).tube([(18, 0, "black"), (18, 16), (14, 17.5)], "chip", "y", 24)
    for i in range(7):  # blades set at an angle
        t = 2 * math.pi * i / 7
        rows = []
        for rad, dt in ((17, 0.34), (41, 0.26)):
            rows.append([(rad * math.cos(t + s * dt), 10 + s * 6, rad * math.sin(t + s * dt)) for s in (-1, 1)])
        q = k._add([rows[0][0], rows[1][0], rows[1][1], rows[0][1]])
        k.poly([q, q + 1, q + 2, q + 3], "chip")
        q = k._add([rows[0][0], rows[1][0], rows[1][1], rows[0][1]])
        k.poly([q + 3, q + 2, q + 1, q], "chip")
    for i in range(4):  # struts and the plate with the label at the rear
        a = math.radians(45 + 90 * i)
        k.at().wire(
            [
                (cx + 16 * math.cos(a), y1 - 2, cz + 16 * math.sin(a)),
                (cx + 44 * math.cos(a), y1 - 2, cz + 44 * math.sin(a)),
            ],
            2.4,
            "black",
            6,
        )
    k.at(cx, y1 - 5, cz).tube([(19, 0), (19, 4.6)], "black", "y", 24)
    u0, v0, u1, v1 = k.rects["fan_label"][0]
    p = [(17 * math.cos(-t), 17 * math.sin(-t)) for t in (2 * math.pi * i / 28 for i in range(28))]
    q = k._add([(a, 4.7, b) for a, b in p])
    k.poly(
        [q + i for i in range(28)][::-1],
        [((u0 + u1) / 2 - a / 36 * (u1 - u0), (v0 + v1) / 2 + b / 36 * (v1 - v0)) for a, b in p][::-1],
    )
    k.at().twist(
        [(cx + 40, 390, cz + 42), (44, 389, 268), (62, 386, 284), (74, 380, 296)], 0.75, ("wred", "white", "wblack")
    )
    k.bx(72, 80, 376, 384, 294, 302, "nylon")


# --- drives -----------------------------------------------------------------------------------


def optical(k, top, label):
    z0, z1 = top - 41.0, top
    k.bx(-73, 73, -7, 182, z0, z1, "lid", yp="cd_rear")
    k.bx(-68, 68, -7.6, -7, z0 + 18, z0 + 41, "black")  # what shows round the tray's door
    k.bx(-73.4, 73.4, 6, 176, z1 - 3, z1 + 0.3, "lid")
    k.quad([(-56, 8, z1 + 0.4), (56, 8, z1 + 0.4), (56, 70, z1 + 0.4), (-56, 70, z1 + 0.4)], label)
    k.quad([(-31, 112, z1 + 0.4), (31, 112, z1 + 0.4), (31, 150, z1 + 0.4), (-31, 150, z1 + 0.4)], "laser")
    k.bx(-66, 66, 4, 174, z0 - 0.4, z0, "zincdark")
    for s in (-1, 1):  # black rails the drive slides on
        x = sorted((s * 73.4, s * 77.0))
        k.bx(*x, 4, 142, z0 + 9, z0 + 15, "black")
        for y in (32, 111):
            k.at(s * 77.0, y, z0 + 12, 0, 90 * s).tube([(2.6, 0), (2.6, 0.5), (1.6, 1)], "steel", "z", 8)
        k.at()


def floppy(k):
    k.bx(-50.8, 50.8, -5, 130, 410.6, 435.6, "lid")
    k.bx(-46, 46, 6, 126, 435.6, 436.2, "crystal")
    k.bx(-22, 24, 130, 136, 414, 421, "black")
    k.bx(-46, -30, 130, 135, 414, 421, "nylon")
    k.bx(-48, 48, 20, 128, 410.0, 410.6, "pcbg")
    k.at(8, 74, 410, 0, 180).tube([(17, 0), (17, 0.8), (6, 1.0)], "steel", "z", 24)
    k.at()


def hanger(k):
    y0, y1, z0, z1 = lay.HANGER
    k.bx(-85, -84, y0, y1, z0, z1, "zinc", xn="hanger")
    k.bx(-84, 26, y0, y1, z0, z0 + 1, "zinc")
    k.bx(26, 27, y0, y1, z0, 236, "zinc")
    k.bx(-84, -79, y0, y1, z1 - 1, z1, "zinc")
    # locking lever: a wire that runs across the shaped window
    f = lambda x, y: (-85.4, 145 - (x - 95) * 0.114, 247 - (y - 125) * 0.1155)  # noqa: E731
    way = [f(484, 566), f(592, 650), f(880, 650), f(988, 572)]
    for p, q in zip(way, way[1:], strict=False):
        k.wire([p, q], 0.75, "steel", 6)
    for y in (24, 116):
        for z in (165, 176, 205, 216):
            k.bx(-84, -78.8, y - 6, y + 6, z - 0.5, z + 0.5, "zinc")
    k.bx(-84, 26, 84, y1, 199, 200, "zinc")  # shelf of the empty upper place
    k.bx(-86, -85, 88, 105.5, 234, 272, "zinc")  # tongue that screws the bracket to the drive cage
    k.at(-86, 101, 256, 0, -90).tube([(3.4, 0), (3.4, 1.2), (2, 2.2)], "steel", "z", 10)
    k.at()


def disk(k):
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k.bx(x0, x1, y0, y1, z0 + 3, z1, "cast")
    k.bx(x0 + 2, x1 - 2, y0 + 3, y1 - 12, z1, z1 + 0.9, "hdblack")
    k.quad([(-58, 26, z1 + 1), (12, 26, z1 + 1), (12, 116, z1 + 1), (-58, 116, z1 + 1)], "disk_label")
    k.bx(x0 + 2, x1 - 2, y0 + 30, y1, z0 + 1.2, z0 + 2.8, "pcbg")
    k.at(-28, 72, z0 + 3, 0, 180).tube([(23, 0), (23, 2.2), (8, 2.6)], "steel", "z", 28)
    k.at()
    for x, y, w, d in ((-60, 122, 20, 20), (-30, 128, 14, 14), (-2, 122, 14, 20), (4, 96, 9, 9)):
        k.bx(x, x + w, y, y + d, z0 - 0.2, z0 + 1.2, "chip")
    k.bx(-42, 14, y1 - 6, y1 + 1.5, z0 + 3.5, z0 + 11, "black")
    k.bx(-73, -52, y1 - 6, y1 + 1.5, z0 + 3.5, z0 + 11, "nylon")
    for x in (x0, x1):
        for y in (40, 82, 142):
            s = -1 if x == x0 else 1
            k.at(x, y, z0 + 9.5, 0, 90 * s).tube([(2.2, 0), (2.2, 0.15)], "black", "z", 8)
    k.at()


def brace(k):
    """Bent bar over the upper edge of the graphics card, screwed to the frame of the slots."""
    y0, z0 = None, None
    for y1, z1 in lay.BRACE:
        if y0 is not None:
            for lo, hi, x0, x1 in ((-14, 0, -34, -33), (-1, 0, -33, -26)):
                n = k._add(
                    [
                        (x, y, z + d)
                        for y, z in ((y0, z0), (y1, z1))
                        for x, d in ((x0, lo), (x1, lo), (x1, hi), (x0, hi))
                    ]
                )
                for i in range(4):
                    j = (i + 1) % 4
                    k.poly([n + i, n + 4 + i, n + 4 + j, n + j][::-1], "zinc")
                k.poly([n, n + 1, n + 2, n + 3][::-1], "zinc")
                k.poly([n + 4, n + 5, n + 6, n + 7], "zinc")
        y0, z0 = y1, z1
    k.bx(-34, -26, 388, 389, 142, 165, "zinc")
    k.at(-34, 380, 149, 0, -90).tube([(3.6, 0), (3.6, 1.4), (2.2, 2.4)], "steel", "z", 10)
    k.at()


# --- cables -----------------------------------------------------------------------------------


def drive_cables(k):
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    z = lay.main_a(348)
    y1, y2 = (lay.Y0 + (411 - q) * 0.6425 for q in (lay.IDE[0][1], lay.IDE[1][1]))
    up = (0.75, 0, 0.66)
    for y in (y1, y2):
        k.bx(68, 77, y - 3.4, y + 3.4, z - 29, z + 29, "black")
    k.band(
        [
            ((68, y1, z), Z),
            ((44, y1 + 4, z - 2), Z),
            ((18, y1 + 14, z - 12), up),
            ((-6, y1 + 12, z - 34), (1, 0, 0.3)),
            ((-14, 172, 168), X),
            ((-14, 164, 164.6), X),
        ],
        "ribbon_red",
        50.8,
    )
    k.bx(-43, 15, 160.8, 167, 160, 169, "black")
    k.band(
        [
            ((68, y2, z), Z),
            ((40, y2 + 16, z + 2), Z),
            ((16, y2 + 38, z + 24), up),
            ((2, y2 + 40, 290), X),
            ((0, 200, 316), X),
            ((0, 196, 324), X),
            ((0, 214, 345), X),
            ((0, 206, 366), X),
            ((0, 192, 374), X),
        ],
        "ribbon",
        50.8,
    )
    for top in CD_TOP:
        k.bx(-29, 29, 183, 190, top - 34.5, top - 25, "black")
    fz, fy = lay.main_a(lay.DSKT[0]), lay.Y0 + (411 - lay.DSKT[1]) * 0.6425
    k.bx(68, 77, fy - 25, fy + 25, fz - 3.4, fz + 3.4, "black")
    k.band(
        [
            ((68, fy, fz), Y),
            ((46, fy, fz + 5), Y),
            ((24, fy - 16, fz + 26), (0.7, 0.7, 0)),
            ((4, 190, 427), X),
            ((1, 160, 424), X),
            ((1, 142, 418), X),
        ],
        "ribbon_fd",
        43,
    )
    k.bx(-22, 24, 137, 143, 413, 422, "black")
    # sound from the drive to the sound card
    k.bx(-23, -13, 324, 334, 36, 49, "black")
    k.lead(
        [
            (-18, 329, 36),
            (-30, 316, 30),
            (-58, 270, 40),
            (-52, 226, 90),
            (-30, 216, 200),
            (30, 220, 300),
            (52, 206, 366),
            (53, 190, 370),
        ],
        1.7,
        "chip",
        7,
        6,
    )
    k.bx(47, 59, 183, 192, 367, 374, "black")


def plug(k, x, y, z, w=22, h=9):
    k.bx(x - w / 2, x + w / 2, y, y + 14, z - h / 2, z + h / 2, "nylon")


def power_plugs(k):
    ends = []
    for (px, py, n), wide in zip(lay.ATX, (8, 12), strict=True):
        z, y, ln = lay.main_a(px), lay.Y0 + (411 - py) * 0.6425, n * 4.2 + 1
        k.bx(60, 75, y - ln / 2, y + ln / 2, z - 4.4, z + 4.4, "nylon")
        k.bx(64, 76, y - 4, y + 4, z + 4.4, z + 6.6, "nylon")
        ends.append(((60, y, z), wide))
    return ends


def drive_plugs(k):
    cols = ("wyellow", "wblack", "wblack", "wred")
    p = [*MOLEX]
    for x, y, z in p:
        plug(k, x, y + 1, z)
    for a, b in zip(p, p[1:], strict=False):  # the leads run on from drive to drive
        for i, c in enumerate(cols):
            d, e = (i - 1.5) * 3.4, (i - 1.5) * 4.5
            k.lead(
                [
                    (a[0] + d, a[1] + 14, a[2]),
                    (a[0] + d * 0.7 - 6, a[1] + 36 + e, a[2] - 8 - e * 0.5),
                    (b[0] + d * 0.7 - 4, b[1] + 42 + e, b[2] + 14 + e * 0.6),
                    (b[0] + d, b[1] + 14, b[2]),
                ],
                1.05,
                c,
                5,
                6,
            )
    plug(k, -38, 136, 417.5, 14, 7)
    for i, c in enumerate(cols):
        d = (i - 1.5) * 3
        k.lead(
            [
                (-38 + d * 0.8, 150, 417.5),
                (-40 + d, 176 + d, 414 - d),
                (-46 + d, 214 + d, 398 - d),
                (p[0][0] + d, p[0][1] + 14, p[0][2]),
            ],
            0.95,
            c,
            5,
            6,
        )


def cell(k):
    """Coin cell of the clock, in its holder on the system board."""
    a, h = lay.main().mm(*lay.BATTERY)
    k.at(lay.BOARD_X, lay.Y0 + h, lay.Z0 + a, 0, -90)
    k.tube([(9.6, 1.0), (10, 1.4), (10, 4.4), (9.2, 4.8)], "steel", "z", 24)
    k.at()
