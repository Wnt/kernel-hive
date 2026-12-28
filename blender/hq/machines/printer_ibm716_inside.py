"""Works of the IBM 716, read from figures 3.1-1 (front), 3.1-2 (rear), 3.1-3 (left end), 3.1-4 (55 volt supply) and 3.2-1 (shafts) of the CE manual.

The scale of the front and the rear is the 52 inches between the casters. The pictures give no depths: those are ESTIMATE.
"""

import random

from machines import ibm71x_parts as parts
from machines import printer_ibm716_case as case
from machines.ibm7094_kit import K

FX, FY = 696, 352
GATE = (-589, 371, 98, 676)  # relay gate: left, right, foot, top
PIVOT = (427, -340)  # hinge of the gate, 12 1/2 in from the right end


def frame(arts, mat):
    """Base of channel iron, posts, the beam above the relay gate and the rails the units stand on."""
    k = K(arts, mat)
    for x0, x1, y0, y1 in ((-FX, FX, -FY - 8, -FY + 22), (-FX, 40, FY - 22, FY + 8), (430, FX, FY - 22, FY + 8)):
        k.slab(x0, x1, y0, y1, 90, 97, "frame")
    for x, w in ((-FX, 40), (FX - 40, 40)):
        for y in (-FY, FY - 26):
            k.slab(x, x + w, y, y + 5, 90, 930, "frame")
            k.slab(*((x, x + 5) if x < 0 else (x + w - 5, x + w)), y, y + 26, 90, 930, "frame")
        for z in (690, 906):
            k.slab(x + (0 if x < 0 else w - 5), x + (5 if x < 0 else w), -FY + 26, FY - 26, z, z + 24, "frame")
    k.slab(-FX + 40, FX - 40, -FY, -FY + 6, 683, 731, "frame")
    k.slab(-440, FX - 40, FY - 10, FY - 4, 640, 664, "frame")
    for y in (-200, 40, 250):
        k.slab(-440 if y > 200 else -FX + 5, FX - 5, y, y + 30, 683, 707, "frame")
    for x in (-620, 575):
        k.at(x + 20, -FY - 0.2, 707).tube([(7, -6), (7, 0)], "steel", "y", 6)
    return [k.out("frame")]


def relay_gate(arts, mat):
    """Gate with the wire contact relays, 9 rows in two bays, contactors, and the rows of tubes and capacitors at its foot."""
    x0, x1, z0, z1 = GATE
    y = -308
    k = K(arts, mat)
    for a, b, c, d in (
        (x0, x1, z0, z0 + 14),
        (x0, x1, z1 - 14, z1),
        (x0, x0 + 14, z0, z1),
        (x1 - 14, x1, z0, z1),
        (-287, -257, z0, z1),
    ):
        k.slab(a, b, y - 12, y + 14, c, d, "frame")
    k.slab(x0 + 14, x1 - 14, y + 10, y + 14, z0 + 14, z1 - 14, "crackle")
    k.at(0, y, 0)
    la, lb, ra = -565, -295, -250
    small, big = 20.4, 46.0
    for z, h, n in ((632, 38, 13), (575, 38, 5), (468, 36, 9), (418, 36, 9)):
        parts.relays(k, la, la + n * small, z, z + h, n, n, 32)
    for i, z in enumerate((632, 575, 524, 468, 418)):
        parts.relays(k, lb - 38, lb, z, z + 38, 1, i, 32)
    for i, (z, n) in enumerate(((632, 9), (575, 9), (524, 9), (468, 5), (418, 9))):
        parts.relays(k, ra, ra + n * big, z, z + 40, n, 2 * i, 32)
    parts.relays(k, 190, 345, 632, 674 - 4, 3, 5, 32)
    parts.relays(k, la, la + 2 * small, 366, 398, 2, 1, 32)
    parts.relays(k, la, la + 11 * 24, 312, 350, 11, 3, 32)
    parts.relays(k, la, la + 4 * 24, 262, 298, 4, 6, 32)
    parts.relays(k, ra, ra + 4 * 20, 312, 354, 4, 2, 32)
    parts.relays(k, 290, 345, 262, 298, 3, 4, 32)
    for i in range(4):  # contactors
        x = 78 + 52 * i
        k.slab(x, x + 44, -26, 0, 300, 356, "white", 2)
        k.slab(x + 7, x + 37, -40, -26, 310, 346, "alu", 2)
    for a, n, d in ((la, 7, 24), (ra, 14, 24.4)):  # bottom row: relays with round ends
        for i in range(n):
            x = a + d * i
            k.slab(x + 1, x + d - 1, -34, 0, 122, 186, "bakelite", 1)
            k.at(x + d / 2, y - 20, 0).tube([(d * 0.42, 118), (d * 0.42, 140)], "white", "z", 12)
            k.at(0, y, 0)
    for a, n in ((-385, 4), (130, 9)):
        for i in range(n):
            k.at(a + 23.5 * i + 11, y - 18, 0).tube([(9, 124), (9, 176), (6, 180)], "zinc", "z", 12)
    k.at(0, y, 0)
    parts.wires(k, ra, ra + 14 * 24.4, -36, 190, 218, 30, 1, "wire_w", 10)
    parts.wires(k, la, la + 7 * 24, -36, 190, 218, 14, 2, "wire_w", 10)
    k.at()
    for z in (612, 556, 508, 402):
        parts.loom(k, [(-240, y - 6, z), (-60, y - 12, z - 5), (140, y - 8, z), (344, y - 6, z - 4)], 6, 6)
    parts.loom(k, [(x1 - 20, y + 24, 640), (x1 - 20, y + 30, 460), (x1 - 24, y + 26, 200)], 20, 9)
    return [k.out("relay_gate")]


