"""Front mouldings of the Presario 5000 tower: the pale frame round the blue window and, behind its dark joint, one
moulding that is side, hood, skirt and chin at once. Own frame as in presario5000_case.py.

Curves are read through the fitted cameras of photos 12 and 15 of listing 407218902937 (left and right side agree within
2 mm), the front outline also from photo 05; the half-round chin from the same photos and the 5311AP's bottom photo.
Hood and chin are built alike: a sheet between the joint of the frame and a half ellipse in plan.
"""

import math

import geo

# joint of the frame: half of it from the hood's corner down the right flank to the chin's corner: x, y, z
JOINT = [(97, -357.4, 374), (98.8, -366, 370), (100.2, -375, 364), (101.2, -383, 356), (101.9, -389, 347), (102.4, -393.3, 337), (102.6, -395.7, 325), (102.6, -398.3, 300),
         (102.3, -400, 262), (102.1, -400.7, 215), (102, -398.8, 165), (101.9, -393.2, 118), (100, -384.5, 75), (96.8, -377.2, 42), (94.2, -374, 27), (91.2, -370.8, 11), (89.1, -368.8, 3), (86, -366.5, -3.5)]  # fmt: skip
CREASE = [(97.6, -347, 366), (98.4, -358, 364.6), (99.3, -366.5, 361.5), (100.2, -374.5, 356), (100.8, -380.5, 348.5), (101.2, -384.3, 338.5), (101.3, -386.2, 326), (101.3, -387.8, 300),
          (101.2, -389.6, 262), (101.1, -390, 215), (101, -386.8, 165), (100.9, -380.7, 118), (99.4, -373, 75), (96.9, -365.3, 42), (94.6, -360.2, 23), (92.4, -352, 8), (91.4, -346.8, 4.2), (90.6, -341, 1.5)]  # fmt: skip
FOOT = [(-331, 366.4), (-336, 362.8), (-341, 358.4), (-346.5, 352.6), (-351.5, 345.5), (-355.3, 337), (-358, 325), (-360.2, 300), (-361, 262), (-360, 215), (-356.7, 165), (-350.4, 118),
        (-343, 75), (-336.8, 42), (-332.4, 21), (-328.6, 5.5), (-325.6, 1.9), (-321, 0.3)]  # fmt: skip
STEPS = [3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 2, 2, 3, 2, 3]  # how finely each stretch is cut
# joint across the top and the bottom, by x
TOP = [(0, -349, 395.5), (20, -349.4, 395.1), (47, -350.9, 392.8), (61, -352.3, 390.2), (75, -354, 386.2), (89, -355.9, 380.2), (97, -357.4, 374)]
LOW = [(0, -361, -16.5), (32, -361.4, -16.1), (48, -362, -15.3), (60, -362.7, -14), (68, -363.3, -12.9), (75, -364.1, -11.2), (80, -365, -9), (83, -365.8, -6.8), (86, -366.5, -3.5)]
# opening of the frame, right half: x, z
WINDOW = [(0, 375), (22, 374.3), (43, 372.5), (61, 369.6), (74, 366.0), (82.5, 361), (87.8, 353), (90.4, 342), (91.3, 325), (91.7, 300), (92, 270), (92, 180), (92, 110), (91.8, 72),
          (90.3, 51), (87, 36.5), (82, 27), (74, 20.6), (60, 15.8), (32, 10.6), (0, 8.8)]  # fmt: skip
LIP_Y = [(-12, -371), (3, -379), (36, -386), (74, -392), (123, -399), (168, -403.5), (210, -406.5), (249, -407), (285, -406.4), (322, -403), (345, -399), (359, -394),
         (371, -388), (380, -381), (394.5, -363)]  # fmt: skip
