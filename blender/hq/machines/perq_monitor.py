"""PERQ portrait monitor on its foot. Sources: perq.sources.md.

Own frame: x from the middle, y from the lower front edge of the housing (0) to the rear, z from the desk.
The hood and the tube are built upright round their own middle and then lean back together.
"""

import math

import geo
from parts import wide

W = 330.0
SIDE = [(0, 102, 7), (462, 102, 18), (462, 417, 20), (248, 417, 16), (207, 478, 18), (99, 478, 15)]  # y, z, corner radius
FIELD = 160.0  # half width at the lower, set-back field of the sides
MID = 137.0  # half width of the middle part between the two side mouldings
# --- hood and picture tube, all in one place ----------------------------------------
HOOD = (278.0, 350.0, 8.0)
LEAN = math.degrees(math.atan2(51.0, 346.0))
HOOD_AT = (0.0, -19.5, 291.0)  # middle of the hood's front
OPEN = (227.0, 292.0, 6.0)  # visible glass; its middle lies OPEN_Z above the hood's, that of the picture GLASS_Z
OPEN_Z, GLASS_Z = 1.5, 6.0
GLASS = (240.0, 304.0)
RASTER = (210.0, 275.0)
RADIUS, APEX = 580.0, 45.0
# ------------------------------------------------------------------------------------
FOOT_W, FOOT_Y0, FOOT_Y1 = 136.0, -8.0, 335.0
HOLLOW = (258.0, 175.0, 324.0)  # room behind the hood, leaning with it; smaller than the hood, so that no gap shows round it
CORD = (-74.0, 318.0, 48.0)  # the display cable's plug on the rear wall of the foot


def rounded(pts, seg=5):
    """Polygon of (a, b, radius) with every corner rounded."""
    out = []
    n = len(pts)
    for i, (x, y, r) in enumerate(pts):
        p = geo.Vector((x, y))
        a, b = geo.Vector(pts[i - 1][:2]) - p, geo.Vector(pts[(i + 1) % n][:2]) - p
        a, b = a.normalized(), b.normalized()
        half = math.acos(max(-1, min(1, a.dot(b)))) / 2
        t = r / math.tan(half)
        c = p + (a + b).normalized() * (r / math.sin(half))
        u, v = p + a * t - c, p + b * t - c
        turn = math.atan2(u.x * v.y - u.y * v.x, u.dot(v))
        for k in range(seg + 1):
            q = turn * k / seg
            out.append((c.x + u.x * math.cos(q) - u.y * math.sin(q), c.y + u.x * math.sin(q) + u.y * math.cos(q)))
    return out


def inset(pts, d):
    """Move the sides of a (y, z, r) polygon inwards by d."""
    out = []
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i, (x, y, r) in enumerate(pts):
        p = geo.Vector((x, y))
        u, v = (p - geo.Vector(pts[i - 1][:2])).normalized(), (geo.Vector(pts[(i + 1) % n][:2]) - p).normalized()
        a, b = geo.Vector((-u.y, u.x)) * s, geo.Vector((-v.y, v.x)) * s
        m = a + b
        q = p + m * (d / (1 + a.dot(b)))
        out.append((q.x, q.y, r))
    return out


def side(m, arts, s):
    c = m["cream"]
    base = geo.prism("mside", rounded(SIDE), "x", s * (MID + 0.4), s * FIELD, c, 1.0, 1)
    band = [(0, 102, 7), (86, 102, 1), (201, 322, 9), (462, 322, 20), *SIDE[2:]]
    raised = geo.prism("mband", rounded(band), "x", s * (FIELD - 0.6), s * W / 2, c, 2.6, 2)
    out = [base, raised]
    # brown prints: the word stands at the front end of its stripes on both sides, so on the left side it reads the other way round
    x = s * (W / 2 + 0.1)
    right = (0, s, 0)
    if s > 0:
        a, b = 212.0, 438.0
        word_y, mark_y = a + 21.7, 281.0
    else:
        a, b = 212.0, 438.0
        word_y, mark_y = b - 21.7, 281.0
    if s < 0:  # seen from the left the machine's front is at the left: text runs from the front to the rear there too
        right, word_y = (0, -1, 0), a + 21.7
    out += prints(m, arts, x, right, a, b, word_y, mark_y, s)
    return out


