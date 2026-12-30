"""Shapes of the Fuel's front mouldings: outlines on a doubly curved surface, made into hollow parts.

Machine frame: x 0 in the middle, y 0 at the most forward point of the front and growing to the rear, z 0 the desk.
Photo measures come as `f(x, z)`: x from the left side of the machine, z as read before the height was set to SGI's 483 mm.
"""

import math

import geo

try:
    import bmesh
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
except ImportError:  # the art stage runs outside Blender
    bmesh = Vector = delaunay_2d_cdt = None

W, H, D = 211.0, 483.0, 493.0
BACK = 50.0  # rear edge of the red mouldings, front of the slate frame


def f(x, z):
    return (x - W / 2, H - (H - z) * 1.0105)


def front(x, z):
    """Depth of the red front: radius 1875 mm up and down, 394 mm sideways, solved from three photos."""
    return (z - 195) ** 2 / 3750 + x * x / 788


def top(x):
    """Upper edge of the front, slightly crowned."""
    return 482.4 - 3.2 * (x / 103) ** 2


def smooth(pts, step=9.0):
    """Even points along a Catmull-Rom curve through `pts`."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        n = max(1, round(math.dist(b, c) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3) for j in (0, 1)))  # fmt: skip
    return [*out, tuple(pts[-1])]


def at_z(pts, z):
    """x of a curve (points ordered by z) at height z."""
    p = sorted((b, a) for a, b in pts)
    if z <= p[0][0]:
        return p[0][1]
    for (z0, x0), (z1, x1) in zip(p, p[1:], strict=False):
        if z <= z1:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return p[-1][1]


def chain(*runs, r=2.0, step=9.0):
    """Closed outline from runs of points; the corners sharper than 35 degrees become arcs of radius r."""
    pts = []
    for run in runs:
        for q in run:
            if not pts or math.dist(q, pts[-1]) > 0.4:
                pts.append(q)
    if math.dist(pts[0], pts[-1]) < 0.4:
        pts.pop()
    dense = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        n = max(1, round(math.dist(a, b) / step))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    out = []
    for i, p in enumerate(dense):
        a, b = dense[i - 1], dense[(i + 1) % len(dense)]
        la, lb = math.dist(a, p), math.dist(p, b)
        ua, ub = ((a[0] - p[0]) / la, (a[1] - p[1]) / la), ((b[0] - p[0]) / lb, (b[1] - p[1]) / lb)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        if math.degrees(math.pi - 2 * half) < 35:
            out.append(p)
            continue
        t = min(r / math.tan(half), la * 0.8, lb * 0.8)
        s, e = (p[0] + ua[0] * t, p[1] + ua[1] * t), (p[0] + ub[0] * t, p[1] + ub[1] * t)
        for k in range(5):
            q = k / 4
            out.append(tuple((1 - q) ** 2 * s[j] + 2 * q * (1 - q) * p[j] + q * q * e[j] for j in (0, 1)))
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, [*out[1:], out[0]], strict=True))
    return out if area > 0 else out[::-1]


def inset(poly, d):
    """Move a counter-clockwise outline inwards by d."""
    out = []
    n = len(poly)
    for i, p in enumerate(poly):
        a = next(poly[i - k] for k in range(1, n) if math.dist(poly[i - k], p) > 1e-4)  # neighbours may coincide
        b = next(poly[(i + k) % n] for k in range(1, n) if math.dist(poly[(i + k) % n], p) > 1e-4)
        na, nb = (a[1] - p[1], p[0] - a[0]), (p[1] - b[1], b[0] - p[0])
        la, lb = math.hypot(*na), math.hypot(*nb)
        na, nb = (na[0] / la, na[1] / la), (nb[0] / lb, nb[1] / lb)
        m = (na[0] + nb[0], na[1] + nb[1])
        k = 2 / max(m[0] ** 2 + m[1] ** 2, 1.0)
        out.append((p[0] + m[0] * k * d, p[1] + m[1] * k * d))
    return out


def inside(p, poly):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, [*poly[1:], poly[0]], strict=True):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def fill(bm, ring, poly, y, step=18.0):
    """Skin the outline `poly` (its vertices are `ring`) on the surface y(x, z)."""
    x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
    z0, z1 = min(p[1] for p in poly), max(p[1] for p in poly)
    mid = []
    nx, nz = max(1, round((x1 - x0) / step)), max(1, round((z1 - z0) / step))
    for i in range(1, nx):
        for j in range(1, nz):
            q = (x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * (j + 0.5 * (i % 2)) / nz)
            if inside(q, poly) and min(math.dist(q, p) for p in poly) > step * 0.45:
                mid.append(q)
    n = len(poly)
    got = delaunay_2d_cdt([Vector(p) for p in poly + mid], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5)
    vs = [ring[o[0]] if o and o[0] < n else bm.verts.new((v.x, y(v.x, v.y), v.y)) for v, o in zip(got[0], got[3], strict=True)]
    for t in got[2]:
        if len({vs[i] for i in t}) == len(t):
            bm.faces.new([vs[i] for i in t])


def skin(name, poly, y, mat, back=BACK, r=1.8, wall=2.5, side=None, seg=2, step=24.0):
    """Hollow moulding: outline `poly`, face on y(x, z), edge radius r, straight walls to `back`. `side(x, z)` moves the rear end of the walls."""
    side = side or (lambda x, z: (x, z))
    rear = back if callable(back) else (lambda x, z: back)
    loops = []
    for i in range(seg + 1):
        a = math.pi / 2 * i / seg
        p = inset(poly, r * (1 - math.sin(a)))
        loops.append([(x, y(x, z) + r * (1 - math.cos(a)), z) for x, z in p])
    out = [side(x, z) for x, z in poly]
    loops.append([(x, rear(x, z), z) for x, z in out])
    if wall:
        q, s = inset(poly, wall), inset(out, wall)
        loops.append([(x, rear(x, z), z) for x, z in s])
        loops.append([(x, y(x, z) + wall, z) for x, z in q])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(poly)
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    fill(bm, vs[0], inset(poly, r), y, step)
    if wall:
        fill(bm, vs[-1], inset(poly, wall), lambda x, z: y(x, z) + wall, 45.0)
    else:
        bm.faces.new(vs[-1])
    return geo._link(name, bm, mat)


def sheet(name, poly, y, mat, tile, step=22.0):
    """Perforated sheet, both sides, its art repeated every `tile` = (w, h) mm."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, off in ((0, 0.0), (1, 0.6)):
        ring = [bm.verts.new((x, y(x, z) + off, z)) for x, z in poly]
        old = set(bm.faces)
        fill(bm, ring, poly, lambda x, z, off=off: y(x, z) + off, step)
        for q in [q for q in bm.faces if q not in old]:
            q.normal_update()
            if (q.normal.y < 0) != (k == 0):
                q.normal_flip()
            q.smooth = True
            for lp in q.loops:
                lp[lay].uv = (lp.vert.co.x / tile[0], lp.vert.co.z / tile[1])
    import bpy

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob
