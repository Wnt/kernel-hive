"""Main board of the opened CPC 6128 with everything soldered or plugged to it, for open.py.

SCALED     places and outline: layout.py; the course of the leads: video still sisus-* (see sources.md).
ESTIMATED  heights of the parts and connectors, the ribbon's course under the drive.
"""

import math

import bits
import geo
import pipeline as pl
from machines.cpc import case
from machines.cpc import inart as cpc_inart, ports as cpc_ports
from machines.cpc import layout as lay

X, Y, ZB = lay.X, lay.Y, lay.ZB


# --- main board ----------------------------------------------------------------------


def board(m, uv, rects):
    pts = [(X(x), Y(y)) for x, y in reversed(lay.OUTLINE)]
    ob = geo.prism("bits_board", pts, "z", ZB - 1.6, ZB, m["board"])
    geo.cut(ob, [geo.cylinder("t", d / 2, 5, 15, "z", None, (X(x), Y(y)), 16) for x, y, d in lay.HOLES])
    uvs = pl.layer(ob.data, "art").data
    k = cpc_inart.UNDER
    part = 1 / (1 + k)  # share of the picture that shows the top side
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = lay.px(c.x) / lay.BW, lay.py(c.y) / lay.BH
            if f.normal.z > 0.5:
                uvs[li].uv = (u, 1 - v * part)
            elif f.normal.z < -0.5:
                uvs[li].uv = (u * k, (1 - v) * (1 - part))
            else:
                uvs[li].uv = (0.02, 1 - 0.6 * part)
    b = bits.Kit(uv, rects)
    parts(b)
    sockets(b)
    return [ob, b.make("bits_fixed", m["bits"])]


def parts(k):
    """Everything small that is soldered down."""

    def at(x, y, dz=0.0, rz=0.0, ry=0.0, rx=0.0):
        return k.at(X(x), Y(y), ZB + dz, rz, ry, rx)

    for i, (x, y, d) in enumerate(lay.DISCS):
        at(x, y, 0, 90 if i % 4 else -90).disc(d, 14 + i * 37 % 20, 2.2)
    for i, (x, y, d) in enumerate(lay.FLAT):
        at(x, y, 0, 180 * (i % 2)).disc(d, 46 + i * 7 % 12, 2.4)
    for i, (x, y, d, h) in enumerate(lay.CANS):
        at(x, y, 0, i * 77, 0, (i * 13 % 9) - 4).can(d, h, strip="sleeve")
    for x, y, d, ln, turn in lay.LYING:
        r, h = d / 2, ln / 2
        at(x, y, r + 0.4, turn).tube(
            [(r * 0.85, -h, "captop"), (r, -h + 0.5), (r, h - 2), (r * 0.92, h - 1.6), (r, h - 1.2), (r * 0.8, h)],
            "violet" if d > 6 and d < 7 else "blue",
            "x",
            14,
        )
        k.wire([(h, 1, 0), (h + 2, 1, 0), (h + 2.4, 1, -r - 0.6)], 0.3)
        k.wire([(h, -1, 0), (h + 2, -1, 0), (h + 2.4, -1, -r - 0.6)], 0.3)
    for x, y, w, d, h in lay.FILM:
        at(x, y).box(w, d, h, "film", z=0.6, taper=0.7)
    for i, (kd, x, y, t) in enumerate(lay.AXIAL):
        at(x, y, 0, 90 * t)
        if kd == "k":
            k.axial(4.2, 0.95, 11.4, strip="diode", n=6)
        else:
            k.axial(6.4, 1.2, 11.4, strip="resg" if kd == "g" else f"res{(i * 7 + round(y)) % 4}", n=6)
    for i, (x, y) in enumerate(lay.TO92):
        at(x, y, 0, i * 50).tube([(2.3, 2.0), (2.3, 6.6)], "transistor", "z", 10)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 2.0), (q, 0, -0.2)], 0.25)
    for i, (x, y, ln) in enumerate(lay.SIPS):
        at(x, y).box(ln, 2.6 if i < 2 else 2.2, (6.6, 6.6, 5.2)[i], "chip", z=0.9, taper=0.2)
        for q in range(round(ln / 2.54)):
            at(x + (q - (round(ln / 2.54) - 1) / 2) * 17.78, y).box(0.5, 0.4, 1, "pin")
    at(200, 194).box(22, 16, 14.6, "navy", z=0.3, top="relay", taper=0.2)
    at(1306, 165).box(11.4, 9.6, 8, "chip", z=0.2, taper=0.3)  # 12 V filter
    at(1588, 1010, 0.3).box(8.2, 13.4, 4.2, "tan", top="xtal", taper=0.5)
    k.box(5, 1.4, 1.6, "tan", y=-7.4)
    for s in (-1, 1):
        k.wire([(s * 2.4, 6.6, 2.2), (s * 2.4, 9, 2.2), (s * 2.6, 9.8, -0.4)], 0.35)
    for x, y, rz in ((2037, 768, 4), (2088, 754, -14)):  # two white block capacitors
        at(x, y, 2.4, rz).box(5.4, 4.8, 3.4, "white", taper=0.3)
        for s in (-1, 1):
            k.wire([(s * 1.6, -2.2, 1), (s * 2, -3.4, 0.4), (s * 2.2, -4, -2.5)], 0.3)
    at(2140, 890, 2.6, 24).tube([(1.6, -4), (2.4, -3.2), (2.4, 3.2), (1.6, 4)], "film", "x", 12)
    # connectors: 26-way header, power for the drive, lamp, volume, switch, 12 V, relay contacts
    at(1951, 199).box(38, 8.6, 3, "socket")
    for x, y, n in ((1783, 191, 4), (590, 318, 2), (512, 344, 3), (1392, 262, 2), (1380, 78, 2), (40, 258, 2)):
        at(x, y).box(n * 2.54 + 2.2, 5.6, 3.4, "cream")
        k.box(n * 2.54 + 2.2, 1, 6.4, "cream", y=2.4)
    at(262, 790).box(4.8, 31, 5.4, "socket")  # keyboard tails
    at(252, 790).box(1.8, 30, 7.2, "white", taper=0.2)
    for i, (x, y) in enumerate(lay.SCREWS):
        at(x, y, 0.02).tube([(1.6, 0), (1.6, 0.02)], "black", "z", 10)  # hole; the screw is a part of its own
    x, y, d = lay.HOLES[1]
    k.at(X(x), Y(y), ZB)
    a = k._add(
        [
            (r * math.cos(math.tau * i / 24), r * math.sin(math.tau * i / 24), z)
            for r, z in ((4.2, 0.02), (4.2, 0.8), (d / 2, 0.8), (d / 2, 0.02))
            for i in range(24)
        ]
    )
    for q in range(3):
        for i in range(24):
            j = (i + 1) % 24
            k.poly([a + q * 24 + i, a + q * 24 + j, a + q * 24 + 24 + j, a + q * 24 + 24 + i], "washer")


