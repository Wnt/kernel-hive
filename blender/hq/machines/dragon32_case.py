"""Dragon 32: the two halves of the case and the keyboard. Millimetres; x = 0 the middle, y = 0 the front edge of the
top and 375 the rear, z = 0 the flat underside (the feet reach to -4). The figures come from one camera fit through
six photos of the same machine (dragon32.sources.md): SCALED, about 1 mm."""

import math

import geo
import keyboard as kb
from machines import dragon32_art as prints
from machines import dragon32_font as font

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

WALL = 2.5
FRONT, BEND, REAR = (-3.4, 24.0), (163.5, 52.9), (376.2, 52.9)  # the seam seen from the side, y and z
UPPER = [(163.5, 77.1), (171.3, 88.0), (328.5, 88.0), (375.0, 60.2)]  # step, deck, rear slope
LIP = (0.0, 41.7)  # front edge of the top
SKIRT = [(374.6, 31.2), (163.0, 30.8), (0.0, 11.1)]  # lower edge of the skirt
BELLY, BELLY_Y = 139.3, (22.0, 372.0)
S, C = math.sin(math.radians(prints.SLOPE)), math.cos(math.radians(prints.SLOPE))


def seam(y):
    return BEND[1] if y > BEND[0] else FRONT[1] + (BEND[1] - FRONT[1]) * (y - FRONT[0]) / (BEND[0] - FRONT[0])


def half(y, z):
    """Half width of the upper part: its sides lean in a little."""
    return 165.3 - 0.115 * (z - seam(y))


def inset(p, d):
    """Closed polygon (y, z), anticlockwise, moved inwards by d."""
    out = []
    for i, (x, y) in enumerate(p):
        (ax, ay), (bx, by) = p[i - 1], p[(i + 1) % len(p)]
        u, v = Vector((x - ax, y - ay)).normalized(), Vector((bx - x, by - y)).normalized()
        n, m = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        k = (n + m).normalized()
        k = k * (d / max(k.dot(n), 0.3))
        out.append((x + k.x, y + k.y))
    return out


def upper_solid(name, mat, d=0.0, r=1.7):
    p = [(FRONT[0], FRONT[1] + 0.4), (BEND[0], BEND[1] + 0.4), (REAR[0], REAR[1] + 0.4), UPPER[3], UPPER[2], UPPER[1], UPPER[0], LIP]
    if d:
        p = inset(p, d)
        q = [(a, b - 9) for a, b in p[:3]]
        q += [p[3], (p[4][0], p[4][1] - 1.6), (p[5][0] + 1.6, p[5][1] - 1.6), *p[6:]]  # room for the grooves
        p = q
    loops = [[Vector((s * (half(y, z) - d), y, z)) for y, z in p] for s in (-1, 1)]
    ob = geo.loft(name, loops, mat)
    if r:
        geo.bevel(ob, r, 3, 20)
    return ob


def lower_solid(name, mat, d=0.0, r=2.2):
    """Skirt and belly in one moulding: sections across, the middle ones reach down to the underside."""
    up = 9 if d else -0.4
    a = [(FRONT[0] + 1.2 + d, FRONT[1] + up), (BEND[0], BEND[1] + up), (REAR[0] - 0.7 - d, REAR[1] + up), (SKIRT[0][0] - d, SKIRT[0][1] + d)]
    e = [(SKIRT[1][0], SKIRT[1][1] + d), (SKIRT[2][0] + d, SKIRT[2][1] + d)]
    f, b = BELLY_Y[0] + d, BELLY_Y[1] - d
    under = lambda y: SKIRT[2][1] + d + (SKIRT[1][1] - SKIRT[2][1]) * y / SKIRT[1][0]  # noqa: E731
    plain = [*a, (SKIRT[0][0] - d - 0.5, SKIRT[0][1] + d), (260, 30.9 + d), (240, 30.9 + d), e[0], (f + 1, under(f + 1)), (f - 0.5, under(f - 0.5)), e[1]]
    deep = [*a, (b, d), (260, d), (240, d), (BEND[0], d), (f + 1.2, d), (f - 0.5, under(f - 0.5)), e[1]]
    wide = lambda z: 164.7 - d - 0.045 * (53 - z)  # noqa: E731

    def at(p, x):
        return [Vector((x if x is not None else 0, y, z)) for y, z in p]

    w = BELLY - d
    out = [Vector((-wide(z), y, z)) for y, z in plain]
    loops = [out, at(plain, -w - 0.05), at(deep, -w + 0.4), at(deep, w - 0.4), at(plain, w + 0.05), [Vector((-v.x, v.y, v.z)) for v in out]]
    ob = geo.loft(name, loops, mat)
    if r:
        geo.bevel(ob, r, 3, 35)
    return ob


