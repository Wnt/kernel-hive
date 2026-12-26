"""LA120 upper half: cream housing with the sunk keyboard panel, lift-off lid with its hood, clear cover, line-feed knob.

Housing frame: x to the viewer's right, y toward the rear (front lip -304.8, rear 304.8), z up from the
bottom edge of the housing, millimetres. Sizes: la120.sources.md.
"""

import math

import geo
from machines import la120_art as la

try:
    import bpy
except ImportError:
    bpy = None

W, D = 698.5, 609.6
SLOPE = 14.65  # keyboard panel, degrees
PANEL = (-283.0, 44.9)  # front edge of the panel, (y, z)
LID = (304.5, -62.0, 216.0, 9.0)  # half width, front, rear, corner radius
KNOB = (39.0, 140.0)  # axis of the knob, (y, z)


def round_off(pts, seg=4):
    """Polygon [(x, y, r)] with its corners rounded."""
    out = []
    n = len(pts)
    for i, (x, y, r) in enumerate(pts):
        if r <= 0:
            out.append((x, y))
            continue
        a, b = pts[i - 1], pts[(i + 1) % n]
        da, db = math.dist(a[:2], (x, y)), math.dist(b[:2], (x, y))
        ua, ub = ((a[0] - x) / da, (a[1] - y) / da), ((b[0] - x) / db, (b[1] - y) / db)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        t = min(r / math.tan(half), da * 0.49, db * 0.49)
        rr = t * math.tan(half)
        m = math.hypot(ua[0] + ub[0], ua[1] + ub[1])
        k = rr / math.sin(half) / m
        cx, cy = x + (ua[0] + ub[0]) * k, y + (ua[1] + ub[1]) * k
        a0 = math.atan2(y + ua[1] * t - cy, x + ua[0] * t - cx)
        a1 = math.atan2(y + ub[1] * t - cy, x + ub[0] * t - cx)
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(cx + rr * math.cos(a0 + turn * j / seg), cy + rr * math.sin(a0 + turn * j / seg)) for j in range(seg + 1)]
    return out


def crown(x):
    """The top swells toward the middle: seen in the arched edges of the lid and the keyboard recess."""
    return 7.5 * max(0.0, 1 - (x / 300) ** 2)


def top(x, y):
    """Height of the housing's upper surface behind the knee."""
    fall = 1 if y < -62 else max(0.2, 1 - 0.8 * (y + 62) / 200)
    return 94.5 + crown(x) * fall


def outline(x):
    c = crown(x)
    return round_off([(-304.8, 0, 0), (-303.3, 38, 5), (-122, 94.5 + c, 6), (-62, 94.5 + c, 0), (40, 94.5 + 0.6 * c, 0), (140, 94.5 + 0.2 * c, 0),
                      (297.5, 94.5 + 0.2 * c, 11), (304.8, 0, 0)])  # fmt: skip


def solid(name, mat):
    """The housing as one solid: the side outline carried across, crowned, its flanks leaning in and rounded over."""
    half = [0, 60, 120, 180, 235, 280, 305, 335]
    stations = [(x, 0.0) for x in half] + [(W / 2 - 14 + 14 * math.sin(math.radians(a)), 14 * (1 - math.cos(math.radians(a)))) for a in (18, 36, 54, 72, 90)]
    stations = [(-x, d) for x, d in reversed(stations[1:])] + stations
    loops = []
    for x, d in stations:
        lp = []
        for y, z in outline(x):
            zz = z - d * min(1.0, z / 38)
            lp.append(geo.Vector((x * (1 - 0.017 * z / 95), y * (1 - 0.6 * d / 305), zz)))
        loops.append(lp)
    return geo.loft(name, loops, mat)


def tilt(ob):
    """From the panel's own flat frame (x, s up the slope, h off it) into the housing."""
    return geo.move(ob, (0, *PANEL), (SLOPE, 0, 0))


def trapeze(grow=0.0, r=8.0):
    """Outline of the black panel in its own frame, grown evenly: wider at the front."""
    return round_off([(-290 - grow, -grow, r), (290 + grow, -grow, r), (283 + grow, 151 + grow, r), (-283 - grow, 151 + grow, r)], 5)


def recess(r=8.0):
    """Cutter of the keyboard recess: a sunk bed for the panel in a narrow bevel, a broad slope up to the knee behind it, and side slopes
    whose crests run straight at 296 mm and die out in the surface 12 mm before the panel."""
    a, b = trapeze(1.0, r), trapeze(3.0, r)
    n = len(a) // 4
    bed = [(x, s, 0.8 if s > 75 else -0.95) for x, s in b]
    crest = [(x, s, 3.0) for x, s in b[: 2 * n]]
    crest[0], crest[2 * n - 1] = (-296.0, -12.5, -1.25), (296.0, -12.5, -1.25)

    def back(s, h):
        w = 296.2
        return [(x, y, h) for x, y in round_off([(-w, 0, 0), (w, 0, 0), (w, s, r), (-w, s, r)], 5)[2:]]

    over = [(x, s, 60.0) for x, s, _ in crest]
    return tilt(geo.loft("s", [geo.xy(a, -3.0), bed, crest + back(169.5, 8.2), over + back(280.0, 60.0)], None))