def sockets(k):
    """Bodies of the connectors behind the faces of the closed model."""
    f = case.FACE
    k.at(-24.8, f - 12.4, ZB).box(18.6, 11, 15.4, "chip", taper=0.4)  # monitor
    k.at(-24.8, f - 20.6, ZB).box(18.8, 6, 8.4, "cream", taper=0.3)
    for s in (-1, 1):
        k.box(3.6, 2, 11, "cream", x=s * 7.4, y=2)
        k.box(1.4, 0.4, 3, "silver", x=s * 3, y=-3.1)
    k.at(-45, f - 13, ZB).box(10.6, 9, 9.8, "chip", taper=0.4)  # 5 V
    x = -case.W / 2 + case.PANEL + 2.6
    k.at(x + 15, 33, ZB).box(7, 20, 13, "cream", taper=0.4)  # tape
    for s in (-1, 1):
        k.box(4, 3, 9, "cream", x=4.6, y=s * 8.2)
        k.box(0.4, 2.4, 6, "silver", x=5.4, y=s * 4, z=2)
    k.at(x + 11, 5.5, ZB).box(10, 25, 10, "chip", taper=0.3)  # joystick
    for i in range(5):
        k.at().wire(
            [
                (x + 15, 5.5 + (i - 2) * 2.77, 17),
                (x + 18.4, 5.5 + (i - 2) * 2.77, 17),
                (x + 19, 5.5 + (i - 2) * 2.77, ZB - 0.2),
            ],
            0.4,
        )
    for i in range(4):
        k.wire(
            [
                (x + 15, 5.5 + (i - 1.5) * 2.77, 14),
                (x + 16.6, 5.5 + (i - 1.5) * 2.77, 14),
                (x + 17, 5.5 + (i - 1.5) * 2.77, ZB - 0.2),
            ],
            0.4,
        )
    k.at(x + 9, -17, ZB - 1).box(12, 8.4, 6.6, "chip", taper=0.3)  # stereo


def chips(m, uv, rects):
    out = {}
    for name, ref, x, y, n, wide, _ in lay.CHIPS:
        k = out.setdefault(name, bits.Kit(uv, rects))
        k.at(X(x), Y(y), ZB, 90).dip(n, 15.24 if wide else 7.62, ref)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


# --- leads ---------------------------------------------------------------------------


def path(pts):
    """(layout x, layout y, height above the board) -> case frame."""
    return [(X(x), Y(y), ZB + z) for x, y, z in pts]


def smooth(pts, turn_by=9.0):
    return cpc_ports.bend(pts, None, None, turn_by)


def controls(m, uv, rects):
    """Bodies of the switch and the volume control, and the leads tied together that run to them."""
    k = bits.Kit(uv, rects)
    f = case.FACE
    k.at(77, f - 11.5, 10.6).box(22, 14, 14.4, "chip", taper=0.4)
    k.box(18, 5, 9, "socket", y=-9, taper=0.3)
    for s in (-1, 1):
        k.box(5, 3, 6, "socket", x=s * 13, y=5)
        k.at(77 + s * 5, f - 23.6, 14).box(1.4, 3, 0.5, "silver")
        k.at(77, f - 11.5, 10.6)
    k.at(111.2, 58, 11.6).box(20, 24, 1.6, "darkgreen", floor=True)
    k.at(111.2, 58, 13.22).label("volume", 20, 24)
    k.at(111.2, f - 8, 13.2).tube([(8, 0), (8, 4.2), (3, 4.2), (3, 9.4)], "chip", "z", 20)
    k.tube([(5.4, 9.05), (5.4, 9.1)], "socket", "z", 20)
    k.box(3.2, 0.7, 0.05, "black", z=9.4)
    for i in range(3):
        k.at(106.6 + i * 4.6, 49, 13.2).tube([(1.2, 0), (0.7, 1)], "solder", "z", 8)
    # screened lead of the volume control, with a tie by the switch leads
    g = smooth(path([(700, 212, 9.5), (850, 135, 10), (1000, 98, 10), (1130, 116, 10), (1235, 180, 10.5), (1310, 262, 10), (1390, 292, 9.5), (1490, 246, 9.5), (1700, 208, 11), (1860, 148, 13), (2060, 132, 16)])
               + [(60, 60, 25), (88, 50, 20), (104, 47, 15.6)])  # fmt: skip
    k.at().wire(g, 1.5, "greywire", 8)
    k.wire(smooth(path([(700, 212, 9.5), (640, 243, 9.5), (560, 296, 9)])), 1.9, "black", 8)
    for i, c in enumerate(("white", "red", "black")):
        k.wire(
            path([(566, 292 + i, 9), (540 - i * 8, 312, 9), (529 - i * 17.8, 336, 7.6), (529 - i * 17.8, 344, 5.6)]),
            0.6,
            c,
            5,
        )
        k.wire([(103, 47 + i, 15.6), (104 + i * 2, 47.6, 15.6), (106.6 + i * 4.6, 49, 14)], 0.55, c, 5)
    # two yellow leads to the power switch
    for i in range(2):
        w = smooth(path([(1383 + i * 18, 262, 6), (1396 + i * 14, 226, 9), (1440 + i * 8, 228 + i * 8, 10), (1490, 248 + i * 8, 9.5), (1600, 270 + i * 9, 9), (1760, 270 + i * 9, 9), (1900, 244 + i * 9, 10.5), (2060, 208 + i * 9, 15), (2170, 196 + i * 9, 13)])
                   + [(72 + i * 9, 61 - i * 2, 14.4)])  # fmt: skip
        k.at().wire(w, 0.85, "yellow", 6)
    for x, y, n in ((512, 344, 3), (1392, 262, 2)):
        k.at(X(x), Y(y), ZB + 3.4).box(n * 2.54 + 1.4, 4.4, 5, "cream", y=-0.6, taper=0.3)
    k.at(X(1494), Y(250), ZB + 7.4).tube([(2.6, 0), (3.2, 1), (3.2, 4.4), (2.6, 5.4)], "cream", "z", 10)
    return [k.make("bits_controls", m["bits"])]