GLASS_Y = [(0, -371.5), (20, -379), (69, -390), (120, -394), (164, -394.5), (250, -397.5), (320, -393.5), (350, -388), (366, -382), (378, -376)]
C0 = (0.0, 190.0)
HOOD, CHIN = (97.0, -357.0, 95.5), 86.0  # the hood's half ellipse: half width, front, depth; half width of the chin
# the chin behind the frame, right half from its corner to the middle of its rear: lower edge and upper edge
CHIN_LOW = [(86, -365.5, -3.5), (87.4, -357.5, -6.6), (87.2, -347, -9.2), (85, -333, -10.8), (79.5, -314, -11.4), (69.5, -294, -10.9), (54, -276.5, -9.7), (35, -265, -8.4), (0, -258.5, -7.6)]
CHIN_TOP = [(90.6, -341, 1.5), (90.3, -336.5, 0.3), (89.7, -331, -0.3), (88.4, -322, -0.5), (84.8, -307, -0.5), (74.6, -289, -0.5), (58.6, -271.5, -0.5), (38.5, -259.5, -0.5), (0, -253.5, -0.5)]
CHIN_STEPS = [2, 2, 1, 1, 1, 1, 2, 2]
FACE = (0.09, 0.25, 0.54, 0.85, 1.0)  # rings of the frame between its lip and the joint
N = 24  # stations across the hood


def smooth(tab):
    """Monotone cubic through a table (Fritsch-Carlson)."""
    xs, ys = [p[0] for p in tab], [p[1] for p in tab]
    n = len(xs)
    s = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    t = [s[0]] + [0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i]) for i in range(1, n - 1)] + [s[-1]]

    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        i = max(0, min(n - 2, next((k for k in range(n - 1) if x <= xs[k + 1]), n - 2)))
        h = xs[i + 1] - xs[i]
        q = (x - xs[i]) / h
        return ((1 + 2 * q) * (1 - q) ** 2 * ys[i] + q * (1 - q) ** 2 * h * t[i] + q * q * (3 - 2 * q) * ys[i + 1] + q * q * (q - 1) * h * t[i + 1])

    return f


lip_y, glass_y = smooth(LIP_Y), smooth(GLASS_Y)
_top, _low = [smooth([(p[0], p[k]) for p in TOP]) for k in (1, 2)], [smooth([(p[0], p[k]) for p in LOW]) for k in (1, 2)]
rear_y = smooth(sorted((z, y) for y, z in FOOT))  # the moulding's edge on the sheet, by height
crown = smooth([(0, 1), (0.15, 0.985), (0.39, 0.855), (0.61, 0.64), (0.76, 0.42), (0.9, 0.18), (1, 0.0)])


def surface(x, z):
    """Depth of the blue window's face."""
    return glass_y(z) + 2.6 * abs(x / 91) ** 4


def catmull(p, steps):
    """Curve through all points, open, `steps` pieces between each two."""
    e = [tuple(2 * a - b for a, b in zip(p[0], p[1], strict=True)), *p, tuple(2 * a - b for a, b in zip(p[-1], p[-2], strict=True))]
    out = []
    for i, n in enumerate(steps):
        a, b, c, d = e[i : i + 4]
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - u) * t * t + (3 * q - o - 3 * r + u) * t**3) for o, q, r, u in zip(a, b, c, d, strict=True)))
    return [*out, tuple(p[-1])]


def full(half, k=6):
    """Closed outline, smoothed, from its right half; clockwise from the top."""
    right = catmull([(-half[1][0], half[1][1]), *half, (-half[-2][0], half[-2][1])], [k] * (len(half) + 1))[k:-k]
    return [*right, *((-x, z) for x, z in right[-2:0:-1])]


def cast(poly, centre, way, short=0.0):
    """Where the ray from `centre` along `way` leaves the outline, or `short` of there."""
    best = None
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1], strict=True):
        ex, ez = x1 - x0, z1 - z0
        den = way[0] * ez - way[1] * ex
        if abs(den) < 1e-9:
            continue
        t = ((x0 - centre[0]) * ez - (z0 - centre[1]) * ex) / den
        u = ((x0 - centre[0]) * way[1] - (z0 - centre[1]) * way[0]) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6 and (best is None or t > best):
            best = t
    best -= short
    return (centre[0] + way[0] * best, centre[1] + way[1] * best)