PAD = 140.3  # the seal pads start here; between them the front strip is sunk


def channel(d=0.0):
    """Cutter for the sunk strip in front of the belly. Its sloping end walls are highest at the belly and run out at the front edge."""
    loops = []
    for y, less in ((-4.5, 0), (19.3 + 0.4 * d, 0), (22.0 + d, 2.8)):  # the corner under the belly is eased
        s = SKIRT[2][1] + (SKIRT[1][1] - SKIRT[2][1]) * y / SKIRT[1][0]
        k = (y + 2.5) / 24.5  # 1 at the belly
        deep, a, b = max(0.05, 0.4 + 4.6 * k) - less, PAD + d, 137.4 - 2.0 * k + d
        loops.append([Vector((x, y, z)) for x, z in ((-a, s - 6), (a, s - 6), (a, s), (b, s + deep + d), (-b, s + deep + d), (-a, s))])
    return geo.loft("channel", loops, None)


# --- the keyboard panel: drawn flat (x, along the slope, height over it), then laid on it ----------------------


def on_panel(ob):
    return kb.tilt_onto(ob, prints.SLOPE, *LIP)


# the opening, x and y as seen from above
WELL = [(-128.4, 116.6), (-128.4, 97.6), (-138.1, 97.6), (-138.1, 78.2), (-133.8, 78.2), (-133.8, 39.8), (-85.5, 39.8), (-85.5, 21.0), (69.2, 21.0), (69.2, 39.8),
        (119.0, 39.8), (119.0, 58.4), (138.0, 58.4), (138.0, 79.2), (132.7, 79.2), (132.7, 97.6), (123.4, 97.6), (123.4, 116.6)]  # fmt: skip
GROOVES = [213.0 + 6.03 * i for i in range(9)]
VENTS = [s * (28.8 + 11.07 * i) for s in (-1, 1) for i in range(9)]
BADGE_AT = (-57.9, 191.3)
EDGE = math.degrees(math.atan2(UPPER[2][1] - UPPER[3][1], UPPER[3][0] - UPPER[2][0]))


def on_slope(obs):
    """From a flat drawing (x, down the slope from the deck's rear edge, height) onto the rear slope."""
    for o in obs:
        geo.move(o, (0, *UPPER[2]), (-EDGE, 0, 0))
    return obs


def upper(m):
    ob = upper_solid("upper", m["case"])
    geo.cut(ob, [upper_solid("in", None, WALL, 0)], m["case"])
    # the two smooth fields: a hair deeper than the grained skin
    y0, y1 = 17.5 / C, 131.2 / C
    f = geo.prism("t", geo.rrect(291, y1 - y0, 4.0, 5, 0, (y0 + y1) / 2), "z", -0.42, 4, None)
    geo.cut(ob, [on_panel(f)], m["smooth"])
    a, b = UPPER[2], UPPER[3]
    n = Vector((0, a[1] - b[1], b[0] - a[0])).normalized()
    d = Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
    e = Vector((0, *a)) + d * 47.6
    low = [Vector((0, 311.3, a[1] - 0.3)), Vector((0, a[0] - 0.15, a[1] - 0.3)), e - n * 0.3]
    top = [e + n * 4, Vector((0, a[0] + 3, a[1] + 5)), Vector((0, 311.3, a[1] + 5))]
    f = geo.prism("t", [(p.y, p.z) for p in (*low, *top)], "x", -145, 145, None)
    geo.cut(ob, [f], m["smooth"])
    for y in GROOVES:
        z = UPPER[1][1]
        geo.cut(ob, [geo.prism("t", [(y - 1.35, z - 2.6), (y + 1.25, z - 2.6), (y + 1.65, z + 1), (y - 1.75, z + 1)], "x", -180, 180, None)], m["case"])
    geo.cut(ob, [geo.prism("t", geo.rrect(prints.BADGE[0] + 0.6, prints.BADGE[1] + 0.6, 2.4, 4, *BADGE_AT), "z", 87.1, 95, None)], m["case"])
    hole = geo.prism("t", [(x, y / C) for x, y in reversed(WELL)], "z", -12, 8, None)
    geo.cut(ob, [on_panel(hole)], m["smooth"])
    geo.cut(ob, on_slope([geo.box("t", (3.1, 40.6, 20), (x, 27.3, -10), None, 0) for x in VENTS]), m["smooth"])
    geo.shade(ob, math.radians(30))
    return ob


