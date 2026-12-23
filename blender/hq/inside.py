"""Parts that sit on and between circuit boards, for the machines that open.

The first group draws into a bits.Kit in the frame set by `k.at`; `plate` and `plated` make objects.
Colours are names from bits.PATCHES and inside_art.EXTRA.  Places and sizes come from each machine's own table.
"""

import math

import bits
import geo
import pipeline as pl
import ports as pt


def legs(k, n, span, edge, zs, out, foot, wide=0.5, sides=(0, 1, 2, 3)):
    """Rows of leads. Side 0 is +x, then counter-clockwise; edge = half body along x and y."""
    for s in sides:
        c, q = ((1, 0), (0, 1), (-1, 0), (0, -1))[s], ((0, 1), (-1, 0), (0, -1), (1, 0))[s]
        e, ln = edge[s % 2], span[s % 2]
        h = ln / n * wide / 2
        for i in range(n):
            t = ((i + 0.5) / n - 0.5) * ln

            def at(o, v, z, t=t):
                return (c[0] * (e + o) + q[0] * (t + v), c[1] * (e + o) + q[1] * (t + v), z)

            b = k._add([at(-0.1, -h, zs), at(-0.1, h, zs), at(out, -h, zs * 0.86), at(out, h, zs * 0.86),
                        at(out + (0.25 if foot else 0), -h, 0.08), at(out + (0.25 if foot else 0), h, 0.08)])  # fmt: skip
            k.poly([b, b + 2, b + 3, b + 1], "tin")
            k.poly([b + 2, b + 4, b + 5, b + 3], "tin")
            if foot:
                f = k._add([at(out + 0.25 + foot, -h, 0.05), at(out + 0.25 + foot, h, 0.05)])
                k.poly([b + 4, f, f + 1, b + 5], "tin")


def chip(k, ref, q):
    (_, _, w, h), kind, n, tall, _, _ = q
    if kind == "qfp":
        legs(k, n, (h * 0.93, w * 0.93), (w / 2, h / 2), tall * 0.5, 0.7, 0.9)
    elif kind == "plcc":
        a = n if w <= h * 1.02 else round(n * w / h)
        legs(k, a, (h * 0.86, w * 0.86), (w / 2, h / 2), tall * 0.62, 0.32, 0, 0.62)
    else:
        legs(k, n, (h * 0.9, w * 0.9), (w / 2, h / 2), tall * 0.5, 0.5, 0.7, 0.42, (0, 2) if kind == "soh" else (1, 3))
    k.box(w, h, tall * 0.5, "chip", z=0.25, taper=-0.12)
    k.box(w, h, tall * 0.5, "chip", z=0.25 + tall * 0.5, taper=0.18, top=ref)


def tant(k, w, h, tall=2.7):
    along = w > h
    a, b = max(w, h) * 0.8, min(w, h) * 0.9
    s = k.m
    if not along:
        k.m = s @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
    k.box(a, b, tall * 0.5, "tant", z=0.15)
    k.box(a, b, tall * 0.5, "tant", z=0.15 + tall * 0.5, taper=0.16)
    k.box(a * 0.13, b * 0.86, 0.04, "tantmark", x=-a * 0.36, z=0.13 + tall)
    k.box(a * 0.4, b * 0.12, 0.03, "tantmark", x=a * 0.1, y=b * 0.15, z=0.13 + tall)
    for q in (-1, 1):
        k.box(a * 0.13, b * 0.72, tall * 0.55, "tin", x=q * a * 0.54, z=0.05)
    k.m = s


def small(k, along, ln=3.0, wd=1.7, dark=False, tall=0.75):
    a, b = (ln, wd) if along else (wd, ln)
    k.box(a, b, tall, "tin", z=0.05)
    k.box(a * (0.58 if along else 1.02), b * (1.02 if along else 0.58), tall + 0.05, "smdr" if dark else "smdc", z=0.05)


def crystal(k, along, ln=11.0, tall=3.4):
    s = k.m
    if not along:
        k.m = s @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
    r = 2.0
    for f, z0, z1 in ((1.2, 0.2, 0.8), (1.0, 0.8, tall)):
        pts = []
        for i in range(20):
            t = 2 * math.pi * i / 20
            pts.append((math.copysign(ln / 2 - r, math.cos(t)) + r * f * math.cos(t), r * f * math.sin(t)))
        lo, md = k._add([(x, y, z0) for x, y in pts]), k._add([(x, y, z1 - 0.4) for x, y in pts])
        hi = k._add([(x * 0.95, y * 0.84, z1) for x, y in pts])
        for i in range(20):
            j = (i + 1) % 20
            k.poly([lo + i, lo + j, md + j, md + i], "crystal")
            k.poly([md + i, md + j, hi + j, hi + i], "crystal")
        k.poly([hi + i for i in range(20)], "crystal")
    k.m = s


