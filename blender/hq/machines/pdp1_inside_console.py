"""PDP-1, opened: what stands in the console bay (tape punch on its shelf, chassis of the tape reader, cables) and the fans in the floor.
Places across the bay come from figures 2-3 and 5-8 of the manual, 0.413 mm to a pixel; how deep things are is an ESTIMATE."""

import math

from machines import pdp1_layout as lay
from machines import pdp1_layout_in as li

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

Y0 = li.bay_y(0) + 26  # inner edge of the bay's front post at the console end
S = 0.413
SHELF = 1365.0


def fy(p):
    return Y0 + (p - 340) * S


def fz(p):
    return SHELF - (p - 1238) * S


def turned(k, prof, col, x, y, z, axis="x", n=12):
    k.m = Matrix.Translation((x, y, z))
    k.tube(prof, col, axis, n)
    k.m = Matrix.Identity(4)


def slab(k, pts, x0, x1, col, front=None):
    """Plate cut along points (y, z), counter-clockwise as seen from the front of the bay."""
    a, n = k._add([(x1, y, z) for y, z in pts]), len(pts)
    b = k._add([(x0, y, z) for y, z in pts])
    k.poly([a + i for i in range(n)], front or col)
    k.poly([b + i for i in reversed(range(n))], col)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + j, a + i, b + i, b + j], col)


def shelf(k):
    """Shelf of the punch with its seating studs, the two chutes for the chips under it, the tape chute to the console."""
    y1 = li.bay_y(1) - 18
    k.bar(-150, 262, Y0 + 2, y1, SHELF - 2, SHELF, "alu")
    k.bar(260, 264, Y0 - 12, y1 + 8, SHELF - 31, SHELF, "sheet")
    for y in (258, 352):
        turned(k, [(17, 0), (17, 7), (14, 9)], "aludark", 60, y, SHELF, "z", 16)
    for x1, a, b, c, d in ((259, 755, 1035, 822, 918), (60, 1040, 1245, 1085, 1150)):
        slab(k, [(fy(c), fz(1925)), (fy(d), fz(1905)), (fy(b), fz(1312)), (fy(a), fz(1312))], x1 - 32, x1, "sheet")
    k.bar(80, 196, fy(345), fy(745), fz(1420), fz(1318), "alu")  # light box that hangs under the shelf
    p = [(fy(300), SHELF + 1), (fy(718), SHELF + 1), (fy(712), fz(1005)), (fy(366), fz(1070)), (fy(300), fz(1072))]
    slab(k, p, 176, 178, "sheet")
    slab(k, p, 120, 122, "sheet")
    k.quad(
        [(122, fy(300), SHELF + 2), (176, fy(300), SHELF + 2), (176, fy(718), SHELF + 2), (122, fy(718), SHELF + 2)],
        (*k.uv["dark"], *k.uv["dark"]),
    )


