"""Cabinet of the Honeywell VIP7801 display unit: front frame, hood, black fascia, picture tube, bottom pan.

Machine frame: x to the viewer's right, y from the front lip (0) to the rear (446), z up from the lower edge of the
pale cabinet (the black pan and its feet add FOOT below it), millimetres.
Fascia frame: s up the leaning front from the lip's lower edge, y = depth behind it; `lean` lays it on.
Sizes come from five photos solved together: see vip7801.sources.md.
"""

import math

import geo
import pipeline as pl
from parts import wide

FOOT = 25.0
LIP = 88.0  # height of the lip's lower edge
SLOPE = 62.2 / 231.1
LEAN = math.degrees(math.atan(SLOPE))
SA, CA = math.sin(math.atan(SLOPE)), math.cos(math.atan(SLOPE))
SEAM = 77.0  # depth of the seam behind the front, parallel to it
WALL = 3.0
END = (446.4, 432.0)  # y of the rear edge at the bottom and at the top

BORDER, SUNK = 13.7, 3.5  # pale frame round the black panel, and how far the panel lies back
MOUTH = (-181.0, 91.0, 20.0, 220.0, 9.0)  # left, right, bottom, top, corner radius
GLASS = (243.0, 171.0, 10.0)  # what shows of the glass
TUBE = (-45.0, 118.0)
RADIUS, APEX = 500.0, 9.5  # curve of a 12 in tube; its middle behind the front plane
RASTER = (200.0, 150.0)
LINE = 107.0  # x of the pale line right of the screen


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#ddd8ca", 0.6, normal=0.6, **g),
        "black": pl.material("black", "#17181b", 0.5, normal=0.2, **g),
        "panel": pl.material("panel", "#101114", 0.88),
        "rear": pl.material("rear", "#3a3c3d", 0.56, normal=0.5, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/vip7801_keys.png"),
        "greenoff": pl.material("greenoff", "#23523f", 0.3),  # lenses of dark lamps
        "redoff": pl.material("redoff", "#5c2024", 0.3),
        "void": pl.material("void", "#030303", 1.0),
        "cord": pl.material("cord", "#1c1c1d", 0.5),
        "steel": pl.material("steel", "#c2beb4", 0.36, 0.9),
        "red": pl.material("red", "#b3121f", 0.32),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/vip7801_decals.png", blend=True),
        "screen": pl.material("screen", "#343c36", 0.12),
        "tube": pl.material("tube", "#343c36", 0.12),
    }


# --- small geometry ------------------------------------------------------------------------------


def ease(table, x):
    """Smooth curve through the points of a table: cubic pieces with averaged slopes; straight on past the ends."""
    n = len(table)
    k = [(q - p) / (b - a) for (a, p), (b, q) in zip(table, table[1:], strict=False)]
    if x <= table[0][0]:
        return table[0][1] + k[0] * (x - table[0][0])
    if x >= table[-1][0]:
        return table[-1][1] + k[-1] * (x - table[-1][0])
    i = next(j for j in range(n - 1) if x <= table[j + 1][0])

    def slope(j):
        return k[0] if j == 0 else k[-1] if j == n - 1 else (k[j - 1] + k[j]) / 2

    (a, p), (b, q) = table[i], table[i + 1]
    h, t = b - a, (x - a) / (b - a)
    return (
        (2 * t**3 - 3 * t * t + 1) * p
        + (t**3 - 2 * t * t + t) * h * slope(i)
        + (3 * t * t - 2 * t**3) * q
        + (t**3 - t * t) * h * slope(i + 1)
    )