def print_unit(arts, mat):
    """Bank of 120 type wheels with their shafts and side plates."""
    k = K(arts, mat)
    a, b = case.PX[0] + 28, case.PX[1] - 28
    y, z, r = -101, 1072, 34
    for x in (a - 12, b + 4):
        k.ex([(-200, 960), (-68, 960), (-68, 1030), (-100, 1130), (-170, 1148), (-200, 1120)], x, x + 8, "zinc")
    k.at(0, y, z).tube([(r - 1.6, a), (r - 1.6, b)], "grey", "x", 28)
    k.at()
    parts.band(k, parts.arc(y, z, r, -80, 170, 16), a, b, "grey", "wheels", back=False)
    for i in range(61):
        k.at(a + (b - a) * i / 60, y, z).tube([(r + 0.8, -0.5), (r + 0.8, 0.5)], "black", "x", 18)
    for yy, zz, rr in ((-150, 1118, 8), (-176, 1080, 10), (-150, 1006, 12), (-182, 1030, 7)):
        k.at(0, yy, zz).tube([(rr, a - 24), (rr, b + 24)], "steel", "x", 12)
    k.at()
    k.slab(a, b, -196, -150, 1040, 1060, "zinc", 2)
    for i in range(40):  # print arms
        x = a + (b - a) * (i + 0.5) / 40
        k.slab(x - 1.4, x + 1.4, -186, -118, 1088, 1098, "steel", floor=False)
        k.slab(x - 1.4, x + 1.4, -192, -184, 1060, 1100, "copper", floor=False)
    for x in (a - 40, b + 14):
        parts.wheel(k, x, -112, 1010, 36, 10, "gear", 5, 30)
        parts.wheel(k, x, -156, 1066, 22, 10, "gear", 0, 24)
    return [k.out("print_unit")]


