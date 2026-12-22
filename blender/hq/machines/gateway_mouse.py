"""Microsoft Mouse 2.0, PS/2 version. Height and length are estimates; the profile is judged beside an oblique video frame of the 2.0A (gateway.sources.md). Origin under its middle.
"""

import math

import geo

try:
    from mathutils.bvhtree import BVHTree
except ImportError:  # the artwork stage runs outside Blender
    BVHTree = None

# Outline from above in mm, front +Y. The right side and both front corners are read off the frame of the underside (V
# ms-mouse-2-0a-pohja 00m15s: straight on, front edge square to the axis); the hollow for the thumb and the round rear, which the
# hand hides there, off hw-refs/small-objects/mouse-b/ms-mouse-2-ps2.jpg.
TRACE = [(-21.5, 55.4), (-10, 55.5), (2, 55.5), (13, 55.5), (22.5, 55.4), (26, 52.5), (28, 43), (30.2, 29.5), (32, 15), (33.2, 0), (33.7, -14), (33.0, -28),
         (30.2, -40), (24, -49.2), (14, -54.4), (2, -55.5), (-10, -54.6), (-20, -50.6), (-27.6, -43.5), (-31.8, -33), (-32.3, -20), (-29.5, -7), (-25.8, 5),
         (-23.6, 16), (-23.6, 28.5), (-25, 40), (-25.8, 49), (-25, 53.5)]  # fmt: skip
LONG = 111.0
SEAMY, SPLITX = 29.5, 5.5  # joint between buttons and shell, and the gap between the buttons


def smooth(pts, per=3):
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c, d = (pts[(i + k) % n] for k in (-1, 0, 1, 2))
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t**3) for q in (0, 1)))
    return out


EDGE = smooth(TRACE, 2)
MID = (2.0, -8.0)


PROFILE = [(-55.5, 17), (-45, 26), (-32, 32), (-16, 35), (0, 34), (16, 30.5), (32, 26), (46, 22), (55.5, 19)]


def height(y):
    """Top of the shell along the middle, rear to front: a long low hump, buttons sloping gently. Smooth through PROFILE."""
    p = PROFILE
    y = min(max(y, p[0][0]), p[-1][0])
    i = next(k for k in range(1, len(p)) if y <= p[k][0])
    (x0, h0), (x1, h1) = p[i - 1], p[i]

    def slope(k):
        return 0.0 if k in (0, len(p) - 1) else (p[k + 1][1] - p[k - 1][1]) / (p[k + 1][0] - p[k - 1][0])

    w = x1 - x0
    t = (y - x0) / w
    m0 = slope(i - 1) if i > 1 else (h1 - h0) / w
    m1 = slope(i) if i < len(p) - 1 else (h1 - h0) / w
    return (2 * t**3 - 3 * t**2 + 1) * h0 + (t**3 - 2 * t**2 + t) * w * m0 + (3 * t**2 - 2 * t**3) * h1 + (t**3 - t**2) * w * m1


def reach(x, y):
    """How far out (0 the middle, 1 the outline) a point of the plan lies."""
    dx, dy = x - MID[0], y - MID[1]
    if abs(dx) + abs(dy) < 1e-6:
        return 0.0
    best = 1.0
    for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:] + EDGE[:1], strict=True):
        ex, ey = bx - ax, by - ay
        det = dx * ey - dy * ex
        if abs(det) < 1e-9:
            continue
        t = ((ax - MID[0]) * ey - (ay - MID[1]) * ex) / det
        u = ((ax - MID[0]) * dy - (ay - MID[1]) * dx) / det
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = 1 / t
            break
    return min(1.0, best)


SKIN = []  # the finished shell as a search tree: thin parts lie on its facets, not on the ideal curve


def skin(x, y):
    hit = SKIN[0].ray_cast(geo.Vector((x, y, 100)), geo.Vector((0, 0, -1)))[0] if SKIN else None
    return hit.z if hit else z_at(x, y)


def z_at(x, y, s=None):
    s = reach(x, y) if s is None else s
    e = 4.4 + 5.0 * min(max((y + 10) / 40, 0.0), 1.0)  # round behind, flat with a tighter shoulder over the buttons
    return 10 + (height(y) - 10) * (1 - s**e) ** 0.5