def _unit(a, b):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def inset(pts, d):
    """The outline moved in by d (mitred)."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = d if area > 0 else -d
    out = []
    for i, p in enumerate(pts):
        a, b = _unit(pts[i - 1], p), _unit(p, pts[(i + 1) % len(pts)])
        mx, my = -a[1] - b[1], a[0] + b[0]
        n = math.hypot(mx, my) or 1.0
        mx, my = mx / n, my / n
        k = s / max(mx * -a[1] + my * a[0], 0.3)
        out.append((p[0] + mx * k, p[1] + my * k))
    return out


def arc_corner(p, c, q, r, n):
    """Points of an arc of radius r between the lines p-c and c-q."""
    a, b = _unit(c, p), _unit(c, q)
    ang = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
    d, m = r / math.tan(ang / 2), r / math.sin(ang / 2)
    h = math.hypot(a[0] + b[0], a[1] + b[1])
    mx, my = c[0] + (a[0] + b[0]) / h * m, c[1] + (a[1] + b[1]) / h * m
    t0 = math.atan2(c[1] + a[1] * d - my, c[0] + a[0] * d - mx)
    t = (math.atan2(c[1] + b[1] * d - my, c[0] + b[0] * d - mx) - t0 + math.pi) % (2 * math.pi) - math.pi
    return [(mx + r * math.cos(t0 + t * i / n), my + r * math.sin(t0 + t * i / n)) for i in range(n + 1)]


def lean(ob):
    return geo.move(ob, (0, 0, LIP), (-LEAN, 0, 0))


# --- the body: one surface, cut into front frame, skirt and hood --------------------------------------

ROOF = [(62.2, 319.1), (138, 303.8), (207, 286), (285, 265.5), (347, 248.4), (402, 233), (432, 224)]
PLAN = [(0, 226.4), (55, 229.6), (134, 228.4), (237, 226), (337, 222), (403, 216.6), (446, 212.6)]
FLANK = 0.052  # the flanks lean in this much per mm of height


def roof(y):
    return ease(ROOF, y)


def half(y, z):
    return ease(PLAN, y) - FLANK * z


def on_front(s, d):
    """(y, z) at s up the front and d behind it."""
    return SA * s + CA * d, LIP + CA * s - SA * d


def top_s(d):
    lo, hi = 100.0, 300.0
    for _ in range(40):
        mid = (lo + hi) / 2
        y, z = on_front(mid, d)
        lo, hi = (mid, hi) if z < roof(y) else (lo, mid)
    return lo


def frame_loop(d, e, rt, rb, n=6):
    """Outline of the front frame in the plane d behind the front, moved in by e, with corner radii at the top and the bottom."""
    top = top_s(d) - e

    def w(s):
        return half(*on_front(s, d)) - e

    c = [(w(e), e), (w(top), top)]
    right = arc_corner((0, e), c[0], c[1], rb, 5) + [
        (w(s), s) for s in (e + rb + (top - rt - e - rb) * i / n for i in range(1, n))
    ]
    right += arc_corner(c[0], c[1], (0, top), rt, 5)
    pts = right + [(-x, s) for x, s in reversed(right)]
    return [geo.Vector((x, *on_front(s, d))) for x, s in pts]


def front_frame(m):
    """The pale frame: rounded rim, a step down to the ledge, the black panel's seat; hollow behind."""
    k = [(SEAM, 0, 15, 0.6), (56, 0, 14, 0.6), (40, 0, 13, 1.0), (22, 0, 11.5, 4), (8, 0, 10, 8), (2.4, 0, 9.5, 9), (1.1, 0.35, 9.2, 8.7), (0.3, 1.1, 8.4, 8), (0, 2.2, 7.4, 7),
         (0, 5.2, 1.4, 1.4), (0.3, 5.8, 0.9, 0.9), (0.9, 6.0, 0.8, 0.8), (SUNK, 6.3, 0.7, 0.7), (SUNK, BORDER, 0.5, 0.5), (SUNK + 3, BORDER, 0.5, 0.5),
         (SUNK + 3, WALL, 8, 6), (40, WALL, 10, 2), (SEAM, WALL, 12, 0.5)]  # fmt: skip
    return geo.loft("frame", [frame_loop(*q) for q in k], m["case"], closed=True)