def on_upper(m, arts):
    """The badge, and the light baffles behind the ventilation slots (their edges show in the photos)."""
    from commodore import rounded

    p = [rounded(m, arts, "badge", *prints.BADGE, 2.2, (*BADGE_AT, 87.35), (1, 0, 0), (0, 1, 0))]
    p.append(on_panel(geo.box("fill_gap", (284, 101, 0.3), (0, 70.6, -5.9), m["void"], 0)))  # closed, the gaps round the keys are black in every photo
    p += on_slope([geo.box("fill_vent", (104, 44, 0.4), (s * 73.1, 27.3, -9.5), m["void"], 0) for s in (-1, 1)])
    p += on_slope([geo.box("rib", (0.9, 41, 6.4), (x + (1.7 if x > 0 else -1.7), 27.3, -8.6), m["smooth"], 0) for x in VENTS])
    return p


def pegs():
    return [(112.9, 363.6), (-55.3, 362.9), (113.3, 290.1), (113.0, 273.8), (-85.8, 289.7), (-130.0, 262.9), (-130.0, 183.5), (113.1, 153.0), (113.6, 117.1), (-130.0, 116.7)]


FEET = [(122.8, 342.4), (-123.8, 342.0), (123.6, 52.5), (-123.8, 52.2)]
SEALS = [(1, 341, 31.2), (-1, 341, 31.2), (1, 18.7, None), (-1, 18.7, None)]


def lower(m, cutters):
    """`cutters`: list of lists of tools for the openings, from dragon32_ports."""
    ob = lower_solid("lower", m["case"])
    room = lower_solid("in", None, WALL, 0)
    geo.cut(room, [channel(WALL)], None)
    geo.cut(ob, [room], m["case"])
    geo.cut(ob, [channel()], m["case"])
    for tools in cutters:
        geo.cut(ob, tools, m["case"])
    geo.cut(ob, [geo.box("t", (61.0, 43.0, 3), (-0.7, 177.8, -2.4), None, 0)], m["case"])  # bed of the rating label
    geo.cut(ob, [geo.cylinder("t", 4.4, -2, 1.9, "z", None, (-1.0, 207.3), 20)], m["case"])
    for x, y in FEET:
        geo.cut(ob, [geo.box("t", (20.6, 20.6, 3), (x, y, -1.6), None, 0)], m["case"])
    geo.shade(ob, math.radians(30))
    return ob


