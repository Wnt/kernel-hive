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
from machines import fsa1gt_live as live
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
RIM = 12.0  # lower edge of the upper mouldings; the cheeks beside the deck reach further down
SILL = 3.4  # lower edge of the cheeks
STRIP0, STRIP1 = (88.3, 51.4), (95.6, 82.4)  # lower and upper edge of the dark strip
STRIP_A = math.degrees(math.atan2(STRIP1[1] - STRIP0[1], STRIP1[0] - STRIP0[0]))
GAP0, PITCH, GAP_W = -172.6, 15.0, 4.7  # comb: 24 gaps
DOOR = (-107.0, 15.0, 151.6, 182.4)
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
    t = port_gap(JOY[0], HALF - 6, HALF + 4, 23.0)  # drawn in the frame of the machine, so turned back
    geo.move(t, (0, 0, -LIFT))
    geo.move(t, (0, 0, 0), (-TILT, 0, 0))
    geo.cut(ob, [t], m["case"])
    geo.shade(ob, math.radians(32))
    p = [ob, pause_block(m)]
    # shallow groove round the keyboard, as printed line
    x0, x1, y0 = -186.6, 108.2, 77.2
    for a, b, c, d in ((x0, x1 - 2, y0, y0 + 0.5), (x0, x0 + 0.5, 48.6, y0), (x1, x1 + 0.5, 48.6, y0 - 2)):
        p.append(geo.decal("line", b - a, d - c, ((a + b) / 2, (c + d) / 2, 0.05), (1, 0, 0), (0, 1, 0), m["groove"], (0, 0, 0, 0)))
    p.append(geo.decal("line", 2.9, 0.5, (x1 - 0.75, y0 - 0.75, 0.05), (1, -1, 0), (1, 1, 0), m["groove"], (0, 0, 0, 0)))
    return on_deck(p)


def port_gap(y, x0, x1, top):
    """Gap for a controller socket, open below: 33 mm wide at the edge, narrower above."""
    return prism([(y - 16.5, 0), (y - 16.5, 13.5), (y - 15.0, 14.5), (y - 11.8, top), (y + 11.8, top), (y + 15.0, 14.5), (y + 16.5, 13.5), (y + 16.5, 0)], x0, x1)


def pause_block(m):
    """The block round the PAUSE key: part of the upper case, with an oval hole for the key."""
    u = prints.U
    x0, y0 = prints.KEY0[0] + 13.25 * u, prints.KEY0[1] + 4 * u
    cx, cy, w = x0 + 0.875 * u, -(y0 + u / 2), 1.75 * u
    ring = lambda i, z, up=0.0: geo.xy(geo.rrect(w - 2 * i, u - 2 * i, 1.4, 2, cx, cy + up), z)  # noqa: E731
    ob = geo.loft("block", [ring(-0.6, -4.0), ring(-0.6, 0.0), ring(0.5, 1.0), ring(2.3, 8.0, 0.4), ring(2.9, 8.6, 0.4)], m["case"])
    x, y = PAUSE
    geo.cut(ob, [geo.prism("t", geo.rrect(21.6, 9.6, 4.8, 5, x, y), "z", 5.0, 12, None)], m["void"])
    return ob


PAUSE = (83.7, -39.0)  # middle of the PAUSE key on the flat deck


def deck_marks(m, arts):
    r, u = (1, 0, 0), (0, 1, 0)
    p = [rounded(m, arts, "badge", 43.0, 17.7, 0.5, (-165.1, -38.5, 0.12), r, u)]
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
    out = abs(x) > HALF + 0.3
    foot = [(62.4, SILL), (63.5, SILL + 0.7), (87.6, 50.2)] if out else [(90.6, 30.0), (90.9, 39.4), (88.9, 50.2)]
    return [*foot, (88.6, 51.2), (92.0, 51.6), (ly + 0.8, lz - 1.8), (ly - 0.2, lz - 1.2), (ly + 0.1, lz - 0.2), (ly + 1.2, lz + 0.25),
            (122.0, 82.6 - 7.5 * d), (122.3, 82.0 - 7.5 * d), (122.9, 82.0 - 7.5 * d), (123.2, 82.4 - 7.4 * d), (127.5, 80.6 - 6.0 * d), (130.4, 77.8 - 4.5 * d), (132.0, 74.4 - 3.4 * d),
            (135.0, 67.6 - 0.8 * d), (138.0, 64.8), (140.2, 64.4), (140.2, SILL if out else RIM)]  # fmt: skip


