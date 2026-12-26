"""Bezel of the Sun Fire V120: one moulding with two eye-shaped openings, a frame for the slim drive, a perforated screen behind the
openings and a grip at each end. Its outlines were measured on Sun's front picture (kasikirja-zoom-front.jpg) through a camera solved
on the corners of the lid and the bezel. Frame of the server: v120_layout.py.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines.deskproen_kit import curve
from machines.dim8100_live import tag
from machines.v120_layout import F, H, RUN

T = 2.2  # wall
CREST = curve([(0, 35.0), (27, 35.4), (75, 38.3), (124, 41.0), (170, 42.5), (205, 43.2), (219, 43.3)])  # line between face and top
LEFT = [(-203.1, 34.4), (-170.8, 34.2), (-135.2, 32.9), (-99.6, 30.4), (-64.0, 27.0), (-45.0, 23.4), (-31.3, 19.3), (-40.3, 16.1), (-52.3, 13.6), (-64.7, 12.3), (-64.7, 22.6),
        (-65.1, 23.6), (-66.4, 24.1), (-203.1, 24.1)]  # fmt: skip
LEFT_IN = [(-203.1, 34.4), (-170.8, 34.2), (-135.2, 32.9), (-99.6, 30.4), (-70.0, 27.6), (-54.0, 25.0), (-43.5, 22.0), (-48.0, 19.2), (-55.0, 17.2), (-64.7, 15.6), (-64.7, 22.6),
           (-65.1, 23.6), (-66.4, 24.1), (-203.1, 24.1)]  # fmt: skip
RIGHT = [(35.3, 19.9), (44.2, 16.9), (65.5, 13.9), (97.5, 10.7), (140.1, 8.5), (182.7, 7.7), (203.6, 7.7), (203.6, 34.6), (171.1, 33.8), (139.4, 32.7), (107.7, 30.8), (75.9, 28.0), (52.0, 25.2)]
RIGHT_IN = [(49.0, 21.6), (56.0, 18.4), (74.0, 15.4), (102.0, 12.2), (140.1, 9.9), (182.7, 9.0), (203.6, 9.0), (203.6, 34.6), (171.1, 33.8), (139.4, 32.7), (107.7, 30.8), (78.0, 28.0), (60.0, 25.6)]
BAY = (-202.6, -66.0, 3.2, 23.2)  # mouth of the drive's frame, at the face
DRIVE = (-198.9, -68.9, 4.7, 18.9)  # and further in
SCREEN = 15.5  # depth of the perforated screen
LAMPS = (("power", -204.5, "lensfront"), ("fault", -193.2, "lensamber"))
LOGO = (1.95, 20.9, 41.6)  # x, z, width


def section(x, d=0.0):
    """Loop (y, z) across the bezel at x, `d` mm inside its outer faces; open side at the rear."""
    a = abs(x)
    front = max(0.0, (a - 214.6)) ** 1.0 * 4.6 if a > 214.6 else 0.0  # the ends lean back
    zc = CREST(a) - d
    top = H - d
    arc = []
    for i in range(7):  # from the crest up to the rear edge, convex
        t = math.pi / 2 * i / 6
        arc.append((front + d + (F - 0.8 - front - d) * (1 - math.cos(t)), zc + (top - zc) * math.sin(t)))
    z0 = 0.25 + d
    rear = F - 0.2 if d == 0 else F + 6
    return [(front + d + 0.8, z0), (front + d, z0 + 0.8), (front + d, zc - 0.5), *arc, (rear, top), (rear, z0)]


def stations():
    xs = [0, 14, 27, 45, 62, 80, 100, 124, 148, 172, 196, 210, 214.6]
    return [-x for x in reversed(xs[1:])] + xs


def solid(name, d, mat):
    half = RUN - d
    xs = [x for x in stations() if abs(x) < half]
    xs = [-half, *([] if d else [-216.6]), *xs, *([] if d else [216.6]), half]
    return geo.loft(name, [geo.yz(section(x, d), x) for x in xs], mat)


def offset(pts, d):
    """Closed outline moved outwards by d."""
    n = len(pts)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = 1 if area > 0 else -1
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        n1 = geo.Vector((p[1] - a[1], a[0] - p[0])).normalized() * s
        n2 = geo.Vector((b[1] - p[1], p[0] - b[0])).normalized() * s
        k = (n1 + n2) / max(0.5, 1 + n1.dot(n2))
        out.append((p[0] + k.x * d, p[1] + k.y * d))
    return out


def tunnel(m, name, near, far, y0, y1, wall=1.0):
    """Wall that runs from an opening in the face back to the screen."""
    loops = [geo.xz(near, y0), geo.xz(far, y1), geo.xz(offset(far, wall), y1), geo.xz(offset(near, wall), y0 + 1.6)]
    ob = geo.loft(name, loops, m["bezel"], closed=True)
    geo.shade(ob, math.radians(32))
    return ob


def inside(pts, x, z):
    hit = False
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1], strict=True):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az):
            hit = not hit
    return hit


def screen(m, name, outline, plain, pitch=3.85, r=1.42):
    """Perforated sheet behind an eye; no holes over the `plain` fields."""
    out, row = [], pitch * 0.866
    shape = offset(outline, 0.6)
    x0, x1 = min(p[0] for p in shape), max(p[0] for p in shape)
    small = offset(outline, -r - 0.1)
    for j in range(14):
        for i in range(int((x1 - x0) / pitch) + 1):
            x, z = x0 + (i + (j % 2) / 2) * pitch, 6.6 + j * row
            if inside(small, x, z) and not any(a - r < x < b + r and c - r < z < d + r for a, b, c, d in plain):
                out.append(kit.disc(x, z, r, 7, 0.3))
    ob = kit.sheet(name, shape, out, SCREEN, SCREEN + 1.4, m["black"], back=True)
    dark = geo.face("fill_behind", geo.xz(shape, SCREEN + 4.4), (0, -1, 0), m["dark"])
    return [ob, dark]


def grip(m, s):
    """Rounded lug at the end of the bezel, where a hand takes hold."""
    plan = [(203.6, 3.0), (203.8, 0.2), (205.2, -1.3), (208.0, -2.4), (211.0, -2.6), (214.2, -1.6), (216.6, 0.8), (217.9, 4.2), (218.3, 9.0), (217.0, 12.0), (203.6, 12.0)]

    def ring(z, d):
        c = (211.0, 6.0)
        return [geo.Vector((s * (c[0] + (x - c[0]) * (1 - d * 0.9)), c[1] + (y - c[1]) * (1 - d), z)) for x, y in plan]

    loops = [ring(z, d) for z, d in ((6.2, 0.34), (6.9, 0.12), (8.8, 0.0), (31.6, 0.0), (33.6, 0.1), (34.6, 0.34))]
    ob = geo.loft("grip", loops, m["bezel"])
    geo.shade(ob, math.radians(40))
    return [ob, kit.block("gripslit", s * 217.4, s * 218.45, 6.6, 7.6, 11, 30, m["dark"])]


def lamps(m, arts):
    """The two lenses wrap the upper front edge; symbols to the right of each."""
    out = []
    for name, x, sw in LAMPS:
        z = CREST(abs(x))
        prof = [(0.35, 37.0), (0.35, z - 0.7), (4.8, H - 0.45), (4.8, H - 2.4), (2.3, z - 2.4), (2.3, 37.0)]
        out += tag(f"lamp_{name}", kit.paint(geo.prism("lamp", prof, "x", x - 1.65, x + 1.65, m["print"]), m, arts, sw))
    for n, x in (("s_power", -200.4), ("s_wrench", -188.4)):
        out.append(kit.ink(m, arts, n, 4.4, (x, -0.07, 38.5)))
    return out


def bezel(m, arts):
    """The bezel without the drive."""
    k = m["bezel"]
    body = solid("bezel", 0.0, k)
    geo.cut(body, [solid("c", T, None)], k)
    eyes = [geo.prism("c", p, "y", -4, 9, None) for p in (LEFT, RIGHT)]
    slots = [geo.prism("c", [(-1, 36.8), (-1, 47), (5.0, 47), (5.0, H - 2.6), (2.5, 40.6), (2.5, 36.8)], "x", x - 1.8, x + 1.8, None) for _, x, _ in LAMPS]
    geo.cut(body, [*eyes, geo.prism("c", kit.rect(*BAY, 1.0, 2), "y", -4, 9, None), *slots], k)
    geo.shade(body, math.radians(26))
    out = [body, tunnel(m, "eye", LEFT, LEFT_IN, 0.05, SCREEN + 0.2), tunnel(m, "eye", RIGHT, RIGHT_IN, 0.05, SCREEN + 0.2)]
    a, b, c, d = DRIVE
    mouth, throat = kit.rect(*BAY, 1.0, 2), kit.rect(a, b, c, d, 0.6, 2)
    frame = geo.loft("frame", [geo.xz(mouth, 0.05), geo.xz(throat, 3.4), geo.xz(throat, 13.0), geo.xz(offset(throat, 1.0), 13.0), geo.xz(offset(mouth, 0.6), 2.0)], k, closed=True)
    geo.shade(frame, math.radians(26))
    out.append(frame)
    out += screen(m, "screen", LEFT_IN, [(-204, -179.4, 20, 40)])
    out += screen(m, "screen", RIGHT_IN, [(156.8, 205.6, 11.4, 24.4)])
    out.append(kit.block("plate", 157.0, 203.4, SCREEN - 1.2, SCREEN + 0.4, 11.4, 24.4, m["black"], 0.3))
    for s in (-1, 1):
        out += grip(m, s)
    out += lamps(m, arts)
    x, z, w = LOGO
    out.append(kit.ink(m, arts, "face", w / arts["face"][1], (x, -0.09, z)))
    field = kit.sheet("field", kit.rect(167.6, 202.6, 34.7, 40.4, 0.4), [], -0.12, 0.6, k)
    return [*out, field, kit.ink(m, arts, "badge", 5.6, (185.1, -0.2, 37.5))]
