"""The 8010's 8-inch floppy drive, a Shugart SA850: casting, cartridge guide, head carriage, motors above; board, pulley and belt below.

Places come from figures 5-2 to 5-5 of Shugart's service manual, which show Shugart's own drive and not one out of a Xerox.
Heights, which those straight views do not give, are ESTIMATE. The bezel in front is the closed model's.
"""

import math

import bits
from inside import cable
from machines import star8010_cards as kc
from machines import star8010_layout as lay
from machines import star8010_sa850 as sa

bar, rod, hexscrew = kc.bar, kc.rod, kc.hexscrew
Z0 = lay.DRIVE[4]
WEB = (Z0 + 34, Z0 + 38)  # deck of the casting between the two faces
X1, Y0, Y1 = lay.DRIVE[1] - 2.4, lay.DRIVE[2], lay.DRIVE[3]  # the bulge and the feet of the sides make the full width


def top(u, v):
    """x, y of a point of figure 5-4 (1700 pixels wide, front at the left)."""
    return (v - 637) * 0.274, 20 + (u - 226) * 0.274


def low(u, v):
    """x, y of a point of figures 5-2 and 5-5 (from below, front at the right)."""
    return (v - 665) * sa.S, 20 + (1498 - u) * sa.S


def block(k, at, u0, u1, v0, v1, z0, z1, col):
    (xa, ya), (xb, yb) = at(u0, v0), at(u1, v1)
    bar(k, *sorted((xa, xb)), *sorted((ya, yb)), z0, z1, col)


def screw(k, x, y, z, r=3.6, way=1, col="tinplate"):
    """Slotted head. A tube's profile must rise along its axis, or its faces turn inwards: hence [::way], [::-1]."""
    k.at(x, y, z).tube([(r, 0), (r, way * 1.8), (r * 0.8, way * 2.3)][::way], col, "z", 8)
    bar(k, x - r * 0.75, x + r * 0.75, y - 0.4, y + 0.4, *sorted((z + way * 2.2, z + way * 2.4)), "matt")


def frame(k, at, loop, z0, z1, wide, col):
    """Upright ribs along a line of picture points."""
    pts = [at(*p) for p in loop]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:], strict=False):
        ln, a = math.hypot(xb - xa, yb - ya), math.degrees(math.atan2(yb - ya, xb - xa))
        k.at((xa + xb) / 2, (ya + yb) / 2, 0, a).box(ln + wide, wide, z1 - z0, col, z=z0, floor=True)


def casting(k):
    c, t = "cast", 3.2
    a, b = WEB
    rear = top(1180, 0)[1]
    bar(k, -X1 + t, X1 - t, Y0, rear, a, b, c)
    bar(k, 20, X1 - t, rear, Y1 - 6, a, b, c)  # corner that carries the motor
    bar(k, -X1 + t, -X1 + 22, rear, Y1 - 6, a, b, c)  # ledge under the capacitor, with the board's posts
    bar(k, -X1 + t, X1 - t, rear - 5, rear, b, Z0 + 88, c)  # rear wall
    for s in (-1, 1):
        x = sorted((s * X1, s * (X1 - t)))
        bar(k, *x, Y0, Y1, Z0, b, c)
        bar(k, *x, Y0, rear, b, Z0 + 90, c)
        # the plateau that makes room for the cartridge, and the oval feet beside it
        k.at(s * X1, 148, Z0 + 45, 0, 90 * s).box(74, 126, 3.8, c, taper=3)
        for y in (54, 238, 332):
            k.at(s * X1, y, Z0 + 18, 0, 90 * s).box(9, 16, 3.8, c, taper=1.2)
    bar(k, -X1, -X1 + t, rear, Y1, b, Z0 + 74, c)
    bar(k, -X1 + 3, X1 - 3, Y0 - 1.2, Y0 + 0.1, Z0, Z0 + 38, "matt")  # black front face behind the joint of the bezel
    bar(k, -X1 + t, X1 - t, Y0, Y0 + 5, b, b + 9, "matt")
    bar(k, -X1 + t, X1 - t, Y0, Y0 + 5, Z0 + 72, Z0 + 90, "matt")
    # two sunken boxes of the deck: ledges above, pockets with a rim below
    for v0, v1 in ((270, 335), (905, 985)):
        block(k, top, 490, 950, v0, v1, b, b + 12, c)
    block(k, low, 975, 1285, 845, 990, a - 14, a, c)
    frame(k, low, [(745, 500), (745, 380)], a - 6, a, 3, c)
    frame(k, low, [(680, 960), (680, 770), (940, 770)], a - 7, a, 3, c)
    frame(k, low, [(560, 340), (560, 720)], a - 10, a, 4, c)
    x, y = low(1172, 910)
    bar(k, x - 14, x + 14, y - 22, y + 22, a - 14.3, a - 13.9, "wwhite")


