"""Fidelity 14 inch colour television with eight programme keys (UK, early 1980s), for the home computers
that came with only an aerial lead. Knows nothing of the machine that borrows it.

  materials(a, decals)  its materials; `decals` is the path of the atlas that holds tv_fidelity14_art.pictures()
  television(m, arts)   -> (parts, glass, aerial): x = 0 the middle, y = 0 the front frame, rear +y, z = 0 the desk.
                        `aerial` is (point, direction) of the aerial socket: the face a plug pushes against.
  coax_plug(m)          the plug for it, round its own origin, facing +y; its lead starts at PLUG_END
  mains(m, pts)         the captive mains lead from the rear of the set through pts
  far(m)                the plain version

`m` must also hold decal, plate, screen, tube; `arts` name -> (rect, width / height) of each picture and "h": name -> height in mm. Run commodore.swatch over the
parts with tv_fidelity14_art.SWATCH in the atlas: that folds the small plain parts into one draw.
Sizes are scaled from photos by a common camera fit, set by a 14 inch tube: SCALED, 3 percent. Table: spectrum.sources.md.
"""

import math

import geo
import pipeline as pl
from commodore import bowed
from machines import tv_fidelity14_art as prints
from parts import mark, wide

try:
    import bmesh
    from mathutils import Vector
except ImportError:
    bmesh = Vector = None

W, TOP, SEAM = 344.0, 334.0, 49.0
YT, YB, ZK = 139.0, 188.0, 214.0  # the cabinet is YT deep at the top, YB below the kink at ZK
GZ, RASTER = 190.3, (285.0, 213.75)
# the picture tube: glass, its radius, depth of its middle. Solved from the edge of the glass in a straight and an
# oblique photo: radius 500 to 900 fits, 580 is usual for 14 in; the middle stands 16 mm out of the front frame.
GLASS, RADIUS, APEX = (286.0, 214.6), 580.0, -16.0
LEAN = math.degrees(math.atan2(15, 29))  # the control panel leans back at the top
PANEL = 37.6  # its height along the slope
AERIAL = ((-106.0, 187.0, 70.0), (0, 1, 0))
PLUG_END = 33.0
CORD = (128.0, 214.0, 24.0)
LEFT = (-1, 0, 0)


def materials(a, decals):
    g = {"grain": a}
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | {
        "tvcase": pl.material("tvcase", "#2d2c2c", 0.5, normal=0.14, **g),
        "tvbase": pl.material("tvbase", "#30302f", 0.46, normal=0.12, **g),
        "tvgloss": pl.material("tvgloss", "#0b0b0c", 0.24),
    }


def outline(levels, y):
    """Loop in the front plane through (half width, z), from the bottom up; y may depend on z."""
    f = y if callable(y) else (lambda z: y)
    right = [Vector((w, f(z), z)) for w, z in levels]
    return right + [Vector((-p.x, p.y, p.z)) for p in reversed(right)]


