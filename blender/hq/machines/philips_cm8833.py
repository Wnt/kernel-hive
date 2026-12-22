"""Philips CM8833 (/00G), the 14 inch colour monitor photographed with the MSX2 desk set.
Origin: middle of the front edge, y back, z = 0 the underside of its plinth. Every size and its
source is in nms8250.sources.md; overall size is scaled to a width of 350 mm.

`monitor(m, prints)` gives (parts, picture). `m` needs the materials cab, steel, decal, prints,
screen and tube, and the plain colours of nms8250_art.SWATCH, which the machine merges with
commodore.swatch; `prints` is what philips_cm8833_art.monitor_prints put in the atlas:
name -> (rect, width, height). `SCART` is where the RGB lead goes in, facing +y."""

import math

import geo

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEFT, RIGHT, UP = (-1, 0, 0), (1, 0, 0), (0, 0, 1)
CZ, RADIUS, APEX = 169.0, 650.0, -9.0  # the tube: middle, radius of its glass, depth of its middle
GLASS, RASTER = (288.0, 220.0), (258.0, 193.5)
OPEN = (277.2, 208.4, 169.0)  # front edge of the surround: width, height, middle
TOP, FOOT = 296.5, 41.4  # front edge of the bezel, top and bottom
BOW = 10.0
PANEL_Y = 266.0
SCART = (-11.5, PANEL_Y - 1.0, 45.4)
FEET = ((-138, 47), (138, 47), (-135, 252), (135, 252))
TILT = math.atan2(48, 158)  # slope of the roof


def face_y(x):
    return -BOW * (1 - (x / 166) ** 2)


def glass_y(x, z):
    return geo.tube_y(x, z, 0, APEX, RADIUS)


def seam_y(z):
    return 58.2 - 20.4 * (z - 18) / 285.5


def half(y, z):
    """Half width of the rear housing: narrower to the back and to the top."""
    return 179.4 - 0.0697 * y - 0.0231 * z


def loop(w, h, r, cz, y, bow=(0, 0), n=10, seg=4, lean=0.0):
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow[0] * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow[1] * (1 - (2 * x / w) ** 2), z)
        x *= 1 - lean * z
        out.append(Vector((x, y(x, z + cz) if callable(y) else y, z + cz)))
    return out


def put(m, prints, name, at, right=RIGHT, up=UP, scale=1.0, mat="decal"):
    r, w, h = prints[name]
    return geo.decal("d_" + name, w * scale, h * scale, at, right, up, m[mat], r)


def curved(m, prints, name, x, z, fn, off=0.12):
    """A print on the bowed front; fn(x) is the surface's depth."""
    r, w, h = prints[name]
    return geo.wrap_decal("d_" + name, lambda u, v: Vector((x + u * w, fn(x + u * w) - off, z + v * h)), m["decal"], r, max(1, round(w / 12)), 1)


def monitor(m, prints):
    parts = [*bezel(m, prints), *strip(m, prints), housing(m), *grille_bars(m), *neck(m, prints), *plinth(m, prints), *rear(m, prints), *sides(m)]
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], corner=9)
    return [*parts, edge], screen