def inlet_wires(k):
    """Inner end of the 12 V lead, from its bushing to the plug on the board."""
    w = [(-62.8, 80, 16), (-62.8, 72, 20)] + path(
        [(1290, 105, 11), (1262, 170, 11), (1290, 232, 10.5), (1350, 246, 10), (1392, 190, 10.5)]
    )
    k.at().wire(smooth(w), 2.2, "greywire", 8)
    for i, c in enumerate(("white", "black")):
        k.wire(
            smooth(
                path(
                    [(1392, 192, 10.5), (1424, 130, 11), (1408, 84, 11), (1371 + i * 18, 72, 9), (1371 + i * 18, 78, 6)]
                )
            ),
            0.7,
            c,
            6,
        )
    k.at(X(1380), Y(78), ZB + 3.4).box(6.4, 4.6, 5, "cream", y=-0.6, taper=0.3)


def strip(k, a, b, th=0.9):
    """Flat ribbon between two edges with the same number of points; `a` is the red edge."""
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    v = (v0 + v1) / 2
    k.at()
    n = [(geo.Vector(q) - geo.Vector(p)) for p, q in zip(a, b, strict=True)]
    ups = []
    for i, w in enumerate(n):
        along = (
            geo.Vector(a[min(i + 1, len(a) - 1)])
            - geo.Vector(a[max(i - 1, 0)])
            + geo.Vector(b[min(i + 1, len(b) - 1)])
            - geo.Vector(b[max(i - 1, 0)])
        )
        ups.append(along.cross(w).normalized() * -th / 2)
    for s in (1, -1):
        p = k._add([geo.Vector(q) + u * s for q, u in zip(a, ups, strict=True)])
        q = k._add([geo.Vector(q) + u * s for q, u in zip(b, ups, strict=True)])
        for i in range(len(a) - 1):
            idx = [p + i, q + i, q + i + 1, p + i + 1]
            tex = [(u0, v), (u1, v), (u1, v), (u0, v)]
            k.poly(idx[::s], tex[::s])