def folded(ob, ring):
    """Close the open end `ring` of a loft (right side up, left side down) with one strip a level: the end is not flat."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    v = [min(bm.verts, key=lambda q, p=p: (q.co - p).length) for p in ring]
    n = len(v)
    for i in range(n // 2 - 1):
        f = bm.faces.new((v[i], v[i + 1], v[n - 2 - i], v[n - 1 - i]))
        f.material_index = 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def flank(z):
    return YB if z <= ZK else YB + (YT - YB) * (z - ZK) / (TOP - ZK)


def leaning(parts):
    """From a drawing on the front plane (z = 0 the upper edge of the control panel) into the slope."""
    for o in parts:
        geo.move(o, (0, 0, SEAM), (-LEAN, 0, 0))
    return parts


def cabinet(m):
    def lv(i, bottom=SEAM, top=TOP, cut=9.0):
        h = W / 2 - i
        return [(h, bottom + i), (h, 120), (h, ZK), (h, top - i - cut), (h - cut, top - i)]

    b = [(167.2, 55.2), (167.2, 120), (167.2, ZK), (167.2, 318.8), (162.4, 323.4)]
    c = [(160.4, 62.6), (160.4, 120), (160.4, ZK), (160.4, 314.6), (156.0, 318.8)]
    loops = [outline(c, 15.4), outline(c, 14), outline(b, 4.2), outline([(w - 0.3, z) for w, z in b], 3.4), outline([(w - 0.3, z) for w, z in b], 0),
             outline(lv(1.6), 0), outline(lv(0), 1.6), outline(lv(0), flank), outline(lv(2.5), lambda z: flank(z) + 0.2)]  # fmt: skip
    p = [geo.loft("cab", loops, m["tvcase"], False, False)]
    # speaker field on the left flank: slots, black where the oval opening lies behind them
    tools, zs = [], [102.6 + i * 5.13 for i in range(23)]
    for z in zs:
        tools.append(geo.box("t", (3.0, 72.5, 2.3), (-W / 2, 138.3, z - 1.15), None, 0))
    shell = geo.box("spk", (2.4, 80, 122), (-W / 2 + 1.2, 138.3, 98), m["tvcase"], 0)
    geo.cut(p[0], [geo.box("t", (8, 79.6, 121.6), (-W / 2, 138.3, 98.2), None, 0)], m["tvcase"])
    geo.cut(shell, tools, m["tvsoft"])
    p.append(shell)
    for z in zs:
        q = 1 - ((z - 159.5) / 42.5) ** 2
        if q > 0.02:
            h = 25.5 * math.sqrt(q)
            for a, b_ in ((-h, -1.8), (1.8, h)) if h > 4 else ():
                p.append(geo.decal("oval", b_ - a, 2.2, (-W / 2 + 1.44, 144 - (a + b_) / 2, z), (0, -1, 0), (0, 0, 1), m["tvvoid"], (0, 0, 0, 0)))
    # bezel floor with the hole for the tube
    floor = geo.box("floor", (322, 2, 258), (0, 15, 61.6), m["tvcase"], 0)
    geo.cut(floor, [geo.loft("t", [bowed(301, 239, 24, y, 186.6, 3) for y in (8, 24)], None)], m["tvcase"])
    p.append(floor)
    ring = [(301, 236, 25, 16.0, 4), (301, 236, 25, 0.5, 4), (300.2, 235.2, 24.6, -1.4, 4), (298.4, 233.4, 23.8, -2.2, 4), (296, 231, 22.6, -2.0, 4)]
    mask = [bowed(w, h, r, y, 188.2, b_, 9, 8) for w, h, r, y, b_ in ring]
    for w, h, r, back in ((279.6, 206.8, 14, -0.7), (278.4, 205.6, 13.5, 0.1), (278, 205.2, 13.4, 1.5)):  # the lip lies on the glass
        mask.append([Vector((q.x, geo.tube_y(q.x, q.z, GZ, APEX, RADIUS) + back, q.z)) for q in bowed(w, h, r, 0, GZ, 1.5, 9, 8)])
    p.append(geo.loft("mask", mask, m["tvgloss"], False, False))
    geo.shade(p[-1], math.radians(38))
    return p


SLOTS = (-66.6, -54.4, -42.2, -30.0, -17.8, -5.5, 6.7, 18.9)
KNOBS = ((43.3, "VOLUME"), (70.1, "BRIGHTNESS"), (96.9, "CONTRAST"), (123.7, "COLOUR"))


def controls(m, arts):
    """Plinth with the leaning control panel."""
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    foot = (-PANEL * s, SEAM - PANEL * c)
    prof = [(0, SEAM - 0.5), foot, (foot[0] + 5, 9.0), (YB, 9.0), (YB, SEAM - 0.5)]
    side = [(5.5, SEAM - 0.5), (foot[0] + 5.5, foot[1] + 2.5), (foot[0] + 11, 12), (YB, 12), (YB, SEAM - 0.5)]
    body = geo.loft("plinth", [geo.yz(side, -W / 2), geo.yz(prof, -W / 2 + 8), geo.yz(prof, W / 2 - 8), geo.yz(side, W / 2)], m["tvbase"])
    dent = [geo.box("t", (w, 12, h), (x, 0, z - h), None, 0) for x, z, w, h in ((-115.2, -10.4, 64.4, 19.0), *((x, -10.4, 6.0, 19.2) for x in SLOTS), (147.9, -10.4, 5.2, 19.2))]
    dent += [geo.cylinder("t", 9.9, -8, 9, "y", None, (x, -20.6), 28) for x, _ in KNOBS]
    geo.cut(body, leaning(dent), m["tvsoft"])
    q = []
    # programme display: dark window set back, two keys, print
    q.append(geo.box("window", (64.4, 1, 19), (-115.2, 1.9, -29.4), m["tvgloss"], 0))
    q.append(mark(m, arts, "tv_logo", arts["h"]["tv_logo"], (-133.7, 1.32, -16.0)))
    q.append(mark(m, arts, "tv_bars", arts["h"]["tv_bars"], (-137.6, 1.32, -24.2)))
    q.append(mark(m, arts, "tv_sel", arts["h"]["tv_sel"], (-97.4, 1.32, -20.4)))
    for x in (-103.5, -91.6):
        q.append(geo.box("well", (5.4, 0.2, 12.2), (x, 1.3, -26.7), m["tvvoid"], 0))
        k = [geo.xz(geo.rrect(w, h, 0.4, 1, x + 0.3, -20.6), y) for w, h, y in ((4.4, 11.4, 2), (4.4, 11.0, -0.2), (3.6, 7.6, -1.2))]
        q.append(geo.loft("key", k, m["tvblack"]))
    q.append(wide(m, arts, "tv_made", 22.1, (-135.9, -0.06, -32.8)))
    for i, x in enumerate(SLOTS):
        q.append(geo.box("deep", (5.9, 0.4, 19.1), (x, 5.4, -29.55), m["tvvoid"], 0))
        q.append(geo.box("rail", (4.2, 1.0, 14), (x, 3.0, -28.4), m["tvblack"], 0.3, 1))
        if i == 0:
            q.append(geo.box("flag", (5.0, 1.4, 2.6), (x, 1.6, -18.6), m["tvred"], 0.3, 1))
        q.append(mark(m, arts, f"tv_{i + 1}", 2.1, (x, -0.06, -6.6)))
    for x, name in KNOBS:
        def lp(r, y, x=x):
            return geo.xz([(x + r * math.cos(math.pi * i / 12), -20.6 + r * math.sin(math.pi * i / 12)) for i in range(24)], y)

        q.append(geo.loft("wellring", [lp(9.86, 0.2), lp(9.86, 6), lp(0.5, 6)], m["tvvoid"], False, False))
        q.append(geo.loft("knob", [lp(8.6, 6), lp(8.6, 3.2), lp(5.2, -3.4), lp(3.6, -3.6), lp(3.5, -10.4), lp(3.1, -11.1), lp(2.0, -11.5), lp(0.4, -11.6)], m["tvgloss"], False, True))
        q.append(wide(m, arts, "tv_" + name, arts["tv_" + name][1] * 2.1, (x, -0.06, -6.7)))
    q.append(geo.box("deep", (5.1, 0.4, 19.1), (147.9, 5.4, -29.55), m["tvvoid"], 0))
    q.append(geo.hull("power", [(145.7, 5, -29.2), (150.1, 5, -29.2), (150.1, 5, -10.8), (145.7, 5, -10.8)],
                      [(145.7, -1.8, -28.6), (150.1, -1.8, -28.6), (150.1, 1.2, -11.2), (145.7, 1.2, -11.2)], m["tvblack"]))  # fmt: skip
    q.append(wide(m, arts, "tv_POWER", 13.4, (148.2, -0.06, -6.7)))
    seam = geo.loft("seam", [geo.xy(geo.rrect(W - 2, YB - 3, 1, 1, 0, YB / 2), z) for z in (SEAM - 1.5, SEAM + 1.5)], m["tvvoid"])
    out = [body, seam, *leaning(q)]
    for x in (-131, 131):
        for y in (4, 176):
            out.append(geo.cylinder("foot", 9.5, 0, 9.4, "z", m["tvrubber"], (x, y), 18, 0.8))
    return out


# --- back cover ------------------------------------------------------------------

EDGE1, EDGE2 = (206.0, 308.0), (318.0, 264.0)  # lower rear edges of the two sloping tops (y, z)
A1 = math.degrees(math.atan2(26, 67))
A2 = math.degrees(math.atan2(40, 104))


def on_slope(parts, edge, angle):
    """From a flat drawing (y = 0 the lower edge, z = 0 the surface) onto a sloping top."""
    for o in parts:
        geo.move(o, (0, *edge), (-angle, 0, 0))
    return parts


def cover(m, arts):
    a = [(169.6, 10), (169.6, 50), (169.6, 71), (169.6, ZK), (169.6, 322), (161, 331)]
    ya = lambda z: flank(z) - 2.0  # noqa: E731
    b = [(146, 10, 206), (142, 50, 230.5), (136.5, 71, 244), (136.5, 216, 244), (136.0, 302, 208.5), (130, 308, 206)]
    rear = [Vector((w, y, z)) for w, z, y in b]
    rear += [Vector((-p.x, p.y, p.z)) for p in reversed(rear)]
    one = geo.loft("cover", [outline(a, lambda z: 100), outline(a, lambda z: ya(z) + 2.4), rear], m["tvcase"], True, False)
    folded(one, rear)
    p = [one]
    x0, x1 = -133.0, -18.0
    geo.cut(one, [geo.box("t", (x1 - x0, 90, 34), ((x0 + x1) / 2, 180 + 45, 52), None, 0)], m["tvcase"])
    geo.cut(one, [geo.box("t", (19, 70, 26), (-122.5, 180 + 35, 80), None, 0)], m["tvcase"])
    vents = [geo.box("t", (2.7, 27, 8), (-112.3 + i * 224.6 / 41, -19.5, -4), None, 0) for i in range(42)]
    geo.cut(one, on_slope(vents, EDGE1, A1), m["tvvoid"])
    for s in (-1, 1):
        w = on_slope([geo.cylinder("t", 5.0, -6, 8, "z", None, (s * 91, -38), 16)], EDGE1, A1)
        geo.cut(one, w, m["tvsoft"])
        p += on_slope([geo.cylinder("screw", 3.2, -6, -3.4, "z", m["tvscrew"], (s * 91, -38), 12),
                       *(geo.box("cross", (u, v, 0.2), (s * 91, -38, -3.45), m["tvvoid"], 0) for u, v in ((4, 0.9), (0.9, 4)))], EDGE1, A1)  # fmt: skip
    geo.cut(one, [geo.box("t", (6.4, 12, 6.4), (-122.6, 242, 200), None, 0)], m["tvvoid"])
    geo.cut(one, [geo.cylinder("t", 4.0, 232, 260, "y", None, (-121.8, 121), 16)], m["tvvoid"])
    # second step: the box over the neck of the tube
    ra = [(108, 66, 238), (110, 74, 238), (110, 214, 232), (109, 298, 214), (104, 304, 212)]
    rb = [(80, 129, EDGE2[0]), (83.5, 133, EDGE2[0]), (83.5, 214, EDGE2[0]), (83.5, 260, EDGE2[0]), (79.5, 264, EDGE2[0])]

    def loop(q):
        r = [Vector((w, y, z)) for w, z, y in q]
        return r + [Vector((-v.x, v.y, v.z)) for v in reversed(r)]

    two = geo.loft("neck", [loop(ra), loop(rb)], m["tvcase"])
    rows = ((-106, -88.5), (-85.5, -68.0), (-65.0, -47.5), (-44.5, -26.5))
    for y0, y1 in rows:
        geo.cut(two, on_slope([geo.box("t", (2.8, y1 - y0, 8), (-62.4 + i * 5.67, (y0 + y1) / 2, -4), None, 0) for i in range(23)], EDGE2, A2), m["tvvoid"])
    geo.cut(two, [geo.box("t", (3.0, 16, 12), (x, EDGE2[0] - 2, EDGE2[1] - 5), None, 0) for x in (-10.6, 10.6)], m["tvvoid"])
    geo.cut(two, [geo.box("t", (87.4, 4, 51.4), (0.2, EDGE2[0] + 1, 161.7), None, 0)], m["tvcase"])
    geo.cut(two, [geo.box("t", (6.6, 12, 7.8), (-57, EDGE2[0], 247.8), None, 0)], m["tvvoid"])
    geo.cut(two, [geo.box("t", (95, 60, 30), (-65.5, 250, 52), None, 0)], m["tvcase"])  # cut back over the aerial recess
    under = [geo.box("t", (3.0, 30, 14), (-8 - i * 9.4, 262, 76), None, 0) for i in range(10)]
    geo.cut(two, under, m["tvvoid"])
    p.append(two)
    p.append(geo.decal("sunk", 87.2, 51.2, (0.2, EDGE2[0] - 0.95, 187.4), LEFT, (0, 0, 1), m["tvgloss"], (0, 0, 0, 0)))
    p.append(mark(m, arts, "tv_warn", 51.0, (0.2, EDGE2[0] - 0.9, 187.4), LEFT))
    for x in (102, 0, -101.5):
        p.append(geo.cylinder("screw", 3.0, 205, 211.6, "y", m["tvscrew"], (x, 15.5), 12, 0.5))
        p += [geo.box("cross", (u, 0.2, v), (x, 211.55, 15.5 - v / 2), m["tvvoid"], 0) for u, v in ((3.8, 0.8), (0.8, 3.8))]
    return p + niche(m, arts)


def niche(m, arts):
    """Aerial socket and tuning levers in the sunk field under the neck."""
    (x, y, z), _ = AERIAL
    p, y0 = [], 180.0

    def ring(r, yy, n=20):
        return geo.xz([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], yy)

    p.append(geo.cylinder("hole", 7.0, y0 - 0.6, y0 + 0.12, "y", m["tvvoid"], (x + 1.5, z + 11), 20))
    p.append(geo.cylinder("hole", 6.6, y0 - 0.6, y0 + 0.12, "y", m["tvsoft"], (x + 1.5, z + 2), 20))
    p.append(geo.loft("sleeve", [ring(5.1, y0), ring(5.1, y), ring(4.55, y), ring(4.55, y0 + 0.4)], m["tvnickel"], False, False))
    p.append(geo.cylinder("insul", 4.5, y0, y0 + 0.6, "y", m["tvtan"], (x, z), 16))
    p.append(geo.loft("contact", [ring(1.7, y0, 12), ring(1.7, y - 1, 12), ring(1.15, y - 1, 12), ring(1.15, y0 + 1, 12)], m["tvnickel"], False, False))
    p.append(geo.cylinder("screw", 3.6, y0, y0 + 1.0, "y", m["tvscrew"], (x + 1.8, z - 9.4), 14, 0.4))
    p += [geo.box("cross", (u, 0.2, v), (x + 1.8, y0 + 1.0, z - 9.4 - v / 2), m["tvvoid"], 0) for u, v in ((4.2, 0.9), (0.9, 4.2))]
    p.append(mark(m, arts, "tv_ant", 11.0, (x + 14.4, y0 + 0.08, z + 6), LEFT))
    for cx in (-55.0, -67.8, -80.6):
        for d in (-2.4, 2.4):
            p.append(geo.box("slit", (0.7, 40, 0.15), (cx + d, 210.5, 52.02), m["tvvoid"], 0))
        p.append(geo.box("lever", (3.6, 39, 0.5), (cx, 210, 52.0), m["tvblack"], 0))
        p.append(geo.cylinder("nub", 1.9, 52, 55.4, "z", m["tvblack"], (cx, 193), 12, 0.6))
    lean = Vector((0, 24.5, 40)).normalized()
    f = lambda zz: 206 + (zz - 10) * 0.6125 + 0.15  # noqa: E731
    for s, cx in (("SEARCH", -54.4), ("STORE", -76.4)):
        p.append(mark(m, arts, "tv_" + s, arts["h"]["tv_" + s], (cx, f(31), 31), LEFT, lean))
    return p


def coax_plug(m):
    """Moulded aerial plug pushed home against a socket face at y = 0."""
    p = [geo.cylinder("nose", 4.45, -5.5, 6.0, "y", m["tvnickel"], (0, 0), 16)]
    p.append(geo.cylinder("grip", 6.4, 3.4, 17.0, "y", m["tvblack"], (0, 0), 16, 0.6))
    p += [geo.cylinder("rib", 6.9, 5.4 + i * 2.6, 6.6 + i * 2.6, "y", m["tvblack"], (0, 0), 16) for i in range(4)]
    cone = [geo.xz([(r * math.cos(math.pi * i / 8), r * math.sin(math.pi * i / 8)) for i in range(16)], y) for r, y in ((5.8, 16.5), (5.4, 21), (3.0, PLUG_END))]
    return [*p, geo.loft("tail", cone, m["tvblack"])]


def aerial_lead(m):
    """The set's own thin lead from its loop aerial: out of the cover, one turn, plug hanging free."""
    p = [geo.tube("loop", [(-121.8, 236, 121), (-122.4, 248, 117), (-128, 250.5, 98), (-137, 250.5, 76), (-135, 249, 54), (-123, 248, 42), (-110, 248, 50), (-107, 250, 66),
                           (-113, 253, 84), (-122, 256, 93), (-132, 258, 87), (-134.5, 258, 78), (-128.6, 257, 71)], 1.9, m["tvlead"], 7, 4)]  # fmt: skip
    q = coax_plug(m)
    for o in q:  # facing down to the left, its lead end up, as in the photo of the rear
        geo.move(o, (-106.6, 252.0, 47.0), (90, 0, 41))
    return p + q


