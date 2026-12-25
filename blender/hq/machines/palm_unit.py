"""The handheld: case, buttons, glass, rear, battery compartment and stylus. Frame: x = 0 the middle, y = 0 the back and
-T the front face, z = 0 the lower end of the connector tab. Numbers: palm.sources.md.
"""

import math

import geo
import parts
from machines import palm_art as prints

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, H, T = 80.0, 119.2, 17.4
SEAM = -8.0  # between the front and the back moulding
GLASS = -15.9
DOT = 0.355  # one dot of the picture
RASTER = (160 * DOT, 220 * DOT)  # the picture and the pen's strip under it
AT_RASTER = (1.24, 67.05)  # its middle
WAVE = ((-40.4, 7.6), (-34.8, 7.3), (-29.6, 6.6), (-23.6, 5.0), (-20.0, 4.0), (-12.9, 2.2), (-6.1, 1.0), (0.7, 0.5), (7.2, 0.4), (13.8, 0.6),
        (20.2, 1.3), (26.7, 2.4), (33.2, 4.0), (40.4, 7.0))  # fmt: skip
BUTTONS = (("date", -25.9), ("phone", -12.1), ("todo", 14.0), ("memo", 27.9))
BUTTON_Z = 14.2
PORT = (-10.7, 13.4, 7.7)  # opening over the contacts: left, right, top
COVER = (-41.0, 13.9, 20.0, 45.6)  # battery cover: left, right, bottom, top
CELLS = ((-37.0, -11.9, 20.2), (13.7, -1.9, 45.4))  # inside of the battery compartment
ROOM = ((-36.0, -9.3, 22.4), (7.6, -1.9, 45.2))  # of that, what two AAA cells need clear of ribs and springs
PEN = (35.7, -5.2)
EDGE = 1.3


def wave(x):
    """Lower edge of the front moulding."""
    for (a, p), (b, q) in zip(WAVE, WAVE[1:], strict=False):
        if x <= b:
            t = (x - a) / (b - a)
            return 1.0 + 0.97 * (p + (q - p) * t)
    return 1.0 + 0.97 * WAVE[-1][1]


def corner(cx, cz, r, a0, n=5):
    return [
        (cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n)))
        for i in range(n + 1)
    ]