def punch(k):
    """Tape punch, a Teletype mechanism under a plate with a window, on its base; the bin for blank tape beside it, the motor behind."""
    base = SHELF + 9.5
    x = 168.0
    for y in (258, 352):
        turned(k, [(24, 0), (24, 4), (19, 5)], "black", 60, y, base, "z", 16)
    k.bar(-70, 150, fy(745), fy(1290), base + 4, base + 12, "aludark")
    k.bar(-60, 132, fy(612), fy(978), fz(990), fz(845), "aludark")
    k.bar(-60, 118, fy(620), fy(940), fz(845), fz(560), "black")
    # cover plate with its peak and window
    o = [(fy(568), fz(857)), (fy(950), fz(857)), (fy(952), fz(610)), (fy(758), fz(545)), (fy(568), fz(608))]
    w = [(fy(697), fz(832)), (fy(822), fz(832)), (fy(877), fz(612)), (fy(757), fz(597)), (fy(637), fz(612))]
    for q, face in ((x, 1), (x - 2, -1)):
        a, b = k._add([(q, *p) for p in o]), k._add([(q, *p) for p in w])
        for i in range(5):
            j = (i + 1) % 5
            f = [a + i, a + j, b + j, b + i]
            k.poly(f if face > 0 else f[::-1], "sheet")
    a = k._add([(x, *p) for p in o]), k._add([(x - 42, *p) for p in o])
    for i in range(5):
        j = (i + 1) % 5
        k.poly([a[0] + j, a[0] + i, a[1] + i, a[1] + j], "sheet")
    for p, q in ((598, 648), (598, 832), (915, 648), (908, 832)):
        k.screw_x(x, fy(p), fz(q), 3, 1, "steel")
    # behind the window: hub, arm, magnets
    turned(k, [(17, 0), (17, 20), (10, 21), (10, 26), (4, 27), (4, 29)], "alu", 132, fy(760), fz(640))
    slab(
        k,
        [
            (fy(735), fz(832)),
            (fy(765), fz(832)),
            (fy(772), fz(710)),
            (fy(815), fz(690)),
            (fy(810), fz(670)),
            (fy(705), fz(670)),
            (fy(705), fz(690)),
            (fy(738), fz(710)),
        ],
        134,
        146,
        "aludark",
    )
    for s, p in ((-1, 672), (1, 842)):
        k.m = Matrix.Translation((140, fy(p), fz(655))) @ Matrix.Rotation(math.radians(s * 14), 4, "X")
        k.tube([(9, -18), (9, 18)], "black", "z", 10)
        k.tube([(6, -22), (6, -18.5)], "steel", "z", 8)
        k.m = Matrix.Identity(4)
    for p in (705, 780):
        k.bar(120, 142, fy(p) - 6, fy(p) + 6, fz(828), fz(772), "steel", "x-")
    for p, q in ((722, 738), (799, 738)):
        turned(k, [(4, 0), (4, 3), (2, 4)], "steel", 146, fy(p), fz(q), n=6)
    # die block under the plate: studs, lever, roller
    k.bar(132, 150, fy(612), fy(975), fz(985), fz(905), "alu", "x-")
    k.bar(132, 158, fy(700), fy(735), fz(950), fz(900), "steel", "x-")
    for p, q, r in (
        (655, 925, 4),
        (655, 955, 4),
        (815, 943, 7),
        (925, 955, 4),
        (930, 878, 8),
        (720, 868, 3),
        (850, 885, 3),
    ):
        turned(k, [(r, 0), (r, 6), (r * 0.7, 7), (r * 0.7, 10)], "steel", 150 if q > 900 else 132, fy(p), fz(q))
    turned(k, [(3, 0), (3, 22), (2, 24)], "steel", 146, fy(600), fz(950), "y", 8)
    turned(k, [(5, -40), (5, 2), (3.5, 3)], "steel", 150, fy(1075), fz(972), "y", 10)
    # box for the chips, with its knob
    k.bar(66, 186, fy(738), fy(978), base + 13, fz(1002), "plateback", "z+")
    k.bar(60, 190, fy(722), fy(990), fz(1004), fz(996), "plateback")
    turned(k, [(3, 0), (3, 6), (7.5, 7), (7.5, 13), (5, 15)], "black", 186, fy(852), fz(1020))
    # bin of the blank tape: a bent sheet like a W with a black side plate, the tape going up from it
    q = [
        (1010, 1175),
        (1090, 1178),
        (1108, 1080),
        (1075, 830),
        (1140, 492),
        (1078, 488),
        (1046, 780),
        (1000, 800),
        (1000, 1020),
    ]
    slab(k, [(fy(a), fz(b)) for a, b in q], 40, 128, "sheet")
    slab(
        k,
        [(fy(a), fz(b)) for a, b in ((1078, 960), (1160, 1105), (1172, 1000), (1170, 860), (1112, 740))],
        128,
        131,
        "black",
    )
    for p, z in ((1105, 910), (1137, 985)):
        turned(k, [(15, 0), (15, 0.6)], "alu", 131, fy(p), fz(z), n=16)
    tape = [
        (fy(1040), fz(790)),
        (fy(1040), fz(610)),
        (fy(1010), fz(530)),
        (fy(965), fz(505)),
        (fy(940), fz(540)),
        (fy(958), fz(600)),
        (fy(985), fz(720)),
        (fy(975), fz(850)),
        (fy(940), fz(880)),
    ]
    from inside import smooth

    pts = smooth([(0, y, z) for y, z in tape], 4)
    u0, v0, u1, v1 = k.rects["tape"][0]
    for s in (0, 1):
        n = k._add([(122 + 25.4 * e, y, z + 0.3 * s) for _, y, z in pts for e in (0, 1)])
        for i in range(len(pts) - 1):
            f, t = [n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2], (i % 5) / 5
            uv = [
                (u0, v0 + (v1 - v0) * t),
                (u1, v0 + (v1 - v0) * t),
                (u1, v0 + (v1 - v0) * (t + 0.2)),
                (u0, v0 + (v1 - v0) * (t + 0.2)),
            ]
            k.poly(f if s else f[::-1], uv if s else uv[::-1])
    # motor with its two capacitors on top
    k.bar(-60, 40, fy(1180), fy(1352), fz(1130), fz(668), "black")
    for p in (1180, 1268):
        k.bar(40, 58, fy(p), fy(p + 82), fz(805), fz(668), "black", "x-")
        turned(k, [(14, 0), (14, 14), (11, 17)], "brass", 26, fy(p + 41), fz(668), "z", 14)


