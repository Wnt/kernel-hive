"""Rear of the IBM 5160: panel, slots with their cards, power supply face, keyboard socket, switch.

`u` runs from the left edge as seen from behind, `v` up from the lower edge of the cover, both in mm
as measured in the photograph; the unit's x is 248 - u and its z is 9 + v. Sources: ibm5160.sources.md.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from commodore import plate

Z0, FACE = 9.0, 406.0  # lower edge of the cover; outer face of the panel
SLOT0, PITCH, BACK = 306.2, 20.32, 398.0  # first slot from the left, slot pitch, floor of the recess
RIGHT, UP = (-1, 0, 0), (0, 0, 1)


def X(u):
    return 248.0 - u


def Z(v):
    return Z0 + v


def slot_x(i):
    return X(SLOT0 + PITCH * i)


def quad(m, arts, name, u0, u1, v0, v1, y=FACE + 0.12):
    return plate(m, arts, name, u1 - u0, v1 - v0, (X((u0 + u1) / 2), y, Z((v0 + v1) / 2)), RIGHT, UP)


def screw(m, u, v, turn, r=4.3, y=FACE):
    """Hex head with a slot."""
    x, z = X(u), Z(v)
    head = geo.cylinder("screw", r, y - 0.2, y + 3.0, "y", m["steel"], (x, z), 6, 0.45)
    ring = geo.cylinder("washer", r + 0.7, y - 0.2, y + 0.8, "y", m["steel"], (x, z), 16)
    cut = geo.box("slit", (r * 1.75, 0.3, 1.1), (x, y + 2.95, z - 0.55), m["void"], 0)
    for ob in (head, cut):
        geo.move(ob, (0, 0, 0), (0, turn, 0), (x, 0, z))
    return [ring, head, cut]


def dee(ln, w, x, z, r=1.8, seg=3):
    """D outline standing on end, the long side towards +x."""
    out = []
    for px, pz in geo.rrect(w, ln, r, seg):
        k = 1 - (w / 2 - px) / w * 2 * 0.176 * w / ln
        out.append((x + px, z + pz * k))
    return out


def printed(m, arts, name, pts, x, z, y, w, ln):
    """Contact face: the outline filled, sampling the print whose top row belongs at +x."""
    ob = geo.loft("contacts", [geo.xz(pts, y - 0.3), geo.xz(pts, y)], m["plate"], False, True)
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = arts[name][0]
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((c.z - z) / ln + 0.5), v0 + (v1 - v0) * ((c.x - x) / w + 0.5))
    return ob


SIZES = {9: (16.3, 25.0), 25: (38.3, 47.04), 37: (54.8, 63.5)}


def dsub(m, arts, x, z, n, male=False, y=BACK - 1.5):
    """D connector standing on end behind a bracket slot, facing +y."""
    ln, span = SIZES[n]
    out = []
    rim = geo.loft("rim", [geo.xz(dee(ln + 2.6, 10.6, x, z, 2.6), y + d) for d in (-0.2, 0.7)], m["steel"], False, True)
    if male:
        a, b = dee(ln + 0.9, 8.9, x, z, 2.2), dee(ln, 8.0, x, z, 1.8)
        out.append(
            geo.loft(
                "shell",
                [geo.xz(a, y), geo.xz(a, y + 6), geo.xz(b, y + 6), geo.xz(b, y + 0.9)],
                m["steel"],
                False,
                False,
            )
        )
        out.append(geo.loft("floor", [geo.xz(b, y + 0.9), geo.xz(b, y + 1.0)], m["socket"], False, True))
        rows = ((n + 1) // 2, n // 2)
        for j, c in enumerate(rows):
            for i in range(c):
                at = (x + (0.5 - j) * 2.84, z + (i - (c - 1) / 2) * 2.77)
                out.append(geo.cylinder("pin", 0.52, y + 0.9, y + 5.4, "y", m["gold"], at, 5))
    else:
        a, b = dee(ln, 7.9, x, z), dee(ln - 0.9, 7.0, x, z, 1.4)
        out.append(
            geo.loft(
                "shell",
                [geo.xz(a, y), geo.xz(a, y + 5.8), geo.xz(b, y + 5.8), geo.xz(b, y + 5.4)],
                m["steel"],
                False,
                False,
            )
        )
        name = {9: "de9", 25: "db25", 37: "dc37"}[n]
        out.append(printed(m, arts, name, b, x, z, y + 5.45, 7.8, ln))
    for s in (-1, 1):
        c = (x, z + s * span / 2)
        out.append(geo.cylinder("jack", 2.75, y, y + 6.2, "y", m["steel"], c, 6))
        out.append(geo.cylinder("bore", 1.25, y + 6.0, y + 6.26, "y", m["void"], c, 8))
    return [rim, *out]


def recess(m):
    """Stamped recess with its slotted floor."""
    cx, cz, w, h = X(377), Z(66.5), 166.0, 93.0

    def lp(g, y, r):
        return geo.xz(geo.rrect(w + 2 * g, h + 2 * g, r, 5, cx, cz), y)

    walls = geo.loft("stamping", [lp(4.6, FACE, 11), lp(3.4, FACE - 0.1, 10), lp(1.6, FACE - 1.0, 8), lp(0.4, FACE - 2.6, 6.6), lp(0, FACE - 4.6, 6), lp(0, BACK, 6)],
                     m["panel"], False, False)  # fmt: skip
    geo.shade(walls, math.radians(50))
    floor = geo.box("slotplate", (w + 2, 1.0, h + 2), (cx, BACK - 0.5, cz - h / 2 - 1), m["panel"], 0)
    geo.cut(
        floor, [geo.box("s", (11.4, 6, 86.0), (slot_x(i), BACK - 0.5, Z(26.6)), None, 0) for i in range(8)], m["panel"]
    )
    return [walls, floor]


def bracket(m, i):
    return geo.box("bracket", (18.4, 0.9, 100), (slot_x(i), BACK - 1.95, Z(18)), m["bracket"], 0)


def connectors(m, arts):
    """What the three cards show at the rear, by slot."""
    return {
        0: dsub(m, arts, slot_x(0), Z(57.9), 25, True),
        2: dsub(m, arts, slot_x(2), Z(66.2), 37),
        6: dsub(m, arts, slot_x(6), Z(45.5), 9) + cbm.rca(m, slot_x(6), Z(86), BACK - 1.5, 1, "white", 5.2),
    }


def slots(m, arts):
    """Recess, eight brackets and the connectors of three cards."""
    out = recess(m) + [bracket(m, i) for i in range(8)]
    return out + [o for obs in connectors(m, arts).values() for o in obs]


def hexagon(w, h, k, x, z):
    """Flange with pointed ends: w over the points, h high, k the length of the flat sides."""
    p = [(-k / 2, -h / 2), (k / 2, -h / 2), (w / 2 - 3.6, -7), (w / 2 - 0.8, -3.6), (w / 2, 0), (w / 2 - 0.8, 3.6), (w / 2 - 3.6, 7),
         (k / 2, h / 2), (-k / 2, h / 2), (-w / 2 + 3.6, 7), (-w / 2 + 0.8, 3.6), (-w / 2, 0), (-w / 2 + 0.8, -3.6), (-w / 2 + 3.6, -7)]  # fmt: skip
    return [(x + a, z + b) for a, b in p]


def iec_shape(w, h, c, x, z):
    """IEC outline: rectangle with the two upper corners cut."""
    p = [
        (-w / 2, -h / 2),
        (w / 2, -h / 2),
        (w / 2, h / 2 - c),
        (w / 2 - c, h / 2),
        (-w / 2 + c, h / 2),
        (-w / 2, h / 2 - c),
    ]
    return [(x + a, z + b) for a, b in p]


def inlet(m, x, z, y, body):
    """IEC C14: `body` is the flange (consumed); shroud well 15 mm deep with its three blades."""
    geo.cut(body, [geo.prism("s", iec_shape(24.4, 16.6, 4.4, x, z), "y", y - 15, y + 9, None, 0.8, 1)], m["pit"])
    out = [body]
    for dx, dz in ((-7, -2), (7, -2), (0, 2)):
        out.append(geo.box("blade", (2.0, 14.0, 4.0), (x + dx, y - 8.0, z + dz - 2.0), m["steel"], 0.35, 1))
    return out


def outlet(m, x, z, y, body):
    """IEC C13 face: a tongue with three slots standing in the well that takes the plug's shroud."""
    geo.cut(body, [geo.prism("s", iec_shape(30, 23, 6, x, z), "y", y - 12, y + 9, None, 1.5, 2)], m["pit"])
    tongue = geo.prism("tongue", iec_shape(23.6, 15.8, 4.2, x, z), "y", y - 12.5, y - 0.6, m["socket"], 0.8, 2)
    slits = [geo.box("s", (2.6, 12, 5.6), (x + dx, y, z + dz - 2.8), None, 0) for dx, dz in ((-7, -2), (7, -2), (0, 2))]
    geo.cut(tongue, slits, m["pit"])
    return [body, tongue]


