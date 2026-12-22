"""VT100 terminal that opens: chassis, picture tube, monitor board, power supply, card frame and its boards.

Outside parts are the closed model's own objects (`openable.closed`).  Machine frame of vt100_case.py; `open_kit` moves
everything to the terminal's place on the desk at the end.  Order of removal: VT100 Mini Maintenance Hardware Guide ch. 5;
part names and screws: Illustrated Parts Breakdown figs 1-6.  Sizes and their sources: vt100.sources.md, "Inside".
"""

import math

import bits
import geo
import pipeline as pl
from inside import plated, smooth
from machines import vt100_boards as vb
from machines import vt100_layout as lay
from machines.vt100_case import BACK, CV, CX, FRONT, SEAM, SLOPE, TOP, lean, materials
from machines.vt100_inside_art import SHELF_MM
from parts import mark

STEPS = (
    "Loosen the four captive screws and pull off the access cover",
    "Slide out the terminal controller board",
    "Lift the advanced video board off its posts",
    "Release the four pop fasteners",
    "Lift off the top cover",
    "Unplug the tube and take out the monitor board",
    "Take off the flyback transformer",
    "Pull the plungers and lift the chassis out of the base",
    "Pull out the power supply",
    "Unhook the card frame",
    "Undo four screws and draw the picture tube forward",
)
X0, X1, Y0, Y1 = lay.CX0, lay.CX1, lay.CY0, lay.CY1
ZB, ZS = lay.CZ0, lay.SHELF
T = 1.2
PLUNGERS = ((-184, 65, 88.4 + T), (68, 65, 88.4 + T), (-90, Y1 + 7, 104 + T), (84, Y1 + 7, 104 + T))
HARNESS = ("#d8bc34", "#2f7a4a", "#8a8c8e", "#e2e0d6", "#6f7478", "#d87838", "#34363a", "#4a5ea0", "#b03a34", "#d8bc34", *["#1d1d1f"] * 6,
           "#b23c4c", "#b23c4c")  # fmt: skip


def metals(a):
    return {
        **materials(a),
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/vt100_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/vt100_inside.png"),
        "zinc": pl.material("zinc", "#ffffff", 0.33, 0.72, tex=f"{a}/vt100_chrome.png"),
        "perf": pl.material("perf", "#ffffff", 0.36, 0.5, tex=f"{a}/vt100_perf.png", blend=True),
        "coat": pl.material("coat", "#1d1f21", 0.42),
        "bulb": pl.material("bulb", "#565b5e", 0.2, 0.55),
        "rimglass": pl.material("rimglass", "#0a0b0c", 0.12),
        "plate": pl.material("plate", "#8c9189", 0.46, 0.55),
    }


def roof(y):
    """Upper edge of the side plates: runs 5 mm under the cover."""
    return TOP - 5.6 - (y - FRONT) * math.tan(math.radians(SLOPE))


# --- chassis ---------------------------------------------------------------------------


def side(m, name, x):
    z = roof
    pts = [(Y0, ZB), (Y1, ZB), (Y1, z(Y1) - 7), (318, z(318) - 7), (318, z(318)), (236, z(236)), (236, z(236) - 10), (189, z(189) - 10),
           (189, z(189)), (96, z(96)), (96, 326), (Y0, 326)]  # fmt: skip
    return geo.prism(name, pts, "x", x, x + T, m["zinc"])