def analyzer(arts, mat):
    """Analyzer unit with its fan of 120 wires, and below it the dark roller cover."""
    k = K(arts, mat)
    a, b = -230, 110
    for x in (a - 16, b + 8):
        k.ex([(-260, 740), (-90, 740), (-90, 950), (-260, 950)], x, x + 8, "crackle")
    k.slab(a, b, -236, -110, 880, 950, "bakelite", 1)
    k.slab(a, b, -252, -236, 936, 952, "white", 1)
    k.slab(a, b, -252, -236, 878, 892, "white", 1)
    for i in range(40):
        x = a + (b - a) * (i + 0.5) / 40
        k.slab(x - 2, x + 2, -256, -252, 939, 949, "copper", floor=False)
        k.slab(x - 2, x + 2, -256, -252, 880, 890, "copper", floor=False)
    rnd = random.Random(716)
    for i in range(48):
        x = a + (b - a) * (i + 0.5) / 48
        e = b + 20 if i % 2 else a - 20
        m = x + (e - x) * 0.4
        z = 900 + rnd.uniform(-6, 34)
        parts.loom(
            k,
            [
                (x, -254, 942 if i % 3 else 884),
                (x + (m - x) * 0.3, -272 - rnd.uniform(0, 8), z),
                (m, -276 - rnd.uniform(0, 8), z - 6),
                (e, -264, 912 + rnd.uniform(-16, 16)),
            ],
            1.6,
            3,
            "wire_w" if i % 4 else "wire",
            2,
        )
    k.at(0, -176, 806).tube([(56, a), (58, a + 2), (58, b - 2), (56, b)], "black", "x", 32)
    k.tube([(12, a - 40), (12, b + 40)], "steel", "x", 12)
    k.at()
    k.slab(a - 40, b + 40, -240, -110, 736, 746, "zinc")
    for x in (a + 4, b - 50):
        k.slab(x, x + 40, -258, -240, 716, 776, "alu", 1)
    return [k.out("analyzer")]


def oil_and_clutch(arts, mat):
    """At the left: master circuit breakers, oil pump that feeds the bearings, its capacitor, and the magnetic clutch in its cover."""
    k = K(arts, mat)
    k.slab(-520, -296, -210, 10, 736, 742, "zinc")
    k.slab(-513, -300, -216, -60, 742, 836, "crackle", 3)
    k.slab(-490, -368, -206, -90, 844, 962, "black", 3)
    k.slab(-520, -308, -216, -66, 836, 844, "zinc")
    k.slab(-414, -400, -207.5, -206, 868, 936, "alu", floor=False)
    k.at(-322, -180, 0).tube([(24, 846), (24, 950), (20, 954)], "zinc", "z", 20)
    for dx in (-8, 8):
        k.at(-322 + dx, -180, 0).tube([(3, 954), (3, 964)], "brass", "z", 8)
    k.at()
    for x in (-560, -300):
        k.slab(x, x + 8, -200, -66, 736, 1110, "zinc")
    k.slab(-552, -300, -190, -70, 976, 986, "zinc")
    parts.cams(k, -510, -340, -120, 1040, 8, 28, 11)
    k.slab(-540, -310, -196, -188, 1090, 1130, "white")
    for i in range(12):
        x = -530 + 18.6 * i
        k.slab(x, x + 11, -200, -196, 1096, 1124, "copper", floor=False)
    parts.wheel(k, -548, -120, 1040, 44, 10, "gear", 5, 32)
    parts.loom(
        k, [(-540, -200, 1100), (-566, -196, 1040), (-572, -180, 940), (-560, -170, 850), (-520, -160, 800)], 8, 7
    )
    return [k.out("oil_and_clutch")]


def cam_unit(arts, mat):
    """Card and print cycle circuit breakers: two bays across the rear, their contacts in rows and three cam shafts."""
    k = K(arts, mat)
    for x in (-392, -4, 402):
        k.ex([(170, 690), (330, 690), (330, 1000 - 28), (170, 1000 - 28)], x - 4, x + 4, "alu")
    for j, (a, b) in enumerate(((-372, -20), (22, 386))):
        for i, (y, z, n) in enumerate(((286, 890, 20), (250, 838, 18), (286, 780, 20))):
            parts.cams(k, a, b, y, z, n, 21, 10 * j + i)
        k.on((0, 336, 0), (-1, 0, 0))
        for z in (926, 746, 682):
            k.slab(-b, -a, z, z + 40, 0, 6, "white", 0.8)
            m = (a + b) / 2
            for p, q in ((-b, -m - 4), (-m + 4, -a)):
                k.quad([(p, z + 3, 6.3), (q, z + 3, 6.3), (q, z + 37, 6.3), (p, z + 37, 6.3)], "contacts")
        k.at()
        parts.loom(k, [(a, 350, 914), (a + 100, 356, 906), (b - 90, 352, 912), (b, 350, 904)], 9, 8)
        parts.loom(k, [(a, 350, 734), (a + 90, 354, 728), (b - 60, 356, 732), (b, 348, 724)], 11, 8)
    return [k.out("cam_unit")]


