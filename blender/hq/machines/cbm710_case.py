"""Commodore CBM 720: base, hood, dark band and the keyboard's case. Own frame, mm: x to the right seen from the front, y to the rear,
z = 0 the flat underside (the feet reach lower). y = 0 is the rear edge of the keys' field, as in cbm610_keys.
The figures come from seven photographs solved together (cbm710.sources.md, "How the sizes were found")."""

import math

import geo
from machines import cbm610_case as low
from machines import cbm610_keys as keys

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

NOSE, REAR = -182.0, 412.0
PANEL = 381.3  # rear face of the connector panel
FEET = 3.0
WALL = 2.6
GAP = 1.0
SLOPE, DECK = 14.33, 68.6  # slope of the keys, height of their field's rear edge
CREST = (28.0, 80.5)  # top of the joint between keyboard and base, y and z
FOOT = (58.0, 25.5)  # its lower end on the parting line; from there it runs straight down
BAND, HOOD, TOP = 112.0, 121.3, 141.5
AXIS = (0.0, 224.5)  # of the display's foot
WIDE = 232.5


def lay(ob, lift=0.0):
    """Lay an object built flat (y = -distance down the deck, z = height over it) on the keyboard."""
    ob.data.transform(Matrix.Translation(Vector((0, 0, DECK + lift))) @ Matrix.Rotation(math.radians(SLOPE), 4, "X"))
    return ob


def half(y):
    """Half the width at the parting line, without the corners: widest at the joint."""
    if y < 40:
        return WIDE - 22 * ((40 - y) / 205) ** 1.7
    return WIDE - 27 * ((y - 40) / 360) ** 2.2


def seam(y):
    if y < FOOT[0]:
        return 14 + (y - NOSE) * 11.5 / 240
    return 25.5 + (y - FOOT[0]) * 20.5 / 350


def lean(z, z0):
    """How far a flank has come in at height z."""
    return 28 * max(0.0, (z - z0) / (BAND - z0)) ** 1.9


def ring(z, side, y0, y1, rf, rr, n=9, seg=5):
    """Outline seen from above, counter-clockwise. z: height or a function of y; side: a function of y, how far the flanks are in."""
    high = z if callable(z) else lambda y: z

    def w(y):
        return half(y) - side(y)

    right = []
    for i in range(seg + 1):
        t = math.pi / 2 * i / seg
        right.append((w(y0 + rf) - rf * (1 - math.sin(t)), y0 + rf * (1 - math.cos(t))))
    for i in range(1, n):
        y = y0 + rf + (y1 - y0 - rf - rr) * i / n
        right.append((w(y), y))
    for i in range(seg + 1):
        t = math.pi / 2 * i / seg
        right.append((w(y1 - rr) - rr * (1 - math.cos(t)), y1 - rr * (1 - math.sin(t))))
    pts = right + [(-x, y) for x, y in reversed(right)]
    return [Vector((x, y, high(y))) for x, y in pts]


def front_at(z):
    """Front of the base at height z: back under the keyboard, then the 45 degree face of the badge."""
    if z <= CREST[1]:
        return FOOT[0] + 1 - (z - FOOT[1]) * (FOOT[0] - CREST[0]) / (CREST[1] - FOOT[1])
    return CREST[0] + 1 + (z - CREST[1]) * (66 - CREST[0] - 1) / (HOOD - CREST[1])


def level(t):
    """Height of the ring t (0 = parting line, 1 = foot of the band) as a function of y."""
    return lambda y: seam(max(y, FOOT[0])) + (BAND - seam(max(y, FOOT[0]))) * t


CREASE = (CREST[1] - 25.5) / (BAND - 25.5)


