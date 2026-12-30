"""The Macintosh's logic board and analog board as solids.

Both are built lying in the frame of `mac128k_layout` (x right, y down the page, parts up); `logic` and
`analog` then stand them up in the case's own frame (apple.py: front at y = 0, x right, z up).
"""

import math

import apple
import geo
from machines.mac128k import rear as mac_rear
from machines.indy.boards import loose, paint, swatch
from machines.mac128k import board_art as art_, layout as lay  # noqa: F401  (registers the bluecap)
from machines.lisa.boards import Face, outline, smooth, stand
import pipeline as pl

LOGIC_Z = 17.9  # top of the logic board
LOGIC_X = -104.7  # its left edge, seen from the front
FRONT = 44.0  # its front edge, so that the sockets come out at the back
CARD_X = -110.6  # component side of the analog board


def materials(a, m):
    m["print"] = pl.material("print", "#ffffff", 0.5, tex=f"{a}/mac_inside.png", shine=f"{a}/mac_shine.png")
    m["zinc"] = pl.material("zinc", "#bfc5c6", 0.38, 0.5, grain=a, normal=0.07, speck=f"{a}/galv.png")
    m["shield"] = pl.material("shield", "#6e6b66", 0.46, 0.55, grain=a, normal=0.25)
    m["alu"] = pl.material("alu", "#b9b7b0", 0.44, 0.6, grain=a, normal=0.2)
    m["marks"] = pl.material("marks", "#ffffff", 0.42, tex=f"{a}/mac_marks.png", blend=True)
    m["bulb"] = pl.material("bulb", "#17181a", 0.2)
    return m


def bundle(pts, cols, m, arts, r=0.75, gap=1.6, along=(1, 0, 0)):
    """Wires side by side through the same points."""
    out, v = [], geo.Vector(along)
    for i, col in enumerate(cols):
        o = v * (i - (len(cols) - 1) / 2) * gap
        run = [geo.Vector(p) + o * (0.55 if 0 < j < len(pts) - 1 else 1) for j, p in enumerate(pts)]
        out.append(swatch(geo.tube("wire", smooth(run), r, m["print"], 5, 1), arts[col]))
    return out


def on_logic(x, y, z=0.0):
    """Place on the logic board -> the case."""
    return FRONT + x, LOGIC_X + y, LOGIC_Z + z


