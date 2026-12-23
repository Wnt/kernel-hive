"""The closed H500: takes away what nobody can see behind its white sheets.

A dark part that stands edge-on close behind a white sheet shows through it as single dark pixels: its depth changes so much from
one pixel to the next that a multisampled picture sorts some of them wrongly. So the closed version has nothing there at all. The
parts are first cut `DEEP` mm behind each white sheet, so that what the window shows stays, then every face from which no straight
line leads out of the case is dropped. The opening version (--case) keeps everything.
"""

import math

import geo
from machines.h500_case import B, F, PY, SHROUD, TOP, VENT, W, flat, rect, tint

try:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:  # the art stage
    Vector = BVHTree = None

DEEP = 60.0
# parts right under the roof or behind the front that the black border of the glass covers
BEHIND = ("duct", "dscr", "gback", "rail", "rail2", "roofbar")


def _zones():
    """(point, normal) of the cuts behind the front, the roof and the right door, and at the top of the lower left side."""
    out = [((0, 0, SHROUD - 1.4), (0, 0, 1))]
    for d in (DEEP / 2, DEEP):
        out += [((0, F + d, 0), (0, 1, 0)), ((0, 0, TOP - d), (0, 0, 1)), ((W - d, 0, 0), (1, 0, 0))]
    return out


def _ways_out():
    """Points in the openings: window, top vent, side vent, exhaust grille, slot covers, top ports."""
    out = [(-W, F + 36 + 46 * i, SHROUD + 12 + 39 * j) for i in range(9) for j in range(9)]
    out += [(VENT[0] + 17 * i, VENT[1] + 17 * j, TOP) for i in range(-3, 4) for j in range(-3, 4)]
    out += [(W, F + 17 + 8 * i, 45 + 40 * j) for i in range(4) for j in range(11)]
    out += [(-34 + 14 * i, B, 352 + 14 * j) for i in range(-3, 4) for j in range(-3, 4)]
    out += [(20 + 14 * i, B, TOP - 196.5 - 20.35 * j) for i in range(-3, 4) for j in range(7)]
    out += [(W - v, PY, TOP) for v in (38.6, 59, 75, 89.5, 104.5, 117.5)]
    return [Vector(p) for p in out]


def _blinds():
    """The filter frame shuts the side vent off from the inside: four walls between the door and the filter, for the search only."""
    y0, y1, z0, z1 = F + 11, F + 47, 34, TOP - 12
    r = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    return [
        [Vector((x, *p)) for x, p in ((W - 1.3, a), (W - 1.3, b), (W - 9.5, b), (W - 9.5, a))]
        for a, b in zip(r, r[1:] + r[:1], strict=True)
    ]


def _inside(q):
    return -W + 1 < q.x < W - 1 and F + 1 < q.y < B - 4 and 28 < q.z < TOP - 1


def _leads_out(q, d):
    """Does a free line from q along d leave where, and at an angle at which, one can look in?"""
    if not _inside(q):
        return True
    far = 9e9
    k = min(
        (((hi if c > 0 else lo) - a) / c if c else far)
        for a, c, lo, hi in zip(q, d, (-W, F, 25), (W, B, TOP), strict=True)
    )
    p = q + d * k
    if abs(p.z - TOP) < 0.1:
        return d.z > 0.45  # holes of 2.9 mm in the sheet show nothing at a flatter look
    if abs(p.y - B) < 0.1:
        return d.y > 0.45
    if abs(p.x - W) < 0.1:
        return F + 12 < p.y < F + 46  # the side vent
    return abs(p.x + W) < 0.1 and d.x < -0.1 and p.z > SHROUD  # the window; else a crack


def _round(n=90):
    g = math.pi * (3 - math.sqrt(5))
    zs = [1 - 2 * (i + 0.5) / n for i in range(n)]
    return [
        Vector((math.sqrt(1 - z * z) * math.cos(g * i), math.sqrt(1 - z * z) * math.sin(g * i), z))
        for i, z in enumerate(zs)
    ]


def _solid(ob, f):
    return ob.data.materials[f.material_index].blend_method != "BLEND"


