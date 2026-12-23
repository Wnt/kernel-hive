"""The boards inside the M477fdw as solid parts: formatter with its Wi-Fi card, engine controller, fax board, motor driver
board and low-voltage power supply. Places: m477_layout.py; sources and estimates: m477.sources.md, "Inside".

Board frames count millimetres from the lower left corner as one looks at the component side.
"""

import math

import geo
from geo import Vector
from machines import m477_layout as lay
from machines.ibm5160_boards import Kit

LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # component side to the left of the printer: a runs to the front, h up
RIGHT = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # component side to the right: a runs to the rear, h up
FLAT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # component side up: a runs to the front, h to the right

FORMATTER = (-180.6, 200.5, 197.0)  # board face, rear edge, lower edge
ENGINE = (-175.0, 186.0, 38.0)
SUPPLY = (194.0, 190.0, 24.0)
DRIVER = (152.0, -76.0, 92.0)
FAX = (-203.0, 200.5, 301.6)


def ob(k, m, name):
    return k.make("bits_" + name, m["inside"])


def path(pts, n=4):
    """Points along a smooth curve through pts."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        out += [
            0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            for t in (i / n for i in range(n))
        ]
    return [*out, p[-2]]


def flat_cable(k, pts, side, w, rect, n=4):
    """Flat cable through pts, `w` wide along `side`, printed on both faces."""
    way, half = path(pts, n), Vector(side).normalized() * (w / 2)
    u0, v0, u1, v1 = k.rects[rect][0]
    run = [0.0]
    for a, b in zip(way, way[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    vs = [v1 - (v1 - v0) * min(1.0, r / 60.0) for r in run]
    for lift in (0.0, 0.35):
        rows = []
        for i, p in enumerate(way):
            d = (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
            rows.append(
                k._add([p - half + half.cross(d).normalized() * lift, p + half + half.cross(d).normalized() * lift])
            )
        for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
            q, uv = [a, a + 1, b + 1, b], [(u0, vs[i]), (u1, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1])]
            k.poly(q if lift else q[::-1], [(u0 + u1 - u, v) for u, v in uv] if lift else uv[::-1])


def outline(k, name, pts, edge, th=1.6):
    """Board of any outline, printed on both sides; pts in mm from the lower left corner, anticlockwise."""
    w, h, _ = lay.SIZE[name]
    top, low = k._add([(x, y, 0) for x, y in pts]), k._add([(x, y, -th) for x, y in pts])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        k.poly([low + i, low + j, top + j, top + i], edge)

    def uv(r, x, y):
        return (r[0] + (r[2] - r[0]) * x / w, r[1] + (r[3] - r[1]) * y / h)

    r = k.rects[name][0]
    k.poly([top + i for i in range(n)], [uv(r, *p) for p in pts])
    r = k.rects.get(name + "_b", k.rects[name])[0]
    k.poly([low + i for i in reversed(range(n))], [uv(r, w - x, y) for x, y in reversed(pts)])


def plug(k, w, d, h, col, way):
    """Pin header or flat-cable socket: a box with a sunk row of contacts."""
    k.box(w, d, h, col)
    a, b = (w, d) if way == "w" else (d, w)
    if h > 5 and b > 4:  # crimped plugs: open top with the pins inside
        q = (a - 1.6, b * 0.5) if way == "w" else (b * 0.5, a - 1.6)
        k.box(*q, 0.08, "hole" if "hole" in k.uv else "black", z=h)
        for i in range(max(2, int(a / 2.0))):
            t = -a / 2 + 1.4 + i * (a - 2.8) / max(1, int(a / 2.0) - 1)
            k.box(0.7, 0.7, 0.1, "bright", *((t, 0) if way == "w" else (0, t)), z=h + 0.08)
        return
    q = (a * 0.94, 0.9) if way == "w" else (0.9, a * 0.94)
    k.box(*q, 0.08, "black", z=h)


def populate(k, name, skip=()):
    """Chips, plugs, cans, screws of one board from its table."""
    w, h, s = lay.SIZE[name]

    def mid(x0, y0, x1, y1):
        return (x0 + x1) / 2 / s, h - (y0 + y1) / 2 / s

    for i, (x0, y0, x1, y1, up, sides, _) in enumerate(lay.CHIPS[name]):
        k.at(*mid(x0, y0, x1, y1), 0).box((x1 - x0) / s, (y1 - y0) / s, up, "chip", top=f"ic:{name}:{i}", taper=0.12)
        a, b = (x1 - x0) / s, (y1 - y0) / s
        for q in sides if a > 8 else "":  # legs of the large ones as a bright slope
            t = {
                "l": (-a / 2 - 0.5, 0, 1.0, b * 0.94),
                "r": (a / 2 + 0.5, 0, 1.0, b * 0.94),
                "t": (0, b / 2 + 0.5, a * 0.94, 1.0),
                "b": (0, -b / 2 - 0.5, a * 0.94, 1.0),
            }[q]
            n = int(max(t[2:]) / 1.0)
            for j in range(n):
                o = (j - (n - 1) / 2) * max(t[2:]) / n
                k.box(
                    *((1.0, 0.45) if q in "lr" else (0.45, 1.0)),
                    up * 0.45,
                    "pin",
                    t[0] + (0 if q in "lr" else o),
                    t[1] + (o if q in "lr" else 0),
                )
    for i, (x0, y0, x1, y1, up, col, way) in enumerate(lay.PLUGS[name]):
        if i not in skip:
            k.at(*mid(x0, y0, x1, y1), 0)
            plug(k, (x1 - x0) / s, (y1 - y0) / s, up, col, way)
    for x, y, r, up, col in lay.CANS[name]:
        k.at(x / s, h - y / s, 0)
        if col == "plate" and up < 7:
            k.box(2 * r / s, 2 * r / s, 1.0, "black", taper=0.4)
        if col == "coil":  # drum core coil, black all over
            q = r / s
            k.tube([(q * 0.9, 0.3), (q, 0.8), (q, up - 1.2), (q * 0.88, up)], "black", "z", 18)
            continue
        if col == "maroon":
            q = r / s
            k.tube([(q, 0.4), (q, up - 2), (q * 0.97, up - 0.6), (q * 0.9, up, "captop")], "maroon", "z", 36)
        else:
            k.can(2 * r / s, up, col)
        if r > 60 and col == "maroon":  # vent cross on the lid of the big ones
            for t in (45, 135):
                k.at(x / s, h - y / s, 0, t).box(r / s * 1.1, 0.5, 0.06, "capgrey", z=up)
    for x, y, _, kind in lay.HOLES[name]:
        if kind == "screw":
            k.at(x / s, h - y / s, 0).tube(
                [(3.4, 0), (3.4, 0.6), (2.6, 1.0), (2.5, 2.4), (1.9, 2.9)], "bright", "z", 14
            )
            for t in (0, 90):
                k.at(x / s, h - y / s, 0, t).box(2.8, 0.6, 0.05, "black", z=2.9)


def rectangle(name):
    w, h, _ = lay.SIZE[name]
    return [(0, 0), (w, 0), (w, h), (0, h)]


def bunch(k, x, y, z, n, way, cols, pitch=1.6, r=0.55):
    """Wires that leave a plug at board place x, y (height z) and run on through `way` (offsets)."""
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        k.at().wire([(x + o * f, y + b + 0.35 * i * (f < 1), z + c) for (b, c, f) in way], r, cols[i % len(cols)], 4)


# --- left side ---------------------------------------------------------------


def formatter(m, arts):
    """Main computer board: USB, network, memory, clock cell; the Wi-Fi card stands on its front edge."""
    k = Kit(arts["in"], FORMATTER, LEFT)
    w, h, s = lay.SIZE["formatter"]
    outline(k, "formatter", rectangle("formatter"), "darkgreen")
    populate(k, "formatter")
    for x, y, d in (
        (578, 305, 6.0),
        (695, 465, 5.6),
        (592, 580, 5.4),
        (400, 700, 6.2),
    ):  # coils in their square carriers
        k.at(x / s, h - y / s, 0).box(d, d, 1.4, "black", taper=0.3)
        k.tube([(d * 0.46, 1.4), (d * 0.46, 3.6), (d * 0.36, 3.9)], "darkgrey", "z", 14)
    k.at(865 / s, h - 315 / s, 0).tube([(6.3, 0.6), (6.3, 3.4), (5.7, 3.8), (5.6, 3.6)], "bright", "z", 24)
    k.box(3.6, 9.0, 0.25, "alu", 0, 3.4, 3.9)
    k.box(3.6, 0.3, 3.9, "alu", 0, 7.8, 0)
    k.at(600 / s, h - 1028 / s, 0).box(8.6, 5.0, 3.4, "bright", taper=0.5)  # crystal
    k.tube([(2.5, 0), (2.5, 3.0), (2.0, 3.4)], "bright", "z", 12)
    k.at(299 / s, h - 1130 / s, 0.06).label("tag", 17.6, 7.8)
    out = [ob(k, m, "formatter")]
    # metal bodies of the three sockets behind their mouths, which are the closed model's own
    for z, b, up, deep in ((256.8, 14.2, 7.6, 10.5), (237.8, 11.0, 11.0, 12.0), (218.0, 15.0, 14.4, 17.0)):
        x = FORMATTER[0]
        out.append(geo.box("jackbody", (up, deep, b), (x - up / 2, 202.0 - deep / 2, z - b / 2), m["steel"], 0.4, 1))
    # flat cable down to the engine controller
    k = Kit(arts["in"])
    y = FORMATTER[1] - 752 / s
    flat_cable(
        k,
        [(-183.0, y, 201), (-187, y, 196), (-186.5, y, 186), (-183, y - 0.5, 176), (-179.5, y - 0.6, 171.6)],
        (0, 1, 0),
        18.0,
        "sumiplain",
    )
    out.append(ob(k, m, "ribbon"))
    # Wi-Fi card
    k = Kit(arts["in"], (-186.0, FORMATTER[1] - 99.0, 238.0), LEFT)
    outline(k, "wifi", rectangle("wifi"), "darkgreen", 1.0)
    populate(k, "wifi")
    k.at(22, 14, 0).box(29, 24, 2.4, "alu", taper=0.5)
    k.at(22, 14, 2.46).label("wifitag", 25, 21)
    return [*out, ob(k, m, "wifi")]


def engine(m, arts):
    """Engine controller with the high-voltage supply on its lower half."""
    k = Kit(arts["in"], ENGINE, LEFT)
    w, h, s = lay.SIZE["engine"]
    notch = [(x / s, h - y / s) for x, y in lay.NOTCH]
    outline(k, "engine", [(0, 0), (w, 0), (w, h), (0, h), *notch], "darkgreen")
    populate(k, "engine")
    k.at(1371 / s, h - 214 / s, 0).box(13.4, 13.4, 1.4, "chip", top="qr")

    def at(x, y, turn=0):
        return k.at(x / s, h - y / s, 0, 90 * turn)

    for x0, y0, x1, y1 in lay.TRAFOS:  # flat high-voltage transformers
        a, b = (x1 - x0) / s, (y1 - y0) / s
        at((x0 + x1) / 2, (y0 + y1) / 2).box(a, b, 9.0, "black", taper=0.3)
        for y in (-b / 2 + 1.6, b / 2 - 1.6):
            k.box(a + 1.6, 3.0, 10.4, "softblack", 0, y, taper=0.3)
        k.box(a * 0.5, b * 0.62, 0.7, "darkgrey", z=9.0)
    for x, y, r in lay.DISCS:
        at(x, y).box(1.0, 5.0, 2.0, "pin")
        k.at(x / s, h - y / s, 1.6).tube(
            [(r / s * 0.7, 0), (r / s, 0.8), (r / s, 2.2), (r / s * 0.6, 3.0)], "disc", "z", 14
        )
    for x, y, turn in lay.RESISTORS:
        at(x, y, turn).axial(8.0, 1.6, 13.0, "teal")
        for o in (-2.2, -0.6, 1.0, 2.6):
            k.box(0.5, 2.3, 0.1, "wred" if o > 0 else "wblue", o, 0, 3.55)
    for x, y, turn in lay.DIODES:
        at(x, y, turn).axial(5.0, 1.1, 10.0, "black")
    for x, y in ((1280, 865), (1480, 868)):
        at(x, y).box(5.0, 5.4, 2.6, "tan", taper=0.2)
    # door switch with its wire spring, lying capacitor
    at(128, 330).box(12.0, 20.0, 11.0, "black", taper=0.5)
    k.box(2.0, 10.0, 0.6, "gold", z=11.0)
    for x in (60, 72):
        k.at().wire(
            [(80 / s, h - 330 / s, 9), (x / s - 4, h - 270 / s, 10), (x / s - 7.5, h - 205 / s, 10)], 0.4, "bright", 4
        )
    at(80, 582, 0).tube([(3.8, -6.0), (4.2, -5.4), (4.2, 5.4), (3.6, 6.0, "captop")], "cap", "x", 14)
    for x, y in ((620, 398), (1700, 470)):  # black posts of the frame that come through the board
        at(x, y).tube([(3.6, -8), (3.6, 4.0), (2.4, 5.0)], "black", "z", 12)
    # the plugs along the upper edge with their wires, bent over into the bundle
    way = ((-1.0, 6.0, 1.0), (3.0, 8.5, 1.0), (9.0, 8.0, 0.9), (14.0, 5.0, 0.8))
    for x, n, cols in ((388, 5, ("wgrey",)), (470, 3, ("wwhite",)), (525, 3, ("wwhite",)), (586, 5, ("wgrey", "wwhite")), (655, 3, ("wwhite",)), (714, 3, ("wwhite",)), (805, 7, ("wgrey",)), (917, 5, ("wgrey",)), (1015, 6, ("wgrey", "wblue")),
                       (1377, 7, ("wgrey",)), (1492, 9, ("wgrey", "wpurple")), (1600, 5, ("wwhite", "wpink")), (1687, 6, ("wgrey",))):  # fmt: skip
        bunch(k, x / s, h - 35 / s, 0, n, way, cols, 1.45)
    for x, n, cols in ((95, 2, ("wwhite",)), (151, 3, ("wgrey",))):
        bunch(k, x / s, h - 28 / s, 0, n, way, cols, 1.45)
    for x, cols in (
        (59, ("wwhite", "wgrey")),
        (120, ("wwhite", "wgrey", "wwhite")),
    ):  # the lower pair: up and over the edge
        up = ((-1.0, 5.6, 1.0), (4.0, 9.0, 1.0), (12.0, 11.0, 0.9), (19.0, 11.5, 0.8), (25.0, 8.0, 0.7))
        bunch(k, x / s, h - 155 / s, 0, len(cols), up, cols, 1.45)
    out = [ob(k, m, "engine")]
    # two wide flat cables that ran to the laser scanner, and one to the front
    k = Kit(arts["in"])
    for x, name in ((1232, "sumitomo"), (1838, "sumiplain")):
        y = ENGINE[1] - x / s
        flat_cable(
            k,
            [
                (-179.0, y, 169),
                (-182, y, 176),
                (-184, y, 188),
                (-183.4, y, 204),
                (-180, y, 220),
                (-174.5, y, 229),
                (-170.5, y, 231),
            ],
            (0, 1, 0),
            24.0,
            name,
        )
    return [*out, ob(k, m, "ribbons")]


def fax(m, arts):
    """Fax modem board, flat under the scanner at the rear left; its two sockets are the closed model's own. Layout: ESTIMATE."""
    k = Kit(arts["in"], FAX, FLAT)
    w, h, s = lay.SIZE["fax"]
    outline(k, "fax", rectangle("fax"), "darkgreen")
    populate(k, "fax")
    k.at(32, 30, 0).box(17, 14, 13, "black", taper=0.4)  # line transformer
    k.box(12, 15.4, 8, "copper", z=2.0)
    k.at(33, 12, 0).tube([(4, 0), (4, 6), (3.5, 6.5)], "disc", "z", 14)
    for x in (18.5, 22.5):
        k.at(x, 40, 0).box(3, 7, 6, "yellow", taper=0.4)
    k.at(50, 12, 0).box(7, 12, 4, "white", taper=0.3)
    return [ob(k, m, "fax")]