def guide(k):
    """Cartridge guide: a cast cross with open cells, the hub clamp in its middle."""
    c, z0, z1 = "alu", Z0 + 60, Z0 + 71
    for q in ([(315, 455), (550, 455), (550, 345), (765, 345), (765, 930), (550, 930), (550, 815), (315, 815), (375, 740), (375, 530), (315, 455)],
              [(550, 455), (550, 815)], [(390, 635), (545, 635)], [(550, 530), (765, 530)], [(550, 735), (765, 735)],
              [(765, 345), (1110, 345), (1110, 400)], [(765, 505), (860, 505)], [(765, 785), (890, 785)], [(765, 930), (1040, 930), (1110, 900)]):  # fmt: skip
        frame(k, top, q, z0, z1, 3, c)
    block(k, top, 385, 440, 465, 805, z0, z0 + 2.4, c)
    block(k, top, 440, 545, 600, 670, z0, z0 + 2.4, c)
    block(k, top, 765, 1110, 350, 500, z0, z0 + 2.4, c)
    block(k, top, 765, 1060, 790, 928, z0, z0 + 2.4, c)
    block(k, top, 565, 760, 533, 732, z1, z1 + 3, c)  # hub clamp plate
    x, y = top(660, 632)
    k.at(x, y, z1 + 3).tube([(4.2, 0), (4.2, 0.6), (2.4, 0.6), (2.4, 3)], "tinplate", "z", 12)
    rod(k, 21, "z", Z0 + 56, z1, x, y, "nylon", 24)
    for u, v in ((573, 322), (745, 325), (573, 955), (745, 955), (1055, 405), (1062, 740), (475, 622)):
        x, y = top(u, v)
        rod(k, 3.4, "z", WEB[1] + 0.1, z1 - 2, x, y, "cast", 8)
        screw(k, x, y, z1 - 2)
    for v in (270, 990):  # pivots at the front
        x, y = top(330, v)
        bar(k, x - 4, x + 4, y - 6, y + 6, WEB[1], z1, c)
    # head load solenoid on its bracket, index lamp, eject slide
    x, y = top(908, 450)
    block(k, top, 838, 978, 425, 478, z1, z1 + 2, "nylon")
    k.at(x, y, z1 + 2).tube([(17, 0), (17, 9), (16, 10), (3, 10), (3, 10.6)], "nylon", "z", 28)
    for u in (850, 963):
        screw(k, *top(u, 450), z1 + 2, 3)
    block(k, top, 888, 912, 520, 570, z1 - 2, z1 + 1, "tinplate")
    block(k, top, 495, 520, 545, 662, z1 - 6, z1 + 3, "matt")
    for v in (588, 628):
        x, y = top(530, v)
        rod(k, 3.2, "z", z1 - 6, z1 + 4, x, y, "matt", 10)
    block(k, top, 795, 1030, 808, 852, z0 + 2.4, z0 + 9, "motor")
    block(k, top, 882, 932, 775, 888, z0 + 2.4, z0 + 14, "matt")
    for v in (790, 872):
        screw(k, *top(916, v), z0 + 14)
    bar(k, *sorted((top(0, 700)[0], top(0, 730)[0])), top(820, 0)[1], top(1055, 0)[1], Z0 + 73, Z0 + 73.6, "wwhite")


