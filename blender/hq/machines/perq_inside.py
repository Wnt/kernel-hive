"""Inside of the PERQ cabinet: circuit boards, card cage, backplane, power supply and ribbon cables.

Places come from perq_layout and perq_boards, sources from perq.sources.md, "Inside".
"""

import math

import bits
import geo
import inside
import pipeline as pl

from machines import perq_boards as pb
from machines import perq_layout as lay
from machines import perq_rear as rear

Vector = geo.Vector


class Set(bits.Kit):
    """bits.Kit that builds in a frame of its own: three columns and an origin."""

    def __init__(self, uv, rects, x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1), at=(0, 0, 0)):
        super().__init__(uv, rects)
        self.base = bits.Matrix([(x[i], y[i], z[i], at[i]) for i in range(3)] + [(0, 0, 0, 1)])
        self.m = self.base

    def at(self, *a, **kw):
        super().at(*a, **kw)
        self.m = self.base @ self.m
        return self


def on_board(uv, rects, x):
    """Set lying on the parts side of the board whose solder side is at x: its x runs back, its y up."""
    return Set(uv, rects, (0, 1, 0), (0, 0, 1), (1, 0, 0), (x, lay.FRONT, lay.BASE))


def materials(a):
    return {
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/perq_inside.png"),
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/perq_inboards.png"),
        "galv": pl.material("galv", "#b4b8b6", 0.36, 0.75, tex=f"{a}/perq_zinc.png"),
        "perf": pl.material("perf", "#34343a", 0.6, tex=f"{a}/perq_perf.png"),
        "perfb": pl.material("perfb", "#80756a", 0.6, tex=f"{a}/perq_perf.png"),
        "smoke": pl.material("smoke", "#ffffff", 0.08, tex=f"{a}/perq_smoke.png", blend=True),
    }


def tiled(obs, size=150.0):
    """Lay the tiles of galvanised and perforated sheet over the plates in true size."""
    for ob in obs:
        layer = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            n = [abs(v) for v in f.normal]
            i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
            for li in f.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                layer[li].uv = (c[i] / size, c[j] / size)
    return obs


# --- parts of a circuit board -----------------------------------------------------------------------------------------