def chassis(m, uv, rects):
    z = m["zinc"]
    left, right = side(m, "side", X0), side(m, "side", X1 - T)
    # way out for the supply, open to the rear where its mains box stands
    way = [(200.9, 17), (350, 17), (350, 130.5), (337.5, 130.5), (337.5, 158.4), (200.9, 158.4)]
    geo.cut(left, [geo.prism("s", way, "x", X0 - 5, X0 + 5, None)], z)
    geo.cut(
        right,
        [geo.box("s", (9, 13, 78), (X1, 202, 27), None, 0), geo.box("s", (9, 42, 16), (X1, 271, 264), None, 0)],
        z,
    )
    out = [left, right]
    for x, s in ((X0, -1), (X1, 1)):  # folded top edges
        for a, b in ((96, 189), (236, 318)):
            out.append(geo.hull("fold", [(x, a, roof(a) - T), (x + s * 7, a, roof(a) - T), (x + s * 7, b, roof(b) - T), (x, b, roof(b) - T)],
                                [(x, a, roof(a)), (x + s * 7, a, roof(a)), (x + s * 7, b, roof(b)), (x, b, roof(b))], z))  # fmt: skip
    zb = roof(212) - 11
    out.append(geo.box("brace", (X1 - X0 - 2 * T, 30, T), (CX, 212, zb), z, 0))
    out += [geo.box("brace", (X1 - X0 - 2 * T, T, 9), (CX, 212 + s * 14.4, zb), z, 0) for s in (-1, 1)]
    # shelf with its punched field, supply bay under it
    top = geo.box("shelf", (X1 - X0 - 2 * T, Y1 - lay.BAY_Y, T), (CX, (Y1 + lay.BAY_Y) / 2, ZS - T), z, 0)
    mid = (CX, 271.5)
    geo.cut(top, [geo.box("s", (SHELF_MM[0] - 0.6, SHELF_MM[1] - 0.6, 9), (*mid, ZS - 5), None, 0)], z)
    out.append(top)
    out += [geo.decal("perf", *SHELF_MM, (*mid, ZS - 0.1), (-1, 0, 0), (0, -1, 0), m["perf"], (0, 0, 1, 1)),
            geo.decal("perf", *SHELF_MM, (*mid, ZS - 1.1), (1, 0, 0), (0, -1, 0), m["perf"], (0, 0, 1, 1))]  # fmt: skip
    out.append(geo.box("baywall", (X1 - X0 - 2 * T, T, ZS - ZB - T), (CX, lay.BAY_Y + T / 2, ZB), z, 0))
    out.append(geo.box("rearwall", (X1 + 101, T, ZS - ZB - T), ((X1 - 101) / 2, Y1 - T / 2, ZB), z, 0))
    floor = geo.box("floor", (X1 - X0 - 2 * T, Y1 - lay.BAY_Y, 1), (CX, (Y1 + lay.BAY_Y) / 2, ZB - 0.8), z, 0)
    geo.cut(floor, [geo.box("s", (262, 91, 9), (-58.5, 276.5, ZB - 5), None, 0)], z)
    out.append(floor)
    for x, s in ((X0 + T, 1), (X1 - T, -1)):  # lower side strips in front of the bay
        out.append(geo.box("strip", (13, lay.BAY_Y - Y0, 1), (x + s * 6.5, (lay.BAY_Y + Y0) / 2, ZB - 0.8), z, 0))
    # tabs that take the tube's four screws
    for sx in (-1, 1):
        for sv in (-1, 1):
            arc = [
                (106.2 + 38 * math.cos(math.radians(t)), 76.7 + 38 * math.sin(math.radians(t)))
                for t in (8, 22, 36, 50, 64, 78)
            ]
            pts = [(CX + sx * a, CV + sv * b) for a, b in [*arc, (114, 115), (145, 115), (145.2, 82)]]
            tab = geo.prism("tab", pts, "y", 67.4, 68.6, z)
            out.append(lean(tab))
    # brackets with their plungers
    k = bits.Kit(uv, rects)
    for x, y, top_ in PLUNGERS:
        zt = top_ - T
        front = y < 100
        out.append(geo.box("foot", (20, 16 if front else 14, T), (x, y + (2 if front else 0), zt), z, 0))
        if front:
            sx = -1 if x < 0 else 1
            out.append(geo.box("foot", (T, 30, 24), ((X0 if sx < 0 else X1 - T) + T / 2, 74, zt), z, 0))
            out.append(geo.box("foot", (9, 16, T), (x + sx * 13, y + 2, zt), z, 0))
        else:
            out.append(geo.box("foot", (20, T, 38), (x, Y1 + T / 2, zt), z, 0))
    for y0 in (108, 134):  # ribs pressed into the left side
        k.at(X0, y0, 32).tube([(0.5, 0), (3.2, 4), (3.2, 66), (0.5, 70)], "rim", "z", 8)
    for y, zz in ((228, 236), (152, 260), (120, 214), (190, 194), (300, 222)):
        k.at(X1, y, zz, 0, 90).tube([(3.0, 0), (3.0, 1), (1.8, 4.5)], "nylon", "z", 10)
    harness(k)
    laminated(k)
    plated(out, m, 300)
    return [*out, k.make("bits_chassis", m["bits"])]


def plungers(m, uv, rects):
    k = bits.Kit(uv, rects)
    for q in PLUNGERS:
        plunger(k, *q)
    return [k.make("bits_plungers", m["bits"])]


def plunger(k, x, y, z):
    """Black pop fastener: round head on a neck in its grommet."""
    k.at(x, y, z)
    k.tube(
        [(5.6, 0), (5.6, 1.6), (4.0, 2.2), (4.0, 7.4), (8.2, 8.6), (8.6, 10.4), (7.4, 11.8), (3.0, 12.2)],
        "black",
        "z",
        16,
    )