def base_rings(d=0.0):
    out = []
    for t, rf in (
        (0, 5),
        (0.1, 5),
        (0.22, 5),
        (0.36, 6),
        (0.5, 7),
        (CREASE - 0.02, 9),
        (CREASE, 10),
        (CREASE + 0.02, 12),
        (0.76, 15),
        (0.88, 19),
        (1, 23),
    ):
        ease = 0.7 if abs(t - CREASE) < 0.01 else 0.0  # the edge over the joint is not sharp
        y0 = front_at(25.5 + (BAND - 25.5) * t) + ease + d
        rear = REAR - 24 * t**1.6
        side = lambda y, t=t: 28 * t**1.9 + d  # noqa: E731
        out.append(
            ring(
                lambda y, t=t: level(t)(y) - (d * 0.4 if t == 1 else 0),
                side,
                y0,
                (rear if not d else PANEL - 2.5),
                max(rf - d, 2),
                26 if not d else 6,
            )
        )
    return out


def base(m):
    """Upper shell of the base, hollow from the start: outside upwards, a ledge under the band, inside down again."""
    outer, inner = base_rings(), base_rings(WALL)
    ledge = ring(BAND, lambda y: 38, FOOT[0] + 14, REAR - 36, 13, 14)
    under = ring(BAND - WALL, lambda y: 38, FOOT[0] + 14, REAR - 36, 13, 14)
    ob = geo.loft("shell_base", [*outer, ledge, under, *inner[::-1]], m["case"], closed=True)
    r, x, z = 7.0, 169.3, 76.2  # opening round the connector panel
    arc = [math.pi / 2 * i / 5 for i in range(6)]
    pts = [
        (-x, -30),
        (x, -30),
        *((x - r + r * math.cos(a), z - r + r * math.sin(a)) for a in arc),
        *((-x + r - r * math.sin(a), z - r + r * math.cos(a)) for a in arc),
    ]
    geo.cut(ob, [geo.prism("t", pts, "y", PANEL - 8, REAR + 20, None)])
    geo.shade(ob, math.radians(30))
    return ob


def belly(y):
    """Lower end of the tray's round flank."""
    if y < FOOT[0]:
        return 4.5 + (y - NOSE) * 5.5 / 231
    return 10 + (y - FOOT[0]) * 14 / 336


def tray_rings(d=0.0):
    y0 = FOOT[0] + 1.2 + d
    end = REAR if not d else PANEL - 2.5
    out = [
        ring(lambda y: seam(max(y, FOOT[0])) - GAP + (0 if not d else 0.4), lambda y: d, y0, end, 4, 26 if not d else 6)
    ]
    for i in range(1, 7):
        t = math.pi / 2 * i / 6
        q, s = 1 - math.cos(t) ** 0.75, math.sin(t)
        out.append(
            ring(
                lambda y, s=s: seam(max(y, FOOT[0])) - GAP - (seam(max(y, FOOT[0])) - GAP - belly(y) - d) * s,
                lambda y, q=q: 30 * q + d,
                y0,
                end - (28 * q if not d else 0),
                4,
                26 if not d else 6,
            )
        )
    if not d:
        out += [
            ring(lambda y: belly(y) - 0.1, lambda y: 32, y0, REAR - 28.6, 4, 12),
            ring(0, lambda y: 41, y0, REAR - 32, 4, 10),
        ]
    else:
        out += [
            ring(lambda y: belly(y) + d - 0.2, lambda y: 34 + d, y0, end, 4, 5),
            ring(d, lambda y: 42 + d, y0, end, 4, 5),
        ]
    return out


def tray(m):
    ob = geo.loft("shell_tray", tray_rings(), m["tray"])
    geo.cut(ob, [geo.loft("t", [[p + Vector((0, 0, 9)) for p in tray_rings(WALL)[0]], *tray_rings(WALL)], None)])
    geo.cut(ob, [geo.box("t", (338.6, 60, 120), (0, PANEL + 24, -20), None, 0)])
    y = FOOT[0]
    geo.cut(
        ob, [geo.prism("t", geo.rrect(76, 17, 5, 3, 130.6, 15.6), "y", y - 4, y + 6, None)]
    )  # way in for the keyboard's plug
    geo.cut(
        ob, [geo.box("t", (34, 3.2, 14), (s * 163, 124 + i * 6.7, -4), None, 0) for s in (-1, 1) for i in range(25)]
    )
    geo.shade(ob, math.radians(30))
    ob.data.materials.append(m["shield"])  # conductive paint inside
    for f in ob.data.polygons:
        c = f.center
        if (
            c.z > 2
            and (f.normal.z > 0.9 or f.normal.x * c.x < -1)
            and abs(c.x) < half(c.y) - 1.2
            and c.z < seam(max(c.y, FOOT[0])) - GAP - 0.3
        ):
            f.material_index = len(ob.data.materials) - 1
    return ob


