"""Main board of the SV-328 with everything on it, for sv328_open.py. Places: sv328_layout.py; pictures: sv328_inart.py.
Frame of the machine (mm): x from the middle, y = 0 at the front edge, z = 0 under the case.
ESTIMATE: heights of the parts, the bodies behind the sockets, the feet of the heat sink."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import sv328_case as case
from machines import sv328_inart as pictures
from machines import sv328_layout as lay

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

ZB, X, Y = lay.ZB, lay.X, lay.Y
TOP = lay.LID_Z - 0.7  # nothing under the metal cover may be higher


def slab(name, pts, z0, z1, cutters, uv, m, top, under, edge):
    """Plate with holes; both faces take their picture from the place, seen from above."""
    ob = geo.prism(name, pts, "z", z0, z1, m[top])
    for group in cutters:  # those of one group do not touch each other
        geo.cut(ob, group, m[top])
    ob.data.materials.clear()
    mats = [top, *([under] if under != top else []), *(["bits"] if "bits" not in (top, under) else [])]
    for n in mats:
        ob.data.materials.append(m[n])
    rim = mats.index("bits") if "bits" in mats else 0
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        flat = abs(f.normal.z) > 0.5
        f.material_index = (0 if f.normal.z > 0 else mats.index(under)) if flat else rim
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = uv(c.x, c.y) if flat else edge
    return ob


def drill(x, y, r, n=12):
    return geo.cylinder("h", r, -5, 60, "z", None, (x, y), n)


def board(m, uv):
    def at(x, y):
        return min(max(lay.U(x) / lay.W, 0.001), 0.999), min(max(1 - lay.V(y) / lay.H, 0.001), 0.999)

    u, v, w, h = lay.POST_HOLE
    oval = geo.prism("h", geo.rrect(w / 10, h / 10, h / 20 - 0.05, 7, X(u), Y(v)), "z", 0, 20, None)
    pts = [(X(a), Y(b)) for a, b in reversed(lay.OUTLINE)]
    cuts = [[*[drill(X(a), Y(b), 1.8) for a, b in lay.BOARD_SCREWS], oval]]
    return slab("bits_board", pts, lay.Z0, ZB, cuts, at, m, "board", "under", uv["pcbedge"])


def between(k, u0, v0, u1, v1):
    """Origin half way between two holes, x along the line; returns their distance."""
    a, b = (X(u0), Y(v0)), (X(u1), Y(v1))
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


def disc(k, u0, v0, u1, v1, dia, lean, th=2.4):
    """Ceramic capacitor; a negative lean bends it to the front."""
    if v0 == v1 and u0 > u1:
        u0, u1 = u1, u0
    s = between(k, u0, v0, u1, v1)
    a = 1 if lean > 0 else -1
    lean = abs(lean)
    r, t = dia / 2, math.radians(lean)
    foot, lift = 1.2, 1.4 + r * math.cos(t)
    keep = k.m
    for e in (-1, 1):
        k.wire(
            [
                (e * s / 2, 0, -0.2),
                (e * s / 2, a * 0.2, 0.9),
                (e * min(s / 2, 2.0), a * foot, lift - r * 0.45 * math.cos(t)),
            ],
            0.28,
        )
    k.m = (
        keep @ Matrix.Translation((0, a * (foot + r * 0.5 * math.sin(t)), lift + 0.3)) @ Matrix.Rotation(-a * t, 4, "X")
    )
    k.tube(
        [(r * 0.55, -th / 2), (r * 0.93, -th * 0.33), (r, 0), (r * 0.93, th * 0.33), (r * 0.55, th / 2)],
        "disc",
        "y",
        14,
    )
    k.m = keep


def transistor(k, u, v, rz=0):
    k.at(X(u), Y(v), ZB, rz)
    pts = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in (math.radians(-35 + 250 * i / 8) for i in range(9))]
    n = k._add([(px, py, q) for q in (2.4, 7.0) for px, py in pts])
    for i in range(9):
        j = (i + 1) % 9
        k.poly([n + i, n + j, n + 9 + j, n + 9 + i], "transistor")
    k.poly([n + 9 + i for i in range(9)], "transistor")
    for q in (-1.27, 0, 1.27):
        k.wire([(q * 1.4, 0, -0.2), (q, 0, 2.6)], 0.25)


def lying(k, u0, v0, u1, v1, dia, p0, p1, look):
    """Electrolytic on its side, its leads bent down into the board."""
    r, big = dia / 2, look == "nichicon"
    ln = between(k, u0, v0, u1, v1)
    e, z = (1.4 if big else 0.7), r + 0.2
    keep = k.m.copy()
    k.m = keep @ Matrix.Translation((0, 0, z))
    a, b = -ln / 2, ln / 2
    prof = [
        (r * 0.86, a, "black"),
        (r, a + 0.3),
        (r, a + e),
        (r * 0.93, a + 1.9 * e),
        (r, a + 2.8 * e),
        (r, b - 0.5),
        (r * 0.88, b, "captop"),
    ]
    k.tube(prof, "navy" if look != "black" else "cap", "x", 22 if big else 12, "l_" + look)
    k.at()
    for (u, v), s in ((p0, a - 0.05), (p1, b + 0.05)):
        q, w = keep @ Vector((s, 0, z)), keep @ Vector((s + math.copysign(0.5, s), 0, z))
        k.wire([tuple(q), tuple(w), (X(u), Y(v), ZB + 0.8), (X(u), Y(v), ZB - 0.2)], 0.36 if big else 0.28)


def passives(k):
    for u0, v0, u1, v1, look in lay.AXIAL:
        k.axial(
            4.2 if look == "diode" else 6.2,
            0.95 if look == "diode" else 1.15,
            between(k, u0, v0, u1, v1),
            strip="a_" + look,
        )
    for u0, v0, u1, v1 in lay.STANDING:
        a, b = (X(u0), Y(v0)), (X(u1), Y(v1))
        k.at(*a, ZB + 0.4).tube([(0.8, 0), (1.15, 0.5), (1.15, 5.6), (0.8, 6.1)], "resistor", "z", 8)
        for z, c in ((1.5, "red"), (2.6, "phenol"), (3.7, "black")):
            k.tube([(1.18, z), (1.18, z + 0.5)], c, "z", 8)
        k.at().wire(
            [
                (*a, ZB + 6.4),
                (a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2, ZB + 7.4),
                (*b, ZB + 5.6),
                (*b, ZB - 0.2),
            ],
            0.25,
        )
    for q in lay.DISCS:
        disc(k, *q)
    for q in lay.SMALL_DISCS:
        disc(k, *q, 2.0)
    for u0, v0, u1, v1, ln in lay.GREEN:
        s = between(k, u0, v0, u1, v1)
        k.box(ln, 2.6, 5.0, "green", z=1.0, taper=0.6, floor=True)
        for e in (-1, 1):
            k.wire([(e * s / 2, 0, -0.2), (e * min(s / 2, ln / 2 - 0.8), 0, 1.6)], 0.25)
    for u, v, way, lean in lay.CHOKES:  # waisted bobbins in blue sleeving
        r = 3.6
        k.at(X(u), Y(v), ZB + 0.3 + r * math.sin(math.radians(lean)), way, lean)
        k.tube(
            [
                (r * 0.92, -0.2 if lean > 50 else 0),
                (r, 0.6),
                (r, 2.6),
                (r * 0.86, 3.6),
                (r * 0.86, 5.0),
                (r, 6.0),
                (r, 7.9),
                (r * 0.9, 8.5),
                (r * 0.5, 8.5, "core"),
                (r * 0.45, 8.2, "core"),
            ],
            "choke",
            "z",
            16,
        )
        for s in (-1.2, 1.2):
            k.at(X(u), Y(v), ZB, way).wire([(0, s, -0.2), (0, s, 1.4)], 0.28)
    for u, v, dia, h, look in lay.CANS:
        big = dia > 12
        k.at(X(u), Y(v), ZB, 35).can(dia, h, "navy" if big else "cap", "l_big" if big else "l_black")
        if big:  # vent cross in the end
            for w, d in ((dia * 0.62, 0.35), (0.35, dia * 0.62)):
                k.box(w, d, 0.02, "capgrey", z=0.4 + h)
    for q in lay.LYING:
        lying(k, *q)
    for u, v, rz in lay.TRANSISTORS:
        transistor(k, u, v, rz)


def encoder(k):
    """Coils, crystals and trimmers of the video section."""
    for u, v, s, h in lay.COILS:
        k.at(X(u), Y(v), ZB).box(s, s * 0.9, h, "coil", z=0.2, taper=0.8)
        k.tube([(s * 0.21, h + 0.2), (s * 0.21, h + 0.5), (s * 0.12, h + 0.5, "phenol")], "ferrite", "z", 14)
    k.at(X(80), Y(684), ZB, 24).box(9.6, 9.6, 11.4, "tinplate", z=0.3, taper=0.5)  # screened coil
    k.tube([(2.7, 11.7), (2.7, 11.74)], "core", "z", 16)
    k.box(3.6, 0.6, 0.03, "void", z=11.75)
    for name, u0, v0, u1, v1, h, turn in lay.CRYSTALS:
        w, d, rz = (u1 - u0) / 10, (v1 - v0) / 10, 6 if name == "xtal10" else 0
        k.at(X((u0 + u1) / 2), Y((v0 + v1) / 2), ZB, rz).box(
            w, d, h, "switchtin" if name == "xtal10" else "crystalgrey", z=0.4, taper=0.7, floor=True
        )
        a, b = (d, w) if turn == 90 else (w, d)
        k.at(X((u0 + u1) / 2), Y((v0 + v1) / 2), ZB, rz + turn).label(name, a * 0.82, b * 0.76, z=h + 0.43)
    k.at().wire([(X(848), Y(480), ZB + 2), (X(866), Y(520), ZB + 3), (X(880), Y(560), ZB + 0.6)], 0.4)
    for u, v in ((880, 560), (35, 985)):  # blobs of solder that hold the cans
        k.at(X(u), Y(v), ZB).tube([(2.2, 0), (1.9, 0.9), (0.9, 1.5)], "solder", "z", 12)
    for col, u, v, r, h in lay.TRIMMERS:
        k.at(X(u), Y(v), ZB, 20).tube(
            [(r, 0.4), (r, h - 1), (r * 0.9, h - 0.4), (r * 0.42, h - 0.4, "phenol"), (r * 0.4, h, "phenol")],
            col,
            "z",
            18,
        )
        k.box(r * 0.62, 0.6, 0.03, "void", z=h)
    for u, v in lay.PRESETS:
        k.at(X(u), Y(v), ZB, 70).tube([(4.0, -0.5), (4.0, 0.5)], "phenol", "y", 18)
        k.at(X(u), Y(v), ZB + 5.2, 70).tube([(4.2, -0.5), (4.2, 0.5)], "phenol", "y", 18)
        k.tube([(2.2, 0.5), (2.0, 1.8)], "white", "y", 12)
        for s in (-2, 2):
            k.wire([(s, 0, -5.4), (s, 0, -2.5)], 0.3)


def power(k):
    """Rectifier, small regulators and diodes at the right."""
    u, v, s = lay.BRIDGE
    k.at(X(u), Y(v), ZB)
    for a in (-1, 1):
        for b in (-1, 1):
            k.wire([(a * 5.2, b * 5.4, -0.2), (a * 5.2, b * 5.4, 3.4)], 0.5)
    k.box(s, s, 6.4, "chip", z=3.2, taper=0.25, floor=True)
    k.tube([(1.5, 9.6), (1.5, 9.63)], "void", "z", 12)
    for u, v, _ in lay.REGULATORS:  # TO-220, leaning to the rear
        k.at(X(u), Y(v), ZB, 0, 0, -28).box(10.0, 4.4, 8.6, "transistor", y=0.6, z=3.0, taper=0.2, floor=True)
        k.box(10.0, 1.2, 14.6, "plate", y=2.6, z=3.2, floor=True)
        for q in (-2.54, 0, 2.54):
            k.at(X(u), Y(v), ZB).wire([(q, 0, -0.2), (q, 0.4, 1.4), (q, 1.8, 3.6)], 0.42)
    for u, v in lay.SMALL_REG:
        transistor(k, u, v, 180)
    for u0, v0, u1, v1 in lay.DIODES:
        k.axial(9.2, 2.5, between(k, u0, v0, u1, v1), "transistor", n=12)


def cartridge(m, uv, rects):
    """Edge socket SK2, upright: two rows of 15 gilded springs."""
    u, v, w, d, h = lay.SLOT
    k = Kit(uv, rects)
    k.at(X(u), Y(v), ZB)
    k.box(w, d, h - 2.4, "socket", taper=0.1, floor=True)
    for s in (-1, 1):  # the rim leaves the mouth open
        k.box(w, 1.5, 2.4, "socket", y=s * (d / 2 - 0.75), z=h - 2.4)
        k.box((w - 40.4) / 2, d - 3.0, 2.4, "socket", x=s * (w + 40.4) / 4, z=h - 2.4)
    k.box(40.4, 1.7, 0.02, "void", z=h - 2.38)
    for i in range(16):
        for s in (-1, 1):
            k.box(0.7, 2.9, 1.9, "socket", x=(i - 7.5) * 2.536, y=s * 2.3, z=h - 2.4)
            if i < 15:
                k.box(1.3, 1.9, 0.6, "contact", x=(i - 7) * 2.536, y=s * 1.9, z=h - 2.4, taper=0.25)
                k.wire([((i - 7) * 2.536, s * 2.5, 0.2), ((i - 7) * 2.536, s * 2.5, -1.4)], 0.3)
    for s in (-1, 1):
        k.box(3.4, 6.0, 4.4, "socket", x=s * (w / 2 + 1.6), floor=True)
    return [k.make("bits_slot", m["bits"])]


def heat_sink(m, uv, rects):
    """Black plate with the two regulators, a rail, two cheeks and the brackets that carry the rear of the metal cover."""
    k = Kit(uv, rects)
    x0, x1, y0, y1, z = X(2300), X(3070), Y(290), Y(45), ZB + 3.0
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z).box(x1 - x0, y1 - y0, 2.0, "sink", top="sinkplate", floor=True)
    a, b = X(2470), X(3180)
    k.at((a + b) / 2, Y(300), z).box(b - a, 2.0, TOP - 2.0 - z, "sink", floor=True)
    k.box(b - a, 5.4, 2.0, "sink", y=-1.7, z=TOP - 2.0 - z, floor=True)
    for u, w in ((2465, -1), (3195, 1)):  # cheeks beside the cartridge connector, each with a flap over the board
        k.at(X(u), Y(445), ZB + 4.4).box(2.0, 29, 12.0, "sink", floor=True)
        k.at(X(u) - w * 9.6, Y(640), ZB + 7.4).box(19.0, 10.5, 1.6, "sink", floor=True)
        k.at(X(u) - w * 5.0, Y(596), ZB + 7.4).box(8.0, 3.0, 5.0, "sink", floor=True)
    for u in (2266, 3150):
        k.at(X(u), Y(155), ZB)
        k.box(11.0, 22.0, 1.4, "sink", z=TOP - ZB - 1.4, floor=True)
        k.box(1.4, 22.0, TOP - ZB - 4.4, "sink", x=5.0 if u < 3000 else -5.0, z=3.0, floor=True)
        k.box(6.0, 22.0, 1.4, "sink", x=7.0 if u < 3000 else -7.0, z=3.0, floor=True)
        k.tube([(1.6, TOP - ZB), (1.6, TOP - ZB + 0.02)], "void", "z", 12)
    # the 5 V regulator in its flat metal can
    k.at(X(2605), Y(155), z + 2.0)
    q = [
        (19.6, 0.0),
        (15.0, 5.6),
        (7.5, 12.6),
        (-7.5, 12.6),
        (-15.0, 5.6),
        (-19.6, 0.0),
        (-15.0, -5.6),
        (-7.5, -12.6),
        (7.5, -12.6),
        (15.0, -5.6),
    ]
    n = k._add([(px, py, h) for h in (0.0, 1.6) for px, py in q])
    c = len(q)
    for i in range(c):
        j = (i + 1) % c
        k.poly([n + i, n + j, n + c + j, n + c + i], "plate")
    k.poly([n + c + i for i in range(c)], "steel")
    k.tube([(10.6, 1.6), (10.6, 6.6), (10.0, 7.6), (9.0, 7.9)], "plate", "z", 28)
    k.label("to3", 12.4, 12.4, z=7.94)
    for s in (-1, 1):
        k.at(X(2605) + s * 15.1, Y(155), z + 3.6).tube([(2.9, 0), (2.8, 1.2), (2.0, 2.0)], "steel", "z", 14)
        for w, d in ((3.0, 0.6), (0.6, 3.0)):
            k.box(w, d, 0.03, "void", z=2.0)
    for u, v in ((2588, 95), (2588, 205)):
        k.at(X(u), Y(v), ZB).wire([(0, 0, -0.2), (0, 0, 3.2)], 0.5)
    # the 12 V regulator flat beside it
    k.at(X(2932), Y(168), z + 2.0).box(10.2, 9.2, 4.4, "transistor", y=-1.0, taper=0.3)
    k.label("l7812", 9.0, 8.0, y=-1.0, z=4.43)
    k.box(10.2, 6.6, 1.3, "steel", y=6.9)
    k.tube([(2.9, 1.3), (2.8, 2.4), (2.0, 3.1)], "steel", "z", 14)
    k.at(X(2932), Y(98), z + 3.3).tube([(2.9, 0), (2.8, 1.2), (2.0, 2.0)], "steel", "z", 14)
    for q in (-2.54, 0, 2.54):
        k.at(X(2932) + q, Y(245), ZB).wire([(0, 1.9, 7.4), (0, 0.6, 7.2), (0, 0, 6.0), (0, 0, -0.2)], 0.42)
    return [k.make("bits_sink", m["bits"])]


def joints(k):
    """Cones of solder underneath."""
    done = set()
    for u, v in pictures.pads():
        q = (round(u / 9), round(v / 9))
        if q not in done:
            done.add(q)
            k.at(X(u), Y(v), lay.Z0, 0, 180).tube([(0.85, 0), (0.3, 0.95)], "solder", "z", 4)


def small_parts(m, uv, rects):
    k = Kit(uv, rects)
    passives(k)
    encoder(k)
    power(k)
    joints(k)
    for u, v in lay.HEADER:  # where the keyboard's lead goes in
        k.at(X(u), Y(v), ZB).tube([(0.95, 0), (0.8, 0.5)], "solder", "z", 6)
    return k.make("bits_small", m["bits"])


def bridge(m, uv, rects, obs):
    """Zinc bridge over the expansion connector: the closed model's face with its long hole, a roof, two ears under board screws."""
    plate = next(o for o in obs if o.name.startswith("bracket"))
    geo.cut(plate, [geo.prism("t", geo.rrect(66, 7.6, 1.2, 3, -13.8, 11.2), "y", 195, 215, None)])
    k = Kit(uv, rects)
    x0, x1, z = -61.4, 28.0, 21.1
    k.at((x0 + x1) / 2, 200.4, z - 0.6).box(x1 - x0, 7.4, 0.6, "zinc", top="bridgetop", floor=True)
    for x, s in ((x0, -1), (x1, 1)):
        k.at(x - s * 0.3, 200.0, ZB).box(0.6, 6.6, z - ZB - 0.6, "zinc", floor=True)
    k.at(-68.4, 193.4, ZB).box(14.6, 7.4, 0.8, "zinc", floor=True)
    k.at(25.6, 193.4, ZB).box(12.0, 7.4, 0.8, "zinc", floor=True)
    return [*obs, k.make("bits_bridge", m["tinbits"])]