def spread(w, n_end=7, start=160.0):
    """x stations of a moulding of half width w, closer together where the ends fall away."""
    xs = [start + (w - 1.4 - start) * i / n_end for i in range(n_end + 1)]
    half = [(x, 0.0) for x in xs if abs(x - HALF - 0.3) > 0.9] + [(HALF + 0.25, 0.0), (HALF + 0.35, 0.0), (w - 0.4, 0.45), (w, 1.3)]
    half.sort()
    return [(-x, i) for x, i in reversed(half)] + half


def flank(m, s):
    """Dark strip and light hood where they turn the corner and run down the flank: two flat panels in dark grooves."""
    p = []
    dark = [(88.7, 50.8), (100.6, 50.8), (104.9, 72.3), (95.0, 75.0)]
    light = [(101.7, 50.8), (117.6, 50.8), (121.9, 73.2), (106.0, 72.4)]
    for name, pts, mat in (("strip_end", dark, "strip"), ("hood_end", light, "case")):
        a, b = sorted((s * (HUMP - 1.0), s * (HUMP + 0.55)))
        p.append(geo.prism(name, pts, "x", a, b, m[mat], 0.5, 1))
        a, b = sorted((s * (HUMP - 1.0), s * (HUMP + 0.04)))
        p.append(geo.prism("line", [*offset(pts, -0.55)[:2], *pts[2:]], "x", a, b, m["void"]))
    return p


def side_tools():
    """What is cut out of the right flank and of the plate behind it: disk slot, finger recesses, eject button."""
    y0, y1, z = DISK
    a, b = NOTCH
    relief = geo.prism("t", geo.rrect(y1 - y0 + 5.4, 10.4, 4.6, 4, (y0 + y1) / 2, z), "x", PLATE - 1.0, HUMP + 4, None)
    slit = box(PLATE - 9, HUMP + 4, y0, y1, z - 4, z + 4)
    upper = box(PLATE - 9, HUMP + 4, a, b, z, z + 6.6)
    lower = geo.prism("t", [(a, z), (a, z - 9.5), (a + 0.9, z - 11.9), (a + 3.4, z - 13), (b - 3.4, z - 13), (b - 0.9, z - 11.9), (b, z - 9.5), (b, z)], "x", PLATE - 2.4, HUMP + 4, None)
    square = geo.prism("t", geo.rrect(21, 13.6, 1.6, 2, 172.5, 33.8), "x", PLATE - 1.2, HUMP + 4, None)
    return relief, slit, upper, lower, square


def hump(m):
    ob = run("hump", hump_section, spread(HUMP), m["case"])
    y0, y1, z0, z1 = HOUSING
    # power switch on the left flank: housing, and the gap under the knob that lets the upper half lift off
    geo.cut(ob, [geo.prism("t", geo.rrect(y1 - y0, z1 - z0, 2.6, 3, (y0 + y1) / 2, (z0 + z1) / 2), "x", -HUMP - 4, -HUMP + 5, None)], m["void"])
    geo.cut(ob, [box(-HUMP - 4, -HUMP + 8, KNOB[0] - 0.8, KNOB[1] + 3.4, 1, z1 - 0.5)], m["void"])
    # right flank: the field above the raised cheek lies 2 mm deeper
    geo.cut(ob, [prism([(82.3, 24), (132, 24), (132, 50.2), (96.2, 50.2)], PLATE, HUMP + 4)], m["case"])
    geo.cut(ob, [box(200.0, HUMP + 4, 130.5, 145, 0, 50.2)], m["case"])  # room for the plate round the drive
    for t in side_tools()[:4]:
        geo.cut(ob, [t], m["case"])
    inner = [(94, 3), (94, 52), (105, 77), (118, 77), (126, 73.5), (131, 63), (133, 61.6), (150, 61.6), (150, 3)]
    geo.cut(ob, [prism(inner, -165, 165)], m["case"])
    ends = [(94.1, 1.5), (94.1, 50), (108, 66), (124, 66), (131, 61), (150, 61), (150, 1.5)]
    geo.cut(ob, [prism(ends, -202.5, -165), prism(ends, 165, 202.5)], m["case"])
    geo.cut(ob, [box(-199, 199, 40, 94.5, 2, 31)], m["case"])  # open to the room under the keyboard
    geo.shade(ob, math.radians(32))
    p = [ob, *flank(m, -1), *flank(m, 1)]
    for a, b in ((y0 + 0.7, KNOB[0] - 1.6), (KNOB[1] + 4.2, y1 - 0.7)):  # raised plates before and behind the knob
        p.append(geo.box("swplate", (6.4, b - a, z1 - z0 - 1.4), (-HUMP + 3.0, (a + b) / 2, z0 + 0.7), m["case"], 1.0, 2))
    p.append(geo.box("eject", (4.0, 12.4, 6.4), (PLATE - 1.4, 172.0, 31.8), m["case"], 0.6, 2))
    return p


