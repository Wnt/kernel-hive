"""PDP-1, opened: the four plenum doors at the rear with the power equipment they carry. Drawn closed: outer face at -X, the hinge at the
console side (low y). u is the distance from the hinge side of the opening, v the distance down from the top of a plate."""

import math

from machines import pdp1_inside_racks as rk
from machines import pdp1_layout_in as li

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

X0, X1 = li.DOOR_X
P = li.PLATE
IN = P + 2.5  # inner face of the plates


def rim(k, i):
    """Pressed frame of the door with a rounded opening, its label strip, catches and lever."""
    y = li.bay_y(i)
    (a, b), (c, d), (z0, z1) = [y + q for q in li.DOOR_Y], [y + q for q in li.OPEN_Y], li.DOOR_Z
    o0, o1 = 292.0, li.OPEN_Z
    k.bar(X0, X1, a, c, z0, z1, "frame")
    k.bar(X0, X1, d, b, z0, z1, "frame")
    k.bar(X0, X1, c, d, o1, z1, "frame", "y- y+")
    k.bar(X0, X1, c, d, z0, o0, "frame", "y- y+")
    r = 14.0
    for cy, sy in ((c, 1), (d, -1)):
        for cz, sz in ((o0, 1), (o1, -1)):
            arc = [
                (cy + sy * r * (1 - math.sin(t)), cz + sz * r * (1 - math.cos(t)))
                for t in (math.pi / 2 * q / 4 for q in range(5))
            ]
            n = k._add([(X0, cy, cz)] + [(X0, p, q) for p, q in arc])
            for j in range(1, 5):
                f = [n, n + j, n + j + 1]
                k.poly(f if sy * sz > 0 else f[::-1], "frame")
    m = (c + d) / 2
    k.rear("label", X0 - 0.6, m - 78, m + 78, z1 - 27, z1 - 3)
    for s in (-1, 1):
        k.screw_x(X0 - 0.6, m + s * 68, z1 - 15, 2.4, -1, "steel")
    for q in (a + 20, b - 48):  # spring catches at the top
        k.m = Matrix.Translation((X0 + 10, q, z1))
        k.tube([(3.4, 0), (3.4, 3), (1.5, 5)], "steel", "z", 8)
        k.m = Matrix.Identity(4)
    for z in (706, 1322) if i != 3 else (706,):  # lever at the free edge
        k.bar(X0 - 9, X0, d - 5, d + 3, z - 28, z + 26, "alu", "x+")


def corners(k, y, zt, zb):
    for u in (8, 378):
        for z in (zt - 10, zb + 10):
            k.screw_x(IN, y + u, z, 3.6, 1, "steel")


def can(k, x, y, z, r, length, face="candisc", n=16):
    """Large capacitor lying across the door, its terminals to the inside."""
    k.m = Matrix.Translation((x, y, z))
    k.tube([(r, 0), (r, length - 4), (r * 0.985, length - 3), (r * 1.0, length)], "can", "x", n)
    x += length + 0.3
    k.m = Matrix.Identity(4)
    u0, v0, u1, v1 = k.rects[face][0]
    ring = [(math.cos(math.tau * j / n), math.sin(math.tau * j / n)) for j in range(n)]
    m = k._add([(x, y + r * p, z + r * q) for p, q in ring])
    uv = [((u0 + u1) / 2 + (u1 - u0) * 0.49 * p, (v0 + v1) / 2 + (v1 - v0) * 0.49 * q) for p, q in ring]
    k.poly([m + j for j in range(n)], uv)


