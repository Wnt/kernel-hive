"""Frames and covers of the IBM 3037: frame 15 (power, 60 in) at the left and frame 16 (coolant, 32 in) at the right.

Sizes: GC22-7004-14, page 3037.1. Tubes, rails and the notched ends: figures INST 80 and INST 342 of part 8271600. Eight covers swing as
in the plan. Local places: d from the left end of frame 15, u from the joint, e from the front edge of the frames to the rear.
"""

import geo
from machines.ibm7094_kit import box, mark, swatch
from machines.pcdu_ibm3037_kit import Works

W, D, H = 1225.55, 406.4, 1778.0  # half width, half depth, height
XL, XJ, XR = -W + 57.15, -W + 57.15 + 1524, W - 57.15
FY = 374.65  # half depth of the frames
T = 38.1
Z0, Z1 = 43.0, 1762.0
COVER = 26.0
FOOT = 46.0  # lower edge of the covers
WINDOW = (-94.0, 112.0, 1327.0, 1468.0)  # y0, y1, z0, z1 of the opening in the left end cover
MID = -406.4  # joint between the two covers of frame 15
G = 1.6


def F(d):
    return XL + d


def U(u):
    return XJ + u


def Y(e):
    return -FY + e


def caster(k, x, y):
    k.slab(x - 26, x + 26, y - 26, y + 26, Z0 + 20, Z0 + 26, "steel")
    for s in (-1, 1):
        k.slab(x + s * 15 - 1.6, x + s * 15 + 1.6, y - 17, y + 17, 22, Z0 + 20, "steel")
    k.bar(x, y, 28, 28, x - 12, x + 12, "rubber", "x", 18, 4)
    k.bar(x, y, 28, 7, x - 19, x + 19, "bright", "x", 8)


def pad(k, x, y):
    """Leveling pad: threaded stem with a foot."""
    k.turned(x, y, 0, [(24, 0), (26, 3), (26, 9), (14, 14), (9, 15), (9, Z0 + 30)], "steel", "z", 14)


def cage(k, x0, x1, col="steelframe"):
    """Posts and the upper and lower rectangle of one frame."""
    for x in (x0, x1 - T):
        for y in (-FY, FY - T):
            k.slab(x, x + T, y, y + T, Z0, Z1, col, 1.5)
        k.slab(x, x + T, -FY + T, FY - T, Z1 - T, Z1, col)
    for y in (-FY, FY - T):
        k.slab(x0 + T, x1 - T, y, y + T, Z1 - T, Z1, col)
        k.slab(x0 + T, x1 - T, y, y + T, Z0, Z0 + T, col)


def frame15(k):
    x0, x1 = XL, XJ - 1.2
    cage(k, x0, x1)
    c = "steelframe"
    for d, y in ((842, -FY), (771, FY - T)):
        k.slab(F(d), F(d) + T, y, y + T, Z0 + T, Z1 - T, c, 1.5)
    k.slab(x1 - T, x1, -FY + T, FY - T, Z0, Z0 + T, c)
    # the left end is open at the floor for the cables: only short feet at the corners
    for y0, y1 in ((-FY + T, -FY + 150), (FY - 150, FY - T)):
        k.slab(x0, x0 + T, y0, y1, Z0, Z0 + T, c)
    for y in (-FY + 150 - T, FY - 150):
        k.slab(x0 + T, x0 + 290, y, y + T, Z0, Z0 + T, c)
    k.slab(F(290), F(290) + T, -FY + T, FY - T, Z0, Z0 + T, c)
    for y in (-150, 112):
        k.slab(F(328), F(1300), y, y + T, Z0, Z0 + T, c)
    k.slab(F(1300), F(1300) + T, -FY + T, FY - T, Z0, Z0 + T, c)
    k.slab(F(250), F(250) + T, -FY + T, FY - T, Z1 - T, Z1, c)  # upper cross rail
    k.slab(x0, x0 + 12, -FY + T, FY - T, 535, 573, c)  # lower bar of the open end
    for d, e in ((178, 76), (178, 673), (1429, 178), (1429, 571)):
        caster(k, F(d), Y(e))
    for d, e in ((95, 95), (95, 654), (1470, 95), (1470, 654)):
        pad(k, F(d), Y(e))
    hinges(k, ((x0 + 5, -FY), (x1 - 8, -FY), (x0 + 5, FY), (x1 - 8, FY)))