def prints(m, arts, x, right, a, b, word_y, mark_y, s):
    out = [wide(m, arts, "word_b", 43.4, (x, word_y, 356.4), right)]
    for z, t in ((347.6, 1.4), (344.9, 1.8), (342.0, 2.3), (337.2, 4.0)):
        out.append(geo.decal("d_bar", b - a, t, (x, (a + b) / 2, z), right, (0, 0, 1), m["decal"], arts["bar_b"][0]))
    out.append(wide(m, arts, "rivers_b", 64.0, (s * (FIELD + 0.1), mark_y, 130.0), right))
    return out


def hollow():
    return lean(geo.box("s", HOLLOW, (0, HOLLOW[1] / 2 - 10, -159), None, 0))


def middle(m):
    c = m["cream"]
    prof = inset(SIDE, 3.0)
    ob = geo.prism("mmiddle", rounded(prof), "x", -MID, MID, c)
    geo.cut(ob, [hollow()], m["pit"])
    # two groups of vertical slots in the slope behind the head; only the right-hand one shows clearly in a picture
    slots = []
    for s in (-1, 1):
        for i in range(8):
            x = s * (44 + 10.5 * i)
            slots.append(geo.prism("s", [(216, 453.2), (225, 459.2), (245, 429.2), (236, 423.2)], "x", x - 2.1, x + 2.1, None))
    geo.cut(ob, slots, c)
    # the open bottom shows black behind the foot's column
    geo.cut(ob, [geo.box("s", (2 * MID - 10, 300, 14), (0, 296, 98), None, 0)], m["pit"])
    return [ob]