def drive(arts, mat):
    """Motor and generator at the rear, with the belts and pulleys that take their turning up to the shafts."""
    k = K(arts, mat)
    for x0, x1, z, r, plate in ((-432, -176, 461, 68, False), (-500, -196, 226, 84, True)):
        k.at(0, 236, z).tube(
            [(r - 22, x0 - 6), (r - 6, x0), (r, x0 + 12), (r, x1 - 12), (r - 6, x1), (r - 22, x1 + 6)], "motor", "x", 32
        )
        k.tube([(r + 1.5, x0 + 26), (r + 1.5, x0 + 34)], "black", "x", 32)
        k.tube([(r + 1.5, x1 - 34), (r + 1.5, x1 - 26)], "black", "x", 32)
        k.tube([(10, x0 - 70), (10, x0)], "steel", "x", 12)
        k.at()
        k.slab(x0 + 20, x1 - 20, 176, 296, z - r - 14, z - r + 6, "crackle")
        if plate:
            k.slab(-372, -310, 236 + r, 236 + r + 1.4, z - 10, z + 14, "alu", floor=False)
    k.slab(-520, -150, 150, 322, 368, 380, "frame")
    for x in (-512, -166):
        k.slab(x, x + 8, 156, 316, 98, 368, "frame")
    k.slab(-520, -150, 150, 322, 98, 129, "frame")
    for z, r in ((461, 40), (226, 46), (800, 112)):
        k.at(-556, 236, z).tube(
            [(r - 3, -18), (r, -14), (r - 5, -7), (r, 0), (r - 5, 7), (r, 14), (r - 3, 18)], "alu", "x", 36
        )
        k.tube([(r * 0.3, -26), (r * 0.3, 24)], "steel", "x", 16)
    k.at()
    for dx in (-7, 7):  # belts
        for (za, ra), (zb, rb) in (((226, 45), (461, 39)), ((461, 39), (800, 111))):
            for s in (-1, 1):
                parts.band(k, [(236 + s * ra, za), (236 + s * rb, zb)], -560 + dx, -552 + dx, "belt")
    for x in (-600, -520):
        k.slab(x, x + 10, 196, 276, 690, 900, "zinc")
    k.at(-470, 236, 0).tube([(9, 560), (9, 760)], "steel", "z", 12)  # upright shaft with its worm
    k.tube([(26, 640), (26, 662)], "gear", "z", 24)
    k.at()
    return [k.out("drive")]


def timer(arts, mat):
    """Dynamic timer: a dial under a clear cover on the left of the rear."""
    k = K(arts, mat)
    k.slab(-560, -418, 200, 330, 926, 934, "zinc")
    k.at(-490, 262, 0).tube([(58, 934), (60, 937), (60, 952), (57, 954)], "black", "z", 36)
    k.tube([(48, 954), (48, 955)], "grey", "z", 32)
    k.tube([(8, 955), (8, 962)], "steel", "z", 12)
    k.at()
    for i in range(24):
        k.at(-490, 262, 954, rz=15 * i)
        k.slab(48.5, 55, -0.6, 0.6, 0, 0.5, "white", floor=False)
    k.at()
    return [k.out("timer")]