def mains(m, pts):
    x, y, z = CORD
    p = [geo.cylinder("grommet", 4.6, y - 3, y + 2.6, "y", m["tvblack"], (x, z), 14, 0.5)]
    return [*p, geo.tube("tvmains", [(x, y, z), (x, y + 10, z - 2), *pts], 3.3, m["tvlead"], 8, 5)]


def television(m, arts):
    glass, edge = geo.crt_face(*GLASS, RADIUS, APEX, GZ, RASTER, m["screen"], m["tube"], 12)
    p = [edge, *cabinet(m), *controls(m, arts), *cover(m, arts), *aerial_lead(m)]
    return p, glass, AERIAL


def far(m):
    k = m["tvcase"]
    lv = [(W / 2, 9), (W / 2, ZK), (W / 2, TOP - 9), (W / 2 - 9, TOP)]
    inner = [(141, GZ - 106), (143, GZ), (141, GZ + 104), (139, GZ + 106)]
    edge = [(160, 63), (160, ZK), (160, 315), (156, 319)]
    front = lambda z: -14.0 if z < 20 else 0.0  # noqa: E731
    a = [outline(inner, 12), outline([(w + 9, z + (z - GZ) * 0.12) for w, z in inner], -1), outline(edge, 13), outline(lv, front), outline(lv, flank)]
    b = [(146, 10, 208), (136.5, 216, 244), (136, 302, 208), (130, 308, 206)]
    back = [Vector((w, y, z)) for w, z, y in b]
    a.append(back + [Vector((-v.x, v.y, v.z)) for v in reversed(back)])
    c = [geo.xz(geo.rrect(w, z1 - z0, 0.1, 1, 0, (z0 + z1) / 2), y) for w, z0, z1, y in ((220, 68, 304, 225), (167, 129, 264, 318))]
    return [geo.loft("f", a, k, False, True), geo.loft("f", c, k)]


__all__ = ["AERIAL", "CORD", "PLUG_END", "RASTER", "aerial_lead", "coax_plug", "far", "mains", "materials", "television"]