def harness(k):
    """Wires on the outside of the right wall, from the front edge back to the supply's 18-way plug."""
    k.at()
    names = (
        "wyellow",
        "wgreen",
        "wgrey",
        "wwhite",
        "wgrey",
        "worange",
        "wblack",
        "wblue",
        "wred",
        "wyellow",
        *["wblack"] * 6,
        "wred",
        "wred",
    )
    for i, n in enumerate(names):
        z0, z1 = 140 - i * 4.2, 100 - i * 3.9
        x = X1 + 1.6 + (i % 2) * 1.5
        k.wire(
            smooth(
                [
                    (X1 + 2.0, Y0 - 1, z0),
                    (x, 92, z0),
                    (x, 128, (z0 + z1) / 2 + 6),
                    (x, 168, z1),
                    (x, 192, z1),
                    (X1 - 4, 203, z1),
                ],
                3,
            ),
            1.05,
            n,
            5,
        )
    for y, z in ((104, 104), (178, 70)):  # flat clamps
        k.at(X1 + 4.6, y, z - 36).box(1.0, 13, 76, "nylon")
        k.at(X1 + 5.4, y, z - 5).box(2.2, 10, 10, "nylon", taper=0.5)
    k.at()
    for i, n in enumerate(("wbrown", "worange", "wgreen", "wwhite", "wblack", "wgrey")):  # to the monitor board's edge
        y = 262 + i * 3.6
        k.wire(
            smooth(
                [
                    (X1 + 2 + i % 2, 176, 98 - i * 3.9),
                    (X1 + 2.4, 206 + i * 2, 124),
                    (X1 + 2.2, y - 10, 200),
                    (X1 + 2.2, y, 258),
                    (X1 - 2, y, 272),
                ],
                3,
            ),
            1.0,
            n,
            5,
        )
    k.at(X1 - 9, 202.2, 25)  # 18-way plug inside the wall
    k.box(14.5, 11, 82, "black")
    for i in range(18):
        k.at(X1 - 16.3, 202.2, 31 + i * 3.96).box(0.06, 4.6, 2.0, "gold")


def laminated(k):
    """Audio-size transformer on the right wall, above the monitor board."""
    k.at(X1 - T, 214, 286, 0, -90)
    k.box(46, 52, 1.4, "zinc")
    k.box(30, 34, 24, "capgrey", z=1.4, taper=0.3)
    k.box(20, 46, 21, "winding", z=3, taper=2.5)
    for s in (-1, 1):
        k.tube([(2.6, 1.4), (2.6, 4), (1.4, 4.2)], "solder", "z", 6)
        k.at(X1 - T, 214 + s * 22, 302, 0, -90).tube([(3.2, 1.4), (3.2, 4), (1.6, 4.2)], "solder", "z", 6)


# --- power supply ----------------------------------------------------------------------