def flank_marks(m, arts):
    """Raised letters round the power switch."""
    r, u, x = (0, -1, 0), (0, 0, 1), -HUMP - 0.05
    z = (HOUSING[2] + HOUSING[3]) / 2
    return [mark(m, arts, "power", 3.6, (x - 0.25, (KNOB[1] + 4.2 + HOUSING[1]) / 2, z), r, u), mark(m, arts, "onoff", 6.6, (x, 88.4, HOUSING[3] + 5.2), r, u)]


HOUSING = (76.5, 115.5, 9.5, 23.3)  # power switch, left flank: y, y, z, z
KNOB = (83.0, 93.6)  # the knob at "on"; it slides 3 mm to the rear
DISK = (94.0, 189.0, 44.0)  # slot: y, y, middle height
NOTCH = (131.2, 154.5)  # finger recess
JOY = (47.0, 157.0)  # centres of the two controller sockets


def strip_section(x):
    d = fall(x)
    ly, lz = lip(x)
    by, bz = STRIP1[0] - 1.4 * d, STRIP1[1] - 6.2 * d
    return [STRIP0, (by - 0.12, bz - 0.7), (by + 0.5, bz + 0.1), (ly + 0.3, lz - 1.75), (ly + 1.2, lz - 2.4), (91.0, STRIP0[1])]


def pip(name, r, z0, z1, mat, x, y, n=8, edge=0.7):
    """Small round stud with a sloping rim and no bottom."""
    ob = geo.loft(name, [geo.xy([(x + q * math.cos(math.tau * i / n), y + q * math.sin(math.tau * i / n)) for i in range(n)], z) for q, z in ((r, z0), (r * edge, z1))], mat, False)
    geo.shade(ob, math.radians(70))
    return ob