def ring(w, h, r, y, n=6, seg=3, cz=0.0):
    return [geo.Vector((x, y(x, z) if callable(y) else y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def at_glass(d):
    """Depth of the glass at a point of the hood's front, plus d."""
    return lambda x, z: geo.tube_y(x, z - GLASS_Z, 0, APEX, RADIUS) + d


def hood(m):
    w, h, r = HOOD
    b = m["brown"]

    w0, h0 = w - 13, h - 13
    loops = [ring(w - 3, h - 3, r, 118), ring(w, h, r, 3.0), ring(w - 1.2, h - 1.2, r, 0.9), ring(w - 4, h - 4, r - 1, 0.0), ring(w - 10, h - 10, 3, 0.0), ring(w0, h0, 2, 1.4)]
    # four plain slopes that meet in mitre lines and end on the glass
    for t in (0.5, 1.0):
        def at(x, z, t=t):
            return 1.4 + (at_glass(-1.2)(x, z) - 1.4) * t

        loops.append(ring(w0 + (OPEN[0] - w0) * t, h0 + (OPEN[1] - h0) * t, 2 + (OPEN[2] - 2) * t, at, cz=OPEN_Z * t))
    loops.append(ring(*OPEN, at_glass(2.0), cz=OPEN_Z))
    ob = geo.loft("mhood", loops, b, False, False)
    # thin black gasket on the glass
    mask = geo.loft("mmask", [ring(OPEN[0] + 1, OPEN[1] + 1, OPEN[2], at_glass(-1.3), cz=OPEN_Z), ring(OPEN[0] - 5, OPEN[1] - 5, 9, at_glass(-0.4), cz=OPEN_Z)], m["black"], False, False)
    return [ob, mask]


def tube(m):
    return geo.crt_face(*GLASS, RADIUS, APEX, GLASS_Z, RASTER, m["screen"], m["tube"], 14, 1.0, 2.0)


def lean(ob):
    return geo.move(ob, HOOD_AT, (-LEAN, 0, 0))


def foot(m, arts):
    b = m["brown"]
    y0, y1 = FOOT_Y0, FOOT_Y1
    low = [(y0 + 5, 6, 3), (y0, 14, 5), (y0 + 9, 30, 5), (116, 37, 1)]
    line = [(y1, 6, 3), *low, (143, 110, 1), (y1, 110, 1)]
    out = []
    for s in (-1, 1):  # no bevel at the inner edge: front plate and cheeks are one surface
        loops = [geo.yz(rounded(inset(line, d), 3), s * x) for x, d in ((121, 0), (FOOT_W - 1, 0), (FOOT_W, 1.0))]
        out.append(geo.loft("mcheek", loops, b))
    plate = rounded([(y1 - 16, 6, 1), *low[:3], (150, 39, 1), (y1 - 16, 39, 1)], 3)
    out.append(geo.prism("mplate", plate, "x", -121, 121, b))
    out.append(geo.box("mcolumn", (243, y1 - 16 - 178, 70), (0, (178 + y1 - 16) / 2, 38), b, 0))
    for x in (-112, 112):
        for y in (y0 + 32, y1 - 34):
            out.append(geo.cylinder("mfootpad", 9, 0.2, 7, "z", m["black"], (x, y), 14, 1))
    # plate with two knurled nuts, low on the rear wall
    y = y1 - 16
    out.append(geo.prism("nutplate", geo.rrect(51, 21, 9, 4, 92, 46), "y", y, y + 1.8, m["fan"], 0.4, 1))
    for x in (77.5, 106.5):  # round heads, their dark sides finely knurled
        n = 48
        def rim(q, d, rib, x=x):
            return [geo.Vector((x + (q - rib * (i % 2)) * math.cos(2 * math.pi * i / n), y + d, 46 + (q - rib * (i % 2)) * math.sin(2 * math.pi * i / n))) for i in range(n)]

        out.append(geo.loft("nutside", [rim(6.5, 1.6, 0.35), rim(6.5, 10.8, 0.35)], m["iron"], False, False))
        out.append(geo.loft("nut", [rim(6.6, 10.6, 0), rim(6.6, 11.2, 0), rim(5.7, 12, 0)], m["steel"], False, True))
    return out


def cable_plug(m):
    """Upright 15-way size hood on the rear wall of the foot, seen from the side in the video. Returns parts and cord start."""
    x, y, z = CORD
    out = [geo.box("fplate", (13, 2.6, 40), (x, y + 1.0, z - 20), m["zinc"], 0.4, 1)]
    out.append(geo.prism("hood", [(y + 2, z - 19), (y + 2, z + 19), (y + 14, z + 19), (y + 30, z + 9), (y + 30, z - 9), (y + 14, z - 19)], "x", x - 7.6, x + 7.6, m["hood"], 1.2, 2))
    for s in (-1, 1):
        out.append(geo.box("hoodclip", (16.2, 5.0, 1.4), (x, y + 10, z + s * 16.4 - 0.7), m["steel"], 0.3, 1))
    out.append(geo.box("cordclamp", (12, 4.6, 12), (x, y + 32, z - 6), m["steel"], 0.7, 1))
    return out, (x, y + 31, z)


def monitor(m, arts):
    glass, edge = tube(m)
    parts = [*hood(m), geo.box("fill_tube", (210, 30, 280), (0, 128, -140), m["pit"], 0), edge]
    for ob in (*parts, glass):
        lean(ob)
    return [*parts, *middle(m), *side(m, arts, -1), *side(m, arts, 1), *foot(m, arts)], glass


def far(mat):
    prof = [(y, z) for y, z, _ in SIDE]
    w = W / 2 - 0.3  # just inside the prints of the sides, which take their ground colour from what lies behind them
    shell = geo.prism("f", prof, "x", -w, w, mat, 4, 1)
    out = [geo.cut(shell, [hollow()], mat) or shell]
    w, h, _ = HOOD
    out.append(lean(geo.loft("f", [ring(w, h, 3, 104, 1, 1), ring(w, h, 3, 0, 1, 1), ring(w - 12, h - 12, 2, 0.6, 1, 1)], mat, False, False)))
    slopes = geo.loft("f", [ring(w - 12, h - 12, 2, 0.6, 4, 1), ring(*OPEN, at_glass(-0.8), 4, 1, OPEN_Z)], mat, False, False)
    if sum(p.normal.y * p.area for p in slopes.data.polygons) > 0:  # they must look out of the hood, or the bake sees their backs
        slopes.data.flip_normals()
    out.append(lean(slopes))
    foot_ = [(FOOT_Y1, 5), (FOOT_Y0, 5), (FOOT_Y0, 24), (116, 37), (143, 104), (FOOT_Y1, 104)]
    out.append(geo.prism("f", foot_, "x", -FOOT_W, FOOT_W, mat))
    return out


def unlean(p):
    """A point of the monitor's frame in the frame of the leaning hood."""
    a = math.radians(LEAN)
    y, z = p[1] - HOOD_AT[1], p[2] - HOOD_AT[2]
    return p[0], y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
