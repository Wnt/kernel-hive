"""Silicon Graphics desk parts: granite AT-101 keyboard, three-button mouse, IndyCam. Sources in sgi.py."""

import math

import geo
import keyboard as kb
from machines.dim8100_live import tag
from parts import mark
from sgi_art import TOPCUT, at101_keys


def keyboard(m, arts):
    keys = at101_keys()
    kb.assign(keys, arts["at101"])
    ox = -22.5 * kb.U / 2
    for k in keys:
        k.x += ox
    # main block's top edge sits 87 mm behind the front edge plus five rows
    f, r = -103.5, 103.5
    ang, zc, yc = 6.2, 28.0, f + 24.5 + 5 * kb.U
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    prof = [(f + 3, 2), (f + 0.8, 6), (f, 10), (f + 0.4, top(f) - 5), (f + 3, top(f + 3) - 1.6), (f + 9, top(f + 9))]
    prof += [
        (66, top(66)),
        (72, top(72) + 0.8),
        (r - 9, top(66) + 1.6),
        (r - 3, top(66) - 0.8),
        (r, top(66) - 6),
        (r - 2, 2),
    ]
    body = geo.loft("kbcase", [geo.yz(prof, x) for x in (-233, 233)], m["kcase"])
    geo.bevel(body, 2.4, 4, 38)
    groups = {}
    for k in keys:
        u = (k.x - ox + k.w / 2) / kb.U
        gx = 0 if u < 15.1 else 1 if u < 18.4 else 2
        g = (gx, 0)
        if k.y < 0:
            g = (gx, 1, 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
        elif gx == 1:
            g = (gx, 0, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        elif gx == 0 and k.y > 3.5 * kb.U:
            g = (0, 3) if 2.4 < u < 12.6 else (0, 2, u > 8)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -10, 20, 0.6), ang, yc, zc)], m["plate"])
    capo = kb.caps(
        "caps", keys, {"a": m["key"], "m": m["keymod"]}, arts["at101"]["white"], TOPCUT, 9.6, 0.9, fine=True, seg=2
    )
    geo.move(capo, (0, 0, -3.2))
    kb.tilt_onto(capo, ang, yc, zc)
    parts = [body, capo]
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))

    def on(name, h, x, y, lift=0.15):
        parts.append(mark(m, arts, name, h, (x, y, top(y) + lift), (1, 0, 0), up))

    on("cube", 15.5, -205, 84, 2.0)
    on("sgk", 55 / arts["sgk"][1], -166, 83.5, 1.9)
    yl = yc + 1.5 * kb.U
    panel = geo.box("ledp", (75, 19.5, 0.8), (0, 0, 0), m["kcase"], 0.2, 1)
    kb.tilt_onto(geo.move(panel, (176, yl - yc, -0.55)), ang, yc, zc)
    parts.append(panel)
    for i, s in enumerate(("Num", "Caps", "Scroll")):
        x = 147 + 25.5 * i
        on("k_" + s, 7.2, x + 2, yl + 3.5, 0.45)
        led = geo.box("kled", (4.6, 1.9, 0.6), (x, yl - 6 - yc, -0.1), m["plate"], 0.1, 1)
        parts += tag("lamp_" + s.lower(), kb.tilt_onto(led, ang, yc, zc))
    # the joint between top and bottom shell, seen along the front lip
    parts.append(geo.box("kseam", (462, 0.5, 0.45), (0, f + 0.05, 9.4), m["plate"], 0))
    for s in (-1, 1):
        for y in (f + 14, r - 14):
            parts.append(geo.box("kfoot", (24, 12, 3), (s * 180, y, 0), m["plate"], 0.6, 1))
    return parts


# --- three-button mouse ------------------------------------------------------


def outline(w, ln):
    """Blunt front (+y) with tight corners, widest behind the buttons, tapering to a round heel.
    Traced from a seller photo of the underside, SGI part 063-0009-001."""
    half = [(math.cos(a), 0.08 - 0.58 * math.sin(a)) for a in (math.pi / 2 * i / 14 for i in range(14, -1, -1))]
    half += [
        (0.998, 0.16),
        (0.988, 0.26),
        (0.965, 0.36),
        (0.948, 0.405),
        (0.936, 0.422),
        (0.912, 0.435),
        (0.875, 0.443),
        (0.83, 0.449),
    ]
    half += [(0.64, 0.468), (0.42, 0.485), (0.2, 0.497), (0, 0.5)]
    pts = [(x * w / 2, y * ln) for x, y in half]
    return pts + [(-x, y) for x, y in reversed(pts[1:-1])]