def supply(k, y, zt, zb, rng):
    """Supply 728: chassis lip, transformer with its cover, six cans in two rows, bus wires, a white lead."""
    h = zt - zb
    k.bar(IN, IN + 24, y + 2, y + 384, zt - 2.5, zt - 0.5, "plateback")
    k.bar(IN, IN + 24, y + 2, y + 384, zb + 0.5, zb + 2.5, "plateback")
    k.bar(IN, IN + 96, y + 14, y + 80, zb + 22, zt - 26, "black", "x-")
    k.bar(IN + 96, IN + 99, y + 8, y + 86, zb + 34, zt - 20, "plateback")
    for a, b in ((14, 62), (80, 118)):
        k.screw_x(IN + 99, y + a, zb + b, 3, 1, "steel")
    k.bar(IN, IN + 40, y + 94, y + 112, zb + 16, zt - 16, "phenolic", "x-")  # bracket with the rectifiers
    for j in range(5):
        k.m = Matrix.Translation((IN + 40, y + 103, zb + 30 + j * (h - 60) / 4))
        k.tube([(6, 0), (6, 6), (2.5, 7), (2.5, 14)], "steel", "x", 8)
        k.m = Matrix.Identity(4)
    zs = (zb + h * 0.27, zb + h * 0.73)
    us = (160, 246, 332)
    for z in zs:
        for u in us:
            can(k, IN, y + u, z, 38, 128)
    for z in zs:  # clamps
        for u in us:
            k.bar(IN + 6, IN + 20, y + u - 8, y + u + 8, z + 37, z + 43, "alu", "x-")
    X = IN + 131
    for z in zs:
        k.lead([(X, y + 332, z + 14), (X + 9, y + 350, z), (X, y + 332, z - 14)], 0.9, "wiregrey")
    for u in us[:2]:
        k.lead(
            [(X, y + u, zs[0] + 14), (X + 7, y + u + 3, (zs[0] + zs[1]) / 2), (X, y + u, zs[1] - 14)], 0.9, "wiregrey"
        )
    for z in zs:
        k.lead(
            [(X, y + us[0], z - 14), (X + 5, y + us[0] - 30, z - 20 + rng.uniform(-3, 3)), (IN + 54, y + 103, z - 8)],
            0.9,
            "wiregrey",
        )


def control(k, y, zt, zb):
    """Power control 813 from the inside, figure 2-6."""
    s = 386 / 1230  # pixels of the figure to mm
    U, V = lambda p: y + (p - 60) * s, lambda p: zt - (p - 130) * (zt - zb) / 1340  # noqa: E731
    for j in range(8):  # column of rectangular capacitors with insulators
        z = V(190 + 163 * j)
        k.bar(IN, IN + 62, U(125), U(312), z - 47, z, "can", "x-")
        k.bar(IN, IN + 64, U(118), U(330), z - 49, z - 47.4, "aludark", "x-")
        k.m = Matrix.Translation((IN + 40, U(312), z - 24))
        k.tube([(6.5, 0), (5, 5), (5, 10), (2.4, 11), (2.4, 20)], "phenolic", "y", 8)
        k.m = Matrix.Identity(4)
    for a, b in ((190, 390), (670, 880)):  # contactors
        k.bar(IN, IN + 58, U(510), U(790), V(b), V(a), "black", "x-")
        k.front("relay", IN + 58.2, U(512), U(788), V(b) + 1, V(a) - 1)
    k.m = Matrix.Translation((IN, U(605), V(565)))
    k.tube([(27, 0), (27, 34), (24, 38)], "black", "x", 16)
    k.m = Matrix.Identity(4)
    k.bar(IN, IN + 64, U(425), U(770), V(1330), V(1125), "black", "x-")
    for q in (440, 497, 554, 608, 663):
        for v in (1125, 1330):
            k.bar(IN + 58, IN + 69, U(q) - 4, U(q) + 4, V(v) - 7, V(v) + 7, "paper")
    for a, b in ((776, 935), (985, 1147)):
        k.bar(IN, IN + 82, U(a), U(b), V(1385), V(1040), "black", "x-")
        k.front("slabel", IN + 82.2, U(a) + 1, U(b) - 14, V(1350), V(1055))
    k.bar(IN, IN + 14, U(1000), U(1105), V(795), V(360), "black", "x-")
    k.front("term10", IN + 14.2, U(1000), U(1105), V(795), V(360))
    k.pipe(
        [
            (IN + 40, U(800), V(275)),
            (IN + 34, U(920), V(272)),
            (IN + 24, U(948), V(360)),
            (IN + 24, U(945), V(700)),
            (IN + 24, U(962), V(980)),
            (IN + 40, U(900), V(1045)),
        ],
        5,
        "wireblack",
    )
    k.pipe([(IN + 40, U(800), V(715)), (IN + 34, U(900), V(712)), (IN + 24, U(940), V(700))], 4, "wireblack")
    k.pipe(
        [
            (IN + 16, U(1050), V(370)),
            (IN + 40, U(1060), V(240)),
            (IN + 40, U(960), V(160)),
            (IN + 40, U(700), V(170)),
            (IN + 34, U(100), V(210)),
        ],
        5,
        "chute",
    )
    for v in (330, 650, 990, 1310):
        k.lead(
            [(IN + 60, U(330), V(v)), (IN + 62, U(400), V(v + 60)), (IN + 58, U(500), V(v if v < 900 else 1130))],
            1.4,
            "wirered" if v == 650 else "wireblack",
        )
    k.bar(IN, IN + 26, y + 2, y + 384, zb + 0.5, zb + 3, "plateback")