def unit(x, z, c=C0):
    k = math.hypot(x - c[0], z - c[1])
    return ((x - c[0]) / k, (z - c[1]) / k)


def turn(n=N):
    """Angles of a half ellipse from its left end over the rear to its right end."""
    return [math.pi * (1 - i / n) for i in range(n + 1)]


def rim(oval, t, k=1.0):
    a, y, d = oval
    return a * k * math.cos(t), y + d * k * math.sin(t)


def across(t, low=False):
    x = (CHIN if low else HOOD[0]) * math.cos(t)
    f = _low if low else _top
    return (x, f[0](abs(x)), f[1](abs(x)))


def chin_edge(tab):
    """One edge of the chin, from its left corner round the rear to its right one."""
    right = catmull(tab, CHIN_STEPS)
    return [*((-x, y, z) for x, y, z in right), *reversed(right[:-1])]


def flank(side):
    """Joint, crease and foot down one flank, station by station."""
    a, b = catmull(JOINT, STEPS), catmull(CREASE, STEPS)
    c = [(89.55, y, z) for y, z in catmull(FOOT, STEPS)]
    return [[(side * x, y, z) for x, y, z in q] for q in (a, b, c)]


def joint():
    """The whole joint, clockwise seen from the front, from the hood's left corner."""
    r, l = flank(1)[0], flank(-1)[0]
    return [*(across(t) for t in turn()), *r[1:], *(across(t, True) for t in reversed(turn()[1:-1])), *reversed(l[1:])]


def profile(w, o, s):
    """Point of the frame: `s` 0 at the window `w` (x, z), 1 at the joint `o` (x, y, z)."""
    x, z = w[0] + (o[0] - w[0]) * s, w[1] + (o[2] - w[1]) * s
    top = min(lip_y(z), surface(*w) - 1.6)
    q = max(0.0, (s - 0.34) / 0.66)
    return x, top + (o[1] - top) * q**2.3, z


def ring(m):
    """Pale frame round the window: rises from the glass over its lip and rolls back to the joint."""
    w, out = full(WINDOW), joint()
    pairs = [(cast(w, C0, unit(o[0], o[2])), o) for o in out]

    def lp(s, dy=0.0):
        return [geo.Vector(profile(a, o, s)) + geo.Vector((0, dy, 0)) for a, o in pairs]

    def wall(s, dy):
        return [geo.Vector((a[0] + (o[0] - a[0]) * s, surface(*a) + dy, a[1] + (o[2] - a[1]) * s)) for a, o in pairs]

    loops = [wall(0.0, 5.0), wall(0.0, 0.0), lp(0.02, 1.3), lp(0.09, 0.3), *(lp(s) for s in FACE[1:]), lp(0.96, 3.0)]
    inward = [[p + geo.Vector((-0.3 * d[0], dy, -0.3 * d[1])) for p, d in ((geo.Vector(o), unit(o[0], o[2])) for o in out)] for dy in (0.6, 1.9)]
    return [geo.loft("bezel_ring", loops, m["cream"], closed=True), geo.loft("joint", inward, m["dark"], False, False)]


def skin(name, rows, mat):
    """Open sheet through a grid of points; repeated points at a corner are welded away."""
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    return geo._link(name, bm, mat)


def cap_point(x, s, lift=0.0):
    """Roof of the hood at x, s 0 at the joint with the frame and 1 at the rear rim."""
    u = min(1.0, abs(x) / HOOD[0])
    q = math.sqrt(1 - u * u)
    y0, z0 = _top[0](abs(x)) + 1.0, _top[1](abs(x))
    y1, z1 = HOOD[1] + 1.0 + HOOD[2] * q, 374.0 + 2.5 * q
    return geo.Vector((x, y0 + (y1 - y0) * s, z1 + (z0 - z1) * crown(s) + lift))


def cap_at(x, y, lift=0.0):
    """Roof of the hood above a point of its plan."""
    a, b = cap_point(x, 0).y, cap_point(x, 1).y
    return cap_point(x, min(1.0, max(0.0, (y - a) / (b - a))), lift)


