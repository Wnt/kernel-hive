"""The bench of the CRAY X-MP: five wedges of two seats each, upholstered, over the power supplies. A wedge has a lid (the seats) and a
front cover, both padded vinyl; the black sheet boxes under them are hollow. Frame of a wedge: its middle at phi = 0, front -Y."""

import math

from machines import crayxmp_layout as lay
from machines.crayxmp_tower import plate, raw

A = math.radians(lay.STEP)


def radial(r, t):
    """Point on the ray at angle t (radians), on a straight line between corners of radius r that lie STEP apart."""
    k = math.floor(t / A)
    mid = (k + 0.5) * A
    q = r * math.cos(A / 2) / math.cos(t - mid)
    return q * math.sin(t), -q * math.cos(t)


def ease(q, w):
    """0 at the seam, 1 from w on, round like a cushion."""
    q = max(0.0, min(1.0, q / w))
    return math.sqrt(max(0.0, 1 - (1 - q) ** 2))


def bow(t):
    """How far the front edge of a seat swells out between its two corners: photos 241 and Blu1."""
    f = abs(t) / A
    return 9.0 * math.sin(math.pi * min(1.0, f)) ** 0.8 - 5.0


def lid(m):
    """Two seats in one cover, domed, with a sewn valley between them, rounded over the front edge and the two sides."""
    r0, r1 = lay.CHORD / math.cos(A / 2) - 26, lay.RB
    us = [0, 0.012, 0.035, 0.08, 0.16, 0.3, 0.5, 0.7, 0.84, 0.92, 0.965, 0.988, 1]
    vs_ = [0, 0.05, 0.14, 0.3, 0.52, 0.74, 0.86, 0.93, 0.968, 0.988, 0.998]
    ts = [-A + u * A for u in us] + [u * A for u in us[1:]]
    gap = 0.0016  # half the gap to the next wedge
    verts, rows = [], []
    for v in vs_:
        row = []
        for t in ts:
            t = max(-A + gap, min(A - gap, t))
            f = abs(t) / A
            side = min(f, 1 - f)  # from the seam in the middle, from the outer side
            seam = 0.35 + 0.65 * ease(f, 0.10) if f < 1 - f else ease(1 - f, 0.10)
            r = r0 + (r1 - r0) * v
            x, y = radial(r + bow(t) * v**4, t)
            dome = 0.55 + 0.45 * math.sin(math.pi * min(1, side * 2 + 0.05) / 2)
            back = 0.12 + 0.88 * ease(v, 0.3)
            front = ease(1.0 - v, 0.2)
            crease = 1.1 * math.sin(9 * v + 5 * t) * math.sin(3 * f * math.pi)
            z = lay.SEAT - 4 + (lay.CROWN * dome * back + crease * back) * front * seam
            row.append(len(verts))
            verts.append((x, y, z))
        rows.append(row)
    for d, z in ((0.0, lay.SEAT - 9), (0.4, lay.SEAT - 14), (-1.2, lay.LIP + 3.5), (-5.0, lay.LIP), (-22, lay.LIP)):  # over the edge and under
        row = []
        for t in ts:
            t = max(-A + gap, min(A - gap, t))
            f = abs(t) / A
            pinch = 0 if d < -10 else 2.5 * (1 - ease(min(f, 1 - f), 0.045))
            x, y = radial(r1 + d - pinch + bow(t), t)
            row.append(len(verts))
            verts.append((x, y, z))
        rows.append(row)
    faces = []
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(len(a) - 1):
            faces.append((a[i], b[i], b[i + 1], a[i + 1]))
    top = len(vs_)
    for e in (0, -1):  # the padded sides, down to the lip
        edge = [r[e] for r in rows[: top + 4]]
        low = []
        for k in edge[:top]:
            x, y, _ = verts[k]
            low.append(len(verts))
            verts.append((x, y, lay.LIP))
        for i in range(top - 1):
            q = (edge[i], low[i], low[i + 1], edge[i + 1])
            faces.append(q if e == 0 else q[::-1])
        q = (edge[top - 1], low[top - 1], *(edge[top : top + 4][::-1]))
        faces.append(q if e == 0 else q[::-1])
    return raw("lid", verts, faces, m["vinyl"])