def mouse(m, arts):
    w, ln = 63.0, 112.0

    def crown(x, y):
        return 35.5 - 0.0021 * (y + 12) ** 2 - 0.0052 * x * x

    p = []
    skirt = [geo.xy(outline(w - 6, ln - 6), 0.8), geo.xy(outline(w - 2, ln - 2), 3), geo.xy(outline(w, ln), 8)]
    skirt += [geo.xy(outline(w, ln), 14.2)]
    dome = [geo.xy(outline(w - 0.2, ln - 0.2), 14.9)]
    for i in range(1, 11):  # superellipsoid shell: full shoulders, no plateau
        a = math.pi / 2 * i / 10.6
        c, k = math.cos(a) ** 0.62, math.sin(a) ** 0.66
        dome.append(geo.xy(outline(w * c, ln * c), lambda x, y, k=k: 14.9 + (crown(x, y) - 14.9) * k))
    p.append(geo.loft("mbase", skirt, m["gran"]))
    p.append(geo.loft("mgap", [geo.xy(outline(w - 1.6, ln - 1.6), z) for z in (13, 16)], m["dark"]))
    body = geo.loft("mbody", dome, m["gran"])
    # button joints: one across, two along
    for size, x, y in (((80, 0.55, 40), 0, 22), ((0.55, 60, 40), -10.5, 52.4), ((0.55, 60, 40), 10.5, 52.4)):
        zt = 16.2 if size[0] > 1 else 17.5
        geo.cut(body, [geo.box("s", size, (x, y, zt), None, 0)], m["dark"])
    geo.shade(body, math.radians(40))
    p.append(body)
    p.append(geo.cylinder("mrel", 3.1, ln / 2 - 4, ln / 2 + 9, "y", m["cable"], (0, 11), 14, 0.8))
    return p


def outline_early(w, ln):
    """The Indy's own mouse, SGI part 063-0001-001: a rounded rectangle, a little narrower at the buttons, from the seller video's
    frames straight from above and below."""
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        c, s = math.cos(a), math.sin(a)
        x, y = math.copysign(abs(c) ** 0.52, c), math.copysign(abs(s) ** (0.52 if s > 0 else 0.62), s)
        pts.append((x * w / 2 * (1 - 0.05 * max(0, y) - 0.02 * max(0, -y)), y * ln / 2))
    return pts


def mouse_early(m, arts):
    """Tall base and a thin top shell that follows its arch; dimples in the two outer buttons."""
    w, ln = 67.0, 106.0

    def through(pts, y):
        for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
            if y <= b:
                t = max(0.0, (y - a) / (b - a))
                return p + (q - p) * t * t * (3 - 2 * t) if a == pts[0][0] else p + (q - p) * t
        return pts[-1][1]

    def bend(pts):
        """The same line, smoothed."""
        return lambda y: sum(through(pts, y + d) for d in (-9, -6, -3, 0, 3, 6, 9)) / 7

    joint = bend([(-53, 19), (-38, 22.5), (-15, 24.5), (5, 22), (30, 14.5), (53, 8)])
    crown = bend([(-53, 31), (-32, 35.5), (-8, 36.5), (12, 33), (35, 23), (53, 14.5)])
    p = []
    skirt = [geo.xy(outline_early(w - d, ln - d), z) for d, z in ((7, 0.8), (3, 2.4), (1.6, 5))]
    skirt += [geo.xy(outline_early(w, ln), lambda x, y: joint(y) - 0.35)]
    dome = [geo.xy(outline_early(w - 0.2, ln - 0.2), lambda x, y: joint(y) + 0.35)]
    for i in range(1, 11):
        a = math.pi / 2 * i / 10.6
        c, k = math.cos(a) ** 0.5, math.sin(a) ** 0.75
        dome.append(
            geo.xy(outline_early(w * c, ln * c), lambda x, y, k=k: joint(y) + 0.35 + (crown(y) - 0.0026 * x * x - joint(y)) * k)
        )
    p.append(geo.loft("mbase", skirt, m["gran"]))
    gap = [geo.xy(outline_early(w - 1.6, ln - 1.6), lambda x, y, d=d: joint(y) + d) for d in (-1.5, 1.5)]
    p.append(geo.loft("mgap", gap, m["dark"]))
    body = geo.loft("mbody", dome, m["gran"])
    from mathutils.bvhtree import BVHTree  # the art stage runs outside Blender

    skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [q.vertices for q in body.data.polygons])
    for s in (-1, 1):  # a finger's hollow in each outer button: 7 mm in radius, 1.1 mm deep, square to the shell
        hit, normal, *_ = skin.ray_cast(geo.Vector((s * 20.5, 38, 90)), geo.Vector((0, 0, -1)))
        normal = normal if normal.z > 0 else -normal
        u = normal.cross(geo.Vector((0, 1, 0))).normalized()
        v, r = normal.cross(u), 23.0
        at = hit + normal * (r - 1.1)
        rings = [[at + (u * math.cos(a) + v * math.sin(a)) * r * math.sin(b) - normal * r * math.cos(b) for a in (math.pi * j / 14 for j in range(28))]
                 for b in (0.02, 0.08, 0.14, 0.2, 0.26, 0.32, 0.45)]  # fmt: skip
        geo.cut(body, [geo.loft("s", rings, m["gran"])], m["gran"])
    for size, x, y in (((80, 0.45, 40), 0, 22), ((0.45, 60, 40), -11, 52.3), ((0.45, 60, 40), 11, 52.3)):
        geo.cut(body, [geo.box("s", size, (x, y, joint(22) + 2), None, 0)], m["dark"])
    geo.shade(body, math.radians(40))
    p.append(body)
    p.append(geo.cylinder("mrel", 3.1, ln / 2 - 4, ln / 2 + 12, "y", m["cable"], (0, 7), 14, 0.8))
    return p