# --- hood ----------------------------------------------------------------------

# height, then how far side, front and rear have come in from the lower edge
SHAPE = [(HOOD, 0, 0, 0), (124.2, 1.0, 2.6, 1.6), (128, 3.2, 6.4, 4.4), (131.8, 6.2, 10.8, 8.2), (135.4, 10.2, 15.6, 13.2), (138.2, 15.4, 21.2, 19.6), (140.3, 22, 28, 27),
         (141.3, 30, 37, 36), (TOP, 40, 48, 46)]  # fmt: skip


def hood_ring(z, s, f, r, d=0.0):
    return ring(
        z,
        lambda y: 34 - 3 * max(0.0, min(1.0, (y - 66) / 310)) + s + d,
        66 + f + d,
        383.5 - r - d,
        max(24 - (s + f) / 7, 12),
        max(24 - (s + r) / 7, 12),
    )


FIELD = (299.0, 351.0, 135.5, 102.0)  # slots: front and rear edge, half width, radius of the bow round the foot
SLOT, SLOTS = 6.15, 44


def dish(r, z0, z1, n=48):
    return geo.cylinder("t", r, z0, z1, "z", None, AXIS, n)


def hood(m):
    ob = geo.loft("hood", [hood_ring(*q) for q in SHAPE], m["case"])
    inner = [
        hood_ring(HOOD - 8, 0, 0, 0, WALL),
        *(hood_ring(z - (WALL if z > 130 else 0), s, f, r, WALL) for z, s, f, r in SHAPE),
    ]
    geo.cut(ob, [geo.loft("t", inner, None)])
    y0, y1, w, r = FIELD
    x = math.sqrt(r * r - (y0 - AXIS[1]) ** 2)
    a = math.atan2(y0 - AXIS[1], x)
    bow = [
        (AXIS[0] + r * math.cos(a + (math.pi - 2 * a) * i / 16), AXIS[1] + r * math.sin(a + (math.pi - 2 * a) * i / 16))
        for i in range(17)
    ]
    geo.cut(ob, [geo.prism("t", [(-w, y0), (-w, y1), (w, y1), (w, y0), *bow][::-1], "z", TOP - 1.3, TOP + 9, None)])
    tools = []
    for i in range(SLOTS):
        c = (i - (SLOTS - 1) / 2) * SLOT
        lo = y0 + 1.5
        if abs(c) < x:
            lo = max(lo, AXIS[1] + math.sqrt(r * r - c * c) + 2.5)
        tools.append(
            geo.prism("t", geo.rrect(3.4, y1 - 1.5 - lo, 1.2, 1, c, (lo + y1 - 1.5) / 2), "z", 120, TOP + 9, None)
        )
    geo.cut(ob, tools)
    geo.cut(ob, [dish(86.0, TOP - 1.0, TOP + 9)])
    geo.cut(ob, [dish(46, 110, TOP + 9)])
    geo.shade(ob, math.radians(24))
    return ob


def slope_point(q, lift=0.0, x=0.0):
    """Point of the 45 degree front, q mm down from the hood's lower edge."""
    a = Vector((x, 66.0, HOOD))
    b = Vector((x, CREST[0] + 1, CREST[1]))
    u = (b - a).normalized()
    return a + u * q + Vector((0, -u.z * -1, -u.y)).normalized() * lift


