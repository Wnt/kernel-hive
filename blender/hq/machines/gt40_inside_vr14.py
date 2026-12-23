"""Inside the GT40's display: chassis, tube, deflection amplifiers, supply of the VR14-LC. Frame of gt40_display.py.

Places: gt40_layout.py. What is measured and what is an estimate: gt40.sources.md, "Inside".
"""

import math

import bits
import geo
import inside as ins
from machines import gt40_display as dis
from machines import gt40_layout as lay
from machines.gt40_inside import dip, resistor

X, Y0, Y1, Z0 = 204.0, 98.0, 494.6, dis.CHASSIS[4]
Z1 = Z0 + dis.CHASSIS[1]
CX, CZ = dis.CX, dis.CZ


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def chassis(m, arts):
    """Two sheet-metal boxes side by side: tube, cards and deflection on the left, supply on the right."""
    z, t = m["zinc"], 1.2
    out = [geo.box("sheet", (2 * X, Y1 - Y0, t), (0, (Y0 + Y1) / 2, Z0), z, 0)]
    out.append(
        geo.prism("sheet", [(Y0, Z0), (Y1, Z0), (Y1, 226), (352, 226), (300, 255), (Y0, 255)], "x", -X, -X + t, z)
    )
    out.append(geo.box("sheet", (t, Y1 - Y0, Z1 - Z0), (X - t / 2, (Y0 + Y1) / 2, Z0), z, 0))
    out.append(geo.box("sheet", (t, Y1 - lay.DECK_Y, Z1 - Z0 - 2), (lay.WALL_X, (Y1 + lay.DECK_Y) / 2, Z0 + 1), z, 0))
    top = geo.box("sheet", (lay.WALL_X + X, Y1 - Y0, t), ((lay.WALL_X - X) / 2, (Y1 + Y0) / 2, Z1 - t), z, 0)
    geo.cut(top, [geo.box("s", (169, 126, 9), (-97.5, 409, Z1 - 5), None, 0)])
    out.append(top)
    out.append(
        geo.box("sheet", (X - lay.WALL_X, 26, t), ((lay.WALL_X + X) / 2, Y1 - 13, Z1 - t), z, 0)
    )  # rails round the supply
    out.append(geo.box("sheet", (24, Y1 - Y0 - 26, t), (X - 12, (Y0 + Y1 - 26) / 2, Z1 - t), z, 0))
    # front frame that carries the tube and the magnetic shield
    front = geo.prism("sheet", [(-X, Z0), (X, Z0), (X, Z1), (-X, Z1)], "y", Y0, Y0 + t, z)
    geo.cut(front, [geo.prism("s", geo.rrect(258, 222, 44, 5, CX, CZ), "y", Y0 - 9, Y0 + 9, None)])
    out.append(front)
    ins.plated(out, m)
    k = kit(arts)
    # round grille in the floor below the regulator's heat sink
    k.at(117, 390, Z0 + t + 0.1)
    n = k._add([(48 * math.cos(math.pi * i / 16), 48 * math.sin(math.pi * i / 16), 0) for i in range(32)])
    u0, v0, u1, v1 = k.rects["grille"][0]
    k.poly(
        list(range(n, n + 32)),
        [
            (
                (u0 + u1) / 2 + math.cos(math.pi * i / 16) * (u1 - u0) / 2,
                (v0 + v1) / 2 + math.sin(math.pi * i / 16) * (v1 - v0) / 2,
            )
            for i in range(32)
        ],
    )
    # bracket of the card connectors: four slots, wire-wrap posts to the front
    k.at()
    for x, w, z0, z1 in ((-155, 79, 286, 290), (-155, 79, 423, 427)):
        k.box(w, 9, z1 - z0, "bright", x, 331, z0, floor=True)
    for _, x in lay.CARDS:
        for lo in (291, 358):
            k.box(9.6, 13, 64, "block", x, 332, lo, floor=True)
            k.box(2.2, 0.4, 58, "black", x, 338.6, lo + 3)
            for i in range(3):
                k.box(0.8, 8, 56, "wrap", x + (i - 1) * 2.6, 321.6, lo + 4, floor=True)
    k.box(9, 12, 30, "nylon", -108, 329, 372, floor=True)  # yoke connector J6
    k.box(9, 12, 46, "nylon", -108, 329, 300, floor=True)  # J5
    for x in (-196.5, -113.5):
        k.box(2, 12, 146, "bright", x, 332, 283, floor=True)
    k.box(2, 12, 106, "bright", -196.5, 332, 178, floor=True)
    # two large cans lying across under the top plate
    for y in (402, 345):
        k.at(0, y, 405)
        k.tube([(17, -92), (17.6, -91), (17.6, 3), (16.6, 4), (16.6, 7)], "sleeve", "x", 20)
        k.box(3, 38, 40, "bright", -56, 0, -20, floor=True)
    # fan behind its cap
    fx, fz = (dis.U(967) + dis.U(1527)) / 2, dis.V(652) - 0.0
    k.at(fx, 475, fz)
    k.tube([(58, -18), (58, 18)], "rubber", "y", 24)
    k.tube([(20, -19.5), (20, -18)], "sinkblack", "y", 16)
    for i in range(5):
        k.at(fx, 475, fz, 0, i * 72)
        k.box(24, 1, 34, "bright", 0, -18.8, 20, taper=1.5)
    k.at()
    # transformer, its strap, two capacitors below it
    k.box(88, 92, 62, "core", 137, 446, 330, floor=True, taper=0.6)
    for y0, y1, r in ((409, 483, 30),):  # winding wrapped in light cloth, rounded at the top
        arc = [(139 - r * math.cos(math.pi * i / 10), 398 + 24 * math.sin(math.pi * i / 10)) for i in range(11)]
        k.box(2 * r, y1 - y0, 86, "cloth", 139, (y0 + y1) / 2, 312, floor=True)
        for (a, za), (b, zb) in zip(arc, arc[1:], strict=False):
            k.quad([(a, y0, za), (b, y0, zb), (b, y1, zb), (a, y1, za)], [k.uv["cloth"][0], k.uv["cloth"][1]] * 2)
        for y in (y0, y1):
            n = k._add([(a, y, z) for a, z in arc])
            k.poly(list(range(n, n + 11))[:: 1 if y == y1 else -1], "cloth")
    k.box(9, 72, 3, "bright", 97, 436, 394)
    k.box(9, 72, 3, "bright", 176, 436, 394)
    for x in (88, 174):
        k.box(8, 42, 147, "bright", x, 452, 180)
    for z in (268, 219):
        k.at(0, 452, z)
        k.tube([(23, 88), (24, 90), (24, 170), (22, 172)], "wgrey", "x", 20)
    k.at()
    # right wall: two terminal strips and two hexagonal rectifiers
    for ya, yb in ((348, 380), (297, 328)):
        k.box(6, yb - ya, 84, "phenol", X - 5, (ya + yb) / 2, 329, floor=True)
        for i in range(9):
            for q in (-1, 1):
                k.box(3.0, 5, 5, "solder", X - 9.2, (ya + yb) / 2 + q * 8, 333 + i * 9, floor=True)
    for y in (256, 189):
        k.at(X - 1.3, y, 386, rz=90)
        k.tube([(26, 0), (26, 9), (22, 11)], "to3", "y", 6)
        k.tube([(3, 11), (3, 21)], "brass", "y", 8)
    k.at()
    lead(
        k,
        [(X - 8, 378, 350), (X - 20, 300, 316), (X - 16, 220, 310), (172, 170, 322)],
        ("wyellow", "wblue", "wblack", "wred", "wwhite", "wgreen", "wblack"),
        1.3,
    )
    lead(
        k,
        [(X - 12, 340, 331), (186, 306, 322), (150, 298, 306), (120, 304, 270)],
        ("wred", "wblack", "wwhite", "wwhite"),
        1.2,
    )
    lead(k, [(178, 440, 330), (190, 410, 320), (196, 380, 331)], ("wwhite", "wgrey", "wwhite", "wred", "wblack"), 1.2)
    lead(
        k,
        [
            (20, 420, 200),
            (90, 330, 184),
            (60, 250, 184),
            (-60, 250, 184),
            (-150, 300, 190),
            (-160, 322, 250),
            (-150, 324, 288),
        ],
        ("wwhite", "wblack", "wred", "wyellow"),
    )
    out.append(k.make("bits_vr14", m["bits"]))
    k = kit(arts)
    for x, y in (
        (-183, 286),
        (-142, 286),
        (-71, 178),
        (-45, 178),
        (1, 457),
        (-192, 467),
        (-192, 341),
        (1, 340),
        (1, 260),
        (1, 204),
        (23, 484),
        (192, 466),
        (192, 340),
        (192, 154),
    ):
        k.at(x, y, Z1)
        k.screw(3.4, 0, 1.8)
    out.append(k.make("bits_vr14screws", m["bits"]))
    return out


