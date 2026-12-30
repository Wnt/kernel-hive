"""Frame 04 with its power supplies, and frame 08, where the cables of the other frames meet.

Places of PS1 to PS10, TR1 to TR3, the logic gate A1, the receptacles and the strip G12 to G27: installation book INST 290 and 291, 16 MB
version. The figures give outlines only, so the faces of the supplies are an ESTIMATE.
"""

from machines.cpu_ibm3033 import layout as lay
from machines.cpu_ibm3033.kit import cos as kcos
from machines.cpu_ibm3033.kit import sin as ksin
from machines.cpu_ibm3033.layout import FOOT, FRAMES, IN0, IN1, TOP, x4, z4

Y0 = IN0 + 62  # fronts of the supplies


def supply(k, name, coarse=True):
    """One supply: perforated chassis, heat sink, two output blocks E1 and E2 at its right end."""
    _, a, b, z0, z1 = next(s for s in lay.SUPPLIES if s[0] == name)
    x0, x1 = x4(a) + 3, x4(b) - 3
    z0, z1 = z0 + 5, z1 - 5
    t = 118  # the part with the terminals
    k.block(x0, x1 - t, Y0, IN1 - 62, z0, z1, "chassis", rear=True)
    k.tiled("front", "holes", x0 + 96, x1 - t - 8, z0 + 10, z1 - 10, Y0 - 0.5, (100, 60))
    for i in range(6 if coarse else 9):  # heat sink
        q = x0 + 8 + 78 * i / (6 if coarse else 9)
        k.slab(q, q + 3.4, Y0 - 34, Y0, z0 + 12, z1 - 40, "core")
    k.slab(x0 + 6, x0 + 88, Y0 - 6, Y0, z0 + 10, z1 - 38, "core")
    k.front(name, x0 + 28, x0 + 62, z1 - 26, z1 - 13, Y0 - 0.6)
    k.slab(x1 - t, x1, Y0 + 26, IN1 - 62, z0, z1, "charcoal")
    m = (z0 + z1) / 2
    for e, z in (("E1", m + 48), ("E2", m - 48)):
        k.slab(x1 - t + 22, x1 - 16, Y0 + 4, Y0 + 26, z - 26, z + 18, "phenol")
        k.front(e, x1 - t + 60, x1 - t + 76, z + 20, z + 30, Y0 + 25.4)
        for q in (x1 - t + 44, x1 - 38):
            k.slab(q - 12, q + 12, Y0 - 1, Y0 + 4, z - 20, z + 12, "copper")
            k.at(q, Y0 - 1, z).tube([(6, -7), (6, 0)], "brass", "y", 6)
            k.at()
    if not coarse:
        k.slab(x1 - t - 2, x1 - t + 6, Y0 - 3, Y0 + 26, z0 + 8, z1 - 8, "chassis")
        for z in (m + 48, m - 48):
            for q, c in ((x1 - t + 44, "wireblack"), (x1 - 38, "wirered")):
                k.slab(q - 6, q + 6, Y0 - 5, Y0 - 1, z - 42, z - 6, "steel")
    return x0, x1, z0, z1


def leads(k, name, seed, coarse=True):
    """Heavy cables from the output blocks to the post beside frame 03."""
    _, _a, b, z0, z1 = next(s for s in lay.SUPPLIES if s[0] == name)
    x1, m = x4(b) - 3, (z0 + z1) / 2
    inner = name in ("PS5", "PS6", "PS7", "PS8", "PS9")
    run = x4(0.647) + 12 * (seed - 5) if inner else x4(0.946) + 11 * seed
    for j, z in enumerate((m + 48, m - 48)):
        for i, (q, c) in enumerate(((x1 - 74, "wireblack"), (x1 - 38, "wirered"))):
            y = Y0 - (14 if coarse else 24) - 12 * (2 * j + i)
            r = run
            tail = (
                [(r, y, 300 - 9 * j), (r + 4, Y0 + 90, 262 - 9 * j)]
                if inner
                else [(r, y, 1010 - 60 * (seed - 1) + 8 * i), (x4(1) - 46, IN0 + 104, 1050 - 50 * (seed - 1))]
            )
            if not coarse:
                tail = [(r, y, 330 - 9 * j)]
            k.bend(
                [
                    (q, Y0 - 9, z - 22),
                    (q + 4, y - 4, z - 44),
                    (r - 10, y - 5, z - 38),
                    (r, y, z - 50 + (0 if inner or seed == 1 else 30) - 6 * j),
                    *tail,
                ],
                5.5,
                c,
                5 if coarse else 7,
                2 if coarse else 4,
            )