def heads(k):
    """Carriage with the two heads on its rods, moved through the rear wall by a steel band; stepper motor behind."""
    b = WEB[1]
    for v in (590, 742):
        x, y = top(770, v)
        rod(k, 2.4, "y", y, top(1200, 0)[1], x, Z0 + 47, "tinplate", 10)
    block(k, top, 800, 1055, 575, 752, Z0 + 43, Z0 + 53, "matt")
    block(k, top, 820, 1050, 612, 690, Z0 + 56, Z0 + 69, "matt")
    block(k, top, 1000, 1055, 612, 740, Z0 + 53, Z0 + 73, "matt")
    block(k, top, 820, 1055, 698, 732, Z0 + 66, Z0 + 73, "matt")
    for u, v in ((878, 688), (988, 688), (1046, 632), (1046, 675)):
        screw(k, *top(u, v), Z0 + 69 if v == 688 else Z0 + 73, 2)
    # spindle hub under the clamp
    x, y = top(660, 632)
    k.at(x, y, b).tube([(22, 0), (22, 11), (19, 12), (19, 14.5), (12, 15), (4, 15)], "alu", "z", 32)
    # actuator: cast plate, square motor with its shaft, the box with band and rod below
    block(k, top, 1186, 1465, 500, 700, Z0 + 46, Z0 + 52, "alu")
    block(k, top, 1235, 1365, 505, 650, Z0 + 52, Z0 + 86, "tinplate")
    block(k, top, 1240, 1360, 510, 645, Z0 + 60, Z0 + 78, "motor")
    x, y = top(1300, 577)
    k.at(x, y, Z0 + 86).tube([(9, 0), (9, 1.2), (4.2, 1.2), (4.2, 5)], "tinplate", "z", 20)
    x, y = top(1403, 600)
    k.at(x, y, Z0 + 52).tube([(5.2, 0), (5.2, 0.2)], "matt", "z", 16)
    for u, v in ((1247, 520), (1350, 520), (1247, 636), (1350, 636)):
        screw(k, *top(u, v), Z0 + 86, 2.6)
    for u, v in ((1200, 518), (1455, 600), (1350, 678)):
        screw(k, *top(u, v), Z0 + 52, 2.8)
    y0, y1 = 285, 358
    for x in (-27, 9):
        bar(k, x - 1, x + 1, y0, y1, Z0 + 16, Z0 + 46, "wgrey")
    bar(k, -27, 9, y1 - 2, y1, Z0 + 16, Z0 + 46, "wgrey")
    rod(k, 3.2, "y", y0, y1 - 2, 0, Z0 + 24, "tinplate", 12)
    k.at(-16, 326, Z0 + 22).tube([(8, 0), (8, 14), (5, 14), (5, 24)], "tinplate", "z", 20)
    bar(k, -22, -10, y0, y1 - 14, Z0 + 26, Z0 + 26.4, "tinplate")


def motor(k):
    """Shaded-pole motor with its slotted black end bell; pulley, belt and spindle pulley on the other face."""
    x, y = top(1355, 845)
    a, b = WEB
    h = 35.5
    for za, zb, col, q in ((b, b + 14, "matt", h), (b + 14, b + 40, "lam", h - 3), (b + 40, b + 58, "matt", h)):
        k.at(x, y, za).box(2 * q, 2 * q, zb - za, col, taper=0.6)
    z = b + 58
    k.at(x, y, z).tube([(33, 0), (33, 4), (30.5, 5.5), (9, 5.5), (8, 7)], "matt", "z", 36)
    k.at(x, y, z + 7.05).tube([(4, 0), (4, 0.3)], "wwhite", "z", 12)
    for i in range(4):  # slots of the end bell, with the rotor's fins showing
        for j in range(3):
            q = math.radians(45 + 90 * i + 15 * (j - 1))
            k.at(x + 20 * math.cos(q), y + 20 * math.sin(q), z + 5.55, math.degrees(q)).box(7, 5.6, 0.12, "lam")
    for i in range(4):
        s, t = (1, 1, -1, -1)[i], (1, -1, 1, -1)[i]
        screw(k, x + s * 28.6, y + t * 28.6, z, 4)
        rod(k, 2, "z", b + 14, b + 40, x + s * 33.4, y + t * 33.4, "tinplate", 6)
    # oval capacitor in its clamp, black boot, white mains plug
    cx, _ = top(0, 367)
    for ya, yb, w, col in ((282, 303, 13, "matt"), (303, 364, 16, "alu"), (313, 325, 16.6, "tinplate")):
        lo, hi = (
            k.at()._add(
                [
                    (
                        cx + w * math.cos(math.tau * i / 28),
                        yy,
                        Z0 + 62 + (6 if i in range(1, 14) else -6 if i > 14 else 0) + w * math.sin(math.tau * i / 28),
                    )
                    for i in range(28)
                ]
            )
            for yy in (ya, yb)
        )
        for i in range(28):
            j = (i + 1) % 28
            k.poly([lo + j, lo + i, hi + i, hi + j], col)
        k.poly([lo + i for i in range(28)], col)
        k.poly([hi + i for i in reversed(range(28))], col)
    bar(k, cx - 6, cx + 6, 313, 325, Z0 + 83.5, Z0 + 89, "tinplate")
    block(k, top, 1300, 1395, 425, 485, Z0 + 52, Z0 + 68, "nylon")
    # other face: motor pulley, spindle pulley with its raised rim, belt
    n = 40
    sx, sy = low(1107, 677)
    k.at(x, y, a).tube([(23, -4), (23, -16), (8, -16), (8, -18), (3, -18)][::-1], "matt", "z", 28)
    k.at(x, y, a - 18.05).tube([(7.6, 0), (7.6, -0.3)][::-1], "alu", "z", 20)
    k.at(sx, sy, a).tube(
        [
            (12, 0),
            (12, -5),
            (39.6, -5),
            (39.6, -17),
            (27, -17.2),
            (25, -20.5),
            (6, -20.5),
            (6, -21),
            (3.4, -21),
            (3.4, -24),
        ][::-1],
        "alu",
        "z",
        n,
    )
    d, dx, dy = math.hypot(sx - x, sy - y), sx - x, sy - y
    g = math.acos((39.9 - 23.2) / d)
    base = math.atan2(dy, dx)
    loop = [
        (sx + 39.9 * math.cos(base + q), sy + 39.9 * math.sin(base + q))
        for q in [(g - math.pi) + 2 * (math.pi - g) * i / 24 for i in range(25)]
    ]
    loop += [
        (x + 23.2 * math.cos(base + q), y + 23.2 * math.sin(base + q))
        for q in [math.pi - g + 2 * g * i / 12 for i in range(13)]
    ]
    lo, hi = (k.at()._add([(*p, zz) for p in loop]) for zz in (a - 13, a - 8))
    m = len(loop)
    for i in range(m):
        j = (i + 1) % m
        k.poly([lo + i, lo + j, hi + j, hi + i], "belt")
        k.poly([hi + i, hi + j, lo + j, lo + i], "belt")