def reader(k):
    """Chassis of the tape reader behind its mounting plate: rails with rollers, transformer, can, circuit board, connector."""
    y0, y1 = 17.0, 322.0
    zb, zt = 1100.0, 1286.0
    for s in (-1, 1):
        k.bar(*sorted((s * 218, s * 215)), y0, y1, zb, zb + 58, "sheet")
        k.bar(*sorted((s * 218, s * 198)), y0, y1, zb + 56, zb + 58, "sheet")
        k.bar(*sorted((s * 218, s * 198)), y0, y1, zb, zb + 2, "sheet")
        for y in (70, 290):
            turned(k, [(9, 0), (9, 6)], "black", s * 218 - (0 if s > 0 else 6), y, zb + 6, n=12)
    k.bar(-198, 198, y0, y1, zb + 54, zb + 56, "alu")
    k.bar(-198, 198, y0, y0 + 2, zb, zt - 4, "alu")
    k.bar(104, 194, fy(345), fy(602), zb + 58, fz(1470), "black")
    k.bar(194, 196, fy(410), fy(512), fz(1690), fz(1545), "dark", "x-")
    for p in (400, 552):
        for q in (1492, 1696):
            k.screw_x(194, fy(p), fz(q), 4, 1, "steel")
    for x, y, r in ((180, fy(640), 12), (130, fy(710), 14)):
        turned(k, [(r, 0), (r, 96), (r - 2, 98)], "brown", x, y, zb + 56, "z", 14)
    k.bar(186, 188, fy(695), fy(790), zb + 62, fz(1565), "board")
    k.quad(
        [(188.2, fy(695), zb + 62), (188.2, fy(790), zb + 62), (188.2, fy(790), fz(1565)), (188.2, fy(695), fz(1565))],
        "regulator",
    )
    k.bar(178, 194, fy(675), fy(800), zb + 56, zb + 64, "aludark")
    k.bar(-190, 60, 60, 210, zb + 56, zb + 130, "teal")
    turned(
        k, [(44, 0), (44, 96), (38, 100), (9, 100), (9, 108)], "black", -60, 214, zb + 112, "y", 20
    )  # motor behind the capstan
    turned(k, [(13, 0), (13, 20), (15, 22), (15, 34), (11, 38)], "alu", 150, y1 - 14, zb + 56, "z", 14)
    k.bar(60, 190, y1 - 3, y1, zb, zb + 56, "alu")
    k.front("term10", 218.6, 180, 210, zb + 3, zb + 55)