def ribbon(m, uv, rects):
    """The 26-way ribbon and the four power leads from the board to the rear of the drive."""
    k = bits.Kit(uv, rects)
    k.at(X(1951), Y(199), ZB + 3).box(35, 6, 6, "socket", taper=0.2)
    a = [(8.5, 54, 19.5), (12, 57, 22.4), (28, 63, 24.4), (44, 66, 25), (54, 65, 24), (66, 58, 19), (79, 47, 13), (84, 34, 10), (91, 30, 10), (101, 33, 12), (113, 35, 13), (128, 35.5, 11), (142, 35, 6.6), (160, 36.5, 4.4),
         (176, 41, 3.7), (187, 50, 3.7), (193.8, 62, 3.7), (194, 72, 3.7), (194, 79.8, 5.2), (194, 80.4, 9)]  # fmt: skip
    b = [(43, 54, 19.5), (44.5, 54.4, 21.6), (47, 53.6, 21.6), (49, 51, 20.6), (52, 47, 19), (55, 38, 16), (59, 25, 12), (65, 12, 10), (78, 6, 9.4), (95, 5, 11.4), (113, 7, 12.6), (128, 6, 10), (142, 4.5, 6.2), (162, 4, 4.4),
         (190, 7.6, 3.7), (213, 24, 3.7), (226, 46, 3.7), (227, 70, 3.7), (227, 79.8, 5.2), (227, 80.4, 9)]  # fmt: skip
    fa, fb = ([p for p in cpc_ports.bend(q, None, None, 0.01)][::8] for q in (a, b))
    strip(k, fa, fb)
    k.at(210.5, 76.6, 8.6).box(36, 7, 7.4, "socket", taper=0.2, floor=True)
    for i, c in enumerate(("red", "black", "orange", "red")):
        w = smooth(path([(1756 + i * 18, 191, 6), (1762 + i * 18, 200, 9), (1850, 222 + i * 3, 10.5 + i * 0.6), (1990, 206 + i * 4, 13), (2110, 196 + i * 4, 15)])
                   + [(66, 48 + i, 20), (100, 39.4 + i * 0.9, 18), (116, 39.6 + i * 0.9, 18 + i * 0.6), (125.5, 48, 19 + i * 1.5), (130, 60, 21 + i * 1.7), (138, 67.4, 22 + i * 1.7), (153, 67.5, 22 + i * 1.7), (168, 67.5, 23 + i * 1.7), (180, 74 + i * 0.6, 28 + i * 1.2), (196, 77.6 + i, 32), (222, 77.6 + i, 30), (236, 78 + i * 0.6, 24), (234.4 + i * 2.4, 78.4, 16), (234.4 + i * 2.4, 77.4, 12)])  # fmt: skip
        k.at().wire(w, 0.8, c, 5)
    k.at(X(1783), Y(191), ZB + 3.4).box(11.4, 4.4, 5, "cream", y=-0.6, taper=0.3)
    k.at(238, 75, 9.4).box(12, 8, 6.4, "cream", taper=0.2, floor=True)
    k.at(52.4, 57, 13.4).box(
        1.6, 19, 13.4, "black", taper=0.1
    )  # the clip that holds the bundle at the edge of the board
    return [k.make("bits_ribbon", m["bits"])]


def screws(m, uv):
    k = bits.Kit(uv)
    for x, y in lay.SCREWS:
        k.at(X(x), Y(y), ZB + 0.05).screw(2.8, 0, 1.7)
        k.tube([(0.3, -9), (1.4, -7.4), (1.4, 0)], "silver", "z", 8)
    return [k.make("bits_boardscrews", m["bits"])]


EARTH = (61.0, Y(818), ZB + 0.6)  # where the earth wire leaves the board


def earth(m, uv, end):
    """Black wire from the board's right edge over the floor to the screw at the front end of the drive's angle."""
    k = bits.Kit(uv)
    ex, ey, ez = end
    x, y, z = EARTH
    way = [
        (x - 3, y, z - 0.4),
        (x + 2, y + 0.6, z),
        (71, -31, 6.4),
        (80, -24.5, 4.3),
        (92, -20.5, 4.2),
        (105, -26, 4.2),
        (116, -40, 4.2),
        (126, -49.5, 5.4),
        (135, ey - 0.6, 12),
        (ex - 5.4, ey, ez + 0.5),
    ]
    k.at().wire(cpc_ports.bend(way, None, None, 9.0), 0.8, "black", 6)
    k.at(ex - 4.8, ey, ez).box(3, 2.4, 1.1, "tin" if "tin" in uv else "silver", floor=True)
    k.at(ex, ey, ez).tube([(3.4, 0), (3.4, 0.4)], "silver", "z", 16)
    return [k.make("bits_earth", m["bits"])]
