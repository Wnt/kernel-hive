"""What the opened IBM 3037 shows in frame 15: the rear wall of the AC compartment as in figure INST 82 of part 8271600, the 415 Hz input
as in figure 3037.3 of GC22-7004, and one power supply taken apart.

The figure was measured at 1450 pixels; with 2 mm a pixel the bus bars BB1 to BB3 stand 3 in apart and their lower screws 16 in above the
floor, as the planning manual says.
"""

from machines.pcdu_ibm3037_case import FY, F
from machines.pcdu_ibm3037_kit import Works
from machines.pcdu_ibm3037_power import AC, RACK, SHELF, front, supply

WALL = AC[3] - 2


def P(px, py):
    """(x, z) of a pixel of the figure."""
    return F(885 + (px - 1108) * 2.02), 1700 - (py - 357) * 2.0


def mid(x0, x1, y0, y1):
    (a, c), (b, d) = P(x0, y0), P(x1, y1)
    return (a + b) / 2, (c + d) / 2, b - a, c - d


def tag(k, name, px, py, y=WALL - 0.6):
    x, z = P(px, py)
    front(k, y).label("tag_" + name, 30 if len(name) > 3 else 22, 10, x, z)
    k.at(0, 0, 0)


MAIN = {"A1K1": (1328, 1390, 382, 460), "A2K1": (1328, 1390, 490, 568), "A3K1": (1328, 1390, 598, 676), "A4K1": (1335, 1389, 715, 774), "A5K1": (1242, 1296, 800, 860)}  # fmt: skip


def contactors(k, skip=()):
    for n, q in MAIN.items():
        x, z, w, h = mid(*q)
        tag(k, n, (q[0] + q[1]) / 2, q[2] - 5)
        if n not in skip:
            k.contactor(x, WALL, z, w - 12, h - 12, 118)
    for n, q in (("K2", (1214, 1251, 505, 548)), ("K1", (1262, 1299, 505, 548)), ("K3", (1239, 1267, 575, 618))):
        x, z, w, h = mid(*q)
        k.contactor(x, WALL, z, w - 12, h - 12, 78, False)
        tag(k, n, (q[0] + q[1]) / 2, q[2] - 5)
    x, z, w, h = mid(1235, 1258, 634, 657)
    k.relay(x, WALL - 26, z - h / 2, 36, 46, 46)
    tag(k, "K4", 1246, 662)
    # ground jumper between the lower screws of K1 and K2
    a, b = P(1216, 554), P(1298, 554)
    k.cord([(a[0], WALL - 6, a[1]), ((a[0] + b[0]) / 2, WALL - 14, a[1] - 8), (b[0], WALL - 6, b[1])], 3, "green", 6)
    for px in (1195, 1220, 1241, 1262, 1306, 1328):
        x, z = P(px, 372)
        k.slab(x - 15, x + 15, WALL - 44, WALL, z - 20, z + 16, "glass", 0)
        k.slab(x - 11, x + 11, WALL - 46, WALL - 44, z - 14, z + 8, "coil")


