"""ZX81: the two halves of the case, the keyboard sheet and the raised marks.
Millimetres; x = 0 the middle, y = 0 the front edge and 175 the rear, z = 0 the underside (the feet reach to -1.2).
Sizes and their sources: zx81.sources.md."""

import math

import geo
import pipeline as pl
from machines import zx81_art as prints

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW, WALL, DRAFT, TONGUE = 83.5, 2.5, 0.8, 79.7
FOOT, CREST, KINK, REAR = 69.8, 75.9, 144.0, 169.1
LEFT = (-1, 0, 0)


def rim(y):
    """The plane the keyboard is sunk in."""
    return 17.5 + 6.4 * (y - 1.2) / (FOOT - 1.2)


def top(y):
    if y <= FOOT:
        return rim(y)
    if y <= CREST:
        return 23.9 + 3.8 * (y - FOOT) / (CREST - FOOT)
    a, b, w = 0.0896, 0.2191, 18.0
    d = y - KINK
    if abs(d) < w:  # the rise bends softly
        return 33.8 + a * d + (b - a) * (d + w) ** 2 / (4 * w)
    return 33.8 + (a if d < 0 else b) * d


def seam(y):
    if y <= 138.4:
        return 10.1 + 5.9 * max(y, 0) / 138.4
    return 16.0 + 7.9 * (min(y, 172.8) - 138.4) / 34.4


def section(yt, zt, yl, zl, r, low=None, hw=HW, draft=DRAFT, tongue=TONGUE, n=5, arc=None):
    """Cross-section of an upper half: depth yt at the top and yl at the parting line, shoulders of radius r. `low`
    is how far its middle reaches down, `arc` the shoulder's own points as (narrowing, drop), from the wall up."""
    r = min(r, zt - zl - 0.3)
    xt = hw - draft
    if arc:
        hw -= arc[0][0]
    right = [(tongue, zl if low is None else low), (tongue + 0.02, zl), (hw, zl)]
    right += [(xt - s, zt - d) for s, d in arc or ((r - r * math.cos(a), r - r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1)))]
    pts = right + [(-x, z) for x, z in reversed(right)]
    return [Vector((x, yl + (yt - yl) * (z - zl) / (zt - zl), z)) for x, z in pts]


CORNER = 3.0  # radius of the front corners in plan, the same as the lip below


def rounded_end(big, r, n=5):
    """Cross-sections of an end whose upright corners have radius `big` in plan and whose top edge has radius r all round:
    (distance from the end, the shoulder's points for section())."""
    edge = [(r * (1 - math.cos(a)), r * (1 - math.sin(a))) for a in (math.pi / 2 * i / n for i in range(n + 1))]  # inset, drop
    out = []
    for v in [*(q for q, _ in edge), *((big, (r + big) / 2 - 0.15)[::-1])]:
        low = r - math.sqrt(max(r * r - max(r - v, 0) ** 2, 0))
        out.append((v, [(big - math.sqrt(max((big - q) ** 2 - (big - v) ** 2, 0)), d) if q <= v else (big, low) for q, d in edge]))
    return out


def soften(ob):
    """Smooth normals weighed by plain area. The kit's own weighing takes the largest face at every point, which makes the light
    waver along a long rounded edge; it leaves parts alone whose name begins with `caps`."""
    ob.name = "caps_" + ob.name
    w = ob.modifiers.new("w", "WEIGHTED_NORMAL")
    w.keep_sharp, w.weight = True, 50
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me
    return ob


def shift(y):
    """How far the parting line's point of a cross-section lies behind its top; it leans only at the ramp and the rear wall."""
    return -1.7 * max(1 - (y - 76.9) / 40, 0) ** 2 if y < 140 else 3.7 * min((y - 140) / 26.5, 1) ** 2


def upper_shell(name, mat, inset=0.0):
    #        y at the top, drop at the edge, y at the seam, shoulder
    ramp = [(FOOT, 0, 68.0, 1.0), (CREST - 0.6, 0.45, 73.6, 4.0), (CREST + 0.2, 0.08, 74.4, 4.4), (CREST + 1.0, 0, 75.2, 4.4)]
    lid = [(y, 0, y + shift(y), 4.4) for y in (84, 94, 106, 118, *range(126, 138, 3), 138.4, *range(141, 163, 3))]
    if inset:
        loops = []
        for yt, drop, yl, r in [(1.9, 0, 0.1, 1.0), *ramp, *lid]:
            e = inset if yt < 3 else inset * 0.5 if yt <= CREST + 1 else 0
            loops.append(section(yt + e, top(yt) - drop - inset, yl + e, seam(yl) - 7, max(r - inset, 0.4), hw=HW - inset))
        loops.append(section(REAR - inset, top(REAR) - inset, 172.8 - inset + 1.6, seam(172.8) - 7, 2, hw=HW - inset))
        return geo.loft(name, loops, mat)
    loops = [section(1.15 + v, rim(1.15 + v), v, seam(v) + 0.12, 1.0, arc=arc) for v, arc in rounded_end(CORNER, 1.0)]
    loops += [section(yt, top(yt) - drop, yl, seam(yl) + 0.12, r) for yt, drop, yl, r in [*ramp, *lid]]
    end = lambda i, drop, low=None: section(REAR - i, top(REAR) - drop, 172.8 - i, seam(172.8 - i) + 0.12, 4.4, low)  # noqa: E731
    loops += [end(2.6, 0.45), end(2.58, 0.44, 19.0), end(1.0, 0.0, 19.0), end(0.3, 0.25, 19.0), end(0, 0.9, 19.0)]
    return geo.loft(name, loops, mat)