def memory(k, y, zt, zb):
    """Supply 735 for the memory: black box, sockets with tubes, a can, the plug-in regulator board."""
    h = zt - zb
    k.bar(IN, IN + 116, y + 158, y + 340, zt - 152, zt - 8, "black", "x-")
    k.front("heatsink", IN + 116.2, y + 158, y + 340, zt - 152, zt - 8)
    k.bar(IN + 116, IN + 119, y + 212, y + 215, zt - 152, zt - 8, "steel")
    for v in (28, 80, 130):
        can(k, IN, y + 138, zt - v, 17, 92, n=12)
    k.bar(IN, IN + 70, y + 4, y + 104, zt - 150, zt - 10, "dark", "x-")
    for j in range(8):  # row of resistors on the board at the hinge
        k.m = Matrix.Translation((IN + 73, y + 84, zt - 32 - 14 * j))
        k.tube([(1, -20), (3, -18), (3, 18), (1, 20)], "tan", "y", 6)
        k.m = Matrix.Identity(4)
    can(k, IN, y + 46, zt - 195, 38, 124)
    for j in range(6):
        k.m = Matrix.Translation((IN, y + 130 + 42 * j, zt - 190))
        k.tube([(11, 0), (11, 3), (6, 4), (6, 10), (3, 12)], "phenolic", "x", 10)
        k.tube([(4, 10), (4, 15)], "steel", "x", 8)
        k.m = Matrix.Identity(4)
    k.front("face735", IN + 0.3, y + 6, y + 200, zb + 12, zb + 108)
    k.bar(IN + 26, IN + 28, y + 204, y + 366, zb + 10, zb + 122, "board", "x+")
    k.front("regulator", IN + 28.1, y + 204, y + 366, zb + 10, zb + 122)
    k.bar(IN + 24, IN + 38, y + 366, y + 370, zb + 8, zb + 124, "alu")
    for a in (240, 254):
        for v in (20, 34, 74, 88):
            k.bar(IN + 28, IN + 37, y + a, y + a + 8, zb + v, zb + v + 8, "steel", "x-")
    for a, v in ((330, 18), (330, 62), (334, 106)):
        k.bar(IN + 28, IN + 35, y + a, y + a + 28, zb + v, zb + v + 6, "tan", "x-")
    k.pipe(
        [
            (IN + 126, y + 48, zt - 212),
            (IN + 90, y + 92, zb + 108),
            (IN + 60, y + 150, zb + 128),
            (IN + 30, y + 206, zb + 138),
        ],
        5,
        "white",
    )
    k.pipe(
        [
            (IN + 40, y + 222, zt - 160),
            (IN + 50, y + 118, zt - 164),
            (IN + 40, y + 112, zb + 70),
            (IN + 30, y + 150, zb + 34),
            (IN + 34, y + 198, zb + 40),
        ],
        2.4,
        "white",
    )
    k.bar(IN, IN + 26, y + 2, y + 384, zb + 0.5, zb + 3, "plateback")
    del h