def inset(pts, d):
    """The outline (counter-clockwise) moved inwards by d."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        e, f = Vector((p[0] - a[0], p[1] - a[1])).normalized(), Vector((b[0] - p[0], b[1] - p[1])).normalized()
        n, m = Vector((-e.y, e.x)), Vector((-f.y, f.x))
        k = (n + m).normalized()
        k /= max(k.dot(n), 0.5)
        out.append((p[0] + k.x * d, p[1] + k.y * d))
    return out


def smooth_wave(n=30):
    xs = [-38.0 + 76.0 * i / n for i in range(n + 1)]
    zs = [wave(x) for x in xs]
    for _ in range(3):
        zs = [zs[0], *((zs[i - 1] + 2 * zs[i] + zs[i + 1]) / 4 for i in range(1, n)), zs[-1]]
    return list(zip(xs, zs, strict=True))


def upper():
    h = W / 2
    return [
        *smooth_wave(),
        *corner(h - 2, wave(39) + 1.9, 2, -90)[1:],
        *corner(h - 3, H - 3, 3, 0),
        *corner(-h + 3, H - 3, 3, 90),
        *corner(-h + 2, wave(-39) + 2, 2, 180)[:-1],
    ]


def lower():
    h = W / 2
    low = [
        (-37.6, 7.9),
        (-30, 6.7),
        (-25, 5.5),
        (-20, 4.2),
        (-14.6, 3.0),
        (-14.2, 0.0),
        (17.0, 0.0),
        (17.4, 1.8),
        (25, 3.0),
        (32, 4.6),
        (35.5, 6.0),
        (37.8, 7.5),
    ]
    return [
        *low,
        *corner(h - 2, 9.9, 2, -90)[2:],
        *corner(h - 3, H - 3, 3, 0),
        *corner(-h + 3, H - 3, 3, 90),
        *corner(-h + 2, 10.2, 2, 180)[:-2],
    ]


def block(name, lo, hi, mat, r=0.0, seg=2):
    size = [b - a for a, b in zip(lo, hi, strict=True)]
    return geo.box(name, size, ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), mat, r, seg)


def bore(r, x, z, y0, y1, n=28):
    return geo.cylinder("c", r, y0, y1, "y", None, (x, z), n)


def shell(name, outline, y0, y1, mat, r):
    """Moulding from the seam y0 to its face y1 with a rounded rim."""
    s = 1 if y1 > y0 else -1
    rings = [geo.xz(outline, y0)] + [
        geo.xz(inset(outline, i), y1 - s * r + s * (r - a)) for i, a in reversed(geo.edge_arc(r, 4))
    ]
    return geo.loft(name, rings, mat)


def twin(ob):
    c = ob.copy()
    c.data = ob.data.copy()
    bpy.context.collection.objects.link(c)
    return c


def lifted(ob, name, boxes, gap):
    """Take the piece inside the boxes out of `ob` as a part of its own, with a gap round it."""
    out = []
    for lo, hi in boxes:
        src = twin(ob)
        rest, piece = geo.part(src, block("c", lo, hi, None))
        bpy.data.objects.remove(rest)
        out.append(piece)
    for lo, hi in boxes:
        geo.cut(ob, [block("c", [a - gap for a in lo], [b + gap for b in hi], None)])
    return geo.join(out, name)


def face_plate(name, rect, holes, y, uv, mat):
    """Flat print that looks backwards, with round holes in it; rect x0, z0, x1, z1 as drawn, that is seen from behind."""
    x0, z0, x1, z1 = rect
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    edges = []
    for ring in [
        [(x0, z0), (x1, z0), (x1, z1), (x0, z1)],
        *(
            [(x + r * math.cos(k * math.pi / 14), z + r * math.sin(k * math.pi / 14)) for k in range(28)]
            for x, z, r in holes
        ),
    ]:
        vs = [bm.verts.new((-x, y, z)) for x, z in ring]
        edges += [bm.edges.new((a, b)) for a, b in zip(vs, [*vs[1:], vs[0]], strict=True)]
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
    for f in bm.faces:
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        for lp in f.loops:
            u, v = (-lp.vert.co.x - x0) / (x1 - x0), (lp.vert.co.z - z0) / (z1 - z0)
            lp[lay].uv = (uv[0] + (uv[2] - uv[0]) * u, uv[1] + (uv[3] - uv[1]) * v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


# --- front -----------------------------------------------------------------


def arched(cz, up, grow=0.0):
    """Scroll button: a bar whose outer long edge is bowed."""
    x0, x1, h = -3.75 - grow, 5.55 + grow, 1.95 + grow
    top = [(x1 - (x1 - x0) * i / 8, h - 0.75 * ((i - 4) / 4) ** 2) for i in range(9)]
    pts = [(x0 + 0.4, -h), (x1 - 0.4, -h), (x1, -h + 0.4), *top, (x0, -h + 0.4)]
    return [(x, cz + z) for x, z in pts] if up else [(x, cz - z) for x, z in reversed(pts)]


def key(name, *obs):
    """What goes down with one of the machine's keys: `controls` in palm.py finds it by this mark."""
    for o in obs:
        o["control"] = f"key_{name}"
    return obs