def supplies(k):
    x, z, w, h = mid(1150, 1248, 372, 444)
    k.slab(x - w / 2, x + w / 2, WALL - 4, WALL, z - h / 2, z + h / 2, "zinc2")
    cx, cz = P(1228, 421)
    k.bar(cx, 0, cz, 38, WALL - 96, WALL - 4, "can", "y", 20, 3)
    for s in (-1, 1):
        k.bar(cx + s * 13, 0, cz, 6, WALL - 103, WALL - 96, "bright", "y", 6)
    for px0, px1, py0, py1, n, name in ((1158, 1170, 376, 441, 9, "TB1"), (1181, 1193, 383, 427, 6, "TB2")):
        a, b, _, hh = mid(px0, px1, py0, py1)
        k.on((a, WALL - 4, b), (0, 0, 1), (-1, 0, 0)).strip(0, 0, 0, n, hh / n, 26, ("wireblue", "yellow"))
        k.at(0, 0, 0)
        tag(k, name, (px0 + px1) / 2, py1 + 6, WALL - 4.8)
    tag(k, "PS1", 1206, 402, WALL - 4.8)
    cx, cz = P(1276, 390)
    k.bar(cx, 0, cz, 25, WALL - 70, WALL, "can", "y", 18, 3)
    x, z, w, h = mid(1300, 1308, 383, 408)
    k.slab(x - 8, x + 8, WALL - 30, WALL, z - h / 2, z + h / 2, "phenol")
    x, z, w, h = mid(1145, 1205, 455, 557)
    k.slab(x - w / 2, x + w / 2, WALL - 60, WALL, z - h / 2, z + h / 2, "zinc2", 1)
    cx, cz = P(1174, 475)
    k.bar(cx, 0, cz, 37, WALL - 150, WALL - 60, "can", "y", 20, 3)
    for s, c in ((-1, "wireblue"), (1, "red")):
        k.bar(cx + s * 13, 0, cz, 6, WALL - 158, WALL - 150, "bright", "y", 6)
        k.cord(
            [
                (cx + s * 13, WALL - 156, cz),
                (cx + s * 24, WALL - 150, cz - 40),
                (cx + s * 24, WALL - 80, cz - 90),
                (cx + s * 20, WALL - 60, cz - 110),
            ],
            3,
            c,
            6,
        )
    tag(k, "PS2", 1174, 535, WALL - 61.6)
    for i in range(6):  # cooling fins of the supply
        k.slab(x - 50 + 18 * i, x - 47 + 18 * i, WALL - 84, WALL - 60, z - h / 2 + 8, z - h / 2 + 60, "black2")


def iron(k):
    """Transformers T1 to T4, the terminal strips on them, the two boards and the bars."""
    for n, q, ways in (
        ("T1", (1146, 1229, 566, 652), 8),
        ("T3", (1147, 1202, 668, 732), 5),
        ("T2", (1207, 1262, 668, 732), 5),
        ("T4", (1147, 1202, 740, 798), 5),
    ):
        x, z, w, h = mid(*q)
        k.slab(x - w / 2, x + w / 2, WALL - 128, WALL, z - h / 2 - 4, z - h / 2, "zinc2")
        k.transformer(x, WALL - 66, z - h / 2, w - 26, 72, h - 24, ways)
        tag(k, n, (q[0] + q[1]) / 2, q[3] + 6)
    for i, n in enumerate(("BB14", "BB15")):
        x, z, w, _ = mid(1214, 1254, 461 + 20 * i, 469 + 20 * i)
        k.slab(x - w / 2, x + w / 2, WALL - 26, WALL - 20, z - 9, z + 9, "copper")
        for s in (-1, 0, 1):
            k.bar(x + s * w * 0.36, 0, z, 5, WALL - 31, WALL - 26, "bright", "y", 6)
            if s:
                k.bar(x + s * w * 0.36, 0, z, 8, WALL - 20, WALL, "white", "y", 10)
        tag(k, n, 1272, 465 + 20 * i)
    x, z, _, h = mid(1284, 1300, 680, 746)
    for s in (-1, 1):
        n = k._add(
            [
                (x + s * 9, WALL - 8, z - h / 2),
                (x + s * 9, WALL - 158, z - h / 2),
                (x + s * 9, WALL - 158, z + h / 2),
                (x + s * 9, WALL - 8, z + h / 2),
            ]
        )
        u0, v0, u1, v1 = k.rects["pcb"][0]
        uv = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        k.poly([n, n + 1, n + 2, n + 3] if s < 0 else [n + 3, n + 2, n + 1, n], uv if s < 0 else uv[::-1])
        k.slab(*sorted((x + s * 7, x + s * 8.8)), WALL - 158, WALL - 8, z - h / 2, z + h / 2, "green")
        for i in range(4):
            k.slab(
                *sorted((x + s * 9, x + s * 17)),
                WALL - 140 + 32 * i,
                WALL - 124 + 32 * i,
                z - 40 + 22 * (i % 3),
                z - 26 + 22 * (i % 3),
                "black2",
            )
    x, z, w, _ = mid(1211, 1261, 765, 779)
    front(k, WALL).strip(x, z, 0, 8, w / 8 - 1, 30, ("red", "wireblue"))
    k.at(0, 0, 0)
    tag(k, "TB4", 1236, 757)