def supply(m, arts):
    """Face of the power supply: fan louvres, mains inlet and display outlet on one plate."""
    out = []
    cx, cz = X(199), Z(69)
    disc = geo.cylinder("louvre", 41, FACE - 3.6, FACE - 2.6, "y", m["bracket"], (cx, cz), 48)
    fins, holes = [], []
    for i in range(9):
        dz = -29.5 + 8.2 * i
        half = math.sqrt(38.2**2 - (abs(dz) + 2.5) ** 2) - 0.6 if abs(dz) < 35 else 9.0
        holes.append(geo.prism("s", geo.rrect(2 * half, 6.4, 1.8, 2, cx, cz + dz - 0.2), "y", FACE - 8, FACE + 1, None))
        prof = [(-3.0, 4.4), (-1.5, 4.0), (-0.5, 2.7), (-0.5, 2.0), (-1.0, 2.0), (-1.8, 3.1), (-3.0, 3.4)]
        fins.append(
            geo.prism(
                "fin", [(FACE + y, cz + dz + z) for y, z in prof], "x", cx - half + 0.4, cx + half - 0.4, m["bracket"]
            )
        )
    geo.cut(disc, holes, m["bracket"])
    out += [disc, *fins]
    px, pz = X(108), Z(31)
    base = geo.prism("iecplate", geo.rrect(114, 38, 18.9, 9, px, pz), "y", FACE - 1.0, FACE + 0.9, m["bracket"], 0.5, 2)
    ox, ix, y = X(79.2), X(133.4), FACE + 0.9
    geo.cut(
        base, [geo.prism("s", iec_shape(30.9, 24, 6, x, pz), "y", y - 9, y + 9, None) for x in (ox, ix)], m["bracket"]
    )
    out.append(base)
    for x, make in ((ox, outlet), (ix, inlet)):
        flange = geo.prism("flange", hexagon(53, 31, 24, x, pz), "y", y + 0.02, y + 1.7, m["socket"], 0.5, 2)
        well = geo.prism("wellbox", iec_shape(30.8, 23.9, 6, x, pz), "y", y - 16.5, y + 1.0, m["socket"])
        cutter = [
            geo.prism(
                "s",
                iec_shape(30, 23, 6, x, pz) if make is outlet else iec_shape(24.4, 16.6, 4.4, x, pz),
                "y",
                y - 5,
                y + 9,
                None,
            )
        ]
        geo.cut(flange, cutter, m["pit"])
        out.append(flange)
        out += make(m, x, pz, y + 1.7, well)
        for s in (-1, 1):
            out.append(geo.cylinder("rivet", 2.7, y + 1.5, y + 2.6, "y", m["rivet"], (x + s * 20, pz), 16, 0.3))
            out.append(geo.cylinder("rivhole", 1.2, y + 2.5, y + 2.7, "y", m["void"], (x + s * 20, pz), 8))
    return out