def front(m, arts):
    case = shell("front", upper(), SEAM + 0.08, -T, m["case"], EDGE)
    geo.cut(case, [geo.loft("c", [geo.xz(inset(upper(), 1.8), y) for y in (-7, -16.0)], None)])
    lip = [
        (-29.7, 26.1, 32.0, 109.7, 2.0, -15),
        (-29.7, 26.1, 32.0, 109.7, 2.0, -16.7),
        (-29.85, 25.95, 32.15, 109.95, 2.1, -17.1),
        (-30.2, 25.6, 32.5, 110.3, 2.4, -17.5),
    ]
    geo.cut(
        case,
        [
            geo.loft(
                "c",
                [geo.xz(geo.rrect(c - a, d - b, r, 5, (a + c) / 2, (b + d) / 2), y) for a, b, c, d, r, y in lip],
                None,
            )
        ],
    )
    dish = ((6.8, -17.7), (6.8, -17.39), (6.45, -17.35), (6.1, -17.26), (5.75, -17.12), (5.4, -16.95), (5.05, -16.72), (4.75, -16.4), (4.62, -16.1))
    for _, x in BUTTONS:
        rings = [
            geo.xz(
                [(x + r * math.cos(k * math.pi / 20), BUTTON_Z + r * math.sin(k * math.pi / 20)) for k in range(40)], y
            )
            for r, y in dish
        ]
        geo.cut(case, [geo.loft("c", rings, None)])
        geo.cut(case, [bore(4.5, x, BUTTON_Z, -17.0, -14, 40)], m["void"])
    for cz, up in ((16.0, True), (8.3, False)):
        geo.cut(case, [geo.prism("c", arched(cz, up, 0.24), "y", -18, -14, None)], m["void"])
    geo.cut(case, [block("c", (-42, -18, 10.5), (-34.85, -15.5, 18.0), None)])
    geo.cut(case, [block("c", (-42, -15.6, 10.5), (-39.6, -10.2, 18.0), None)])  # finger hollow under the power button
    out = [case]
    for name, x in BUTTONS:

        def dome(r):
            return -17.45 + 0.75 * (r / 4.15) ** 2

        rings = [geo.xz([(x + r * math.cos(k * math.pi / 18), BUTTON_Z + r * math.sin(k * math.pi / 18)) for k in range(36)], y)
                 for r, y in ((4.15, -14), (4.15, dome(4.15) + 0.25), (3.95, dome(3.95)), (3, dome(3)), (1.8, dome(1.8)), (0.6, dome(0.6)))]  # fmt: skip
        cap = geo.loft("button", rings, m["button"], cap0=False)
        picture = geo.wrap_decal(
            "d_" + name,
            lambda u, v, x=x: Vector(
                (x + 8.2 * u, min(dome(math.hypot(8.2 * u, 8.2 * v)), -16.6) - 0.07, BUTTON_Z + 8.2 * v)
            ),
            m["decal"],
            arts[name][0],
            8,
            8,
        )
        out += key(name, cap, picture)
    for cz, up in ((16.0, True), (8.3, False)):
        p = arched(cz, up)
        bar = geo.loft(
            "button",
            [
                geo.xz(p, -14),
                geo.xz(p, -16.8),
                geo.xz(inset(p, 0.06), -17.0),
                geo.xz(inset(p, 0.18), -17.16),
                geo.xz(inset(p, 0.36), -17.26),
                geo.xz(inset(p, 0.6), -17.3),
            ],
            m["button"],
            cap0=False,
        )
        out += key("up" if up else "down", bar)
    out += key("power", block("power", (-40.0, -17.6, 10.7), (-35.05, -15.6, 17.8), m["teal"], 0.4, 3))
    c = (-37.6, 14.2)
    out += key("power", geo.cylinder("sun", 0.92, -17.8, -17.4, "y", m["tealdark"], c, 8, 0.15))
    for k in range(6):
        t = math.radians(90 + 60 * k)
        ray = geo.box("sun", (0.36, 0.2, 0.85), (0, -17.62, 1.25), m["tealdark"], 0.09, 1)
        geo.move(ray, (c[0], 0, c[1]), (0, math.degrees(t) - 90, 0))
        out += key("power", ray)
    out.append(block("ledge", (-39.4, -15.55, 10.0), (-34.0, -14.6, 18.6), m["case"]))
    out.append(block("fill_front", (-37.8, -13.9, 9.8), (37.8, -13.5, 19.5), m["void"]))
    z = H - 6.7
    out.append(parts.wide(m, arts, "logo", 16.0, (-21.4, -T - 0.03, z + 2.05)))
    out.append(parts.wide(m, arts, "threecom", 8.75, (27.6, -T - 0.03, H - 5.2)))
    return out


def glass(m, arts):
    """The picture lies on 160 x 220 dots of one pitch: 160 of LCD and 60 of the printed strip, which is an opaque print before it."""
    screen, edge = geo.crt_glass(63.6, 87.0, 0, GLASS, AT_RASTER[1], RASTER, m["screen"], m["tube"])
    for ob in (screen, edge):
        geo.move(ob, (AT_RASTER[0], 0, 0))
    x0, z0, x1, z1 = prints.STRIP
    strip = geo.decal(
        "silk",
        x1 - x0,
        z1 - z0,
        ((x0 + x1) / 2, GLASS - 0.05, (z0 + z1) / 2),
        (1, 0, 0),
        (0, 0, 1),
        m["glossy"],
        arts["silk"][0],
    )
    # a dark wall behind the glass, or its green back shows down the empty stylus channel
    wall = block("wall", (-31.2, GLASS + 0.5, 23.0), (33.4, GLASS + 0.8, 111.2), m["void"])
    return screen, [edge, strip, wall]


