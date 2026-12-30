"""Shapes of the Indigo2 case: strips that follow the outline of the case in plan, with ribs or the swelling smooth part on them."""

import math

import geo

from machines.indigo2 import layout as lay
from machines.indigo2.layout import B, CORNER, DEEP, F, L, R

try:
    import bmesh
    import bpy
except ImportError:  # the art stage runs outside Blender
    bmesh = bpy = None


def front(x0, x1, step=30.0):
    """Points along the front: (x, y, outward x, outward y, height of the line or None)."""
    n = max(1, round((x1 - x0) / step))
    return [(x, F, 0, -1, lay.line_front(x)) for x in (x0 + (x1 - x0) * i / n for i in range(n + 1))]


def right(y0, y1, step=40.0):
    n = max(1, round((y1 - y0) / step))
    return [(R, y, 1, 0, lay.line_right(y)) for y in (y0 + (y1 - y0) * i / n for i in range(n + 1))]


def corner(side, n=5):
    """Front corner, walked from left to right."""
    out = []
    for i in range(1, n):
        t = math.pi / 2 * i / n
        if side < 0:
            nx, ny, line = -math.cos(t), -math.sin(t), None
            cx = L + CORNER
        else:
            nx, ny, line = math.sin(t), -math.cos(t), lay.line_front(R - CORNER)
            cx = R - CORNER
        out.append((cx + CORNER * nx, F + CORNER + CORNER * ny, nx, ny, line))
    return out


def left(y0=B):
    """From the rear end of the left side to its front."""
    return [(L, y0, -1, 0, None), (L, F + CORNER, -1, 0, None)]


def at(p, out, z):
    return geo.Vector((p[0] + p[2] * out, p[1] + p[3] * out, z))


def swell(p, z):
    return -DEEP if p[4] is None else lay.swell(z - p[4])


def grid(name, rows, mat, angle=32, flip=False):
    """Open sheet between rows of points; coinciding points are welded."""
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            q = (a[i], a[i + 1], b[i + 1], b[i])
            bm.faces.new(q[::-1] if flip else q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.003)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(angle))
    return ob


STEPS = (-7.2, -5.6, -4.2, -2.8, -1.4, 0.0, 3.0, 7.0, 12.0, 18.0, 26.0, 36.0)


def heights(p, z0, z1):
    if p[4] is None:
        return [z0] * (len(STEPS) + 1) + [z1]
    return [z0, *(min(z1, max(z0, p[4] + d)) for d in STEPS), z1]


def skin(name, path, z0, z1, mat, inset=0.0, flip=False):
    """Smooth part and floor of the slots. `inset` draws the same sheet further in, as the inner face."""
    cols = [[at(p, swell(p, z) - inset, z) for z in heights(p, z0, z1)] for p in path]
    return grid(name, [list(r) for r in zip(*cols, strict=True)], mat, 32, flip)


def cap(name, p, z0, z1, back, mat, normal):
    """End wall of a skin: from its face back to the plane `back` (an x on the sides, a y on the front)."""
    pts = [at(p, swell(p, z), z) for z in heights(p, z0, z1)]
    a, b = pts[-1].copy(), pts[0].copy()
    for q in (a, b):
        if abs(p[3]) > 0.5:
            q.y = back
        else:
            q.x = back
    clean = []
    for q in [*pts, a, b]:
        if not clean or (q - clean[-1]).length > 0.01:
            clean.append(q)
    return geo.face(name, clean, normal, mat)


def rib(name, path, z0, z1, mat, ends=(True, True), r=0.7, crown=False):
    """One rib along the path, its two front edges rounded; the smooth part swallows it where it stands further out."""

    def prof(p):
        low, root = (min(-r - 0.1, max(-DEEP, swell(p, z) - 0.4)) for z in (z0, z1))
        out = [(low, z0), (-r, z0), (-r * 0.3, z0 + r * 0.3), (0, z0 + r)]
        return out + ([(0, z1 - 1.7)] if crown else [(0, z1 - r), (-r * 0.3, z1 - r * 0.3), (-r, z1), (root, z1)])

    cols = [[at(p, o, z) for o, z in prof(p)] for p in path]
    out = [grid(name, [list(q) for q in zip(*cols, strict=True)], mat, 50)]
    for on, p in zip(ends, (path[0], path[-1]), strict=True):
        if on:
            s = -1 if p is path[0] else 1
            pts = [at(p, o, z) for o, z in prof(p)] + ([at(p, prof(p)[-1][0], z1 - 1.7)] if crown else [])
            way = (s, 0, 0) if abs(p[3]) > 0.5 else (0, -s if p[0] < 0 else s, 0)
            out.append(geo.face(name, pts, way, mat))
    return out


ROLL = ((0.0, -1.7), (0.15, -1.0), (0.6, -0.35), (1.7, 0.0))


def crown(name, path, mat, top=lay.TOP):
    """Rounded upper edge; returns the object and its inner ends, the outline of the flat top."""
    rows = [[at(p, max(0.0, swell(p, top - 1.7)) - i, top + dz) for p in path] for i, dz in ROLL]
    return grid(name, rows, mat, 50), [(q.x, q.y) for q in rows[-1]]


def course(z0, xa=None, xb=None, ya=None, yb=None):
    """Path of a rib whose lower edge is z0, along the front from xa to xb and the right side from ya to yb, as far as it shows;
    None when the smooth part covers all of it."""
    out = []
    if xa is not None:
        end = (121.1 - z0) / 0.123 - 169.0 + 4.0
        if end <= xa:
            return None
        flat = max(xa, end - 82.0)  # from here on the slot grows shallow
        if end < R - CORNER or ya is None:
            stop = min(xb, end)
            return (
                front(xa, flat, 999)[: 1 + (flat > xa)] + front(flat, stop, 26)[1:]
                if flat < stop
                else front(xa, stop, 999)
            )
        out = front(xa, R - CORNER, 999) + corner(1)
        ya = F + CORNER
    if ya is None:
        return None
    end = -128.0 + (69.6 - z0) / 0.155 if z0 < 69.6 else F + (72.0 - z0) / 0.023
    end = min(yb, end + 8.0)
    return out + right(ya, end, 999) if end > ya else out or None