def chip(k, n, wide, top, body="chip", sock=None):
    """Chip lying along x with pin 1 at -x; legs are one slanted strip each. With a socket it stands higher."""
    ln, half = n * 1.27, wide * 1.27
    a, b, z = ln / 2 - 0.3, half - 0.75, 0.6
    if sock:
        for s in (-1, 1):
            k.box(ln + 0.4, 2.2, 3.4, sock, y=s * half, z=0.1)
        z = 4.0
    h = 3.4
    c = k._add(
        [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z), (-a, -b, z + h), (a, -b, z + h), (a, b, z + h), (-a, b, z + h)]
    )
    for i in range(4):
        j = (i + 1) % 4
        k.poly([c + i, c + j, c + 4 + j, c + 4 + i], body)
    k.quad([(-a, -b, z + h), (a, -b, z + h), (a, b, z + h), (-a, b, z + h)], top)
    for i in range(n // 2):
        x = (i - (n / 2 - 1) / 2) * 2.54
        for s in (-1, 1):
            q = [
                (x - 0.7, s * (b - 0.05), z + 2.0),
                (x + 0.7, s * (b - 0.05), z + 2.0),
                (x + 0.32, s * (half + 0.3), z - 0.6),
                (x - 0.32, s * (half + 0.3), z - 0.6),
            ]
            p = k._add(q)
            k.poly([p, p + 1, p + 2, p + 3] if s > 0 else [p + 3, p + 2, p + 1, p], "leg")


def bead(k, col, up=True):
    """Dipped tantalum drop standing on its leads, or a small ceramic lying along x."""
    if up:
        k.tube([(1.1, 0.5), (2.35, 2.4), (1.2, 5.0)], col, "z", 6)
    else:
        z = k.m
        k.m = k.m @ bits.Matrix.Translation((0, 0, 1.5))
        k.tube([(0.7, -2.4), (1.35, -1.2), (1.35, 1.2), (0.7, 2.4)], col, "x", 5)
        k.m = z


def stiffener(k, v0, v1):
    """Aluminium bar with a raised front edge and its four rivets."""
    mid, w = lay.BW / 2, 294.0
    k.at((v0 + v1) / 2, mid).box(v1 - v0, w, 2.4, "alu", z=0.05)
    k.at(v0 + 0.8, mid).box(1.6, w + 4, 8.0, "alu", z=0.05)
    for u in lay.RIVETS:
        k.at((v0 + v1) / 2 + 0.6, u).tube([(3.0, 2.4), (3.0, 3.2), (1.7, 3.3), (1.6, 2.6)], "aludark", "z", 10)


def ejector(k, u, s, col):
    """Lever at a front corner, s the way it points along the edge."""
    pts = [(9, 0), (9, 9), (-1, 10), (-6, 16), (-9.5, 40), (-15, 41), (-14.5, 22), (-11, 5), (-4, 0)]
    a = [(x, u + s * y, -2.6) for x, y in pts]
    b = [(x, y, 4.2) for x, y, _ in a]
    n, m = k._add(a), len(a)
    k._add(b)
    for i in range(m):
        j = (i + 1) % m
        k.poly([n + i, n + j, n + m + j, n + m + i][::s], col)
    k.poly([n + m + i for i in range(m)][::s], col)
    k.poly([n + i for i in range(m)][::-s], col)


def bare(m, br, name, x):
    """The board itself, both faces printed."""
    from machines.perq_inside_art import outline

    k = on_board({"edge": br["edge"]}, {}, x)
    pts = outline(name)
    n = len(pts)
    for face, z in ((name + "_rear", 0.0), (name, lay.THICK)):
        c = k._add([(v, u, z) for u, v in pts])
        u0, v0, u1, v1 = br[face]
        uv = []
        for u, v in pts:
            s = v / lay.BD if z else 1 - v / lay.BD
            uv.append((u0 + (u1 - u0) * s, v0 + (v1 - v0) * u / lay.BW))
        idx = list(range(n))
        # the outline runs counter-clockwise as seen from the parts side
        k.poly([c + i for i in (idx if z else reversed(idx))], uv if z else list(reversed(uv)))
    for i in range(n):
        j = (i + 1) % n
        k.poly([i, j, n + j, n + i], "edge")
    return k.make("bits_" + name, m["boards"])


def card(m, arts, name):
    """One board with everything on it, in its slot."""
    x = lay.SLOT[name]
    uv, rects, names = arts["in_uv"], arts["in"], arts["in_tops"]
    k = on_board(uv, rects, x + lay.THICK)
    for n, wide, way, kind, places in pb.CHIPS[name]:
        if kind == "-":
            continue
        top = names[f"{n}/{wide}/{'memram' if (name, kind) == ('mem', 'ram') else kind}"]
        coded = kind != "ram" and kind not in lay.LINES
        body = "ceramic" if coded or kind in lay.CERAMICS else "chip"
        for u, v in places:
            chip(
                k.at(v, u, rz=0 if way == "v" else 90),
                n,
                wide,
                top,
                body,
                "socket" if kind.startswith("EPROM") else lay.SOCKET.get(kind),
            )
    small = pb.SMALL[name]
    for u, v in small["tan"]:
        bead(k.at(v, u), "tan")
    for way, turn in (("bluev", 0), ("blue", 90)):
        for u, v in small[way]:
            bead(k.at(v, u, rz=turn), "bluecap", False)
    for u, v in small["disc"]:
        k.at(v, u, 4.2, rx=65).tube([(2.4, -1.2), (3.9, 0), (2.4, 1.2)], "discbrown", "z", 8)
    for u, v, way in pb.AXIAL[name]:
        k.at(v, u, rz=90 if way == "h" else 0).axial(6.4, 1.2, 11.5, "black" if way == "d" else "brownres", n=6)
        if way != "d":
            for q, c in ((-1.6, "red"), (0, "gold"), (1.6, "black")):
                k.at(v, u, rz=90 if way == "h" else 0)
                k.m = k.m @ bits.Matrix.Translation((q, 0, 1.55))
                k.tube([(1.27, -0.4), (1.27, 0.4)], c, "x", 6)
    for u, v, _ in pb.CHOKE[name]:
        k.at(v, u).axial(11.0, 2.2, 17, "choke", n=8)
    for u, v, way, ln, col in pb.SIP[name]:
        size, turn = 3.0, 90 if way == "h" else 0
        if col == "cer":  # two slim ones side by side
            for s in (-1.8, 1.8):
                k.at(v, u, rz=turn).box(ln, 2.6, 6.0, "white", y=s, z=0.4)
            continue
        k.at(v, u, rz=turn).box(ln, size, 7.0, {"blue": "sipblue", "white": "white", "black": "sipblack"}[col], z=0.4)
    for path in pb.WIRES[name]:
        pts = [(v, u, 6.4 if 0 < i < len(path) - 1 else 1.0) for i, (u, v) in enumerate(path)]
        k.at().wire(pts, 0.42, "bodge", 3)
    for u, v, s in lay.CRYSTAL.get(name, ()):
        a, b = (11.2, 7.9) if name == "mem" else (10.4, 6.5)
        k.at(v, u).box(2 * a, 2 * b, 5.6, "crystal", z=0.6, taper=0.5)
        a, b = a - 0.7, b - 0.7  # read with the front edge up
        k.quad([(a, -b, 6.25), (a, b, 6.25), (-a, b, 6.25), (-a, -b, 6.25)], "osc" + s)
    if name in lay.TOCAN:
        u, v = lay.TOCAN[name]
        k.at(v, u).tube([(5.4, 0.8), (5.4, 1.5), (4.5, 1.6), (4.5, 6.4), (4.0, 6.9)], "crystal", "z", 16)
    if name == "iob":
        analogue(k)
    if name == "cpu":
        u, v = lay.DELAY
        k.at(v, u).box(24, 13, 8.5, "black", z=0.4, taper=0.4)
        bead(k.at(263.8, 2.6), "red")
    for v0, v1 in lay.BARS:
        stiffener(k, v0, v1)
    k.at()
    ejector(k, 0.5, 1, {"cpu": "ejwhite", "mem": "ejgreen", "iob": "ejred"}[name])
    ejector(k, lay.BW - 0.5, -1, "ejblack")
    return [bare(m, arts["in_boards"], name, x), k.make("bits_parts", m["bits"])]


def analogue(k):
    """Larger parts of the I/O board."""
    for u, v, n in lay.RESNET:
        k.at(v, u).box(22.4, 10.8, 2.6, "header", z=0.4)
        for i in range(n):
            y = (i - (n - 1) / 2) * 2.54
            k.at(v + y, u, 2.8, rz=90).axial(5.2, 1.1, 8.6, "brownres", n=6)
    u, v = lay.REGULATOR
    k.at(v, u).box(12.6, 10.4, 4.6, "transistor", y=-3.6, z=0.6)
    k.box(12.6, 13.0, 1.2, "alu", y=8.0, z=0.4)
    k.tube([(2.0, 1.6), (2.0, 1.72)], "black", "z", 10)
    for q in (-2.54, 0, 2.54):
        k.box(1.0, 6.0, 0.7, "tin", x=q, y=-11.6, z=2.0)
    u, v = lay.TEAL
    k.at(v, u).box(22.0, 7.6, 3.4, "cer", z=0.8)
    u, v = lay.ELECTROLYTIC
    k.at(v, u, 6.6).tube(
        [(5.6, -14.6), (6.3, -14.0), (6.3, -11.4), (5.8, -10.8), (6.3, -10.2), (6.3, 14.0), (5.6, 14.6)],
        "captop",
        "x",
        14,
    )
    u, v = 176.1, 238.4
    k.at(v, u, 9.0).tube([(5.2, -1.4), (6.6, 0), (5.2, 1.4)], "sticker", "z", 14)


# --- cage and what stays in it -------------------------------------------------------------------------------------------


def cage(m, arts):
    """Galvanised sheets round the boards, floor with guides, label strip, headers on the side sheet."""
    g = m["galv"]
    y1 = 583.0
    x0, x1 = lay.DIVIDER, lay.SIDE
    out = [
        geo.box("divider", (1.4, 443, 432), (x0, 361.5, 46), g, 0),
        geo.prism("sidesheet", [(170, 128), (y1, 128), (y1, 484), (164, 484)], "x", x1, x1 + 1.2, g),
        geo.box("cagefloor", (x1 - x0, 392, 1.4), ((x0 + x1) / 2, 384, 170.4), g, 0),
        geo.box("cagefront", (x1 - 4, 1.4, 24), (x1 / 2 + 2, 187.4, 150), g, 0),
        geo.box("cagelip", (x1 - 4, 9, 1.4), (x1 / 2 + 2, 192, 173.2), g, 0),
        geo.box("sideflange", (1.4, 392, 22), (x1 + 2.0, 384, 128), g, 0),
        geo.box("shelf", (x1 - x0 - 4, 456, 1.4), ((x0 + x1) / 2, 358, 121), g, 0),
        geo.box("shelflip", (x1 - x0 - 4, 1.4, 12), ((x0 + x1) / 2, 130.6, 109.4), g, 0),
        geo.box("topfront", (x1 - x0, 14, 1.4), ((x0 + x1) / 2, 214, 487.4), g, 0),
        geo.box("toprear", (x1 - x0, 14, 1.4), ((x0 + x1) / 2, 556, 487.4), g, 0),
    ]
    tiled(out)
    k = Set(arts["in_uv"], arts["in"])
    for x in lay.SLOT.values():
        c = x + lay.THICK / 2
        for s in (-1, 1):
            k.at(c + s * 2.2, 380).box(1.8, 370, 3.6, "natural", z=171.9)
            k.at(c + s * 2.2, 385).box(1.8, 360, 9.8, "guide", z=477.4)
    f = 186.6
    k.at().quad([(0.5, f, 152), (157.5, f, 152), (157.5, f, 166), (0.5, f, 166)], "strip")
    k.quad([(4, 132, 122.55), (124, 132, 122.55), (124, 166, 122.55), (4, 166, 122.55)], "hot")
    for x in (5.0, 153.0):
        k.at(x, 186.6, 170.4, rx=90).screw(2.8)
    for y in (200, 390, 570):
        k.at(x1 + 2.8, y, 139, ry=90).screw(2.8)
    for y, z in lay.HEADERS:
        k.at(x1 + 1.2, y, z, ry=90)  # its x points down, its y back
        k.box(80, 11, 5.0, "latchgrey", z=0)
        for s in (-1, 1):
            k.box(5, 11, 13.0, "latchgrey", x=s * 38, z=0)
            k.box(7, 7, 3.0, "latchgrey", x=s * 39.6, z=13.0)
    return [*out, k.make("bits_cage", m["bits"])]


def strip(k, pts, wide, width, rect, t=1.0):
    """Flat cable through `pts`; `wide` is the direction across it, one for all points or one for each."""
    k.at()
    p = [Vector(q) for q in pts]
    w = [Vector(q).normalized() for q in (wide if isinstance(wide[0], (tuple, list)) else [wide] * len(p))]
    u0, v0, u1, v1 = k.rects[rect][0]
    rows = []
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        nrm = d.cross(w[i]).normalized() * t / 2
        e = w[i] * (width[i] if isinstance(width, (list, tuple)) else width) / 2
        rows.append(k._add([q - e + nrm, q + e + nrm, q + e - nrm, q - e - nrm]))
    ua, ub = u0 + (u1 - u0) * 0.02, u0 + (u1 - u0) * 0.98
    for a, b in zip(rows, rows[1:], strict=False):
        k.poly([b, b + 1, a + 1, a], [(ub, v1), (ub, v0), (ua, v0), (ua, v1)])
        k.poly([a + 2, b + 2, b + 3, a + 3], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
        k.poly([a + 3, b + 3, b, a], "ribbongrey")
        k.poly([b + 1, b + 2, a + 2, a + 1], "ribbongrey")
    for r, flip in ((rows[0], -1), (rows[-1], 1)):
        k.poly([r, r + 3, r + 2, r + 1][::flip], "ribbongrey")


def arc(c, r, a0, a1, n=6):
    """Points of a bend in a plane: (first, second) coordinates."""
    return [
        (
            c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


def header_plug(k, y, z):
    """Ribbon plug seated in a latched header of the side sheet."""
    k.at(lay.SIDE + 6.4, y, z, ry=90).box(66, 9, 7.0, "latchgrey", z=0)
    k.box(66, 6, 2.4, "ribbongrey", z=7.0)


def io_cables(m, arts):
    """The two cables from the front of the I/O board round the side sheet, JA above JB."""
    k = Set(arts["in_uv"], arts["in"])
    x = lay.SLOT["iob"] + lay.THICK / 2
    y = lay.FRONT
    for (jack, u, _), (hy, hz), rect in zip(lay.JACKS["iob"][::-1], lay.HEADERS[:2], ("ja", "jb"), strict=True):
        z = lay.BASE + u
        for s in (-1, 1):  # two halves of the edge connector, the board between them
            k.at(x + s * 3.0, y + 1.0, z).box(3.9, 16, 68, "ribbongrey", z=-34)
        k.at(x, y - 8.6, z).box(9.8, 3.0, 68, "ribbongrey", z=-34)
        k.at().quad(
            [
                (x - 4, y - 10.2, z - 31),
                (x + 4, y - 10.2, z - 31),
                (x + 4, y - 10.2, z + 31),
                (x - 4, y - 10.2, z + 31),
            ],
            rect,
        )
        outer = lay.SIDE + 16.2
        path = [
            (x + 5.0, y - 9),
            (x + 14, y - 11),
            (x + 32, y - 17),
            (outer - 18, y - 24),
            *arc((outer - 12.5, y - 16), 9, -70, 0),
            (outer - 2.5, y - 8),
            (outer + 1.5, y + 18),
            (outer, y + 38),
            (outer, hy + 2),
        ]
        n = len(path)
        pts = [(a, b, z + (hz - z) * i / (n - 1)) for i, (a, b) in enumerate(path)]
        fold = len(path) - 3  # the slanted crease behind the bend
        wide = [(0, -25, 63.5) if i == fold else (0, 0, 1) for i in range(n)]
        strip(k, pts, wide, [math.hypot(25, 63.5) if i == fold else 63.5 for i in range(n)], "ribbonred")
        header_plug(k, hy, hz)
    return [k.make("bits_io", m["bits"])]


def floppy_cable(m, arts):
    """From the upper rear header over the edge of the side sheet, flat above the cage, folded forward and up to the drive."""
    k = Set(arts["in_uv"], arts["in"])
    y, z = lay.HEADERS[2]
    x = lay.SIDE + 15.6
    header_plug(k, y, z)
    path = [(x, z - 30), (x, 474), *arc((x - 16, 475), 16, 0, 90, 5), (120, 491), (38, 491)]
    strip(k, [(a, y, b) for a, b in path], (0, 1, 0), 63.5, "ribbon")
    up = [(y + 32, 492.3), (393, 492.3), *arc((387, 502), 9.7, -90, -180, 5), (377.3, 544)]
    strip(k, [(70, a, b) for a, b in up], (1, 0, 0), 63.5, "ribbon")
    k.at(70, 372.6, 536).box(68, 8.0, 12, "ribbongrey", z=-6)
    # supply lead of the drive with its small white plug
    k.at(20, 376, 560).box(20, 12, 9, "molex", z=-4.5, floor=True)
    k.at()
    for i, c in enumerate(("worange", "wgrey", "wyellow", "wgreen")):
        dx = 13 + i * 4.6
        inside.cable(
            k,
            [
                (dx, 381, 560),
                (dx - 2, 396, 556),
                (dx - 18, 403, 540 + i * 3),
                (-60, 404, 527 + i * 3),
                (-128, 404, 524 + i * 3),
            ],
            1.3,
            c,
            5,
            4,
        )
    return [k.make("bits_floppycable", m["bits"])]


FLAP = (lay.SIDE + 1.6, 56.4)  # x, z of the line where the disk cable is folded down


def disk_cable(m, arts):
    """Upright run of the disk cable, from the lower rear header down to the edge of the frame."""
    k = Set(arts["in_uv"], arts["in"])
    y, z = lay.HEADERS[3]
    x = lay.SIDE + 15.6
    header_plug(k, y, z)
    path = [(x, z + 30), (x, 80), *arc((x - 14, FLAP[1] + 14), 14, 0, -90, 5)]
    strip(k, [(a, y, b) for a, b in path], (0, 1, 0), 63.5, "ribbon")
    return [k.make("bits_diskcable", m["bits"])]


def disk_plug(m, arts):
    """The rest of it: over the rail, along the floor under the power supply and the disk, folded to the rear and up to its plug."""
    k = Set(arts["in_uv"], arts["in"])
    y, low, zc = lay.HEADERS[3][0], 42.6, lay.DISK_TOP - 302.5
    a = [(FLAP[0], FLAP[1]), (146, FLAP[1]), (141, 54), (139.4, 48), (137, 43.6), (131, low), (0, low), (-132, low)]
    strip(k, [(p, y, q) for p, q in a], (0, 1, 0), 63.5, "ribbon")
    b = [
        (-100, y - 32, low + 1.3),
        (-100, 590, low + 1.3),
        (-100, 601, low + 3),
        (-101, 605.6, low + 10),
        (-104, 606.4, 78),
        (-114, 606.4, 106),
        (-127, 606, 136),
        (-137, 605.4, zc - 8),
        (-137.4, 602, zc),
    ]
    wide = [
        (1, 0, 0),
        (1, 0, 0),
        (1, 0, 0),
        (1, 0, 0),
        (1, 0, 0.15),
        (0.8, 0, 0.6),
        (0.35, 0, 0.94),
        (0, 0, 1),
        (0, 0, 1),
    ]
    strip(k, b, wide, 63.5, "ribbon")
    k.at(-137.4, 598.6, zc).box(8.0, 7.6, 74, "white", z=-37, floor=True)
    return [k.make("bits_diskplug", m["bits"])]


def backplane(m, arts, closed):
    """The closed model's board grown to its full height, with sockets in front and wire pins behind."""
    k = Set(arts["in_uv"], arts["in"])
    face = rear.BOARD
    for x in lay.SLOT.values():
        c = x + lay.THICK / 2
        for mid, n in lay.BACK_GROUPS:
            z = lay.BASE + mid
            for s in (-1, 1):
                k.at(c + s * 3.0, 578.2, z).box(3.8, 15.4, 136, "slot", z=-68)
                k.at(c, 578.2, z).box(9.8, 15.4, 3.0, "slot", z=65.4 if s > 0 else -68.4)
            for i in range(n):
                q = z + (i - (n - 1) / 2) * 2.54
                for s in (-1, 1):
                    p = c + s * 2.6
                    b = k.at()._add(
                        [(p - 1.0, face, q - 0.9), (p + 1.0, face, q - 0.9), (p, face, q + 1.1), (p, face + 15, q)]
                    )
                    for t in ((0, 1, 3), (1, 2, 3), (2, 0, 3)):
                        k.poly([b + t[0], b + t[1], b + t[2]][::-1], "wirepin")
    for x in lay.STUDS:
        k.at(x, face, lay.BASE + 151, rx=-90).tube(
            [(4.4, 0), (4.4, 1.6), (2.4, 1.6), (2.4, 5.0), (1.9, 5.4)], "tin", "z", 12
        )
    for x, z in ((161, 482), (100, 484), (-13, 482), (-12, 320), (160, 310), (162, 60), (-12, 60)):
        k.at(x, face, z, rx=-90).screw(2.6)
    x0, x1 = rear.X0 - 183.5, rear.X0 + 0.5
    k.at(rear.X0 - 91.5, face - 1.1, 54).box(184, 2.0, 436, "boardgreen", floor=True)
    b = Set({}, {}, (-1, 0, 0), (0, 0, 1), (0, 1, 0), (0, face + 0.06, 0))
    r = arts["in_boards"]["rear_field"]
    b.quad([(-x1, 188, 0), (-x0, 188, 0), (-x0, 490, 0), (-x1, 490, 0)], r)
    return [*closed, k.make("bits_backplane", m["bits"]), b.make("bits_field", m["boards"])]


def supply(m, arts):
    """Black perforated box under the cage; no picture shows its inside."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    box = geo.box("psubox", (w, d, h), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["perf"], 0)
    tiled([box])
    k = Set(arts["in_uv"], arts["in"])
    for z in (z0, z1 - 3):
        k.at((x0 + x1) / 2, y0, z).box(w + 0.8, 5, 3.4, "boxblack", floor=True)
        k.at((x0 + x1) / 2, y1, z).box(w + 0.8, 5, 3.4, "boxblack", floor=True)
    for x in (x0, x1):
        for z in (z0, z1 - 3):
            k.at(x, (y0 + y1) / 2, z).box(5, d, 3.4, "boxblack", floor=True)
        k.at(x, y0, z0).box(5, 5, h, "boxblack")
    k.at(x1 + 1.6, 500, 78).box(5, 40, 20, "molex", z=-10, floor=True)
    k.at()
    for i, c in enumerate(("worange", "worange", "worange", "purple", "wgreen", "wyellow", "worange")):
        y = 484 + i * 5.2
        inside.cable(
            k,
            [
                (x1 + 4, y, 78),
                (x1 + 14, y - 2, 76),
                (x1 + 17, y - 14 - i, 66),
                (x1 + 13, y - 36 - i * 2, 70 + (i % 2) * 3.4),
                (x1 + 8, y - 70, 72 + (i % 2) * 3.4),
            ],
            1.5,
            c,
            5,
            4,
        )
    k.at(x1 + 7, 398 + 17, 55).box(9, 30, 11, "molex", z=13, floor=True)
    return [box, k.make("bits_psu", m["bits"])]
