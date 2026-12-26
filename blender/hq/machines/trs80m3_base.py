"""Underside and rear of the TRS-80 Model III: the pan with all its slots, the feet, power switch and thumbwheels, the three
card edges and the RS-232 socket that look down, the plate with mains lead and cassette socket. Case frame, see trs80m3_case."""

import math

import commodore
import geo
import ports as pt
from machines import trs80m3_case as tc

FLOOR, LEDGE = 13.0, 17.5  # height of the raised floor and of the ledge round it
FEET = [(s * 193.5, -190.5) for s in (-1, 1)] + [(-196.5, 208.0), (198.0, 208.0)]
SLIT = 2.4
# floor slots across: x from, x to, first y, pitch, count
ACROSS = [(-192.7, -151.0, -19.6, 10.07, 3), (-202.5, -151.0, 10.6, 10.07, 11), (17.6, 44.2, -20.0, 10.15, 4), (17.6, 44.8, 50.5, 10.23, 8),
          (85.0, 138.0, -19.7, 10.05, 12), (151.8, 203.0, -19.4, 10.0, 12), (84.8, 138.0, 111.0, 10.1, 5), (151.4, 202.3, 110.2, 10.0, 5),
          (58.0, 137.2, 161.5, 9.8, 6), (151.0, 201.8, 160.2, 9.7, 4), (150.8, 188.8, 199.0, 9.7, 2)]  # fmt: skip
ALONG = [(169.7, 210.0, -148.9, 10.07, 5), (134.6, 212.2, -99.6, 10.17, 10)]  # y from, y to, first x, pitch, count
# port ledge, all along y: y from, y to, first x, pitch, count
LEDGE_SLOTS = [(263.4, 278.0, -116.2, 1, 1), (263.6, 288.0, -106.4, 10.1, 5), (232.2, 288.7, -56.4, 1, 1), (276.4, 287.8, -47.4, 9.87, 10), (232.4, 279.2, 61.1, 1, 1),
               (231.8, 286.4, 70.9, 9.92, 7), (272.4, 283.8, 146.0, 9.67, 7)]  # fmt: skip
SCREWS = [
    (-218.5, -206.5),
    (0.0, -209.0),
    (218.5, -206.5),
    (-229.0, 114.1),
    (225.4, 219.0),
    (-227.0, 243.7),
    (-121.0, 287.3),
    (52.7, 288.2),
]
SWITCH, WHEELS = (223.0, -145.0), (-49.0, -10.0)
IO, PRINTER, DISK = (3.6, 262.4), (172.4, 258.8), (173.0, 233.8)  # middles of the card edges; DISK is the front one
MAINS, DIN = (-184.0, 49.0), (-153.5, 47.0)  # x, z on the plate
PLATE = 268.5


def plan(side, front, rear, r=5.0):
    """Outline of the pan, drawn in at the sides, in front and behind."""
    a, b, c = -222.6 + front, 297.4 - rear, 239.4 - side
    return tc.outline(
        [
            (-236.5 + side, a, r),
            (236.5 - side, a, r),
            (c, -40.0, 0),
            (235.0 - side, b, r),
            (-235.0 + side, b, r),
            (-c, -40.0, 0),
        ],
        0.0,
        3,
    )


def slits(rows, along, z0, z1):
    out = []
    for a, b, q, step, n in rows:
        for i in range(n):
            c = q + i * step
            size, at = ((SLIT, b - a), (c, (a + b) / 2)) if along else ((b - a, SLIT), ((a + b) / 2, c))
            out.append(geo.box("s", (*size, z1 - z0), (*at, z0), None, 0))
    return out


