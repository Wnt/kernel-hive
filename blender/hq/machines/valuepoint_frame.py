"""Front frame, spring clips and rear box inside the IBM PS/ValuePoint 6384 /D.

Read off a photo of an open 433DX/D whose camera was solved from the case's own corners, and off one taken straight from
above; see valuepoint.sources.md, "Inside". Unit frame of valuepoint_case.
"""

import geo

from machines import valuepoint_case as case
from machines.valuepoint_inparts import Kit

F0, F1 = 38.0, 39.0  # the frame's face stands this far behind the front: the drives reach out through it
RAIL = 53.0  # rear edge of the folded top rail
TOP = 143.0
CLIPS = (162.0, 101.0, 39.0, -50.0, -111.0)
REAR_CLIPS, SLITS = (164.0, -43.0, -161.0), (104.0, 44.0, -102.0)
STRAPS = (146.0, 97.0)
BAR = (-85.0, -67.0)  # the riser's rail enters here


def cutter(x0, x1, y0, y1, z0, z1):
    return geo.box("s", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def strip(name, path, x, wide, mat, th=0.5):
    """Bent strip of sheet: path of (y, z), its half width at every point."""
    loops = []
    for i, (y, z) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = geo.Vector((b[0] - a[0], b[1] - a[1])).normalized() * (th / 2)
        w = wide[i]
        loops.append(
            [geo.Vector((x + s * w, y - e * d[1], z + e * d[0])) for s, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        )
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, 0.7)
    return ob


def frame(m, arts):
    z = m["zinc"]
    sheet = geo.prism("frontframe", [(-198, 5), (198, 5), (198, TOP), (-198, TOP)], "y", F0, F1, z)
    (a, b, c, d), (e, f, g, h), (p, q, r, s) = case.UPPER, case.LOWER, case.FDD
    X = case.X  # noqa: N806
    holes = [cutter(X(a) - 2, X(b) + 2, 30, 45, c - 1.5, d + 1.5), cutter(X(e) - 3, X(f) - 0.5, 30, 45, g - 1.5, h + 1.5), cutter(X(p) - 2, X(q) + 2, 30, 45, r - 3, s + 2.5)]  # fmt: skip
    holes.append(cutter(-172, -128, 30, 45, 119, 137))  # opening at the memory's end
    holes += [
        cutter(x - 1.1, x + 1.1, 30, 45, 9, 27)
        for x in [-99 - 4.3 * i for i in range(4)] + [-146 - 4.3 * i for i in range(10)]
    ]
    holes.append(geo.cylinder("s", 6.5, 30, 45, "y", None, (171.4, 14.5), 18))
    geo.cut(sheet, holes, z)
    rail = geo.box("toprail", (396, RAIL - F0, 1.0), (0, (F0 + RAIL) / 2, TOP - 1), z, 0)
    geo.cut(rail, [cutter(*BAR, 47, 60, 130, 150)] + [cutter(x - 3.0, x + 3.0, 40.4, 43.4, 130, 150) for x in CLIPS], z)
    out = [sheet, rail, geo.box("rearlip", (396 - 2, 1.0, 4.0), (0, F1 + 0.5, TOP - 5), z, 0)]
    for k in (-1, 1):  # folded ends
        out.append(geo.box("endfold", (1.0, RAIL - F1, 122), (k * 197.5, (F1 + RAIL) / 2, 20), z, 0))
    # straps across the empty lower bay; the drive fills the upper one
    lo, hi = case.LOWER[2] - 5.5, case.LOWER[3] + 6
    n = 8
    path = [(F0 - 0.3 - 4.2 * (1 - (2 * i / n - 1) ** 2), lo + (hi - lo) * i / n) for i in range(n + 1)]
    for x in STRAPS:
        st = strip("strap", path, x, [6.0] * (n + 1), m["spring"])
        geo.cut(st, [cutter(x - 2.4, x + 2.4, 25, 42, q_, q_ + 3) for q_ in (lo + 9, hi - 12)], m["spring"])
        out.append(st)
    for x in CLIPS:  # springs that press on the cover: hooked into a slot, arched over the rail, a narrow tongue behind
        path = [
            (41.6, 140.8),
            (41.7, 143.4),
            (43.6, 144.9),
            (47.5, 145.4),
            (52, 145.2),
            (55.4, 144.4),
            (58.4, 142.9),
            (59.6, 142.3),
        ]
        out.append(strip("clip", path, x, [2.6, 2.6, 3.8, 3.8, 3.8, 3.2, 2.9, 2.6], m["spring"], 0.45))
    k = Kit(arts)
    for x in (136, 50):  # hexagon screws on the lower bar
        k.at(x, F0, 19, 0, 0, 90).tube([(4.6, 0), (4.6, 0.8), (3.2, 0.9), (3.2, 4.2), (2.4, 4.6)], "black", "z", 6)
    for x in (116, 66):  # contact springs beside them
        k.bar(x - 7, x + 7, F0 - 2.4, F0 - 2.0, 9, 21, "tin")
        k.bar(x - 7, x + 7, F0 - 2.4, F0, 21, 21.5, "tin")
    for x in (187, -179):
        k.at(x, F0, 24, 0, 0, 90).tube([(1.2, 0), (1.2, 11), (0.6, 12)], "steel", "z", 8)
    for x0, x1, h0 in (
        (-143, -114, 29),
        (-150, -121, 46),
        (-127, -117, 37),
        (-161, -151, 37),
        (-142, -130, 62),
        (-177, -165, 62),
    ):
        k.bar(x0, x1, F0 - 3.4, F0, h0, h0 + 4, "cream")  # feet of the card guide, clipped through the sheet
    out.append(k.make("bits_frame", m["bits"]))
    return out


def rearbox(m, arts):
    """Low box over the slot covers with its riveted flange, the plate's folds, clips and punched discs."""
    z = m["zinc"]
    back = case.FACE - 1.0
    out = []
    for x0, x1 in ((-66.5, 45.0), (-165.0, -85.5)):  # the riser's rail lies between
        prof = [
            (396.6, 109),
            (397.4, 109),
            (397.4, 129.6),
            (398.4, 130.6),
            (back - 0.8, 130.6),
            (back - 0.8, 131.4),
            (398.0, 131.4),
            (396.6, 130),
        ]
        out.append(geo.prism("slotbox", prof, "x", x0, x1, z))
    low = geo.box("slotbox", (19, 0.8, 21), (-76, 397, 107.4), z, 0)
    fl = geo.box("slotflange", (210, 0.8, 9), (-60, back - 0.4, 131), z, 0)
    out += [low, fl]
    for x, w in ((49.5, 9), (-169.5, 9)):
        out.append(geo.box("slottab", (w, 0.8, 17), (x, back - 0.4, 108), z, 0))
    lip = geo.box("lip", (392, 8.6, 1.0), (0, back - 4.3, 142.4), z, 0)
    geo.cut(
        lip,
        [cutter(x - 4, x + 4, back - 4.4, back - 2, 130, 150) for x in SLITS]
        + [cutter(x - 3, x + 3, back - 4.4, back - 1.6, 130, 150) for x in REAR_CLIPS],
        z,
    )
    out.append(lip)
    for s in (-1, 1):
        out.append(geo.box("endfold", (1.0, 5.0, 122), (s * 197.5, back - 2.5, 20), z, 0))
    for x in REAR_CLIPS:
        path = [
            (back - 3.0, 139.6),
            (back - 3.0, 143.2),
            (back - 4.6, 144.9),
            (back - 8, 145.4),
            (back - 11.4, 144.9),
            (back - 14.4, 143.2),
            (back - 15.6, 142.2),
        ]
        out.append(strip("clip", path, x, [2.6, 2.6, 3.8, 3.8, 3.4, 3.0, 2.6], m["spring"], 0.45))
    k = Kit(arts)
    for u in (171.5, 249.5, 279.5, 353.5):  # rivets, in the holes of the closed rear
        k.at(202 - u, back - 0.8, 134.5, 0, 0, 90).tube([(2.9, 0), (2.7, 0.7), (1.5, 1.1)], "tin", "z", 14)
    for u in (58, 76):  # knock-outs with a slot, seen from inside
        k.at(202 - u, back, 120.6, 0, 0, 90).tube([(5.2, 0), (5.2, 0.5), (4.6, 0.6)], "steel", "z", 18)
        k.bar(202 - u - 3, 202 - u + 3, back - 0.75, back - 0.6, 119.7, 121.5, "black")
    k.at(-165, 403, 121, 0, -90).tube([(3.4, 0), (3.4, 2.6), (2.6, 3.0)], "steel", "z", 6)
    out.append(k.make("bits_rearbox", m["bits"]))
    return out