# --- back ------------------------------------------------------------------


def screw(m, x, z, y, r):
    head = geo.cylinder("screw", r, y - 1.5, y, "y", m["screw"], (x, z), 20, 0.25)
    for w, h in ((r * 1.25, r * 0.3), (r * 0.3, r * 1.25)):
        geo.cut(head, [block("c", (x - w / 2, y - 0.8, z - h / 2), (x + w / 2, y + 1, z + h / 2), None)])
    return head


def foot(m, x, z):
    pts = [(-1.4 + 2.8 * i / 8, 0.75 * math.sqrt(max(0, 1 - ((i - 4) / 4) ** 2))) for i in range(9)]
    loop = [*pts, (1.4, -0.5), (-1.4, -0.5)]
    return geo.loft(
        "foot",
        [[Vector((x + u * k, v * k, z + s)) for u, v in loop] for s, k in ((-3.7, 0.96), (3.6, 1), (3.75, 0.7))],
        m["case"],
    )


def back(m, arts):
    """(back moulding and what stays on it, battery cover)."""
    case = shell("back", lower(), SEAM - 0.08, 0, m["case"], EDGE)
    cover = lifted(
        case,
        "cover",
        [((COVER[0], -1.5, COVER[2]), (COVER[1], 1, COVER[3])), ((-41, -2.7, 17.4), (-38.5, 1, 47.6))],
        0.14,
    )
    lid = lifted(
        case, "memory_door", [((-37.5, -1.6, 72.4), (33.0, 1, H + 1)), ((-37.5, -4.6, H - 1.7), (33.0, 1, H + 1))], 0.1
    )
    geo.cut(case, [geo.loft("c", [geo.xz(inset(upper(), 1.8), y) for y in (-9, -2.5)], None)])
    geo.cut(case, [block("c", (CELLS[0][0], -9.5, CELLS[0][2]), (CELLS[1][0], 1, CELLS[1][2]), None)])
    tab = shell("tab", geo.rrect(72.6, 14, (1.5, 0.5, 0.5, 1.5), 4, 0, 7), -4.2, -12.6, m["case"], 0.7)
    x0, x1, top = PORT
    for ob in (case, tab):
        geo.cut(ob, [block("c", (x0, -9.4, -2), (x1, 1, top), None)])
    for s in (-1, 1):
        geo.cut(tab, [bore(2.6, s * 33.6, 4.2, -6.4, -3)])
        geo.cut(tab, [block("c", (s * 37 - 2.5, -9.1, 3.8), (s * 37 + 2.5, -7.0, 7.6), None)])
        geo.cut(case, [bore(2.6, s * 33.6, 4.2, -9, 1)])
    out = [tab, lid, *(screw(m, s * 33.6, 4.2, -5.0, 2.15) for s in (-1, 1))]
    # contacts
    out.append(block("board", (x0 - 0.5, -5.5, 2.35), (x1 + 0.5, -4.5, top + 1.5), m["board"]))
    out.append(block("mask", (x0 - 0.5, -4.5, 2.75), (x1 + 0.5, -4.44, top + 1.5), m["void"]))
    out += [
        block("pad", (9.65 - 1.985 * i - 0.78, -4.5, 3.2), (9.65 - 1.985 * i + 0.78, -4.38, top + 1), m["gold"])
        for i in range(10)
    ]
    # label with reset hole and screw, the bulge and the small hole beside it
    geo.cut(case, [block("c", (-35.35, -0.3, 47.95), (6.5, 1, 66.8), None)])
    for r, x, z, y in ((2.55, -27.5, 51.6, -2.0), (0.65, -20.5, 53.2, -2.0), (0.85, -2.0, 69.3, -2.0)):
        geo.cut(case, [bore(r, x, z, y, 1)])
    out.append(
        face_plate(
            "label",
            (-6.4, 48.05, 35.25, 66.7),
            ((27.5, 51.6, 2.62), (20.5, 53.2, 0.7)),
            -0.22,
            arts["label"][0],
            m["plate"],
        )
    )
    out.append(screw(m, -27.5, 51.6, -0.9, 2.15))
    out += [
        geo.cylinder("hole", r, -1.95, -1.9, "y", m["void"], (x, z), 12)
        for r, x, z in ((0.6, -20.5, 53.2), (0.8, -2.0, 69.3))
    ]
    out.append(geo.loft("bulge", [geo.xz([(15.5 + r * math.cos(k * math.pi / 24), 60 + r * math.sin(k * math.pi / 24)) for k in range(48)], y)
                                  for r, y in ((7.8, -0.2), (7.75, 0.05), (7.6, 0.35), (7.35, 0.62), (7.0, 0.82), (6.6, 0.92), (6.2, 0.95))], m["case"]))  # fmt: skip
    # contrast wheel in its notch, stylus channel
    geo.cut(case, [block("c", (-42, -9, 51.8), (-38.5, -1.3, 63.6), None)])
    n = 72
    rim = [
        (
            -31.7 + (8.3 if k % 2 else 7.95) * math.cos(2 * math.pi * k / n),
            57.7 + (8.3 if k % 2 else 7.95) * math.sin(2 * math.pi * k / n),
        )
        for k in range(n)
    ]
    out.append(geo.loft("wheel", [geo.xz(rim, y) for y in (-7.0, -4.6)], m["wheel"]))
    ring = geo.loft(
        "lip",
        [geo.xz(inset(upper(), d), y) for d, y in ((0.55, -9.4), (0.55, -7.0), (1.75, -7.0), (1.75, -9.4))],
        m["case"],
        closed=True,
    )
    geo.cut(ring, [block("c", (-42, -10, 51.8), (-38.5, -1.3, 63.6), None)])
    geo.cut(ring, [block("c", (-50, -12, -5), (50, 0, 12), None)])
    for ob in (case, ring):
        geo.cut(ob, [geo.cylinder("c", 2.75, 104, 124, "z", None, PEN, 28)])
        geo.cut(ob, [block("c", (36.6, -6.9, 94.4), (42, -3.5, 124), None)])
    out.append(ring)
    out.append(block("fill_seam", (-37.0, -8.7, 9.6), (37.0, -7.4, 10.4), m["void"]))
    out.append(block("channel", (36.0, -7.4, 93.6), (37.0, -3.0, 116.5), m["void"]))
    out += [foot(m, x, z) for x, z in ((36.4, 113.4), (-33.5, 113.2), (36.9, 14.6), (-34.0, 14.2))]
    return [case, *out, *cells(m, arts)], cover_inside(m, arts, cover)


