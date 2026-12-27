"""Frame, doors and covers of the IBM 3830-2: the photograph and the plan of GC22-7064-10, page 3830.3, and the frame of figure LOC 2."""

import geo
from machines.ctl_ibm3830_layout import (
    DECK,
    DOOR,
    DX,
    DZ,
    FRONT_POSTS,
    FX,
    FY,
    GRILLE,
    MID,
    MIDPOST,
    Z0,
    Z1,
    D,
    H,
    Kit,
    T,
    W,
)
from machines.ibm7094_kit import box, mark, swatch
from machines.pcdu_ibm3037_case import caster, pad

GAP = 3.0

# name: (plan box, hinge at its low or high end, degrees that open it, visitor's name)
DOORS = {
    "door_front_left": ((-DX, -GAP, -D, -D + DOOR), 0, -90, "Front door, left"),
    "door_front_right": ((GAP, DX, -D, -D + DOOR), 1, 90, "Front door, right"),
    "door_rear_left": ((GAP, DX, D - DOOR, D), 1, -90, "Rear door, left as seen from the rear"),
    "door_rear_right": ((-DX, -GAP, D - DOOR, D), 0, 90, "Rear door, right as seen from the rear"),
}
END = (W - 25, W, -D, D)


def pivot(name):
    if name == "door_end_right":
        return (W, D, 0)
    (x0, x1, y0, _), high, *_ = DOORS[name]
    return (x1 if high else x0, -D if y0 < 0 else D, 0)


def frame(k):
    c = "steelframe"
    for x in (-FX, FX - T):
        for y in (-FY, FY - T):
            k.slab(x, x + T, y, y + T, Z0, Z1, c, 1.5)
        for z in (Z0, Z1 - T):
            k.slab(x, x + T, -FY + T, FY - T, z, z + T, c)
    for u in FRONT_POSTS[1:3]:
        k.slab(-FX + u, -FX + u + T, -FY, -FY + T, MID, Z1 - T, c, 1.5)
        k.slab(-FX + u, -FX + u + T, -FY + T, FY - T, Z1 - T, Z1, c)  # cross rails of the top
    for y in (-FY, FY - T):
        for z in (Z0, Z1 - T):
            k.slab(-FX + T, FX - T, y, y + T, z, z + T, c)
    k.slab(-FX + T, FX - T, -80, -80 + T, Z1 - T, Z1, c)
    k.slab(-FX + T, FX - T, -FY, -FY + T, MID - T / 2, MID + T / 2, c)
    k.slab(-FX, -FX + T, -FY + T, FY - T, MID - T / 2, MID + T / 2, c)
    k.slab(-FX, -FX + T, -80, -80 + T, Z0 + T, Z1 - T, c, 1.5)
    k.slab(-FX + FRONT_POSTS[1] + T, -FX + FRONT_POSTS[2], -FY, -FY + T, DECK, DECK + T, c)
    k.slab(*MIDPOST, FY - T, FY, Z0 + T, Z1 - T, c, 1.5)
    # floor: sheet round the cable openings of the plan
    z = Z0 + 4
    k.slab(-FX + T, 440, -FY + T, 40, z, z + 2, "zinc")
    k.slab(-FX + T, 190, 40, FY - T, z, z + 2, "zinc")
    k.slab(440, FX - T, -FY + T, -120, z, z + 2, "zinc")
    k.slab(440, FX - T, 300, FY - T, z, z + 2, "zinc")
    k.slab(720, FX - T, -120, 300, z, z + 2, "zinc")
    for sx in (-1, 1):
        for sy in (-1, 1):
            caster(k, sx * (W - 203), sy * (D - 140))
            pad(k, sx * (W - 76), sy * (D - 70))
    # dark base under the doors
    for y0, y1 in ((-D + 12, -D + 16), (D - 16, D - 12)):
        k.slab(-W + 26, W - 26, y0, y1, 6, DZ[0] - 4, "trim")
    for s in (-1, 1):
        for y in (-FY, FY):
            q = 1 if y > 0 else -1
            for zz in (Z0 + 12, Z1 - 14):
                k.slab(*sorted((s * (FX - 6), s * (FX - 30))), *sorted((y, y + q * 6)), zz - 8, zz + 8, "steel")


