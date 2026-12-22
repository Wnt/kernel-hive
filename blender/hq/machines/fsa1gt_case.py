"""Panasonic FS-A1GT: the mouldings of the case. Millimetres in the frame of the machine: x = 0 the middle, front -y,
z = 0 the desk. Section points are (depth, height) with depth growing to the rear. Sources: fsa1gt.sources.md.

The deck slopes 7.5 degrees. What lies on it is drawn flat (y = 0 between the W and the A row, z = 0 the deck) and
laid on it with `on_deck`; what sits on the dark front strip is drawn flat too (x, height on the strip, distance out)
and laid on it with `on_strip`.
"""

import math

import geo
from commodore import rounded
from machines import fsa1gt_art as prints
from parts import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

TILT, LIFT = 7.5, 27.0
C, S = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
HALF, HUMP = 200.5, 209.0  # half widths: deck, front hump
LEFT, RIGHT, PLATE = -205.0, 201.0, 207.0  # rear block and the plate round the disk drive
RIM = 8.0  # lower edge of the upper mouldings
STRIP0, STRIP1 = (88.3, 51.4), (95.6, 82.4)  # lower and upper edge of the dark strip
STRIP_A = math.degrees(math.atan2(STRIP1[1] - STRIP0[1], STRIP1[0] - STRIP0[0]))
GAP0, PITCH, GAP_W = -172.6, 15.0, 4.7  # comb: 24 gaps
DOOR = (-103.4, 15.8, 151.6, 182.4)
UP, FLAT = (0, S, C), (0, C, S)


def on_deck(parts):
    for o in parts:
        geo.move(o, (0, 0, LIFT), (TILT, 0, 0))
    return parts


def deck_z(y):
    """Height of the deck over the desk at y (front negative)."""
    return LIFT + y * S / C


def on_strip(parts):
    for o in parts:
        geo.move(o, (0, *STRIP0), (STRIP_A, 0, 0))
    return parts


def offset(p, d):
    """Closed (a, b) polygon moved inwards by d: works for the gentle corners here."""
    n, out = len(p), []
    area = sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = (Vector(b) - Vector(a)).normalized(), (Vector(c) - Vector(b)).normalized()
        nu, nv = Vector((-u.y, u.x)) * s, Vector((-v.y, v.x)) * s
        m = (nu + nv).normalized()
        out.append(tuple(Vector(b) + m * d / max(m.dot(nu), 0.5)))
    return out


def shrink(p, d):
    """The section drawn in by about d at its rim: scaling keeps narrow grooves from crossing themselves."""
    a0, a1 = min(q[0] for q in p), max(q[0] for q in p)
    b0, b1 = min(q[1] for q in p), max(q[1] for q in p)
    ca, cb, ka, kb = (a0 + a1) / 2, (b0 + b1) / 2, 1 - 2 * d / (a1 - a0), 1 - 2 * d / (b1 - b0)
    return [(ca + (a - ca) * ka, cb + (b - cb) * kb) for a, b in p]


def run(name, section, stations, mat, cap=True):
    """Moulding along x: section(x) gives the polygon, stations are (x, inset)."""
    return geo.loft(name, [geo.yz(shrink(section(x), i) if i else section(x), x) for x, i in stations], mat, cap, cap)


def prism(section, x0, x1):
    return geo.prism("t", section, "x", x0, x1, None)