# --- IndyCam ------------------------------------------------------------------


def indycam(m, arts):
    """Barrel in a cradle; the shutter is slid aside, so the lens shows."""
    w = 165.0
    p = []

    def barrel(name, x0, x1, grow, mat, n=28):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            pts.append(
                (math.copysign(abs(c) ** 0.78, c) * (29 + grow), 40 + math.copysign(abs(s) ** 0.78, s) * (24.5 + grow))
            )
        return geo.prism(name, pts, "x", x0, x1, m[mat], 1.4, 2)

    b = barrel("cam", -w / 2 + 9, w / 2 - 9, 0, "gran")
    cav = geo.box("s", (43, 32, 64), (-1, -29, 9), None, 7, 3)
    geo.cut(b, [cav], m["gran"])
    # moulding joints along the barrel, as on "IndyCam (1993).jpg"
    joints = [geo.box("s", (w, 4, 0.7), (0, -28.5, 55), None, 0), geo.box("s", (46, 4, 0.7), (50, -27.5, 23), None, 0)]
    geo.cut(b, joints, m["dark"])
    geo.shade(b, math.radians(40))
    p.append(b)
    sh = barrel("shutter", 19.5, 73.5, 1.3, "gran")
    p.append(sh)
    p.append(geo.cylinder("lens", 8.8, -25, -5, "y", m["black"], (-1, 41), 28, 0.8))
    p.append(geo.cylinder("lring", 6.9, -25.4, -20, "y", m["plate"], (-1, 41), 24))
    p.append(geo.cylinder("lglass", 6.3, -25.6, -20, "y", m["screen"], (-1, 41), 24))
    base = [(-w / 2, 28), (-w / 2, -22), (-w / 4, -33), (0, -37), (w / 4, -33), (w / 2, -22), (w / 2, 28)]
    p.append(geo.prism("cbase", base, "z", 0, 7, m["gran"], 1.6, 2))
    for s in (-1, 1):
        x = s * (w / 2 - 3.4)
        arm = [(-22, 2), (28, 2), (22, 50), (14, 57), (-4, 57), (-12, 50)]
        p.append(geo.prism("arm", arm, "x", x - 3.2, x + 3.2, m["gran"], 1.6, 2))
    p.append(geo.cylinder("mic", 4.2, w / 2, w / 2 + 11, "x", m["ivory"], (-2, 12), 18, 0.6))
    p.append(geo.cylinder("micf", 3.3, w / 2 + 10, w / 2 + 11.15, "x", m["black"], (-2, 12), 16))
    for x in (-30, 30):
        p.append(geo.box("fin", (2.4, 34, 12), (x, -4, 6), m["gran"], 0.6, 1))

    def on(name, h, a0):
        """Print on the shutter: wrapped round the barrel about angle a0."""
        rect, asp = arts[name]

        def at(u, v):
            a = math.radians(a0) - v * h / 28
            c, q = math.cos(a), math.sin(a)
            y = math.copysign(abs(c) ** 0.78, c) * 30.55
            return (46 + u * h * asp, y, 40 + math.copysign(abs(q) ** 0.78, q) * 26.05)

        p.append(geo.wrap_decal("d_" + name, at, m["decal"], rect, 1, 8))

    on("cube", 11, 133)
    on("sgk", 41 / arts["sgk"][1], 158)
    return p