def logic(m, arts, seen):
    """`seen`: the closed machine's own sockets, already in the case's frame."""
    f = Face(arts, lay.LOGIC, "logic")
    u = Face(arts, lay.LOGIC, "logic_under")
    f.parts(lay.CHIPS)
    f.axial([q for q in lay.AXIAL if q[0] != "cap"])
    for _, x, y, up in (q for q in lay.AXIAL if q[0] == "cap"):
        f.block(x, y, *((2.2, 3.8) if up else (3.8, 2.2)), 2.2, 0, 0.4)
    k = f.k
    for x, y, w, h, tall, _ in lay.BLOCKS:
        f.block(x, y, w, h, tall, 0.2, 0.35)
    for x, y, r in lay.RINGS:  # chokes in white cups, copper in the eye
        k.at(x, -y)
        k.tube(
            [(r - 0.8, 0), (r, 2), (r, 9.4), (r - 1.4, 11.4), (r * 0.52, 11.4, "copper"), (r * 0.4, 5, "chip")],
            "white",
            n=22,
        )
    for i, (x, y) in enumerate(((148, 50.5 - 15 + 1.5), (157, 36.5))):  # two transistors standing
        k.at(x - 4 * i, -y)
        k.box(4.6, 3.6, 5, "chip", z=3)
    x, y, w, h = lay.SOCKET_POWER
    k.at(x, -y)
    k.box(w, h * 0.62, 3.4, "white")
    k.box(w, 1.6, 11, "white", 0, h / 2 - 0.8)
    for i in range(11):
        k.box(1, 1, 12, "silver", (i - 5) * 3.96, -1)
    k.at(x + w / 2 + 2, -y + 4, 2.4)
    k.tube([(1.4, -5), (2, -4), (2, 0, "chip"), (2, 0.3, "green"), (2, 4), (1.4, 5)], "green", "y", 10)
    x, y, w, h = lay.SOCKET_DISK
    k.at(x, -y)
    for s in (-1, 1):
        k.box(1, h, 9, "sigma", s * (w - 1) / 2)
        k.box(w, 1, 9, "sigma", 0, s * (h - 1) / 2)
    for i in range(10):
        for s in (-1, 1):
            k.box(0.7, 0.7, 7.5, "gold", s * 1.27, (i - 4.5) * 2.54)
    # shells of the sockets, each with its row of legs
    for at, wd in ((mac_rear.MODEM, 28), (mac_rear.PRINT, 28), (mac_rear.DISK, 44), (mac_rear.MOUSE, 28)):
        y = at - LOGIC_X
        k.at(216, -y)
        k.box(14, wd - 8, 11.6, "sigma", 0, 0, 0.6)
        k.box(4, wd + 3, 12.4, "sigma", 6, 0, 0.6)
        for i in range(int((wd - 10) / 2.76)):
            k.wire(
                [
                    (-7, (i - (wd - 13) / 5.52) * 2.76, 7),
                    (-9.4, (i - (wd - 13) / 5.52) * 2.76, 6),
                    (-9.4, (i - (wd - 13) / 5.52) * 2.76, 0),
                ],
                0.45,
                "silver",
                4,
            )
    k.at(214, -(mac_rear.AUDIO - LOGIC_X))
    k.box(14, 13, 12, "sigma", 0, 0, 0.4)
    k.at(9, -195)
    k.box(16, 14, 13.4, "grey", 0, 0, 0.3)
    k.box(5, 5, 3, "grey", -3, 0, 13.7)
    k.at()
    board = outline(m, f, u, [(0, 0), (221, 0), (221, 221), (0, 221)])
    # earth strip between the parts and the sockets
    k.at(198.4, -108)
    k.box(0.9, 186, 11, "silver", 0, 0, 0.4)
    k.box(12, 0.9, 9, "silver", 6, -93, 0.4)
    k.at()
    out = [board, f.make(m)]
    # the page's right looks to the rear, its upper edge to the left
    return [*stand(out, (LOGIC_X, FRONT, LOGIC_Z), (0, 0, 90)), *seen]


def _upright(k, y, z, h=0.0, **kw):
    x, v = lay.A(y, z)
    return k.at(x, -v, h, **kw)


