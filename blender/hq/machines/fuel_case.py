"""Front of the SGI Fuel's case behind the bezel, the bezel's inside, and the switch and lamp unit.

Everything here follows figures 4-19, 4-45 and 4-46 of the hardware user's guide (007-4480-001), which draw the front in
proportion. Frame of the closed machine: x 0 in the middle, y from the front to the rear, z up from the desk. `at(u, v)`
takes millimetres from the wall's upper left corner, seen from the front."""

import geo
import indy_boards as ib
from machines import fuel_front as front, fuel_holes as holes
from machines.fuel_kit import chain, front as face, skin
from machines.o2_boards import picture

WALL = (61.0, 62.0)
SIZE = (211.0, 476.0)
STEP = 8.5  # how far the lower right field stands out of the wall
FIELD = [(106, 226), (110, 219), (166, 219), (173, 215.5), (207, 215.5), (207, 448), (187, 448), (180, 454), (104, 454), (97.5, 447), (97.5, 373), (106, 360)]  # fmt: skip
BAY = (front.CD[0] - 1.2, front.CD[1] + 1.2, front.CD[2] - 1.2, front.CD[3] + 1.2)


def at(u, v):
    return u - 105.5, 479.0 - v


def raised(u, v):
    """Is the opening in the field that stands out? The figure shows those 9 mm further right and 8 mm lower."""
    return u > 113 and 222 < v < 456 or 104 < u < 114 and 374 < v < 456


def drawing(shift):
    """The wall's openings, ready for the printed sheet: those of the wall, or those of the raised field."""
    a = [(u, v, w, h) for u, v, w, h in holes.SQUARE if raised(u, v) == shift and v > 150]
    b = [(u, v, r) for u, v, r in holes.ROUND if raised(u, v) == shift and not (v < 200 and 40 < u < 110)]
    if shift:
        a, b = [(u - 9, v - 8, w, h) for u, v, w, h in a], [(u - 9, v - 8, r) for u, v, r in b]
    return a, b, [] if shift else holes.ODD


