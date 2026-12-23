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
    top = geo.box("steel", (126, 76, 1.0), (-4.2, 59, z1 - 1.0), s, 0)
    geo.cut(
        top,
        [
            geo.cylinder("t", 6, 290, 310, "z", None, (-24, 62), 20),
            geo.box("t", (8, 16, 20), (-38, 60, 290), None, 0),
        ],
        s,
    )
    out.append(top)
    out += [geo.box("steelloop", (2.4, 1.0, 9), (-10 + q * 13, 52, z1), s, 0) for q in (-1, 1)]  # bent-up loop
    out.append(geo.box("steelloop", (28.4, 1.0, 3), (-10, 52, z1 + 8), s, 0))
    shelf = geo.box("steel", (122, 132, 0.9), (-6.0, 88, 239.0), s, 0)
    geo.cut(shelf, [geo.box("t", (70, 60, 9), (-4, 92, 235), None, 0)], s)
    out.append(shelf)
    out += [geo.box("steel", (1.0, 132, 55.6), (55.2, 88, 239.0), s, 0)]
    out += [geo.box("steelclip", (4, 14, 5), (x0 + 1, y, z1), s, 0.4, 1) for y in (230, 118)]
    k = kit(arts)
    for y in (54, 88):
        k.at(48, y, z1).screw(2.8, 0, 0.9)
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
    """Dark plastic: floor, right wall with the ring of the loudspeaker, frame of the midplane, shelf and roof of the card cage, battery cup."""
    c = m["cage"]
    y0, y1, z0, z1 = 34.0, 362.0, 19.0, 298.0
    wx0, wx1 = 64.3, 66.0
    sy, sz, _r = lay.SPEAKER
    # the upper part of the wall reaches further back than the lower one
    fy = 78.0  # below the drives it starts behind the loudspeaker; the cream moulding stands before it
    outline = [(y0, 238), (fy, 238), (fy, z0), (y1, z0), (y1, 149), (390, 149), (390, z1), (y0, z1)]
    wall = geo.prism("cage", outline, "x", wx0, wx1, c)
    cuts = [
        geo.cylinder("t", 34.4, 55, 75, "x", None, (sy, sz), 40),
        geo.prism("t", [(236, 90), (292, 90), (292, 140), (252, 140), (252, 132), (236, 132)], "x", 55, 75, None),
        geo.box("t", (20, 17, 24), (65, 67.5, 241), None, 0),  # window beside the lower drive
        geo.box("t", (20, 5, 9), (65, 194, 276), None, 0),
        geo.box("t", (20, 5, 9), (65, 194, 152), None, 0),
    ]
    for cut in cuts:
        geo.cut(wall, [cut], c)
    b = lambda size, at, r=0.5: geo.box("cage", size, at, c, r, 1 if r else 0)  # noqa: E731
    rib = lambda ya, yb, za, zb: b((1.3, yb - ya, zb - za), (wx1 + 0.6, (ya + yb) / 2, za), 0)  # noqa: E731
    out = [
        wall,
        rib(140, 168, z0, z1), rib(212, 216, z0, z1), rib(216, 388, 256, 259), rib(fy, 140, 154, 157), rib(82, 140, 247, 250),
        rib(216, 236, 140, 143), rib(292, 362, 140, 143), rib(384, 388, 149, 256),
        b((125, y1 + 28 - y0, 2.4), (1.8, (y0 + y1 + 28) / 2, z0 - 1.0)),
        b((22, 3, 274), (53, 167.0, z0 + 1)),  # frame that holds the midplane
        b((8, 3, 274), (-56, 167.0, z0 + 1)),
        b((104, 3, 14), (-4, 167.0, z0 + 1)),
        b((122, 3, 5), (1.4, 167.0, z1 - 6)),
        b((75, 206, 2.2), (26.8, 286, 149.6)),  # shelf under the expansion cards
        b((2, 206, 9), (63.2, 286, 151.8)),
        b((120.5, 291, 2.1), (4.0, 244.5, z1 - 2.0)),  # roof
        b((46, 204, 3.0), (0.6, 200.6, z1 + 0.1)),  # block under the handle
        b((3, 204, 11), (28, 200.6, z1 + 0.1)),
        b((3, 204, 11), (-24, 200.6, z1 + 0.1)),
    ]  # fmt: skip
    lid = b((36, 116, 14), (-43, 286, z1 + 0.1))  # well of the memory card
    geo.cut(lid, [geo.box("t", (22, 92, 20), (-43, 286, z1 + 5), None, 0)], c)
    out += [lid, b((30, 12, 12), (44, 376, z1 + 0.1)), b((3, 150, 6), (56, 290, z1 + 0.1))]
    for x in (50, 29, 5):  # guides of the cards
        for q in (-1.6, 1.6):
            out.append(b((1.2, 190, 4.0), (x + q, 290, 151.8), 0))
    x, y, z, r, ln = lay.BATTERY  # cup, open to the left side, on its small shelf
    cup = geo.cylinder("cage", r + 5.0, x - ln + 1, x + 3, "x", c, (y, z), 12)
    geo.cut(cup, [geo.cylinder("t", r + 2.6, x - ln - 20, x + 0.8, "x", None, (y, z), 24)], c)
    out += [cup, b((62, 62, 3), (x - 12, 136, z - r - 7.8))]
    # cream moulding beside the CD unit with its tab
    v = m["ivory"]
    cream = geo.prism("cream", [(74, 50), (88, 50), (88, 128), (120, 142), (120, 217), (74, 217)], "x", 29.6, 30.8, v)
    out += [cream, geo.box("cream", (1.4, 46, 3), (29.2, 97, 208), v, 0)]
    out.append(geo.prism("cream", geo.rrect(20, 20, 4, 3, 128, 160), "x", 28.4, 29.6, v))
    # its other side, seen from the right between the front and the loudspeaker
    column = [(56, 30), (76, 30), (76, 158), (60.2, 158), (60.2, 236), (50, 236), (50, 158), (56, 158)]
    out.append(geo.prism("cream", column, "x", 58.4, 60.4, v))
    out += [geo.box("cream", (2, 6, 8), (61.3, 70, z), v, 0.4, 1) for z in (46, 142)]
    boss = geo.box("cream", (2.4, 26, 32), (28.6, 92, 150), v, 0.5, 1)
    geo.cut(boss, [geo.box("t", (9, 17, 23), (26.6, 92, 154.5), None, 0)], v)
    out.append(boss)
    ringo = geo.cylinder("cage", 40.4, 58.4, wx0 + 0.4, "x", c, (sy, sz), 40)
    geo.cut(ringo, [geo.cylinder("t", 37.6, 50, 75, "x", None, (sy, sz), 40)], c)
    out.append(ringo)
    k = kit(arts)
    for yy in (190, 330):  # clips of the top cover
        k.at(60, yy, z1 + 0.1).box(5, 12, 7, "pin", taper=0.6)
    out.append(k.make("bits_cage", m["inside"]))
    return out
