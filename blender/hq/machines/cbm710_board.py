"""Main board of the Commodore CBM 720 with everything on it, for cbm710_open.py. Places: cbm710_layout.py; pictures: cbm710_inart.py.
Frame of the case (cbm710_case.py). ESTIMATE: heights of the parts and the bodies behind the rear sockets."""

import math

from bits import Kit
from machines import cbm610_board as low
from machines import cbm710_layout as lay
from machines import cbm710_rear as rear

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

X, Y, ZB = lay.X, lay.Y, lay.ZB


def board(m, uv):
    pts = [(X(u), Y(v)) for u, v in reversed(lay.OUTLINE)]
    holes = [(X(u), Y(v), 1.9) for u, v in [*lay.SCREWS, *lay.HOLES]]
    return low.slab(
        "bits_board",
        pts,
        lay.Z0,
        ZB,
        holes,
        m,
        ("board", "under"),
        lambda x, y, _: (lay.U(x) / lay.W, 1 - lay.V(y) / lay.H),
        uv["pcbedge"],
    )


def screws(m, uv):
    k = Kit(uv)
    for u, v in lay.SCREWS:
        k.at(X(u), Y(v), ZB).screw(3.2, 0.02, 1.9)
        k.tube([(1.5 if i % 2 else 1.2, -9.0 + i * 0.9) for i in range(11)], "steel", "z", 8)
    return [k.make("bits_boardscrews", m["tinbits"])]


def chips(m, uv, rects):
    """{part id: objects}; the chips without an id stay on the board."""
    kits = {}
    for name, _, u, v, pins, wide, socket, lines in lay.CHIPS:
        k = kits.setdefault(name, Kit(dict(uv), rects))
        k.uv["chip"] = uv["purple"] if lines[0] == "gold" else uv["chipbody"]
        k.at(X(u), Y(v), ZB, 90).dip(
            pins, 15.24 if wide else 7.62, "f_" + "|".join(lines), False, 3.6 if socket else 0.0
        )
        if lines[0] == "gold":  # the lid stands a little proud
            ln = pins * 1.27 + 0.3
            u0, v0, u1, v1 = rects["f_" + "|".join(lines)][0]
            a, b, c, d = 0.38, 0.62, 0.08, 0.92
            z = (3.6 if socket else 0) + 4.2
            k.box(12.4 * (d - c), ln * (b - a), 0.6, "goldlid", 0, 0, z)
            k.rects = {
                **rects,
                "_lid": ((u0 + (u1 - u0) * c, v0 + (v1 - v0) * a, u0 + (u1 - u0) * d, v0 + (v1 - v0) * b), 1),
            }
            k.label("_lid", 12.4 * (d - c), ln * (b - a), 0, 0, z + 0.62)
    return {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}


def between(k, u0, v0, u1, v1):
    """Origin half way between two pads, x along the line; returns their distance."""
    a, b = (X(u0), Y(v0)), (X(u1), Y(v1))
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


SIZE = {
    "c": ("teal", 5.0, 1.15),
    "g": ("sky", 6.0, 1.3),
    "y": ("yellow", 6.0, 1.2),
    "b": ("bead", 6.6, 1.6),
    "d": ("glass", 4.2, 0.95),
}


def lying(k):
    for u0, v0, u1, v1, look in lay.AXIAL:
        span = between(k, u0, v0, u1, v1)
        col, ln, r = SIZE.get(look, ("resistor", 6.2, 1.1))
        k.axial(ln, r, span, col, None if look == "b" else "a_" + look, n=6)


