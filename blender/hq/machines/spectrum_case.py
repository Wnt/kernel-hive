"""ZX Spectrum: the two halves of the case, the folded metal faceplate and the rubber keys.
Millimetres; x = 0 the middle, y = 0 the front edge and 144 the rear, z = 0 the underside (the feet
reach to -1.9). Sizes and their sources: spectrum.sources.md."""

import math

import geo
import pipeline as pl
from machines import spectrum_art as prints

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW, D, SEAM, WALL = 116.5, 144.0, 11.7, 2.5
FOOT, CREST, BACK = 97.8, 102.4, 142.0  # the hump behind the plate: its foot, its crest, where the rear edge rounds off
SHEET = 0.5
BED = 20.0  # floor under the rubber mat


def top(y):
    """Upper surface of the plastic."""
    if y <= FOOT:
        return 21.6 + 0.7 * y / FOOT
    if y <= CREST:
        return 22.3 + (27.6 - 22.3) * (y - FOOT) / (CREST - FOOT)
    return 27.6 + 1.5 * (y - CREST) / (BACK - CREST)


def section(ys, zt, r, slope, inset=0.0, low=SEAM + 0.04, step=0.0, n=6):
    """Round-shouldered section of the upper half; ys(z) is its depth. `step` sets the flank back above
    LAP, where the faceplate lies on it."""
    h = HW - inset
    r = min(r, zt - LAP - 0.15)
    x1 = h - slope * (zt - r - low)
    right = [(h, low), (h - slope * (LAP - low), LAP), (h - slope * (LAP - low) - step, LAP + 0.01)]
    right += [(x1 - step - r + r * math.cos(a), zt - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    return [Vector((x, ys(z), z)) for x, z in right] + [Vector((-x, ys(z), z)) for x, z in reversed(right)]


LAP = 14.1  # lower edge of the faceplate on the flanks
PLATE_Y = 2.0


def slant(y):
    """The hump's foot runs forward as it goes down the flank."""
    t = top(min(y, FOOT))
    return lambda z: y - 0.95 * min(max(t - z, 0), t - LAP)


def upper_shell(name, mat, inset=0.0):
    def s(ys, zt, r, slope, i=0.0, step=0.0):
        if inset:
            return section(ys, zt - inset, max(r - inset, 0.4), slope, inset + i, SEAM - 6, step)
        return section(ys, zt, r, slope, i, step=step)

    def flat(y):
        return lambda z: y

    f, b, e = inset, D - inset, SHEET
    c = 0.0 if inset else 1.0
    loops = [s(flat(f), top(0) + (e - 3.4) * c, 4.2 + inset * 0.5, 0.03, 1.5), s(flat(f + 0.25), top(0) + (e - 1.9) * c, 5.6, 0.03, 0.7), s(flat(f + 0.9), top(0) + (e - 0.7) * c, 6.9, 0.03, 0.25),
             s(flat(f + 1.9), top(0) + e * c, 7.8, 0.03), s(flat(f + 2.0), top(2), 7.3, 0.03, 0, SHEET * c)]  # fmt: skip
    q = inset * 0.55
    loops += [s(slant(FOOT - 0.2 + q), top(FOOT - 0.2), 7.3, 0.03, 0, SHEET * c), s(slant(FOOT + q), top(FOOT) + (e if c else 0.05), 7.8, 0.03), s(flat(CREST - 0.5 + q), top(CREST) - 0.6, 7.0, 0.05),
              s(flat(CREST + 0.6 + q), top(CREST), 6.8, 0.06), s(flat(b - 5.0), top(b - 5.0), 6.6, 0.08)]  # fmt: skip
    loops += [s(flat(b - v), top(BACK) - h, 6.6, 0.08, i) for i, v, h in ((0.3, 2.8, 0.25), (1.0, 1.1, 1.2), (2.2, 0.2, 2.9), (3.2, 0, 4.2))]
    return geo.loft(name, loops, mat)


# openings of the rear: name -> (x0, x1, z0, z1, corner radius)
HOLES = {"dc": (91.5, 103.7, 4.7, 17.8, 2.7), "mic": (-38.2, -26.0, 4.4, 16.7, 3.0), "ear": (-53.3, -40.7, 4.4, 16.7, 3.0), "tv": (-100.6, -85.6, 8.6, 22.0, 2.7)}
SLOT = (7.0, 83.0, 1.6, 11.5)


def openings():
    out = [geo.prism("t", geo.rrect(b - a, d - c, r, 4, (a + b) / 2, (c + d) / 2), "y", 134, 150, None) for a, b, c, d, r in HOLES.values()]
    a, b, c, d = SLOT
    return [*out, geo.prism("t", geo.rrect(b - a, d - c, 0.4, 1, (a + b) / 2, (c + d) / 2), "y", 134, 150, None)]


def upper(m):
    ob = upper_shell("upper", m["case"])
    geo.cut(ob, [upper_shell("in", None, WALL)], m["case"])
    geo.cut(ob, [geo.box("t", (222, 81, 10), (0, 54, BED), None, 0)], m["case"])  # bed of the rubber mat
    geo.cut(ob, openings(), m["case"])
    geo.shade(ob, math.radians(32))
    return ob


def lower(m):
    def lp(w, y0, y1, r, z, front=None):
        rf = r if front is None else front
        return geo.xy(geo.rrect(2 * w, y1 - y0, (rf, r, r, rf), 4, 0, (y0 + y1) / 2), z)

    s = SEAM - 0.04
    loops = [lp(105.8, 9.6, 139.5, 2, WALL), lp(107.4, 8.6, 140.5, 2, 4.6), lp(107.8, 8.4, 141, 2, 9.7), lp(HW - WALL, WALL, D - WALL, 2, 9.7), lp(HW - WALL, WALL, D - WALL, 2, s),
             lp(HW, 0, D, 4, s, 3)]  # fmt: skip
    for k in range(1, 6):  # the flange turns under in a round edge
        a = math.pi / 2 * k / 5
        i = 1 - math.cos(a)
        loops.append(lp(HW - 4.2 * i, 3.8 * i, D - 1.2 * i, 4 - 0.6 * i, s - (s - 7.2) * math.sin(a), 3))
    loops += [lp(110.3, 5.8, D - 1.3, 3.6, 7.2, 2.6), lp(109.7, 6.0, D - 1.5, 3.6, 3.0, 2.6)]
    loops += [lp(109.7 - 3 * (1 - math.cos(a)), 6 + 2.4 * (1 - math.cos(a)), D - 1.5 - 2 * (1 - math.cos(a)), 3.4, 3.0 - 3.0 * math.sin(a), 2.4) for a in (0.52, 1.05, 1.5708)]
    ob = geo.loft("lower", loops, m["case"])
    geo.cut(ob, openings(), m["case"])
    geo.cut(ob, [geo.box("t", (80.5, 30, 1.6), (45.25, 144, -1.0), None, 0)], m["case"])  # sunk field at the rear edge
    vents = [geo.prism("t", geo.rrect(5.3, 1.5, 0.7, 2, 105.6, 86.7 - i * 7.26), "z", -4, 5, None) for i in range(10)]
    dots = [(94.1, 26), (89.9, 30.3), (84.3, 31.9), (78.5, 30.4), (74.2, 26.3), (72.6, 20.4), (74.1, 14.8), (78.2, 10.5)]
    geo.cut(ob, vents + [geo.cylinder("t", 1.1, -4, 5, "z", None, q, 10) for q in dots], m["case"])
    geo.cut(ob, [geo.cylinder("t", 3.6, -4, 1.6, "z", None, q, 16) for q in SCREWS], m["case"])
    geo.shade(ob, math.radians(32))
    p = [ob]
    ring = [geo.xy(geo.rrect(2 * w, 2 * w - 2 * HW + D, 1.6, 3, 0, D / 2), z) for w, z in ((113.6, 10), (113.6, 13.4), (112.4, 13.4), (112.4, 10))]
    lip = geo.loft("lip", ring, m["case"], closed=True)
    geo.cut(lip, openings(), m["case"])
    p.append(lip)
    p.append(geo.box("fill_dark", (214, 133.4, 0.4), (0, 75, 3.0), m["void"], 0))
    for x, y in SCREWS:
        p.append(geo.cylinder("screw", 2.9, 0.6, 2.4, "z", m["screw"], (x, y), 14, 0.3))
        p += [geo.box("cross", (u, v, 0.2), (x, y, 0.5), m["void"], 0) for u, v in ((3.6, 0.8), (0.8, 3.6))]
    for s in (-1, 1):
        p.append(geo.box("foot", (10, 13.5, 2.4), (s * 100, 118.2, -1.9), m["rubber"], 0.6, 2))
        p.append(geo.box("foot", (14, 9.5, 2.4), (s * 92, 15.5, -1.9), m["rubber"], 0.6, 2))
    return p


SCREWS = ((-104, 94), (104, 94), (-104, 12), (104, 12), (-2, 135))


# --- faceplate ---------------------------------------------------------------------

def sheet_path(off):
    """Section of the folded sheet from the right lower edge to the middle: (x, z above the plastic, unrolled x)."""
    r0 = 7.3
    r, x1 = r0 + off, HW - 0.42 - SHEET
    cx, cz = x1 - r0, -r0
    arc = [(cx + r * math.cos(a), cz + r * math.sin(a), cx + r0 * (math.pi / 2 - a)) for a in (math.pi / 2 * i / 7 for i in range(8))]
    return [(cx + r, LAP - top(50) + 0.05, cx + r0 * math.pi / 2 + 0.6), *arc]


def faceplate(m):
    a, b = sheet_path(SHEET), sheet_path(0.02)
    half = a + b[::-1]

    def loop(ys, y):
        z = top(y)
        right = [Vector((x, ys(z + h), z + h)) for x, h, _ in a]
        under = [Vector((x, ys(z + h), z + h)) for x, h, _ in b]
        flip = lambda s: [Vector((-v.x, v.y, v.z)) for v in s]  # noqa: E731
        return right + flip(right[::-1]) + flip(under) + under[::-1]

    y1 = FOOT - 0.4
    ob = geo.loft("face", [loop(lambda z: PLATE_Y + 0.25, PLATE_Y), loop(slant(y1), y1)], m["face"])
    holes = [geo.prism("t", geo.rrect(w + 0.9, prints.KH + 0.9, 1.3, 2, x, y), "z", 15, 30, None) for _, x, y, w in prints.keys()]
    geo.cut(ob, holes, m["face"])
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = prints.FLAT

    def unroll(v):
        """Distance from the middle along the sheet."""
        x, h = abs(v.x), v.z - top(v.y)
        flat = HW - 0.42 - SHEET - 7.3
        if x <= flat:
            return v.x
        best = min(half, key=lambda q: (q[0] - x) ** 2 + (q[1] - h) ** 2)
        return math.copysign(best[2], v.x)

    for f in ob.data.polygons:
        for li in f.loop_indices:
            v = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = ((unroll(v) - u0) / (u1 - u0), (v.y - v0) / (v1 - v0))
    geo.shade(ob, math.radians(40))
    return ob


# --- rubber keys -----------------------------------------------------------------------


def rubber(m, arts):
    """All forty keys as one object on their mat."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for name, cx, cy, w in prints.keys():
        u0, v0, u1, v1 = arts["keys"][name]
        z0 = top(cy)
        rings = []
        for i, z, r in ((0, BED + 1.2, 1.2), (0.05, z0 + 0.4, 1.2), (0.35, z0 + 3.9, 1.2), (0.6, z0 + 4.5, 1.1), (1.1, z0 + 4.8, 0.9)):
            rings.append([bm.verts.new((cx + x, cy + y, z)) for x, y in geo.rrect(w - 2 * i, prints.KH - 2 * i, r, 3)])
        n = len(rings[0])
        faces = [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for a, b in zip(rings, rings[1:], strict=False) for j in range(n)]
        faces.append(bm.faces.new(rings[-1]))
        for f in faces:
            f.smooth = True
            for lp in f.loops:
                c = lp.vert.co
                lp[lay].uv = (u0 + (u1 - u0) * ((c.x - cx) / w + 0.5), v0 + (v1 - v0) * ((c.y - cy) / prints.KH + 0.5))
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(60))
    mat = geo.box("mat", (221, 80, 1.3), (0, 54, BED + 0.02), m["rubber"], 0)  # not in the key material: its map of shade is laid out from above
    return [ob, mat]


def raised(name, loops, at, h, sides, face):
    """Raised lettering on the hump: outlines in mm (holes included), lower left corner at `at`."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", h / 2
    for p in loops:
        s = cu.splines.new("POLY")
        s.points.add(len(p) - 1)
        for q, (x, y) in zip(s.points, p, strict=True):
            q.co = (at[0] + x, at[1] + y, 0, 1)
        s.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    for f in bm.faces:
        f.smooth = False
    index = [int(f.normal.z > 0.5) for f in bm.faces]
    for v in bm.verts:
        v.co.z += at[2](v.co.y) if callable(at[2]) else at[2]
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(sides)
    me.materials.append(face)
    me.polygons.foreach_set("material_index", index)  # after clear(), which resets it
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def marks(m, arts):
    on = lambda y: top(y) + 0.28  # noqa: E731
    return [raised("sinclair", arts["sinclair"], (-106.2, 129.4, on), 0.7, m["gloss"], m["gloss"]),
            raised("zx", arts["zx"], (-106.2, 122.0, on), 0.6, m["gloss"], m["white"])]  # fmt: skip