def lead(k, pts, cols, r=1.0):
    n = len(cols)
    for i, c in enumerate(cols):
        a = 2 * math.pi * i / n
        d = 0.0 if n < 2 else 1.35 * r if n < 4 else 1.9 * r if n < 6 else 2.6 * r
        k.wire(
            ins.smooth(
                [(p[0] + d * math.cos(a), p[1] + d * math.cos(a) * 0.5, p[2] + d * math.sin(a)) for p in pts], 5
            ),
            r,
            c,
            5,
        )


# --- the tube ----------------------------------------------------------------------------------------------------


def shape(w, h, r, n):
    """Rounded rectangle sampled by angle, so that it can run into a circle."""
    pts = [(x + CX, z + CZ) for x, z in geo.rrect(w, h, r, 8)]
    return dis.cast(pts, [2 * math.pi * (i + 0.5) / n for i in range(n)])


def disk(r, n):
    return [
        (CX + r * math.cos(2 * math.pi * (i + 0.5) / n), CZ + r * math.sin(2 * math.pi * (i + 0.5) / n))
        for i in range(n)
    ]


def face_y(x, z):
    return geo.tube_y(x - CX, z, CZ, dis.APEX, dis.RADIUS)


def blend(a, b, t):
    return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b, strict=True)]


def bulb(m, arts):
    """12M63: glass behind the face, metal band, dark coated cone, neck. Only the size of the face is known."""
    n = 40
    rim, big, ring = shape(250.0, 214.0, 40, n), shape(252.4, 216.4, 41, n), disk(62, n)
    k = kit(arts)

    def loop(pts, y):
        return [(x, y(x, z) if callable(y) else y, z) for x, z in pts]

    loops = [
        (loop(rim, lambda x, z: face_y(x, z) + 0.6), "bulb"), (loop(big, lambda x, z: face_y(x, z) + 4), "wgrey"),
        (loop(big, lambda x, z: max(face_y(x, z) + 5, 100)), "bulb"), (loop(blend(rim, ring, 0.12), 122), "cone"), (loop(blend(rim, ring, 0.45), 160), "cone"),
        (loop(blend(rim, ring, 0.78), 192), "cone"), (loop(ring, 214), "cone"), (loop(disk(34, n), 236), "bulb"), (loop(disk(14.3, n), 252), "bulb"),
        (loop(disk(14.3, n), 352), "bulb"),
    ]  # fmt: skip
    idx = [k._add(p) for p, _ in loops]
    for (a, b), (_, col) in zip(zip(idx, idx[1:], strict=False), loops, strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i][::-1], col)
    k.poly([idx[-1] + i for i in range(n)][::-1], "bulb")
    return [k.make("bits_bulb", m["bits"], 50)]