def chips(m, uv, rects):
    """{part: [object]}; "" is the logic that stays on the board."""
    kits = {}
    for _, part, u, v, pins, wide, flat, lines in lay.CHIPS:
        k = kits.setdefault(part, Kit(uv, rects))
        k.at(X(u), Y(v), ZB, 90 if flat else 0).dip(pins, 15.24 if wide else 7.62, "f_" + "|".join(lines))
    k = kits["ic_vdp"]  # aluminium bar, a block with a screw, resin
    k.at(X(570), Y(728), ZB + 4.2).box(13.0, 40.0, 7.4, "alu", top="alu", taper=0.2)
    for v in (555, 868):
        k.at(X(566), Y(v), ZB + 11.6).tube([(1.9, 0), (1.9, 0.03)], "void", "z", 14)
    k.at(X(540), Y(462), ZB + 4.25).box(13.0, 11.6, 8.8, "coil", taper=0.5, floor=True)
    k.tube([(1.6, 8.8), (1.6, 8.83)], "void", "z", 14)
    for u, v, rx, ry, h in ((662, 446, 5.6, 7.0, 3.6), (596, 906, 10.4, 6.0, 5.6), (694, 880, 5.0, 6.4, 2.6)):
        blob(k, X(u), Y(v), ZB + 3.6, rx, ry, h)
    return {p: [k.make("bits_" + (p or "logic"), m["bits"])] for p, k in kits.items()}


