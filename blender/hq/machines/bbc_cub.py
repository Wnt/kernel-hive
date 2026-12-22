"""Microvitec Cub 653, the metal-cased 14 inch RGB monitor photographed with the BBC Micro,
and the leads of the desk set. Origin: middle of the cabinet's front edge, y back, z = 0 its
lower edge (the feet reach to -14). Proportions are scaled from five photos, the scale itself
from the visible glass of a 14 inch tube: see bbc.sources.md."""

import math

import geo
from machines import bbc_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

MW, MH, MD, OUT = 350.0, 285.0, 313.0, 35.6
CZ, RADIUS, APEX = 142.0, 580.0, -53.5  # the tube: middle, radius of its glass, depth of its middle
GLASS, PHOSPHOR, RASTER = (304.0, 242.0), (272.0, 209.0), (234.0, 182.0)
LEFT = (-1, 0, 0)


def glass_y(x, z):
    return geo.tube_y(x, z, 0, APEX, RADIUS)


def loop(w, h, r, y, cz=CZ, bow=0.0, n=6, seg=4):
    """Rounded rectangle whose sides swell by `bow` (one figure, or sides and top); y may follow the glass."""
    out = []
    bx, bz = bow if isinstance(bow, tuple) else (bow, bow)
    for x, z in geo.rrect_n(w, h, r, seg, n):
        x, z = x * (1 + 2 * bx / w * (1 - (2 * z / h) ** 2)), z * (1 + 2 * bz / h * (1 - (2 * x / w) ** 2))
        out.append(Vector((x, y(x, z) if callable(y) else y, z + cz)))
    return out


def mask(n=9, seg=8):
    """The black moulding round the glass: rises from the bezel's floor and rolls in to the tube."""
    lip = lambda x, z: min(-32.0, glass_y(x, z) - 2.0)  # noqa: E731
    b, gy = (5.5, 3.8), glass_y
    return [loop(305, 246, 38, -24, CZ, b, n, seg), loop(304, 245, 37, -29, CZ, b, n, seg), loop(301, 243, 36, lambda x, z: lip(x, z) + 0.8, CZ, b, n, seg),
            loop(296, 238, 34, lip, CZ, b, n, seg), loop(291, 233, 32, lambda x, z: gy(x, z) - 1.3, CZ, b, n, seg), loop(288.5, 231, 31, lambda x, z: gy(x, z) + 1.2, CZ, b, n, seg)]  # fmt: skip


def rim(up, n, seg):
    """Black border of the glass, from under the moulding to the phosphor; `up` is its height over the glass."""
    y = lambda x, z: glass_y(x, z) - up  # noqa: E731
    w, h = PHOSPHOR
    b = (7.3, 4.1)
    return [loop(296, 238, 33, y, CZ, (3, 2), n, seg), loop(282, 221, 26, y, CZ, (5.4, 3.1), n, seg), loop(w, h, 19, y, CZ, b, n, seg)]


def monitor(m, arts):
    body = geo.box("cabinet", (MW, MD, MH), (0, MD / 2, 0), m["cab"], 1.6, 2)
    vents(m, body)
    p = [body, *bezel(m, arts), *rear(m, arts)]
    for s in (-1, 1):  # the cover ends in a fold above the chassis
        p.append(geo.box("seamline", (0.5, MD - 3, 0.7), (s * (MW / 2 - 0.16), MD / 2, 80.6), m["cabline"], 0))
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"])
    trim(edge)
    return [*p, *underside(m), edge], screen


def trim(edge, r=34.0):
    """Round the glass's square corners, which would stand out through the bezel."""
    ax, az = GLASS[0] / 2 - r, GLASS[1] / 2 - r
    for v in edge.data.vertices:
        x, z = v.co.x, v.co.z - CZ
        dx, dz = abs(x) - ax, abs(z) - az
        if dx > 0 and dz > 0 and math.hypot(dx, dz) > r:
            k = r / math.hypot(dx, dz)
            x, z = math.copysign(ax + dx * k, x), math.copysign(az + dz * k, z)
            v.co = (x, glass_y(x, z), z + CZ)