def board(k):
    """Circuit board on the lower face, its parts looking down."""
    z = Z0 + 12.6
    xa, y1 = low(300, 338)
    xb, y0 = low(975, 1012)
    xm, ym = low(940, 585)
    # u, v outline in two rectangles: the front edge steps back beside the spindle pulley
    for x0, x1, ya in ((xa, xm, ym), (xm, xb, y0)):
        bar(k, x0, x1, ya, y1, z, z + 1.6, "green_edge")
        u0, v0, u1, v1 = k.rects["floppyboard"][0]
        w = 192.0
        f = [(y1 - q) / w for q in (y1, ya)]
        g = [1 - (q - xa) / w for q in (x0, x1)]
        n = k.at()._add([(x0, y1, z - 0.05), (x0, ya, z - 0.05), (x1, ya, z - 0.05), (x1, y1, z - 0.05)])
        uv = [(f[0], g[0]), (f[1], g[0]), (f[1], g[1]), (f[0], g[1])]
        k.poly([n + 3, n + 2, n + 1, n], [(u0 + (u1 - u0) * p, v0 + (v1 - v0) * q) for p, q in reversed(uv)])
    at = bits.Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, z), (0, 0, 0, 1)))

    def spot(u, v):
        x, y = low(u, v)
        return at @ bits.Matrix.Translation((y, x, 0))

    for u, v, pins, col in sa.CHIPS:
        kc.dip(k, spot(u, v), 0, 0, pins, col, [])
    k.m = spot(*sa.CERAMIC)
    k.box(24, 16, 3.6, "chip", z=0.8, taper=0.3)
    k.box(13, 11, 0.5, "motor", z=4.4)
    for i, (u, v, _) in enumerate(sa.SMALL):
        k.m = spot(u, v)
        k.box(6, 2.3, 2, "teal" if i % 4 == 1 else "tanres", z=0.4, taper=0.4)
        k.box(10.6, 0.6, 0.6, "tin", z=0.2)
    for u, v, ln, col in sa.CANS:
        kc.can_h(k, spot(u, v), 0, 0, False, ln, col, 2.6)
    for u, v, ln, w in sa.FILMS:
        k.m = spot(u, v)
        k.box(ln, w, 5.6, "nylon", z=0.3, taper=0.3)
    for u, v in sa.JUMPERS:
        k.m = spot(u, v)
        k.box(5, 2.4, 6, "matt", z=0.2)
    for u, v in sa.TANTALUM:
        k.m = spot(u, v)
        k.tube([(2.4, 0.4), (2.4, 5)], "alu", "z", 10)
    for u, v in sa.SCREWS:
        x, y = low(u, v)
        rod(k, 3, "z", z + 1.6, WEB[0], x, y, "cast", 8)
        screw(k, x, y, z, 3.6, -1)
    for u0, u1, v0, v1 in ((330, 394, 387, 430), (942, 1003, 373, 570), (918, 982, 855, 960)):  # P6, P2, P3
        block(k, low, u0, u1, v0, v1, z - 8, z - 0.05 if u0 < 400 else z + 6, "matt")