def upright(k):
    for u, v, dia, h, way, lean in lay.CANS:
        k.at(X(u), Y(v), ZB, way, lean).can(dia, h, "navy", None, 0.8)
    was = k.uv["disc"]
    k.uv["disc"] = k.uv["bluedisc"]
    for u, v, lean in lay.DISCS:
        k.at(X(u), Y(v), ZB, 90).disc(5.6, lean, 2.4)
    k.uv["disc"] = was
    for u, v, rz in lay.TRANSISTORS:
        low.transistor(k, X(u), Y(v), rz)
    for u, v, n in lay.NETS:  # black combs of resistors
        k.at(X(u), Y(v), ZB).box(n * 2.54, 2.3, 4.6, "black", z=0.5, taper=0.2, floor=True)
    u, v = lay.POWER
    k.at(X(u), Y(v), ZB, 0, 0, 58).box(10.2, 4.4, 9.0, "polyester", z=3.4, taper=0.3, floor=True)
    k.box(10.2, 1.3, 5.6, "copper", 0, 1.5, 12.4)
    for q in (-2.54, 0, 2.54):
        k.wire([(q, 0, 3.6), (q, 0, 0.6), (q, -0.8, -1.2)], 0.4)
    for u, v, a, b in lay.ORANGE:
        k.at(X(u), Y(v), ZB)
        for q in (a, b):
            k.wire([(X(q) - X(u), 0, -0.2), ((X(q) - X(u)) * 0.5, 0.6, 1.4), ((X(q) - X(u)) * 0.4, 3, 2.0)], 0.3)
        k.box(5.4, 11.4, 3.6, "polyester", 0, 8.4, 0.4, taper=0.4, floor=True)