def din_socket(m, x, z):
    """5-pin DIN socket seen through its hole in the panel."""
    out = [geo.cylinder("dinwell", 11.2, FACE - 9, FACE - 8, "y", m["void"], (x, z), 24),
           geo.cylinder("dinface", 6.6, FACE - 8, FACE - 3.4, "y", m["socket"], (x, z), 22, 0.4)]  # fmt: skip

    def ring(r, y):
        return [
            geo.Vector((x + r * math.cos(2 * math.pi * i / 24), y, z + r * math.sin(2 * math.pi * i / 24)))
            for i in range(24)
        ]

    out.append(
        geo.loft(
            "dinring",
            [ring(9.2, FACE - 8), ring(9.2, FACE - 2.4), ring(7.8, FACE - 2.4), ring(7.8, FACE - 8)],
            m["socket"],
            False,
            False,
        )
    )
    for i in range(5):
        t = math.radians(180 * i / 4)
        out.append(
            geo.cylinder(
                "dinhole",
                0.85,
                FACE - 3.5,
                FACE - 3.3,
                "y",
                m["void"],
                (x + 4.9 * math.cos(t), z + 4.9 * math.sin(t)),
                8,
            )
        )
    return out


def switch(m, arts):
    """Power switch at the rear right corner: black block, sunken well, red paddle in the On position."""
    y0, y1, z0 = 355.6, 409.0, Z(22)
    b = geo.box("swblock", (15.4, y1 - y0, 56), (241.2, (y0 + y1) / 2, z0), m["panel"], 1.0, 2)
    geo.cut(b, [geo.box("s", (24, 30, 44), (248.9, 375.0, Z(28)), None, 2.0, 2)], m["pit"])
    prof = [(238, 63.5), (244.6, 64.5), (246.4, 59), (255.2, 38), (255.0, 36), (253.6, 35.4), (238, 36.5)]
    # prism along y takes (x, z)
    pad = geo.prism("paddle", [(x, Z(v)) for x, v in prof], "y", 367.0, 383.4, m["red"], 0.7, 2)
    return [b, pad, plate(m, arts, "sw", 16, 52, (249.02, 399.8, Z(50)), (0, 1, 0), (0, 0, 1))]


