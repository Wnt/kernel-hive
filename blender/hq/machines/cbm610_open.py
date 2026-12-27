"""The Commodore CBM 610 opened: the upper half swings back on its rear edge with the hood, the keyboard, the power supply and the
speaker in it, as in the photos of two opened 610s; then these come out, the main board (it has to slide
forward first: its sockets reach through the connector panel), the panel and the large chips.
Case, keys and connector faces are the closed machine's own objects (`openable.closed`). Board: cbm610_board.py; places:
cbm610_layout.py; pictures: cbm610_inart.py; sources: cbm610.sources.md, "Inside".
ESTIMATE: depth of the power supply and the speaker, posts inside the case, lengths of the screws. The power supply stays closed:
no photo shows the inside of the 220 V one."""

import math

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import cbm610_board as pcb
from machines import cbm610_case as case
from machines import cbm610_inart as pictures
from machines import cbm610_keys as keys
from machines import cbm610_layout as lay
from machines import cbm610_rear as rear
from machines import place

try:
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bpy = None

SWING = -100  # degrees; the closed model's own panel hinge stops at 75
KEY_WIRES = "#e8e4da #6a4a34 #d8d4c8 #b0563a #e8b428 #c02832 #e46a28 #2a9a58 #2f62b4 #6b4a9a #8a8a8a #f0ece0 #d86a80 #e8b428 #7a4a30 #c8242e #e46a28 #d8c23a #2a9a58 #2f62b4 #7a5aa8 #9a9a98 #f0ece0 #202022 #7a4a30".split()


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Remove the objects with these names from the list and return them."""
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "tray", "band", "void", "plate", "panel")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.42, 0, "cbm610_board"), ("under", 0.36, 0, "cbm610_under"), ("bits", 0.46, 0, "cbm610_inside"), ("tinbits", 0.34, 0.75, "cbm610_inside"))}  # fmt: skip
    keep["bare"] = pl.material("bare", "#8e8e88", 0.5, 0.3)  # inner face of the connector panel, not painted
    keep["paint"] = pl.material("paint", "#a2a5a3", 0.62, 0.12)  # conductive paint inside both halves
    return keep | sheet


def paint_inside(obs, m, centre):
    """The faces that look into the case get the grey paint: they look at `centre` and nothing stands right before them,
    as it does at the walls of the slots."""
    c = Vector(centre)
    for o in obs:
        me, w = o.data, o.matrix_world
        tree = BVHTree.FromPolygons([w @ v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
        me.calc_loop_triangles()
        big = {}  # the largest triangle of each face: the middle of a face with holes may lie in a hole
        for t in me.loop_triangles:
            if t.area > big.get(t.polygon_index, (0,))[0]:
                big[t.polygon_index] = (t.area, t.center.copy())
        inner = []
        for f in me.polygons:
            p, n = w @ big.get(f.index, (0, f.center))[1], (w.to_3x3() @ f.normal).normalized()
            hit = tree.ray_cast(p + n * 0.05, n, 8)[0]
            if n.dot(p - c) < -1 and (hit is None or abs(n.z) > 0.7 or abs(p.x) > 180 or f.area > 400):
                inner.append(f)
        if inner:
            me.materials.append(m["paint"])
            for f in inner:
                f.material_index = len(me.materials) - 1


def down(k, name, w, d, x, y, z):
    """Printed face that looks down; its text reads right when the upper half stands open."""
    k.quad(
        [(x - w / 2, y + d / 2, z), (x + w / 2, y + d / 2, z), (x + w / 2, y - d / 2, z), (x - w / 2, y - d / 2, z)],
        name,
    )


def head(k, x, y, z, r=3.4, col="steel"):
    """Cross-head screw that looks down, its head from z to z - 2."""
    k.at(x, y, z).tube([(r * 0.62, -2.0), (r, -1.0), (r, 0.0)], col, "z", 12)
    for w, d in ((r * 1.05, 0.7), (0.7, r * 1.05)):
        k.box(w, d, 0.03, "void", z=-2.04, floor=True)


# --- upper half -------------------------------------------------------------------------------------


def upper(m, uv, rects, obs, plain):
    paint_inside([o for o in obs if o.type == "MESH" and m["case"].name in o.data.materials], m, (0, 0, 30))
    new = []
    for x, y in ((195, -172), (-195, -172), (0, -179)):  # threaded posts for the case screws
        z0, z1 = case.seam(y) + 0.6, case.deck(y - 5) - (4.2 if x else 1.6)
        new += [
            geo.cylinder("post", 5.0, z0, z1, "z", m["paint"], (x, y), 18),
            geo.cylinder("hole", 1.7, z0 - 0.04, z0 + 0.1, "z", m["void"], (x, y), 12),
        ]
    for x in (-150, 4, 160):  # tabs that hold the hood behind the keyboard
        new.append(geo.box("tab", (13, 13, 3), (x, 8.6, 66.4), m["paint"], 0.4, 1))
    for s in (-1, 1):  # blocks beside the connector panel
        new.append(geo.box("block", (15, 24, 14), (s * 199, 150, 46), m["paint"], 0.8, 1))
    plain(new)
    k = Kit(uv, rects)
    for x in (-150, 4, 160):
        head(k, x, 8.6, 66.3, 3.4, "phenoledge")
    for s in (-1, 1):
        k.at(s * 199, 150, 45.96).tube([(2.6, 0), (2.6, 0.5)], "brass", "z", 12)
    for i in range(8):
        k.at()
        down(k, "meshunder", 48, 61, -192 + 48 * (i + 0.5), 111.8, 91.15)
    k.at(149.5, 5.6, 76).tube([(4.6, 0), (4.6, 12)], "black", "y", 14)  # holder of the red lamp
    return [*obs, *new, k.make("bits_upper", m["bits"])]


def keyboard(m, uv, rects, obs):
    """The closed model's caps on their switches, the black steel plate and the brown board under it."""
    for o in take(obs, "keyplate_steel"):
        bpy.data.objects.remove(o)
    k = Kit(uv, rects)
    for q in keys.key_list():
        k.at(q["x"] + q["w"] / 2, -q["v"] - q["h"] / 2, lay.KB_Z[0] + 1.2)
        k.box(14.4, 14.4, 2.6, "socket", taper=0.7)
        k.box(6.0, 6.0, 8.0, "socket", z=2.6)
    x0, x1, y0, y1 = lay.KB_PLATE
    box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    plate = pcb.slab(
        "bits_kbplate",
        box,
        lay.KB_Z[0],
        lay.KB_Z[0] + 1.2,
        [],
        m,
        ("bits", "bits"),
        lambda *_: uv["blackplate"],
        uv["blackplate"],
    )
    a0, a1, b0, b1 = lay.KB_BOARD
    r = rects["kbback"][0]

    def at(x, y, side):
        return (
            (r[0] + (r[2] - r[0]) * (x - a0) / (a1 - a0), r[1] + (r[3] - r[1]) * (y - b0) / (b1 - b0))
            if side
            else uv["phenol"]
        )

    brown = pcb.slab(
        "bits_kbboard",
        [(a0, b0), (a1, b0), (a1, b1), (a0, b1)],
        lay.KB_Z[1],
        lay.KB_Z[1] + 1.6,
        [],
        m,
        ("bits", "bits"),
        at,
        uv["phenoledge"],
    )
    for x in (-150, -50, 50, 150):  # spacers between plate and board
        k.at(x, -70, lay.KB_Z[1] + 1.6).box(8, 100, lay.KB_Z[0] - lay.KB_Z[1] - 1.6, "phenoledge")
    for x, y in lay.KB_SMALL:
        k.at(x, y, lay.KB_Z[1]).tube([(0.9, -1.0), (1.9, -0.6), (1.9, 0)], "brass", "z", 8)
    n = len(KEY_WIRES)
    xa, xb = lay.KB_LEAD
    for i in range(n):  # the first bit of the lead, gathered to the left as in the photos
        x = xa + (xb - xa) * i / (n - 1)
        k.at().wire(
            [
                (x, -15, lay.KB_Z[1] + 0.2),
                (x - 0.5, -13.6, lay.KB_Z[1] - 2.2),
                (lead_at(i), -9.4, lay.KB_Z[1] - 2.8 - 0.9 * (i % 3)),
            ],
            0.55,
            "wire%d" % i,
        )
    k.at((lead_at(0) + lead_at(n - 1)) / 2, -9.8, lay.KB_Z[1] - 6.0).box(n * 1.2 + 2, 2.2, 4.6, "void", floor=True)
    return [*obs, *(case.on_deck(o) for o in (plate, brown, k.make("bits_kbworks", m["bits"])))]