def cables(k):
    """White bundles from the reader's socket and the punch across the bay to the logic in bay 1, as in figure 2-3."""
    y1 = li.bay_y(1) + 12
    a = (250, fy(1090), fz(1840))
    k.rope(
        [
            (236, y1, fz(1440)),
            (238, y1 - 24, fz(1470)),
            (246, fy(1330), fz(1560)),
            (250, fy(1200), fz(1690)),
            (249, fy(1130), fz(1770)),
            a,
            (247, fy(1068), fz(1910)),
            (240, fy(1050), fz(2010)),
            (232, fy(1040), 960),
        ],
        11,
        "bu_w",
        n=8,
    )
    k.rope([(232, fy(1040), 960), (228, 296, 900), (214, 210, 850), (190, 120, 872), (170, 17, 892)], 9, "bu_w", n=8)
    k.rope([(232, fy(1040), 960), (222, 280, 880), (210, 200, 800), (180, 96, 800), (165, 17, 817)], 7, "tw_bw", n=6)
    for i in range(5):
        k.rope(
            [
                (232, 330, 950 - 10 * i),
                (222, 250, 930 - 14 * i),
                (200, 170, 950 - 16 * i),
                (176, 110, 966 - 20 * i),
                (165, 17, 977 - 20 * i),
            ],
            2.2,
            "tw_bw" if i % 2 else "bu_w",
            n=4,
        )
    for z in (1016, 966):
        k.rope([(233, fy(1045), z - 6), (233, fy(1045), z + 6)], 12.5, "bu_dark", n=8)
    k.rope(
        [
            (150, 326, 1190),
            (156, 342, 1214),
            (166, 366, 1220),
            (180, 392, 1202),
            (192, 418, 1150),
            (200, 446, 1040),
            (198, 460, 900),
            (190, 464, 780),
            (170, 470, 690),
        ],
        7,
        "bu_w",
        n=8,
    )
    k.rope([(200, 330, 692), (232, 200, 688), (240, 120, 690), (236, 60, 700), (225, 17, 718)], 8, "bu_w", n=6)
    # plugs of the control consoles above the punch: ends of four printed connectors with their leads (top left of figure 5-8)
    for i in range(4):
        z = 1700 - 28 * i
        k.bar(40, 196, 34, 112, z - 1, z + 1, "board")
        k.bar(150, 196, 110, 124, z - 3, z + 5, "connector")
        k.rope(
            [(172, 124, z), (178, 134, z + 3), (180, 140, (z + 1690) / 2), (176, 150, 1702), (168, 200, 1716)],
            4,
            "bu_w",
            n=5,
        )
    k.rope([(168, 200, 1716), (180, 300, 1721), (190, 420, 1720), (196, y1, 1716)], 9, "bu_w", n=8)


def fan(k, i):
    """Fan on its 10 x 10 x 2 in filter in the floor of a bay, held with two thumbscrews. No photo: the housing is an ESTIMATE."""
    y, x, z = li.bay_y(i) + 252, -43.0, lay.BOT + 3.2
    a = 127.0
    for s in (-1, 1):
        k.bar(x - a - 3, x + a + 3, *sorted((y + s * (a + 3), y + s * a)), z, z + 52, "blower")
        k.bar(*sorted((x + s * (a + 3), x + s * a)), y - a, y + a, z, z + 52, "blower")
        turned(k, [(3, -4), (3, 6), (8, 7), (8, 14), (6, 15)], "brass", x, y + s * (a + 16), z + 3, "z", 12)
        k.bar(x - 12, x + 12, *sorted((y + s * (a + 3), y + s * (a + 26))), z, z + 2.5, "blower")
    k.quad([(x - a, y - a, z + 47), (x + a, y - a, z + 47), (x + a, y + a, z + 47), (x - a, y + a, z + 47)], "weave")
    k.bar(x - a, x + a, y - a, y + a, z, z + 1, "filter", "z+")
    r, n = 86.0, 24

    def ring(q, zz):
        t = [math.tau * j / n for j in range(n)]
        return k._add([(x + q * math.cos(v), y + q * math.sin(v), zz) for v in t])

    loops = [ring(r + 14, z + 52), ring(r + 4, z + 60), ring(r + 4, z + 98), ring(r, z + 98), ring(r, z + 48)]
    for p, q in zip(loops, loops[1:], strict=False):
        for j in range(n):
            m = (j + 1) % n
            k.poly([p + j, p + m, q + m, q + j], "blower")
    for j in range(3):  # arms to the rim
        k.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.tau * j / 3 + 0.5, 4, "Z")
        k.bar(20, r + 1, -4, 4, 90, 96, "blower")
    k.m = Matrix.Identity(4)
    turned(k, [(27, 50), (27, 96), (22, 99)], "black", x, y, z, "z", 16)
    for j in range(5):
        t = math.tau * j / 5
        c, s = math.cos(t), math.sin(t)
        p = []
        for rad, w in ((26, 14), (r - 4, 27)):
            for e, zz in ((-w, 62), (w, 84)):
                p.append((x + rad * c - e * s, y + rad * s + e * c, z + zz))
        m = k._add([p[0], p[2], p[3], p[1]])
        k.poly([m, m + 1, m + 2, m + 3], "blower")
        k.poly([m + 3, m + 2, m + 1, m], "blower")