def cells(m, arts):
    """The compartment of the two AAA cells: open tray, springs, contacts and ribs."""
    lo, hi = CELLS
    tray = block("tray", (lo[0] - 1, lo[1] - 1, lo[2] - 1), (hi[0] + 1, -2.0, hi[2] + 1), m["inner"])
    geo.cut(tray, [block("c", lo, (hi[0], 1, hi[2]), None)])
    mid = (lo[2] + hi[2]) / 2
    out = [tray]
    out += [
        block("rib", (a, lo[1] - 0.2, mid - 0.4), (b, -9.5, mid + 0.4), m["inner"], 0.25)
        for a, b in ((-1.5, hi[0]), (lo[0], -25))
    ]
    out += [
        block("rib", (x - 0.4, lo[1] - 0.2, lo[2] - 0.2), (x + 0.4, -7.5, lo[2] + 1.9), m["inner"], 0.2)
        for x in (2.7, -8.7, -20.3)
    ]
    for z in (mid - 6.3, mid + 6.3):
        pts = []
        for k in range(43):
            t, a = k / 42, 2 * math.pi * 3.5 * k / 42
            r = 3.7 - 1.5 * t
            pts.append((hi[0] - 0.4 - 5.0 * t, -6.6 + r * math.cos(a), z + r * math.sin(a)))
        out.append(geo.tube("spring", pts, 0.34, m["steel"], 6, 1))
    out.append(block("contact", (lo[0] - 0.1, -10.2, lo[2] + 1.6), (lo[0] + 0.45, -3.2, hi[2] - 1.6), m["steel"], 0.15))
    out.append(
        geo.decal("d_cells", 40, 21, (-11.5, lo[1] + 0.03, mid), (-1, 0, 0), (0, 0, 1), m["decal"], arts["cells"][0])
    )
    return out


def scoop(cover):
    """Hollow for the thumb: a half ellipse that deepens toward its straight edge, which is a small step."""
    x, z, a, b = -2.4, 32.8, 8.3, 7.25
    rings = [geo.xz([(x + a * k * math.cos(t), z + b * k * math.sin(t)) for t in (math.pi * (i / 16 - 0.5) for i in range(17))], y)
             for k, y in ((1.0, 0.6), (1.0, -0.02), (0.86, -0.3), (0.7, -0.55), (0.5, -0.78), (0.25, -0.95), (0.04, -1.0))]  # fmt: skip
    geo.cut(cover, [geo.loft("c", rings, None)])