def analog(m, arts, seen):
    """Power supply, deflection and high voltage on one board; `seen`: the closed machine's switch and inlet."""
    f = Face(arts, lay.ANALOG, "analog")
    u = Face(arts, lay.ANALOG, "analog_under")
    f.axial(lay.RESISTORS)
    k = f.k
    for y, z, d, tall, col, top in lay.CANS:
        r = d / 2
        _upright(k, y, z)
        k.tube(
            [(r * 0.9, 0), (r, 0.8), (r, 2), (r * 0.94, 2.8), (r, 3.6), (r, tall - 1), (r * 0.9, tall, top)], col, n=20
        )
        k.box(1.2, 0.4, tall * 0.8, "white", 0, -r + 0.1, 4)
    for y, z, w, h, tall, col in lay.LUMPS:
        _upright(k, y, z)
        k.box(w, h, tall, col, z=0.4, taper=0.5)
    for y, z, d in lay.DISCS:
        _upright(k, y, z, d / 2 + 1.5, rx=90, ry=0)
        k.tube([(d * 0.3, -1.8), (d * 0.48, -1), (d * 0.5, 0), (d * 0.48, 1), (d * 0.3, 1.8)], "orange", n=16)
    for y, z, d in lay.CHOKES:
        r = d / 2
        _upright(k, y, z, r + 1, ry=90, rz=30)
        k.tube([(r * 0.45, -4), (r * 0.9, -4.6), (r, -3), (r, 3), (r * 0.9, 4.6), (r * 0.45, 4)], "sigma", n=20)
        for i in range(6):
            _upright(k, y, z, r + 1, ry=90, rz=30)
            k.m = k.m @ geo.Matrix.Rotation(i * 0.24 + 2.4, 4, "Z")
            k.box(1.1, 1.6, 10, "copper" if i % 2 else "yellow", r * 0.93, 0, -5)
    for y, z in lay.TRIMMERS:  # shafts look at the visitor, a screwdriver slot in each
        _upright(k, y, z)
        k.box(18, 16, 2, "silver", z=9)
        for a in (-7, 7):
            for b in (-6, 6):
                k.box(1.2, 0.8, 9, "silver", a, b)
        k.tube([(8, 11), (8, 14), (4, 14.6), (4, 27), (3.4, 27.6)], "sigma", n=18)
    # heat sinks: plates on edge with their transistors
    for y, z, w, tall in (
        (161, 89.5, 26, 40),
        (121.5, 161.5, 26, 36),
        (95, 170.5, 24, 44),
        (110.5, 291.5, 36, 48),
        (102.5, 291.5, 36, 46),
    ):
        _upright(k, y, z)
        k.box(1.6, w, tall, "silver", z=1)
        k.box(4, 10, 15, "sigma", -3, 3, 9)
        k.tube([(1.8, 0), (1.8, 0.1)], "silver", n=8)
        k.box(0.8, 5, 5, "silver", 1.2, 3, 26)
    # mains transformer: ferrite frame, taped winding, paper label
    _upright(k, 78, 96.5)
    k.box(46, 12, 38, "ferrite", z=1, taper=0.6)
    k.box(34, 30, 30, "yoke", z=4, taper=2)
    k.box(26, 31, 26, "tape", z=6.4, taper=1.5)
    k.box(18, 14, 0.4, "white", 0, 0, 34)
    # flyback transformer: potted cylinder, ferrite bow, the red lead from its top
    _upright(k, 150, 299.5)
    k.tube([(21, 0), (22, 1), (22, 38), (20, 40), (9, 40.6), (8, 45), (4, 46.6)], "sigma", n=32)
    for z in (0, 30):
        k.box(34, 13, 9, "ferrite", -22, 0, z + 4, taper=0.6)
    k.box(11, 13, 36, "ferrite", -36, 0, 4, taper=0.6)
    r = arts["flyback_label"]
    n = 6
    for i in range(n):
        a0, a1 = (-2.35 + 1.15 * t / n for t in (i, i + 1))
        c = [(22.15 * math.cos(q), 22.15 * math.sin(q), h) for q, h in ((a0, 26), (a1, 26), (a1, 35), (a0, 35))]
        u0, u1 = (r[0] + (r[2] - r[0]) * t / n for t in (i, i + 1))
        k.quad(c, (u0, r[1], u1, r[3]))
    # width coil and linearity coil
    _upright(k, 133, 321)
    k.tube(
        [(11, 0), (11, 4), (6, 4.6, "winding"), (7, 6, "yoke"), (7, 20, "sigma"), (7.6, 20), (7.6, 27), (6, 27.6)],
        "sigma",
        n=20,
    )
    _upright(k, 92.5, 323)
    k.tube([(6, 0), (6.4, 1, "yoke"), (6.4, 16, "white"), (4, 16), (4, 34), (3, 34.4)], "white", n=16)
    # white sockets for the harness
    for y, z, ln, along in ((119.5, 213.5, 44, "y"), (183.5, 233.5, 36, "z")):
        _upright(k, y, z, 0, rz=0 if along == "y" else 90)
        k.box(ln, 5, 3.4, "white")
        k.box(ln, 1.4, 11, "white", 0, 3)
        for i in range(int(ln / 3.96)):
            k.box(1, 1, 11, "silver", (i - (int(ln / 3.96) - 1) / 2) * 3.96)
    # brightness control with its shaft towards the wheel under the front edge
    _upright(k, 37, 65.6, 14)
    k.tube([(8, -4), (8.6, -3), (8.6, 4), (4, 4.6, "sigma"), (3, 5), (3, 10)], "silver", "x", 18)
    k.box(3, 10, 14, "silver", -4, 0, -14)
    # battery box, open to the rear and upright like the back; switch and inlet bodies
    k.at()
    lean = apple.TILT
    for y, z, dy, dz, tall, col, wall in ((*apple.upright(249, 215), 40, 76, 29, "sigma", 1.8),):
        _upright(k, y, z, 0.6, rz=-lean)
        k.box(dy, dz, wall, col)
        k.box(dy, dz, wall, col, z=tall - wall)
        for s in (-1, 1):
            k.box(dy, wall, tall, col, 0, s * (dz - wall) / 2)
        k.box(wall, dz, tall, col, -(dy - wall) / 2)
        k.box(3, dz + 3, 1.6, col, dy / 2 - 2, 0, tall)
        k.tube([(5, tall), (5, tall + 2), (2, tall + 2), (2, tall)], col, n=12)
    _upright(k, *apple.upright(256, 152), 0.6, rz=-lean)
    k.box(26, 31, 26, "cream", taper=0.4)
    k.box(7, 26, 2.4, "white", -4, 0, 26)
    for s in (-1, 1):
        k.tube([(1.6, 28.4), (1.6, 28.6)], "sigma", n=10)
        k.box(3, 3, 0.1, "sigma", -4, s * 7, 28.5)
    _upright(k, *apple.upright(251, 101), 0.6, rz=-lean)
    k.box(20, 31, 31, "sigma", taper=0.8)
    k.at()
    board = outline(m, f, u, lay.ANALOG_EDGE[::-1])
    parts = stand([board, f.make(m)], (CARD_X, *lay.EDGE), (90, 90, 0))
    return [*map(apple.tilt, parts), *seen]