def section(a, b, c, off, back=1.6):
    """The moulding's profile: joint, crease, hollow, foot, and home along the inside."""
    a, b, c = (geo.Vector(p) for p in (a, b, c))
    s = 1 if a.x > 0 else -1
    d = c - b
    m1 = geo.Vector((b.x + d.x * 0.42, b.y + d.y * 0.1, b.z + d.z * 0.1))
    m2 = geo.Vector((b.x + d.x * 0.78, b.y + d.y * 0.42, b.z + d.z * 0.42))
    i = geo.Vector((-s * back, 0, 0))
    a1 = a + geo.Vector(off)
    return [a1, (a1 + b) / 2 + geo.Vector((s * 0.35, 0, 0)), b, m1, m2, c, (b + i * 3).lerp(m2 + i, min(1.0, max(0.0, (abs(b.x) - 91.8) / 3))), a + i * 2 + geo.Vector((0, 2.5, 0))]


def moulding(m):
    """Hood skirt, both flanks and the chin's edge as one closed loft."""
    loops = []
    for t in turn():  # the skirt under the hood's roof, from left to right round the rear
        q = max(0.0, math.sin(t))
        (x0, y0), (x1, y1), (x2, y2) = rim(HOOD, t), rim(HOOD, t, 1.004), rim(HOOD, t, 0.95)
        z = 366 + 2.6 * min(1.0, 2.2 * q)
        loops.append([geo.Vector(p) for p in ((x0, y0 + 1, 374.0 + 2.5 * q), (x1, y1 + 1, 371.6 + 2.5 * q), (x1, y1 + 1, z), (x1 * 0.985, y1, z + 0.02), (x2, y2 - 1, z + 0.2), (x2 * 0.98, y2 - 2, z + 1.2),
                                              (x2, y2 - 1, z + 2.0), (x0 * 0.965, y0 - 1.5, 372.4 + 2.5 * q))])  # fmt: skip
    ends = {}
    for s in (1, -1):
        a, b, c = flank(s)
        n, off = len(a), []
        for i in range(n):  # the dark joint is 1.2 mm wide, measured square to its run in the side view
            p, q = a[max(0, i - 1)], a[min(n - 1, i + 1)]
            dy, dz = q[1] - p[1], q[2] - p[2]
            k = math.hypot(dy, dz)
            w = min(1.0, i / 3, (n - 1 - i) / 2)
            off.append((0, 1 - w + w * -1.2 * dz / k, 1.2 * w * dy / k))
        ends[s] = [section(*p) for p in zip(a, b, c, off, strict=True)]
    blend(loops, ends[1][0], ends[-1][0])
    loops = [*loops, *ends[1][1:]]
    low, last, first = [], ends[1][-1], ends[-1][-1]
    under, over = chin_edge(CHIN_LOW), chin_edge(CHIN_TOP)
    for i, (p, q) in enumerate(zip(under, over, strict=True)):
        p, q = geo.Vector(p), geo.Vector(q)
        mid = geo.Vector((q.x * 0.985, q.y - 0.6, p.z + (q.z - p.z) * 0.42))
        row = [p, mid, q, q * 0.998, geo.Vector((q.x * 0.97, q.y - 1.5, q.z)), geo.Vector((q.x * 0.95, q.y - 2.5, q.z)), mid * 0.97, p + geo.Vector((-0.04 * p.x, -1.5, 1.6))]
        k = min(i, len(under) - 1 - i)
        w = (1.0, 0.7, 0.45, 0.25, 0.1)[k] if k < 5 else 0
        end = first if i < N // 2 else last
        low.append([a.lerp(b, 1.0 if k == 0 else w if n > 2 else 0) for n, (a, b) in enumerate(zip(row, end, strict=True))])
    loops += [*reversed(low[1:-1]), *reversed(ends[-1][1:])]
    return geo.loft("bezel_side", loops, m["cream"], closed=True)