def strip(name, pts, w, lift, mat):
    """Thin raised line lying on the shell."""
    rows = []
    for x, y in pts:
        l, r = (x - w / 2, y), (x + w / 2, y)
        rows.append([geo.Vector((*l, skin(*l) - 1)), geo.Vector((*l, skin(*l) + lift)), geo.Vector((*r, skin(*r) + lift)), geo.Vector((*r, skin(*r) - 1))])
    return geo.loft(name, rows, mat, True, True)


def side(y, k):
    """x of the outline at y on the right (k 1) or left (k -1)."""
    best = 0.0
    for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:] + EDGE[:1], strict=True):
        if (ay - y) * (by - y) <= 0 and ay != by:
            x = ax + (bx - ax) * (y - ay) / (by - ay)
            best = max(best, x * k)
    return best * k


def seam_y(x):
    return SEAMY - 1.6 * (x / 28) ** 2


def seams():
    """Cutters for the joints: across the shell and down both sides to the lower half, and between the buttons."""
    l, r, d, w = side(28, -1), side(28, 1), 1.0, 0.7
    xs = [l - 3, l + d, l + d + 0.15, *(l + d + (r - l - 2 * d) * i / 18 for i in range(1, 18)), r - d - 0.15, r - d, r + 3]
    rows = []
    for x in xs:
        low = 10.2 if x <= l + d or x >= r - d else skin(x, seam_y(x)) - d
        rows.append([geo.Vector((x, seam_y(x) + e, z)) for e, z in ((-w / 2, low), (w / 2, low), (w / 2, 60), (-w / 2, 60))])
    out = [geo.loft("s", rows, None)]
    rows = []
    for i in range(10):
        y = SEAMY - 0.3 + (55.5 - 1.0 - SEAMY) * i / 9
        rows.append([geo.Vector((SPLITX + e, y, z)) for e, z in ((-0.65, skin(SPLITX, y) - 1.2), (0.65, skin(SPLITX, y) - 1.2), (0.65, 60), (-0.65, 60))])
    rows += [[geo.Vector((SPLITX + e, y, z)) for e, z in ((-0.65, 10.2), (0.65, 10.2), (0.65, 60), (-0.65, 60))] for y in (54.5, 60)]
    out.append(geo.loft("s", rows, None))
    return out


def along(a, b, n):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def mouse(m, arts):
    def lp(s, z=None):
        out = []
        for x, y in EDGE:
            px, py = MID[0] + (x - MID[0]) * s, MID[1] + (y - MID[1]) * s
            out.append(geo.Vector((px, py, z if z is not None else z_at(px, py, s))))
        return out

    ss = [0.995, 0.975, 0.94, 0.88, 0.8, 0.7, 0.58, 0.44, 0.28, 0.12]
    low = [lp(0.93, 0.6), lp(0.965, 1.2), lp(0.988, 5.5), lp(1.0, 9.4), lp(0.99, 9.7), lp(1.0, 10)]  # the joint of the two halves
    body = geo.loft("mshell", [*low, *(lp(s) for s in ss)], m["mon"], True, True)
    SKIN[:] = [BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])]
    for t in seams():  # one at a time: they meet
        geo.cut(body, [t], m["seam"])
    geo.shade(body, math.radians(40))
    out = [body, strip("mridge", along((SPLITX - 3.1, 52.5), (SPLITX - 3.1, SEAMY + 2.6), 8), 1.3, 0.7, m["mon"])]
    rect, asp = arts["microsoft"]
    x, y, w = -8.6, SEAMY - 5.4, 17.4

    def at(u, v):
        p, q = x + u * w, y + v * w / asp + 0.05 * u * w
        return geo.Vector((p, q, skin(p, q) + 0.22))

    out.append(geo.wrap_decal("d_ms", at, m["decal"], rect, 8, 3))
    out.append(geo.cylinder("mboot", 3.0, CORD[1] - 4, CORD[1] + 2.5, "y", m["mcord"], (CORD[0], CORD[2]), 14, 0.6))
    return out


CORD = (2.5, 55.5, 9.5)


def far(mat):
    def lp(s, z=None):
        q = [(MID[0] + (x - MID[0]) * s, MID[1] + (y - MID[1]) * s) for x, y in EDGE[::3]]
        return [geo.Vector((x, y, z if z is not None else z_at(x, y, s))) for x, y in q]

    return [geo.loft("f", [lp(1, 0.6), lp(1, 10), lp(0.93), lp(0.58)], mat)]
