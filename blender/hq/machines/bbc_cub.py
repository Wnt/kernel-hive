"""Microvitec Cub 653, the metal-cased 14 inch RGB monitor photographed with the BBC Micro,
and the leads of the desk set. Origin: middle of the cabinet's front edge, y back, z = 0 its
lower edge (the feet reach to -8). Proportions are scaled from five photos, the scale itself
from the visible glass of a 14 inch tube: see bbc.sources.md."""

import math

import geo
from machines import bbc_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

MW, MH, MD, OUT = 350.0, 285.0, 313.0, 35.6
CZ, BULGE, GY = 140.0, 16.0, -25.0
GLASS, RASTER = (296.0, 230.0), (270.0, 202.5)
LEFT = (-1, 0, 0)


def glass_y(x, z):
    k = 1 - (4 * x * x + 4 * z * z) / (GLASS[0] ** 2 + GLASS[1] ** 2)
    return GY - BULGE * k


def loop(w, h, r, y, cz=CZ, bow=0.0, n=6, seg=4):
    """Rounded rectangle whose sides swell by `bow`; y may follow the glass."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow * (1 - (2 * x / w) ** 2), z)
        out.append(Vector((x, y(x, z) if callable(y) else y, z + cz)))
    return out


def monitor(m, arts):
    body = geo.box("cabinet", (MW, MD, MH), (0, MD / 2, 0), m["cab"], 1.6, 2)
    vents(m, body)
    p = [body, *bezel(m, arts), *rear(m, arts)]
    for s in (-1, 1):  # the cover ends in a fold above the chassis
        p.append(geo.box("seamline", (0.5, MD - 3, 0.7), (s * (MW / 2 - 0.16), MD / 2, 80.6), m["cabline"], 0))
        for y in (40, 270):
            p.append(geo.cylinder("foot", 9, -8, 0.5, "z", m["dark"], (s * 145, y), 18, 0.8))
    screen, edge = geo.crt_glass(*GLASS, BULGE, GY, CZ, RASTER, m["screen"], m["tube"])
    return [*p, edge], screen


def vents(m, body):
    x, tools = MW / 2, []
    for s in (-1, 1):
        for y in (25, 97.5, 170, 243):
            for z in (269.5, 260.6):
                tools.append(geo.box("t", (8, 48.5, 2.8), (s * x, y + 24.2, z - 1.4), None, 0))
        for y in (179.5, 240.5):
            for i in range(5):
                tools.append(geo.box("t", (8, 48.5, 2.6), (s * x, y + 24.2, 25 + 5.7 * i), None, 0))
    for cx in (113, 38.4, -37, -112):
        for z in (259.8, 251.0):
            tools.append(geo.box("t", (46, 8, 2.8), (cx, MD, z - 1.4), None, 0))
        for z in (31.3, 23.8):
            tools.append(geo.box("t", (45, 8, 2.8), (cx, MD, z - 1.4), None, 0))
    geo.cut(body, tools, m["void"])


def bezel(m, arts):
    fz, h = 143.1, 272.8
    rings = [loop(348.6, 283.6, 3, 1, MH / 2), loop(348.6, 283.6, 3, -14.6, MH / 2), loop(346.6, 281.6, 2.6, -16.2, MH / 2),
             loop(341, 275.8, 2, -16.2, fz), loop(339.6, 274.4, 2, -17.2, fz), loop(338, h, 3, -18.4, fz), loop(338, h, 3, -33.6, fz),
             loop(337, h - 1, 3, -35.0, fz), loop(334.6, h - 3.4, 3, -OUT, fz), loop(324, 262, 6, -OUT, CZ + 1), loop(321, 259, 8, -33.6, CZ + 1),
             loop(319, 257, 9, -25.5, CZ + 0.6), loop(306, 243, 32, -24.5, CZ, 1.5)]  # fmt: skip
    frame = geo.loft("bezel", rings, m["bezel"], False, False)
    geo.shade(frame, math.radians(28))
    lip = lambda x, z: min(-33.0, glass_y(x, z) - 2.2)  # noqa: E731
    mask = [loop(312, 248, 33, -24, CZ, 1.6, 6, 9), loop(311, 247, 32, -30, CZ, 1.6, 6, 9), loop(307, 243, 31, lambda x, z: lip(x, z) + 0.8, CZ, 1.8, 6, 9), loop(300, 236, 29, lip, CZ, 2.0, 6, 9),
            loop(290, 225, 25, lambda x, z: glass_y(x, z) - 1.4, CZ, 2.4, 6, 9), loop(287, 222, 24, lambda x, z: glass_y(x, z) + 1.2, CZ, 2.4, 6, 9)]  # fmt: skip
    sur = geo.loft("surround", mask, m["black"], False, False)
    geo.shade(sur, math.radians(60))
    p = [frame, sur]
    for x in (-93.3, 96.5):
        p += case.screw(m, (x, -7.4, MH / 2 + 141.8), "+z", 3.0, "dark", 0.7)
    for s, d in ((-1, "-x"), (1, "+x")):
        p += case.screw(m, (s * 174.3, -6.6, 64.9), d, 3.0, "dark", 0.7)
    # badge block on the lower rail, and the power lamp
    p.append(geo.box("badgeblock", (45, 9, 14.4), (-111, -34.6, 4.8), m["bezel"], 0.8, 2))
    p.append(geo.box("badgeplate", (43, 0.4, 12.4), (-111, -39.1, 5.8), m["black"], 0))
    p.append(case.put(m, arts, "badge", (-109.6, -39.36, 11.9), size=11.0))
    p.append(geo.box("lampframe", (7.4, 2.4, 7.4), (123, -35.6, 4.0), m["dark"], 0.6, 1))
    p.append(geo.box("lamp", (5, 3.0, 5), (123, -36.4, 5.2), m["lampon"], 0.5, 1))
    return p


def rear(m, arts):
    y = MD
    p = []
    for x, z in ((96.2, 276.4), (-94.6, 276.4), (169.6, 213.6), (-169.4, 213.6), (169.6, 68.4), (-169.4, 68.4), (2.4, 9.0)):
        p += case.screw(m, (x, y, z), "+y", 3.4, "steel", 1.6)
    p.append(geo.cylinder("plug", 4.2, y - 1, y + 1.4, "y", m["black"], (151.6, 144.2), 18, 0.5))
    p.append(geo.prism("control", geo.rrect(55, 142, 3, 4, 106.9, 158.4), "y", y - 1, y + 0.5, m["ctrl"]))
    f = y + 0.56
    for n, x, z in (("CONTRAST", 107.2, 214.6), ("OFF", 96.4, 185.0), ("ON", 97.4, 170.6), ("T.T.L.", 96.6, 145.4)):
        p.append(case.put(m, arts, n, (x, f, z), LEFT))
    p.append(case.put(m, arts, "ctrlcub", (105.4, f, 103.6), LEFT, size=17.0))
    # contrast knob
    kx, kz = 107.4, 201.8
    ring = lambda q, d, n=24: geo.xz([(kx + q * math.cos(2 * math.pi * i / n), kz + q * math.sin(2 * math.pi * i / n)) for i in range(n)], y + d)  # noqa: E731
    p.append(geo.loft("knob", [ring(8.2, 0.4), ring(8.2, 3.2), ring(6.6, 4.4), ring(5.9, 15), ring(5.5, 15.6)], m["black"], False, True))
    p.append(geo.cylinder("knobcap", 5.1, y + 15, y + 16.1, "y", m["grey"], (kx, kz), 24, 0.3))
    p.append(geo.box("line", (0.7, 11, 0.5), (kx, y + 9.6, kz + 5.9), m["grey"], 0))
    # mains rocker
    sx, sz = 119.6, 176.2
    fr = [geo.xz(geo.rrect(w, h, 0.8, 2, sx, sz), y + d) for w, h, d in ((14.4, 21, 0.4), (14.4, 21, 2.0), (13.8, 20.4, 2.4), (10.8, 17, 2.4), (10.8, 17, 0.8))]
    p.append(geo.loft("switchframe", fr, m["black"], False, True))
    rock = [(y + 0.6, sz - 8), (y + 5.6, sz - 7.4), (y + 2.6, sz + 1.0), (y + 2.1, sz + 8), (y + 0.6, sz + 8)]
    p.append(geo.prism("rocker", rock, "x", sx - 5, sx + 5, m["socket"], 0.4, 2))
    # T.T.L. socket: plated flange with two ears on the diagonal
    dx, dz = 118.0, 144.6
    a = math.radians(66)
    ears = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        q = 9.2 + 3.6 * max(0.0, abs(math.cos(t - a)) - 0.8) / 0.2
        ears.append((dx - q * math.cos(t), dz + q * math.sin(t)))
    p.append(geo.prism("flange", ears, "y", y + 0.3, y + 1.4, m["steel"], 0.2, 1))
    for s in (-1, 1):
        at = (dx - s * 11 * math.cos(a), y + 1.3, dz + s * 11 * math.sin(a))
        p.append(geo.cylinder("rivet", 1.6, y + 1, y + 2.0, "y", m["tin"], (at[0], at[2]), 12, 0.3))
    p += case.din(m, dx, dz, y + 2.6, [*case.fan(5, 240), (0, 0)], 7.6)
    p.append(geo.cylinder("grommet", 7.0, y - 1, y + 3.2, "y", m["black"], (107.3, 68.4), 22, 0.9))
    p.append(geo.box("rating", (73, 0.6, 57), (-107.9, y + 0.2, 84.6), m["tin"], 0))
    p.append(geo.decal("p_rating", 73, 57, (-107.9, y + 0.56, 113.1), LEFT, (0, 0, 1), m["prints"], arts["rating"][0]))
    return p


# --- leads -----------------------------------------------------------------------


def din_plug(m, x, y, z):
    """Straight DIN plug pushed home, pointing to the rear: metal body with a fluted grip, rubber boot."""

    def ring(q, d, n=20):
        return geo.xz([(x + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n)) for i in range(n)], y + d)

    def grip(d):
        return [v + Vector((v.x - x, 0, v.z - z)) * (0.0 if i % 2 else 0.045) for i, v in enumerate(ring(7.7, d))]

    body = [ring(6.6, -3), ring(6.6, 5.5), ring(7.6, 6), grip(7), grip(20), ring(7.4, 21.4), ring(6, 21.6)]
    boot = [ring(5.9, 21), ring(6.2, 21.6), ring(5.2, 38), ring(5.8, 38.6), ring(5.8, 41), ring(3.4, 41.4), ring(3.2, 42)]
    return [geo.loft("skirt", body, m["steel"], False, False), geo.loft("boot", boot, m["black"], False, True)]


def mains_plug(m, at, rz):
    """BS 1363 plug lying on its back, pins up."""
    body = [geo.xy(geo.rrect(w, d, r, 4, 0, 0), z) for w, d, r, z in
            ((40, 40, 9, 0), (45, 45, 9, 1.6), (49, 49, 9, 9), (50, 50, 9, 18), (50, 50, 9, 25), (48.6, 48.6, 8.4, 26.4))]  # fmt: skip
    for lp in body:
        for v in lp:
            if v.y < 0:
                v.x *= 1 - 0.26 * (-v.y / 25)
    p = [geo.loft("mainsplug", body, m["plug"]), geo.box("sleeve", (13, 12, 11), (0, -27, 4), m["plug"], 3, 2),
         geo.box("fuselabel", (15, 13, 0.4), (0, -4.5, 26.3), m["red"], 0), geo.box("earth", (8, 4, 22.7), (0, 14, 26), m["brass"], 0.5, 1),
         *(geo.box("pin", (6.4, 4, 17.7), (s * 11.1, -8.2, 26), m["brass"], 0.5, 1) for s in (-1, 1))]  # fmt: skip
    for o in p:
        geo.move(o, at, (0, 0, rz))
    return p


def leads(m, pc, mon):
    """pc and mon: where the computer and the monitor stand (their origins on the desk)."""
    ax, ay, az = pc[0] + 106.2, pc[1] + case.D - 2.0, pc[2] + 17
    bx, by, bz = mon[0] + 118.0, mon[1] + MD + 2.6, mon[2] + 144.6
    side = mon[0] + MW / 2 + 34
    out = [*din_plug(m, ax, ay, az), *din_plug(m, bx, by, bz)]
    path = [(ax, ay + 40, az), (ax + 4, ay + 54, az - 3), (ax + 26, ay + 63, 6), (side - 22, ay + 66, 3.4), (side, ay + 92, 3.4), (side + 5, ay + 220, 3.4),
            (side - 4, by - 30, 3.4), (side - 14, by + 40, 6), (side - 46, by + 74, 34), (bx + 12, by + 84, bz - 44), (bx + 1, by + 66, bz - 7), (bx, by + 40, bz)]  # fmt: skip
    out.append(geo.tube("rgb", path, 2.9, m["lead"], 10, 5))
    x, y, z = pc[0] - 178, pc[1] + case.D + 0.4, pc[2] + 16
    path = [(x, y - 1, z), (x, y + 8, z), (x - 3, y + 24, z - 6), (x - 16, y + 44, 5), (x - 44, y + 110, 3.6), (x - 52, y + 240, 3.6), (x - 48, y + 372, 3.8), (x - 36, y + 430, 8)]
    out.append(geo.tube("cordpc", path, 3.6, m["cord"], 10, 5))
    out += mains_plug(m, (x - 32.4, y + 461, 0), 0)
    x, y, z = mon[0] + 107.3, mon[1] + MD + 1, mon[2] + 68.4
    path = [(x, y, z), (x, y + 9, z - 1), (x - 6, y + 26, z - 26), (x - 26, y + 40, 12), (x - 66, y + 48, 3.6), (x - 130, y + 46, 3.6), (x - 176, y + 60, 3.8), (x - 196, y + 82, 8)]
    out.append(geo.tube("cordmon", path, 3.6, m["cord"], 10, 5))
    out += mains_plug(m, (x - 209, y + 109, 0), 26)
    return out


def far(m):
    out = [geo.box("f", (MW - 2, MD, MH - 2), (0, MD / 2, 1), m["cab"], 0), geo.box("f", (MW - 2, 16, MH - 2), (0, -8, 1), m["bezel"], 0),
           geo.box("f", (337, 18, 271.6), (0, -25.6, 7.3), m["bezel"], 0)]  # fmt: skip
    # the floor lies close behind the glass, so that the bake's rays start outside it
    geo.cut(out[2], [geo.box("t", (286, 40, 218), (0, -47.5, CZ - 109), None, 0)], m["bezel"])
    return out