def front(m):
    """Front cover: padded sheets on the two flat faces, sewn at the middle corner, turned in at the rim."""
    e = 0.0045
    us = [0, 0.015, 0.05, 0.5, 0.955, 0.982, 1]
    ts = [-A + e + u * (A - e) for u in us] + [u * (A - e) for u in us[1:]]
    z0, z1 = lay.SKIRT, lay.LIP - 1.5
    r1 = lay.RB - 12
    prof = [(-16, z0 + 1), (-5, z0), (-1.2, z0 + 3), (0, z0 + 10), (0, (z0 + z1) / 2), (0, z1 - 10), (-1.2, z1 - 3), (-5, z1), (-16, z1 - 1)]
    verts, rows = [], []
    for d, z in prof:
        row = []
        for t in ts:
            f = abs(t) / A
            q = 5.0 * (1 - ease(f, 0.02)) + 7 * (1 - ease(1 - e / A - f, 0.03))
            x, y = radial(r1 + d - q, t)
            row.append(len(verts))
            verts.append((x, y, z))
        rows.append(row)
    faces = [(a[i], a[i + 1], b[i + 1], b[i]) for a, b in zip(rows, rows[1:], strict=False) for i in range(len(a) - 1)]
    for s in (0, -1):  # the covers go round the sides of the box a little
        edge = [r[s] for r in rows]
        inn = []
        for k in edge:
            x, y, z = verts[k]
            q = 1 - 16 / math.hypot(x, y)
            inn.append(len(verts))
            verts.append((x * q, y * q, z))
        for i in range(len(edge) - 1):
            q = (edge[i], edge[i + 1], inn[i + 1], inn[i])
            faces.append(q if s == 0 else q[::-1])
    return raw("front", verts, faces, m["vinyl"])


def case(m):
    """What stays: the sheet box of a power wedge with its two sides, back and floor, and the black foot that shows under the cover."""
    out = []
    r0, r1 = lay.CHORD / math.cos(A / 2) - 14, lay.RW
    c0 = [radial(r0, t) for t in (-A + 0.002, 0, A - 0.002)]
    c1 = [radial(r1, t) for t in (-A + 0.002, 0, A - 0.002)]
    b = m["cx_black"]
    out.append(plate("floor", [*c0, *c1[::-1]], "z", 3, 5, b))
    for s in (0, 2):
        (x0, y0), (x1, y1) = c0[s], c1[s]
        d = math.hypot(x1 - x0, y1 - y0)
        k = (1 if s == 0 else -1) * 2.5 / d
        n = (-(y1 - y0) * k, (x1 - x0) * k)
        out.append(plate("side", [(x0, y0), (x1, y1), (x1 + n[0], y1 + n[1]), (x0 + n[0], y0 + n[1])], "z", 0, lay.LIP - 2, b))
    foot = [radial(lay.RB - 24, t) for t in (-A + 0.001, 0, A - 0.001)]
    back = [radial(lay.RB - 28, t) for t in (A - 0.001, 0, -A + 0.001)]
    out.append(plate("foot", foot + back, "z", 0, lay.SKIRT + 6, b))
    inner = [radial(r0, t) for t in (-A + 0.002, 0, A - 0.002)]
    out.append(plate("back", inner + [radial(r0 + 2.5, t) for t in (A - 0.002, 0, -A + 0.002)], "z", 0, lay.LIP - 2, b))
    return out


def end_cover(m, s):
    """Padded sheet on the bench end that faces the opening; frame of the machine."""
    phi = s * 135
    x0, y0 = lay.polar(lay.R - 34, phi)
    x1, y1 = lay.polar(lay.RB - 19, phi)
    n = (math.cos(math.radians(phi)) * s, math.sin(math.radians(phi)) * s)  # toward the opening
    q = [(x0, y0), (x1, y1), (x1 + n[0] * 12, y1 + n[1] * 12), (x0 + n[0] * 12, y0 + n[1] * 12)]
    ob = plate("end", q, "z", lay.SKIRT, lay.LIP - 2, m["cx_black"], 5, 2)
    k = [(x0, y0), (x1 * 0.996, y1 * 0.996), (x1 * 0.996 + n[0] * 4, y1 * 0.996 + n[1] * 4), (x0 + n[0] * 4, y0 + n[1] * 4)]
    return [ob, plate("end_foot", k, "z", 0, lay.SKIRT + 4, m["cx_black"])]