# --- right side --------------------------------------------------------------


def driver(m, arts):
    """Motor driver board. Its connectors are read from grey photos; everything between them is an ESTIMATE."""
    k = Kit(arts["in"], DRIVER, RIGHT)
    w, h, _ = lay.SIZE["driver"]
    outline(k, "driver", rectangle("driver"), "darkgreen")
    populate(k, "driver")
    out = [ob(k, m, "driver")]
    k = Kit(arts["in"])
    y0, z0 = DRIVER[1], DRIVER[2]
    flat_cable(
        k,
        [
            (156.4, y0 + 61, z0 + 8),
            (166, y0 + 58, z0 + 10),
            (170, y0 + 36, z0 + 13),
            (168, y0 + 8, z0 + 18),
            (163, y0 - 8, z0 + 24),
            (158, y0 - 12, z0 + 36),
        ],
        (0, 0.15, 1),
        17.0,
        "sumiplain",
        5,
    )
    return [*out, ob(k, m, "cable")]


def supply(m, arts):
    """Low-voltage supply: brown single-sided board, component side inwards, in its steel bracket with the mains inlet."""
    k = Kit(arts["in"], SUPPLY, LEFT)
    w, h, s = lay.SIZE["supply"]
    outline(k, "supply", rectangle("supply"), "phenol")
    populate(k, "supply")

    def at(x0, y0, x1, y1):
        k.at((x0 + x1) / 2 / s, h - (y0 + y1) / 2 / s, 0)
        return (x1 - x0) / s, (y1 - y0) / s

    for x0, y0, x1, y1, up, way in lay.CHOKES:  # chokes: black bobbin, copper turns in its window
        a, b = at(x0, y0, x1, y1)
        k.box(a, b, up * 0.35, "black", taper=0.3)
        k.box(a, b, up * 0.35, "black", z=up * 0.65, taper=0.3)
        k.box(a * 0.8, b * 0.8, up * 0.3, "winding", z=up * 0.35)
        n = 7
        for i in range(n):
            o = (i - (n - 1) / 2) * 0.1
            q = (a * 0.42, b * 0.05, a * 0.12, o * b) if way == "h" else (a * 0.05, b * 0.5, o * a, b * 0.12)
            k.box(q[0], q[1], 0.5, "copper" if i % 2 else "winding", q[2], q[3], up)
    for x0, y0, x1, y1, up, col in lay.BLOCKS:
        a, b = at(x0, y0, x1, y1)
        k.box(a, b, up, col, taper=0.5)
    a, b = at(755, 125, 890, 185)
    k.tube([(b * 0.4, -a / 2), (b * 0.52, -a / 2 + 1.5), (b * 0.52, a / 2 - 1.5), (b * 0.4, a / 2)], "green", "x", 16)
    a, b = at(920, 185, 1150, 400)  # main transformer: grey ferrite, black bobbin, yellow tape in two windows
    k.box(a, b, 9, "filmgrey", z=8)
    k.box(a * 0.74, b * 0.78, 25, "black", taper=0.8)
    for x, d in ((-a * 0.16, 0.36), (a * 0.2, 0.3)):
        k.box(3.0, b * d, 0.2, "yellow", x, 0, 25)
    a, b = at(1190, 130, 1335, 365)  # aluminium heat sink with a folded top
    k.box(a * 0.16, b, 24, "alu", -a * 0.38, 0)
    k.box(a * 0.82, b, 3.0, "alu", a * 0.07, 0, 21, floor=True)
    k.box(a * 0.8, b * 0.12, 21, "alu", a * 0.07, b * 0.44)
    a, b = at(1455, 150, 1650, 355)  # yellow-taped transformer
    k.box(a, b, 14, "black", taper=0.6)
    a, b = at(1490, 250, 1665, 315)
    k.box(a, b, 19, "yellow", top="yellow", taper=0.2)
    for x, y in lay.BLUES:
        k.at(x / s, h - y / s, 0).box(2.4, 6.0, 7.5, "disc", taper=0.7)
    k.at(830 / s, h - 72 / s, 0).box(2.2, 8.4, 9.5, "teal", taper=0.6)
    k.at(510 / s, h - 118 / s, 0).box(16, 3.6, 13, "darkgrey", taper=1.0)
    for x, y in ((25, 210), (95, 385)):  # two fuses in clips
        k.at(x / s, h - y / s, 5).tube(
            [(2.7, -10), (2.7, -6, "glass"), (2.6, 6, "bright"), (2.7, 10)], "bright", "y", 12
        )
        for o in (-8, 8):
            k.at(x / s, h - y / s + o, 0).box(5.6, 3.2, 4.5, "bright")
    out = [ob(k, m, "supply")]
    # bracket: sheet behind the board, folded rail below, inlet plate at the rear, front end with its window
    x, r, z = SUPPLY
    f = r - w
    out.append(
        geo.box("bracket", (1.0, w + 32.1, h + 6), (x + 5.5, r + 13.1 - (w + 32.1) / 2, z - 3), m["steel"], 0.3, 1)
    )
    geo.cut(
        out[-1],
        [
            geo.box("c", (4, a, b), (x + 5.5, r - c, z + d), None, 0)
            for c, d, a, b in (
                (20, 52, 12, 4),
                (20, 40, 12, 4),
                (60, 30, 5, 18),
                (96, 52, 26, 4),
                (150, 12, 5, 5),
                (150, 50, 5, 5),
                (196, 30, 5, 18),
                (232, 52, 12, 4),
                (232, 40, 12, 4),
            )
        ],
    )
    for c in (78, 172):  # pressed ribs
        out.append(geo.box("bracket", (1.4, 60, 9), (x + 6.4, r - c, z + 26), m["steel"], 0.6, 1))
    out.append(geo.box("bracket", (16.0, 215, 1.0), (x - 2, r - 120, z - 4), m["steel"], 0.3, 1))
    out.append(geo.box("bracket", (1.0, 215, 7.0), (x - 10, r - 120, z - 4), m["steel"], 0.3, 1))
    inlet = geo.box("bracket", (58, 1.0, 80), (170.5, 202.6, 21), m["steel"], 0.3, 1)
    geo.cut(inlet, [geo.box("c", (21.6, 8, 29.6), (159, 202.6, 67 - 14.8), None, 0)])
    out.append(inlet)
    end = geo.prism("bracket", [(140, 21), (199, 21), (199, 92), (184, 92), (140, 66)], "y", f - 12, f - 11, m["steel"])
    geo.cut(end, [geo.prism("c", [(149, 32), (188, 32), (188, 80), (182, 80), (149, 60)], "y", f - 20, f, None)])
    out.append(end)
    for a in (0.12, 0.5, 0.88):  # stand-offs
        out.append(geo.cylinder("bracket", 2.4, x + 1.6, x + 5.2, "x", m["steel"], (r - w * a, z + h - 5), 12))
    out.append(geo.box("inletbody", (24, 13, 32), (159, 196, 67 - 16), m["black"], 1.0, 2))
    k = Kit(arts["in"])
    for dx, dz, c in ((-6, 6, "wblack"), (0, -8, "wwhite"), (5, 4, "wblack")):
        k.wire(
            path(
                [
                    (159 + dx, 191, 67 + dz),
                    (160 + dx, 184, 70 + dz),
                    (172 + dx, 180, 74 + dz),
                    (186, 180 + dx * 0.6, 78 + dz * 0.4),
                    (193, 180 + dx * 0.6, 78 + dz * 0.4),
                ],
                3,
            ),
            1.5,
            c,
            6,
        )
    # output lead of the photo, folded back over the board
    y = r - 1350 / s
    for i, c in enumerate(("wblue", "wred", "wblue", "wgrey")):
        k.wire(
            path(
                [(186, y - i * 1.5, 85), (180, y - i * 1.5, 88), (174, y - 6 - i * 1.5, 92), (172, y - 22, 93 + i)], 3
            ),
            0.7,
            c,
            5,
        )
    k.at(172, y - 27, 91).box(6, 10, 7, "white", taper=0.3, floor=True)
    return [*out, ob(k, m, "leads")]


def back_sheet(m):
    """Steel tray behind the formatter (part of the frame)."""
    x = FORMATTER[0]
    out = [geo.box("tray", (1.0, 112, 84), (x + 6.4, 145, 195), m["steel"], 0.2, 1)]
    for y, z in ((194, 272), (107, 272), (194, 203), (107, 204)):
        out.append(geo.cylinder("tray", 2.6, x + 1.7, x + 6, "x", m["steel"], (y, z), 10))
    return out


def ring(cx, cy, r, n=24, a0=0.0, a1=math.tau):
    return [
        (cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
        for i in range(n + (a1 - a0 < 6.2))
    ]