def frame16(k):
    x0, x1 = XJ + 1.2, XR
    c = "steelframe"
    cage(k, x0, x1)
    for x in (x0, x1 - T):
        k.slab(x, x + T, -FY + T, FY - T, Z0, Z0 + T, c)
    k.slab(x0 + T, x1 - T, FY - T, FY, 555, 593, c)
    for u in (300, 522):  # rails that carry the heat exchanger
        k.slab(U(u), U(u) + T, -FY + T, FY - T, 560, 598, c)
    k.slab(x0 + T, x1 - T, -FY, -FY + T, 560, 598, c)
    # bay of the gauges at the rear right corner
    k.slab(x1 - T, x1, FY - 305, FY - 305 + 26, 1340, Z1 - T, c)
    k.slab(x1 - T, x1, FY - 279, FY - T, 1340, 1366, c)
    k.slab(x1 - 325, x1 - 325 + 26, FY - 30, FY - 4, 1065, Z1 - T, c)
    k.slab(x1 - 299, x1 - T, FY - 30, FY - 4, 1065, 1091, c)
    # floor sheet with its two openings for hoses: four plates round them
    z = Z0 + T
    k.slab(x0 + T, U(660), -FY + T, Y(590), z, z + 2, "zinc")
    k.slab(x0 + T, U(270), Y(590), FY - T, z, z + 2, "zinc")
    k.slab(U(566), U(660), Y(590), FY - T, z, z + 2, "zinc")
    k.slab(U(270), U(566), Y(711), FY - T, z, z + 2, "zinc")
    k.slab(U(660), x1 - T, -FY + T, Y(200), z, z + 2, "zinc")
    k.slab(U(660), x1 - T, Y(600), FY - T, z, z + 2, "zinc")
    for u, e in ((190, 82), (190, 667), (642, 178), (642, 667)):
        caster(k, U(u), Y(e))
    for u, e in ((95, 95), (95, 654), (730, 95), (730, 654)):
        pad(k, U(u), Y(e))
    hinges(k, ((x1 - 8, -FY), (x1 - 8, FY)))


def hinges(k, at):
    for x, y in at:
        s = -1 if y < 0 else 1
        for z in (Z0 + 8, Z1 - 12):
            k.slab(x - 14, x + 14, *sorted((y - s * 1, y + s * 5)), z - 8, z + 8, "steel")


# name: (plan box, axis along the cover, hinge at its low or high end, degrees that open it, material, visitor's name)
COVERS = {
    "door_front_left": ((XL - 22, MID - G / 2, -D, -D + COVER), "x", 0, -90, "blue", "Front cover, left, frame 15"),
    "door_front_middle": ((MID + G / 2, XJ - G / 2, -D, -D + COVER), "x", 1, 90, "blue", "Front cover, right, frame 15"),
    "door_front_right": ((XJ + G / 2, XR + 22, -D, -D + COVER), "x", 1, 90, "blue", "Front cover, frame 16"),
    "door_rear_left": ((XL - 22, MID - G / 2, D - COVER, D), "x", 0, 90, "blue", "Rear cover, frame 15, at the cable end"),
    "door_rear_middle": ((MID + G / 2, XJ - G / 2, D - COVER, D), "x", 1, -90, "blue", "Rear cover, frame 15, at the joint"),
    "door_rear_right": ((XJ + G / 2, XR + 22, D - COVER, D), "x", 1, -90, "blue", "Rear cover, frame 16"),
    "door_end_left": ((-W, -W + COVER, -D, D), "y", 1, -90, "offwhite", "End cover, frame 15"),
    "door_end_right": ((W - COVER, W, -D, D), "y", 0, -90, "offwhite", "End cover, frame 16"),
}  # fmt: skip


def pivot(name):
    (x0, x1, y0, y1), along, high, *_ = COVERS[name]
    if along == "x":
        return (x1 if high else x0, -D if y0 < 0 else D, 0)
    return (-W if x0 < 0 else W, y1 if high else y0, 0)