def cover_inside(m, arts, cover):
    scoop(cover)
    out = [cover]
    out += [block("rail", (-38.0, -1.9, z - 0.5), (13.0, -1.4, z + 0.5), m["case"], 0.2) for z in (21.6, 44.0)]
    out.append(block("latch", (11.5, -2.3, 31.0), (15.2, -1.66, 34.6), m["case"], 0.25))
    out.append(
        geo.decal("sticker", 36, 15.4, (-12.5, -1.53, 32.8), (1, 0, 0), (0, 0, 1), m["plate"], arts["sticker"][0])
    )
    return out


def stylus(m):
    """99 mm long, three grooves, a point, and the ribbed clip that lies in the side of the case."""
    x, y = PEN
    end = H - 1.0
    tip = end - 99.0
    prof = [(tip, 0.35), (tip + 0.5, 0.55), (tip + 6, 1.35), (tip + 12.6, 2.4), (tip + 12.6, 2.15), (tip + 13.1, 2.15), (tip + 13.1, 2.45), (tip + 16.5, 2.45), (tip + 16.5, 2.17), (tip + 17.0, 2.17), (tip + 17.0, 2.45), (tip + 20, 2.45), (tip + 20, 2.2),
            (tip + 20.5, 2.2), (tip + 20.5, 2.4), (end - 1.0, 2.4), (end - 0.3, 2.15), (end, 1.6)]  # fmt: skip
    rings = [
        [Vector((x + r * math.cos(k * math.pi / 12), y + r * math.sin(k * math.pi / 12), z)) for k in range(24)]
        for z, r in prof
    ]
    out = [geo.loft("pen", rings, m["case"])]
    # clip outline in x, z: it leaves the barrel at the top and springs outwards
    side = [
        (37.4, end - 2.4),
        (38.6, end - 5),
        (38.2, end - 22),
        (38.4, end - 23.3),
        (39.2, end - 23.3),
        (39.6, end - 20),
        (39.9, end - 12),
    ]
    for k in range(5):
        z = end - 9.4 + 1.75 * k
        side += [(40.0, z), (39.45, z + 0.12), (39.45, z + 0.55), (40.15, z + 0.75), (40.2, z + 1.5)]
    side += [(40.0, end), (36.0, end), (36.0, end - 2.4)]
    # the ribbed end stands out of the case, 2 mm at the top (SCALED)
    side = [(a + (2.0 * (b - (end - 23.3)) / 23.3 if a > 38 else 0), b) for a, b in side]
    clip = geo.loft("clip", [[Vector((a, y + d, b)) for a, b in side] for d in (-1.45, 1.45)], m["case"])
    geo.bevel(clip, 0.2, 2)
    return [*out, clip]


def far(m, arts):
    """Outline for the far version: the case with its glass set in."""
    p = [
        (-38, 8),
        (-20, 4),
        (0, 1.5),
        (14, 1.6),
        (28, 4),
        (39, 8),
        (40, 10),
        (40, H - 2),
        (38.5, H),
        (-38.5, H),
        (-40, H - 2),
        (-40, 10),
    ]
    k = m["case"]
    opening = [
        (-29.9, 26),
        (-15, 26),
        (0, 26),
        (12, 26),
        (24, 26),
        (32.2, 26),
        (32.2, 60),
        (32.2, 90),
        (32.2, 110),
        (-29.9, 110),
        (-29.9, 90),
        (-29.9, 60),
    ]
    rings = [
        geo.xz(p, 0),
        geo.xz(p, -16.6),
        geo.xz(inset(p, 0.8), -T - 0.35),  # in front of the buttons, or their pictures bake in fragments
        geo.xz(opening, -T - 0.35),
        geo.xz(opening, GLASS + 0.15),
    ]
    x0, z0, x1, z1 = -29.8, 26.1, 32.1, prints.STRIP[3]
    strip = geo.face(
        "f",
        [(x0, GLASS - 0.06, z0), (x1, GLASS - 0.06, z0), (x1, GLASS - 0.06, z1), (x0, GLASS - 0.06, z1)],
        (0, -1, 0),
        k,
    )
    return [geo.loft("f", rings, k), strip]