def wiring(k):
    """Leads of figures 5-2, 5-4 and 5-5; heights ESTIMATE."""
    a, z1 = WEB[0], Z0 + 73
    for pts, r, c in (
        (
            [(505, 550), (540, 470), (610, 370), (660, 322), (760, 345), (920, 365), (1050, 410), (1130, 455)],
            1.0,
            "wwhite",
        ),
        (
            [(520, 545), (545, 450), (600, 375), (655, 316), (770, 338), (930, 372), (1055, 402), (1135, 440)],
            1.0,
            "wblack",
        ),
        ([(1010, 612), (1030, 545), (1090, 590), (1130, 680), (1140, 780)], 0.9, "wgrey"),
        ([(1005, 620), (1020, 552), (1075, 600), (1118, 690), (1135, 790)], 0.9, "wblack"),
        ([(912, 400), (920, 370), (985, 372), (1080, 415), (1140, 450)], 0.9, "wwhite"),
    ):
        cable(k.at(), [(*top(*p), z1 + 1.4 + (i % 2) * 0.6) for i, p in enumerate(pts)], r, c, 5, 3)
    for i, c in enumerate(("wblack", "wblack", "wwhite", "wblack")):  # loom down the rear wall
        cable(
            k.at(),
            [(*top(1138 + 5 * (i % 2), v), Z0 + 64 + 2.4 * (i // 2)) for v in (395, 480, 620, 740, 830)],
            1.2,
            c,
            5,
            2,
        )
    cable(
        k.at(),
        [
            (*top(1240, 700), Z0 + 60),
            (*top(1225, 640), Z0 + 92),
            (*top(1245, 520), Z0 + 95),
            (*top(1240, 430), Z0 + 84),
            (*top(1205, 385), Z0 + 70),
        ],
        2.6,
        "matt",
        6,
        3,
    )  # motor lead
    z = a - 6
    for i, c in enumerate(
        ("wblack", "wred", "wblack", "wyellow", "wblack")
    ):  # P2 to the door switch and the lock solenoid
        o = 7 * i
        cable(k.at(), [(*low(1003, 420 + 5 * o), z - 6), (*low(1050, 440 + 2 * o), z), (*low(1160, 470 + o), z), (*low(1290, 462 + o), z), (*low(1350, 540 + o / 2), z), (*low(1375, 640), z)],
              1.2, c, 5, 3)  # fmt: skip
    for i, c in enumerate(("wblack", "wwhite", "wblack")):  # head cable at P3
        cable(
            k.at(),
            [(*low(982, 900 + 8 * i), z - 8), (*low(1040, 896 + 8 * i), a - 17), (*low(1105, 893 + 14 * i), a - 16)],
            1.2,
            c,
            5,
            3,
        )
    bar(k, *sorted((low(0, 450)[0], low(0, 497)[0])), low(1120, 0)[1], low(1090, 0)[1], a - 10, a - 8.8, "nylon")
    # door switch, index sensor, lock solenoid, four brass-coloured posts
    block(k, low, 1143, 1222, 362, 416, a - 12, a, "matt")
    block(k, low, 1150, 1215, 385, 405, a - 15, a - 12, "nylon")
    block(k, low, 1245, 1325, 560, 640, a - 7, a, "matt")
    hexscrew(k, *low(1287, 628), a - 7, "z", -1, 3)
    x, y = low(1395, 680)
    k.at(x, y, a).tube([(13, 0), (13, -14), (5, -14), (5, -18)][::-1], "tinplate", "z", 24)
    for u, v in ((1077, 358), (1380, 358), (1083, 997), (1372, 995)):
        x, y = low(u, v)
        rod(k, 4, "z", a - 20, a, x, y, "cast", 10)
        screw(k, x, y, a - 20, 4.4, -1)


def body(k):
    for part in (casting, guide, heads, motor, board, wiring):
        part(k)