def feet(m, n=24):
    out = []
    for x, y, r in ((-90.5, 219, 18), (90.5, 219, 18), (-108, 17, 18), (108, 17, 18)):
        rings = [geo.xy([(x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n)) for i in range(n)], z)
                 for q, z in ((r, 0.4), (r - 0.9, -12.8), (r - 1.9, -14), (5.4, -14), (5.0, -8))]  # fmt: skip
        out.append(geo.loft("under_foot", rings, m["dark"], False, True))
    return out


def underside(m):
    """Rubber feet, the screws of the chassis and the bezel, four empty holes."""
    out = feet(m)
    for x, y in ((136, 285.7), (-136, 285.7), (16, 303), (154, 98.5), (-154, 98.5), (-36.6, 91.6)):
        out += case.screw(m, (x, y, 0), "-z", 3.1, "tin", 1.4)
    for x in (-150, 0, 150):
        out += case.screw(m, (x, -6.7, 0.7), "-z", 3.0, "dark", 0.6)
    for x, y in ((119, 284.6), (-119, 284.6), (129, 40.5), (-129, 40.5)):
        out.append(geo.cylinder("hole", 1.7, -0.12, 0.4, "z", m["void"], (x, y), 12, 0))
    for o in out:
        o.name = "under_" + o.name
    return out


def vents(m, body):
    x, tools = MW / 2, []
    for s in (-1, 1):
        for y in (25, 97.5, 170, 243):
            for z in (269.5, 260.6):
                tools.append(geo.box("t", (8, 48.5, 2.8), (s * x, y + 24.2, z - 1.4), None, 0))
        for y in (179.5, 240.5):
            for i in range(4):
                tools.append(geo.box("t", (8, 48.5, 2.6), (s * x, y + 24.2, 22.9 + 8.87 * i), None, 0))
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
             loop(337, h - 1, 3, -35.0, fz), loop(334.6, h - 3.4, 3, -OUT, fz), loop(324, 262, 6, -OUT, CZ - 1), loop(321, 259, 8, -33.6, CZ - 1),
             loop(319, 257, 9, -25.5, CZ - 1.4), loop(296, 234, 36, -24.5, CZ, 1.5)]  # fmt: skip
    frame = geo.loft("bezel", rings, m["bezel"], False, False)
    geo.shade(frame, math.radians(28))
    sur = geo.loft("surround", mask(), m["black"], False, False)
    geo.shade(sur, math.radians(60))
    # the glass is black outside the phosphor
    band = geo.loft("band", rim(0.4, 12, 7), m["glassblack"], False, False)
    geo.shade(band, math.radians(60))
    p = [frame, sur, band]
    for x in (-93.3, 96.5):
        p += case.screw(m, (x, -7.4, MH / 2 + 141.8), "+z", 3.0, "dark", 0.7)
    for s, d in ((-1, "-x"), (1, "+x")):
        p += case.screw(m, (s * 174.3, -6.6, 64.9), d, 3.0, "dark", 0.7)
    # badge block and lamp block, both running from the flange to the front, and the power lamp
    p.append(geo.hull("badgeblock", [(-133.5, -36.6, 0.8), (-88.5, -36.6, 0.8), (-88.5, -15, 0.8), (-133.5, -15, 0.8)],
                      [(-132.5, -36.2, 15.4), (-89.5, -36.2, 15.4), (-89.5, -26, 17.5), (-132.5, -26, 17.5)], m["bezel"], 0.8, 2))  # fmt: skip
    p.append(geo.prism("badgeplate", geo.rrect(41.5, 12.3, 1.2, 3, -111, 8.1), "y", -37.0, -36, m["black"]))
    p.append(case.put(m, arts, "badge", (-111, -37.2, 8.1), size=9.8))
    p.append(geo.box("lampblock", (12, 21, 12.4), (121, -25.9, 0.8), m["bezel"], 0.6, 2))
    p.append(geo.box("lamp", (8, 2.6, 8), (121, -36.2, 3.4), m["lampon"], 0.5, 1))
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
    geo.cut(out[2], [geo.box("t", (300, 40, 240), (0, -47.5, CZ - 121), None, 0)], m["bezel"])
    ring = [q for i, q in enumerate(mask(3, 2)) if i in (1, 3)] + rim(1.4, 3, 2)
    out.append(geo.loft("f", ring, m["black"], False, False))
    for x, y in ((-90.5, 219), (90.5, 219), (-108, 17), (108, 17)):
        out.append(geo.cylinder("f", 17.5, -14, 0.5, "z", m["dark"], (x, y), 8, 0))
    return out