def blend(row, right, left):
    """Lead the profile of the hood over into that of the flanks within its last stations."""
    for end, k in ((left, 0), (right, len(row) - 1)):
        step = 1 if k == 0 else -1
        for j, w in enumerate((1.0, 0.5, 0.15)):
            r = row[k + step * j]
            for i in range(1, len(r)):
                r[i] = r[i] * (1 - w) + (end[i] + (r[0] - end[0])) * w if j else end[i].copy()
            if not j:
                r[0] = end[0].copy()


def hood(m, arts):
    """Roof of the hood, its grey thumb piece in a notch at the rear, and the grey lip under the skirt."""
    levels = (0.0, 0.12, 0.26, 0.4, 0.54, 0.67, 0.78, 0.87, 0.94, 1.0)
    out = [skin("hood_cap", [[cap_point(HOOD[0] * math.cos(t), s) for t in turn()] for s in levels], m["cream"])]
    for s in (-1, 1):  # the lip shows on both sides of the thumb piece
        rows = []
        for i in range(9):
            t = math.pi / 2 - s * (0.18 + 0.52 * i / 8)
            top = 372.4 if i < 8 else 371.6
            rows.append([geo.Vector((*rim(HOOD, t, k), z)) + geo.Vector((0, 1, 0)) for k, z in ((1.0, top), (1.0095, top), (1.0095, 368.4), (1.0, 368.4))])
        out.append(geo.loft("hood_lip", rows, m["tongue"]))

    def plan(k, n=18):
        """Outline of the thumb piece: an arc in the roof and, at the rear, the arc of the hood itself."""
        p = []
        for i in range(n + 1):
            a = math.pi * i / n
            p.append((23.0 * k * math.cos(a), -266.0 - 21.5 * k * math.sin(a) - 0.6 * (1 - k)))
        for i in range(1, 8):
            x = -23.0 * k + 46.0 * k * i / 8
            p.append((x, HOOD[1] + 1.0 + HOOD[2] * math.sqrt(1 - (x / HOOD[0]) ** 2) + 1.4 - 23 * (1 - k)))
        return p

    def lay(k, lift):
        return [cap_at(x, y, lift) if y < cap_point(x, 1).y else geo.Vector((x, y, cap_point(x, 1).z + lift)) for x, y in plan(k)]

    out.append(geo.loft("hood_gap", [lay(1.045, 0.05), lay(0.97, 0.12)], m["dark"], False, False))
    base = [geo.Vector((x, y, 368.4)) for x, y in plan(1.0)]
    out.append(geo.loft("hood_tongue", [base, lay(1.0, 0.0), lay(0.985, 0.9), lay(0.94, 1.5), lay(0.85, 1.7), lay(0.45, 1.7)], m["tongue"], False, True))
    rect, asp = arts["tongueq"]

    def at(a, b):
        x, y = 13.5 * a, -273.4 + 13.5 / asp * b
        return cap_at(x, y, 1.78)

    out.append(geo.wrap_decal("d_tongue", at, m["decal"], rect, 3, 3))
    return out


def rear_moulding(m):
    """The moulding with the underside of the chin, half round in plan like the hood; it stands on the desk."""

    rows = []
    for t, p in zip(turn(), chin_edge(CHIN_LOW), strict=True):
        a, b = geo.Vector(across(t, True)) + geo.Vector((0, 1, 0)), geo.Vector(p)
        rows.append([a.lerp(b, s) - geo.Vector((0, 0, 1.6 * math.sin(math.pi * s))) for s in (0, 0.15, 0.4, 0.7, 0.9)])
        rows[-1] += [b + (a - b).normalized() * 3.0 - geo.Vector((0, 0, 1.1)), b]
    ob = geo.join([moulding(m), skin("chin", [list(r) for r in zip(*rows, strict=True)], m["cream"])], "bezel_side")
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(60))
    return ob