def skirt(m):
    """The set-back foot under the lip, open to the rear and below."""

    def ring(u, e=0.0):
        def level(y):
            return u * (LIP - SLOPE * y)

        def seam(z):
            return (SEAM - (LIP - z) * SA) / CA

        out = []
        for inner in (0, 1):
            y0 = 45.4 - 5.6 * u + (WALL if inner else e)
            y1 = seam(level(70.0))
            r = 1.2 if inner else 3.5
            x0, x1 = (half(y, level(y)) - (WALL if inner else e) for y in (y0 + r, y1))
            side = [(x1, y1)] + [
                (x0 - r + r * math.cos(math.radians(a)), y0 + r - r * math.sin(math.radians(a)))
                for a in (0, 22, 45, 67, 90)
            ]
            side += [(-x, y) for x, y in reversed(side)]
            side = [geo.Vector((x, y, level(y) if u else 0.0)) for x, y in side]
            out += side[::-1] if inner else side
        return out

    return geo.loft("skirt", [ring(u, e) for u, e in ((0, 0.8), (0.012, 0), (0.33, 0), (0.66, 0), (1.0, 0))], m["case"])


def arch(t, e=0.0, r=15.0, n=7, foot=0.0):
    """Section of the hood, t = 0 at the seam and 1 at the rear, moved in by e: from the right foot over the top to the left."""
    y0, y1 = (SEAM - LIP * SA) / CA, on_front(top_s(SEAM), SEAM)[0]
    yb, yt = y0 + (END[0] - y0) * t, y1 + (END[1] - y1) * t
    zt = roof(yt) - e

    def at(z):
        return yb + (yt - yb) * z / zt

    def w(z):
        return half(at(z), z) - e

    right = [(w(z), z) for z in (foot + (zt - r - foot) * i / n for i in range(n))]
    right += arc_corner((w(zt - 40), zt - 40), (w(zt), zt), (0, zt), r, 6)
    return [geo.Vector((x, at(z), z)) for x, z in right + [(-x, z) for x, z in reversed(right)]]


SLOTS = 21


def hood(m):
    """Roof and flanks behind the seam in one moulding, open at the rear and below, with the air slots along its front edge."""

    def ring(t, e=0.0, y=0.0):
        o, i = arch(t, e), arch(t, WALL - e * 0.5, 12.0)
        return [p + geo.Vector((0, y, 0)) for p in [*o, *reversed(i)]]

    k = [ring(0, 0.7, 1.2), ring(0, 0, 1.9)]
    k += [ring(q) for q in (0.06, 0.15, 0.25, 0.36, 0.48, 0.6, 0.72, 0.83, 0.92, 0.985)]
    k += [ring(1, 0.25, -1.2), ring(1, 1.0, 0)]
    ob = geo.loft("hood", k, m["case"])
    cuts = []
    for i in range(SLOTS):
        x = 101 - i * 10.2
        cuts.append(geo.prism("s", geo.rrect(3.4, 27, 1.2, 2, x, 138 + 10 + 13.5), "z", 270, 320, None))
    for c in cuts:
        geo.cut(ob, [c], m["case"])
    return ob


# --- black panel and picture tube --------------------------------------------------------------------


def fascia(m):
    pts = [(v.x, (v.z - LIP + SA * SUNK) / CA) for v in frame_loop(SUNK, BORDER - 0.05, 0.5, 0.5, 2)]
    plate = geo.prism("fascia", pts, "y", SUNK, SUNK + 2.5, m["panel"])
    x0, x1, z0, z1, rr = MOUTH
    geo.cut(
        plate,
        [geo.prism("s", geo.rrect(x1 - x0, z1 - z0, rr, 6, (x0 + x1) / 2, (z0 + z1) / 2), "y", -9, 20, None)],
        m["panel"],
    )
    top = top_s(SUNK) - BORDER - 0.3
    line = geo.box("divider", (1.5, 0.5, top - BORDER - 0.3), (LINE, SUNK, BORDER + 0.3), m["case"], 0)
    return [lean(plate), lean(line)]