def pan(m):
    """Lower case half. The raised floor is a slab of its own in the ledge's opening."""
    c = m["case"]
    top = tc.SEAM - 1.2
    way = (
        (0, 0, 0, top),
        (0.3, 0.6, 0.2, 26.5),
        (0.8, 2.6, 0.4, 22.6),
        (2.0, 7.5, 1.0, 19.6),
        (3.4, 11, 1.8, 18.2),
        (5.2, 15, 2.6, LEDGE),
    )
    ob = geo.loft("pan", [geo.xy(plan(*g), z) for *g, z in way], c)
    inner = [
        geo.xy(plan(g, f, r), z)
        for g, f, r, z in ((3.2, 3.2, 3.2, 60), (3.6, 5.0, 3.4, 27), (6, 13, 4, 21.6), (9, 17, 5, 20.6))
    ]
    geo.cut(ob, [geo.loft("s", inner, None)], m["inner"])
    # the tongue that the upper case stands round: the dark line of the joint
    lip = [geo.xy(plan(2.2, 2.2, 2.2), z) for z in (top - 1.5, tc.SEAM + 1.0)]
    lids = [geo.loft("tongue", lip, m["dull"], False, False)]
    geo.cut(ob, [geo.prism("s", geo.rrect(413, 421, 5, 3, 0, 8.25), "z", 0, 50, None)], c)
    a, b = tc.NOTCH
    for o in (ob, lids[0]):
        geo.cut(o, [geo.box("s", (b - a, 60, 60), ((a + b) / 2, tc.PORTS[0] + 30, 5), None, 0)], c)
    lids += [geo.box("panwall", (2.0, 24.0, tc.SEAM - 1.2 - 18), (x, 282.0, 18), c, 0) for x in (a - 1, b + 1)]
    holes = [geo.box("s", (17, 30, 40), (*SWITCH, 5), None, 0)] + [
        geo.box("s", (9, 33, 40), (-222.4, y, 5), None, 0) for y in WHEELS
    ]
    holes += [geo.cylinder("s", 5.2, 5, 60, "z", None, (s * 215.8, -74.3), 16) for s in (-1, 1)]
    step = [
        (-30.0, 236.2),
        (37.2, 236.2),
        (37.2, 256.4),
        (45.2, 256.4),
        (45.2, 268.3),
        (-37.8, 268.3),
        (-37.8, 256.4),
        (-30.0, 256.4),
    ]
    holes += [geo.prism("s", pt.rounded(step, 1.5), "z", 5, 60, None)]
    holes += [
        geo.prism("s", geo.rrect(w, h, 3, 3, x, y), "z", 5, 60, None)
        for x, y, w, h in ((172.2, 233.4, 58, 9.4), (171.8, 258.6, 58, 11.6))
    ]
    geo.cut(ob, holes, c)
    geo.cut(ob, slits(LEDGE_SLOTS, True, 5, 60), m["dull"])
    way = [[geo.Vector((x, y, z)) for x, y in ((211, -81), (232.6, -81), (231.2, 219), (211, 219))] for z in (5, 23.0)]
    for s in (-1, 1):  # long hollow beside the floor, on either side
        tray = [[geo.Vector((s * p.x, p.y, p.z)) for p in lp] for lp in way]
        geo.cut(ob, [geo.loft("s", tray, None)], c)
        roof = [geo.Vector((s * x, y, 23.0)) for x, y in ((205, -88), (233.6, -88), (232.2, 220), (205, 220))]
        lid = geo.loft("panroof", [roof, [p + geo.Vector((0, 0, 2.4)) for p in roof]], c)
        cuts = [geo.cylinder("s", 5.2, 5, 60, "z", None, (s * 215.8, -74.3), 16)]
        if s < 0:
            cuts += [geo.box("s", (9, 33, 40), (-222.4, y, 5), None, 0) for y in WHEELS]
        geo.cut(lid, cuts, c)
        lids += [lid, geo.box("panroof", (1.6, 303, 9), (s * 209.4, 70, 15), c, 0)]
    g = [(0, 19.0), (0.4, 17.0), (3.8, FLOOR + 0.9), (4.6, FLOOR + 0.2), (5.6, FLOOR)]
    base = geo.loft("floor", [geo.xy(geo.rrect(421.0 - 2 * d, 427.5 - 2 * d, 9 - d, 4, 0, 8.25), z) for d, z in g], c)
    geo.cut(base, [geo.cylinder("s", 9.5, 5, 40, "z", None, (s * 215.8, -74.3), 20) for s in (-1, 1)], c)
    geo.cut(base, slits(ACROSS, False, 5, 40) + slits(ALONG, True, 5, 40), m["dull"])
    ob.data.validate()
    return [ob, base, *lids]