def lid_outline(less=0.0):
    w, y0, y1, r = LID
    return geo.rrect(2 * (w - less), y1 - y0 - 2 * less, r, 4, 0, (y0 + y1) / 2)


def drop(*obs):
    for o in obs:
        bpy.data.objects.remove(o)


def housing(m):
    """(shell, lid plate): one solid sawn along the lid's gap."""
    c = m["case"]
    ob = solid("housing", c)
    geo.cut(ob, [recess()], c)
    hollow = [(-296, -10), (-296, 28), (-124, 66), (-124, 86), (290, 86), (297, -10)]
    geo.cut(ob, [geo.prism("s", hollow, "x", -335, 335, None)], c)
    ob, plate = geo.part(ob, geo.prism("s", lid_outline(), "z", 50, 140, None), c)
    ring, plate = geo.part(plate, geo.prism("s", lid_outline(1.3), "z", 40, 150, None), c)
    drop(ring)
    geo.cut(plate, [geo.box("s", (450, 113, 90), (0, 18.5, 50), None, 0)], c)  # opening under the clear cover
    ob.name, plate.name = "housing", "lid"
    return ob, plate


def hood(m):
    """What stands on the lid: two blocks beside the clear cover, the small one for the knob, and the bridge behind."""
    c = m["case"]
    parts = []

    def block(name, base, crest, z, r=4.0):
        (x0, x1, y0, y1), (u0, u1, v0, v1) = base, crest
        lo = [(x0, y0, 88), (x1, y0, 88), (x1, y1, 88), (x0, y1, 88)]
        hi = [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)]
        parts.append(geo.hull(name, lo, hi, c, r, 3))

    for s in (-1, 1):
        def side(a, b, s=s):
            return (s * a, s * b) if s > 0 else (s * b, s * a)

        block("hood_block", (*side(227, 273), 8, 184), (*side(225, 265), 15, 175), 167)
        prof = [(163, 158), (163, 167), (175, 167), (184, 88), (170, 88)]
        a, b = side(198, 225.6)
        parts.append(geo.prism("hood_ear", prof, "x", a, b, c, 1.6, 2))
    block("hood_knob", (-302, -262, 3, 186), (-298, -260, 9, 176), 150, 3.5)
    prof = [(77, 157), (77, 162), (163, 162), (171, 156), (181, 88), (177, 88), (167, 153), (161, 157)]
    parts.append(geo.prism("hood_bridge", prof, "x", -227, 227, c, 0.8, 1))
    # sunk ledge the clear cover stands on
    for a, b, y0, y1 in ((-225.5, 225.5, -38.5, -20), (-225.5, -214, -20, 20), (214, 225.5, -20, 20)):
        parts.append(geo.box("ledge", (b - a, y1 - y0, 3), ((a + b) / 2, (y0 + y1) / 2, 83.6), c, 0))
    return parts