def blob(k, x, y, z, rx, ry, h, n=16, rows=5):
    """Half a flattened ball of hardened resin."""
    k.at(x, y, z)
    rings = []
    for j in range(rows):
        t = math.pi / 2 * j / rows
        rings.append(
            k._add(
                [
                    (
                        rx * math.cos(t) * math.cos(math.tau * i / n),
                        ry * math.cos(t) * math.sin(math.tau * i / n),
                        h * math.sin(t),
                    )
                    for i in range(n)
                ]
            )
        )
    for a, b in zip(rings, rings[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "glue")
    k.poly([rings[-1] + i for i in range(n)], "glue")
    k.poly([rings[0] + i for i in reversed(range(n))], "glue")


def side_sockets(m, uv, rects, obs):
    """The closed model's faces of the two joystick sockets, the switch and the power socket with their bodies on the board."""
    k = Kit(uv, rects)
    for q, pins in ((case.J1, lay.JOY_PINS[:9]), (case.J2, lay.JOY_PINS[9:])):
        y = (q[0][0] + q[1][0]) / 2
        k.at(173.4, y, ZB).box(16.2, 19.6, 12.6, "socket", z=0.05, taper=0.2, floor=True)
        k.box(9.0, 8.6, 1.0, "socket", x=-3.0, z=12.65, taper=0.3)
        for u, v in pins:
            k.at(X(u), Y(v), ZB).wire(
                [
                    (0, 0, -0.2),
                    (0, 0, 3.2 if u % 100 < 10 or u > 3510 else 6.0),
                    (2.6 if u > 3510 else 5.0, 0, 3.4 if u > 3510 else 6.2),
                ],
                0.35,
            )
    y = (case.J2[0][0] + case.J2[1][0]) / 2
    k.at(174.0, y, ZB, 90).label("qc", 12.0, 8.2, z=13.68)
    y0, y1, _, _ = case.SWITCH
    k.at(178.6, (y0 + y1) / 2 - 0.9, ZB).box(8.6, 23.0, 9.6, "switchtin", z=0.05, taper=0.3, floor=True)
    k.tube([(1.6, 9.65), (1.6, 9.68)], "zinc", "z", 14)
    for u, v in lay.SWITCH_LUGS:
        h = (3520 - u) / 30 * 2.2 + 2.0
        k.at(X(u), Y(v), ZB).wire([(0, 0, -0.2), (0, 0, h), (174.4 - X(u), 0, h)], 0.55, "brass")
    k.at(173.4, 182.3, ZB).box(16.4, 24.6, TOP - ZB - 0.4, "socket", z=0.05, taper=0.2, floor=True)
    for y in (174.2, 182.3, 190.4):
        k.at(163.4, y, ZB).box(4.0, 6.4, 9.0, "socket", z=0.05, taper=0.2, floor=True)
    return [*obs, k.make("bits_sockets", m["bits"])]


def av_socket(m, uv, obs):
    """The aerial socket on the edge of the board."""
    for o in obs:
        for v in o.data.vertices:
            v.co.z = max(v.co.z, ZB + 0.05)
            if v.co.y < 203 and o.name.startswith("dinblock"):
                v.co.z = min(v.co.z, TOP - 0.3)
    k = Kit(uv)
    k.at(-159.0, 199.4, ZB).box(18.6, 5.2, TOP - ZB - 0.6, "socket", z=0.05, taper=0.4, floor=True)
    for i in range(5):
        k.at(-164 + i * 2.5, 197.0, ZB).wire([(0, 0, 2.4), (0, -1.6, 1.6), (0, -2.2, -0.2)], 0.35)
    return [*obs, k.make("bits_din", m["bits"])]


def board_screws(m, uv):
    k = Kit(uv)
    for i, (u, v) in enumerate(lay.BOARD_SCREWS):
        k.at(X(u), Y(v), ZB + (0.8 if i in (3, 4) else 0.0))
        k.tube([(2.9, 0.05), (2.8, 1.2), (1.9, 2.1)], "steel", "z", 14)
        for w, d in ((3.0, 0.6), (0.6, 3.0)):
            k.box(w, d, 0.03, "void", z=2.1)
        k.tube(
            [(0.3, -7.0)] + [(1.45 if j % 2 else 1.15, -6.6 + j * 0.6) for j in range(11)] + [(1.4, 0.05)],
            "steel",
            "z",
            8,
        )
    return [k.make("bits_boardscrews", m["tinbits"])]