def connectors(arts, mat):
    """Four shoe connectors in their frame, and the plate above them."""
    from machines.reader_ibm711_inside import flip

    k = K(arts, mat)
    y = 236
    k.slab(-14, 424, y - 40, y - 34, 118, 440, "zinc")
    for x in (-14, 418):
        k.slab(x, x + 6, y - 40, y + 34, 118, 440, "zinc")
    k.on((0, y, 0), (-1, 0, 0))
    k.m = k.m @ flip()
    for i in range(4):
        parts.connector(k, -368 + 109 * i, -16, 138, 424, 76)
    k.at()
    k.slab(-92, 412, y - 10, y - 4, 470, 590, "white")
    k.slab(150, 300, y - 4, y + 4, 552, 570, "black", 1)
    for i in range(7):
        parts.loom(
            k,
            [
                (388 - 62 * i, y + 4, 474),
                (380 - 62 * i, y + 22, 456),
                (350 - 50 * i, y + 26, 446),
                (330 - 46 * i, y + 8, 432),
            ],
            6,
            6,
            "wire" if i % 2 else "loom",
            3,
        )
    return [k.out("connectors")]


def supply55(arts, mat):
    """55 volt supply: twelve capacitors under bus bars, resistor, fuses and the transformer."""
    k = K(arts, mat)
    k.on((0, -180, 0))
    k.slab(-560, -160, 130, 640, -6, 0, "zinc")
    x0, x1 = -480, -190
    for r in range(3):
        for c in range(4):
            x, z = x0 + 38 + 72 * c, 610 - 50 - 52 * r
            k.at(x, -180, z).tube([(25, 0), (25, -40), (22, -42)], "zinc", "y", 20)
            k.tube([(20, -42), (20, -43)], "bakelite", "y", 16)
    k.on((0, -180, 0))
    for r in range(3):
        for d in (-11, 11):
            z = 560 - 52 * r + d
            k.slab(x0 + 6, x1 - 2, z - 4, z + 4, 43, 46, "steel", floor=False)
    for c in range(2):
        for r in range(2):
            m = k.m
            k.m = parts_turn(m, x0 + 74 + 144 * c, 534 - 52 * r)
            k.slab(-24, 24, -24, 24, 47, 50, "steel", 0.8, floor=False)
            k.m = m
    k.at(0, -204, 410).tube([(14, x0 + 20), (14, x1 - 10)], "bakelite", "x", 16)
    for i in range(14):
        k.at(x0 + 34 + 17 * i, -204, 410).tube([(18, 0), (18, 3)], "black", "x", 14)
    k.on((0, -180, 0))
    k.quad([(-552, 380, 7), (-514, 380, 7), (-514, 548, 7), (-552, 548, 7)], "contacts")
    k.slab(-552, -514, 380, 548, 0, 6.8, "bakelite")
    for i in range(4):
        k.slab(-556, -496, 236 + 32 * i, 260 + 32 * i, 0, 8, "bakelite", 1)
        k.at(0, -196, 248 + 32 * i).tube([(8, -540), (8, -512)], "white", "x", 12)
        for x in (-552, -512):
            k.tube([(9, x), (9, x + 12)], "brass", "x", 12)
        k.on((0, -180, 0))
    k.slab(-450, -230, 160, 280, 0, 86, "crackle", 3)
    k.at(-340, -224, 0).tube([(40, 134), (46, 146), (46, 160)], "copper", "z", 24)
    k.tube([(46, 280), (46, 294), (40, 306)], "copper", "z", 24)
    k.at()
    for i in range(4):
        parts.loom(
            k,
            [
                (-420 + 50 * i, -250, 300),
                (-424 + 48 * i, -258, 340),
                (-430 + 50 * i, -246, 380),
                (-430 + 50 * i, -222, 400),
            ],
            4,
            6,
            "loom" if i % 2 else "copper",
            3,
        )
    return [k.out("supply55")]


def parts_turn(m, x, y):
    from math import radians

    from mathutils import Matrix

    return m @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(radians(45), 4, "Z")