def glaze(ob, a):
    """Alpha of the clear plastic, read from a ramp."""
    lay = (ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")).data
    for q in lay:
        q.uv = (a, 0.5)
    return ob


# clear cover: (half width, y, z) of its corners, seen from the side
FRONT_LOW, FRONT_TOP, BACK_TOP, BACK_LOW = (218, -21.5, 88.5), (227, 15, 184), (227, 75, 184), (226, 79, 167)


def cover_skin(m, name="cover", a=0.2):
    """Front, top, back lip and the two ends of the clear cover."""
    v = [geo.Vector((s * w, y, z)) for w, y, z in (FRONT_LOW, FRONT_TOP, BACK_TOP, BACK_LOW) for s in (-1, 1)]
    out = [geo.face(name, [v[i], v[i + 1], v[i + 3], v[i + 2]], n, m["clear"]) for i, n in ((0, (0, -1, 0.4)), (2, (0, 0, 1)), (4, (0, 1, 0)))]
    for s in (0, 1):
        x = -1 if s == 0 else 1
        foot = geo.Vector((x * 219, 20, 100))
        out.append(geo.face(name, [v[s], v[s + 2], v[s + 4], v[s + 6], foot], (x, 0, 0), m["clear"]))
    return [glaze(o, a) for o in out]


def bar(name, p, q, mat, t=2.6):
    """Square rod from p to q."""
    p, q = geo.Vector(p), geo.Vector(q)
    d = (q - p).normalized()
    side = d.cross(geo.Vector((0, 0, 1)) if abs(d.z) < 0.9 else geo.Vector((1, 0, 0))).normalized() * t / 2
    up = d.cross(side).normalized() * t / 2
    return geo.loft(name, [[e + side + up, e - side + up, e - side - up, e + side - up] for e in (p, q)], mat)


def cover(m):
    parts = cover_skin(m)
    k = m["clear"]

    def pt(c, s, dx=0.0):
        return (s * (c[0] - 1.2 - dx), c[1], c[2])

    edge = []
    for a in (FRONT_TOP, BACK_TOP, FRONT_LOW):
        edge.append(bar("cover_edge", pt(a, -1), pt(a, 1), k, 2.2))
    for s in (-1, 1):
        for a, b in ((FRONT_LOW, FRONT_TOP), (FRONT_TOP, BACK_TOP), (BACK_TOP, BACK_LOW)):
            edge.append(bar("cover_edge", pt(a, s), pt(b, s), k, 2.2))
        edge.append(geo.box("cover_tab", (14, 9, 13), (s * 232, -9.5, 97), k, 1.5, 1))
    for x in (-101, 0, 101):
        edge.append(bar("cover_rib", (x, 14, 181.5), (x, 70, 181.5), k, 3.0))
        edge.append(bar("cover_rib", (x, 15, 182), (x, 9.8, 167), k, 3.0))
    return parts + [glaze(o, 0.46) for o in edge]


def knob(m):
    """Fluted black line-feed knob; the outer face has a hub in four quarter-round openings."""
    y, z = KNOB
    k = m["knob"]
    pts = []
    for i in range(24):
        for a, r in ((-3.2, 24.6), (3.2, 24.6), (4.8, 23.2), (10.2, 23.2)):
            t = math.radians(15 * i + a)
            pts.append((y + r * math.cos(t), z + r * math.sin(t)))
    body = geo.prism("knob", pts, "x", -333.5, -311, k)
    geo.cut(body, [geo.cylinder("s", 18.5, -400, -327, "x", None, (y, z), 32)], m["dark"])
    parts = [body, geo.cylinder("knob_rim", 23.4, -335, -333.4, "x", k, (y, z), 32)]
    geo.cut(parts[1], [geo.cylinder("s", 18.5, -400, -300, "x", None, (y, z), 32)], k)
    parts.append(geo.cylinder("knob_hub", 7, -333.5, -326, "x", k, (y, z), 16, 0.8))
    parts.append(geo.cylinder("knob_axle", 3, -334.2, -326, "x", m["steel"], (y, z), 10))
    parts += [geo.box("knob_spoke", (5, 38, 4), (-330.5, y, z - 2), k, 0), geo.box("knob_spoke", (5, 4, 38), (-330.4, y, z - 19), k, 0)]
    parts.append(geo.cylinder("knob_shaft", 6, -312, -290, "x", k, (y, z), 16))
    return parts


def lever(m):
    """Carriage adjustment lever: the black tongue beside the right-hand block."""
    pts = round_off([(255, 112, 2), (277, 112, 6), (289, 128, 8), (285, 150, 6), (255, 157, 2)], 3)
    return [geo.prism("gap_lever", pts, "z", 143, 151, m["knob"], 1.6, 2)]


def far_top(m):
    """Low shell with the panel's recess, the hood and the knob, for the far version."""
    c = m["case"]
    body = []
    xs = (-349, -338, -300, -225, -150, -75, 0, 75, 150, 225, 300, 338, 349)
    loops = []
    for x in xs:
        d = 8 if abs(x) == 349 else 0
        lp = [(-304.8, 0), (-303.5, 38 - d * 0.6), (-124, 94 + crown(x) - d), (-45, 94.5 + 0.93 * crown(x) - d), (140, 94.5 + 0.2 * crown(x) - d), (294, 94.5 - d), (300, 84), (304.8, 0)]
        loops.append([geo.Vector((x * (1 - 0.017 * z / 95), y, z)) for y, z in lp])
    shell = geo.loft("f", loops, c)
    geo.cut(shell, [recess(0)], c)
    geo.cut(shell, [geo.box("s", (450, 113, 90), (0, 18.5, 30), None, 0)], c)
    body.append(shell)
    for s in (-1, 1):
        lo = [(s * 227, 8, 90), (s * 273, 8, 90), (s * 273, 184, 90), (s * 227, 184, 90)]
        hi = [(s * 225, 15, 167), (s * 265, 15, 167), (s * 265, 175, 167), (s * 225, 175, 167)]
        body.append(geo.hull("f", lo, hi, c))
    body.append(geo.hull("f", [(-302, 3, 90), (-272, 3, 90), (-272, 186, 90), (-302, 186, 90)], [(-298, 9, 150), (-266, 9, 150), (-266, 176, 150), (-298, 176, 150)], c))
    body.append(geo.prism("f", [(77, 157), (77, 162), (163, 162), (171, 156), (181, 90), (168, 90), (161, 157)], "x", -227, 227, c))
    body.append(geo.cylinder("f", 24.3, -335, -311, "x", c, KNOB, 14))
    return body


__all__ = ["cover", "cover_skin", "far_top", "hood", "housing", "knob", "la", "lever", "tilt", "trapeze"]