def disc(name, steps, at, mat, n):
    """Turned part standing on (x, y): (radius, z) pairs."""
    ob = geo.loft(name, [geo.xy([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z) for r, z in steps], mat)
    geo.shade(ob, math.radians(30))
    return ob


def posts(m):
    """Screw posts of the lower half: four over the seals, two small ones in front of the space bar."""
    p = []
    for x, y, r, bore, z in [(s * 151.0, y, 5.0, 2.3, z) for s in (-1, 1) for y, z in ((14.0, 13.5), (341.0, 32.0))] + [(x, 13.0, 3.9, 1.9, 17.9) for x in (-39.0, 40.0)]:
        top = seam(y) - 1.2
        c = [(x + math.cos(math.pi * i / 8), y + math.sin(math.pi * i / 8)) for i in range(16)]
        at = lambda q, h: geo.xy([(x + (a - x) * q, y + (b - y) * q) for a, b in c], h)  # noqa: B023, E731
        p.append(geo.loft("post", [at(r + 0.4, z), at(r, top), at(bore, top), at(bore, z + 2)], m["case"], False, True))
        geo.shade(p[-1], math.radians(30))
    return p


def frame(name, w, h, r, t, z0, z1, at, mat):
    """Raised moulded frame round a w x h field, t wide."""
    o, i = geo.rrect(w + 2 * t, h + 2 * t, r, 3, *at), geo.rrect(w, h, max(r - t, 0.3), 3, *at)
    return geo.loft(name, [geo.xy(o, z0), geo.xy(o, z1), geo.xy(i, z1), geo.xy(i, z0)], mat, closed=True)


def underside(m, arts):
    from commodore import rounded

    p, left, up = [], (-1, 0, 0), (0, 1, 0)
    for x, y in FEET:
        p.append(frame("rim", 20.6, 20.6, 1.5, 2.6, 0.4, -1.2, (x, y), m["case"]))
        p.append(geo.loft("foot", [geo.xy(geo.rrect(w, w, 0.8, 2, x, y), z) for w, z in ((19.8, 1.2), (19.8, -0.9), (10.8, -3.8), (10.0, -4.0))], m["rubber"]))
    p.append(frame("rim", 61.0, 43.0, 1.2, 2.0, 0.4, -0.7, (-0.7, 177.8), m["case"]))
    p.append(rounded(m, arts, "rating", 59.5, 41.6, 0.5, (-0.7, 177.8, 0.55), left, up))
    p += [disc("peg", ((2.6, 0.5), (2.6, -0.65), (2.3, -0.9)), q, m["case"], 16) for q in pegs()]
    tilt = (SKIRT[1][1] - SKIRT[2][1]) / SKIRT[1][0]
    for s, y, z in SEALS:
        ln, art = (27.0, "sealrear") if z else (32.0, "seal")
        q = [frame("rim", 16.6, ln + 1.0, 1.0, 1.6, 0.4, -0.6, (s * 151.2, y), m["case"])]
        q.append(geo.decal("d_seal", ln, 15.6, (s * 151.2, y, -0.15), (0, -s, 0), (-s, 0, 0), m["plate"], arts[art][0]))  # first line nearest the belly
        for o in q:
            if z:
                geo.move(o, (0, 0, z + 0.0))
            else:
                for v in o.data.vertices:
                    v.co.z += SKIRT[2][1] + tilt * v.co.y
        p += q
    return p


def keyboard(m, arts):
    ks = []
    for (name, x, v, w), r in zip(prints.keys(), arts["rects"], strict=True):
        row = [prints.ROW1, prints.ROW2, prints.ROW3, prints.ROW4].index(v) + 1
        k = kb.Key(x - w / 2, -v - kb.U / 2 + 0.7, w, kb.U, (name,), "a", row, 0.75 if w < 25 else 0.55)
        k.rect = r
        ks.append(k)
    caps = kb.caps("caps", ks, {"a": m["key"]}, arts["white"], top=prints.TOP, height=12.2, back=0.7,
                   sculpt={1: (0.0, 5), 2: (-0.5, 1), 3: (0.0, -2), 4: (0.4, -5)}, r_top=2.3, fine=True, seg=2)  # fmt: skip
    geo.move(caps, (0, 0, -5.0))
    p = [caps]
    # space bar: broad flat top, front edge rolled over
    sec = [(43.0, -5), (43.0, -3.5), (41.2, 6.0), (40.4, 7.0), (39.4, 7.3), (31.0, 6.6), (30.0, 6.2), (29.4, 5.3), (25.6, -3.5), (25.4, -5)]
    x0, x1 = -8.1 - 75.9, -8.1 + 75.9
    q = lambda i, x: [Vector((x, 34.2 + (v - 34.2) * (1 - i * 0.05), h - i * 0.5 * (h > 3))) for v, h in sec]  # noqa: E731
    lean = lambda lp, s: [Vector((v.x - s * max(0, v.z + 3.5) * 0.12, v.y, v.z)) for v in lp]  # noqa: E731
    bar = geo.loft("caps_space", [lean(q(1, x0), -1), lean(q(0, x0 + 0.6), -1), lean(q(0, x1 - 0.6), 1), lean(q(1, x1), 1)], m["bar"])
    geo.shade(bar, math.radians(34))
    p.append(bar)
    # the tan board under the keys, their black switches on it, and a small bracket with a screw at each end
    p.append(geo.box("keyboardpcb", (301, 96, 1.6), (-1, 74, -11.0), m["tan"], 0))
    for v in (prints.ROW1, prints.ROW2, prints.ROW3, prints.ROW4):
        row = [(x - w / 2, x + w / 2) for _, x, r, w in prints.keys() if r == v]
        a, b = min(q[0] for q in row) + 3, max(q[1] for q in row) - 3
        p.append(geo.box("switches", (b - a, 17.5, 4.6), ((a + b) / 2, v, -9.4), m["void"], 0))
    p.append(geo.box("switches", (146, 13, 4.6), (-8.1, 34.2, -9.4), m["void"], 0))
    for x, y0, y1, w in ((-148.5, 60, 101, 13), (146.5, 38, 82, 13)):
        p.append(geo.box("bracket", (w, y1 - y0, 1.4), (x, (y0 + y1) / 2, -9.4), m["soft"], 0))
        p.append(disc("screw", ((2.8, -8.0), (2.8, -7.3), (1.8, -6.7)), (x, (y0 + y1) / 2), m["nickel"], 14))
    for o in p:
        on_panel(o)
    return p


# --- moulded words ----------------------------------------------------------------------


def ridge(name, lines, put, mat, w=0.95, h=0.42):
    """Letters raised from a wall as roof-shaped ridges; put(u, v, h) gives the point of the wall."""
    bm = bmesh.new()
    for p in lines:
        p = [Vector(q) for q in p]
        if (p[-1] - p[0]).length < 0.01 and len(p) == 2:  # full stop
            p = [p[0] - Vector((w * 0.25, 0)), p[0] + Vector((w * 0.25, 0))]
        rows = []
        for i, q in enumerate(p):
            a = (q - p[i - 1]).normalized() if i else (p[1] - q).normalized()
            b = (p[i + 1] - q).normalized() if i + 1 < len(p) else a
            n = Vector((-a.y - b.y, a.x + b.x))
            n = n.normalized() if n.length > 0.2 else Vector((-a.y, a.x))
            n = n * (w / 2 / max(n.dot(Vector((-a.y, a.x))), 0.45))
            rows.append([bm.verts.new(put(*(q + n), -0.05)), bm.verts.new(put(*q, h)), bm.verts.new(put(*(q - n), -0.05))])
        for a, b in zip(rows, rows[1:], strict=False):
            bm.faces.new((a[0], a[1], b[1], b[0]))
            bm.faces.new((a[1], a[2], b[2], b[1]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
    out = Vector(put(0, 0, 1)) - Vector(put(0, 0, 0))
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(out) < 0:
            f.normal_flip()
        f.smooth = False
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


# word, left end (the reader's), width, base line, height
SIDE_WORDS = [("TV", 302.0, 6.4, 33.7, 3.2), ("RESET", 276.8, 13.6, 33.7, 3.2), ("J.STK", 249.2, 11.6, 33.7, 3.2), ("TAPE", 228.2, 10.6, 33.7, 3.2), ("J.STK", 208.7, 11.4, 33.7, 3.2),
              ("P I/O", 151.4, 11.0, 33.6, 3.2)]  # fmt: skip
SIDE_BOXES = [("L", 246.4, 39.2), ("R", 206.0, 39.4)]
REAR_WORDS = [("TRANS.", -7.4, 14.8, 34.3, 3.0), ("SUPPLY", -6.8, 15.7, 28.2, 3.0), ("ON", -36.0, 5.7, 28.0, 3.0), ("OFF", -46.6, 7.9, 24.7, 3.0), ("MONITOR", -70.2, 20.2, 30.7, 3.0)]


MOULD_SIDE = [[(-111.2, 24.6), (-107.4, 41.4)], [(-315.7, 32.0), (-319.0, 51.5)]]  # (-y, z)


def labels(m):
    def side(u, v, h):
        return (-(164.7 - 0.045 * (53 - v)) - h, -u, v)

    def rear(u, v, h):
        return (-u, 372.1 + 0.0712 * v + h, v)

    p = []
    for s, y, w, base, cap in SIDE_WORDS:
        ls, _ = font.lines(s, cap, w)
        p.append(ridge("word", [[(-y + a, base + b) for a, b in q] for q in ls], side, m["case"]))
    for c, y, z in SIDE_BOXES:
        n = 6.2
        ls, wd = font.lines(c, 4.2, 2.6)
        q = [[(-y + a, z + b) for a, b in ((0, 0), (n, 0), (n, n), (0, n), (0, -0.01))]]
        q += [[(-y + (n - wd) / 2 + a, z + 1.0 + b) for a, b in ln] for ln in ls]
        p.append(ridge("word", q, side, m["case"], 0.85))
    for s, x, w, base, cap in REAR_WORDS:
        ls, _ = font.lines(s, cap, w)
        p.append(ridge("word", [[(-x + a, base + b) for a, b in q] for q in ls], rear, m["case"]))
    p.append(ridge("word", [[(42.2, 25.4), (46.6, 29.8)]], rear, m["case"]))
    # joints of the mould: hair lines that lean outwards at the top
    p += [ridge("joint", [[(-11.0, 1.5), (-19.3, 51.5)]], rear, m["case"], 0.4, 0.14), ridge("joint", [[(97.0, 1.5), (105.0, 51.5)]], rear, m["case"], 0.4, 0.14)]
    p += [ridge("joint", [q], side, m["case"], 0.4, 0.14) for q in MOULD_SIDE]
    return p