def backs(m, arts):
    """A black sheet behind the tray's openings, where the door's inner face is left out: else one sees daylight through them.
    Its front and top edges keep clear of the white sheets."""
    sheets = rect(F + DEEP + 6, SHROUD + 3, B - 12, TOP - DEEP - 2), rect(B - 70, 34, B - 12, SHROUD + 3)
    return [tint(flat("trayback", p, "x", 88, m["black"], (-1, 0, 0)), m, arts, "void") for p in sheets]


def close(parts, at):
    """Cuts and thins `parts` (all of the tower, doors included, standing at `at` on the desk)."""
    at = Vector(at)
    parts = [ob for ob in parts if ob.name.split(".")[0] not in BEHIND]
    bm = geo.bmesh.new()
    for ob in parts:
        cuts = []
        pts = [ob.matrix_world @ v.co - at for v in ob.data.vertices]
        for p, n in _zones():
            d = [(q - Vector(p)).dot(Vector(n)) for q in pts]
            if min(d) < -1 and max(d) > 1:
                cuts.append((p, n))
        if not cuts or not all(_solid(ob, f) for f in ob.data.polygons) or ob.name.startswith(("skin", "door")):
            continue
        bm.clear()
        bm.from_mesh(ob.data)
        inv = ob.matrix_world.inverted()
        for p, n in cuts:
            geo.bmesh.ops.bisect_plane(
                bm,
                geom=[*bm.verts, *bm.edges, *bm.faces],
                plane_co=inv @ (Vector(p) + at),
                plane_no=inv.to_3x3() @ Vector(n),
            )
        bm.to_mesh(ob.data)
    bm.free()

    co, faces = [], []
    for ob in parts:
        k = len(co)
        co += [ob.matrix_world @ v.co - at for v in ob.data.vertices]
        faces += [[k + i for i in f.vertices] for f in ob.data.polygons if _solid(ob, f)]
    for quad in _blinds():
        faces.append([len(co) + i for i in range(4)])
        co += quad
    tree = BVHTree.FromPolygons(co, faces)
    ways, round_ = _ways_out(), _round()

    def seen(p, n, one_sided):
        for q in (p + n * 0.04,) if one_sided else (p + n * 0.04, p - n * 0.04):
            # few lines out: the bottom of a crevice, or outside a crack between two sheets
            outside = not _inside(q)
            hits, need = 0, 10 if outside else 4
            for d in round_ if outside else (*round_, *((w - q).normalized() for w in ways)):
                if tree.ray_cast(q, d)[0] is None and _leads_out(q, d):
                    hits += 1
                    if hits >= need:
                        return True
        return False

    gone = kept = 0
    for ob in parts:
        bm = geo.bmesh.new()
        bm.from_mesh(ob.data)
        drop = []
        for f, g in zip(bm.faces, ob.data.polygons, strict=True):
            c = ob.matrix_world @ f.calc_center_median() - at
            if not _solid(ob, g):
                continue
            if ob.name.startswith("fill_radfan") and abs(f.normal.x) < 0.9:
                drop.append(f)  # only their flat sides show through the window
                continue
            n = (ob.matrix_world.to_3x3() @ f.normal).normalized()
            vs = [ob.matrix_world @ v.co - at for v in f.verts]
            few = max((v - c).length for v in vs) < 6
            spots = (
                [c, vs[0].lerp(c, 0.1), vs[len(vs) // 2].lerp(c, 0.1)]
                if few
                else [
                    c,
                    *(c.lerp(v, 0.9) for v in vs[:: max(1, len(vs) // 6)]),
                    *(c.lerp((v + u) / 2, 0.6) for v, u in zip(vs[:8], vs[1:9], strict=False)),
                ]
            )
            if any(seen(p, n, ob.data.materials[g.material_index].use_backface_culling) for p in spots):
                kept += 1
            else:
                drop.append(f)
        gone += len(drop)
        geo.bmesh.ops.delete(bm, geom=drop, context="FACES")
        # the exporter's own way of cutting a sheet with holes makes needles, whose depth is as uncertain as an edge-on face's
        geo.bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="BEAUTY")
        bm.to_mesh(ob.data)
        bm.free()
    print(f"[hq] closed: {gone} faces out of sight left out, {kept} are in sight", flush=True)
    return [ob for ob in parts if len(ob.data.polygons)]