def door(m, arts, mat, name):
    """One door: painted steel pan with a rounded edge, a louvred opening at its foot, lined with foam."""
    (x0, x1, y0, y1), high, *_ = DOORS[name]
    front = y0 < 0
    ob = box("door", x0, x1, y0, y1, *DZ, m["blue"], 4.0, 3)
    a, b = x0 + 37, x1 - 37
    geo.cut(ob, [box("h", a, b, y0 - 20, y1 + 20, *GRILLE, m["blue"])])
    for p in ob.data.polygons:
        p.use_smooth = p.area < 40000 and p.use_smooth
    k = Kit(arts, mat)
    s = 1 if front else -1
    mid, outer = (x0 + x1) / 2, (y0 if front else y1)
    k.on((mid, outer, 0), (s, 0, 0))
    w = b - a
    k.slab(-w / 2, w / 2, *GRILLE, -14, -12, "trim", floor=False)
    n = 21
    for i in range(n):
        z = GRILLE[0] + (GRILLE[1] - GRILLE[0]) * (i + 0.5) / n
        k.ex([(z - 3.4, -11), (z + 1.0, -2.5), (z + 2.6, -2.5), (z - 1.8, -11)], -w / 2, w / 2, "slat")
    if name == "door_front_right":
        k.slab(DX - 12 - 28 - 107 - mid, DX - 40 - mid, 1329, 1355, 0, 1.6, "trim")
        k.label("badge", 107, 26, DX - 40 - 53.5 - mid, 1342, 1.7)
    inner = y1 if front else y0
    k.on((mid, inner, 0), (-s, 0, 0))
    h = (x1 - x0) / 2
    k.slab(-h + 30, h - 30, GRILLE[1] + 18, DZ[1] - 30, 0, 0.6, "foam", floor=False)
    for z in (560, 940, 1320):
        k.slab(-h + 24, h - 24, z - 14, z + 14, 0.4, 5, "inner", 1.5, floor=False)
    e = (1 if high else -1) * -s * (h - 14)
    for z in (DZ[0] + 28, DZ[1] - 32):
        k.slab(e - 11, e + 11, z - 8, z + 8, 0, 1.6, "steel", floor=False)
    k.slab(-e - 8, -e + 8, 760, 830, 0, 5, "steel", floor=False)
    k.at(0, 0, 0)
    if name in ("door_front_left", "door_rear_left"):  # dark strip behind the seam, as the photograph shows it
        k.slab(*sorted((s * -15, s * 1)), *sorted((inner, inner + s * 6)), DZ[0] + 4, DZ[1] - 6, "trim", floor=False)
    elif name != "door_end_right":
        k.slab(*sorted((s * 2, s * 15)), *sorted((inner + s * 6, inner + s * 7.5)), DZ[0] + 4, DZ[1] - 6, "trim", floor=False)  # fmt: skip
    return [mark(o, name) for o in (ob, k.out("doorback"))]


def end(m, arts, mat):
    """The cover of the right end swings about its rear edge."""
    x0, x1, y0, y1 = END
    ob = box("end", x0, x1, y0, y1, 8, H - 4, m["charcoal"], 4.0, 3)
    k = Kit(arts, mat)
    k.on((x0, 0, 0), (0, -1, 0))
    k.slab(-370, 370, 60, H - 50, 0, 0.5, "foam", floor=False)
    for z in (300, 760, 1220):
        k.slab(-376, 376, z - 14, z + 14, 0.4, 5, "inner", 1.5, floor=False)
    k.slab(352, 368, 720, 790, 0, 6, "steel", floor=False)
    return [mark(o, "door_end_right") for o in (ob, k.out("endback"))]


def fixed(m, arts, mat):
    ob = box("end", -W, -W + 25, -D, D, 8, H - 4, m["charcoal"], 4.0, 3)
    return [ob]


def top(m, arts, mat):
    """Pierced sheet, held by screws into clips: figure LOC 2."""
    ob = box("top", -W + 27, W - 27, -D + 3, D - 3, H - 11, H, m["charcoal"], 2.0, 2)
    k = Kit(arts, mat)
    for i in range(9):
        for j in range(4):
            k.at((i - 4) * 160, (j - 1.5) * 170, H + 0.3).label("perforated", 160, 170)
    k.at(0, 0, 0)
    for x in (-720, -240, 240, 720):
        for y in (-372, 372):
            k.screw(x, y, H, 6)
    return [ob, k.out("topholes")]


def far(m, arts):
    """Boxes with the joint of the doors, the louvred fields and the badge."""
    dark = m["trim"]
    ob = [
        box("f", -W + 27, W - 27, -D + 3, D - 3, Z1, H, m["charcoal"]),
        box("f", -W + 26, W - 26, -D + 16, D - 16, 8, DZ[0] + 20, dark),
        box("f", -FX, FX, -D + 20, D - 20, DZ[0], Z1, dark),
        box("f", -W, -W + 25, -D, D, 8, H - 4, m["charcoal"]),
        box("f", W - 25, W, -D, D, 8, H - 4, m["charcoal"]),
        box("f", DX - 147, DX - 40, -D - 1.5, -D, 1329, 1355, dark),
    ]
    for (x0, x1, y0, y1), *_ in DOORS.values():
        e = box("f", x0, x1, y0, y1, *DZ, m["blue"])
        geo.cut(e, [box("h", x0 + 37, x1 - 37, y0 - 9, y1 + 9, *GRILLE, dark)])
        ob.append(e)
        y = y0 + 10 if y0 < 0 else y1 - 10
        ob += [
            box("f", x0 + 37, x1 - 37, y - 2, y + 2, z, z + 14, m["slatfar"])
            for z in [GRILLE[0] + 6 + 37 * i for i in range(7)]
        ]
    for o in ob:
        o.name = "far"
    return swatch(ob, arts, m)
