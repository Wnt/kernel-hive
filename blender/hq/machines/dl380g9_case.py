"""Sheet metal of the DL380 Gen9: chassis tray, side walls with their vents and rail studs, the fixed front
plate and the access panel with its latch.

How it comes apart: 1. the access panel (`panel_cover`): lift the latch, the panel slides 14 mm to the rear and
then lifts straight up. The front plate, the cages and the rear wall stay. Drives, supplies and riser cages are
functions round their own places in dl380g9_front and dl380g9_rear.
"""

import geo
from machines.dl380g9_kit import B, BACK, F, IO, SEAM, block, disc, hexagon, ink, paint, pic, rect, sheet, turned

HALF, MID, LOW = 222.7, 219.3, 216.0  # half widths: cover, step, side wall
TOP = 86.2
STUDS = (40.0, 275.0, 525.0, 662.0)  # rail studs from the front edge, mm; all at z = 31


def folded(name, s, y0, y1, z0, mat, t=1.0, r=1.5):
    """One long edge of a folded sheet, 1 mm thick, from the flat top down the side to z0. s = side."""
    import math

    def arc(rad):
        return [
            (HALF - r + rad * math.sin(math.radians(a)), TOP - r + rad * math.cos(math.radians(a)))
            for a in (0, 30, 60, 90)
        ]

    pts = [(HALF - r - 1.2, TOP), *arc(r), (HALF, z0), (HALF - t, z0), *arc(r - t)[::-1], (HALF - r - 1.2, TOP - t)]
    return geo.loft(name, [[geo.Vector((s * x, y, z)) for x, z in pts] for y in (y0, y1)], mat)


def tray(m, arts, p, fill):
    """Bottom, sides, front lips."""
    g = m["galv"]
    p.append(
        sheet("floor", [(-LOW, F + 1), (LOW, F + 1), (LOW, IO), (-LOW, IO)], [], 0.0, 1.0, g, "z", rim=True, back=True)
    )
    # the lips the front mouldings sit between
    p.append(block("lipt", -LOW - 2, LOW + 2, F, F + 14, TOP - 1.7, TOP - 0.2, m["steel"], 0.5))
    p.append(block("lipb", -LOW, LOW, F, F + 14, 0, 2.6, m["steel"], 0.7))
    for s in (-1, 1):
        if s > 0:  # the lower rear corner is stepped on the slot side, cut off slantwise on the supply side
            out = [(F + 1, 0), (IO, 0), (IO, 17), (B - 1.4, 17), (B - 1.4, 61), (F + 1, 61)]
        else:
            out = [(F + 1, 0), (B - 13, 0), (B - 1.4, 15), (B - 1.4, 61), (F + 1, 61)]
        big = []
        for i in range(10):
            for j in range(4 if i % 2 else 3):
                z = 9.0 + 5.7 * j - (2.85 if i % 2 else 0)
                big.append(hexagon(F + 573 + 6.1 * i, z, 5.4, 4.9, 6.4 if i % 2 else None, 23.2 if i % 2 else None))
        big = [h for h in big if len(h) > 2]
        p.append(sheet("side", out, big, s * LOW, s * (LOW - 1), g, "x", walls=False))
        small = [hexagon(F + 594 + 6.1 * i, 65.4 + (0 if i % 2 else z), 5.4, 4.9, 63.0, 67.8)
                 for i in range(10) for z in ((0,) if i % 2 else (-2.85, 2.85))]  # fmt: skip
        p.append(sheet("sidem", rect(F + 1, B - 1.4, 60.6, 70.4), small, s * MID, s * (MID - 1), g, "x", walls=False))
        p.append(block("ledge", s * (LOW - 1), s * MID, F + 1, B - 1.4, 60.0, 61.0, g))
        fill.append(block("fill_vent", s * (LOW - 4), s * (LOW - 3), F + 566, F + 634, 3, 24, m["dark"]))
        fill.append(block("fill_vent", s * (MID - 5), s * (MID - 4), F + 588, F + 654, 62, 70, m["dark"]))
        for d in STUDS:
            st = [(4.6, 0), (4.6, 0.9), (3.4, 1.0), (3.4, 2.4), (4.4, 2.5), (4.4, 3.6)]
            o = geo.loft("stud", [[geo.Vector((s * (LOW + q), F + d + u, 31 + v)) for u, v in disc(0, 0, r, 9)] for r, q in st],
                         m["dark"], False, True)  # fmt: skip
            p.append(o)
        for d, z in ((536, 47), (536, 16), (452, 47), (452, 16), (663, 52), (612, 34)):  # clinched studs
            c = (s * (LOW + 0.12), F + d, z)
            p.append(ink(m, arts, "rivet", 5.4, c, (0, s, 0)))
        p.append(ringed(m, s, F + 64, 27))
        for d in (162, 190):
            p.append(ink(m, arts, "dimple", 5.0, (s * (LOW + 0.12), F + d, 55), (0, s, 0)))
        for z, a, b in ((48, 24, 92), (11, 20, 88)):  # pressed ribs either side of the first stud
            p.append(rib(m, s, F + a, F + b, z))
    for w, a, b, a2, b2 in ((8, 24, 64, 67, 80), (55, 20, 60, 67, 80), (90, 22, 62, 69, 82), (148, 24, 64, 71, 84), (202, 26, 66, 74, 94),
                            (300, 30, 70, 78, 98), (350, 32, 72, 80, 99), (428, 30, 101, 0, 0), (45, 183, 255, 114, 129)):  # fmt: skip
        for y0, y1 in ((a, b), (a2, b2)):  # bars pressed into the floor
            if y1:
                r = arts["press"][0]
                p.append(
                    geo.decal(
                        "d_press", y1 - y0, 4.6, (LOW - w, F + (y0 + y1) / 2, -0.1), (0, 1, 0), (1, 0, 0), m["decal"], r
                    )
                )
    for d in (155, 262):  # joints of the floor sheets
        p.append(block("seam", -LOW, LOW, F + d, F + d + 0.6, -0.08, 0.02, m["dark"]))
    x = -LOW - 0.15
    p.append(geo.decal("rating", 105, 44, (x, F + 370, 31), (0, -1, 0), (0, 0, 1), m["print"], arts["rating"][0]))