def strip(m, arts):
    """The dark front strip with its switches, lamps and marks."""
    w = HUMP - 0.4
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
                q.append(pip("dot", 0.75, 1.6, 2.55, m["blue"], x1 - 2.0 - i * 2.9 * (1 if dots == 5 else 0.86), v))
    # reset lever: plain ivory
    q.append(geo.box("lever", (3.7, 15.6, 5.0), (-3.0, 17.2, -1.4), m["ivory"], 0.5, 1))
    q.append(geo.cylinder("led", 1.9, -0.5, 1.1, "z", m["redoff"], (-117.5, 19.8), 14, 0.6))
    # housing of the lamps: raised, rounded towards the top and at its ends
    def lens(i, z, up=0.0):
        return [Vector((x, y, z)) for x, y in geo.rrect(171.0 - 2 * i, 22.2 - 2 * i - up, 1.2, 3, 100.1, 16.0 + (-up) / 2)]

    q.append(geo.loft("housing", [lens(0, -0.6), lens(0, 0.3), lens(1.0, 1.3, 0.9), lens(2.2, 1.7, 1.6), lens(3.2, 1.75, 2.0)], m["strip"]))
    x0, v0, x1, v1 = prints.LENS_AT
    z = 1.86
    q.append(geo.decal("p_lens", x1 - x0, v1 - v0, ((x0 + x1) / 2, (v0 + v1) / 2, z), (1, 0, 0), (0, 1, 0), m["window"], arts["lens"][0]))
    q += live.lenses(m, z)
    q.append(geo.cylinder("mic", 0.8, 1.6, 1.9, "z", m["void"], (69.6, 21.2), 10))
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
    """Fine cross ribs in the floor of the vents, over the whole gap: top and rear side of each."""
    v, f = [], []
    for x in xs:
        a, b = x - GAP_W / 2, x + GAP_W / 2
        for i in range(12):
            y = 184.9 + i * 1.55
            n = len(v)
            v += [(a, y, 60.1), (b, y, 60.1), (a, y + 0.75, 60.1), (b, y + 0.75, 60.1), (a, y + 0.75, 58.4), (b, y + 0.75, 58.4)]
            f += [(n + 0, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 5, n + 4)]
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
    geo.cut(ob, [box(RIGHT - 6, RIGHT + 4, 141.4, 202.0, 3, 57)], m["case"])  # open to the room behind the disk slot
    geo.cut(ob, [live.room()], m["case"])
    gap = [(184.2, 70), (184.2, 60.2), (204.6, 60.2), (212, 60.2), (212, 70)]
    xs = [GAP0 + i * PITCH for i in range(24)]
    geo.cut(ob, [prism(gap, x - GAP_W / 2, x + GAP_W / 2) for x in xs], m["case"])
    # down the rear wall the gaps grow wider and shallower
    foot = lambda x, w, y, z: geo.xy([(x - w, y), (x + w, y), (x + w + 1.0, 212), (x - w - 1.0, 212)], z)  # noqa: E731
    geo.cut(ob, [geo.loft("t", [foot(x, 2.5, 206.0, 50.4), foot(x, GAP_W / 2, 203.9, 60.4)], None) for x in xs], m["case"])
    geo.cut(ob, [box(x - 2.2, x + 2.2, 184.6, 203.2, 54, 63) for x in xs], m["void"])
    groove = [(184.2, 70), (184.2, 64.0), (202.9, 63.8), (205.2, 62.4), (206.0, 60.4), (206.1, 50.6), (212, 50.6), (212, 70)]
    geo.cut(ob, [prism(groove, x - 0.6, x + 0.6) for x in (-192.0, 191.4)], m["case"])
    d0, d1, d2, d3 = DOOR
    geo.cut(ob, [box(d0 - 0.5, d1 + 0.5, d2 - 0.5, d3 + 0.1, 50, 75)], m["case"])
    geo.cut(ob, [box(-53, -35, 145.4, 153, 60.9, 70)], m["case"])
    a, b, top = WINDOW
    c, d, e = SLOT
    half = [(CORD[0] + 6.6 * math.cos(math.pi * i / 10), CORD[1] + 6.6 * math.sin(math.pi * i / 10)) for i in range(11)]
    geo.cut(ob, [box(a, b, 195, 212, 2, top), box(c - 0.6, d + 0.6, 195, 212, 2, e + 0.6), geo.prism("t", [*half, (CORD[0] - 6.6, 2), (CORD[0] + 6.6, 2)], "y", 195, 212, None)], m["case"])
    geo.shade(ob, math.radians(32))
    p = [ob, louvres(xs, m["case"])]
    p.append(geo.box("pocket", (22, 10, 1.2), (-44, 148.6, 59.8), m["case"], 0))
    p.append(geo.box("fill_vents", (360, 17, 0.5), (0, 193.2, 56.0), m["void"], 0))
    # surround of the socket panel: stands out of the wall, open below
    arc = [(2.4 - 2.4 * math.cos(math.pi * i / 6), 2.4 - 2.4 * math.sin(math.pi * i / 6)) for i in range(4)]  # (in, down) from the corner
    left = [(a - 4 + u, top + 7 - v) for u, v in arc]
    right = [(b + 4 - u, top + 7 - v) for u, v in reversed(arc)]
    p.append(geo.prism("surround", [(a - 4, RIM + 1), *left, *right, (b + 4, RIM + 1), (b, RIM + 1), (b, top), (a, top), (a, RIM + 1)], "y", 205.5, 212.0, m["case"], 0.7, 1))
    # plate round the disk drive on the right
    sec = [(130.4, RIM), (130.4, 50.2), (140.2, 50.2), (140.2, 60.2), (141.4, 61.6), (202.6, 61.6), (204.6, 60.6), (205.6, 58.6), (205.6, RIM)]
    edge = lambda i: [(y if y < 142 else y - i, z if z < 20 else z - i) for y, z in sec]  # round at the top and the rear only  # noqa: E731
    pl = geo.loft("side", [geo.yz(edge(i), x) for x, i in ((RIGHT - 0.4, 0), (PLATE - 1.0, 0), (PLATE - 0.3, 0.3), (PLATE, 1.0))], m["case"])
    for t in side_tools():
        geo.cut(pl, [t], m["case"])
    geo.cut(pl, [box(RIGHT - 8, PLATE - 3.4, 129, 202.5, 3, 57)], m["case"])
    geo.cut(pl, [box(PLATE - 9, PLATE + 1, 165.6, 178.4, 31.6, 38.4)], m["void"])  # way for the eject button
    geo.cut(pl, [port_gap(JOY[1], RIGHT - 8, PLATE + 4, 22.0)], m["case"])
    p.append(pl)
    return p