def leads(k):
    """Main leads from the 415 Hz bars to the contactors: their run is our own."""
    for i in range(3):
        px = 1300 + 38 * i
        x, z = P(px, 930)
        for n in ("A4K1", "A3K1", "A2K1", "A1K1"):
            cx, cz, w, h = mid(*MAIN[n])
            u = cx + w * 0.3 * (i - 1)
            k.cord(
                [(u, WALL - 72, cz - h * 0.36), (u, WALL - 78, cz - h * 0.56), (u + 4, WALL - 40, cz - h * 0.66)],
                5,
                "cable",
                6,
                3,
            )
        cx, cz, w, h = mid(*MAIN["A4K1"])
        u = cx + w * 0.3 * (i - 1)
        k.cord([(u + 4, WALL - 40, cz - h * 0.66), (x, WALL - 60, 700), (x, -168, 612)], 6.5, "cable", 7, 4)
        cx, cz, w, h = mid(*MAIN["A5K1"])
        u = cx + w * 0.3 * (i - 1)
        k.cord(
            [
                (u, WALL - 40, cz - h * 0.6),
                (u, WALL - 50, cz - h * 0.75),
                (x - 14, WALL - 80, 640),
                (x - 12, -168, 612),
            ],
            4,
            "cable",
            6,
            3,
        )
    x, z = P(1322, 372)
    cols = ("yellow", "wireblue", "white", "red", "yellow", "wireblue")
    k.loom(
        [(x - 14, WALL - 12, z - 30), (x - 14, WALL - 12, z - 400), (x - 10, WALL - 12, z - 720)],
        cols,
        2,
        4.4,
        (1, 0, 0),
        3,
        (1,),
    )
    a, za = P(1140, 450)
    k.loom(
        [
            (a - 26, WALL - 12, za + 100),
            (a - 26, WALL - 12, za - 620),
            (a + 30, WALL - 12, za - 722),
            (P(1236, 0)[0], WALL - 12, 800),
        ],
        cols,
        2,
        4.4,
        (1, 0, 0),
        4,
        (1,),
    )


def bars(k):
    """BB1 to BB3, 3 in apart, two screws 3/4 in apart, the lower one 16 in above the floor."""
    k.slab(F(1246), F(1456), -168, -160, 440, 552, "phenol")
    for i in range(3):
        x = P(1300 + 38 * i, 0)[0]
        k.slab(x - 19, x + 19, -176, -168, 392, 620, "copper")
        for z in (406.4, 425.5):
            k.bar(x, 0, z, 7, -184, -176, "bright", "y", 6)
        for z in (470, 530):
            k.bar(x, 0, z, 6, -181, -176, "steel", "y", 6)
        front(k, -176.6).label("tag_BB" + str(i + 1), 22, 10, x, 590)
        k.at(0, 0, 0)
        c = "cable"
        k.cord(
            [(x, -186, 400), (x, -194, 350), (F(1190), -206 - 8 * i, 318 - 30 * i), (F(1096), -204, 292)], 11, c, 8, 5
        )
        k.slab(x - 11, x + 11, -190, -184, 384, 436, "copper")
        k.bar(x, 0, 418, 5, -196, -190, "bright", "y", 6)