def ringed(m, s, y, z):
    """Clinched stud in its raised ring, behind the first rail stud."""
    st = ((8.0, 0), (6.8, 0.6), (5.4, 0.1), (2.2, 0.4))
    lp = [[geo.Vector((s * (LOW + q), a, b)) for a, b in disc(y, z, r, 16)] for r, q in st]
    return geo.loft("ringed", lp, m["galv"], False, True)


def rib(m, s, y0, y1, z):
    lp = []
    for i, q in ((0, 0), (1.1, 0.35), (2.0, 0.5)):
        pts = geo.rrect(y1 - y0 - 2 * i, 5.0 - 2 * i, 2.5 - i, 3, (y0 + y1) / 2, z)
        lp.append([geo.Vector((s * (LOW + q), a, b)) for a, b in pts])
    return geo.loft("rib", lp, m["galv"], False, True)


# rivets and clinch marks of the front plate, (x, depth) read off case/kansi-etuviisto and kansi-ylhaalta
DOTS = ((-172, 80), (-110, 78), (-48, 78), (10, 76), (74, 80), (96, 74), (116, 78), (136, 72), (154, 74), (176, 76), (-88, 98), (-76, 98),
        (34, 97), (47, 97), (34, 60), (47, 60), (64, 54), (38, 22), (52, 22), (66, 30), (168, 34), (176, 54), (188, 60), (150, 52))  # fmt: skip
PINS = ((-178, 18), (-46, 24), (-46, 14), (178, 22), (190, 92), (186, 70), (196, 30), (-178, 30), (-190, 60))


def front_plate(m, arts, p):
    """Fixed plate over the drive cages, 108 mm deep."""
    p.append(sheet("ftop", rect(-HALF + 2.7, HALF - 2.7, F, SEAM - 0.6), [], TOP, TOP - 1, m["galv"], "z", back=True))
    for s in (-1, 1):
        p.append(folded("fside", s, F, SEAM - 0.6, 70.0, m["galv"]))
        for d in (36, 58, 79):
            p.append(ink(m, arts, "dimple", 3.4, (s * (HALF + 0.1), F + d, 79), (0, s, 0)))
        p.append(
            block("notch", s * (HALF - 14), s * (HALF - 12.6), SEAM - 3, SEAM + 1, TOP - 0.6, TOP + 0.1, m["dark"])
        )
    p.append(
        block("tongue", -HALF + 6, HALF - 6, SEAM - 6, SEAM + 9, TOP - 3.4, TOP - 2.4, m["galv"])
    )  # the panel tucks over it
    for n, pts, h in (("dimple", DOTS, 5.0), ("rivet", PINS, 7.0)):
        for x, d in pts:
            p.append(ink(m, arts, n, h, (x, F + d, TOP + 0.08), (1, 0, 0), (0, 1, 0)))


LX, L0, L1, LW = 55.0, 531.0, 605.0, 25.0  # latch: middle, front and rear end (from the front edge), width