def down(p, x, y, z):
    """A thing modelled at the origin looking along +Y, turned to look down from height z."""
    return [geo.move(o, (x, y, z), (-90, 0, 0)) for o in p]


def fittings(m, arts):
    out = []
    for x, y in FEET:
        n = 20
        ring = [(12.4, FLOOR + 0.4), (12.4, FLOOR - 1.4), (11.2, 1.0), (10.6, 0), (5.2, 0), (5.2, 4.5)]
        out.append(
            geo.loft(
                "foot",
                [
                    [
                        geo.Vector((x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z))
                        for i in range(n)
                    ]
                    for q, z in ring
                ],
                m["rubber"],
            )
        )
        out += down(pt.screw(m, arts, 0, 0, 0, 4.0, 1.6, n=12), x, y, 4.6)
    for x, y in SCREWS:
        z = 23.0 if abs(y - 114.1) < 1 else LEDGE
        out += down(pt.screw(m, arts, 0, 0, -0.2, 3.9, 1.7, n=12), x, y, z)
    for x, y in ((0, 35.1), (63.9, -36.7), (64.2, 77.9)):
        out += down(pt.screw(m, arts, 0, 0, -0.2, 2.6, 1.2, n=10), x, y, FLOOR)
    # labels: the big one reads with the front of the machine up
    out.append(
        geo.decal("rating", 167, 44, (-65.8, -42.5, FLOOR - 0.06), (1, 0, 0), (0, -1, 0), m["plate"], arts["rating"][0])
    )
    out.append(
        geo.decal(
            "warranty", 49, 27, (-203.5, 245.0, LEDGE - 0.06), (1, 0, 0), (0, -1, 0), m["plate"], arts["warranty"][0]
        )
    )
    return out


def controls(m):
    """Rocker of the power switch; the two thumbwheels, brightness and contrast, whose rims stand in their slots."""
    x, y = SWITCH
    prof = [(y - 13, 21.0), (y, 23.5), (y + 13, 19.5), (y + 13, 34), (y - 13, 34)]
    out = [geo.box("switchbody", (16.2, 29.2, 14), (x, y, 24.5), m["black"], 0), geo.prism("rocker", prof, "x", x - 6.6, x + 6.6, m["black"], 0.6, 1),
           geo.cylinder("dot", 1.5, 21.6, 23.0, "z", m["white"], (x, y - 6.5), 12)]  # fmt: skip
    for y in WHEELS:
        n = 28
        ring = [
            geo.yz(
                [(y + r * math.cos(2 * math.pi * i / n), 38.0 + r * math.sin(2 * math.pi * i / n)) for i in range(n)],
                -222.4 + d,
            )
            for r, d in ((15.4, -3.6), (16.0, -3.0), (16.0, 3.0), (15.4, 3.6))
        ]
        out.append(geo.loft("wheel", ring, m["black"]))
    return out


def sockets(m, arts):
    """What looks out of the ledge: bare edges of the boards, and the RS-232 socket behind the expansion edge."""
    out = []
    for (x, y), w, name in ((IO, 70, "edge50"), (PRINTER, 47, "edge34"), (DISK, 47, "edge34")):
        z = 19.4
        out.append(geo.box("fill_edge", (w, 1.6, 26), (x, y, z), m["pcb"], 0))
        for s in (-1, 1):
            out.append(
                geo.decal(
                    "fill_fingers", w, 9.0, (x, y + s * 0.86, z + 4.5), (s, 0, 0), (0, 0, -1), m["plate"], arts[name][0]
                )
            )
    out += [
        geo.box("fill_dsub", (53.4, 12.6, 12), (3.6, 245.4, 24.0), m["zinc"], 0.6, 1),
        geo.box("fill_dface", (38.4, 8.4, 4), (3.6, 245.4, 21.4), m["black"], 0),
    ]
    return out