def entry(k):
    """Behind the cover with 12 screws: plate for the cable glands, terminal strip TB3 and the ground bar BB4."""
    x0, x1 = F(908), F(1118)
    k.slab(x0, x1, -362, -120, 127, 130, "zinc2")
    for x, y, r in ((F(960), -290, 17), (F(1046), -260, 46), (F(950), -190, 38)):
        k.at(x, y, 130).tube([(r, 0), (r, 3), (r * 1.25, 3), (r * 1.25, 14), (r, 16), (r, 18)], "steel", "z", 18)
        k.at(0, 0, 0)
    k.cord([(F(1046), -260, 2), (F(1046), -260, 180), (F(1064), -226, 262), (F(1100), -204, 292)], 24, "cable", 12, 5)
    k.cord([(F(960), -290, 2), (F(960), -290, 200), (F(968), -240, 300)], 9, "cablegrey", 8, 4)
    k.slab(x0, x1, -152, -148, 200, 430, "zinc2")
    rows = front(k, -152).strip(F(1013), 372, 0, 8, 15.2, 40, ("wireblue", "yellow"))
    k.label("tb3", 130, 14, F(1013), 344, 0.6)
    k.at(0, 0, 0)
    for i, (u, _, _) in enumerate(rows[0]):
        k.cord(
            [(u, -162, 342), (u - 4, -176, 318), (F(972) + 2 * i, -220, 296)],
            1.8,
            ("wireblue", "yellow", "white", "red")[i % 4],
            5,
            3,
        )
    k.slab(F(938), F(1088), -170, -164, 240, 262, "copper")
    for i in range(3):
        k.bar(F(958 + 55 * i), 0, 251, 6, -176, -170, "bright", "y", 6)
    k.cord([(F(1013), -178, 251), (F(1020), -200, 220), (F(1046), -236, 190)], 4, "green", 6)
    front(k, -170.6).label("tag_BB4", 22, 10, F(1072), 270 - 14)
    k.at(0, 0, 0)


ONE = 3  # the supply that comes apart


def chassis(k):
    supply(k, ONE, True)
    x0, x1, z0 = RACK[0] + 20, F(742), SHELF[ONE]
    y0, y1, h = -FY + 48, -14, 226
    k.slab(x0, x1, y0, y1, z0, z0 + 2, "zinc")
    k.slab(x0, x0 + 2, y0, y1, z0 + 2, z0 + h, "zinc")
    k.slab(x1 - 2, x1, y0, y1, z0 + 2, z0 + h, "zinc")
    k.slab(x0 + 2, x1 - 2, y1 - 2, y1, z0 + 2, z0 + h, "zinc")
    k.transformer(x0 + 92, -110, z0 + 2, 142, 96, 150, 8)
    for i in range(3):
        k.can(x0 + 44 + 72 * i, -290, z0 + 2, 31, 118)
    k.slab(x0 + 14, x0 + 218, -299, -281, z0 + 124, z0 + 127, "copper")
    for i, c in enumerate(("red", "wireblue", "yellow", "cable")):
        k.cord(
            [
                (x0 + 50 + 26 * i, -124, z0 + 152),
                (x0 + 60 + 26 * i, -180, z0 + 176),
                (x0 + 60 + 30 * i, -250, z0 + 160),
                (x0 + 50 + 46 * i, -290, z0 + 131),
            ],
            3.4,
            c,
            6,
            4,
        )


def sink(k):
    """Rectifiers and regulator transistors on finned plates."""
    x1, z0 = F(742) - 10, SHELF[ONE] + 6
    k.slab(x1 - 100, x1 - 92, -318, -40, z0, z0 + 170, "black2")
    for i in range(12):
        y = -318 + 25 * i
        k.slab(x1 - 92, x1 - 34, y, y + 3, z0, z0 + 170, "black2")
    for i in range(4):
        for j in range(2):
            k.on((x1 - 100, -290 + 70 * i, z0 + 46 + 78 * j), (0, -1, 0))
            k.tube([(17, 0), (17, 3), (12, 4), (12, 9), (10, 11)], "steel", "z", 16)
            for s in (-1, 1):
                k.bar(s * 13, 0, 0, 3, 3, 5, "bright", "z", 6)
            k.at(0, 0, 0)
    for i in range(3):
        y = -255 + 70 * i
        k.cord([(x1 - 112, y - 35, z0 + 46), (x1 - 124, y, z0 + 84), (x1 - 112, y + 35, z0 + 46)], 1.8, "red", 5, 3)