def shield(m, arts):
    """White card on the solder side, a little smaller than the board, on four posts. Outline: see mac128k_layout."""
    case = ((63, 333), (62, 321), (51, 320), (43, 250), (53, 249), (49, 217), (40, 217), (31, 144), (41, 143), (34, 94), (25, 94), (21, 62), (55, 53),
            (87, 48), (88, 54), (113, 53), (113, 45), (168, 41), (169, 46), (193, 43), (193, 35), (246, 30), (248, 63), (265.5, 62), (265, 135), (247, 135.5),
            (247, 187), (264.5, 187), (263.5, 242), (254, 264), (244, 265), (246, 280), (229, 312))  # fmt: skip
    pts = [apple.upright(*q) for q in case]
    ob = geo.prism("bits", [(-y, z) for y, z in pts], "z", 0, 0.9, m["print"])
    r, (w, h) = arts["shield"], art_.CARD
    paint(
        ob, lambda p: (r[0] + (r[2] - r[0]) * (p.x + art_.REAR) / w, r[1] + (r[3] - r[1]) * (p.y - lay.EDGE[1] + h) / h)
    )
    k = loose(arts)
    for y, z in (apple.upright(*q) for q in ((76, 321), (52, 95), (250, 74), (236, 285))):
        k.at(-y, z, -3)
        k.tube([(1.6, 0), (1.6, 3), (3, 3.9), (2, 5)], "sigma", n=10)
    k.at()
    # seen from outside: page right = front = -y, page up = z, out of the page = -x
    return [apple.tilt(o) for o in stand([ob, k.make("bits", m["print"])], (CARD_X - 5.2, 0, 0), (90, -90, 0))]


def harness(m, arts, plug):
    """Wires of the analog board: to the logic board through a ferrite sleeve, and to the yoke."""
    y, x, z = plug
    k = loose(arts)
    k.at(x, y - 1, z + 4)
    k.box(5.4, 40, 11, "white", taper=0.4)
    k.at(-58, 187, 84, ry=-6)  # beside the two capacitors of the analog board, which reach to x = -72.5
    k.tube([(5, -14), (8, -13.6), (8, 13.6), (5, 14)], "sleeve", n=20)
    k.at()
    out = [k.make("bits", m["print"])]
    k = loose(arts)
    k.at(-97, 119.5, 213.5)
    k.box(9, 43, 5, "white", 0, 0, -1)
    k.at(-97, 183.5, 233.5)
    k.box(9, 5, 36, "white", 0, -1, -18)
    k.at()
    top = [(-94, *apple.leaned(183.5, 224)), (-84, *apple.leaned(184, 194))]
    down = [*top, (-65, 190, 126), (-58, 187, 84), (x - 4, y, 60), (x, y - 1, z + 14)]
    out += bundle(down, ("rwire", "ywire", "orangelead", "nwire", "kwire", "gwire"), m, arts, 0.8, 1.5, (0.2, 1, 0.3))
    yoke = [(-94, 119.5, 216), (-76, 119, 224), (-56, 121, 230), (-34, 123, 231), (-29, 118, 232.5)]
    yoke = bundle(yoke, ("gwire", "ywire", "bwire", "rwire"), m, arts, 0.9, 1.7, (0, 1, 0.4))
    return [*out, *(apple.tilt(o) for o in (k.make("bits", m["print"]), *yoke))]
