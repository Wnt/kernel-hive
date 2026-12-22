"""Sheet-metal helpers of the KS10 cabinet: slotted door pans, turned feet, threads.
Cabinet frame: x to the viewer's right, y from the door's face (0) to the rear (762), z up from the floor."""

import math

import geo

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None


def solid(name, bm, mat):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    return geo._link(name, bm, mat)


def pan(name, x0, x1, z0, z1, rows, mat, depth=25.0, wall=1.5, r=4.0, lip=14.0, tip=0):
    """Door: a face at y = 0 with round-ended slots cut through, edges rolled back to `depth` and
    turned in by `lip`. rows = [(z low, z high, [slot centres])], slot width SLOT,
    `tip` flats to a quarter of its round end; 0 = the whole end in three flats (cheapest)."""
    bm = bmesh.new()
    cache = {}

    def v(x, y, z):
        key = (round(x, 3), round(y, 3), round(z, 3))
        if key not in cache:
            cache[key] = bm.verts.new((x, y, z))
        return cache[key]

    def f(pts):
        vs = []
        for p in pts:
            q = v(*p)
            if not vs or q is not vs[-1]:
                vs.append(q)
        if vs[0] is vs[-1]:
            vs.pop()
        bm.faces.new(vs)

    a0, a1, b0, b1 = x0 + r, x1 - r, z0 + r, z1 - r
    h = SLOT / 2
    bow = [(h * math.sin(q), h * math.cos(q)) for q in (math.pi / 2 * i / tip for i in range(1, tip + 1))] if tip else []
    half = 0.0 if tip else 0.5 * h
    def ends(xs):
        return [x + e for x in xs for e in ((0,) if tip else (-half, half))]

    side = []
    low, tips = b0, []
    for lo, hi, xs in sorted(rows):
        side += [lo, hi]
        f([(a0, 0, low), *((x, 0, low) for x in tips), (a1, 0, low), (a1, 0, lo), *((x, 0, lo) for x in reversed(ends(xs))), (a0, 0, lo)])
        # right half and left half of a slot's outline, bottom to top
        def right(x):
            up = [(x + 0.5 * h, 0, lo), (x + h, 0, lo + 0.87 * h)] if not tip else [(x, 0, lo), *((x + a, 0, lo + h - b) for a, b in bow)]  # noqa: B023
            return [*up, *((p, 0, lo + hi - q) for p, _, q in reversed(up))]  # noqa: B023

        def left(x):
            return [(2 * x - p, q, s) for p, q, s in right(x)]  # noqa: B023

        f([(a0, 0, lo), *left(xs[0]), (a0, 0, hi)])
        for p, q in zip(xs, xs[1:], strict=False):
            f([*right(p), *reversed(left(q))])
        f([*right(xs[-1]), (a1, 0, hi), (a1, 0, lo)])
        for x in xs:
            loop = right(x) + (left(x)[-2:0:-1] if tip else left(x)[::-1])
            for i, p in enumerate(loop):
                q = loop[(i + 1) % len(loop)]
                f([p, q, (q[0], wall, q[2]), (p[0], wall, p[2])])
        low, tips = hi, ends(xs)
    f([(a0, 0, low), *((x, 0, low) for x in tips), (a1, 0, low), (a1, 0, b1), (a0, 0, b1)])
    # rim: the same points as the face's border, pushed out along the rolled edge
    rim = [(a0, b0, -1, -1), (a1, b0, 1, -1), *((a1, z, 1, 0) for z in side), (a1, b1, 1, 1), (a0, b1, -1, 1),
           *((a0, z, -1, 0) for z in reversed(side))]  # fmt: skip
    prof = [(r * math.sin(t), r * (1 - math.cos(t))) for t in (math.pi / 8 * i for i in range(5))]
    prof += [(r, depth), (r - lip, depth)]
    for (o0, y0), (o1, y1) in zip(prof, prof[1:], strict=False):
        for i, p in enumerate(rim):
            q = rim[(i + 1) % len(rim)]
            f([(p[0] + p[2] * o0, y0, p[1] + p[3] * o0), (q[0] + q[2] * o0, y0, q[1] + q[3] * o0),
               (q[0] + q[2] * o1, y1, q[1] + q[3] * o1), (p[0] + p[2] * o1, y1, p[1] + p[3] * o1)])  # fmt: skip
    me = bpy.data.meshes.new(name)
    bm.faces.ensure_lookup_table()
    # an open sheet: make the face look out and carry that round, instead of asking for an inside
    seed = next(p for p in bm.faces if abs(p.calc_center_median().y) < 1e-6)
    seed.normal_update()
    if seed.normal.y > 0:
        seed.normal_flip()
    todo, seen = [seed], {seed}
    while todo:
        p = todo.pop()
        for lp in list(p.loops):
            for other in list(lp.edge.link_loops):  # a copy: flipping reorders the live list
                q = other.face
                if q in seen:
                    continue
                if other.vert == lp.vert:  # both run the shared edge the same way
                    q.normal_flip()
                seen.add(q)
                todo.append(q)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


SLOT = 7.5


def lathe(name, prof, x, y, mat, n=20):
    """Turned part standing on the floor: prof = [(radius, z)] from the bottom up."""
    rings = [[geo.Vector((x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
             for r, z in prof]  # fmt: skip
    return geo.loft(name, rings, mat)


def thread(name, r, x, y, z0, z1, mat, pitch=4.2, n=8):
    k = max(2, round((z1 - z0) / pitch * 2))
    return lathe(name, [(r if i % 2 else r * 0.88, z0 + (z1 - z0) * i / k) for i in range(k + 1)], x, y, mat, n)


def box(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def rod(name, r, y0, y1, x, z, mat, n=16, bev=0.0):
    pts = [(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)]
    return geo.prism(name, pts, "y", y0, y1, mat, bev, 1)