def outside(k, kind, y, zt, zb):
    """What stands proud of a plate towards the rear. y: hinge side of the opening; pictures count from the free side."""
    pw = li.OPEN_Y[1] - li.OPEN_Y[0]
    Q = lambda x: y + pw - x  # noqa: E731
    f = P - 0.4
    if kind == "813":
        q = pw / 546
        V = lambda p: zt - (p - 229) * (zt - zb) / 558  # noqa: E731
        a, b = Q((377 - 163) * q), Q((517 - 163) * q)
        k.bar(P - 7, P, b, a, V(705), V(652), "black", "x-")
        k.rear("breakers", P - 7.2, b, a, V(705), V(652))
        for j in range(5):
            u = a - (a - b) * (j + 0.5) / 5
            k.bar(P - 14, P - 7, u - 2.5, u + 2.5, V(686), V(680), "black")
        k.m = Matrix.Translation((P, Q((447 - 163) * q), V(588)))
        k.tube([(5, -10), (5, -5), (8, -4), (8, 0)], "black", "x", 12)
        k.m = Matrix.Identity(4)
    elif kind == "734":
        q = pw / 548
        V = lambda p: zt - (p - 299) * (zt - zb) / 276  # noqa: E731
        a, b = Q((250 - 178) * q), Q((372 - 178) * q)
        k.bar(P - 13, P, b, a, V(449), V(327), "alu", "x-")
        k.rear("meter", P - 13.2, b, a, V(449), V(327))
        k.m = Matrix.Translation((P, Q((499 - 178) * q), V(390)))
        k.tube([(25, -27), (28, -25), (29, -14), (37, -12), (38, -2), (38, 0)], "black", "x", 24)
        k.m = Matrix.Identity(4)
        k.screw_x(P - 27, Q((512 - 178) * q), V(360), 2.6, -1, "white")
        for x, v, c in (
            (349, 509, "black"),
            (453, 509, "steel"),
            (546, 509, "steel"),
            (403, 547, "steel"),
            (500, 547, "steel"),
        ):
            k.m = Matrix.Translation((P, Q((x - 178) * q), V(v)))
            k.tube([(4, -7), (6.8, -6), (6.8, 0)], c, "x", 10)
            k.m = Matrix.Identity(4)
    elif kind == "mc":
        q = pw / 548
        V = lambda p: zt - (p - 585) * (zt - zb) / 136  # noqa: E731
        for x in (422, 477, 531, 585, 639):
            rk.toggle(k, P, Q((x - 178) * q), V(653), -1)
        y1, z1 = Q((320 - 178) * q), V(657)
        k.m = Matrix.Translation((P, y1, z1))
        k.tube([(8, -14), (9.5, 0)], "black", "x", 12)
        k.m = Matrix.Identity(4)
        k.bar(P - 20, P - 6, y1 - 4.5, y1 + 4.5, z1 - 29, z1 + 9, "black", "x+")
        k.bar(P - 20.4, P - 20, y1 - 0.7, y1 + 0.7, z1 + 2, z1 + 9, "white")
    elif kind == "735":
        q = pw / 353
        for x in (224, 271, 319, 366):  # four resistors in their clips
            u, z0, z1 = Q((x - 117) * q), zt - 298 * (zt - zb) / 320, zt - 212 * (zt - zb) / 320
            k.bar(P - 24, P - 6, u - 11, u + 11, z0, z1, "black", "x+")
            k.bar(P - 26, P - 24, u - 6, u + 6, z0 + 14, z1 - 14, "dark", "x+")
            for z in (z0 - 7, z1):
                k.bar(P - 17, P, u - 7, u + 7, z, z + 7, "alu", "x+")
    del f