def wall(m, arts):
    y0, y1 = WALL
    f = m["frame"]
    out = [geo.prism("frontwall", [at(2.2, 475), at(209.6, 475), at(209.6, 1.4), at(2.2, 1.4)], "y", y0, y1, f)]
    x0, x1, z0, z1 = BAY
    geo.cut(out[0], [geo.box("s", (x1 - x0, 20, z1 - z0), ((x0 + x1) / 2, 61, z0), None, 0)], f)
    k = ib.loose(arts)

    def sheet(name, u0, u1, v0, v1, y, flip=False):
        w, h = SIZE
        (xa, za), (xb, _) = at(u0, v1), at(u1, v0)
        part = (u0 / w, 1 - v1 / h, u1 / w, 1 - v0 / h)
        if flip:
            picture(k, name, (xb, y, za), (xa - xb, 0, 0), (0, 0, v1 - v0), 0.05, (part[2], part[1], part[0], part[3]))
        else:
            picture(k, name, (xa, y, za), (xb - xa, 0, 0), (0, 0, v1 - v0), 0.05, part)

    ua, ub, va, vb = x0 + 105.5, x1 + 105.5, 479 - z1, 479 - z0
    for flip, y in ((False, y0), (True, y1)):  # round the bay's opening
        for q in ((3, 209, 2, va), (3, ua, va, vb), (ub, 209, va, vb), (3, 209, vb, 474)):
            sheet("wall", *q, y, flip)
    # the field that stands out, its openings, and the slots down its left side
    pts = [at(u, v) for u, v in FIELD]
    out.append(geo.prism("field", pts, "y", y0 - STEP, y0 + 0.2, f, 1.6, 2))
    sheet("field", 100, 206.5, 220, 447, y0 - STEP)
    for i in range(16):
        if i not in (9, 10):
            x, z = at(106, 232 + i * 8.4)
            k.box(0.1, STEP - 2.4, 5.6, "black", x, y0 - STEP / 2, z - 2.8)
    for i in range(8):
        x, z = at(97.5, 380 + i * 8.4)
        k.box(0.1, STEP - 2.4, 5.6, "black", x, y0 - STEP / 2, z - 2.8)
    for i in range(5):
        x, z = at(121 + i * 8.7, 219)
        k.box(5.6, STEP - 2.4, 0.1, "black", x, y0 - STEP / 2, z)
    # covers of the two empty bays, and of the opening of the lower drive cage
    for v0, v1 in ((62.4, 95.4), (97, 137)):
        (xa, za), (xb, zb) = at(17, v1), at(182, v0)
        out.append(geo.prism("bayplate", geo.rrect(xb - xa, zb - za, 1.5, 2, (xa + xb) / 2, (za + zb) / 2), "y", y0 - 1.6, y0 - 0.1, m["pale"]))  # fmt: skip
        for i in range(5):
            x, z = at(43 + i * 27, v1 - 5)
            k.box(4.4, 1.6, 4.6, "silver", x, y0 - 2.2, z)
        for u in (61, 157):
            k.at(*(q for q in (at(u, (v0 + v1) / 2)[0], y0 - 1.65, at(u, (v0 + v1) / 2)[1])), rx=90)
            k.tube([(4.7, 0), (4.7, 0.05), (0, 0.05)], "black", n=20)
        k.at()
    strip = [
        at(u, v) for u, v in ((6, 184), (11, 180), (141, 180), (147, 184), (147, 201), (141, 205), (11, 205), (6, 201))
    ]
    out.append(geo.prism("cagecover", strip, "y", y0 - 2.0, y0 - 0.2, m["pale"], 0.4, 1))
    for i in range(19):
        for j in range(4):
            x, z = at(25 + i * 5.7, 184.2 + j * 5.2)
            k.box(4, 0.1, 3.6, "black", x, y0 - 2.02, z - 1.8)
    for u in (16.7, 136):
        x, z = at(u, 201)
        k.box(6, 0.1, 17, "black", x, y0 - 2.02, z)
    # screws down the right edge and round the wall
    spots = [(202.6, v) for v in (16, 32, 48, 103.6, 119, 134.6, 161.6, 203, 234.6, 278, 325, 378, 430, 457.6)]
    spots += [(5.6, 142.6), (163, 142.8), (20.5, 226), (20.8, 283), (28, 463)]
    for u, v in spots:
        x, z = at(u, v)
        k.at(x, y0 - (STEP if u > 200 and 216 < v < 448 else 0), z, rx=90)
        k.tube([(3.2, 0), (3.2, 0.5), (1.6, 0.7), (1.6, 0.3), (0, 0.3)], "silver", n=12)
    k.at()
    for v in (70, 183):  # white pegs that hold the bezel's hinge side
        x, z = at(203, v)
        k.box(7, 6, 20, "white", x, y0 - 3, z - 10)
    return [*out, k.make("bits", m["print"])]


# windows of the carrier: millimetres from the bezel's edge at the hinge side and from its top
WINDOWS = (
    [(62, 149), (92, 154), (157, 172), (157, 190), (140, 186), (66, 170)],
    [(70, 200), (80, 200), (148, 214), (146, 236), (138, 246), (70, 236)],
    [(70, 264), (120, 270), (134, 276), (112, 308), (104, 312), (70, 306)],
    [(66, 332), (96, 338), (96, 346), (74, 372), (66, 368)],
)
SCREWS = ((45, 157), (45, 283), (45, 424), (150, 208), (120, 300), (84, 390))