def supply(m, uv, rects, br):
    s = m["plate"]
    x0 = X0 - 1.5
    plate = geo.box("endplate", (1.3, 143, 143), (x0 + 0.65, 269.0, 16.5), s, 0)
    geo.cut(
        plate, [geo.box("s", (9, 14, 9), (x0, 338, 10.5), None, 0), geo.box("s", (9, 9, 9), (x0, 338, 153), None, 0)], s
    )
    out = [plate]
    for zz in (18.6, 156.2):  # gussets with long holes
        tri = [(x0 + 1.4, 205.4), (x0 + 118, 205.4), (x0 + 118, 216), (x0 + 60, 262), (x0 + 1.4, 296)]
        out.append(geo.prism("gusset", tri, "z", zz, zz + 1.2, s))
    # mains box behind the outside panel
    y1 = 348.7
    box = geo.box("mainsbox", (91, 46, 104), (-150.5, y1 - 23, 24), m["rubber"], 0)
    geo.cut(box, [geo.box("s", (88.4, 60, 101.4), (-150.5, y1 - 31.6, 25.3), None, 0)], m["rubber"])
    geo.cut(box, [geo.box("s", (30, 12, 24), (-167.3, y1, 30.4), None, 0)], m["rubber"])
    out.append(box)
    k = bits.Kit(uv, rects)
    k.at(-167.3, y1 - 41, 27).box(52, 54, 44, "crystal", floor=True, taper=0.6)  # line filter
    k.at(-125.3, 0, SEAM).tube([(7.4, 326), (7.4, y1 - 1)], "black", "y", 14)
    k.tube([(5, 306), (6, 308), (6, 326)], "plug", "y", 14)
    k.at(-170, 0, SEAM - 7).box(15, 26, 14, "black", y=y1 - 14, floor=True)
    for i in range(3):
        k.at(-170, y1 - 32, SEAM - 6 + i * 5).box(8, 10, 1, "brass", floor=True)
    k.at(-126.4, y1 - 9, 33).box(12, 14, 14, "black", floor=True)
    for i, c in enumerate(("wblack", "wwhite", "wred", "wbrown", "wblue", "wblack")):  # leads to the board
        a = (-170 + i * 9, y1 - 34 - i % 2 * 6, 112 - i * 9)
        k.at().wire(
            smooth(
                [
                    a,
                    (-150 + i * 3, 292, 100 - i * 3),
                    (-128 + i * 3, 262, 84 - i * 2),
                    (-116 + i * 2, 226, 60 + i * 3),
                    (-116 + i * 2, 206, 60 + i * 3),
                ],
                5,
            ),
            1.3,
            c,
            5,
        )
    for zz in (18.6, 156.2):  # rows of long holes in the gussets
        for r_, n in enumerate((8, 6, 4)):
            for i in range(n):
                for q in (1.23, -0.05):
                    k.at(x0 + 16 + i * 9.4, 222 + r_ * 17, zz + q).box(4.2, 12, 0.03, "black", floor=True)
    # outside of the end plate: three plungers, labels, screws
    for y, zz in ((287, 147), (205.6, 117), (205.6, 46)):
        k.at(x0, y, zz, 0, -90).tube(
            [(5.6, 0), (5.6, 1), (4, 1.4), (4, 3.4), (8.2, 4), (8.4, 5.2), (7, 6), (3, 6.2)], "black", "z", 16
        )
    for name, w, h, y, zz in (("danger", 74, 40, 248, 94), ("partlabel", 74, 21, 256, 34)):
        a, b = y - w / 2, y + w / 2
        k.at().quad(
            [
                (x0 - 0.1, b, zz - h / 2),
                (x0 - 0.1, a, zz - h / 2),
                (x0 - 0.1, a, zz + h / 2),
                (x0 - 0.1, b, zz + h / 2),
            ],
            name,
        )
    for y, zz in ((292, 128), (244, 128), (268, 26), (212, 26), (303, 26)):
        k.at(x0, y, zz, 0, -90).screw(2.6, 0, 1.4)
    for x in (-190, -112):
        for zz in (22, 154.6):
            k.at(x, 201.4, zz, 0, 0, 90).tube([(3.2, 0), (3.2, 1.8), (1.6, 2.2)], "solder", "z", 8)
    return [*out, k.make("bits_supplybox", m["bits"]), *vb.supply(m, br, uv, rects)]


# --- card frame ------------------------------------------------------------------------