def transformer(k, x0, x1, z0, z1, name):
    """Laminated core with two coils."""
    y0, y1 = IN0 + 110, IN1 - 120
    w, h = x1 - x0, z1 - z0
    k.slab(x0, x1, y0, y1, z0, z0 + h * 0.2, "core")
    k.slab(x0, x1, y0, y1, z1 - h * 0.2, z1, "core")
    n = 3
    for i in range(n):
        q = x0 + w * (i + 0.5) / n
        k.slab(q - w * 0.05, q + w * 0.05, y0, y1, z0 + h * 0.2, z1 - h * 0.2, "core")
        k.slab(q - w * 0.145, q + w * 0.145, y0 - 26, y1 + 20, z0 + h * 0.24, z1 - h * 0.24, "coil", 6)
        k.slab(q - w * 0.147, q + w * 0.147, y0 - 27, y0 - 20, z0 + h * 0.46, z0 + h * 0.54, "yellow")
    k.front(name, (x0 + x1) / 2 - 13, (x0 + x1) / 2 + 13, z1 - h * 0.17, z1 - h * 0.17 + 11, y0 - 0.6)
    for i in range(6):
        k.at(x0 + w * (i + 0.5) / 6, y0 + 20, z1).tube([(4, 0), (4, 12)], "brass", "z", 6)
    k.at()


