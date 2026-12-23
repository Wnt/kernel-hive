"""Microsoft wheel mouse of the set: the asymmetric, kidney-shaped body Microsoft sold as the IntelliMouse.

The plan is read off a straightened photo (thousandths of the picture, then scaled to the maker's
115 x 66 mm); the side profile is an estimate held to the maker's 40 mm height. Local frame: middle of
the body at 0, 0, the buttons towards +Y (away from the user), z 0 the desk.
"""

import math

import geo

try:
    from mathutils.bvhtree import BVHTree
except ImportError:  # the art stage runs outside Blender
    BVHTree = None

L, W, H = 115.0, 66.0, 40.0
OUT = [(150, 62), (200, 32), (290, 10), (424, 0), (520, 14), (600, 36), (632, 62), (648, 130), (662, 220), (669, 330), (668, 440), (655, 580),
       (630, 700), (585, 820), (520, 915), (430, 985), (330, 1024), (240, 1022), (160, 985), (90, 910), (46, 800), (32, 700),
       (42, 610), (68, 520), (100, 430), (121, 340), (129, 240), (133, 130)]  # fmt: skip
SX, SY = W / (669 - 32), L / 1026


def pt(px, py):
    return ((px - 350) * SX, (513 - py) * SY)


def outline(n=48):
    """Closed Catmull-Rom through the read points, evenly spaced."""
    p = [geo.Vector((*pt(*q), 0)) for q in reversed(OUT)]
    fine, m = [], len(p)
    for i in range(m):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for k in range(6):
            t = k / 6
            fine.append(
                0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    total = [0.0]
    for i in range(len(fine)):
        total.append(total[-1] + (fine[(i + 1) % len(fine)] - fine[i]).length)
    out, j = [], 0
    for i in range(n):
        s = total[-1] * i / n
        while total[j + 1] < s:
            j += 1
        f = (s - total[j]) / max(1e-6, total[j + 1] - total[j])
        out.append(fine[j].lerp(fine[(j + 1) % len(fine)], f))
    return out


def crest(y):
    """Height of the back along the body: low nose, hump behind the middle, round tail."""
    t = (y + L / 2) / L  # 0 tail, 1 nose
    pts = [(-0.02, 17), (0.12, 29), (0.28, 37.5), (0.42, H), (0.58, 38.4), (0.75, 32.5), (0.9, 28.5), (1.02, 25.5)]
    for (a, u), (b, v) in zip(pts, pts[1:], strict=False):
        if t <= b:
            q = max(0.0, (t - a) / (b - a))
            return u + (v - u) * (0.6 * q + 0.4 * q * q * (3 - 2 * q))
    return pts[-1][1]


def body(m):
    edge = outline()
    core = geo.Vector((*pt(385, 500), 0))
    loops = []
    # (how far in towards the spine, share of the height there)
    prof = [
        (0.05, 0.0),
        (0.02, 0.05),
        (0.0, 0.16),
        (0.0, 0.36),
        (0.02, 0.54),
        (0.05, 0.7),
        (0.11, 0.83),
        (0.22, 0.91),
        (0.4, 0.955),
        (0.6, 0.987),
        (0.8, 0.998),
        (1.0, 1.0),
    ]
    for i, f in prof:
        lp = []
        for p in edge:
            spine = geo.Vector((core.x, core.y + (p.y - core.y) * 0.72, 0))
            q = p.lerp(spine, i)
            lp.append(geo.Vector((q.x, q.y, 0.8 + (crest(q.y) - 0.8) * f)))
        loops.append(lp)
    ob = geo.loft("mbody", loops, m["mwhite"], True, False)
    geo.shade(ob, math.radians(70))
    return ob


def mouse(m, arts):
    ob = body(m)
    tree = BVHTree.FromPolygons([v.co[:] for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])

    def top(px, py, lift=0.0):
        x, y = pt(px, py)
        hit = tree.ray_cast(geo.Vector((x, y, 90)), geo.Vector((0, 0, -1)))
        return (hit[0] + hit[1] * lift) if hit[0] else geo.Vector((x, y, 10))

    out = [ob]
    wx, wy = pt(431, 105)
    geo.cut(ob, [geo.prism("c", geo.rrect(9.6, 15.6, 4.4, 5, wx, wy), "z", 14, 60, None)], m["groove"])
    ring = [
        top(431 + 47 * math.cos(t), 105 + 69 * math.sin(t), 0.02) for t in [2 * math.pi * i / 22 for i in range(23)]
    ]
    out.append(geo.tube("mring", ring, 0.7, m["mwhite"], 4, 1))
    # split between the buttons, and the seam behind them with its dip under the wheel
    seams = [[(424, 1), (424, 14), (424, 30)], [(434, 166), (435, 190), (435, 232)],
             [(131, 252), (150, 246), (200, 234), (270, 221), (340, 212), (392, 210), (410, 219), (424, 231), (436, 236), (450, 231),
              (466, 217), (484, 213), (540, 218), (600, 231), (640, 243), (667, 256)]]  # fmt: skip
    for s in seams:
        out.append(geo.tube("mseam", [top(*p, 0.0) for p in s], 0.42, m["groove"], 4, 2))
    c = top(431, 105)
    r, n = 9.2, 24
    rim = []
    for x, q in ((-3.6, r - 1.6), (-3.0, r - 0.3), (-1.4, r), (1.4, r), (3.0, r - 0.3), (3.6, r - 1.6)):
        rim.append(
            [
                geo.Vector(
                    (wx + x, wy + q * math.cos(2 * math.pi * i / n), c.z - 7.0 + q * math.sin(2 * math.pi * i / n))
                )
                for i in range(n)
            ]
        )
    wheel = geo.loft("wheel", rim, m["wheel"])
    geo.shade(wheel, math.radians(40))
    out.append(wheel)
    # the print sits on the curved back, under the left button
    a, b = geo.Vector((172, 280, 0)), geo.Vector((362, 252, 0))

    def at(u, v):
        p = a.lerp(b, u + 0.5)
        return top(p.x, p.y - 4 - 44 * v, 0.14)

    out.append(geo.wrap_decal("d_ms", at, m["decal"], arts["microsoft"][0], 14, 4))
    x, y = pt(424, 0)
    out.append(geo.cylinder("mboot", 3.4, y - 4, y + 5, "y", m["cable"], (x, 12.5), 12))
    out.append(geo.prism("mbase", [(p.x * 0.96, p.y * 0.97) for p in outline(40)], "z", 0.0, 1.4, m["mwhite"]))
    return out


def cord_end():
    x, y = pt(424, 0)
    return (x, y + 4, 12.5)


def far(mat):
    e = outline(12)
    lo = [geo.Vector((p.x, p.y, 0)) for p in e]
    mid = [geo.Vector((p.x, p.y, crest(p.y) * 0.4)) for p in e]
    up = [geo.Vector((p.x * 0.72, p.y * 0.8, crest(p.y * 0.8) * 0.88)) for p in e]
    tip = [geo.Vector((p.x * 0.3, p.y * 0.45, crest(p.y * 0.45) * 0.985)) for p in e]
    return [geo.loft("f", [lo, mid, up, tip], mat, True, True)]


__all__ = ["cord_end", "far", "mouse"]