def bezel(m, prints, n=10, seg=4):
    cz, h = (TOP + FOOT) / 2, TOP - FOOT
    w = 2 * 163.4
    skin = lambda d: lambda x, z: face_y(x) + d  # noqa: E731
    lean = -0.00012
    back = [Vector((math.copysign(175.4 - 0.0195 * (v.z - 18), v.x) if abs(v.x) > 158 else v.x * 1.05, 0, 0)) for v in loop(w, h, 4, cz, 0, n=n, seg=seg)]
    ring0 = loop(w, h, 4, cz, 0, n=n, seg=seg)
    seam = []
    for v, b in zip(ring0, back, strict=True):
        t = (v.z - FOOT) / h
        z = 18 + t * 285.5
        seam.append(Vector((b.x, seam_y(z) - 0.7, z)))
    inner = [Vector((v.x * 0.97, v.y - 1.5, CZ + (v.z - CZ) * 0.97)) for v in seam]
    gap = [[Vector((v.x * 0.9965, v.y + d, CZ + (v.z - CZ) * 0.9965)) for v in seam] for d in (-1.0, 2.0)]
    ow, oh, oz = OPEN
    lip = lambda d: lambda x, z: glass_y(x, z - CZ) + d  # noqa: E731
    rings = [inner, seam, loop(w, h, 4, cz, skin(4.5), n=n, seg=seg, lean=lean), loop(w - 1.2, h - 1.2, 3.6, cz, skin(1.6), n=n, seg=seg, lean=lean),
             loop(w - 4.4, h - 4.4, 3, cz, skin(0.2), n=n, seg=seg, lean=lean), loop(ow + 3.2, oh + 3.2, 5.5, oz, skin(0), n=n, seg=seg),
             loop(ow + 1.0, oh + 1.0, 5, oz, skin(0.5), n=n, seg=seg), loop(ow, oh, 4.6, oz, skin(1.7), n=n, seg=seg),
             loop(264, 193.6, 5, CZ, lip(-1.6), (4.2, 4.6), n, seg), loop(262.6, 192.2, 4.6, CZ, lip(-0.4), (4.2, 4.6), n, seg),
             loop(264, 193.6, 5, CZ, lip(2.5), (4.2, 4.6), n, seg)]  # fmt: skip
    ob = geo.loft("bezel", rings, m["cab"], False, False)
    geo.shade(ob, math.radians(30))
    # dark gasket line between glass and surround
    ring = [loop(263.4, 193.0, 5, CZ, lip(-0.55), (4.2, 4.6), n, seg), loop(260.6, 190.2, 4.2, CZ, lip(-0.25), (4.2, 4.6), n, seg)]
    gasket = geo.loft("gasket", ring, m["rubber"], False, False)
    return [ob, gasket, geo.loft("seam", gap, m["void"], False, False), curved(m, prints, "philips_mon", 0.6, 53.0, face_y)]


def strip_y(x):
    return face_y(x) + 2.2


def strip(m, prints):
    """Control strip under the bezel: five thumb wheels, two round buttons, lamp and mains button."""
    x0, z0, z1 = 160.6, 26.0, 42.0
    xs = [-x0 + 2 * x0 * i / 16 for i in range(17)]
    plan = [(x, strip_y(x)) for x in xs] + [(x0 + 2.5, 45), (-x0 - 2.5, 45)]
    low = [(x, strip_y(x) + 1.2) for x in xs] + [(x0 + 2.5, 45), (-x0 - 2.5, 45)]
    ob = geo.loft("strip", [geo.xy(low, z0), geo.xy(plan, z0 + 1.0), geo.xy(plan, z1)], m["cab"])
    p = [ob]
    # the strip's printed frame line, a hair in front of it
    line = [(x, strip_y(x) - 0.08) for x in [-158.4 + 316.8 * i / 16 for i in range(17)]]
    for z in (27.6,):
        q = [Vector((x, y, z)) for x, y in line] + [Vector((x, y, z + 0.28)) for x, y in reversed(line)]
        bm = geo.loft("frameline", [q[:17], list(reversed(q[17:]))], m["knob"], False, False)
        p.append(bm)
    for x, name, dz in ((-41.4, "m_shift", 0), (-19.6, "m_sun", 0), (2.3, "m_half", 0), (24.2, "m_dots", 0), (46.0, "m_vol", -0.6)):
        p.append(curved(m, prints, name, x, 31.4 + dz, strip_y))
        y = strip_y(x) + 9.2
        w = geo.cylinder("wheel", 11.2, 25.4, 27.6, "z", m["olive"], (x + 2.2, y), 22)
        geo.cut(ob, [geo.box("t", (17.5, 14, 3.6), (x + 2.2, strip_y(x) + 6.4, 24.8), None, 0)], m["void"])
        p.append(w)
    for x in (82.8, 93.8):
        y = strip_y(x)
        geo.cut(ob, [geo.cylinder("t", 4.1, y - 4, y + 5, "y", None, (x, 34.4), 24)], m["void"])
        dome = [geo.xz([(x + q * math.cos(2 * math.pi * i / 20), 34.4 + q * math.sin(2 * math.pi * i / 20)) for i in range(20)], y + d)
                for q, d in ((3.7, 4), (3.7, -2.0), (3.3, -3.1), (2.2, -3.9), (0.9, -4.2))]  # fmt: skip
        b = geo.loft("button", dome, m["olive"])
        geo.shade(b, math.radians(60))
        p.append(b)
    for n, x, z in (("m_in2", 78.0, 39.4), ("m_in1", 77.0, 29.7), ("m_rgb", 93.8, 39.7), ("m_out", 101.6, 39.3), ("m_green", 93.0, 29.5), ("m_in", 101.4, 29.6),
                    ("m_power", 141.6, 34.2)):  # fmt: skip
        p.append(curved(m, prints, n, x, z, strip_y))
    x = 109.2
    p.append(geo.cylinder("lamp", 0.95, strip_y(x) - 0.5, strip_y(x) + 2, "y", m["lampgreen"], (x, 34.4), 14, 0.2))
    x, y = 126.4, strip_y(126.4)
    geo.cut(ob, [geo.prism("t", geo.rrect(22.4, 9.6, 4.7, 5, x, 34.4), "y", y - 5, y + 6, None)], m["void"])
    k = [geo.xz(geo.rrect(21.6 - i, 8.6 - i, (8.6 - i) / 2 - 0.05, 5, x, 34.0), y + d) for i, d in ((0, 5), (0, -4.6), (0.8, -5.8), (2.4, -6.4))]
    b = geo.loft("mains", k, m["olive"])
    geo.shade(b, math.radians(50))
    p.append(b)
    p.append(put(m, prints, "m_personal", (-133.4, strip_y(-133.4) - 1.0, 35.0), (1, -0.096, 0)))
    p[-1].data.transform(_shift(0, 0.75, 0))
    p.append(curved(m, prints, "cubes", -108.6, 34.6, strip_y))
    return p