def frame_04(k, coarse=True, without=()):
    x0, x1, _, _ = FRAMES["04"]
    # gate A1, upper left, with its connectors E7 to E13
    a, b, z1, z0 = x4(0.045), x4(0.375), z4(258), z4(356)
    k.block(a, b, IN0 + 70, IN1 - 90, z0, z1, "chassis", rear=True)
    c, d, e, f = x4(0.09), x4(0.283), z4(345), z4(272)
    k.slab(c - 10, d + 10, IN0 + 62, IN0 + 70, e - 10, f + 10, "frame")
    for i in range(2):
        q = c + (d - c) * i / 2
        k.block(q + 2, q + (d - c) / 2 - 2, IN0 + 34, IN0 + 64, e, f, "deep", f"cards{i}")
    for i in range(7):
        z = z1 - 24 - (z1 - z0 - 40) * i / 6.4
        k.slab(b - 40, b - 10, IN0 + 50, IN0 + 70, z - 17, z + 7, "plastic")
        k.bend(
            [
                (b - 25, IN0 + 48, z - 5),
                (b - 8, IN0 + 30, z - 1),
                (b + 12, IN0 + 38, z + 34),
                (b + 16, IN0 + 84, TOP - 96),
            ],
            5,
            "flatcable",
            6,
            3,
        )
    for name, *_ in lay.SUPPLIES:
        if name in without:
            continue
        supply(k, name, coarse)
        leads(k, name, int(name[2:]), coarse)
    # shelves and posts between the columns
    for q in (x4(0.302), x4(0.6405), x4(0.953)):
        k.slab(q - 9, q + 3, Y0 + 60, IN1 - 60, FOOT + 40, TOP - 40, "frame")
    for z in (z4(690), z4(421) + 8):
        k.slab(x4(0.64), x4(0.955), Y0 + 20, IN1 - 60, z - 10, z - 3, "frame")
    k.slab(x4(0.02), x4(0.64), Y0 + 20, IN1 - 60, z4(697), z4(690), "frame")
    transformer(k, x4(0.036), x4(0.161), z4(633), z4(585), "TR3")
    transformer(k, x4(0.076), x4(0.161), z4(669), z4(638), "TR2")
    transformer(k, x4(0.173), x4(0.292), z4(669), z4(625), "TR1")
    k.slab(x4(0.036), x4(0.076), IN0 + 90, IN1 - 90, z4(688), z4(634), "chassis")
    k.slab(x4(0.036), x4(0.292), IN0 + 90, IN1 - 90, z4(688), z4(670), "chassis")
    a, b, z0, z1 = x4(0.173), x4(0.292), z4(622), z4(585)
    k.block(a, b, IN0 + 90, IN1 - 90, z0, z1, "chassis")
    k.tiled("front", "holes", a + 8, b - 8, z0 + 8, z1 - 24, IN0 + 89.5, (100, 60))
    k.front("PS10", a + 20, a + 54, z1 - 20, z1 - 7, IN0 + 89.4)
    # the two blowers above the transformers
    a, b, z0, z1 = x4(0.04), x4(0.292), z4(570), z4(372)
    k.block(a, b, IN0 + 120, IN1 - 70, z0, z1, "blower")
    for i in range(2):
        q, z, y = (a + b) / 2, z0 + (z1 - z0) * (i + 0.5) / 2, IN0 + 120
        k.on((q, y, z))
        k.ring(138, 152, -1, 16, "charcoal", 24)
        k.tube([(138, 0.3), (138, 0.5)], "deep", "z", 24)
        for s in range(5):  # blades, twisted
            c0, s0, c1, s1 = kcos(72 * s), ksin(72 * s), kcos(72 * s + 52), ksin(72 * s + 52)
            n = k._add([(30 * c0, 30 * s0, 9), (132 * c0, 132 * s0, 9), (132 * c1, 132 * s1, 2), (30 * c1, 30 * s1, 2)])
            k.poly([n, n + 1, n + 2, n + 3], "core")
        for r in (126, 96, 66):
            k.ring(r - 2, r + 2, 14, 18, "steel", 20)
        for s in range(3):
            k.at()
            k.on(
                (q, y - 14, z),
                (kcos(120 * s + 30), 0, ksin(120 * s + 30)),
                (-ksin(120 * s + 30), 0, kcos(120 * s + 30)),
            )
            k.box(110, 5, 3, "steel", x=84)
        k.at()
        k.at(q, y - 24, z).tube([(26, 0), (30, 6)], "core", "y", 16)
        k.at()
        k.slab(q + 118, q + 160, y - 26, y, z - 120, z - 86, "phenol")
    # signal harness from A1 to the strip at the right post
    zt = TOP - 74
    for i in range(5):
        k.bend(
            [
                (x4(0.375), IN0 + 100, zt - 13 * i),
                (x4(0.6), IN0 + 96, zt - 10 - 13 * i),
                (x4(0.9), IN0 + 98, zt - 6 - 13 * i),
                (x1 - 92 - 8 * i, IN0 + 92, zt - 60 - 8 * i),
                (x1 - 88 - 6 * i, IN0 + 74, z4(440) + 40 * i),
            ],
            6,
            "flatdark" if i % 2 else "flatcable",
            6,
            3,
        )
    for q in (0.45, 0.56, 0.7, 0.82):
        k.slab(x4(q), x4(q) + 9, IN0 + 86, IN0 + 108, zt - 74, zt + 10, "tie")
    # receptacles J25 to J22
    a, b, z0, z1 = x4(0.296), x4(0.562), z4(752), z4(728)
    k.block(a, b, IN0 + 40, IN0 + 190, z0, z1, "chassis")
    for i, n in enumerate(("J25", "J24", "J23", "J22")):
        q = a + (b - a) * (i + 0.5) / 4
        k.at(q, IN0 + 40, (z0 + z1) / 2 + 6).tube([(24, -14), (26, 0)], "charcoal", "y", 16)
        k.at(q, IN0 + 26, (z0 + z1) / 2 + 6).tube([(18, -1), (18, 0)], "white", "y", 14)
        k.at()
        k.front(n, q - 13, q + 13, z0 + 5, z0 + 16, IN0 + 39.4)
    # strip G12 to G27 on the right post
    q = x1 - 46
    k.slab(q - 34, q, IN0 + 60, IN0 + 80, z4(442), z4(352), "chassis")
    for i in range(16):
        z = z4(355) - 18.4 * i
        k.slab(q - 32, q - 3, IN0 + 48, IN0 + 60, z - 14, z, "plastic")
        k.slab(q - 24, q - 12, IN0 + 46, IN0 + 48, z - 11, z - 3, "white")
    for z in (1066, 1010, 954, 898):  # clamps of the cables to frame 03
        k.slab(x1 - 64, x1 - 40, IN0 + 90, IN0 + 122, z - 9, z + 9, "steel")
    k.slab(x0 + 2, x1 - 2, IN1 + 1, IN1 + 3, FOOT, TOP, "void")