def fuse_panel(arts, mat):
    """Fuse panel at the left end: 24 signal fuses, terminals, cartridge fuses and the electronics of the dynamic timer."""
    k = K(arts, mat)
    x = -FX + 34
    k.on((x, 0, 0), (0, -1, 0))  # local x runs to the front
    a, b, c, d = -212, 300, 120, 640
    k.slab(a, b, c, d, -5, 0, "zinc")
    for p, q, r, s in ((a, b, d - 5, d), (a, b, c, c + 5), (a, a + 5, c, d), (b - 5, b, c, d)):
        k.slab(p, q, r, s, 0, 12, "zinc")
    k.slab(a + 26, b - 26, 490, 554, 0, 10, "black", 1)
    for i in range(24):
        u = a + 40 + 19 * i
        k.slab(u - 3, u + 3, 504, 540, 10, 16, "bakelite", 1)
        k.slab(u - 5, u + 5, 536, 550, 10, 13, "brass", floor=False)
        k.slab(u - 5, u + 5, 494, 506, 10, 13, "brass", floor=False)
    for u, v, z, h in ((20, 270, 572, 18), (-90, 270, 430, 36)):
        k.quad([(u, z, 9), (v, z, 9), (v, z + h, 9), (u, z + h, 9)], "contacts")
        k.slab(u, v, z, z + h, 0, 8.8, "bakelite")
    k.at(x - 14, 0, 612).tube([(11, -250), (11, -80)], "zinc", "y", 16)
    k.on((x, 0, 0), (0, -1, 0))
    k.slab(a + 8, 20, 256, 392, 0, 4, "crackle")
    k.slab(a + 8, 20, 256, 306, 0, 20, "zinc", 2)
    k.slab(a + 40, a + 100, 306, 366, 4, 22, "black", 2)
    for u, t in ((-88, 60), (-60, 34), (0, 30)):
        k.at(x - 14, -u, 306).tube(
            [(9, 0), (9, 14), (8, 16), (8, t - 6), (4, t)], "glass" if t > 50 else "black", "z", 14
        )
    k.on((x, 0, 0), (0, -1, 0))
    for u in (-140, -106, -72, 100, 136, 172):
        k.slab(u - 14, u + 14, 146, 240, 0, 8, "bakelite", 1)
        k.at(x - 16, -u, 0).tube([(7, 160), (7, 226)], "white", "z", 12)
        k.tube([(8, 154), (8, 170)], "brass", "z", 12)
        k.tube([(8, 216), (8, 232)], "brass", "z", 12)
        k.on((x, 0, 0), (0, -1, 0))
    k.at()
    for i, r in enumerate((9, 7, 7, 5)):
        parts.loom(
            k,
            [
                (x - 10, 200, 470 - 26 * i),
                (x - 14, 130, 464 - 22 * i),
                (x - 14, 30, 414 - 4 * i),
                (x - 14, -120, 404 + 4 * i),
                (x - 12, -270, 412),
            ],
            r,
            7,
            "loom",
            4,
        )
    for i in range(12):
        parts.loom(
            k, [(x - 9, 60 - 27 * i, 432), (x - 16, 64 - 26 * i, 420), (x - 14, 50 - 24 * i, 408)], 1.8, 4, "wire_w", 3
        )
    return [k.out("fuse_panel")]


def switches(arts, mat):
    """Seven toggle switches under the lid at the right of the top."""
    k = K(arts, mat)
    k.slab(500, 660, -170, 30, 940, 944, "zinc")
    for i in range(7):
        x, y = 530 + 50 * (i % 3), -130 + 60 * (i // 3)
        k.at(x, y, 944).tube([(8, 0), (8, 4)], "steel", "z", 12)
        k.at(x, y, 946, rx=18).tube([(2.5, 0), (4, 18), (3, 20)], "chrome", "z", 10)
    k.at()
    return [k.out("switches")]


def harness(arts, mat):
    """Thick looms from the control panel, behind the hinge of the gate, to the rear."""
    k = K(arts, mat)
    for i in range(4):
        z = 640 - 90 * i
        parts.loom(
            k,
            [
                (566, -60 + 30 * i, z),
                (520, -150 + 20 * i, z - 10),
                (490, -200 + 50 * i, z - 60),
                (480, -120 + 60 * i, 180 - 10 * i),
                (460, 20 + 30 * i, 130),
            ],
            20 - 2 * i,
            9,
        )
    parts.loom(k, [(500, -120, 900), (430, -160, 840), (400, -100, 760), (460, 20, 720), (470, 180, 700)], 16, 9)
    parts.loom(k, [(470, 180, 700), (474, 236, 560), (466, 236, 380), (450, 236, 170)], 18, 9)
    return [k.out("harness")]