def _shift(x, y, z):
    from mathutils import Matrix

    return Matrix.Translation(Vector((x, y, z)))


PROFILE = [(58.8, 18), (288, 14.5), (313, 36), (299.5, 234.5), (296.5, 238.2), (144, 284.2), (141, 285.6), (136.2, 299.0), (134, 301), (38.4, 303.5)]


def housing(m):
    """Rear housing with its vent bands, hand holes, side grilles and the recess for the connectors."""
    rows = []
    for i, adv in geo.edge_arc(3.0, 3):
        c = (170, 160)
        pts = []
        for y, z in PROFILE:
            ln = math.hypot(y - c[0], z - c[1])
            k = 1 - i / ln if y > 60 else 1
            pts.append((c[0] + (y - c[0]) * k, c[1] + (z - c[1]) * (1 - i / ln)))
        rows.append((adv, pts))
    seq = [(-1, a, p) for a, p in rows] + [(1, a, p) for a, p in reversed(rows)]
    ob = geo.loft("housing", [[Vector((s * (half(y, z) - a), y, z)) for y, z in p] for s, a, p in seq], m["cab"])
    tools = [slot(x, [(272, 3), (300.2, 3)], 14) for x in band(55)]
    geo.cut(ob, tools, m["void"])
    geo.cut(ob, [front_slot(x, abs(x) < 108) for x in band(56)], m["void"])
    for s in (-1, 1):
        geo.cut(ob, [geo.box("t", (22, 15, 11), (s * 121, 135, 286.4), None, 0)], m["cab"])
        tools = []
        for i in range(16):  # as deep all the way as the wall tapers, and open round the rear corner
            z = 92.5 + 4.6 * i
            w = lambda y, z=z: half(y, z)  # noqa: E731
            pts = [(w(163) + 4, 163), (w(163) - 2.6, 163), (w(285) - 2.6, 285), (w(300) - 5.0, 300), (w(300) - 5.0, 322), (w(322) + 6, 322)]
            tools.append(geo.prism("t", [(s * a, b) for a, b in pts], "z", z, z + 2.5, None))
        geo.cut(ob, tools, m["cab"])
    geo.cut(ob, [geo.prism("t", [(PANEL_Y, 5), (PANEL_Y, 68.4), (330, 80), (330, 5)], "x", -145.5, 145.5, None)], m["cab"])
    # room for the sockets behind the connector panel
    geo.cut(ob, [geo.box("t", (280, 18, 33.0), (1.9, PANEL_Y - 7.5, 32.5), None, 0)], m["void"])
    return ob