def leads(m, arts):
    """Zinc box behind the rear opening with the cassette socket and the mains lead; the lead itself."""
    a, b = tc.NOTCH
    z0, z1 = LEDGE + 1.0, 65.0
    w = geo.box("leadplate", (b - a + 4, 1.0, z1 - z0), ((a + b) / 2, PLATE - 0.5, z0), m["dark"], 0)
    out = [w, geo.box("leadplate", (b - a + 4, 24.0, 1.0), ((a + b) / 2, PLATE + 12, z1 - 1), m["zinc"], 0)]
    for x in (a - 1.5, b + 1.5):
        out.append(geo.box("leadplate", (1.0, 24.0, z1 - z0), (x, PLATE + 12, z0), m["zinc"], 0))
    out += commodore.din(m, (DIN[0], PLATE + 1.2, DIN[1]), "y", 6, flange=8.6)
    out += [geo.cylinder("dincase", 8.6, PLATE - 14, PLATE - 1, "y", m["black"], DIN, 16)]
    out.append(
        geo.decal(
            "d_cas",
            22.0,
            22.0 / arts["cassette"][1],
            (DIN[0], PLATE + 0.08, 33.5),
            (-1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["cassette"][0],
        )
    )
    out += pt.screw(m, arts, -141.5, 58.5, PLATE, 3.0, 1.6, n=12)
    out += pt.screw(m, arts, -210.5, 34.0, PLATE, 3.0, 1.6, n=12)
    out += pt.screw(m, arts, 0.0, 250.5, tc.lean(250.5, 281.0) - 0.8, 4.2, 1.8, n=14)
    return out


def path():
    x, z = MAINS
    y = PLATE
    return [(x, y + 6, z), (x, y + 20, z - 2), (x - 1, y + 40, z - 17), (x - 3, y + 56, z - 36), (x - 2, y + 74, 5.0), (x + 12, y + 100, 3.5), (x + 60, y + 112, 3.5), (x + 150, y + 100, 3.5),
           (x + 235, y + 104, 3.5), (x + 290, y + 118, 3.5)]  # fmt: skip


def cord(m):
    """Captive mains lead: bushing, the cord to the desk and behind the machine, moulded plug."""
    x, z = MAINS
    y = PLATE
    way = path()
    ring = [(7.6, y), (7.6, y + 2.0), (6.0, y + 3.0), (5.4, y + 11.0), (4.6, y + 11.4)]
    n = 16
    out = [geo.loft("bushing", [geo.xz(pt.circle(r, n, x, z), q) for r, q in ring], m["cable"], False, True)]
    out.append(geo.tube("cord", way, 3.5, m["cable"], 8, 6))
    return out + plug(m, (way[-1][0], way[-1][1]))


def plug(m, at):
    """Moulded NEMA 5-15 plug on the desk, its blades towards the right."""
    out = [
        pt.grip(
            "plug",
            [(7.4, 7.4, 3.6, -2), (9, 9, 4, 6), (17, 17, 6, 16), (24, 21, 5, 24), (26, 22, 4, 42), (25, 21, 4, 43)],
            m["cable"],
            0,
            11,
        )
    ]
    for s in (-1, 1):
        out.append(geo.box("blade", (1.5, 16.0, 6.4), (s * 6.35, 50.8, 10.6), m["blade"], 0.3, 1))
    out.append(geo.cylinder("blade", 2.4, 42.5, 61.5, "y", m["blade"], (0, 4.8), 10))
    return [geo.move(o, (*at, 0), (0, 0, -78)) for o in out]


def far_cord(mat):
    way = path()
    p = way[-1]
    end = geo.move(geo.box("f", (24, 44, 20), (0, 22, 0.5), mat, 0), (p[0], p[1], 0), (0, 0, -78))
    return [geo.tube("f", way, 3.8, mat, 3, 2), end]