def sheet(m, arts):
    """The black rear sheet with every opening cut, and all that stays on it when the machine is taken apart."""
    w, z0, z1 = 493.0, Z(1.6), 139.8
    r = geo.rrect(w, z1 - z0, 8.6, 5, 0, (z0 + z1) / 2)
    pts = [(-216, 3.0), (216, 3.0), (216, z0), *r, (-216, z0)]
    ob = geo.prism("rearpanel", pts, "y", FACE - 1.2, FACE, m["panel"])
    dx, dz = X(274), Z(21)
    holes = [
        geo.prism("s", geo.rrect(166 + 9, 93 + 9, 11, 5, X(377), Z(66.5)), "y", FACE - 9, FACE + 9, None),
        geo.cylinder("s", 38.5, FACE - 9, FACE + 9, "y", None, (X(199), Z(69)), 48),
        geo.prism("s", geo.rrect(108, 32, 15.9, 6, X(108), Z(31)), "y", FACE - 9, FACE + 9, None),
        geo.cylinder("s", 10, FACE - 9, FACE + 9, "y", None, (dx, dz), 28),
    ]
    geo.cut(ob, holes, m["panel"])
    out = [ob, quad(m, arts, "type5160", 79.5, 143.5, 53, 117)]
    out += [geo.box("castplate", (27, 1.0, 72.4), (X(258.1), FACE + 0.1, Z(55.6)), m["panel"], 0.35, 1),
            geo.box("castslot", (22, 0.4, 1.3), (X(258.1), FACE + 0.6, Z(55.0)), m["void"], 0)]  # fmt: skip
    out += [quad(m, arts, "n5160", 8, 33, 88.5, 114.5), quad(m, arts, "barcode", 471, 490, 26, 109.6)]
    for n, u, v, h in (("ok27", 287.5, 125.6, 10.6), ("hipot", 282, 113, 12.4)):
        rect, asp = arts[n]
        out.append(geo.decal("d_" + n, h * asp, h, (X(u), FACE + 0.1, Z(v)), RIGHT, UP, m["decal"], rect))
    for u, v, t in ((43, 106, 30), (44, 1.5, 12), (233, 107, -8), (234, 3.5, 6)):
        out += screw(m, u, v, t, 3.0)
    out += screw(m, 258, 122.4, 20, 3.0, FACE + 0.6)
    return out


def panel(m, arts):
    dx, dz = X(274), Z(21)
    return [*sheet(m, arts), *slots(m, arts), *supply(m, arts), *din_socket(m, dx, dz), *switch(m, arts)]


def cover_screws(m):
    out = []
    for u, v, t in ((13, 123, 65), (14, 14, 35), (238, 126, -20), (482.6, 124, 15), (482, 14, 65)):
        out += screw(m, u, v, t)
    return out