def carrier(m, arts):
    """Grey frame that holds the bezel's red mouldings together, seen when the bezel is off."""

    def q(u, v):
        return 105.5 - u, 479.0 - v

    def y(x, z):
        return min(face(x, z) + 19, 41.0)

    g = m["carrier"]
    out = [
        skin(
            "carrier", chain([q(8, 422), q(204, 422), q(204, 8), q(8, 8)], r=4), y, g, back=49.2, r=0.6, wall=2.0, seg=1
        )
    ]
    x0, x1, z0, z1 = front.CD
    tools = [geo.box("s", (x1 - x0 + 20, 90, z1 - z0 + 46), ((x0 + x1) / 2 + 2, 40, z0 - 41), None, 1)]
    tools.append(geo.box("s", (52, 90, 30), (-32, 40, 336), None, 1))
    tools += [geo.prism("s", [q(*p) for p in w], "y", 4, 90, None) for w in WINDOWS]
    # beside the curve the bars leave the back of the bright grille open
    for i in range(6):
        v = 200 + i * 37
        u = 170 - max(0, v - 214) ** 2 / 380
        tools.append(
            geo.prism(
                "s", [q(max(u, 46), v), q(196, v + 6), q(196, v + 34), q(max(u - i * 5, 40), v + 28)], "y", 4, 90, None
            )
        )
    geo.cut(out[0], tools, g)
    k = ib.loose(arts)
    for u, v in SCREWS:
        x, z = q(u, v)
        k.at(x, y(x, z) + 1.9, z, rx=-90)
        k.tube([(6, 0), (6, 4), (4.6, 4.4), (4.6, 1.5)], "carrier", n=18)
        k.tube([(3.4, 1.4), (3.4, 2.4), (1.4, 2.8), (0, 2.8)], "silver", n=12)
    k.at()
    for u, v in ((56, 190), (118, 252), (176, 412)):  # cross-shaped hooks that reach for the case
        x, z = q(u, v)
        y0 = y(x, z) + 1.5
        k.box(16, 48.6 - y0, 2.2, "carrier", x, (y0 + 48.6) / 2, z)
        k.box(2.2, 48.6 - y0, 12, "carrier", x, (y0 + 48.6) / 2, z - 5)
    return [*out, k.make("bits", m["print"])]


def switches(m, arts):
    """Black holder pushed into the front: loudspeaker, three switches, three lamps on a small board."""
    b = m["bay"]
    y1 = WALL[0] - 0.3
    out = []

    def box(u, v, w, h, ya, yb, mat=b, r=0.4):
        x, z = at(u, v)
        ob = geo.box("holder", (w, yb - ya, h), (x + w / 2, (ya + yb) / 2, z - h), mat, r, 1)
        out.append(ob)
        return ob

    box(17, 149, 92, 27, y1 - 1.2, y1, m["pale"])  # its screen plate
    box(26, 150, 3, 24, y1 - 10, y1)
    box(84, 150, 3, 24, y1 - 10, y1)
    box(26, 150, 61, 2.6, y1 - 10, y1)
    box(26, 172, 61, 2.4, y1 - 10, y1)
    k = ib.loose(arts)
    x, z = at(40, 161)
    k.at(x, y1, z, rx=90)
    k.tube([(8, 0), (8, 9), (7, 9.6), (6.4, 9.6), (6.2, 8.6), (0, 8.6)], "black", n=24)
    k.at()
    for u in (56, 66, 76):
        x, z = at(u, 161)
        k.box(7, 8, 13, "header", x, y1 - 4, z - 6)
        k.box(3, 2.4, 3, "black", x, y1 - 9.2, z - 1.5)
    x, z = at(38, 177)
    k.box(30, 9, 1.4, "pcb", x, y1 - 4.6, z)
    for i, c in enumerate(("white", "amber", "white")):
        k.at(x - 8 + i * 8, y1 - 7, z + 1.4)
        k.tube([(1.9, 0), (1.9, 3), (1.2, 4.4), (0, 4.8)], c, n=12)
    k.at()
    for i, c in enumerate(("red", "black", "ywire", "green", "blue")):
        k.wire(
            [
                (x + 10 + i * 1.6, y1 - 2, z + 2),
                (x + 14 + i * 1.6, y1 - 3.4, z + 8),
                (x + 18 + i * 1.6, y1 - 2, z + 14),
            ],
            0.7,
            c,
            5,
        )
    return [*out, k.make("bits", m["print"])]