# openings on the left: aerial socket (where British machines have it; American ones have it at the rear) and the arch with the three jacks (y, z)
TV, JACKS = (131.2, 18.7), {"EAR": 111.5, "MIC": 97.7, "9V DC": 83.3}
JACK_Z, JACK_R = 15.5, 5.3
PANEL_X = -80.4
SLOT = (11.0, 73.5, 13.8)


def openings():
    tv = geo.prism("t", geo.rrect(13.5, 14.3, 2.4, 4, TV[0], 19.35), "x", -90, -76.5, None)
    arch = geo.prism("t", geo.rrect(42.5, 19.0, (0.3, 6.0, 6.0, 0.3), 5, 96.75, 12.5), "x", -90, PANEL_X, None)
    return [tv, arch]


def jack_panel(name, m, below):
    """The sunk panel round the jacks; the parting line runs across its holes."""
    line = [(73.5, seam(73.5)), (120.0, seam(120.0))]
    pts = [(120.0, 6.5), *((y, z - 0.06) for y, z in reversed(line)), (73.5, 6.5)] if below else [*((y, z + 0.06) for y, z in line), (120.0, 24.0), (73.5, 24.0)]
    ob = geo.prism(name, pts, "x", PANEL_X, PANEL_X + 1.3, m["case"])
    geo.cut(ob, [geo.cylinder("t", JACK_R, -85, -75, "x", None, (y, JACK_Z), 28) for y in JACKS.values()], m["case"])
    return ob


SHEET = ((3.3, 79.5), (67.9, 80.8))  # the sunk field: y and half width, front and rear


def sheet_outline(gap, r, z):
    (y0, w0), (y1, w1) = SHEET
    pts = geo.rrect(2 * w1 - 2 * gap, y1 - y0 - 2 * gap, r, 4, 0, (y0 + y1) / 2)
    return [Vector((x * (w0 + (w1 - w0) * (y - y0) / (y1 - y0)) / w1, y, z(y))) for x, y in pts]


def upper(m):
    ob = upper_shell("upper", m["case"])
    geo.cut(ob, [upper_shell("in", None, WALL)], m["case"])
    geo.cut(ob, [geo.loft("t", [sheet_outline(0, 2.0, lambda y: rim(y) - 0.75), sheet_outline(0, 2.0, lambda y: rim(y) + 4)], None)], m["void"])
    geo.cut(ob, openings(), m["case"])
    geo.shade(ob, math.radians(32))
    return [soften(ob), jack_panel("uppanel", m, False)]


def keyboard(m):
    ob = geo.loft("film", [sheet_outline(0.35, 1.7, lambda y: rim(y) - 0.8), sheet_outline(0.35, 1.7, lambda y: rim(y) - 0.42)], m["film"], False)
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = prints.FILM_BOX
    for f in ob.data.polygons:
        for li in f.loop_indices:
            v = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = ((v.x - u0) / (u1 - u0), (v.y - v0) / (v1 - v0))
    return ob


# --- lower half ------------------------------------------------------------------------

STATIONS = (20, 45, 75, 97, 118, 130, 138.4, 146, 152, 156, 160, 165)


def ring(hw, y0, y1, r, z):
    """Loop in plan with half width hw(y) and height z(y); the same count of points for every loop."""
    def arc(cy, a0):
        return [(r * math.cos(a), cy + r * math.sin(a)) for a in (math.radians(a0 + 90 * i / 4) for i in range(5))]

    right = [(hw(y0) - r + x, y) for x, y in arc(y0 + r, -90)] + [(hw(y), y) for y in STATIONS] + [(hw(y1) - r + x, y) for x, y in arc(y1 - r, 0)]
    return [Vector((x, y, z(y))) for x, y in right] + [Vector((-x, y, z(y))) for x, y in reversed(right)]