def band(n, pitch=4.72):
    return [(i - (n - 1) / 2) * pitch for i in range(n)]


def roof(y):
    return 238.2 + (296.5 - y) * math.tan(TILT) * 0.995


def slot(x, run, drop):
    """Cutter of one slot that folds over the rear edge of the roof."""
    y0 = run[0][0]
    d = 4.5
    pts = [(y0, roof(y0) + 3), (y0, roof(y0) - d), (294.6, roof(294.6) - d - 0.5), (295.0, 236 - drop), (308, 236 - drop), (308, 246), (299, 246)]
    return geo.prism("t", pts, "x", x - 1.05, x + 1.05, None)


def front_slot(x, high):
    y1 = 173
    z = 293 if high else 300
    pts = [(135.5 if high else 144.0, z), (150, z), (y1, roof(y1) + 6), (y1, roof(y1) - 4.5), (140 if high else 144.0, roof(140) - 5.5), (135.5 if high else 143.9, roof(140) - 5.5)]
    return geo.prism("t", pts, "x", x - 1.05, x + 1.05, None)


def grille_bars(m):
    """Bars across the slots, sunk under the ribs, so that each slot shows as a row of holes."""
    out = []
    for y in (151, 159, 167, 279, 287):
        z = roof(y) - 1.3
        out.append(geo.box("bar", (263, 2.6, 2.2), (0, y, z - 2.2), m["cab"], 0))
    out.append(geo.box("bar", (263, 2.2, 2.4), (0, 297.0, 229.6), m["cab"], 0))
    out.append(geo.box("bar", (226, 2.2, 2.2), (0, 139.8, 282.8), m["cab"], 0))
    return out


def neck(m, prints):
    """The box over the neck of the tube."""
    front = [(-85.5, 296, 80.5), (85.5, 296, 80.5), (82.5, 291, 218.7), (-82.5, 291, 218.7)]
    back = [(-73, 359, 94), (73, 359, 94), (73, 352.7, 201.3), (-73, 352.7, 201.3)]
    ob = geo.hull("neckbox", front, back, m["cab"], 3.0, 2)
    lean = (359 - 352.7) / (201.3 - 94)
    fy = lambda z: 359 - (z - 94) * lean  # noqa: E731
    tools = []
    for x in band(25, 4.75):  # top, folding on to the rear face
        pts = [(318, 222), (318, 209.6), (349.5, 197.6), (349.5, 186), (362, 186), (362, 222)]
        tools.append(geo.prism("t", pts, "x", x - 1.2, x + 1.2, None))
    geo.cut(ob, tools, m["void"])
    tools = [geo.prism("t", [(313, 74), (313, 88.4), (351, 97.4), (351, 100), (366, 100), (366, 74)], "x", x - 1.1, x + 1.1, None) for x in band(22, 5.3)]
    geo.cut(ob, tools, m["void"])
    for s in (-1, 1):
        tools = []
        for i in range(15):
            z = 104 + 5.3 * i
            y0, y1 = 296 - (z - 80.5) * 0.0362, fy(z)
            x0 = 85.5 - (z - 80.5) * 0.0217
            w = lambda y, x0=x0, y0=y0, y1=y1: x0 + (73 - x0) * (y - y0) / (y1 - y0)  # noqa: E731
            pts = [(w(313) + 4, 313), (w(313) - 2.4, 313), (w(y1 - 8) - 2.4, y1 - 8), (68.4, y1 - 3), (68.4, y1 + 5), (84, y1 + 5)]
            tools.append(geo.prism("t", [(s * a, b) for a, b in pts], "z", z, z + 2.4, None))
        geo.cut(ob, tools, m["cab"])
    p = [ob]
    for s in (-1, 1):  # two square holes at the foot of the box
        p.append(geo.box("notch", (13, 1.2, 4.4), (s * 71, 297.6, 80.2), m["void"], 0))
    for y in (324, 331, 338, 345):
        z = 218.7 - (y - 291) * (17.4 / 61.7) - 1.4
        p.append(geo.box("bar", (118, 2.4, 2.0), (0, y, z - 2.0), m["cab"], 0))
    p.append(geo.box("bar", (118, 2.2, 2.2), (0, 351.0, 191.6), m["cab"], 0))
    up = (0, -lean, 1)
    for n, x, z, k in (("approval", 0.5, 158.8, 0.72), ("rating_mon", -1.6, 120.4, 0.655)):
        p.append(put(m, prints, n, (x, fy(z) + 0.12, z), LEFT, up, k, "prints"))
    return p