def can(k):
    """Aluminium surface mount electrolytic on its black foot."""
    k.box(4.3, 4.3, 0.9, "black", z=0.1)
    k.tube([(1.75, 1.0), (2.0, 1.3), (2.0, 5.0), (1.75, 5.4)], "captop", "z", 12)
    k.box(1.1, 2.6, 0.05, "black", x=-1.1, z=5.4)


def power(k, w, h, side):
    """Three-legged regulator lying on its tab; legs to the l, r or u of the reading direction."""
    s = k.m
    k.m = s @ bits.Matrix.Rotation(math.radians({"l": 180, "r": 0, "u": 90}[side]), 4, "Z")
    ln, wd = (w, h) if side in "lr" else (h, w)
    k.box(ln * 0.16, wd * 0.96, 1.3, "tin", x=-ln * 0.44, z=0.1)
    k.box(ln * 0.6, wd * 0.96, 4.2, "transistor", x=-ln * 0.08, z=0.1, taper=0.3)
    for q in (-1, 0, 1):
        k.box(ln * 0.12, wd * 0.12, 0.8, "tin", x=ln * 0.27, y=q * wd * 0.3, z=1.6)
        k.box(ln * 0.14, wd * 0.12, 0.7, "tin", x=ln * 0.4, y=q * wd * 0.3, z=0.05)
    k.m = s


def header(k, cols, rows, pin=5.6):
    k.box(cols * 2.54, rows * 2.54, 2.4, "black", z=0.05)
    for i in range(cols):
        for j in range(rows):
            k.box(0.66, 0.66, pin, "gold", x=(i - (cols - 1) / 2) * 2.54, y=(j - (rows - 1) / 2) * 2.54, z=2.4)


def shroud(k, w, d, h, col, wall=1.0, z=0.0, floor=1.6):
    """Open box header."""
    for q in (-1, 1):
        k.box(w, wall, h, col, y=q * (d - wall) / 2, z=z)
        k.box(wall, d - 2 * wall, h, col, x=q * (w - wall) / 2, z=z)
    k.box(w - 2 * wall, d - 2 * wall, floor, col, z=z)


def turned_top(k, r, z, rect, n=48):
    u0, v0, u1, v1 = k.rects[rect][0]
    c = pt.circle(1, n)
    i = k._add([(r * x, r * y, z) for x, y in c])
    k.poly(
        list(range(i, i + n)),
        [((u0 + u1) / 2 + x * (u1 - u0) * 0.495, (v0 + v1) / 2 + y * (v1 - v0) * 0.495) for x, y in c],
    )


def smooth(pts, per=6):
    """Catmull-Rom through the points."""
    v = [geo.Vector(p) for p in pts]
    v = [2 * v[0] - v[1], *v, 2 * v[-1] - v[-2]]
    out = []
    for a, b, c, d in zip(v, v[1:], v[2:], v[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, v[-2]]


def cable(k, pts, r, col, n=8, per=6):
    k.wire(smooth(pts, per), r, col, n)


def plate(m, br, name, rect, x0, x1, y0, y1, ztop, flip=False, thick=1.6):
    """Circuit board: picture on top. `flip`: drawn as read from the rear, so its right is -x."""
    ob = geo.prism("bits_" + name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", ztop - thick, ztop, m["boards"])
    lay_ = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br[rect]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if f.normal.z > 0.5:
                s, t = (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)
                if flip:
                    s, t = 1 - s, 1 - t
                lay_[li].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
            else:
                lay_[li].uv = br["under" if f.normal.z < -0.5 else "edge"]
    return ob


def plated(obs, m, size=150.0):
    """Lay the galvanised tile over sheet metal in true size."""
    for ob in obs:
        if not ob.data.materials or m["zinc"].name not in [x.name for x in ob.data.materials if x]:
            continue
        la = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            n = [abs(v) for v in f.normal]
            i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
            for li in f.loop_indices:
                c = ob.matrix_world @ ob.data.vertices[ob.data.loops[li].vertex_index].co
                la[li].uv = (c[i] / size, c[j] / size)
    return obs