def lead_at(i):
    return -128.0 + (i - (len(KEY_WIRES) - 1) / 2) * 1.2


def keyboard_screws(m, uv):
    k = Kit(uv)
    for x, y in lay.KB_SCREWS:
        head(k, x, y, lay.KB_Z[0] - 0.05)
        k.at(x, y, lay.KB_Z[0]).tube([(1.3, 0), (1.3, 6.4)], "steel", "z", 8)
    return [case.on_deck(k.make("bits_kbscrews", m["tinbits"]))]


# --- power supply and speaker -------------------------------------------------------------------------


def supply(m, uv, rects):
    """Long aluminium box, open side up; its cover looks down and has an eight-sided window at the transformer."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    r = rects["psu"][0]

    def at(x, y, side):
        return r[0] + (r[2] - r[0]) * (x - x0) / (x1 - x0), r[1] + (r[3] - r[1]) * (y - y0) / (y1 - y0)

    cover = pcb.slab(
        "bits_psucover",
        [(x0, y0), (x1 - 6, y0), (x1 - 6, y1), (x0, y1)],
        z0,
        z0 + 1.2,
        [],
        m,
        ("tinbits", "tinbits"),
        at,
        uv["alu"],
    )
    wx, wy, a, b, c = 8.0, (y0 + y1) / 2, 28.0, 34.0, 10.0
    window = [
        (wx - a, wy - b + c),
        (wx - a + c, wy - b),
        (wx + a - c, wy - b),
        (wx + a, wy - b + c),
        (wx + a, wy + b - c),
        (wx + a - c, wy + b),
        (wx - a + c, wy + b),
        (wx - a, wy + b - c),
    ]
    geo.cut(cover, [geo.prism("t", window, "z", z0 - 3, z0 + 5, None)], m["tinbits"])
    for f in cover.data.polygons:  # the faces the cut made
        if abs(f.normal.z) < 0.5:
            f.material_index = 1
            for li in f.loop_indices:
                cover.data.uv_layers["art"].data[li].uv = uv["alu"]
    k, h = Kit(uv, rects), z1 - z0 - 1.2
    dark = Kit(uv, rects)
    split = -24.0  # to the right of it the core of the transformer shows at the front
    k.at(0, 0, z0 + 1.2)
    k.box(split - x0, 1.2, h, "alu", (split + x0) / 2, y0 + 0.6)
    k.box(x1 - 6 - x0, 1.2, h, "alu", (x1 - 6 + x0) / 2, y1 - 0.6)
    k.box(1.2, y1 - y0 - 2.4, h, "alu", x0 + 0.6, wy)
    k.box(split - x0, y1 - y0 - 2.4, 1.0, "alu", (split + x0) / 2, wy, h - 1.0, floor=True)
    k.at(0, 0, z0 - 0.6).box(6.0, y1 - y0 + 3, z1 - z0 + 0.6, "steel", x1 - 3, wy, floor=True)  # end bracket
    for i in range(7):  # vent holes near the edge
        dark.at(x0 + 34 + 17 * i, y0 - 0.02, z0 + 9.0).tube([(3.1, -0.02), (3.1, 0.0)], "void", "y", 14)
    dark.at(8.0, wy, z0 + 7.0).box(60.0, y1 - y0 - 3.0, h - 7.4, "core", floor=True)
    dark.at(8.0, y0 + 3.0, z0 + 7.0).box(60.0, 3.0, h - 7.4, "core", floor=True)
    for i in range(9):  # laminations
        dark.at(8.0, y0 + 1.46, z0 + 8.5 + 2.9 * i).box(60.0, 0.05, 0.5, "black", floor=True)
    dark.at(9.0, wy, z0 - 1.6).box(38.0, 56.0, 14.0, "coilwrap", taper=-1.0, floor=True)
    dark.at()
    down(dark, "windings", 38.0, 56.0, 9.0, wy, z0 - 1.62)
    dark.at(-22.0, wy, z0 + 2.0).box(5.0, 50.0, 8.0, "void", floor=True)
    for x, y in ((x0 + 8, y0 + 7), (x0 + 8, y1 - 8), (x1 - 3, y0 + 6), (x1 - 3, y1 - 6)):
        head(k, x, y, z0 - (0.65 if x > 0 else 0.05), 3.6)
    for y in (y0 + 8, y1 - 10):
        head(k, -29.5, y, z0 - 0.05, 2.2)
    k.at(-29.5, wy, z0 - 0.9).box(3.4, 46.0, 1.0, "alu", taper=-0.8, floor=True)  # pressed rib
    for i in range(6):  # stubs of the output lead at the left end
        dark.at(x0 - 0.4, y0 + 24 + i * 1.8, z0 + 14).tube(
            [(0.9, -3.0), (0.9, 1.0)], ("w_yellow", "w_yellow", "w_blue", "w_blue", "orangeplug", "orangeplug")[i], "x", 6
        )
    return [cover, k.make("bits_psu", m["tinbits"]), dark.make("bits_psuparts", m["bits"])]


def speaker(m, uv, rects):
    x, y, z = lay.SPEAKER
    k = Kit(uv, rects)
    k.at(x, y, z).box(50.0, 64.0, 1.0, "grey", floor=True)
    for s in (-1, 1):  # the bent tongues that hold the basket
        k.at(x, y + s * 27.4, z - 2.4).box(26.0, 2.2, 2.4, "grey", floor=True)
        k.at(x + s * 21, y - 29.4, z).tube([(2.0, -0.02), (2.0, 0)], "void", "z", 10)
    k.at(x, y, z).tube([(17.0, -9.0), (19.0, -8.6), (24.6, -1.4), (25.0, -1.0), (25.0, -0.05)], "khaki", "z", 28)
    for i in range(4):  # windows of the basket
        k.at(x, y, z - 5.2, 45 + 90 * i, 0).box(5.4, 17.0, 6.2, "paper", 20.6, 0, -3.1, taper=0.0, floor=True)
    k.at(x, y, z).tube([(16.2, -20.0), (17.0, -19.2), (17.0, -9.0)], "grey", "z", 28)
    k.tube([(15.2, -21.2), (15.9, -20.8), (15.9, -20.0)], "khaki", "z", 28)
    u0, v0, u1, v1 = rects["magnet"][0]
    ring = [(math.cos(math.tau * i / 28), math.sin(math.tau * i / 28)) for i in range(28)]
    n = k.at(x, y, z - 21.26)._add([(15.0 * a, -15.0 * b, 0) for a, b in ring])
    k.poly(
        [n + i for i in range(28)],
        [((u0 + u1) / 2 + (u1 - u0) / 2 * a * 0.96, (v0 + v1) / 2 + (v1 - v0) / 2 * b * 0.96) for a, b in ring],
    )
    k.at(x + 21, y + 3, z - 7).box(3.0, 9.0, 1.0, "phenol", floor=True)
    return [k.make("bits_speaker", m["bits"])]


# --- lower half -----------------------------------------------------------------------------------------


def lower(m, obs, plain):
    """Posts for the board; the parting strip and the feet stay with the tray."""
    paint_inside([o for o in obs if stem(o) == "shell_tray"], m, (0, 0, 34))
    new = []
    for u, v in lay.SCREWS[2:]:  # the two at the rear stand on the lip of the connector panel
        x, y = lay.X(u), lay.Y(v)
        new += [
            geo.cylinder("post", 4.4, 2.4, lay.Z0 - 0.05, "z", m["paint"], (x, y), 18),
            geo.cylinder("hole", 1.6, lay.Z0 - 0.08, lay.Z0 - 0.02, "z", m["void"], (x, y), 12),
        ]
    for s in (-1, 1):  # the blocks of the upper half come down on these
        new += [
            geo.cylinder("post", 6.4, 2.4, 45.4, "z", m["paint"], (s * 199, 150), 20),
            geo.cylinder("hole", 2.2, 45.36, 45.44, "z", m["void"], (s * 199, 150), 12),
        ]
    for x in (-120, 0, 120):
        new.append(geo.box("rib", (1.8, 150, 3.0), (x, 55, 2.4), m["paint"], 0))
    plain(new)
    return [*obs, *new]


def card(m, plain):
    x0, x1, y0, y1, z = lay.CARD
    o = geo.box("card", (x1 - x0, y1 - y0, 0.6), ((x0 + x1) / 2, (y0 + y1) / 2, z), m["case"], 0)
    geo.cut(o, [geo.cylinder("t", 5.6, z - 2, z + 3, "z", None, (lay.X(u), lay.Y(v)), 20) for u, v in lay.SCREWS[2:]])
    plain([o])
    return [o]


def panel(m, uv, rects, obs, plain):
    """The bent connector plate with what is screwed to it, and the leads between those parts."""
    sheet = next(o for o in obs if stem(o) == "panel")
    geo.cut(sheet, [geo.cylinder("t", 7.9, rear.Y - 4, rear.Y + 4, "y", None, rear.DIN_AT, 28)])
    for o in obs:
        if stem(o) in ("panel", "panellip"):
            o.data.materials.append(m["bare"])
            for f in o.data.polygons:
                if f.normal.y < -0.9 or (stem(o) == "panellip" and f.normal.z > 0.9):
                    f.material_index = len(o.data.materials) - 1
    k, t, yy = Kit(uv, rects), Kit(uv, rects), rear.Y - 1.2
    x, z = rear.IEC_AT
    k.at(x, yy - 9.6, z).box(29.0, 19.2, 21.0, "black", z=-10.5, taper=1.0, floor=True)
    tabs = [(x + dx, yy - 19.2, z + dz) for dx, dz in ((-7, 3.0), (7, 3.0), (0, -3.6))]
    for a, b, c in tabs:
        t.at(a, b - 3.6, c).box(4.0, 7.4, 0.8, "steel", z=-0.4, floor=True)
    k.at(-104.4, yy - 8.0, 39.8).box(26.0, 16.0, 11.4, "black", z=-5.7, floor=True)
    for q in (-6, 6):
        t.at(-104.4 + q, yy - 19.0, 39.8).box(0.8, 6.4, 4.4, "steel", z=-2.2, floor=True)
    k.at(-131.4, yy, 39.6).tube(
        [(3.4, -31), (5.4, -30), (5.4, -8), (7.4, -7.6), (7.4, -4), (6.0, -3.6), (6.0, 0)], "black", "y", 18
    )
    t.at(-131.4, yy - 33.5, 39.6).box(3.6, 6.0, 0.8, "steel", z=-0.4, floor=True)
    fx, fy, fz = -8.0, yy - 11.4, 42.4  # mains filter
    t.at(fx, fy, fz).tube([(9.2, -29), (10.0, -28.2), (10.0, 28.2), (9.2, 29)], "tin", "x", 24)
    t.at(fx, yy - 0.8, fz).box(22.0, 1.4, 5.0, "tin", z=-2.5, floor=True)
    for u, v in lay.SCREWS[:2]:  # posts for the rear edge of the board
        t.at(lay.X(u), lay.Y(v), 0).tube([(3.4, 0.12), (3.4, lay.Z0 - 0.05)], "steel", "z", 14)
    k.at(rear.RCA_AT[0], yy, rear.RCA_AT[1]).tube([(2.2, -12), (4.4, -11), (4.4, 0)], "black", "y", 14)
    k.at(175.6, yy, 44.6).tube([(3.0, -17), (5.4, -16), (5.4, 0)], "black", "y", 16)
    t.at(54.0, yy - 5.6, 50.4).box(12.0, 11.2, 1.0, "steel", floor=True)  # earth tab
    t.at(54.0, yy - 6.0, 51.4).screw(2.8, 0.05, 1.8)
    k.at(0, yy - 0.06, 0)
    k.quad([(80.0, 0, 44.0), (92.0, 0, 44.0), (92.0, 0, 56.0), (80.0, 0, 56.0)], "earth")
    way = lambda *q: k.at().wire(q[0], 0.95, q[1], 6)  # noqa: E731
    way([(-131.4, yy - 36, 39.6), (-128, yy - 40, 36), (-116, yy - 36, 34), (-110.4, yy - 21, 39.8)], "w_black")
    way([(-98.4, yy - 21, 39.8), (-90, yy - 30, 36), (-74, yy - 31, 40), (x - 7, yy - 25, z + 3.0)], "w_black")
    for i, (a, b, c) in enumerate(tabs[:2]):
        way(
            [
                (a, b - 7, c),
                (a + 3, b - 9.4, c - 6),
                (a + 12, b - 9.4, 37 - i),
                (-44 + 3 * i, b - 8, 37 - i),
                (-41 + 2 * i, fy - 1, fz - 4 + 6 * i),
                (fx - 28.8, fy, fz - 3 + 6 * i),
            ],
            "lightblue",
        )
    a, b, c = tabs[2]
    way(
        [
            (a, b - 7, c),
            (a + 4, b - 10, 37.5),
            (-28, b - 14, 37.5),
            (10, b - 16, 38),
            (36, b - 6, 48),
            (50, yy - 11, 52),
            (53, yy - 7, 52.0),
        ],
        "w_green",
    )
    plain([])
    return [*obs, k.make("bits_panel", m["bits"]), t.make("bits_paneltin", m["tinbits"])]


# --- plugs ------------------------------------------------------------------------------------------------


def plugs(m, uv, rects):
    """{part id: objects} for the five plugs that come off the board."""
    out = {}
    u, v, n = lay.P10
    k = Kit(uv, rects).at(lay.X(u), lay.Y(v) - (n - 1) * 1.27, lay.ZB)
    k.box(6.0, n * 2.54 + 1.4, 14.0, "black", z=2.7, floor=True)
    for i in range(n):
        k.at(lay.X(u) + 3.02, lay.Y(v + 10 * i), lay.ZB + 9.0).box(0.06, 1.7, 4.4, "void", floor=True)
    out["plug_keyboard"] = k
    a, b, c, d = lay.J5
    x, y = (lay.X(a) + lay.X(b)) / 2, (lay.Y(c) + lay.Y(d)) / 2
    k = Kit(uv, rects).at(x, y, lay.ZB)
    k.box(14.6, 25.4, 10.0, "orangeplug", z=9.2, taper=0.3, floor=True)
    k.box(18.6, 26.6, 8.0, "orangeplug", x=-1.4, z=19.2, taper=0.5, floor=True)
    k.box(3.0, 8.0, 13.0, "orangeplug", x=8.4, y=2.0, z=10.0, taper=0.4, floor=True)
    for i in range(6):
        k.at(x - 1.4 + (4.3 if i % 2 else -4.3), y + (i // 2 - 1) * 8.0, lay.ZB + 27.2).tube(
            [(2.7, 0), (2.7, 0.06)], "void", "z", 14
        )
    out["plug_power"] = k
    x, y = lay.X(lay.J9[0]), lay.Y(lay.J9[1])
    out["plug_speaker"] = Kit(uv, rects).at(x, y, lay.ZB)
    out["plug_speaker"].box(6.2, 4.4, 8.4, "black", z=2.7, floor=True)
    out["plug_reset"] = Kit(uv, rects).at(lay.X(lay.J7[0]), lay.Y(lay.J7[1]), lay.ZB)
    out["plug_reset"].box(6.2, 4.2, 11.0, "black", z=2.7, floor=True)
    x, y = lay.X(sum(lay.J6[:2]) / 2), lay.Y(sum(lay.J6[2:]) / 2)
    out["plug_lamp"] = Kit(uv, rects).at(x, y, lay.ZB)
    out["plug_lamp"].box(8.4, 4.4, 11.0, "black", z=2.7, floor=True)
    return out


def wires(home):
    """Loose leads, drawn by the player from part to part."""
    H = lambda x, y, z: (x + home[0], y + home[1], z + home[2])  # noqa: E731
    u, v, n = lay.P10
    s, c = math.sin(math.radians(case.SLOPE)), math.cos(math.radians(case.SLOPE))
    yk, zk = -9.4, lay.KB_Z[1] - 3.7
    kb = (-128.0, case.DECK0[0] + yk * c - zk * s, case.DECK0[1] + yk * s + zk * c)
    x5, y5 = (lay.X(lay.J5[0]) + lay.X(lay.J5[1])) / 2 - 1.4, (lay.Y(lay.J5[2]) + lay.Y(lay.J5[3])) / 2
    x0, _, y0, _, z0, _ = lay.PSU
    sx, sy, sz = lay.SPEAKER
    j6, j9 = (lay.X(sum(lay.J6[:2]) / 2), lay.Y(sum(lay.J6[2:]) / 2)), (lay.X(lay.J9[0]), lay.Y(lay.J9[1]))
    top = lay.ZB + 13.6  # of the plugs of lamp and reset button
    pair = ["#c4242c", "#1c1c1e"]
    E = op.end
    return [
        {"wires": KEY_WIRES, "r": 0.72, "a": E("keyboard", H(*kb), (0, 0.8, -0.6), (1.2, 0, 0)), "b": E("plug_keyboard", H(lay.X(u) + 3.0, lay.Y(v) - (n - 1) * 1.27, lay.ZB + 11.0), (1, 0, 0.2), (0, -2.54, 0))},
        {"wires": ["#e6b428", "#e6b428", "#3a78c4", "#3a78c4", "#e0702a", "#e0702a"], "r": 1.15, "a": E("power_supply", H(x0 - 3.2, y0 + 28.5, z0 + 14), (-0.5, -0.8, -0.2), (0, 1.8, 0)), "b": E("plug_power", H(x5, y5, lay.ZB + 27.0), (0, 0.3, 1), (0, 3.6, 0))},
        {"wires": pair, "r": 0.7, "a": E("speaker", H(sx + 22.6, sy + 3, sz - 7.6), (0.8, 0.2, -0.4), (0, 4.4, 0)), "b": E("plug_speaker", H(*j9, top - 2.6), (0.3, 0, 1), (2.4, 0, 0))},
        {"wires": pair, "r": 0.7, "a": E("panel_top", H(149.5, 17.4, 76), (0, 0.8, -0.6), (3.0, 0, 0)), "b": E("plug_lamp", H(*j6, top), (0.2, 0, 1), (2.4, 0, 0))},
        {"wires": pair, "r": 0.7, "a": E("connector_panel", H(175.6, rear.Y - 18.0, 44.6), (0, -1, -0.3), (2.6, 0, 0)), "b": E("plug_reset", H(lay.X(lay.J7[0]), lay.Y(lay.J7[1]), top), (0, 0, 1), (2.4, 0, 0))},
        {"wires": ["#1c1c1e", "#1c1c1e"], "r": 0.8, "a": E("power_supply", H(-60, lay.PSU[3], z0 + 6), (0, 0.6, -0.8), (4, 0, 0)), "b": E("connector_panel", H(-36.6, rear.Y - 14, 47), (-0.4, -0.8, 0.4), (0, 0, 2.4))},
        {"wires": ["#9cba34"], "r": 1.4, "a": E("power_supply", H(x0 + 8, lay.PSU[3] - 8, z0 - 2.2), (0.3, 0, -1), (0, 0, 0)), "b": E("connector_panel", H(rear.IEC_AT[0], rear.Y - 27.4, 38.6), (-0.4, -1, -0.1), (0, 0, 0))},
    ]  # fmt: skip


# --- the whole ------------------------------------------------------------------------------------------------


def split_screws(m, uv, base):
    """The six screws of the underside: three hold the halves together, three the lip of the connector panel."""
    found = take(base, "screw", "cross")
    inlet = [o for o in found if max((o.matrix_world @ v.co).z for v in o.data.vertices) > 20]
    found = [o for o in found if o not in inlet]
    base += inlet  # the two of the mains inlet stay on the panel
    front = [o for o in found if sum(v.co.y for v in o.data.vertices) / len(o.data.vertices) < 0]
    out = []
    for heads, spots, ln in (
        (front, ((195, -172, 3.6), (-195, -172, 3.6), (0, -179, 3.8)), 13.0),
        ([o for o in found if o not in front], ((150, 151, -1.0), (-50, 151, -1.0), (-150, 151, -1.0)), 7.0),
    ):
        k = Kit(uv)
        for x, y, z in spots:
            k.at(x, y, z).tube(
                [(1.45 if i % 2 else 1.15, i * ln / 13) for i in range(13)] + [(0.3, ln + 1.2)], "steel", "z", 8
            )
        out.append([*heads, k.make("bits_shanks", m["tinbits"])])
    return out


def open_kit(a, arts):
    from machines import cbm610 as machine

    c, home = op.closed(machine.build(a, arts), "system", "keyboard"), machine.AT_PC
    base, top, caps = (place(c[n], tuple(-q for q in home)) for n in ("system", "panel_top", "panel_keyboard"))
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    for i, w in enumerate(KEY_WIRES):  # nearest patch for the short ends at the keyboard
        rgb = [int(w[j : j + 2], 16) for j in (1, 3, 5)]
        uv[f"wire{i}"] = uv[min(pictures.COLOURS, key=lambda n: math.dist(rgb, pictures.COLOURS[n]))]
    sw = {k: tuple(v) for k, v in arts["swatch"].items()}

    def plain(obs):
        swatch(obs, {"void": sw["void"]}, bpy.data.materials["deep"])

    case_screws, panel_screws = split_screws(m, uv, base)
    faces = take(base, "dflange", "dshell", "dface", "pin", "ear", "earhole", "dingroove", "dinface", "dinpins")
    tray = take(base, "shell_tray", "seamline", "foot", "p_warn")
    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    obs = {
        "base": lower(m, tray, plain), "screws_case": case_screws, "screws_panel": panel_screws, "panel_top": upper(m, uv, rects, top, plain),
        "keyboard": keyboard(m, uv, rects, caps), "screws_keyboard": keyboard_screws(m, uv), "power_supply": supply(m, uv, rects), "speaker": speaker(m, uv, rects),
        "connector_panel": panel(m, uv, rects, base, plain), "screws_board": pcb.screws(m, uv), "card": card(m, plain),
        "mainboard": [pcb.board(m, uv), *pcb.small_parts(m, uv, rects), *logic, *faces],
        **{n: [k.make("bits_" + n, m["bits"])] for n, k in plugs(m, uv, rects).items()}, **ic,
    }  # fmt: skip
    print("[hq] cbm610 left on the panel:", sorted({stem(o) for o in base}), flush=True)
    for g in obs.values():
        place(g, home)

    P, go = op.Part, op.move
    hx, hy, hz = home
    pivot, side = (hx, hy + 172, hz + 30), (1, 0, 0)
    swing = [go(2, (0, 6, 12), (0, 0.3)), op.hinge(2, pivot, side, SWING, (0.08, 1))]

    def up(z, a=0.0, b=1.0):
        return [go(8, (0, 0, z), (a, b))]

    M = "mainboard"
    parts = [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="Two fields of slots in the floor let cool air in under the board."),
        P("screws_case", "Case screws", obs["screws_case"], [go(1, (0, 0, -46), (0.3, 0.6)), go(1, (0, -48, 0), (0.55, 0.8)), go(1, (0, 0, 46), (0.75, 1))], note="Three under the front edge hold the two halves together."),
        P("screws_panel", "Panel screws", obs["screws_panel"], [go(1, (0, 0, -46), (0.3, 0.6)), go(1, (0, -371, 0), (0.55, 0.8)), go(1, (0, 0, 46), (0.75, 1))], note="They hold the connector panel to the base."),
        P("panel_top", "Upper case", obs["panel_top"], [*swing, go(4, (0, 120, 0), (0.5, 1))], ao=(2048, 2048), note="Under the slots lies a fine metal mesh."),
        P("keyboard", "Keyboard", obs["keyboard"], [*swing, go(4, (0, -150, 0), (0.15, 0.4)), go(4, (-440, 0, 0), (0.35, 0.75)), go(4, (0, 108, -8), (0.6, 1)), op.hinge(4, pivot, side, -SWING, (0.6, 1))], ao=(2048, 1024), planar=("key",), note="94 keys, with a number pad and four editing keys of its own."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [go(4, (0, 0, -16), (0, 0.15))], "keyboard", note="Eight screws hold the keyboard inside the upper case."),
        P("plug_keyboard", "Keyboard plug", obs["plug_keyboard"], [go(3, (0, 0, 50), (0, 0.7)), go(4, (-452, 110, -30), (0.35, 1))], note="Joins the keyboard to the main board."),
        P("plug_power", "Power plug", obs["plug_power"], [go(3, (0, 0, 60), (0.1, 0.8)), go(5, (0, 0, 60), (0.1, 0.4)), go(5, (456, 60, 0), (0.3, 0.9)), go(5, (0, 0, 24), (0.8, 1))], note="Brings the voltages of the power supply to the main board."),
        P("plug_speaker", "Speaker plug", obs["plug_speaker"], [go(3, (0, 0, 6.4), (0.05, 0.2)), go(3, (9, 0, 0), (0.2, 0.32)), go(3, (0, -22, 0), (0.32, 0.5)), go(3, (-9, 0, 39.8), (0.5, 1)), go(5, (0, 0, 60), (0.1, 0.4)), go(5, (664, 90, 0), (0.3, 0.9)), go(5, (0, 0, 0.1), (0.8, 1))], note="Joins the loudspeaker to the main board."),
        P("plug_lamp", "Lamp plug", obs["plug_lamp"], [go(3, (0, 0, 46), (0.3, 1)), go(5, (0, 120, 120), (0, 0.45))], note="Feeds the red lamp at the front of the hood."),
        P("plug_reset", "Reset plug", obs["plug_reset"], [go(3, (0, 0, 9), (0.1, 0.3)), go(3, (0, -8, 0), (0.28, 0.5)), go(3, (0, 0, 20), (0.5, 1)), go(7, (0, 0, 48), (0, 0.35)), go(7, (450, 0, 0), (0.3, 0.75)), go(7, (0, -190, -40), (0.7, 1))], note="Joins the reset button at the back to the main board."),
        P("power_supply", "Power supply", obs["power_supply"], [*swing, go(5, (0, -60, 46), (0, 0.3)), go(5, (0, 0, 90), (0.2, 0.45)), go(5, (510, 0, 0), (0.4, 0.8)), go(5, (0, 0, -64), (0.7, 1))], ao=(1024, 512), note="It hangs in the hood, above the board; the transformer shows through its window."),
        P("speaker", "Speaker", obs["speaker"], [*swing, go(5, (0, -60, 40), (0, 0.3)), go(5, (0, 0, 190), (0.12, 0.45)), go(5, (538, 0, 0), (0.36, 0.76)), go(5, (0, 0, -158), (0.74, 1))], note="8 ohms, 0.2 watts."),
        P("connector_panel", "Connector panel", obs["connector_panel"], [go(7, (0, 0, 48), (0, 0.35)), go(7, (450, 0, 0), (0.3, 0.75)), go(7, (0, -190, -48), (0.7, 1))], ao=(1024, 512), note="It carries the mains inlet with switch, fuse and filter, the audio socket and the reset button."),
        P("card", "Loose card", obs["card"], [go(7, (0, 0, 100), (0.5, 0.66)), go(7, (-440, 0, 0), (0.62, 0.84)), go(7, (0, 80, -102), (0.82, 1)), op.hinge(7, (hx, hy + lay.CARD[3], hz + lay.CARD[4]), side, -76, (0.82, 1))], note="It lies between the main board and the slots in the floor."),
        P(M, "Main board", obs[M], [go(6, (0, -46, 0), (0.22, 0.58)), go(6, (0, 0, 130), (0.56, 1))], ao=(2048, 2048), note="Marked EEC-2V. Sixteen more memory chips would fit in the empty places."),
        P("screws_board", "Board screws", obs["screws_board"], [go(6, (0, 0, 20), (0, 0.2))], M, note="They hold the main board to the base."),
        P("ic_cpu", "6509 processor", obs["ic_cpu"], up(34, 0, 0.8), M, note="MOS 6509: a 6502 that can switch between sixteen banks of 64 KB."),
        P("ic_crtc", "Video controller", obs["ic_crtc"], up(34, 0.05, 0.85), M, note="Hitachi HD68B45, which times the lines and characters of the picture."),
        P("ic_sid", "SID sound chip", obs["ic_sid"], up(34, 0.1, 0.9), M, note="MOS 6581, the sound chip of the Commodore 64."),
        P("ic_port", "6525 and 6526 port chips", obs["ic_port"], up(34, 0.1, 0.9), M, note="Two 6525 with 24 port lines each; the 6526 has timers and a clock as well."),
        P("ic_acia", "6551 serial chip", obs["ic_acia"], up(34, 0.15, 0.95), M, note="Made by Synertek; it runs the RS-232 port."),
        P("ic_char", "Character ROM", obs["ic_char"], up(28, 0.1, 0.9), M, note="Holds the shapes of the letters."),
        P("ic_basic", "BASIC ROMs", obs["ic_basic"], up(36, 0.05, 0.9), M, note="Paper labels on erasable chips, as in the 610 whose photo we follow."),
        P("ic_kernal", "KERNAL ROM", obs["ic_kernal"], up(36, 0.1, 0.95), M, note="The operating system."),
        P("ram", "128 KB RAM", obs["ram"], up(26, 0.2, 1), M, note="Sixteen Micron chips of 64 kilobits."),
    ]  # fmt: skip
    return {
        "parts": parts, "steps": lay.STEPS, "replaces": ["system", "keyboard"], "at": (0, 0, 0), "cables": wires(home),
        "motions": [go(1, (0, 0, 60), (0, 0.3)), go(1, (0, 0, -60), (0.8, 1))],
    }  # fmt: skip