def plinth(m, prints):
    """Base with its side rails; the rear opens under the connector panel."""
    b = [(-150, 26.5), (150, 26.5), (150, 265), (-150, 265)]
    t = [(-153, 24.5), (153, 24.5), (153, 267), (-153, 267)]
    ob = geo.loft("plinth", [geo.xy(b, 0), geo.xy(t, 24)], m["cab"])
    geo.bevel(ob, 1.6, 2)
    c = m["cab"]
    geo.cut(ob, [geo.prism("t", [(-118, 174), (118, 174), (118, 300), (-118, 300)], "z", -9, 12, None)], c)
    geo.cut(ob, [geo.prism("t", [(-141, 32), (141, 32), (141, 168), (-141, 168)], "z", -9, 10, None)], c)
    geo.cut(ob, [geo.box("t", (26, 82, 19), (s * 134, 221, -9), None, 0) for s in (-1, 1)], c)
    r, w, h = prints["m_cm"]
    p = [ob, geo.decal("d_cm", w * 1.14, h, (108.0, 25.58, 9.2), RIGHT, (0, -0.083, 1), m["decal"], r)]
    for x, y in FEET:
        p.append(geo.cylinder("foot", 7.5, -1.6, 11, "z", m["bone"], (x, y), 14))
    # groups of slots: middle, how many; +x is on the left in the photograph of the underside
    front = {150: ((86, 5), (32, 9), (-42, 9)), 128: ((86, 5), (32, 9), (-42, 9), (-98, 4)), 108: ((32, 9), (-42, 9), (-98, 4)), 62: ((62, 3), (-66, 3))}
    back = {246: ((100, 2), (66, 3), (36, 5), (0, 5), (-38, 5), (-76, 6), (-107, 4)), 222: ((66, 3), (36, 5), (-4, 3), (-38, 5), (-70, 3), (-108, 2)),
            198: ((100, 2), (84, 3), (66, 3), (36, 5), (-38, 5), (-70, 3), (-91, 3), (-109, 2))}  # fmt: skip
    for rows, z in ((front, 9.9), (back, 11.9)):
        for y, groups in rows.items():
            for cx, n in groups:
                p += [_flat("vent", 2.4, 11, (cx + (i - (n - 1) / 2) * 5.4, y, z), "z-", m["void"]) for i in range(n)]
    for y in (222, 200):
        for cx, n in ((134, 3), (-134, 4)):
            p += [_flat("vent", 2.4, 11, (cx + (i - (n - 1) / 2) * 5.4, y, 9.9), "z-", m["void"]) for i in range(n)]
    # ribs, and the wire-like tilting stand folded flat between them
    for y in (139, 118):
        p.append(geo.box("rib", (230, 2, 4), (0, y, 6.5), c, 0))
    for x in (62, -5, -78):
        p.append(geo.box("rib", (2, 118, 2), (x, 109, 8.5), c, 0))
    stand = [(-114, 40), (-90, 40), (-90, 74), (-84, 80), (84, 80), (90, 74), (90, 40), (114, 40), (114, 104), (86, 104), (78, 94), (-78, 94), (-86, 104), (-114, 104)]
    p.append(geo.prism("stand", stand, "z", 3.5, 7.0, m["greyjack"], 0.5, 1))
    for q in ((168, 2, 6, 0, 68), (2, 28, 6, 83, 54), (2, 28, 6, -83, 54)):
        p.append(geo.box("rib", q[:3], (q[3], q[4], 4.5), c, 0))
    for x in (-104, 104):
        p.append(geo.cylinder("screw", 3.2, -0.6, 1.2, "z", m["steel"], (x, 171), 14, 0.3))
    # cord clip
    p.append(geo.box("clip", (28, 12, 3), (92, 248, 4.0), c, 1, 2))
    p.append(geo.cylinder("clip", 6, 3, 12, "z", c, (90, 226), 16))
    return p