def card_frame(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.FRAME
    g = m["zinc"]
    out = []

    def loop(x, r=13):
        c = [
            (y0 + r, z0),
            (y1 - r, z0),
            (y1, z0 + r),
            (y1, z1 - r),
            (y1 - r, z1),
            (y0 + r, z1),
            (y0, z1 - r),
            (y0, z0 + r),
        ]
        pts = []
        for i, p in enumerate(c):  # straight runs stay straight, corners bend
            q = c[(i + 1) % 8]
            pts += [p, ((p[0] * 2 + q[0]) / 3, (p[1] * 2 + q[1]) / 3)] if i % 2 == 0 else [p]
            if i % 2 == 0:
                pts.append(((p[0] + 2 * q[0]) / 3, (p[1] + 2 * q[1]) / 3))
            else:
                m0 = (y0 if p[0] < 200 and q[0] < 200 else y1, z0 if p[1] < 100 and q[1] < 100 else z1)
                pts.append(((p[0] + q[0]) / 2 * 0.58 + m0[0] * 0.42, (p[1] + q[1]) / 2 * 0.58 + m0[1] * 0.42))
        pts.append(c[0])
        return geo.tube("rod", [(x, a, b) for a, b in pts], 2.9, g, 8, 3)

    out += [loop(x0), loop(x1)]

    def rail(y, z, wide, up, slots=True):
        ob = geo.box("rail", (x1 - x0 + 6, wide, T), ((x0 + x1) / 2, y, z), g, 0)
        lip = geo.box("rail", (x1 - x0 - 6, T, 7), ((x0 + x1) / 2, y + wide / 2, z if up else z - 7 + T), g, 0)
        k = bits.Kit(uv, rects)
        if slots:
            for i in range(7):
                for q in (T + 0.06, -0.06):
                    k.at(x0 + 17 + i * 13.6, y - 1, z + (q if q > 0 else q)).box(6.4, 3.4, 0.03, "black", floor=True)
            return [ob, lip, k.make("bits_rail", m["bits"])]
        return [ob, lip]

    top = z1 + 2.9
    for y, w in ((106, 13), (206, 16), (304, 13)):
        out += rail(y, top, w, True)
    out += rail(328, top, 20, False)
    for y in (92, 176, 262, 322):
        out += rail(y, z0 - 4.1, 14, True)
    # front stop
    stop = geo.prism("stop", [(97, 27), (205, 27), (205, 301), (97, 301)], "y", 78.2, 79.2, g)
    cuts, round_ = (
        [geo.box("s", (92, 9, 25), (150, 78, 216), None, 0), geo.box("s", (62, 9, 122), (167, 78, 43), None, 0)],
        [],
    )
    for i in range(7):
        c = 108 + i * 14
        cuts.append(geo.prism("s", geo.rrect(5.4, 13, 2.6, 3, c, 203), "y", 70, 90, None))
        round_.append(geo.cylinder("s", 4.6, 70, 90, "y", None, (c, 203), 12))
    geo.cut(stop, cuts, g)
    geo.cut(stop, round_, g)
    out += [
        stop,
        geo.box("stop", (108, 24, T), (151, 73, top), g, 0),
        geo.box("stop", (108, T, 14), (151, 61.6, top - 13), g, 0),
    ]
    for z in (49, 159):  # bars that hold the connector
        out.append(geo.box("bar", (62, T, 8), (167, 77, z - 4), g, 0))
    for x in (97, 205):
        out.append(geo.box("clip", (T, 14, 22), (x, 72, z0 + 2), g, 0))
    plated(out, m, 300)
    k = bits.Kit(uv, rects)
    for x in (116, 188):
        k.at(x, 71, top + T).tube([(5.4, 0), (5.4, 0.8), (3.8, 1), (3.8, 4.2), (3.2, 4.6)], "solder", "z", 6)
        k.box(7, 1, 0.05, "black", z=4.62)
    for s in (-1, 1):  # nylon guides under and over the board
        for z in (z0 - 2.6, z1 - 4.6):
            k.at(lay.FACE_X - 0.8 + s * 3.4, 206, z).box(3.6, 236, 8.4, "nylon", floor=True)
    for y in (150, 288):  # two pop fasteners into the chassis wall
        k.at(X1 + 1, y, 290, 0, 90)
        k.tube(
            [(5.6, 0.6), (5.6, 2.2), (4, 2.8), (4, 6.4), (8.2, 7.6), (8.6, 9.4), (7.4, 10.8), (3, 11.2)],
            "black",
            "z",
            14,
        )
        k.at(X1 + 2.6, y, 282).box(1.2, 16, 22, "rim", floor=True)
    return [*out, k.make("bits_frame", m["bits"])]


# --- covers from the inside ------------------------------------------------------------


def base_inside(m, arts):
    """Posts and ribs of the lower cover (IPB fig. 6)."""
    c = m["case"]
    out = [mark(m, arts, "mesh", 116, (148, 211.5, 14.7), (0, 1, 0), (-1, 0, 0))]
    for x in (-184, 68):  # front posts, run into the front wall
        out.append(geo.box("post", (22, 20, 47), (x, 65, 40), c, 0.8, 1))
        out.append(geo.box("post", (20, 9, 26), (x, 70.5, 15), c, 0))
    for x in (-90, 84):
        out.append(geo.box("post", (20, 13, 88), (x, 346.6, 14), c, 0.8, 1))
    for x in (51.4, -66):  # guides of the rear pop fasteners
        for s in (-1, 1):
            out.append(geo.box("post", (2, 9, 70), (x + s * 10, 346, 34), c, 0.4, 1))
    for s in (-1, 1):
        for y in (120, 190, 262):
            out.append(geo.box("rib", (4.4, 2.4, 78), (s * 216.9, y, 22), c, 0.6, 1))
    return out


def top_inside(m):
    """Two channel posts behind the rear wall (seen with the cover upside down in N-parts)."""
    out = []
    for x in (-206, 62):
        y = 360 - BACK * 120 - 4
        out.append(geo.box("channel", (1.8, 9, 150), (x - 5, y - 3, 126), m["case"], 0.4, 1))
        out.append(geo.box("channel", (1.8, 9, 150), (x + 5, y - 3, 126), m["case"], 0.4, 1))
    return out


def shift(obs, by):
    for o in obs:
        geo.move(o, by)
    return obs