WINDOW = (25.0, 181.5, 40.0)  # opening for the socket panel: x, x, top
SLOT = (-104.0, 14.0, 25.0)  # collar of the rear cartridge slot: x, x, top
CORD = (-145.0, 12.0)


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
    return [mark(m, arts, "lidR", 15.4, (47.0 + 47.5, 160.0, z), r, u), mark(m, arts, "lidL", 16.0, (-154.2 + 23.5, 161.4, z), r, u), mark(m, arts, "fdd", 14.4, (170.2, 160.8, z), r, u)]


# --- lower half ----------------------------------------------------------------------------------------

BOTTOM = 2.0
SCREWS = ((179, -56), (-2, -59), (-179, -58), (0, 173), (-82, 171))
DOMES = ((192.5, 31), (192.5, -17), (13, 33), (12, -18), (-135, -19), (49, 100), (27, 199), (0, 192), (-81, 188), (-129, 170), (-131, 109), (-133, 37), (-133, 25))
FEET = ((172, 197), (-165, 190), (187, -41), (-186, -43))


def lower(m, arts):
    """Tray of the lower half: flat below, a bevel under the front edge, all sockets and the keyboard stand on it."""

    def lp(w, y0, y1, z, r=16.0):
        return geo.xy(geo.rrect(2 * w, y1 - y0, (r, 3, 3, r), 5, 0, (y0 + y1) / 2), z)

    top = RIM - 0.25
    ob = geo.loft("lower", [lp(195, -58, 199.8, 4.6, 12), lp(195, -74.4, 199.8, top, 15), lp(198, -77.6, 203, top, 18), lp(198, -62.0, 203, BOTTOM + 0.7, 15), lp(197.4, -61.4, 202.4, BOTTOM, 15)], m["base"])
    geo.cut(ob, [box(194.6, 200, JOY[0] - 15.8, JOY[0] + 15.8, 4.7, 14)], m["base"])
    p = [ob]
    y0, y1 = KNOB
    p.append(box(-207.0, -196, 64.5, 139.0, 0.9, SILL - 0.2))  # under the cheeks
    p.append(box(196, 206.8, 64.5, 129.8, 0.9, SILL - 0.2))
    p.append(box(-206.6, -199, y0 - 0.2, y1 + 2.8, 1.6, HOUSING[2] - 0.2))
    for o in p[1:]:
        o.data.materials.clear()
        o.data.materials.append(m["base"])
    p.append(box(-203.6, -202.7, y0 - 0.6, y1 + 3.2, 6, HOUSING[3] - 0.8))
    p[-1].data.materials.append(m["void"])
    knob = geo.box("switch", (7.0, y1 - y0, 12.0), (-HUMP + 2.6, (y0 + y1) / 2, HOUSING[2] + 0.2), m["ivory"], 0.7, 2)
    p.append(knob)
    # black plate that carries the keys
    a, b = -55.0, 79.0
    at = lambda y: deck_z(y) - 8.6 / C  # noqa: E731
    p.append(geo.prism("kplate", [(a, 4.7), (a, at(a)), (b, at(b)), (b, 4.7)], "x", -186, 186, m["soft"]))
    for name, r, h, mat, spots in (("dome", 4.2, 0.9, "base", DOMES), ("foot", 5.2, 1.7, "rubber", FEET)):
        for x, y in spots:
            d = pip(name, r, 0.0, h, m[mat], x, -y, 12, 0.62)
            p.append(geo.move(d, (0, 0, BOTTOM + 0.01), (180, 0, 0)))
    r, u, z = (-1, 0, 0), (0, 1, 0), BOTTOM - 0.06
    p += [mark(m, arts, n, arts["h"][n], (x, y, z), r, u) for n, x, y in prints.UNDER]
    p += [mark(m, arts, "u_screw", arts["h"]["u_screw"], (x, y, z), r, u) for x, y in SCREWS]
    return p


__all__ = ["CORD", "DISK", "DOOR", "HUMP", "JOY", "PAUSE", "PLATE", "SLOT", "WINDOW", "deck", "deck_marks", "deck_z", "door", "flank_marks", "hump", "lid_marks", "lower", "on_deck", "rear", "strip"]