def sequence(k, y, zt, row, rng):
    """One of the four panels of the sequence break system, 21 slots, wired side to the rear."""
    top, zb = li.OPEN_Y[1] - li.OPEN_Y[0], zt - li.BOX
    Y = lambda n: y + top - 12 - li.PITCH * (n - 0.5)  # noqa: E731
    x = P - 3
    for z0, z1 in ((zt + 0.4, zt + 1.4), (zb - 1.4, zb - 0.4)):
        k.bar(x, x + 150, y + 26, y + top, z0, z1, "goldlow", "x+ x-")
    u0, v0, u1, v1 = k.rects["rail"][0]
    a = u0 + (u1 - u0) * (li.SLOT1 - 48 - 19) / 414
    k.rects["rail21"] = ((a, v0, a + (u1 - u0) * 360 / 414, v1), 1)
    for z in (zt, zb + li.RAIL):
        k.rear("rail21", x - 0.4, y + top - 360, y + top, z - li.RAIL, z)
        k.bar(x - 0.2, x + 4, y + 2, y + top, z - li.RAIL, z, "goldlow", "x-")
    k.bar(x, x + 3, y + 2, y + 44, zb + li.RAIL, zt - li.RAIL, "gold", "x+")
    void = k.uv["void"]
    k.quad(
        [(x + 13, y + top, zb + 2), (x + 13, y + 44, zb + 2), (x + 13, y + 44, zt - 2), (x + 13, y + top, zt - 2)],
        (*void, *void),
    )
    for d in (24, 57, 90):
        rk.toggle(k, x, y + 22, zt - d, -1)
    rk.web(k, {"A": "sparse", "B": "horiz2", "C": "sparse", "D": "mixed"}[row], Y, zt, 1, 21, x - 4, -1)
    used = [n for n, t in enumerate(li.R1[row], 1) if t]
    rk.wiring(k, Y, used, zt, rng, 6, 6, ("white", "white", "wireyellow", "wireblue"), x - 4, -1, (3, 9))
    for n in used:
        t = li.R1[row][n - 1]
        z1 = zt - (li.BOX - li.MOD_H) / 2
        e = x + 14 + li.DEPTH
        k.bar(e - 26, e - 0.05, Y(n) - li.MOD_T / 2, Y(n) + li.MOD_T / 2, z1 - li.MOD_H, z1, "alu", "x+ x-")
        k.front("e_" + t, e, Y(n) - li.MOD_T / 2, Y(n) + li.MOD_T / 2, z1 - li.MOD_H, z1)
    return Y


def door(k, i, rng):
    """One plenum door, closed."""
    b, y = li.BAYS[i], li.bay_y(i) + li.OPEN_Y[0]
    pw = li.OPEN_Y[1] - li.OPEN_Y[0]
    rim(k, i)
    for kind, zt, zb in li.plates(b):
        if kind.startswith("R1"):
            Y = sequence(k, y, zt, kind[2], rng)
            continue
        k.bar(P, IN, y - 6, y + pw + 6, zb, zt, "plateback", "x-")
        k.rear("p_" + kind, P, y, y + pw, zb, zt)
        k.bar(IN, IN + 1, y - 6, y + pw + 6, zb - 6, zb + 3, "dark", "z+ z-")
        corners(k, y, zt, zb)
        outside(k, kind, y, zt, zb)
        if kind in ("728", "742"):
            supply(k, y, zt, zb, rng)
        elif kind == "813":
            control(k, y, zt, zb)
        elif kind == "735":
            memory(k, y, zt, zb)
        elif kind == "734":  # its inside is in no picture: the bodies of the meter and of the variable transformer
            k.bar(IN, IN + 45, y + 262, y + 330, zt - 104, zt - 30, "black", "x-")
            k.m = Matrix.Translation((IN, y + pw - (499 - 178) * pw / 548, zt - 66))
            k.tube([(44, 0), (44, 58), (36, 62), (10, 62), (10, 72)], "black", "x", 20)
            k.m = Matrix.Identity(4)
        elif kind == "mc":
            for x in (422, 477, 531, 585, 639):
                u = y + pw - (x - 178) * pw / 548
                k.bar(IN, IN + 26, u - 7, u + 7, zb + 34, zb + 64, "phenolic", "x-")
        elif kind == "812":  # no picture either: a terminal strip and a contactor as in the 813
            k.bar(IN, IN + 14, y + 300, y + 333, zb + 8, zt - 8, "black", "x-")
            k.front("term10", IN + 14.2, y + 300, y + 333, zb + 8, zt - 8)
            k.bar(IN, IN + 58, y + 150, y + 238, zb + 40, zb + 102, "black", "x-")
            k.front("relay", IN + 58.2, y + 151, y + 237, zb + 41, zb + 101)
    if b == "1":
        for n, name, r in ((8, "tw_bw", 3.4), (11, "bu_w", 4.0), (16, "tw_wy", 3.2)):
            rk.column(k, Y(n) + 7.6, 1100, 1585, rng, name, r, P - 9)
    # white lead down the hinge side, from supply to supply
    k.pipe(
        [(IN + 104, y + 40, 700), (IN + 118, y + 30, 640), (IN + 116, y + 26, 500), (IN + 104, y + 38, 440)],
        4.5,
        "white",
    )