def yoke(m, arts):
    k = kit(arts)
    k.at(CX, 0, CZ)
    k.tube(
        [
            (40, 218),
            (47, 221, "yoke"),
            (47, 226, "yoke"),
            (38, 236, "former"),
            (38, 262, "yoke"),
            (42, 264, "yoke"),
            (42, 270, "yoke"),
            (17, 272),
        ],
        "yoke",
        "y",
        24,
    )
    for a in range(0, 360, 45):  # turns of the coil over the front flare
        k.at(CX, 0, CZ, 0, a)
        k.box(15, 6, 3, "yoke", 0, 226, 44.5)
    k.at(CX, 0, CZ)
    k.tube([(17, 276), (20, 277), (20, 286), (17, 287)], "magnet", "y", 18)
    k.box(9, 8, 9, "bright", 0, 281, 18)
    return [k.make("bits_yoke", m["bits"])]


def neck(m, arts):
    k = kit(arts)
    k.at(CX, 0, CZ)
    k.tube([(17, 340), (17, 356), (13, 360)], "phenol", "y", 16)
    return [k.make("bits_neck", m["bits"])]


def shield(m, arts):
    """Black magnetic shield round the cone of the tube; its slotted hole shows in the photo from above."""
    n = 40
    k = kit(arts)
    a, ring = shape(262, 226, 46, n), disk(66, n)
    loops = [(a, 100.5), (a, 118), (blend(a, ring, 0.55), 172), (ring, 214), (blend(ring, disk(58, n), 1), 215)]
    for grow, rev in ((0, 1), (-1.6, -1)):
        idx = []
        for pts, y in loops:
            s = [(CX + (x - CX) * (1 + grow / 100), CZ + (z - CZ) * (1 + grow / 100)) for x, z in pts]
            idx.append(k._add([(x, y, z) for x, z in s]))
        for p, q in zip(idx, idx[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                k.poly([p + i, p + j, q + j, q + i][::-rev], "shield")
    return [k.make("bits_shield", m["bits"], 50)]


# --- units that come out -----------------------------------------------------------------------------------------


def card(m, arts, i):
    """One of the four cards on edge: components to the left. Below z 330 it ends ahead of the deflection heat sink."""
    name, x = lay.CARDS[i]
    br = arts["in_boards"]
    pts = [(339, 300), (356, 300), (356, 334), (453, 334), (453, 425), (339, 425)]
    pcb = geo.prism("bits_" + name, pts, "x", x - 0.8, x + 0.8, m["boards"])
    lay_ = ins.pl.layer(pcb.data, "art").data
    u0, v0, u1, v1 = br[name]
    for f in pcb.data.polygons:
        for li in f.loop_indices:
            c = pcb.data.vertices[pcb.data.loops[li].vertex_index].co
            flat = abs(f.normal.x) > 0.5
            lay_[li].uv = (
                (u0 + (u1 - u0) * (453 - c.y) / 114, v0 + (v1 - v0) * (c.z - 300) / 125) if flat else br["edge"]
            )
    k = kit(arts)
    r = lay.random.Random(80 + i)
    for j in range(26):
        y, z = r.uniform(368, 432), r.uniform(342, 416)
        k.at(x - 0.8, y, z, 0, -90)
        if j % 7 == 0:
            k.tube([(4.4, 0.3), (4.4, 3.8), (3.6, 4.2)], "can", "z", 10)
        else:
            resistor(k, 6.4, j % 2, ("res", "res2", "tantal", "diode")[j % 4], True)
    k.at()
    if i < 2:
        for z in (350, 372):  # POSITION and GAIN
            k.box(5, 14, 9, "pot", x - 2.6, 445, z)
    k.box(9.6, 11, 40, "hgrey", x, 457, 378, floor=True, taper=0.4)
    k.box(9.6, 5, 60, "hgrey", x, 451.5, 364, floor=True)
    return [pcb, k.make("bits_card", m["bits"])]


def extrusion(k, x0, x1, y0, y1, z0, z1, n, along="z"):
    """Finned aluminium: a web with fins to both sides."""
    if along == "z":
        for i in range(n):
            y = y0 + 1 + (i + 0.5) * (y1 - y0 - 2) / n
            k.box(x1 - x0, 1.8, z1 - z0, "bright", (x0 + x1) / 2, y, z0, floor=True)
    k.box(4, y1 - y0, z1 - z0, "bright", (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)


def deflection(m, arts):
    """Two bright extrusions one behind the other, two power transistors on each, black end plates."""
    k = kit(arts)
    x0, x1, y0, y1, z0, z1 = lay.SINK
    for q in range(2):
        a = y0 + 3 + q * 62
        extrusion(k, x0 + 14, x1 - 4, a, a + 61, z0 + 2, z1 - 2, 9)
        k.box(3, 60, z1 - z0 - 6, "bright", x0 + 12, a + 30.5, z0 + 3, floor=True)
    for y in (y0 + 1, y1 - 1.6):
        k.box(x1 - x0 - 8, 2, z1 - z0, "sinkblack", (x0 + x1) / 2 + 3, y, z0, floor=True)
    k.at()
    for q in range(2):
        for z in (z0 + 27, z1 - 27):
            y = y0 + 34 + q * 62
            on_wall(k, x0 + 10.6, y, z)
    lead(
        k,
        [(x0 + 7, y0 + 30, z1 - 14), (x0 + 5, y0 + 10, z1 - 4), (x0 + 16, y0 - 2, z1 - 4), (x0 + 24, y0 - 9, z1 - 16)],
        ("wwhite", "wblack", "wred", "wyellow", "wgreen"),
    )
    k.box(10, 9, 30, "nylon", x0 + 26, y0 - 12, z1 - 46, floor=True)
    return [k.make("bits_deflection", m["bits"])]


def on_wall(k, x, y, z):
    """TO-3 transistor on a face that looks to -x."""
    to = bits.Matrix.Translation((x, y, z)) @ bits.Matrix.Rotation(-math.pi / 2, 4, "Y")
    k.m = to
    k.box(14, 26, 1.6, "to3", taper=0.2)
    k.box(24, 16, 1.6, "to3", taper=0.2)
    k.tube([(10.4, 1.6), (10.4, 7.2), (9.4, 8.2)], "to3", "z", 16)
    for q in (-1, 1):
        k.m = to @ bits.Matrix.Translation((0, q * 15, 0))
        k.screw(2.4, 1.2, 1.4)
    k.at()


def regulator(m, arts):
    """7007165: bright strip with four white connectors, board G836 hanging below it."""
    k = kit(arts)
    k.box(28, 160, 1.6, "bright", 27, 380, 424, floor=True)
    k.box(1.6, 160, 26, "bright", 14, 380, 398, floor=True)
    for y, n in ((444, 6), (410, 9), (372, 12), (327, 15)):
        ln = n / 3 * 6.4 + 5
        k.box(17, ln, 15, "nylon", 28, y, 425.6, taper=0.4)
        for i in range(n // 3):
            for q in (-1, 0, 1):
                k.box(3, 3, 0.05, "black", 28 + q * 5, y + (i - (n / 3 - 1) / 2) * 6.4, 440.7)
    for i in range(6):
        k.at(49, 324 + i * 21.6, 396)
        k.tube([(7, -18), (7.4, -17), (7.4, 17), (6.6, 18)], "sleeve" if i % 2 else "wgrey", "z", 14)
    r = lay.random.Random(5)
    for j in range(40):
        k.at(42.6, r.uniform(322, 438), r.uniform(238, 366), 0, 90)
        if j % 8 == 0:
            k.tube([(4.6, 0.3), (4.6, 6.6), (3.8, 7)], "can", "z", 10)
        elif j % 11 == 0:
            dip(k, 14, True)
        else:
            resistor(k, 9.5, j % 2, ("res", "res2", "tantal", "diode")[j % 4], True)
    k.at()
    pcb = ins.plate(m, arts["in_boards"], "g836", "g836", -66.5, 66.5, -100, 100, 0.0)
    pcb.data.transform(
        bits.Matrix.Translation((42.0, 380, 317))
        @ bits.Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    )
    return [pcb, k.make("bits_g836", m["bits"])]


def regulator_sink(m, arts):
    k = kit(arts)
    x0, x1, y0, y1, z0, z1 = lay.REGSINK
    for y in (y0 + 15, y0 + 50):  # two webs with upright fins between and behind them
        k.box(x1 - x0 - 4, 4, z1 - z0, "bright", (x0 + x1) / 2, y, z0, floor=True)
    for i in range(12):
        k.box(1.8, 58, z1 - z0 - 6, "bright", x0 + 6 + i * (x1 - x0 - 12) / 11, y0 + 36, z0 + 3, floor=True)
    for x in (x0 + 1, x1 - 1):
        k.box(2, y1 - y0, z1 - z0, "sinkblack", x, (y0 + y1) / 2, z0, floor=True)
    for x in (x0 + 26, x1 - 26):
        for z in (z0 + 24, z1 - 24):
            to = bits.Matrix.Translation((x, y0 + 13, z)) @ bits.Matrix.Rotation(math.pi / 2, 4, "X")
            k.m = to
            k.box(26, 14, 1.6, "to3", taper=0.2)
            k.box(16, 24, 1.6, "to3", taper=0.2)
            k.tube([(10.4, 1.6), (10.4, 7.2), (9.4, 8.2)], "to3", "z", 16)
    k.at()
    return [k.make("bits_regsink", m["bits"])]


def high_voltage(m, arts):
    """Bright bracket with the closed high-voltage box; its height and lid are not shown anywhere."""
    k = kit(arts)
    x0, x1, y0, y1 = lay.HV
    k.box(x1 - x0, y1 - y0, 2, "bright", (x0 + x1) / 2, (y0 + y1) / 2, 196, floor=True)
    for y in (y0 + 1, y1 - 1):
        k.box(x1 - x0, 2, 18, "bright", (x0 + x1) / 2, y, Z0 + 1.4, floor=True)
    k.box(90, 36, 92, "hvbox", 136, 256, 198, floor=True, taper=0.8)
    k.at(108, 256, 290)
    k.tube([(6, 0), (6, 9), (4, 12)], "nylon", "z", 12)
    for x, y in ((90, 164), (174, 164), (90, 284), (174, 284)):
        k.at(x, y, 198)
        k.screw(3.0, 0, 1.8)
    k.at()
    k.box(44, 40, 2, "phenol", 120, 188, 204)
    for i in range(5):
        k.at(104 + i * 8, 188, 206)
        resistor(k, 14, True, ("res", "res2", "tantal")[i % 3], True)
    k.at()
    return [k.make("bits_hv", m["bits"])]


def pots(m, arts):
    """Backs of the brightness control and of the pen jack behind the control plate."""
    k = kit(arts)
    x, z = dis.at(15.5, 59.4)
    k.at(x, 0, z)
    k.tube([(12, 80), (12, 92), (11, 93), (11, 101), (10, 102)], "bright", "y", 16)
    k.box(12, 3, 8, "phenol", 0, 88, -18)
    x, z = dis.at(*dis.JACK)
    k.at(x, 0, z)
    k.tube([(6, 79), (6, 97), (3, 98)], "black", "y", 12)
    k.at()
    return [k.make("bits_pots", m["bits"])]