def badge(m, arts):
    """The printed plate: it interrupts the band and reaches down over the front."""
    w, h, r = 164.0, 47.3, 9.0
    pts = [(-w, 0), (-w, h - r), *((-w + r - r * math.cos(t), h - r + r * math.sin(t)) for t in (0.4, 0.8, 1.2)), (-w + r, h), (w - r, h),
           *((w - r + r * math.sin(t), h - r + r * math.cos(t)) for t in (0.4, 0.8, 1.2)), (w, h - r), (w, 0)]  # fmt: skip
    ob = geo.loft("plate_badge", [[slope_point(q, d, x) for x, q in pts] for d in (-1.0, 0.75, 0.95)], m["plate"])
    lay_ = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["badge720"][0]
    o, down = slope_point(0), (slope_point(1) - slope_point(0))
    for p in ob.data.polygons:
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            q = min(max((c - o).dot(down), 0.2), h - 0.2)
            lay_[li].uv = (u0 + (u1 - u0) * (min(max(c.x, -w + 0.2), w - 0.2) / (2 * w) + 0.5), v1 - (v1 - v0) * q / h)
    geo.shade(ob, math.radians(30))
    return ob


def band(m):
    """Dark ring between base and hood: plain in front and at the corners, from y = 119 to the rear a row of fins with open gaps."""
    lo, hi, y0 = BAND - 0.2, HOOD + 0.3, 119.0
    f = lambda y: 34 - 3 * max(0.0, min(1.0, (y - 66) / 310))  # noqa: E731
    outer = [ring(lo, lambda y: 28.4, 58.0, REAR - 24.6, 23, 25), ring(hi, lambda y: f(y) + 0.4, 66.4, 383.0, 24, 24)]
    inner = [ring(hi, lambda y: f(y) + 11, 77, 372, 14, 14), ring(lo, lambda y: 39, 72, REAR - 37, 13, 14)]
    ob = geo.loft("band", [*outer, *inner], m["band"], closed=True)
    geo.cut(ob, [geo.box("t", (480, 330, 40), (0, y0 + 165, 100), None, 0)])
    geo.shade(ob, math.radians(30))
    out = [ob]
    # the way along the band's lower outer edge, corner included
    path = ring(lo, lambda y: 28.4, 58.0, REAR - 24.6, 23, 25, 40, 10)
    path = [p for p in path[: len(path) // 2] if p.y > y0] + [Vector((0, REAR - 24.6, lo))]
    run = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    p, n = 6.7, int(run[-1] / 6.7)
    for i in range(n + 1):
        s = run[-1] - i * p
        k = next((k for k in range(len(run) - 1) if run[k + 1] >= s), len(run) - 2)
        t = (s - run[k]) / (run[k + 1] - run[k])
        c, d = path[k].lerp(path[k + 1], t), (path[k + 1] - path[k]).normalized()
        nor = Vector((d.y, -d.x, 0))
        h = hi - lo
        quad = [c + nor * 0.2, c - nor * 4.6 + Vector((0, 0, h)), c - nor * 11 + Vector((0, 0, h)), c - nor * 11]
        for sx in (1, -1) if i else (1,):
            q = [Vector((v.x * sx, v.y, v.z)) for v in quad]
            e = Vector((d.x * sx, d.y, 0)) * 1.6
            out.append(geo.loft("fin", [[v - e for v in q], [v + e for v in q]], m["band"]))
    return out


def liner(m):
    """Darkness behind the fins of the closed machine, and the woven screen under the slots."""
    o = ring(BAND + 0.15, lambda y: 28.05, 96, REAR - 24.1, 10, 26)
    a = ring(BAND + 0.15, lambda y: 41, 97, REAR - 39, 10, 12)
    b = ring(HOOD + 8, lambda y: 47, 96, REAR - 45, 10, 12)
    return [geo.loft("fill_liner", [o, a, b], m["void"], False, True)]


def mesh(m, arts):
    out = []
    for i in range(6):
        out.append(
            geo.decal("mesh", 46, 56, (-115 + 46 * i, 325, TOP - 7.5), (1, 0, 0), (0, 1, 0), m["deep"], arts["mesh"][0])
        )
    return out


def disc(x, y, r, z):
    return [Vector((x + r * math.cos(math.tau * i / 14), y + r * math.sin(math.tau * i / 14), z)) for i in range(14)]


def underside(m):
    o = []
    for x, y in ((-160, 84), (160, 84), (-150, 358), (150, 358)):
        o.append(geo.loft("foot", [disc(x, y, 10.0, 0.2), disc(x, y, 10.0, -2.2), disc(x, y, 9.0, -FEET)], m["rubber"]))
    for x in (-150, -50, 50, 150):
        o += low.screw(m, (x, PANEL - 8, -1.2), "-z", 3.0)
    # dark line in the parting gap
    y = [FOOT[0] + 1.2, *(FOOT[0] + 6 + i * 12 for i in range(28))]
    for s in (-1, 1):
        for p, q in zip(y, y[1:], strict=False):
            f = [Vector((s * (half(v) - 0.7), v, seam(v) + d)) for v, d in ((p, -1.4), (q, -1.4), (q, 0.4), (p, 0.4))]
            o.append(geo.face("seamline", f, (s, 0, 0), m["void"]))
    return o


# --- keyboard ------------------------------------------------------------------


def deck(y):
    return DECK + math.tan(math.radians(SLOPE)) * y


def ledge(y):
    """Middle of the keyboard's top: the deck, then a rise to the joint."""
    if y > 15:
        t = (y - 15) / (CREST[0] - 15)
        return deck(15) + (CREST[1] - deck(15)) * t**1.35
    return deck(y)


def kb_section(y, d=0.0):
    """Half contour of the keyboard's upper shell at y, from the parting line to the middle of its top."""
    r = 17.0
    e = y - NOSE - d
    cut = r - math.sqrt(max(0.0, r * r - (r - max(e, 0.0)) ** 2)) if e < r else 0.0
    w = half(y) - cut - d
    z0, top = seam(y), ledge(y) - d
    nose = 13.0
    if e < nose:
        top = z0 + 3 + (top - z0 - 3) * math.sqrt(max(0.0, 1 - ((nose - e) / nose) ** 2))
    h = max(top - z0, 1.2)
    rz = min(18.0, h * 0.72)
    rx = 25.0 * min(1.0, h / 26)
    pts = [(w, z0 - (7 if d else 0))]
    for i in range(4):
        z = z0 + (h - rz) * i / 3
        pts.append((w - lean(z, z0) * 0.8, z))
    x1, z1 = pts[-1]
    for i in range(1, 8):
        a = math.pi / 2 * i / 7
        pts.append((x1 - rx * (1 - math.cos(a)) ** 1.15, z1 + rz * math.sin(a)))
    return pts, w


def kb_rows(d=0.0, end=None):
    ys = [0, 0.8, 2.2, 4.4, 7.4, 11, 15.5, 21] if not d else [0, 2, 6, 12, 20]
    ys = [NOSE + d + q for q in ys] + [
        -140,
        -120,
        -95,
        -70,
        -45,
        -20,
        0,
        8,
        15,
        18,
        21,
        24,
        CREST[0],
        34,
        46,
        end or 62,
    ]
    rows = []
    for y in ys:
        p, w = kb_section(min(y, CREST[0]), d)
        q = [(a + (half(y) - half(CREST[0]) if y > CREST[0] else 0), b) for a, b in p]
        rows.append((y, q, w))
    return rows


def bowed(rows):
    """Whole contours; the front edge is an arc whose ends lie 9 mm further back."""
    out = []
    for y, pts, w in rows:
        lp = (
            pts
            + [(pts[-1][0] * q, pts[-1][1]) for q in (0.5, 0.0, -0.5)]
            + [(-x, z) for x, z in reversed(pts)]
            + [(pts[0][0] * q, pts[0][1]) for q in (-0.5, 0.0, 0.5)]
        )
        k = min(1.0, max(0.0, (-95 - y) / 70))
        out.append([Vector((x, y + 9 * k * (x / w) ** 2, z)) for x, z in lp])
    return out


def back_tool(d=0.0):
    """Everything behind the keyboard's slanted rear face, to be cut off; d: that much further in."""
    a, b = CREST, FOOT
    return geo.prism(
        "t",
        [(a[0] - d, 100), (a[0] - d, a[1] + 0.6), (b[0] - d, b[1]), (b[0] - d, -20), (200, -20), (200, 100)][::-1],
        "x",
        -300,
        300,
        None,
    )


def joint(m):
    """Dark walls of the 1 mm gap between base and keyboard, a little below the surface: stand-ins, away when the keyboard is."""
    up = [(x - 0.35, max(z - (0.35 if i > 5 else 0), FOOT[1])) for i, (x, z) in enumerate(kb_section(CREST[0])[0])]
    top = [(x, z) for x, z in up] + [(-x, z) for x, z in reversed(up)]
    lo = [(x - 0.9 * (1 if x > 0 else -1), z + 0.4) for x, z in kb_tray_rows()[-1][1]]
    lo = [*lo, *((-x, z) for x, z in reversed(lo))]
    o = []
    for d in (0.08, 0.92):
        at = lambda z, d=d: FOOT[0] + d - (z - FOOT[1]) * (FOOT[0] - CREST[0]) / (CREST[1] - FOOT[1])  # noqa: E731
        n = (0, 1 if d < 0.5 else -1, 0)
        o.append(geo.face("fill_joint", [Vector((x, at(z), z)) for x, z in top], n, m["void"]))
        o.append(geo.face("fill_joint", [Vector((x, FOOT[0] + d, z)) for x, z in lo], n, m["void"]))
    return o


def triangles(ob):
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def kb_top(m):
    ob = triangles(geo.loft("key_top", bowed(kb_rows()), m["case"]))
    geo.cut(ob, [back_tool()])
    inner = triangles(geo.loft("t", bowed(kb_rows(WALL)), None))
    geo.cut(inner, [back_tool(WALL)])
    geo.cut(ob, [inner])
    slab = geo.prism("key_plate", geo.rrect(388, 140, 9, 5, 0, -64.8), "z", -1.4, 0.8, m["case"], 0.55, 2)
    lay(slab)
    for pts in keys.wells():
        for o in (ob, slab):
            geo.cut(o, [lay(geo.prism("t", pts, "z", -30, 20, None))])
    for o in (ob, slab):
        geo.shade(o, math.radians(28))
    return [ob, slab]


def kb_tray_rows(d=0.0):
    rows = []
    r = 17.0
    ys = [0, 0.8, 2.2, 4.4, 7.4, 11, 15.5, 21] if not d else [0, 2, 6, 12, 20]
    for y in [NOSE + d + q for q in ys] + [-140, -100, -60, -20, 20, FOOT[0] + 5]:
        e = y - NOSE - d
        cut = r - math.sqrt(max(0.0, r * r - (r - max(e, 0.0)) ** 2)) if e < r else 0.0
        w, z1 = half(y) - cut - d, seam(y) - GAP
        lo, floor = belly(y), 0.0 if y > -120 else (-120 - y) * 0.055
        k = min(1.0, e / 9)
        if not d:  # the nose is round below as well
            f = math.sqrt(max(0.0, 1 - (1 - k) ** 2))
            lo, floor = z1 - 3 - (z1 - 3 - lo) * f, z1 - 3 - (z1 - 3 - floor) * f
        rx = min(24.0, (z1 - lo) * 1.6 + 4)
        pts = [(w, z1 + (9 if d else 0))]
        for i in range(6):
            t = math.pi / 2 * i / 5
            pts.append((w - rx * (1 - math.cos(t) ** 0.75), z1 - (z1 - lo - d) * math.sin(t)))
        pts += [(w - rx - 3, lo + d - 0.05), (w - rx - 9, floor + d)]
        rows.append((y, pts[::-1], w))
    return rows


def kb_tray(m):
    ob = triangles(geo.loft("key_tray", bowed(kb_tray_rows()), m["tray"]))
    geo.cut(ob, [geo.box("t", (600, 40, 80), (0, FOOT[0] + 20, -20), None, 0)])
    inner = triangles(geo.loft("t", bowed(kb_tray_rows(WALL)), None))
    geo.cut(inner, [geo.box("t", (600, 40, 80), (0, FOOT[0] - WALL + 20, -20), None, 0)])
    geo.cut(ob, [inner])
    geo.shade(ob, math.radians(30))
    o = [ob]
    for x, y in ((-165, -128), (165, -128), (-165, 34), (165, 34)):
        o.append(geo.loft("key_foot", [disc(x, y, 9, 0.6), disc(x, y, 9, -2.2), disc(x, y, 8, -FEET)], m["rubber"]))
    for x, y in ((-198, -148), (0, -160), (198, -148), (-196, 20), (196, 20)):
        o += low.screw(m, (x, y, belly(y) + 0.1 if x else 2.4), "-z", 3.2)
    # the parting line all round
    path = []
    for y in [NOSE + q for q in (0, 0.8, 2.2, 4.4, 7.4, 11, 15.5, 21)] + [
        -140,
        -110,
        -80,
        -50,
        -20,
        5,
        20,
        30,
        40,
        50,
        FOOT[0] - 0.3,
    ]:
        e = y - NOSE
        cut = r_corner(e)
        w = half(y) - cut
        k = min(1.0, max(0.0, (-95 - y) / 70))
        path.append(Vector((w - 0.6, y + 9 * k + 0.4 * (e < 17), seam(y))))
    a = path[0]
    side = (
        [Vector((-p.x, p.y, p.z)) for p in reversed(path)]
        + [Vector((x * a.x, NOSE + 0.5 + 9 * x * x, a.z)) for x in (-0.66, -0.33, 0, 0.33, 0.66)]
        + path
    )
    for p, q in zip(side, side[1:], strict=False):
        f = [
            p + Vector((0, 0, -GAP - 0.4)),
            q + Vector((0, 0, -GAP - 0.4)),
            q + Vector((0, 0, 0.4)),
            p + Vector((0, 0, 0.4)),
        ]
        o.append(geo.face("key_seam", f, Vector((q.y - p.y, p.x - q.x, 0)), m["void"]))
    return o


def r_corner(e, r=17.0):
    return r - math.sqrt(max(0.0, r * r - (r - max(e, 0.0)) ** 2)) if e < r else 0.0


def keyboard(m, arts):
    """The whole keyboard: case, caps, prints and the dark plate under them."""
    caps = [keys.caps(m, arts), *keys.prints(m, arts)]
    caps.append(geo.box("fill_keywell", (386, 130, 0.8), (3, -64, -6.2), m["void"], 0))
    return [*kb_top(m), *kb_tray(m), *(lay(p) for p in caps)]


def far(m):
    """Low silhouette of base and keyboard."""
    k = m["case"]
    a = lambda z, s, y0, y1, r: ring(z, lambda y: s, y0, y1, r, r, 2, 1)  # noqa: E731
    o = [geo.loft("f", [a(0, 40, 59, REAR - 30, 6), a(12, 30, 59, REAR - 26, 8), a(level(0), 0, 59, REAR, 12), a(CREST[1], 12, 28.5, REAR - 9, 12), a(BAND, 28, 58, REAR - 24, 16),
                         a(HOOD, 34, 66, 383.5, 16), a(132, 39, 77, 375, 16), a(140, 53, 92, 360, 14), a(TOP, 72, 112, 340, 12)], k)]  # fmt: skip
    rows = []
    for y in (NOSE, NOSE + 4, NOSE + 16, -100, 15, CREST[0]):
        w = half(y) - r_corner(y - NOSE)
        z = ledge(y) if y > NOSE + 5 else (seam(y) + 5 if y > NOSE else seam(y) + 2)
        rows.append(
            (
                y,
                [(w - 22, 0.5 if y > -160 else 6), (w, seam(y)), (w - 7, seam(y) + (z - seam(y)) * 0.6), (w - 26, z)],
                w,
            )
        )
    y, p, w = rows[-1]
    rows.append((FOOT[0] - 0.5, [p[0], p[1], (p[1][0] - 1, seam(y) + 2), (p[1][0] - 2, seam(y) + 3)], w))
    o.append(geo.loft("f", bowed(rows), k))
    return o