def headers(k):
    for u, v, n, rows, col in lay.HEADERS:
        k.at(X(u) + (n - 1) * 1.27, Y(v), ZB).box(n * 2.54, rows * 2.54, 2.5, col, z=0.02)
        for i in range(n):
            for r in range(rows):
                k.at(X(u) + i * 2.54, Y(v) + (r - (rows - 1) / 2) * 2.54, ZB).box(
                    0.64, 0.64, 6.0 if col == "cream" else 8.0, "goldpin", z=2.4
                )
    k.at(X(lay.POWER_IN[0]), Y(lay.POWER_IN[1]), ZB).box(14.0, 21.0, 10.0, "redplug", z=0.02, taper=0.3)
    for i in range(6):
        k.box(4.2, 4.2, 0.06, "void", 3.2 if i % 2 else -3.2, (i // 2 - 1) * 6.4, 10.0)
    for _, _, u, v, pins, _, socket, _ in lay.CHIPS:
        if socket:
            k.at(X(u), Y(v), ZB, 90).box(17.4, pins * 1.27 + 0.6, 3.6, "socket", z=0.02)
    # quartz in a grey case, lying
    u, v = lay.CRYSTAL
    k.at(X(u), Y(v), ZB, 86).box(19.4, 19.0, 7.6, "crystalgrey", z=0.6, top="crystal", taper=1.4)


def dsub(k, x, y, way):
    """25-way socket lying on the board: black body with the maker's print; its mouth looks `way` along y."""
    k.at(x, y, ZB, 0 if way < 0 else 180)
    k.box(46.0, 15.6, 11.6, "black", 0, 2.4, 0.05, taper=0.3)
    k.quad([(-20, -3, 11.72), (20, -3, 11.72), (20, 7.4, 11.72), (-20, 7.4, 11.72)], "eec")
    for s in (-1, 1):  # flanges with their screws
        k.box(5.8, 5.0, 11.0, "black", s * 25.6, -2.6, 0.05, taper=0.2)
    for r, n in ((0, 13), (1, 12)):
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.76
            k.wire(
                [(q, 10.0, 4.4 - 1.6 * r), (q, 11.4 + 2.8 * (1 - r), 3.6 - 1.6 * r), (q, 11.6 + 2.8 * (1 - r), -0.2)],
                0.26,
            )


def cartridge(k, t):
    """Socket for cartridges in the notch of the board, with its two rows of bent leads and the tin sheet over it."""
    u, v, n = lay.SOCKET
    x, y1 = X(u), rear.Y - 9.0
    y0 = Y(108)
    k.at(x, (y0 + y1) / 2, 0).box(47.0, y1 - y0, 11.0, "black", z=13.1, floor=True)
    k.quad(
        [
            (-19, 0 - (y1 - y0) / 2 + 0.5, 24.14),
            (19, 0 - (y1 - y0) / 2 + 0.5, 24.14),
            (19, 11 - (y1 - y0) / 2, 24.14),
            (-19, 11 - (y1 - y0) / 2, 24.14),
        ],
        "amp",
    )
    k.at(x, y1, 18.6).box(41.0, 0.1, 1.9, "void", 0, 0.06, -0.95, floor=True)
    for i in range(n):
        q = x + (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            k.at(q, y1, 18.6 + s * 2.2).box(1.1, 0.1, 1.7, "gold", 0, 0.08, -0.85, floor=True)
        for r, z in ((0, 21.6), (12, 17.0)):
            yy = Y(v + r)
            k.at(q, 0, 0).wire([(0, y0 + 0.4, z), (0, yy + 1.2, z - 0.4), (0, yy, z - 1.6), (0, yy, ZB - 0.2)], 0.36)
    x0, x1, z = X(705), X(942), 27.6
    t.at((x0 + x1) / 2, 0, 0).box(x1 - x0, 24.0, 0.8, "tin", 0, Y(1) - 12.0, z, top="canlid", floor=True)
    for s in (-1, 1):
        t.at((x0 + x1) / 2 + s * (x1 - x0) / 2, 0, 0).box(0.8, 24.0, z - ZB, "tin", -s * 0.4, Y(1) - 12.0, ZB)
        t.box(8.0, 8.0, 0.8, "tin", s * 4.0, Y(62), ZB + 0.05)


def clock_can(t):
    u0, u1, v0, v1, h = lay.CAN
    w, d = (u1 - u0) * lay.MX, (v1 - v0) * lay.MY
    t.at((X(u0) + X(u1)) / 2, (Y(v0) + Y(v1)) / 2, ZB).box(w - 0.8, d - 0.8, h - 4.5, "tin", z=0.8)
    t.box(w, d, 5.0, "tin", z=h - 5.0, top="canlid", taper=0.6, floor=True)
    for s in (-0.3, 0.05, 0.36):
        for q in (-1, 1):
            t.box(3.0, 2.2, 0.5, "solder", s * w, q * (d / 2 + 0.7), 0.02)


def small_parts(m, uv, rects):
    k, t = Kit(dict(uv), rects), Kit(uv, rects)
    lying(k)
    upright(k)
    headers(k)
    dsub(k, rear.SERIAL[0], rear.Y - 9.4, 1)
    dsub(k, X(lay.KEYS[0]), lay.PLUG[1] + 5.0, -1)
    cartridge(k, t)
    clock_can(t)
    k.at(X(668), Y(20), ZB).box(12.0, 13.4, 11.0, "black", z=0.05, taper=0.3)  # sound socket
    key_socket(k)
    return [k.make("bits_small", m["bits"]), t.make("bits_tin", m["tinbits"])]


def key_socket(k):
    """Mouth of the keyboard's 25-way socket: a shell with 25 dark holes."""
    x, y, z = X(lay.KEYS[0]), lay.PLUG[1], lay.PLUG[2]
    pts = [(-19.9, 4.4), (19.9, 4.4), (18.6, -4.4), (-18.6, -4.4)]
    n = k.at(x, 0, z)._add([(a, q, b) for q in (y, y - 2.4) for a, b in pts])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + j, n + i, n + 4 + i, n + 4 + j], "black")
    k.poly([n + 4 + i for i in (3, 2, 1, 0)], "socket")
    for s, w in ((1.42, 13), (-1.42, 12)):
        for i in range(w):
            k.box(1.3, 0.05, 1.3, "void", (i - (w - 1) / 2) * 2.76, y - 2.45, s - 0.65, floor=True)
    for s in (-1, 1):
        k.at(x + s * 23.5, y, z).tube([(0.4, -0.6), (2.5, -0.6), (2.5, 0)], "steel", "y", 10)


__all__ = ["board", "chips", "screws", "small_parts"]