def cover(m, arts, mat, name):
    """One cover: a pan of painted sheet with turned-in edges, lined with foam, two stiffeners, latch and hinge pins within."""
    (x0, x1, y0, y1), along, high, _, col, _ = COVERS[name]
    ob = box("cover", x0, x1, y0, y1, FOOT, H, m[col], 3.0, 3)
    if name == "door_end_left":
        a, b, c, d = WINDOW
        pts = geo.rrect(b - a, d - c, 7, 3, (a + b) / 2, (c + d) / 2)
        geo.cut(ob, [geo.prism("hole", pts, "x", x0 - 20, x1 + 20, m[col])])
        for p in ob.data.polygons:  # the pierced face keeps one tone
            p.use_smooth = p.area < 60000 and p.use_smooth
    k = Works(arts, mat)
    # frame whose z looks into the machine
    if along == "x":
        s = 1 if y0 < 0 else -1
        k.on(((x0 + x1) / 2, y1 if s > 0 else y0, 0), (-s, 0, 0))
        w, lo = x1 - x0, -s * (1 if high else -1)
    else:
        s = 1 if x0 < 0 else -1
        k.on((x1 if s > 0 else x0, (y0 + y1) / 2, 0), (0, s, 0))
        w, lo = y1 - y0, s * (1 if high else -1)
    h = w / 2
    zs = [(FOOT + 20, H - 40)]
    if name == "door_end_left":
        zs = [(FOOT + 20, WINDOW[2] - 14), (WINDOW[3] + 14, H - 40)]
    for a, b in zs:
        k.slab(-h + 34, h - 34, a, b, 0.0, 0.5, "foam", floor=False)
    for z in (420, 880) if name == "door_end_left" else (420, 880, 1340):
        k.slab(-h + 30, h - 30, z - 16, z + 16, 0.4, 5.0 if along == "x" else 14, "inner", 1.5, floor=False)
    e = lo * (h - 8)
    for z in (FOOT + 10, H - 26):
        k.slab(*sorted((e - lo * 24, e)), z - 9, z + 9, 0, 3.0, "steel", floor=False)
    e = -lo * (h - 16)
    k.slab(e - 9, e + 9, 940, 1010, 0, 4.0, "steel", floor=False)
    k.slab(e - 4, e + 4, 962, 988, 4.0, 5.0, "bright", floor=False)
    return [mark(o, name) for o in (ob, k.out("coverback"))]


def tops(m, arts, mat):
    """Two dark top covers; a perforated field over the fan of frame 15."""
    out = {}
    for n, x0, x1 in (("top15", -W + COVER + 3, XJ - 1), ("top16", XJ + 1, W - COVER - 3)):
        ob = box("top", x0, x1, -D + COVER + 2, D - COVER - 2, Z1 + 1, H - 3, m["charcoal"], 2.0, 2)
        obs = [ob]
        if n == "top15":
            k = Works(arts, mat)
            for i in range(3):
                for j in range(2):
                    k.at(F(1000) + 150 * i, Y(120) + 150 * j, H - 2.2).label("grid", 150, 150)
            obs.append(k.out("topgrid"))
        out[n] = obs
    return out


def far(m, arts):
    """Plain boxes with the joints between the covers and the recess of the window."""
    dark = m["charcoal"]
    ob = [box("f", XL - 20, XR + 20, -D + 6, D - 6, 60, H - 6, dark), box("f", XL, XR, -FY + 20, FY - 20, 8, 60, dark)]
    ob.append(box("f", -W + 6, W - 6, -D + 6, D - 6, Z1, H - 3, dark))
    for n, ((x0, x1, y0, y1), *_, col, _t) in COVERS.items():
        e = box("f", x0 + 1, x1 - 1, y0, y1, FOOT, H, m[col])
        if n == "door_end_left":
            a, b, z0, z1 = WINDOW
            geo.cut(e, [box("h", -W - 9, -W + COVER + 9, a, b, z0, z1, dark)])
        ob.append(e)
    x, y, z = -W + 48, (WINDOW[0] + WINDOW[1]) / 2, (WINDOW[2] + WINDOW[3]) / 2
    ob.append(box("f", x - 6, x, y - 11, y + 11, z, z + 20, m["orange"]))
    for o in ob:
        o.name = "far"
    return swatch(ob, arts, m)