def card(k):
    x, z0 = RACK[0] + 20 + 206, SHELF[ONE] + 40
    k.slab(x, x + 1.6, -250, -50, z0, z0 + 150, "green")
    u0, v0, u1, v1 = k.rects["pcb"][0]
    n = k._add([(x - 0.3, -50, z0), (x - 0.3, -250, z0), (x - 0.3, -250, z0 + 150), (x - 0.3, -50, z0 + 150)])
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    for i in range(3):
        k.on((x, -90 - 55 * i, z0 + 110), (0, -1, 0)).tube([(8, 0), (8, 14), (7, 15)], "steel", "z", 12)
    for i in range(5):
        k.on((x, -80 - 36 * i, z0 + 60), (0, -1, 0)).slab(-10, 10, -4, 4, 0, 7, "black2")
    k.at(0, 0, 0)


def lid(k):
    x0, x1, z0 = RACK[0] + 20, F(742), SHELF[ONE] + 226
    k.slab(x0, x1, -FY + 50, -14, z0 + 0.4, z0 + 2, "zinc2")
    k.at((x0 + x1) / 2, -190, z0 + 2.4).label("grid", 260, 200)
    k.at(0, 0, 0)
    for x in (x0 + 10, x1 - 10):
        for y in (-314, -30):
            k.screw(x, y, z0 + 2, 4)


def lone(k, chute):
    """Contactor A5K1 in two pieces: its base with the coils, and the arc chute."""
    x, z, w, h = mid(*MAIN["A5K1"])
    w, h, d = w - 12, h - 12, 118
    if chute:
        k.slab(x - w / 2 + 5, x + w / 2 - 5, WALL - d, WALL - d * 0.84, z - h * 0.28, z + h * 0.28, "phenol", 3)
        for i in range(4):
            u = x - w / 2 + w * i / 3
            k.slab(u - 1.6, u + 1.6, WALL - d * 0.8, WALL - d * 0.55 - 1, z - h / 2, z + h / 2, "phenol")
        return
    k.slab(x - w / 2 - 6, x + w / 2 + 6, WALL - 5, WALL - 0.5, z - h / 2 - 6, z + h / 2 + 6, "zinc")
    k.slab(x - w / 2, x + w / 2, WALL - d * 0.5, WALL - 5, z - h / 2, z + h / 2, "black2", 1.5)
    for i in range(3):
        u = x + w * (i - 1) / 3
        for s in (-1, 1):
            v = z + s * h * 0.37
            k.slab(u - 11, u + 11, WALL - d * 0.62, WALL - d * 0.5, v - 13, v + 13, "brass")
            k.bar(u, 0, v + s * 5, 6, WALL - d * 0.62 - 5, WALL - d * 0.62, "bright", "y", 6)
            k.slab(u - 7, u + 7, WALL - d * 0.66, WALL - d * 0.56, z + s * h * 0.12 - 7, z + s * h * 0.12 + 7, "copper")
        k.slab(u - 6, u + 6, WALL - d * 0.8, WALL - d * 0.68, z - h * 0.2, z + h * 0.2, "copper")
        k.slab(u - 8, u + 8, WALL - d * 0.68, WALL - d * 0.5, z - 9, z + 9, "white")


def make(arts, mat, name, *draws):
    k = Works(arts, mat)
    for d in draws:
        d(k)
    return k.out(name)