def round_(y):
    return 4.0 - 3.4 * min(max(y, 0), 174) / 174


def tray(y, at):
    """Half width of the tray's wall: at = 0 its foot, 1 under the lip."""
    return 75.0 + 2.0 * y / 174 + at * (2.0 + 3.9 * y / 174)


def under(y):
    return seam(y) - 5.0


FEET = ((68.5, 141.7), (-67.5, 141.7), (64.7, 16.7), (-64.6, 16.7))
SCREWS = ((3.0, 152.0), (-56.5, 111.0))
VENTS = (71.0, 61.0, 51.3, 41.5, 31.7)


def lower(m):
    w = WALL
    e = lambda y: seam(y) - 0.08  # noqa: E731
    loops = [ring(lambda y: tray(y, 0) - w, 11.3, 169.0, 1.5, lambda y: w), ring(lambda y: tray(y, 1) - w, 9.0, 172.0, 1.5, lambda y: under(y) + 2.4),
             ring(lambda y: HW - w, w, 172.1, 1.5, lambda y: under(y) + 2.45), ring(lambda y: HW - w, w, 172.8 - w, 1.5, e), ring(lambda y: HW, 0, 172.8, 3.0, e)]  # fmt: skip
    for i in range(5, -1, -1):  # the lip turns under in a round edge that fades towards the rear
        a = math.pi / 2 * i / 5
        loops.append(ring(lambda y, a=a: HW - round_(y) * (1 - math.sin(a)), 4 * (1 - math.sin(a)), 174.6, 3.0, lambda y, a=a: under(y) + round_(y) * (1 - math.cos(a))))
    loops += [ring(lambda y: tray(y, 1), 6.5, 174.55, 2.6, lambda y: under(y) - 0.02), ring(lambda y: tray(y, 0.8 / under(y)), 8.3, 171.9, 2.4, lambda y: 0.8),
              ring(lambda y: tray(y, 0) - 0.4, 8.9, 171.4, 2.2, lambda y: 0.0)]  # fmt: skip
    ob = geo.loft("lower", loops, m["case"])
    geo.cut(ob, openings(), m["case"])
    geo.cut(ob, [geo.box("t", (8, 41, 6), (-78, 96.75, 9.7), None, 0)], m["case"])  # clear view on the jacks
    geo.cut(ob, [geo.box("t", (2 * TONGUE + 0.3, 20, 20), (0, 176, 18.85), None, 0)], m["void"])  # room for the rear wall of the upper half
    x0, x1, z1 = SLOT
    geo.cut(ob, [geo.box("t", (x1 - x0, 14, z1 - 2.6), ((x0 + x1) / 2, 175, 2.6), None, 0)], m["case"])
    geo.cut(ob, [geo.box("t", (x1 - x0, 10, z1 + 2), ((x0 + x1) / 2, 176, -2), None, 0)], m["case"])
    geo.cut(ob, [geo.box("t", (15, 11, 2.4), (x, y, -1.4), None, 0) for x, y in FEET], m["case"])
    geo.cut(ob, [geo.prism("t", geo.rrect(25.5, 1.9, 0.9, 2, -41.25, y), "z", -4, 5, None) for y in VENTS], m["case"])
    geo.cut(ob, [geo.cylinder("t", 2.7, -4, 3.3, "z", None, q, 18) for q in SCREWS], m["void"])
    geo.cut(ob, [geo.cylinder("t", 1.3, -4, 2.0, "z", None, q, 12) for q in ((3, 165), (-52, 164.5))], m["case"])
    geo.cut(ob, [geo.box("t", (65, 11.5, 2), (-24.5, 166.75, -1.2), None, 0), geo.box("t", (7.5, 5.5, 2), (-63.25, 68.75, -1.4), None, 0)], m["case"])
    geo.shade(ob, math.radians(32))
    dark = ob.data.materials.find("void")  # what shows through the parting line is dark
    for f in ob.data.polygons:
        if f.normal.z > 0.9 and all(abs(ob.data.vertices[i].co.z - e(ob.data.vertices[i].co.y)) < 0.02 for i in f.vertices):
            f.material_index = dark
    p = [ob, jack_panel("lowpanel", m, True)]
    # a lip inside closes the parting line
    lip = [ring(lambda y, i=i: HW - i, i, 172.4 - i, 1.2, lambda y, h=h: seam(y) + h) for i, h in ((2.75, -2.2), (2.75, 1.8), (3.7, 1.8), (3.7, -2.2))]
    lip = geo.loft("lip", lip, m["case"], closed=True)
    geo.cut(lip, [geo.box("t", (2 * TONGUE + 0.3, 20, 60), (0, 176, -5), None, 0)], m["case"])
    geo.cut(lip, [geo.box("t", (20, 48, 40), (-80, 96.75, -5), None, 0), geo.box("t", (20, 16, 40), (-80, TV[0], -5), None, 0)], m["case"])
    p.append(lip)
    p.append(geo.box("fill_dark", (146, 154, 0.3), (0, 92, 3.4), m["void"], 0))
    p.append(geo.box("fill_seam", (158, 0.4, 5), (0, 170.4, 16.6), m["void"], 0))
    p.append(geo.box("fill_heatsink", (32, 52, 0.3), (-41, 46, 2.9), m["alu"], 0))
    for x, y in SCREWS:
        p.append(geo.cylinder("screw", 2.4, 2.5, 3.3, "z", m["screw"], (x, y), 14, 0.3))
        p += [geo.box("cross", (u, v, 0.2), (x, y, 2.4), m["void"], 0) for u, v in ((3.0, 0.7), (0.7, 3.0))]
    p += [geo.box("foot", (14, 10, 2.2), (x, y, -1.2), m["rubber"], 0.5, 2) for x, y in FEET]
    return p