def box(x0, x1, y0, y1, z0, z1):
    return geo.box("t", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


# --- keyboard deck ----------------------------------------------------------------------------

FRONT, BACK = -84.0, 93.0


def low(z):
    """The level height z, as a height over the sloping deck (flat drawing)."""
    return lambda x, y: (z - LIFT - y * S) / C


def deck_loop(i, z, r=22.0, back=0.0):
    return geo.xy(geo.rrect(2 * (HALF - i), BACK - FRONT - i - back, (max(r - i, 1), 0.3, 0.3, max(r - i, 1)), 7, 0, (FRONT + i + BACK - back) / 2), z)


def wells():
    """Openings of the deck for the keys, flat. The badge fills the corner left of CAPS."""
    u = prints.U
    x0, y0 = prints.KEY0
    a, b, g = x0 - 0.8, x0 + 15 * u + 0.8, 0.8
    y1, y2, y3 = y0 - g, y0 + 4 * u + g, y0 + 5 * u + g
    c = x0 + 2.25 * u - g
    main = [(a, -y1), (a, -y2), (c, -y2), (c, -y3), (b, -y3), (b, -y1)]
    out = [geo.prism("t", main, "z", -9, 4, None)]
    for i, j in ((0, 4), (5, 6), (7, 9)):
        p, q = prints.FN_X[i] - 0.7, prints.FN_X[j] + prints.FN_W + 0.7
        out.append(geo.prism("t", [(p, 59.0), (q, 59.0), (q, 73.2), (p, 73.2)], "z", -9, 4, None))
    px, py = x0 + prints.PAD_AT[0] * u, y0 + prints.PAD_AT[1] * u
    out.append(geo.prism("t", geo.rrect(4 * u + 1.8, 4 * u + 1.8, 1.0, 2, px + 2 * u, -(py + 2 * u)), "z", -9, 4, None))
    e = 0.7
    ring = [(108.4, 20.4), (132.4, 20.4), (132.4, 10.2), (160.0, 10.2), (160.0, 20.4), (182.8, 20.4), (182.8, 46.6), (159.2, 46.6), (159.2, 58.2), (131.4, 58.2), (131.4, 46.6), (108.4, 46.6)]
    t = geo.prism("t", offset([(x, -y) for x, y in ring], -e + 0.5), "z", -9, 4, None)
    out.append(t)
    return out


def deck(m):
    loops = [deck_loop(0.6, low(RIM)), deck_loop(0, low(RIM + 1))]
    loops += [deck_loop(3.2 - 3.2 * math.cos(a) if a else 0, lambda x, y, a=a: -3.2 + 3.2 * math.sin(a)) for a in (0, 0.4, 0.8, 1.2, math.pi / 2)]
    ob = geo.loft("deck", loops, m["case"])
    inner = [deck_loop(2.5, low(RIM - 6), back=-6), deck_loop(2.5, lambda x, y: -4.4, back=-6), deck_loop(4.4, lambda x, y: -2.5, back=-6)]
    geo.cut(ob, [geo.loft("t", inner, None)], m["case"])
    for w in wells():
        geo.cut(ob, [w], m["case"])
    side = [box(HALF - 6, HALF + 4, y - 16.6, y + 16.6, LIFT - 16.8, LIFT - 4.4) for y in JOY]
    for t in side:  # drawn in the frame of the machine, so turned back
        geo.move(t, (0, 0, -LIFT))
        geo.move(t, (0, 0, 0), (-TILT, 0, 0))
    geo.cut(ob, side, m["case"])
    geo.shade(ob, math.radians(32))
    p = [ob, geo.box("fill_plate", (366, 134, 1.0), (0, 11.5, -8.8), m["void"], 0)]
    # shallow groove round the keyboard, as printed line
    x0, x1, y0 = -186.6, 108.2, 77.2
    for a, b, c, d in ((x0, x1 - 2, y0, y0 + 0.5), (x0, x0 + 0.5, 48.6, y0), (x1, x1 + 0.5, 48.6, y0 - 2)):
        p.append(geo.decal("line", b - a, d - c, ((a + b) / 2, (c + d) / 2, 0.05), (1, 0, 0), (0, 1, 0), m["groove"], (0, 0, 0, 0)))
    p.append(geo.decal("line", 2.9, 0.5, (x1 - 0.75, y0 - 0.75, 0.05), (1, -1, 0), (1, 1, 0), m["groove"], (0, 0, 0, 0)))
    return on_deck(p)


def deck_marks(m, arts):
    r, u = (1, 0, 0), (0, 1, 0)
    p = [rounded(m, arts, "badge", 44.4, 17.7, 0.5, (-164.4, -38.5, 0.12), r, u)]
    p.append(mark(m, arts, "panasonic", arts["h"]["panasonic"], (-1.3, -63.4, 0.1), r, u))
    p.append(mark(m, arts, "notice", 29.5, (-90.4, -64.0, 0.1), r, u))
    for n, (x, k, cw) in prints.TABLES.items():
        p.append(mark(m, arts, n, 11.0, (x + (k * cw + 0.4) / 2 - 0.2, 83.9, 0.08), r, u))
    return on_deck(p)


# --- hump over the deck ------------------------------------------------------------------------


def fall(x):
    return max(0.0, (abs(x) - 165.0) / 44.0) ** 2.2


def lip(x):
    d = fall(x)
    return (101.6 + 4.0 * d, 85.9 - 12.4 * d)


def hump_section(x):
    d = fall(x)
    ly, lz = lip(x)
    # cheeks at both ends run down beside the deck; between them the front stands upright on the deck
    foot = [(64.5, RIM), (65.6, RIM + 0.4), (87.6, 50.2)] if abs(x) > HALF + 0.3 else [(90.6, 30.0), (90.9, 39.4), (88.9, 50.2)]
    return [*foot, (88.6, 51.2), (92.0, 51.6), (ly + 0.8, lz - 1.8), (ly - 0.2, lz - 1.2), (ly + 0.1, lz - 0.2), (ly + 1.2, lz + 0.25),
            (122.0, 82.6 - 7.5 * d), (122.3, 82.0 - 7.5 * d), (122.9, 82.0 - 7.5 * d), (123.2, 82.4 - 7.4 * d), (127.5, 80.6 - 6.0 * d), (130.4, 77.8 - 4.5 * d), (132.0, 74.4 - 3.4 * d),
            (135.0, 67.6 - 0.8 * d), (138.0, 64.8), (140.2, 64.4), (140.2, RIM)]  # fmt: skip


def spread(w, n_end=7, start=160.0):
    """x stations of a moulding of half width w, closer together where the ends fall away."""
    xs = [start + (w - 1.4 - start) * i / n_end for i in range(n_end + 1)]
    half = [(x, 0.0) for x in xs if abs(x - HALF - 0.3) > 0.9] + [(HALF + 0.25, 0.0), (HALF + 0.35, 0.0), (w - 0.4, 0.45), (w, 1.3)]
    half.sort()
    return [(-x, i) for x, i in reversed(half)] + half


def hump(m):
    ob = run("hump", hump_section, spread(HUMP), m["case"])
    # power switch on the left flank, disk slot on the right
    geo.cut(ob, [box(-HUMP - 4, -HUMP + 6, SWITCH[0] - 9.2, SWITCH[0] + 9.2, SWITCH[1] - 5.4, SWITCH[1] + 5.4)], m["case"])
    geo.cut(ob, [box(HUMP - 6, HUMP + 5, DISK[0], 150, DISK[2] - 2.4, DISK[2] + 2.4)], m["case"])
    inner = [(94, 3), (94, 52), (105, 77), (118, 77), (126, 73.5), (131, 63), (133, 61.6), (150, 61.6), (150, 3)]
    geo.cut(ob, [prism(inner, -165, 165)], m["case"])
    ends = [(94.1, 2.5), (94.1, 50), (108, 66), (124, 66), (131, 61), (150, 61), (150, 2.5)]
    geo.cut(ob, [prism(ends, -206.4, -165), prism(ends, 165, 206.4)], m["case"])
    geo.cut(ob, [box(-199, 199, 40, 94.5, 2, 31)], m["case"])  # open to the room under the keyboard
    geo.shade(ob, math.radians(32))
    return [ob]


SWITCH = (101.0, 13.0 + RIM / 2)
DISK = (106.0, 200.0, 41.0)
JOY = (44.0, 6.0)  # centres of the two controller sockets


def strip_section(x):
    d = fall(x)
    ly, lz = lip(x)
    by, bz = STRIP1[0] - 1.4 * d, STRIP1[1] - 6.2 * d
    return [STRIP0, (by - 0.12, bz - 0.7), (by + 0.5, bz + 0.1), (ly + 0.3, lz - 1.75), (ly + 1.2, lz - 2.4), (91.0, STRIP0[1])]


def strip(m, arts):
    """The dark front strip with its switches, lamps and marks."""
    w = HUMP - 2.0
    xs = [160 + (w - 0.8 - 160) * i / 7 for i in range(8)]
    half = [*((x, 0.0) for x in xs), (w, 0.6)]
    ob = run("strip", strip_section, [*((-x, i) for x, i in reversed(half)), *half], m["strip"])

    def hole(x0, x1, v0, v1, deep=2.6):
        return on_strip([geo.box("t", (x1 - x0, v1 - v0, 8), ((x0 + x1) / 2, (v0 + v1) / 2, -deep), None, 0)])[0]

    geo.cut(ob, [hole(-110.4, -40, 6.9, 15.2), hole(-28.2, -14.2, 6.9, 15.2), hole(-6.8, 1.8, 5.4, 26.8)], m["void"])
    p, q = [ob], []
    bar = lambda x0, x1, v0, v1: q.append(geo.decal("edge", x1 - x0, v1 - v0, ((x0 + x1) / 2, (v0 + v1) / 2, 0.06), (1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))  # noqa: E731
    bar(-125.2, 14.0, 27.0, 27.6)
    bar(-125.2, -124.6, 6.2, 27.0)
    bar(-125.2, -110.4, 6.2, 6.8)
    bar(-40, -28.2, 6.2, 6.8)
    bar(-14.2, 14.0, 6.2, 6.8)
    for x0, x1, dots in ((-107.0, -59.8, 5), (-26.6, -14.8, 4)):  # half-round slider and switch, with raised dots
        n = 8
        rnd = [(7.4 + 3.65 * (1 - math.cos(math.pi * i / n)), -0.6 + 2.7 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        q.append(geo.prism("knob", [*rnd, (14.7, -2.4), (7.4, -2.4)], "x", x0, x1, m["strip"], 0.3, 1))
        q.append(geo.box("nick", (0.5, 7.3, 0.4), (x0 + 5.0 if dots == 5 else x0 + 2.2, 11.05, 1.75), m["void"], 0))
        for i in range(dots):
            for v in (9.6, 12.5):
                q.append(geo.cylinder("dot", 0.72, 1.2, 2.55, "z", m["blue"], (x1 - 2.0 - i * 2.9 * (1 if dots == 5 else 0.86), v), 7, 0.25))
    # reset lever: ivory, between bright cheeks
    q.append(geo.box("lever", (3.7, 15.6, 5.0), (-3.0, 17.2, -1.4), m["ivory"], 0.5, 1))
    q.append(geo.box("cheek", (6.0, 3.6, 3.4), (-3.0, 7.4, -1.8), m["chrome"], 0.8, 2))
    q.append(geo.cylinder("led", 1.9, -0.5, 1.1, "z", m["redoff"], (-117.5, 19.8), 14, 0.6))
    # housing of the lamps: raised, rounded towards the top and at its ends
    def lens(i, z, up=0.0):
        return [Vector((x, y, z)) for x, y in geo.rrect(171.0 - 2 * i, 22.2 - 2 * i - up, 1.2, 3, 100.1, 16.0 + (-up) / 2)]

    q.append(geo.loft("housing", [lens(0, -0.6), lens(0, 0.6), lens(1.0, 2.6, 0.9), lens(2.2, 3.4, 1.6), lens(3.2, 3.5, 2.0)], m["strip"]))
    x0, v0, x1, v1 = prints.LENS_AT
    z = 3.62
    q.append(geo.decal("p_lens", x1 - x0, v1 - v0, ((x0 + x1) / 2, (v0 + v1) / 2, z), (1, 0, 0), (0, 1, 0), m["window"], arts["lens"][0]))
    q.append(geo.cylinder("mic", 0.8, 3.0, 3.66, "z", m["void"], (69.6, 21.2), 10))
    q.append(mark(m, arts, "gt", 20.0, (prints.GT_ORIGIN[0] + 35, prints.GT_ORIGIN[1] + 10, 0.1), (1, 0, 0), (0, 1, 0)))
    a, b, c, d = prints.PANEL_AT
    q.append(mark(m, arts, "switches", d - b, ((a + c) / 2, (b + d) / 2, 0.1), (1, 0, 0), (0, 1, 0)))
    for i in range(11):
        x = 20.1 + i * 15.93
        q.append(geo.box("rib", (0.75, 3.6, 0.3), (x, 29.4, -0.1), m["void"], 0))
        q.append(geo.box("rib", (0.75, 3.6, 0.3), (x, 2.2, -0.1), m["void"], 0))
    on_strip(q)
    p += q
    for i in range(11):  # the same ribs over the sloping top of the strip
        x = 20.1 + i * 15.93
        s = strip_section(x)
        (ay, az), (cy, cz) = s[2], s[3]
        p.append(geo.face("rib", [(x + e * 0.38, yy - 0.05, zz + 0.12) for e, yy, zz in ((-1, ay, az), (1, ay, az), (1, cy, cz), (-1, cy, cz))], (0, -0.5, 1), m["void"]))
    return p


# --- rear block with the cartridge door and the comb -----------------------------------------------

TOP = 65.7


def rear_section(x):
    k = 1.0 if abs(x) < 191.2 else 0.0  # the round ridge stops short of the ends
    return [(139.0, RIM), (139.0, 64.2), (141.6, 65.3), (176.4, TOP), (176.7, TOP - 0.7 * k), (177.4, TOP - 0.7 * k), (177.8, TOP + 0.2 * k), (179.0, TOP + 1.0 * k), (180.6, TOP + 1.0 * k),
            (182.0, TOP + 0.2 * k), (182.9, 65.0), (203.4, 64.7), (205.4, 64.0), (206.6, 62.8), (207.0, 61.0), (207.0, RIM)]  # fmt: skip


def louvres(xs, mat):
    """Fine cross ribs in the floor of the vents: top and two sides of each."""
    v, f = [], []
    for x in xs:
        a, b = x - 1.95, x + 0.75
        for i in range(10):
            y = 187.4 + i * 1.62
            n = len(v)
            v += [(a, y, 58.4), (b, y, 58.4), (a, y, 60.0), (b, y, 60.0), (a, y + 0.85, 60.0), (b, y + 0.85, 60.0), (a, y + 0.85, 58.4), (b, y + 0.85, 58.4)]
            f += [(n + 0, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 5, n + 4), (n + 4, n + 5, n + 7, n + 6)]
    me = bpy.data.meshes.new("louvres")
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new("louvres", me)
    bpy.context.collection.objects.link(ob)
    return ob


def rear(m):
    st = [(LEFT, 1.3), (LEFT + 0.4, 0.4), (LEFT + 1.4, 0), (-191.4, 0), (-191.1, 0), (191.1, 0), (191.4, 0), (RIGHT - 1.4, 0), (RIGHT - 0.4, 0.4), (RIGHT, 1.3)]
    ob = run("rear", rear_section, st, m["case"])
    inner = [(120, 3), (120, 61.6), (181, 61.6), (183, 57.4), (202.0, 57.4), (202.0, 3)]
    geo.cut(ob, [prism(inner, LEFT + 2.5, RIGHT - 2.5)], m["case"])
    gap = [(184.2, 70), (184.2, 60.2), (204.4, 60.2), (204.4, 51.6), (212, 51.6), (212, 70)]
    xs = [GAP0 + i * PITCH for i in range(24)]
    geo.cut(ob, [prism(gap, x - GAP_W / 2, x + GAP_W / 2) for x in xs], m["case"])
    geo.cut(ob, [box(x - 1.95, x + 0.75, 187, 203.4, 54, 63) for x in xs], m["void"])
    d0, d1, d2, d3 = DOOR
    geo.cut(ob, [box(d0 - 0.5, d1 + 0.5, d2 - 0.5, d3 + 0.1, 50, 75)], m["case"])
    geo.cut(ob, [box(-53, -35, 145.4, 153, 60.9, 70)], m["case"])
    geo.cut(ob, [geo.prism("t", geo.rrect(b - a, d - c, 1.5, 2, (a + b) / 2, (c + d) / 2), "y", 195, 212, None) for a, b, c, d in ((WINDOW[0], WINDOW[1], 2, WINDOW[3]), (SLOT[0] - 1, SLOT[1] + 1, 2, SLOT[3] + 1), (CORD[0] - 4.4, CORD[0] + 4.4, 2, CORD[1] + 4.4))], m["case"])
    geo.shade(ob, math.radians(32))
    p = [ob]
    p.append(louvres(xs, m["case"]))
    p.append(geo.box("pocket", (22, 10, 1.2), (-44, 148.6, 59.8), m["case"], 0))
    p.append(geo.box("fill_vents", (360, 19, 0.5), (0, 195.4, 56.0), m["void"], 0))
    for x in (-192.9, 193.6):  # seams between the top and its end pieces
        p.append(geo.box("seam", (0.5, 63, 0.12), (x, 172.5, TOP - 0.02), m["groove"], 0))
    # plate round the disk drive on the right
    sec = [(139.4, RIM + 1), (139.4, 60.2), (140.8, 61.6), (202.6, 61.6), (204.6, 60.6), (205.6, 58.6), (205.6, RIM + 1)]
    pl = run("side", lambda x: sec, [(RIGHT - 1, 0), (PLATE - 1.0, 0), (PLATE - 0.3, 0.3), (PLATE, 1.0)], m["case"])
    geo.cut(pl, [box(RIGHT - 8, PLATE + 4, 130, DISK[1], DISK[2] - 2.4, DISK[2] + 2.4)], m["case"])
    geo.cut(pl, [box(PLATE - 2.4, PLATE + 4, 184.5, 199, 30, 36.4)], m["case"])
    p.append(pl)
    p.append(geo.box("eject", (3.6, 13.4, 5.4), (PLATE - 0.4, 191.7, 30.5), m["blue"], 0.6, 2))
    return p


WINDOW = (52.0, 196.0, 15.0, 46.0)  # sockets
SLOT = (-86.0, 31.0, 21.0, 40.0)  # rear cartridge slot
CORD = (-126.0, 18.0)


def door(m):
    """Flap of the upper cartridge slot: hinged at the rear, a finger recess in front of it."""
    a, b, c, d = DOOR
    pts = geo.rrect(b - a, 176.4 - c, (3.2, 0.2, 0.2, 3.2), 4, (a + b) / 2, (c + 176.4) / 2)
    small = geo.rrect(b - a - 0.8, 176.4 - c - 0.4, (2.8, 0.2, 0.2, 2.8), 4, (a + b) / 2, (c + 0.4 + 176.4) / 2)
    plate = geo.loft("door", [geo.xy(pts, 62.8), geo.xy(pts, TOP - 0.4), geo.xy(small, TOP - 0.02)], m["case"])
    sec = [q for q in rear_section(0) if 176 < q[0] < 182.4] + [(181.9, 62.8), (176.4, 62.8)]
    return [plate, geo.prism("ridge", sec, "x", a, b, m["case"])]


def lid_marks(m, arts):
    r, u = (1, 0, 0), (0, 1, 0)
    z = TOP + 0.06
    return [mark(m, arts, "lidR", 15.4, (47.0 + 47.5, 160.0, z), r, u), mark(m, arts, "lidL", 14.0, (-152.0 + 23.5, 160.4, z), r, u), mark(m, arts, "fdd", 14.4, (170.2, 160.8, z), r, u)]


# --- lower half ----------------------------------------------------------------------------------------


def lower(m):
    def lp(w, y0, y1, z, r=16.0):
        return geo.xy(geo.rrect(2 * w, y1 - y0, (r, 3, 3, r), 5, 0, (y0 + y1) / 2), z)

    loops = [lp(181, -66, 192, 4.2, 12), lp(186.6, -70.6, 198.5, 7.0, 12), lp(186.6, -70.6, 198.5, 10.5, 12), lp(197.4, -80.8, 201.6, 10.5, 18), lp(197.4, -80.8, 201.6, RIM + 0.4, 18), lp(189.0, -73, 201, RIM + 0.4, 14),
             lp(188.6, -72.6, 200.6, 7.0, 14), lp(183.5, -68, 196, 1.9, 12)]  # fmt: skip
    ob = geo.loft("lower", loops, m["base"])
    p = [ob]
    for x in (-150, 150):
        for y in (-52, 176):
            p.append(geo.cylinder("foot", 8.0, 0, 2.4, "z", m["rubber"], (x, y), 16, 0.6))
    return p


__all__ = ["CORD", "DISK", "DOOR", "HUMP", "JOY", "PLATE", "SLOT", "SWITCH", "WINDOW", "deck", "deck_marks", "deck_z", "door", "hump", "lid_marks", "lower", "on_deck", "rear", "strip"]
