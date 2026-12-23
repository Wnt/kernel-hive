"""Frames of the FM TOWNS 2F: the light grey steel frame on the board's side and the dark plastic cage on the other.
Outlines of the steel frame: read off the squared-up photo F2/08. Tower's own frame."""

import math

import geo
from machines import fmtowns_layout as lay
from machines.fmtowns_open_units import kit

SX = (-67.4, -66.4)  # the steel sheet


def steel(m, arts):
    """Side sheet with its openings, the top over the drives, the shelf under them, folded edges and latch springs."""
    s = m["frame"]
    y0, y1, z0, z1 = 21.0, 389.0, 21.6, 299.4
    side = geo.prism("steel", [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", *SX, s)
    window = [
        (355, 283),
        (351, 287),
        (191, 287),
        (191, 242),
        (126, 239),
        (126, 244),
        (82, 244),
        (82, 62),
        (126, 62),
        (126, 49),
        (199, 49),
        (199, 62),
    ]
    window += [
        (217, 62),
        (217, 41),
        (334, 41),
        (334, 48),
        (344, 48),
        (344, 41),
        (347, 41),
        (347, 63),
        (355, 63),
    ]  # board and drive bay in one opening
    slot = [(162, 289), (105, 289), (105, 270), (162, 270)]
    cuts = [geo.prism("t", p, "x", -75, -60, None) for p in (window, slot)]
    cuts += [geo.prism("t", geo.rrect(5, 16, 2.4, 3, 173, 275), "x", -75, -60, None)]
    cuts += [geo.box("t", (15, 20, 38), (-67, 376, z), None, 0) for z in (204, 81)]
    geo.cut(side, cuts, s)
    out = [side]
    dark = [((373, 283), 2.6), ((50, 284), 2.6), ((373, 60), 2.2), ((50, 60), 2.2)]
    for (y, z), r in dark:
        out.append(geo.face("steelhole", [(SX[0] - 0.05, a, b) for a, b in ring(y, z, r)], (-1, 0, 0), m["black"]))
    for y, z in ((373, 274.5), (49, 275)):
        out.append(geo.box("steelslit", (0.1, 25, 2.4), (SX[0] - 0.02, y, z), m["black"], 0))
    x0 = SX[1]
    # folded edges: inwards round the board window, along top, bottom, rear
    out += [
        geo.box("steel", (9, y1 - 172, 1.0), (x0 + 4.4, (y1 + 172) / 2, z1 - 1.0), s, 0),
        geo.box("steel", (7, y1 - y0, 1.0), (x0 + 3.4, (y1 + y0) / 2, z0), s, 0),
        geo.box("steel", (1.0, 1.0, z1 - z0), (x0 + 0.4, y1 - 0.5, z0), s, 0),
        geo.box("steel", (8, 1.0, z1 - z0), (x0 + 3.8, y0 + 0.5, z0), s, 0),
    ]
    top = geo.box("steel", (126, 146, 1.0), (-4.2, 94, z1 - 1.0), s, 0)
    geo.cut(
        top,
        [
            geo.cylinder("t", 6, 290, 310, "z", None, (-24, 62), 20),
            geo.box("t", (8, 16, 20), (-38, 60, 290), None, 0),
            geo.box("t", (26, 8, 20), (16, 150, 290), None, 0),
        ],
        s,
    )
    out.append(top)
    shelf = geo.box("steel", (122, 132, 0.9), (-6.0, 88, 239.0), s, 0)
    geo.cut(shelf, [geo.box("t", (70, 60, 9), (-4, 92, 235), None, 0)], s)
    out.append(shelf)
    out += [geo.box("steel", (1.0, 132, 60), (55.2, 88, 239.0), s, 0)]
    out += [geo.box("steelclip", (4, 14, 5), (x0 + 1, y, z1), s, 0.4, 1) for y in (230, 118)]
    k = kit(arts)
    for z in (223, 100):  # bright springs of the cover's latches
        k.at(x0 + 3.0, 376, z - 14).box(0.8, 11, 28, "pin")
        k.at(x0 + 1.4, 376, z - 4).box(3.6, 9, 8, "pin", taper=0.8)
    for y in range(208, 340, 22):  # spring fingers along the edges of the opening
        k.at(SX[0] - 0.4, y, 288.6).box(1.0, 9, 3.4, "aludark", taper=0.2)
    out.append(k.make("bits_springs", m["inside"]))
    return out


def ring(y, z, r, n=14):
    return [(y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cage(m, arts):
    """Dark plastic: floor, right wall with the ring of the loudspeaker, frame of the midplane, shelf of the card cage, battery cup."""
    c = m["cage"]
    y0, y1, z0, z1 = 34.0, 362.0, 19.0, 298.0
    wx0, wx1 = 63.2, 65.6
    wall = geo.prism("cage", [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", wx0, wx1, c)
    sy, sz, sr = lay.SPEAKER
    del sr
    cuts = [geo.cylinder("t", 34.4, 55, 75, "x", None, (sy, sz), 40)]
    cuts += [geo.prism("t", geo.rrect(130, 44, 4, 2, 274, z), "x", 55, 75, None) for z in (260, 190)]
    cuts += [
        geo.prism("t", geo.rrect(130, 70, 4, 2, 274, 92), "x", 55, 75, None),
        geo.prism("t", geo.rrect(74, 84, 4, 2, 98, 104), "x", 55, 75, None),
    ]
    geo.cut(wall, cuts, c)
    b = lambda size, at, r=0.5: geo.box("cage", size, at, c, r, 1 if r else 0)  # noqa: E731
    out = [
        wall,
        b((124, y1 + 28 - y0, 2.4), (1.4, (y0 + y1 + 28) / 2, z0 - 1.0)),
        b((20, 3, 274), (54, 167.0, z0 + 1)),  # frame that holds the midplane
        b((8, 3, 274), (-56, 167.0, z0 + 1)),
        b((104, 3, 14), (-4, 167.0, z0 + 1)),
        b((122, 3, 5), (1.4, 167.0, z1 - 6)),
        b((40, 188, 2.2), (43, 276, 149.6)),  # shelf under the expansion cards
        b((26, 196, 2.4), (50, 264, z1 - 2.4)),
        b((3, 30, 279), (64.4, 377, z0)),
    ]
    for x in (28, 50):  # guides of the cards
        for q in (-1.6, 1.6):
            out.append(b((1.2, 180, 4.0), (x + q, 276, 151.8), 0))
    x, y, z, r, _ln = lay.BATTERY
    cup = geo.cylinder("cage", r + 2.2, z - 3, z + 9, "z", c, (x, y), 28)
    geo.cut(cup, [geo.cylinder("t", r + 0.5, z - 0.3, z + 20, "z", None, (x, y), 28)], c)
    geo.cut(cup, [geo.box("t", (9, 30, 30), (x, y - 16, z - 0.5), None, 0)], c)
    out += [cup, b((60, 14, 3), (x - 6, 160, z - 3)), b((16, 16, 3), (x, y + 13, z - 3))]
    cream = geo.prism("cream", [(74, 50), (165, 50), (165, 236), (74, 236)], "x", 29.6, 30.8, m["ivory"])
    out += [cream, geo.box("cream", (1.4, 91, 3), (29.2, 119.5, 208), m["ivory"], 0)]
    boss = geo.box("cream", (2.4, 26, 32), (28.6, 98, 150), m["ivory"], 0.5, 1)
    geo.cut(boss, [geo.box("t", (9, 17, 23), (26.6, 98, 154.5), None, 0)], m["ivory"])
    out += [boss, b((34, 3, 3), (47, 164.0, 60))]
    ringo = geo.cylinder("cage", 40.4, 58.4, wx0 + 0.4, "x", c, (sy, sz), 40)
    geo.cut(ringo, [geo.cylinder("t", 37.6, 50, 75, "x", None, (sy, sz), 40)], c)
    out.append(ringo)
    k = kit(arts)
    for yy, zz in ((60, 290), (330, 290), (60, 30), (330, 30)):
        k.at(wx1, yy, zz, 0, 90).screw(3.0, 0, 1.2)
    out.append(k.make("bits_cage", m["inside"]))
    return out