def sides(m):
    x = -half(262, 99) + 0.6
    return [geo.cylinder("jack", 3.6, x - 1.2, x + 3, "x", m["steel"], (262, 99), 20, 0.4), geo.cylinder("bore", 1.8, x - 1.3, x, "x", m["void"], (262, 99), 14)]


def _flat(name, w, h, at, way, mat):
    """One rectangle, w along x: seen from behind ("y+") or from below ("z-")."""
    x, y, z = at
    s = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    pts = [(x + a * w / 2, y, z + b * h / 2) if way == "y+" else (x + a * w / 2, y + b * h / 2, z) for a, b in s]
    return geo.face(name, pts, (0, 1, 0) if way == "y+" else (0, 0, -1), mat)


def circle(x, z, r, y, n=24):
    return geo.xz([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def scart(m, x, z, y, body="black", slot="void"):
    """SCART socket with its face at depth y, looking to +y: shell, sunk face, 10 and 11 contacts.
    Seen from behind, the slanted end is on the left (+x)."""

    def shape(g, r=1.6):
        w, h = 47.4 - 2 * g, 17.0 - 2 * g
        raw = [(-w / 2, -h / 2), (w / 2 - 4.6 + g * 0.2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        out = []
        for i, p in enumerate(raw):
            a, b = Vector(raw[i - 1]), Vector(raw[(i + 1) % 4])
            c = Vector(p)
            for q in (c + (a - c).normalized() * r, c + (a - c).normalized() * r * 0.29 + (b - c).normalized() * r * 0.29, c + (b - c).normalized() * r):
                out.append((x + q.x, z + q.y))
        return out

    p = [geo.loft("scart", [geo.xz(shape(0), y - 12), geo.xz(shape(0), y - 0.4), geo.xz(shape(0.4), y), geo.xz(shape(1.5, 1.2), y), geo.xz(shape(1.6, 1.1), y - 1.6)],
                  m[body], True, True)]  # fmt: skip
    groove = geo.loft("groove", [geo.xz(shape(1.6, 1.1), y - 1.54), geo.xz(shape(2.5, 0.9), y - 1.54)], m[slot], False, False)
    p.append(groove)
    for k in range(21):
        top = k < 10
        px, pz = x + 1.0 + ((k - 4.5) if top else (k - 15)) * 3.81, z + (2.6 if top else -2.6)
        p.append(_flat("contact", 0.7, 3.0, (px, y - 1.48, pz), "y+", m["contact"]))
        p.append(_flat("contact", 2.3, 3.4, (px, y - 1.52, pz), "y+", m[slot]))
    return p


def phono(m, x, z, y, core="greyjack", depth=6.0, reach=1.0):
    """Phono socket in a round hole: coloured collar with its bore, metal sleeve behind."""
    r = lambda q, d: circle(x, z, q, y + d, 18)  # noqa: E731
    return [geo.loft("sleeve", [r(4.5, -depth), r(4.5, reach - 0.9), r(3.6, reach - 0.9)], m["steel"], False, False),
            geo.loft("phono", [r(3.6, -1), r(3.6, reach - 0.3), r(3.3, reach), r(1.8, reach), r(1.8, reach - 3)], m[core], False, True),
            geo.cylinder("bore", 1.75, y + reach - 4, y + reach - 2.7, "y", m["void"], (x, z), 12)]  # fmt: skip


def din8(m, x, z, y, r=7.4):
    """8 pin DIN socket: seven contacts round one in the middle, key at the top."""
    c = lambda q, d: circle(x, z, q, y + d, 26)  # noqa: E731
    o = [geo.loft("din", [c(r + 0.9, -6), c(r + 0.9, 0), c(r, 0.5), c(r - 0.4, 0.5), c(r - 0.4, -1.4)], m["drive"], False, True)]
    pts = [(4.6 * math.cos(math.radians(90 + 41 + 46.3 * i)), 4.6 * math.sin(math.radians(90 + 41 + 46.3 * i))) for i in range(7)] + [(0, 0)]
    for px, pz in pts:
        a = math.atan2(pz, px)
        u, v = (math.cos(a) * 1.5, math.sin(a) * 1.5), (-math.sin(a) * 0.6, math.cos(a) * 0.6)
        o.append(geo.face("contact", [(x + px + 0.55 * math.cos(k), y - 1.3, z + pz + 0.55 * math.sin(k)) for k in (0, 1.57, 3.14, 4.71)], (0, 1, 0), m["contact"]))
        q = [(x + px + s * u[0] + t * v[0], y - 1.33, z + pz + s * u[1] + t * v[1]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o.append(geo.face("contact", q, (0, 1, 0), m["void"]))
    o.append(geo.box("key", (3.0, 0.3, 2.2), (x, y - 1.42, z + r - 2.5), m["void"], 0))
    return o


def rear(m, prints):
    """Everything on the sunk connector panel. Seen from behind +x is on the left."""
    y = PANEL_Y
    panel = geo.prism("panel", geo.rrect(286, 36.4, 2, 3, 1.9, 49.0), "y", y - 1, y + 0.8, m["cab"], 0.3, 1)
    f = y + 0.8
    round_ = lambda r, x, z: geo.cylinder("t", r, y - 7, y + 4, "y", None, (x, z), 26)  # noqa: E731
    holes = [round_(6.9, 95.3, 45.4), round_(6.9, 79.5, 45.4), round_(10.0, 54.5, 46.6), round_(5.0, -73.3, 48), round_(5.0, -91.6, 48), round_(5.0, -126.3, 48),
             geo.box("t", (8.6, 9, 9.2), (108.4, y, 36.8), None, 0), geo.box("t", (8.0, 9, 9.2), (-54.8, y, 37.6), None, 0)]  # fmt: skip
    well = []
    back = geo.box("panelback", (270, 3, 30), (0, y - 7.5, 31), m["void"], 0)
    tools = [geo.prism("t", geo.rrect(55.6, 21.0, 3, 3, -11.5, 45.2), "y", y - 5.4, y + 4, None)]
    geo.cut(panel, holes, m["cab"])
    for hr, hx, hz in ((6.9, 95.3, 45.4), (6.9, 79.5, 45.4), (10.0, 54.5, 46.6)):  # moulded wells round the sockets
        w = lambda d, q=hr, hx=hx, hz=hz: circle(hx, hz, q, y + d, 26)  # noqa: E731
        back_ = geo.loft("well", [w(0.6), w(-5.5)], m["cab"], False, True)
        for f_ in back_.data.polygons:
            f_.flip()
        well.append(back_)
    geo.cut(panel, tools, m["cab"])
    p = [panel, back, *well]
    p.append(geo.prism("scartframe", geo.rrect(56, 21.4, 3, 3, -11.5, 45.2), "y", y - 6, y - 3.4, m["cab"], 0))
    p += scart(m, SCART[0], SCART[2], SCART[1], "drive")
    for x in (95.3, 79.5):
        p += phono(m, x, 45.4, f - 1.6, "knob", depth=3.6)
        p.append(geo.cylinder("core", 3.0, f - 3, f - 0.45, "y", m["black"], (x, 45.4), 16))
        p.append(geo.cylinder("bore", 1.7, f - 1, f - 0.4, "y", m["void"], (x, 45.4), 12))
    p += din8(m, 54.5, 46.6, f - 1.8)
    for x, w, z, ln in ((108.4, 7.8, 41.4, 7.0), (-54.8, 7.2, 42.2, 2.6)):
        p.append(geo.box("push", (w, ln + 5, 8.4), (x, f + (ln - 5) / 2, z - 4.2), m["black"], 0.5, 1))
    for x, a in ((-73.3, 25), (-91.6, -40), (-126.3, 70)):
        ring = lambda r, d, x=x: [Vector((x + r * (1 - 0.05 * (i % 2)) * math.cos(math.pi * i / 14), f + d, 48 + r * (1 - 0.05 * (i % 2)) * math.sin(math.pi * i / 14))) for i in range(28)]  # noqa: E731, E501
        p.append(geo.loft("knob", [ring(3.6, -5), ring(3.6, 9.4), ring(3.2, 10)], m["knob"], False, True))
        s = geo.box("slit", (6.0, 0.3, 1.1), (x, f + 10.0, 47.45), m["void"], 0)
        p.append(geo.move(s, rot=(0, a, 0), about=(x, f, 48)))
    g = f + 0.08
    for n, x, z in (("e_status", 107.6, 49.4), ("e_rgb", 105.4, 34.0), ("e_cvbs", 95.0, 34.0), ("e_audio", 78.4, 34.0), ("e_ttl", 54.6, 34.0), ("e_vcr", -54.4, 49.8),
                    ("e_vh", -72.6, 37.6), ("e_vc", -91.0, 37.6), ("e_hw", -125.6, 37.8), ("e_tv", 95.6, 57.6), ("e_note", 79.6, 57.4), ("e_tvh", -73.4, 59.6),
                    ("e_tvc", -91.8, 60.0), ("e_tvw", -127.0, 59.6)):  # fmt: skip
        p.append(put(m, prints, n, (x, g, z), LEFT))
    p.append(put(m, prints, "s_in1", (87.0, g + 0.06, 64.2), LEFT, UP, 0.9, "prints"))
    p.append(put(m, prints, "s_in2", (24.8, g + 0.06, 64.0), LEFT, UP, 1.0, "prints"))
    return p


def far(m):
    c = m["cab"]
    prof = [(5, 30), (58, 18), (288, 14.5), (313, 36), (298, 236), (141, 285), (135, 301), (38, 303.5), (5, 296)]
    wide = lambda y, z: 163 if y < 10 else half(y, z) - 0.4  # noqa: E731
    body = geo.loft("f", [[Vector((s * wide(y, z), y, z)) for y, z in prof] for s in (-1, 1)], c)
    # 0.4 behind the panel: in its plane, tint_ground steps over both and finds the dark behind them
    geo.cut(body, [geo.prism("t", [(PANEL_Y + 0.4, 5), (PANEL_Y + 0.4, 68.4), (330, 80), (330, 5)], "x", -145.5, 145.5, None)], c)
    base = geo.box("f", (304, 240, 26), (0, 146.5, 0), c, 0)
    ow, oh, oz = OPEN
    fy = lambda x, z: face_y(x)  # noqa: E731
    lip = lambda x, z: glass_y(x, z - CZ) - 0.8  # noqa: E731
    front = geo.loft("f", [loop(326, 270, 3, 161.5, 5, n=4, seg=1), loop(326, 270, 3, 161.5, fy, n=4, seg=1), loop(ow, oh, 4, oz, fy, n=4, seg=1),
                           loop(263, 192, 4, CZ, lip, (4, 4), 4, 1)], c, False, False)  # fmt: skip
    neckbox = geo.hull("f", [(-85, 296, 80), (85, 296, 80), (82, 291, 218), (-82, 291, 218)], [(-73, 359, 94), (73, 359, 94), (73, 353, 201), (-73, 353, 201)], c)
    # keep the solid body behind the glass
    geo.cut(body, [geo.box("t", (286, 60, 216), (0, 8, 61), None, 0)], c)
    return [body, base, front, neckbox]