def bowed(w, h, r, k, n=6, seg=5):
    """(x, z) of a rounded opening whose sides bow outward by k mm, like the edge of a tube."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        bx = x + math.copysign(k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = z + math.copysign(k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append((bx, bz))
    return out


def bezel(m):
    """Funnel from the mouth down to the glass; its lip follows the curve of the tube."""
    x0, x1, z0, z1, rr = MOUTH
    w, h, r = GLASS
    cx, cz = TUBE
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    y = SUNK

    def mouth(d, yy):
        return [geo.Vector((mx + a, yy, mz + b)) for a, b in bowed(x1 - x0 - 2 * d, z1 - z0 - 2 * d, max(rr - d, 1), 0)]

    def lip(d, dy, bow=2.0):
        return [
            geo.Vector((cx + a, geo.tube_y(a, b, 0, APEX, RADIUS) + dy, cz + b))
            for a, b in bowed(w + 2 * d, h + 2 * d, r + d, bow)
        ]

    loops = [mouth(-1.6, y + 1.4), mouth(-1.6, y - 0.5), mouth(-0.9, y - 1.0), mouth(0.1, y - 0.9), mouth(1.3, y),
             mouth(2.0, y + 1.6), lip(1.6, -4.5), lip(0.4, -2.0), lip(0, 0.4), lip(2.5, 1.2), lip(3.8, -3.0)]  # fmt: skip
    return lean(geo.loft("bezel", loops, m["black"], closed=True))


def tube(m):
    w, h, _ = GLASS
    parts = geo.crt_face(w + 5, h + 5, RADIUS, APEX, TUBE[1], RASTER, m["screen"], m["tube"])
    for g in parts:
        geo.move(g, (TUBE[0], 0, 0))
        lean(g)
    return parts


def badge(m, arts):
    # the letters stand on s = 27; the picture reaches 3.4 mm further up than down from its middle
    return lean(wide(m, arts, "name", 71.6, (156.5, SUNK - 0.07, 30.4)))


# --- pan -------------------------------------------------------------------------------------------------


def pan(m, arts):
    """Black bottom pan, narrower than the case, with its air inlet and four feet."""
    c = m["rear"]
    q = [(-223, 49), (223, 49), (208, 440), (-208, 440)]
    out = [geo.prism("floor", q, "z", 0.6, 2.4, c)]
    low = [
        geo.xy(geo.rrect(414 - 2 * e, 377 - 2 * e, 6, 3, 0, 248.5), z)
        for e, z in ((0, 1.0), (1, -16), (2.2, -18.5), (4, -19.5))
    ]
    out.append(geo.loft("pan", low, c))
    for x in (-180, 180):
        for y in (85, 412):
            out.append(geo.cylinder("foot", 11, -FOOT, -19, "z", m["cord"], (x, y), 20, 0.8))
    out.append(wide(m, arts, "vent", 240, (0, 250, -19.6), (1, 0, 0), (0, -1, 0)))
    return out


def fills(m):
    """Black stand-in for the insides, close behind the slots; and one behind the seam."""
    v = m["void"]
    core = [
        arch(t, e, 12.0, 4, 4.0)
        for t, e in ((0.015, 14), (0.05, 9), (0.16, 9), (0.3, 9), (0.55, 9), (0.8, 9), (0.95, 9))
    ]
    out = [geo.loft("fill_core", core, v)]
    a, b = arch(-0.02, WALL + 0.3, 12.0), arch(0.03, WALL + 0.3, 12.0)
    c, d = arch(0.03, WALL + 1.5, 12.0), arch(-0.02, WALL + 1.5, 12.0)
    out.append(geo.loft("fill_seam", [[p[i] for p in (a, b, c, d)] for i in range(len(a))], v))
    return out
