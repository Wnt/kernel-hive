"""Mouldings of the Power Macintosh G3 All-in-One: tube bezel with the picture tube, painted sides, translucent top and rear panel,
chassis bottom and tilt base. Shapes: g3aio_form.py; sizes and grades: g3aio.sources.md. Frame: x = 0 middle, y = 0 front, z = 0 desk."""

import math

import geo
import pipeline as pl
from machines import g3aio_form as f
from machines import g3aio_milk as milk
from parts import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

WALL = 2.5
CZ = 323.0  # middle of the picture tube
GLASS = (281.0, 218.0)
FRAME = (297.6, 235.0)  # the sloping frame round it, on the face
APEX, RADIUS = 17.0, 900.0
RASTER = (262.0, 196.5)
APPLE = (0.0, 466.0)
MIC = (0.0, 478.5)


def skin(name, rows, mat, out, thick=WALL):
    """Moulding of one wall from a grid of points on its outside; `out` is a direction the first face looks to."""
    n = len(rows[0])
    vs = [tuple(p) for r in rows for p in r]
    fs = [
        (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)
        for i in range(len(rows) - 1)
        for j in range(n - 1)
    ]
    a, b, c = (
        Vector(vs[k])
        for k in (len(rows) // 2 * n + n // 2, len(rows) // 2 * n + n // 2 + 1, (len(rows) // 2 - 1) * n + n // 2)
    )
    # faces run a -> b -> next row: their normal is (b - a) x (next - a) = (b - a) x (a - c)
    if (b - a).cross(a - c).dot(Vector(out)) < 0:
        fs = [q[::-1] for q in fs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if thick:
        s = ob.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset, s.use_even_offset = thick, -1.0, True
        s.thickness_clamp = 1.0
        geo.apply_mods(ob)
    geo.shade(ob, math.radians(40))
    return ob


def caster(ob, way):
    """at(point, up): where a line from `point` along `way` meets the moulding, `up` mm in front of it. For prints on curved skins."""
    from mathutils.bvhtree import BVHTree

    ob.data.calc_loop_triangles()
    tree = BVHTree.FromPolygons(
        [v.co.copy() for v in ob.data.vertices], [tuple(q.vertices) for q in ob.data.loop_triangles]
    )
    way = Vector(way)

    def at(p, up=0.15):
        hit = tree.ray_cast(Vector(p), way)[0]
        return tuple((hit if hit else Vector(p)) - way * up)

    return at


def both(half):
    """Half an outline that starts in the middle, mirrored: from -x to +x."""
    return [(-x, y) for x, y in reversed(half[1:])] + list(half)


# heights of the points along the joint of bezel and side: both use the same, or the joint gapes
ZS = [196.0, 201, 214, 230, 255, 285, 315, 345, 360, 375, 390, 405, 418, 430, 439, 446]


def bezel(m, arts):
    top = f.seam(464) + 1
    rows = []
    n = len(both(f.plan(300, f.seam(300))))
    end = f.lid_side(top)
    for z in ZS:
        rows.append([Vector((x, y, z)) for x, y in both(f.plan(z, f.seam(z)))])
    last = rows[-1]
    span = last[-1].x
    lip = []
    for p in last:
        x = p.x / span * end * 0.999
        y = min(f.brow(x), 60)
        lip.append(Vector((x, y, f.lid(x, y))))
    # the face runs on up to a small round and then back to the joint
    for up, back in ((-7.0, 0.0), (-3.0, 0.05), (-1.0, 0.16), (-0.2, 0.42), (0.0, 1.0)):
        row = []
        for p, e in zip(last, lip, strict=True):
            z = e.z + up
            fx = p.x if back == 0 else p.x + (e.x - p.x) * back
            y0 = f.surface(min(abs(p.x), f.side(f.seam(min(z, 466)), min(z, 466)) - 0.01), min(z, 466))
            row.append(Vector((fx, y0 + (e.y - y0) * back, z)))
        rows.append(row)
    assert all(len(r) == n for r in rows)
    ob = skin("bezel", rows, m["case"], (0, -1, 0))
    w, h = FRAME
    geo.cut(ob, [geo.prism("c", geo.rrect_n(w, h, 5.0, 4, 6, 0, CZ), "y", -20, 60, None)], m["case"])
    geo.cut(ob, [geo.box("c", (3.4, 14, 1.5), (MIC[0], 0, MIC[1] - 0.75), None, 0)], m["gap"])
    parts = [ob, *frame(m)]
    x, z = APPLE
    parts.append(mark(m, arts, "apple", 11.6, (x, f.front(0, z) - 0.12, z)))
    # the finger-wide scoop in front of the microphone
    parts.append(mark(m, arts, "mic", 3.4, (MIC[0], f.front(0, MIC[1]) + 0.0 - 0.14, MIC[1] + 0.4)))
    return parts


def frame(m):
    """Sloping frame from the face down to the glass, then a dark gasket that follows the curve of the tube."""
    loops = []
    for (w, h), r, d in (
        (FRAME, 5.0, 0.0),
        ((FRAME[0] - 1.6, FRAME[1] - 1.6), 4.6, 0.5),
        ((GLASS[0] + 3.4, GLASS[1] + 3.4), 5.0, 8.2),
        (GLASS, 5.0, 9.6),
    ):
        loops.append(
            [
                Vector((x, f.front(x, z) * (1 - 0.35 * min(1, d / 9)) + d, z))
                for x, z in geo.rrect_n(w, h, r, 4, 6, 0, CZ)
            ]
        )
    back = [Vector((x, geo.tube_y(x, z, CZ, APEX, RADIUS) - 1.2, z)) for x, z in geo.rrect_n(*GLASS, 5.0, 4, 6, 0, CZ)]
    slope = geo.loft("frame", [*loops, back], m["case"], False, False)
    ring = [
        [Vector((x, geo.tube_y(x, z, CZ, APEX, RADIUS) + d, z)) for x, z in geo.rrect_n(w, h, r, 4, 6, 0, CZ)]
        for w, h, r, d in (
            (GLASS[0] + 0.4, GLASS[1] + 0.4, 5.0, -1.3),
            (GLASS[0] - 5.0, GLASS[1] - 5.0, 4.0, -1.0),
            (GLASS[0] - 5.4, GLASS[1] - 5.4, 4.0, 0.6),
        )
    ]
    return [slope, geo.loft("gasket", ring, m["black"], False, False)]


def tube(m):
    return geo.crt_face(GLASS[0] + 4, GLASS[1] + 4, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 14, 1.0, 5.0)


YS = [44, 62, 72, 86, 96, 99, 107, 122, 145, 178, 218, 262, 300, 330, 352, 376, 396, 408, 416, 423, 429, 434]


def flank(m, s):
    """One painted side with the hand-wide hollow over the base; s = -1 the viewer's left, 1 the right."""
    rows = []
    for y0 in YS:
        lo, hi = f.bottom(y0), f.wave(y0)
        sc = f.at(SC, y0)
        zs = [
            lo,
            lo + (sc - lo) * 0.5,
            sc - min(1.6, (sc - lo) * 0.2),
            sc,
            *(sc + (hi - sc) * t for t in (0.04, 0.16, *((z - SC[0][1]) / (f.wave(YS[0]) - SC[0][1]) for z in (ZS[0], *ZS[2:])), 1.0)),
        ]
        row = []
        for k, z in enumerate(zs):
            y = f.seam(z) + 0.35 if y0 == YS[0] else y0
            deep = (0.5 * (sc - z) + 2.2 * min(1, (sc - lo) / 12)) if 98 < y0 < 350 and k < 3 else 0.0
            row.append(Vector((s * (f.side(y, z) - deep), y, z)))
        rows.append(row)
    ob = skin("flank", rows, m["case"], (s, 0, 0))
    return ob


SC = [(44, 78.0), (96, 80.0), *f.SCOOP[1:], (352, 98.4), (434, 98.6)]


def hollow(m, s, cast):
    """The long drop-shaped groove near the front edge of each side: walls and floor. Its rim lies on the moulding itself (`cast`),
    or a dark line would open between the two."""
    pts, n = [], 9
    z0, z1 = 307.0, 439.0
    for i in range(n + 1):  # front edge upwards, rear edge down
        t = i / n
        pts.append((t, -1))
    pts += [(1 - i / n, 1) for i in range(n + 1)]

    def ring(shrink, deep):
        out = []
        for t, e in pts:
            z = z0 + (z1 - z0) * t
            half = (
                (1.3 + 3.0 * (1 - t) ** 1.3)
                * shrink
                * math.sin(math.pi * min(1, 0.14 + 0.86 * min(t * 9, (1 - t) * 14, 1)) / 2)
            )
            y = 76.5 - 9.0 * t + e * half
            out.append(Vector((cast((s * 260, y, z), 0)[0] - s * deep, y, z)))
        return out

    return geo.loft(
        "groove", [ring(1.2, -0.03), ring(1.04, 0.05), ring(0.9, 0.9), ring(0.68, 1.9), ring(0.3, 2.4)], m["glow"], False, True
    ), geo.loft("c", [ring(1.04, -4), ring(1.04, 9)], None)


def flanks(m, arts):
    p = []
    for s in (-1, 1):
        ob = flank(m, s)
        cast = caster(ob, (-s, 0, 0))
        drop, tool = hollow(m, s, cast)
        geo.cut(ob, [tool], m["case"])
        p += [ob, drop]
        # the big apple is a window of smoke-grey plastic, set flush
        for name, h, z in (("sideapple", 71.0, 386.0),):
            rect, asp = arts[name]
            w = h * asp

            def at(u, v, w=w, h=h, z=z, s=s, cast=cast):
                return cast((s * 260, 371.0 + (u * w) * s, z + v * h), 0.16)

            p.append(geo.wrap_decal("d_apple", at, m["decal"], rect, 4, 4))
        rect, _ = arts["sideholes"]

        def field(u, v, s=s, cast=cast):
            t = (u + 0.5) if s > 0 else (0.5 - u)
            z = 173.8 + v * 104.0
            y = 215.0 + t * 206.8 + (0.5 - v) * 10.4
            return cast((s * 260, y, z), 0.3)

        p.append(geo.wrap_decal("d_holes", field, m["decal"], rect, 14, 8))
    return p


def top(m):
    """Translucent top panel; its dimples are drawn on milk.png and its normal map."""
    y0s = [
        0.0,
        0.012,
        0.04,
        0.08,
        0.13,
        0.19,
        0.25,
        0.31,
        0.38,
        0.45,
        0.52,
        0.6,
        0.68,
        0.76,
        0.83,
        0.88,
        0.92,
        0.95,
        0.97,
        0.985,
        0.995,
        1.0,
    ]
    us = [math.sin(math.pi / 2 * (i / 11 - 1)) for i in range(23)]
    us = [0.45 * u + 0.55 * math.copysign(abs(u) ** 0.8, u) for u in us]
    rows = []
    start = f.seam(464) + 1
    for t in y0s:
        row = []
        ye = start + t * (f.REAR - 0.02 - start)
        w = f.lid_side(ye)
        for u in us:
            x = u * w * 0.9999
            yf = f.brow(u * f.lid_side(start)) + 0.5
            y = yf + t * (f.REAR - 0.02 - yf)
            y = ye if abs(u) > 0.995 else y
            row.append(Vector((x, y, f.lid(min(abs(x), f.lid_side(y) * 0.9999), y))))
        rows.append(row)
    ob = skin("lid", rows, m["milk"], (0, 0, 1), 2.2)
    milk.lay([ob], "lid")
    return [ob]


def back(m):
    """Translucent rear panel: the frame round the chassis carrier."""
    pts = f.rear_plan()
    line = [(x, y) for x, y in pts]
    inner = [(line[-1][0] * (1 - k / 5), line[-1][1]) for k in range(1, 6)]
    half = line + inner
    full = half + [(-x, y) for x, y in reversed(half[:-1])]
    rows = [[Vector((x, y, z)) for x, y in full] for z in (f.FOOT, 150, 205, 260, 300, 350, 400, f.RIM - 0.6)]
    return skin("rearpanel", rows, m["milk"], (0, 1, 0), 2.2)


def chassis_bottom(m):
    """Beige bottom of the main chassis, which shows between the sides and stands on the base."""
    k = m["base"]
    lo = [(-118, 100), (118, 100), (124, 140), (124, 436), (-124, 436), (-124, 140)]
    hi = [(-126, 62), (126, 62), (150, 100), (150, 430), (-150, 430), (-150, 100)]
    ob = geo.loft(
        "tub", [geo.xy(lo, lambda x, y: 67.0), geo.xy(hi, lambda x, y: 78.0 if y < 200 else 98.5)], k, True, False
    )
    return [ob]


FOOTPRINT = [
    (0, 93),
    (34, 94.5),
    (66, 99),
    (95, 108),
    (118, 123),
    (132, 143),
    (139, 170),
    (139, 205),
    (134, 245),
    (126, 290),
    (118, 335),
    (113, 362),
    (108, 367),
]


def base(m):
    """Tilt and swivel base: a wedge, high under the front, with a low tail behind."""
    n = len(FOOTPRINT)
    half = [FOOTPRINT[0]]
    for i in range(n - 1):  # a rounder outline through the measured points
        a, b, c, d = (
            ((-FOOTPRINT[1][0], FOOTPRINT[1][1]) if i == 0 else FOOTPRINT[i - 1]),
            FOOTPRINT[i],
            FOOTPRINT[i + 1],
            FOOTPRINT[min(n - 1, i + 2)],
        )
        half += [((9 * (b[0] + c[0]) - a[0] - d[0]) / 16, (9 * (b[1] + c[1]) - a[1] - d[1]) / 16), c]
    ring = [(x, y) for x, y in half] + [(-x, y) for x, y in reversed(half[1:])]

    def lp(scale, z, push=0.0):
        out = []
        for x, y in ring:
            yy = 230 + (y - 230) * scale - push * max(0, (180 - y) / 90)
            out.append(Vector((x * scale, yy, z(yy) if callable(z) else z)))
        return out

    def crown(y):
        return 57.0 if y < 205 else 57.0 - min(1, (y - 205) / 160) * 35.0

    foot = geo.loft(
        "base",
        [
            lp(0.95, 1.6),
            lp(1.0, 2.6),
            lp(1.0, lambda y: crown(y) * 0.55, 3),
            lp(1.0, lambda y: crown(y) - 3.0, 7),
            lp(0.985, lambda y: crown(y) - 0.8, 7),
            lp(0.95, crown, 6),
        ],
        m["base"],
    )
    neck = geo.cylinder("neck", 92, 30, 67, "z", m["base"], (0, 215), 32)
    return [
        foot,
        neck,
        *(geo.box("pad", (18, 18, 1.6), (x, y, 0), m["foot"], 0.5, 1) for x in (-92, 92) for y in (150, 330)),
    ]


def shield(m):
    """fill_: the sheet steel over the tube that shows through the translucent top and rear."""
    rows = []
    for y in (52, 90, 160, 230, 300, 370, 418):
        w = f.lid_side(y) - 9
        h = f.at(f.CREST, y) - 26
        e = f.wave(y) - 14
        rows.append(
            [
                Vector((-w, y, e - 60)),
                Vector((-w, y, e)),
                Vector((-w * 0.62, y, h)),
                Vector((0, y, h - 1)),
                Vector((w * 0.62, y, h)),
                Vector((w, y, e)),
                Vector((w, y, e - 60)),
            ]
        )
    ob = skin("fill_shield", rows, m["steel2"], (0, 0, 1), 0)
    rear = geo.box("fill_shieldrear", (314, 1.0, 134), (0, 430, 276), m["steel2"], 0)
    low = [geo.box("fill_shieldside", (1.0, 330, 300), (s * 157.5, 265, 98), m["steel2"], 0) for s in (-1, 1)]
    return [ob, rear, *low]


__all__ = ["back", "base", "bezel", "both", "chassis_bottom", "flanks", "pl", "shield", "skin", "top", "tube"]