def cover(m, arts):
    """The access panel, one folded sheet with the rear lip and its four hanging tabs, and the latch."""
    p, g = [], m["galv"]
    r = LW / 2
    slot = [
        (LX - r, F + L1),
        (LX - r, F + L0 + r),
        *[(LX - x, F + L0 + r - z) for x, z in disc(0, 0, r, 20)[9:0:-1]][::-1],
        (LX + r, F + L0 + r),
        (LX + r, F + L1),
    ]
    slot = [(LX + r, F + L1), (LX + r, F + L0 + r)]
    import math

    slot += [(LX + r * math.cos(t), F + L0 + r - r * math.sin(t)) for t in (math.pi * i / 10 for i in range(1, 10))]
    slot += [(LX - r, F + L0 + r), (LX - r, F + L1)]
    p.append(sheet("ctop", rect(-HALF + 2.7, HALF - 2.7, SEAM + 0.6, B - 1.6), [slot], TOP, TOP - 1, g, "z", back=True))
    for s in (-1, 1):
        p.append(folded("cside", s, SEAM + 0.6, B - 1.2, 70.4, g))
    # rear lip and tabs, seen from the rear with the tabs' lower corners rounded
    w = HALF - 0.2
    tabs = ((-w, -211.6, 70.6), (-70.0, -61.2, 74.3), (61.0, 79.6, 74.0), (212.8, w, 70.6))
    out = [(-w, TOP - 0.6)]
    for a, b, z in tabs:
        k = 1.8
        out += [(a, 83.0)] if a > -w else []
        out += [(a, z + k), (a + k * 0.3, z + k * 0.3), (a + k, z), (b - k, z), (b - k * 0.3, z + k * 0.3), (b, z + k)]
        out += [(b, 83.0)] if b < w else []
    out += [(w, TOP - 0.6), (w - 0.6, TOP), (-w + 0.6, TOP)]
    p.append(sheet("lip", out, [], B, B - 1.2, g, "y", back=True))
    p.append(block("lipr", -w, w, B - 3.2, B - 1.2, 83.2, TOP - 1, g))
    for a, b, z in tabs:
        x = (a + b) / 2
        p.append(sheet("clinch", hexagon(x, z + (6.2 if b - a < 12 else 5.6), 5.0, 4.6), [], B + 0.25, B - 0.2, g))
    # latch: tub, lever with its finger curve, lock, signs
    k = m["black"]
    z = TOP - 0.4
    p.append(sheet("tub", slot, [], TOP - 13, TOP - 14, m["dark"], "z", rim=False))
    p.append(sheet("tubw", [(LX - r - 1, F + L0 - 1), (LX + r + 1, F + L0 - 1), (LX + r + 1, F + L1 + 1), (LX - r - 1, F + L1 + 1)],
                   [slot], TOP - 1.0, TOP - 13, m["dark"], "z", rim=False))  # fmt: skip
    yb, yf = F + L1 - 0.7, F + L0 + 15.5
    hw = r - 0.7
    cove = [(LX + hw - 2 * hw * i / 8, yf - 4.5 + 4.5 * (1 - (1 - 2 * i / 8) ** 2)) for i in range(9)]
    lev = geo.prism("lever", [(LX - hw, yb - 8.6), *cove[::-1], (LX + hw, yb - 8.6)], "z", TOP - 7, z, k)
    geo.bevel(lev, 0.5, 2, 40)
    p.append(lev)
    p.append(block("heel", LX - hw, LX + hw, yb - 8.0, yb, TOP - 7, z - 0.6, k, 0.6, 2))
    p.append(
        paint(
            block("grab", LX - 9.5, LX + 9.5, F + L0 + 5, F + L0 + 13.5, TOP - 10, TOP - 4.5, None, 1.8, 2),
            m,
            arts,
            "grey",
        )
    )
    p.append(ink(m, arts, "latch", 39, (LX, F + L0 + 39.5, z + 0.12), BACK, (0, -1, 0)))
    p.append(turnedz(m, LX - 1.5, F + L0 + 33, z, 3.6))
    p.append(
        geo.decal("d_torx", 4.2, 4.2, (LX - 1.5, F + L0 + 33, z + 0.75), BACK, (0, -1, 0), m["decal"], arts["torx"][0])
    )
    for sx in (-1, 1):
        for d in (L0 + 5, L1 + 3):
            p.append(ink(m, arts, "dimple", 6.6, (LX + sx * 16.6, F + d, TOP + 0.08), (1, 0, 0), (0, 1, 0)))
    p.append(geo.decal("weight", 62, 22, (57, B - 23, TOP + 0.12), BACK, (0, -1, 0), m["print"], arts["weight"][0]))
    p.append(geo.decal("hot", 45, 20, (-189, B - 34, TOP + 0.12), BACK, (0, -1, 0), m["print"], arts["hot"][0]))
    return p


def turnedz(m, x, y, z, r):
    return geo.loft(
        "lock",
        [geo.xy(disc(x, y, q, 14), z + h) for q, h in ((r, 0), (r, 0.4), (r - 0.4, 0.7))],
        m["steel"],
        False,
        True,
    )


__all__ = ["cover", "front_plate", "pic", "tray", "turned"]