def frame_08(k, coarse=True):
    """Cables between frames 01, 02 and 03: tailgates 03Y at the left, 01X at the rear, the box 08W on the floor plate."""
    x0, x1, _, _ = FRAMES["08"]
    a = x0 + 50
    k.slab(a, a + 12, -1290, -1010, 300, 1700, "chassis")  # 03Y, edge on, its connectors to the right
    k.tiled("right", "sockets", -1286, -1014, 306, 1694, a + 12.5, (120, 200))
    k.slab(x0 + 70, x1 - 60, -1000, -994, 320, 1700, "chassis")  # 01X
    k.slab(x0 - 4, x1 + 4, -986, -984, FOOT, TOP, "void")
    k.tiled("front", "sockets", x0 + 74, x1 - 64, 326, 1694, -1000.6, (120, 200))
    k.block(x0 + 90, x1 - 60, IN0 + 60, IN0 + 230, 92, 176, "chassis", "sockets", (0, 0, 1, 0.38))
    for i in range(6):  # from 03Y and 01X over to frame 02, in arcs
        z = 1610 - 212 * i
        for s in range(3):
            y = -1270 + 88 * s
            q = (x0 + x1) / 2 + 14
            k.slab(
                q,
                q + 12,
                -1303 + 34 * s,
                -1303 + 34 * s + (16 if coarse else 22),
                z - 30 * s - 70,
                z - 30 * s - 30,
                "tie",
            )
            zz = z - 24 * s
            k.slab(a + 12, a + 34, y - 4, y + 34, zz - 19, zz + 19, "plastic")
            for t in range(2 if coarse else 3):
                pts = [
                    (a + 34, y + 2 + 7 * t, zz),
                    (a + 90, y - 18 + 7 * t, zz - 12),
                    ((x0 + x1) / 2 + 20, -1300 + 34 * s + 7 * t, zz - 50 - 6 * s),
                    (x1 - 50, -1250 + 34 * s + 7 * t, zz - 26),
                    (x1 + 96, -1200 + 26 * s + 7 * t, zz - 14),
                    (x1 + 214, -1124 + 26 * s + 6 * t, zz - 12),
                ]
                k.ribbon(pts, (0, 0, 34), 3, "flatcable" if (t + s) % 2 else "flatdark", 3 if coarse else 5)
    k.bend(
        [(x0 + 60, IN0 + 30, 250), (x0 + 130, IN0 + 26, 214), (x0 + 250, IN0 + 28, 206), (x1 - 60, IN0 + 30, 260)],
        8,
        "wireblack",
        7,
        4,
    )
    for i in range(4):
        q = x0 + 120 + 46 * i
        k.bend(
            [
                (q, IN0 + 58, 150),
                (q, IN0 + 34, 158),
                (q + 8, IN0 + 36, 240),
                (q + 26, IN0 + 90, 420),
                (q + 20, -1200, 500),
                (q + 16, -1010, 470),
            ],
            6,
            "flatdark",
            6,
            3,
        )
        k.slab(q + 4, q + 28, -1016, -999, 458, 482, "plastic")
