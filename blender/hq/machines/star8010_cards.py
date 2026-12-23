"""The six boards of the 8010 and the drawing helpers shared by the inside parts. Places: star8010_layout.py."""

import bits
import geo
import pipeline as pl
from machines import star8010_layout as lay
from machines.star8010_inside_art import chip_name

Matrix = bits.Matrix


def bar(k, x0, x1, y0, y1, z0, z1, col, floor=True):
    k.at().box(x1 - x0, y1 - y0, z1 - z0, col, x=(x0 + x1) / 2, y=(y0 + y1) / 2, z=z0, floor=floor)


def facing(k, way, a0, a1, z0, z1, at, rect):
    """Upright picture that faces front ("f"), rear ("b"), right ("r") or left ("l"); a = x or y."""
    p = {"f": [(a0, at, z0), (a1, at, z0), (a1, at, z1), (a0, at, z1)], "b": [(a1, at, z0), (a0, at, z0), (a0, at, z1), (a1, at, z1)],
         "r": [(at, a0, z0), (at, a1, z0), (at, a1, z1), (at, a0, z1)], "l": [(at, a1, z0), (at, a0, z0), (at, a0, z1), (at, a1, z1)]}[way]  # fmt: skip
    k.at().quad(p, rect)


def rod(k, r, axis, a, b, p, q, col, n=12):
    """Round bar from a to b along an axis; p, q are the two other coordinates in x, y, z order."""
    k.at(*{"x": (0, p, q), "y": (p, 0, q), "z": (p, q, 0)}[axis]).tube([(r, a), (r, b)], col, axis, n)


def hexscrew(k, x, y, z, axis="x", way=1, r=4.4):
    """Hexagon head with its washer; `way` is where it looks along the axis."""
    k.at(x, y, z).tube([(r * 1.25, 0), (r * 1.25, way * 0.7)][::way], "tinplate", axis, 14)
    k.at(x, y, z).tube([(r, way * 0.7), (r, way * 3.0), (r * 0.8, way * 3.5)][::way], "tinplate", axis, 6)


def out(x, y, z):
    """Frame on a board that faces right: its own x runs to the rear, its y up, its z out of the board."""
    return Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))


def sheet(name, m, uv, rects, loop, holes, x0, x1, col, rect=None, frame=None):
    """Flat plate across x with real holes; `rect` is the picture on its right face, spread over frame (y0, y1, z0, z1)."""
    ob = geo.prism("bits_" + name, loop, "x", x0, x1, m)
    if holes:
        geo.cut(ob, [geo.prism("c", h, "x", x0 - 5, x1 + 5, None) for h in holes])
    layer = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if rect and f.normal.x > 0.5:
                u0, v0, u1, v1 = rects[rect][0]
                y0, y1, z0, z1 = frame
                layer[li].uv = (u0 + (u1 - u0) * (c.y - y0) / (y1 - y0), v0 + (v1 - v0) * (c.z - z0) / (z1 - z0))
            else:
                layer[li].uv = uv[col]
    return ob


def square(y0, y1, z0, z1, r=0.0, seg=3):
    if not r:
        return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    return geo.rrect(y1 - y0, z1 - z0, r, seg, (y0 + y1) / 2, (z0 + z1) / 2)


# --- a board ------------------------------------------------------------------------


def dip(k, at, u, z, pins, col, text):
    """Chip with its legs drawn on two slanting skirts."""
    ln, wide, span = lay.body(pins)
    k.m = at @ Matrix.Translation((u, z, 0))
    tint = {"o": "rpack", "b": "rblue"}.get(col, "chip")
    rect = chip_name(pins, col, text)
    k.box(ln, wide, 3.6, tint, z=1.0, taper=0.3, top=rect if rect in k.rects else None)
    u0, v0, u1, v1 = k.rects["legs"][0]
    q = (u0, v0, u0 + (u1 - u0) * pins / 40, v1)
    row = pins / 2 * 1.27
    for s in (-1, 1):
        a, b = (-s * row, s * span / 2 + s * 0.3), (s * row, s * span / 2 + s * 0.3)
        k.quad(
            [
                (b[0], b[1], 0.1),
                (a[0], a[1], 0.1),
                (a[0], s * wide / 2 - s * 0.1, 2.9),
                (b[0], s * wide / 2 - s * 0.1, 2.9),
            ],
            q,
        )


def can_h(k, at, u, z, up, ln, col, r=3.4):
    """Electrolytic or tantalum capacitor lying on the board."""
    k.m = at @ Matrix.Translation((u, z, r + 0.4))
    h, ax = ln / 2, "y" if up else "x"
    k.tube([(r * 0.8, -h), (r, -h + 0.6), (r, h - 0.6), (r * 0.8, h)], col, ax, 10)
    for s in (-1, 1):
        e = [(s * h, 0, 0), (s * (h + 4), 0, 0), (s * (h + 5), 0, -r)]
        k.wire([(b, a, c) for a, b, c in e] if up else e, 0.4, "tin")