def tab(m, arts):
    """The 5000 tab: it hangs from the upper edge of the chin's front face, set off by a U-shaped groove."""
    w, o = full(WINDOW), [(p[0], p[2]) for p in joint()]
    depth = {p: q for p, q in zip(o, joint(), strict=True)}

    def on(x, z, d=0.0):
        way = unit(x, z)
        a, b = cast(w, C0, way), cast(o, C0, way)
        near = min(depth, key=lambda p: math.hypot(p[0] - b[0], p[1] - b[1]))
        face = [profile(a, (b[0], depth[near][1], b[1]), s) for s in FACE]  # on the flat faces between the frame's rings
        p, q = next((e for e in zip(face, face[1:], strict=False) if z >= e[1][2]), face[-2:])
        y = p[1] + (q[1] - p[1]) * (z - p[2]) / (q[2] - p[2])
        return geo.Vector((x, y + d, z))

    path = [(-20.6, 4.4), (-20.4, 0.4), (-19.2, -3.2), (-16.4, -5.4), (-8, -6.0), (0, -6.1), (8, -6.0), (16.4, -5.4), (19.2, -3.2), (20.4, 0.4), (20.6, 4.4)]
    out = [geo.tube("tab_groove", [on(x, z, 0.12) for x, z in path], 0.42, m["shade"], 4, 2)]
    rect, asp = arts["n5000"]
    out.append(geo.wrap_decal("d_5000", lambda u, v: on(u * 17.0, -1.2 + v * 17.0 / asp, -0.25), m["decal"], rect, 6, 3))
    return out


def far(mat):
    """The frame, the moulding behind it and the hood as three plain skins."""
    out = joint()
    hood_at = range(0, N + 1, 2)
    keep = [*hood_at, *(N + i for i in (2, 5, 8, 11, 14, 17, 20, 23, 26, 28, 30))]
    half = len(flank(1)[0]) - 1
    a = [out[i] for i in keep if i < N + half]
    low = [across(t, True) for t in reversed(turn(8))]
    left = [(-x, y, z) for x, y, z in reversed(a[len(hood_at) :])]
    o = [*a, *low, *left]
    w = [cast(full(WINDOW), C0, unit(p[0], p[2])) for p in o]
    loops = [[geo.Vector(profile(q, p, s)) for q, p in zip(w, o, strict=True)] for s in (1.0, 0.5, 0.0)]
    loops.append([geo.Vector((q[0] * 0.93, surface(*q), C0[1] + (q[1] - C0[1]) * 0.96)) for q in w])
    # a ring just behind the dark joint, so that the joint lies within a face and not on an edge of the shade map
    folds, k = flank(1)[1], len(hood_at)
    folds = [folds[i - N] for i in keep[k:]]
    back, fold = [], []
    for n, p in enumerate(o):
        q = folds[n - k] if k <= n < k + len(folds) else folds[len(o) - 1 - n] if n >= len(o) - len(folds) else None
        fold.append(geo.Vector((math.copysign(q[0], p[0]), q[1], q[2]) if q else (p[0], p[1] + 2.5, p[2] - (2.0 if p[2] > 0 else -2.0))))
        top, bottom = p[2] >= 373.9, p[2] < -13
        if top or bottom:
            back.append(geo.Vector((p[0], p[1] + 0.5, 367.0 if top else -0.5)))
        else:
            back.append(geo.Vector((math.copysign(89.2, p[0]), rear_y(p[2]) - 14, min(366.4, max(0.3, p[2])))))
    # the window is closed by level strips from side to side, so that it follows the glass as it bulges
    m = len(o)
    skins = [geo.loft("f", [back, fold, *loops], mat, False, False), skin("f", [[loops[-1][i], loops[-1][(k - 1 - i) % m]] for i in range(k // 2, k // 2 + 1 + m // 2)], mat)]
    n = 12
    skins.append(skin("f", [[cap_point(HOOD[0] * math.cos(t), s) for t in turn(n)] for s in (0, 0.5, 1)] + [[geo.Vector((*rim(HOOD, t, 1.02), 367)) for t in turn(n)]], mat))
    over, under = chin_edge(CHIN_TOP)[::3], chin_edge(CHIN_LOW)[::3]
    skins.append(skin("f", [[geo.Vector(p) for p in over], [geo.Vector(p) for p in under], [geo.Vector(across(t, True)) for t in turn(8)]], mat))
    return skins