# --- raised marks ------------------------------------------------------------------------


def raised(name, loops, at, h, sides, face, edge=0.14):
    """Raised lettering facing up: outlines in mm (holes included), origin of the outlines at `at`; at[2] is the height
    of the middle of its thickness h, a number or a function of y."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", h / 2 - edge
    cu.bevel_depth, cu.bevel_resolution, cu.offset = edge, 0, -edge * 0.6  # its edges show from straight above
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


def rim_line(m, arts, width, at, up=(0, 1, 0)):
    """Dark line round a raised sinclair of `width` whose feet start at `at`, on a surface rising along `up`."""
    s = width / 76.9
    w, h, e = 76.9 * s, 9.86 * s, prints.RIM * s
    up = Vector(up).normalized()
    return geo.decal("d_rim", w + 2 * e, h + 2 * e, Vector(at) + Vector((w / 2, 0, 0)) + up * h / 2, (1, 0, 0), up, m["decal"], arts["rim"][0])


def marks(m, arts):
    on = lambda y: top(y) + 0.2  # noqa: E731
    return [rim_line(m, arts, 76.9, (-76.6, 156.4, top(156.4) + 0.08), (0, 9.86, top(166.26) - top(156.4))), raised("sinclair", arts["sinclair"], (-76.6, 156.4, on), 0.6, m["case"], m["case"]), raised("zx81", arts["zx81"], (-75.9, 82.6, on), 0.6, m["red"], m["red"])]


def side_print(m, arts):
    """TV, EAR, MIC and 9V DC on the slanting wall of the tray."""
    p = []
    for s, y in (("TV", TV[0] + 0.3), ("EAR", 112.6), ("MIC", 98.8), ("9V DC", 84.4)):
        h, asp = arts["h"]["side " + s], arts["side " + s][1]
        z = 4.4
        a, b = tray(y, 0), tray(y, 1)
        up = Vector((a - b, 0, under(y)))
        x = -(a + (b - a) * z / under(y))
        n = Vector((-up.z, 0, up.x)).normalized() * 0.1
        p.append(geo.decal("d_side", h * asp, h, (x + n.x, y, z + n.z), (0, -1, 0), up, m["decal"], arts["side " + s][0]))
    return p


def underside_text(m, arts):
    w, h = prints.UNDER
    return geo.decal("d_under", w, h, (46.4, 114.3, -0.05), LEFT, (0, 1, 0), m["decal"], arts["under"][0])


def far_box(m):
    k = m["case"]
    rows = [(1.2, 0, 0), (FOOT, 0, 68), (CREST, 0.6, 75), (130, 0, 130), (KINK, 0, KINK), (158, 0, 160), (REAR, 0, 172.8)]  # the crest a little low: rays from the ramp must not pass over it
    out = [geo.loft("f", [section(yt, top(yt) - drop, yl, 6.0, 1.0, n=1) for yt, drop, yl in rows], k), geo.box("f", (152, 163, 7), (0, 90, 0), k, 0)]
    return out


def seam_line(m):
    """Unbroken dark band over the parting line, for the far version's bake only: the real gap is narrower than its pixels."""
    f = lambda i, h: ring(lambda y: HW - i, i, 172.7, 3.0, lambda y: seam(y) + h)  # noqa: E731
    ob = geo.loft("seamline", [f(0.5, -0.38), f(-0.04, -0.38), f(-0.04, 0.38), f(0.5, 0.38)], m["black"], closed=True)
    geo.cut(ob, openings(), m["black"])
    geo.cut(ob, [geo.box("t", (2 * TONGUE, 20, 20), (0, 180, 10), None, 0)], m["black"])
    return ob