def header(k, at, z0, z1, pins):
    """Box header lying on the front edge, open to the front, with its contacts and the key slot."""
    k.m = at @ Matrix.Translation((8.0, (z0 + z1) / 2, 0))
    h = z1 - z0
    k.box(14.5, h, 1.6, "header", z=0.8)
    k.box(14.5, h, 1.6, "header", z=8.2)
    for s in (-1, 1):
        k.box(14.5, 2.4, 6.2, "header", y=s * (h / 2 - 1.2), z=2.2)
    k.box(3, h - 4, 6.0, "header", x=5.8, z=2.3)
    for i in range(pins // 2):
        for zz in (4.0, 6.5):
            k.box(9.5, 0.7, 0.7, "gold", x=-0.6, y=(i - (pins / 2 - 1) / 2) * 2.54, z=zz, floor=True)


EAR = [
    (-1.5, 1.1),
    (0.7, 3.8),
    (3.3, 1.1),
    (2.4, -3.8),
    (11.3, -6.0),
    (11.3, -11.1),
    (4.0, -27.7),
    (1.1, -43.1),
    (-0.4, -43.1),
    (0, -27.7),
    (-2.7, -10),
    (-4.2, -3.8),
]


def ear(k, at, up):
    """Black ejector on a front corner."""
    s = 1 if up else -1
    k.m = at @ Matrix.Translation((0, lay.HIGH if up else 0, 0))
    lo, hi = (k._add([(u, s * v, w) for u, v in EAR]) for w in (-2.6, 2.6))
    n = len(EAR)
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i][::-s], "ejector")
    k.poly([hi + i for i in range(n)][::-s], "ejector")
    k.poly([lo + i for i in range(n)][::s], "ejector")
    k.tube([(1.5, 2.6), (1.5, 3.1)], "tin", "z", 8)


def card(k, n):
    """Board of slot n on edge, parts to the right, contacts to the rear."""
    name = lay.SLOTS[n - 1]
    x, y, z = lay.slot(n), lay.CARD_Y, lay.CARD_Z
    face = x + 0.8
    chips = lay.chips(name)
    edge = "opt_edge" if name == "OPT" else "green_edge"
    # the rear edge is notched between the two blocks of contacts
    for z0, z1, y1 in ((0, 130, lay.LONG), (130, 142, lay.LONG - 9), (142, lay.HIGH, lay.LONG)):
        bar(k, x - 0.8, face, y, y + y1, z + z0, z + z1, edge)
    for way, at, rect in (("r", face + 0.05, f"b_{name}" if chips else "b_plain"), ("l", x - 0.85, "solder")):
        u0, v0, u1, v1 = k.rects[rect][0]
        for a0, a1, z0, z1 in (
            (0, lay.LONG - 9, 0, lay.HIGH),
            (lay.LONG - 9, lay.LONG, 0, 130),
            (lay.LONG - 9, lay.LONG, 142, lay.HIGH),
        ):
            f = [u0 + (u1 - u0) * a / lay.LONG for a in (a0, a1)]
            g = [v0 + (v1 - v0) * b / lay.HIGH for b in (z0, z1)]
            r = (f[0], g[0], f[1], g[1]) if way == "r" else (f[1], g[0], f[0], g[1])
            facing(k, way, y + a0, y + a1, z + z0, z + z1, at, r)
    at = out(face, y, z)
    for u, v, pins, col, text in chips:
        dip(k, at, u, v, pins, col, text)
    for u, v, up, col in lay.small(name):
        k.m = at @ Matrix.Translation((u, v, 1.5))
        k.tube(
            [(0.9, -3.4), (1.25, -2.6), (1.25, 2.6), (0.9, 3.4)],
            "teal" if col == "t" else "tanres",
            "y" if up else "x",
            6,
        )
        k.box(*((0.6, 12.6) if up else (12.6, 0.6)), 0.6, "tin", z=-0.3)
    for u, v in lay.CRYSTALS.get(name, ()):
        k.m = at @ Matrix.Translation((u, v, 0))
        k.box(20.6, 12.8, 5.2, "tinplate", z=0.6, taper=0.5)
    for u, v, ln, col in lay.AXIALS.get(name, ()):
        can_h(k, at, u, v, True, ln, col)
    for z0, z1, pins in lay.BOARDS[name][2]:
        header(k, at, z0, z1, pins)
    # gold-coloured stiffener bars on their tabs, front and rear
    first = 12.0 if name == "CP" else 27.6  # the processor board's front bar stands nearer the edge, its tabs in front
    for u, z0, z1 in ((first, 24, 247), (365.5, 10, 261)):
        k.m, way = at, 1 if u == 27.6 else -1
        k.box(3.2, z1 - z0, 7.4, "goldbar", x=u, y=(z0 + z1) / 2, z=0.8)
        for i in range(4 if u < 99 else 3):
            v = z0 + 6 + (z1 - z0 - 12) * i / (3 if u < 99 else 2)
            k.box(7, 7, 1.2, "goldbar", x=u + 5 * way, y=v, z=0.1)
            k.m = at @ Matrix.Translation((u + 5.4 * way, v, 1.3))
            k.tube([(2, 0), (1.7, 1.2)], "tinplate", "z", 8)
            k.m = at
    for up in (True, False):
        ear(k, at, up)
