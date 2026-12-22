"""Rear panel of the Apple IIGS with every port, in the computer's own frame (x = 0 the middle,
y = 0 the nose, z = 0 the desk); its face is the plane y = FACE and it is seen from +y. Positions: iigs.sources.md.
Also the round Apple connectors other machines may want: mini_din, din_plug, and D-subs of 15 and 19 pins.
"""

import math

import geo
from parts import mark

FACE, SEAT = 339.0, 333.0  # panel face, plane the D-subs stand on
#        shell width, jackscrew spacing, flange width, contacts in the long row
DSUB = {9: (16.9, 25.0, 30.8, 5), 15: (25.2, 33.3, 39.1, 8), 19: (30.7, 38.9, 44.7, 10)}
PITCH, ROWS = 2.77, 2.84
PZ = 25.0
JOY, DISK, RGB = (61.3, 25.0, 9), (18.5, 25.0, 19), (-31.0, 25.0, 15)
JACK, MODEM, PRINTER, VIDEO, ADB = (124.0, 23.0), (108.5, 25.6), (91.4, 25.6), (-59.8, 24.6), (-74.6, 25.6)
IEC, SWITCH = (-67.0, 61.7), (-101.8, 61.5)
COVERS = [(115.1, 14.9, 41, 91), (94.1, 14.9, 41, 91), (66.7, 14.7, 33, 91), (46.2, 14.7, 33, 91), (24.9, 14.5, 34, 91), (4.7, 17.1, 33.7, 68.5), (-22.7, 14.5, 33, 91)]
PINS = {8: [(-2.1, 2.3), (0, 2.3), (2.1, 2.3), (-2.4, 0.2), (0, 0.2), (2.4, 0.2), (-1.0, -1.9), (1.0, -1.9)], 4: [(-1.9, 2.0), (1.9, 2.0), (-2.7, 0.2), (2.7, 0.2)]}


# --- connectors, each round its own origin and facing +y ---------------------------------------


def move(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def dee(w, h, r=2.2, n=3):
    """D outline, wide side up, corners rounded."""
    lean = h * math.tan(math.radians(10))
    return [(x * (1 - 2 * lean / w * (0.5 - z / h)), z) for x, z in geo.rrect(w, h, r, n)]


def socket(m, arts, pins, male, flange_mat="alu"):
    """Panel D-sub, face plane at y = 0."""
    w, screws, flange, n = DSUB[pins]
    w = w if male else w - 0.6
    h = 8.4 if male else 7.9
    p = [geo.box("flange", (flange, 1.0, 12.5), (0, -0.5, -6.25), m[flange_mat], 0.4, 1)]
    ring = [(w + 0.9, h + 0.9, 0), (w + 0.9, h + 0.9, 5.4), (w + 0.4, h + 0.4, 5.9), (w - 0.4, h - 0.4, 5.9)]
    ring += [(w - 0.4, h - 0.4, 1.0)] if male else []
    p.append(geo.loft("shell", [geo.xz(dee(a, b), y) for a, b, y in ring], m["steel"], False, False))
    p.append(geo.loft("face", [geo.xz(dee(w - 0.5, h - 0.5), y) for y in (0.4, 1.2 if male else 5.7)], m["socket"], False, True))
    if male:
        for k, z in ((n, ROWS / 2), (pins - n, -ROWS / 2)):
            p += [geo.cylinder("pin", 0.5, 1.0, 5.2, "y", m["gold"], ((i - (k - 1) / 2) * PITCH, z), 6) for i in range(k)]
    else:
        dw, dh = w - 0.4, 7.0
        p.append(geo.decal("d_contacts", dw, dh, (0, 5.75, 0), (-1, 0, 0), (0, 0, 1), m["decal"], arts[f"dsub{pins}"][0]))
    for s in (-1, 1):
        p.append(geo.cylinder("nut", 2.75, 0, 5.0, "y", m["steel"], (s * screws / 2, 0), 6))
        p.append(geo.cylinder("bore", 1.35, 4.9, 5.06, "y", m["void"], (s * screws / 2, 0), 8))
    return p


def relief(mat, at, length, r0, r1, rings=4):
    """Ribbed strain relief from y = at onwards."""
    p = [geo.cylinder("relc", r1 * 0.86, at, at + length, "y", mat, (0, 0), 8)]
    for i in range(rings):
        r = r0 + (r1 - r0) * i / max(1, rings - 1)
        y = at + i * length / rings
        p.append(geo.cylinder("rel", r, y, y + length / rings * 0.62, "y", mat, (0, 0), 10))
    return p


def disc(name, r, z, mat, at, n=20):
    """Flat round, facing down: the floor of a countersink, a ring of a relief."""
    return geo.face(name, geo.xy([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z), (0, 0, -1), mat)


def ring_of(r, y, n=16):
    return geo.xz([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def mini_din(m, pins, collar="din", core="din"):
    """Female mini-DIN: outer end of its collar at y = 0, facing +y."""
    p = [geo.cylinder("seat", 6.4, -4.6, -3.6, "y", m["black"], (0, 0), 14)]
    p.append(geo.loft("collar", [ring_of(r, y) for r, y in ((5.8, -4), (5.8, -0.3), (5.5, 0), (4.8, 0), (4.6, -0.3), (4.6, -4))], m[collar], False, False))
    p.append(geo.cylinder("core", 3.7, -4, -0.8, "y", m[core], (0, 0.2), 16))
    for x, z in PINS[pins]:
        p.append(geo.box("hole", (1.1, 0.1, 1.1), (x, -0.8, z - 0.35), m["void"], 0))
    if pins == 4:
        p.append(geo.box("key", (2.5, 0.1, 1.2), (0, -0.8, -2.5), m["void"], 0))
    p.append(geo.box("notch", (2.2, 1.6, 2.2), (0, -0.75, -6.0), m["void"], 0))
    return p


def phono(m):
    """Composite socket: thin steel ring round a cream insulator, dark hole in the middle."""
    return [geo.cylinder("rw", 6.0, -0.6, 0.6, "y", m["black"], (0, 0), 20),
            geo.loft("rs", [ring_of(r, y, 18) for r, y in ((4.3, 0), (4.3, 4.9), (4.1, 5.1), (3.6, 5.1), (3.6, 4.6))], m["steel"], False, False),
            geo.cylinder("ri", 3.65, 3, 4.8, "y", m["white"], (0, 0), 18), geo.cylinder("rh", 1.5, 4, 4.9, "y", m["void"], (0, 0), 12)]  # fmt: skip


def din_plug(m, arts, mat="lead", length=27.0):
    """ADB plug seated in a mini-DIN whose collar ends at y = 0: metal shell, flat body with grip ribs
    and the framed bus mark on top, round neck. Returns (parts, y where the lead starts)."""
    k = m[mat]
    p = [geo.cylinder("shell", 4.45, -3, 3.4, "y", m["steel"], (0, 0), 16), geo.cylinder("nose", 6.65, 3.6, 5.1, "y", k, (0, 0), 16)]

    def lp(w, h, y):
        return geo.xz(geo.rrect(w, h, 1.8, 2), y)

    e = 5.2 + length
    body = geo.loft("plug", [lp(10.6, 8.6, 5.2), lp(11.6, 9.6, 5.8), lp(11.6, 9.6, e - 0.7), lp(10.4, 8.4, e)], k)
    geo.cut(body, [geo.box("rib", (7.4, 0.8, 2), (0, 15.6 + i * 1.75, 4.4), None, 0) for i in range(9)], m["leadline"])
    p.append(body)
    p.append(mark(m, arts, "plug_adb", 8.6, (0, 10.4, 4.86), (0, -1, 0), (1, 0, 0)))
    p.append(post("neck", 3.5, e - 0.4, e + 9, k, ch=0.6))
    return p, e + 8.6


def post(name, r, y0, y1, mat, x=0.0, z=0.0, n=12, ch=0.9):
    """Round part facing +y with one chamfered end."""
    return geo.loft(name, [[(x + p.x, p.y, z + p.z) for p in map(geo.Vector, ring_of(q, y, n))] for q, y in ((r, y0), (r, y1 - ch), (r - ch, y1))], mat)


def lobes(pins):
    """Opening in the plastic round a D-sub: body and two smaller round ends."""
    w, s, _f, _n = DSUB[pins]
    a, h, r, c = w / 2 + 2.3, 5.9, 4.1, s / 2
    half = [(a, -r), (a, -h + 1.6), (a - 1.6, -h), (-a + 1.6, -h), (-a, -h + 1.6), (-a, -r)]
    left = [(-c + r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(270, 89, -30)]
    top = [(-a, r), (-a, h - 1.6), (-a + 1.6, h), (a - 1.6, h), (a, h - 1.6), (a, r)]
    right = [(c + r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(90, -91, -30)]
    return half + left + top + right


def arch(w, up, down):
    """Opening round a circular socket: square above, half round below."""
    r = w / 2
    return [(-r, up - 1), (-r + 1, up), (r - 1, up), (r, up - 1)] + [(r * math.cos(math.radians(t)), -down + r + r * math.sin(math.radians(t))) for t in range(0, -181, -20)]


def cover(m, x, w, z0, z1):
    """Clip-in cover of a slot opening."""
    cz, h = (z0 + z1) / 2, z1 - z0
    ring = [(0.0, 338.6), (0.0, 341.2), (0.35, 341.9), (1.1, 342.2)]
    ob = geo.loft("cover", [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 2.2 - i * 0.6, 2, x, cz), y) for i, y in ring], m["case"], False, True)
    return geo.shade(ob, math.radians(50)) or ob


def panel(m, arts):
    """The whole rear moulding with its connectors. Slides up and out of the base once the lid is off."""
    k, p = m["case"], []
    shape = [(-132, 8.2), (132, 8.2), (132, 64.5), (125.6, 64.5), (125.6, 104), (-125.6, 104), (-125.6, 64.5), (-132, 64.5)]
    wall = geo.prism("rear", shape, "y", FACE - 2.5, FACE, k)

    def hole(pts, x=0.0, z=0.0):
        return geo.prism("h", [(a + x, b + z) for a, b in pts], "y", FACE - 9, FACE + 5, None)

    tools = [hole(lobes(n), x, z) for x, z, n in (JOY, DISK, RGB)]
    tools += [hole(arch(15.2, 7.2, 8.4), *q) for q in (MODEM, PRINTER, ADB)] + [hole(arch(14.2, 6.9, 7.5), *VIDEO), hole(arch(10.4, 4.0, 6.0), *JACK)]
    tools += [hole(geo.rrect(25.2, 17.9, 2.6, 3), *IEC), hole(geo.rrect(13.6, 19.2, 1.4, 2), *SWITCH), hole(geo.rrect(6, 6, 2.99, 4), 4.7, 91.2)]
    tools += [hole(geo.rrect(w - 2.6, b - a - 3, 1, 1, x, (a + b) / 2)) for x, w, a, b in COVERS]
    tools += [hole(geo.rrect(15.5, 1.0, 0.1, 1, x, 97.2)) for x, w, a, b in COVERS if b > 80]
    tools.append(hole(geo.rrect(21.4, 6.4, 0.6, 1, -112.3, 9.2)))
    geo.cut(wall, tools, k)
    p.append(wall)
    p += [cover(m, *c) for c in COVERS]
    lip = [(FACE - 2.5, 102.4), (347.0, 101.8), (348, 102.6), (348, 107.4), (347.2, 108.2), (338, 108.6), (FACE - 2.5, 107)]
    p.append(geo.prism("hood", lip, "x", -125.0, 125.0, k, 0.4, 1))
    floor = [(334, 5.6), (347.4, 5.6), (348, 6.2), (348, 7.9), (347.4, 8.5), (334, 9.6)]
    p.append(geo.prism("sill", floor, "x", -100.9, 136, k, 0.3, 1))
    p.append(geo.prism("sill", floor, "x", -136, -123.2, k, 0.3, 1))
    p.append(geo.box("lockbar", (22.4, 4, 1.6), (-112.1, 338.0, 5.6), k, 0.3, 1))
    for x in (80.0, -7.6, -90.0):
        p.append(geo.hull("rib", [(x - 1.2, 338, 8.2), (x + 1.2, 338, 8.2), (x + 0.8, 347.6, 8.2), (x - 0.8, 347.6, 8.2)],
                          [(x - 1.2, 338, 103), (x + 1.2, 338, 103), (x + 0.8, 347.6, 103), (x - 0.8, 347.6, 103)], k))  # fmt: skip
    for s in (-1, 1):
        side = [(333, 7), (347.4, 7), (348, 8), (348, 63), (346.6, 64.6), (333, 64.6)]
        a, b = sorted((s * 133.4, s * 136.0))
        p.append(geo.prism("cheek", side, "x", a, b, k, 0.4, 1))
        a, b = sorted((s * 126.8, s * 130.0))
        lever = [(334, 79), (344.6, 79), (347.2, 88), (347.6, 103.6), (346.4, 105), (334, 105)]
        p.append(geo.prism("lever", lever, "x", a, b, k, 0.7, 1))
        a, b = sorted((s * 125.5, s * 130.4))
        p.append(geo.box("web", (b - a, 1.5, 40.5), ((a + b) / 2, 336.6, 64.0), k, 0))  # closes the gap behind the lever
        p.append(geo.box("hook", (6, 4, 5.4), (s * 134.4, 338, 79.4), k, 0.6, 1))
    p += sockets(m, arts)
    p += marks(m, arts)
    return p


def sockets(m, arts):
    p = []
    for x, z, n in (JOY, DISK, RGB):
        w, s, _f, _n = DSUB[n]
        q = [geo.box("shield", (s + 10, 1, 13.4), (0, -1.2, -6.7), m["black"], 0), *socket(m, arts, n, False, "black")]
        p += move(q, (x, SEAT, z))
    for n, (x, z) in ((8, MODEM), (8, PRINTER), (4, ADB)):
        q = [geo.box("shield", (17, 1, 17.6), (0, -5.0, -9.4), m["case"], 0), *mini_din(m, n)]
        p += move(q, (x, FACE - 1.4, z))
    p += move([geo.box("shield", (16, 1, 16.4), (0, -1.6, -8.2), m["case"], 0), *phono(m)], (VIDEO[0], SEAT + 1.0, VIDEO[1]))
    q = [geo.box("shield", (12, 1, 12), (0, -3.4, -6.8), m["case"], 0),
         geo.loft("jack", [ring_of(r, y, 16) for r, y in ((3.7, -3), (3.7, -0.2), (3.4, 0), (2.0, 0), (1.8, -0.3), (1.8, -3))], m["din"], False, False),
         geo.cylinder("bore", 1.9, -2.9, -2.4, "y", m["void"], (0, 0), 12)]  # fmt: skip
    p += move(q, (JACK[0], FACE - 1.4, JACK[1]))
    return p + inlet(m) + switch(m)


def inlet(m):
    x, z = IEC
    ring = [(25.6, 18.3, 338.4), (25.0, 17.7, 339.2), (22.6, 15.3, 339.2), (22.0, 14.7, 338.2), (22.0, 14.7, 325)]
    p = [geo.loft("iec", [geo.xz(geo.rrect(a, b, (2.2, 4.4, 4.4, 2.2), 2, x, z), y) for a, b, y in ring], m["black"], False, False),
         geo.box("iecb", (23, 1, 16), (x, 324.6, z - 8), m["void"], 0)]  # fmt: skip
    for dx, dz in ((0, 2.2), (7, -1.8), (-7, -1.8)):
        p.append(geo.box("blade", (1.2, 9, 4.0), (x + dx, 330.0, z + dz - 2), m["steel"], 0))
    return p


def switch(m):
    """Black rocker, its upper half standing out as in the photo: its I and O printed white."""
    x, z = SWITCH
    ring = [(13.5, 19.1, 338.6), (13.5, 19.1, 339.7), (10.9, 16.5, 339.7), (10.9, 16.5, 334)]
    p = [geo.loft("swframe", [geo.xz(geo.rrect(a, b, 1.0, 2, x, z), y) for a, b, y in ring], m["black"], False, True)]
    prof = [(334, -8.0), (338.4, -8.0), (339.2, 0.0), (342.8, 5.0), (339.4, 8.0), (334, 8.0)]
    p.append(geo.prism("rocker", [(y, z + q) for y, q in prof], "x", x - 5.2, x + 5.2, m["rocker"], 0.25, 1))
    return p


def marks(m, arts):
    left, p = (-1, 0, 0), []

    def put(name, x, z, h, y=FACE + 0.06, up=(0, 0, 1)):
        p.append(mark(m, arts, name, h, (x, y, z), left, up))

    for n, x, z, h in (("phones", 124.0, 12.9, 7.2), ("phone", 109.0, 12.9, 7.2), ("printer", 91.0, 12.9, 7.8), ("stick", 61.3, 12.9, 6.8), ("disk", 18.2, 12.9, 7.2),
                       ("rgb", -30.6, 13.0, 9.8), ("mono", -59.8, 13.0, 9.8), ("adb", -75.2, 13.0, 7.0), ("chain", -113.0, 17.4, 9.0), ("wave", -67.0, 45.4, 7.6),
                       ("bar", -101.8, 76.7, 6.0), ("ring", -101.7, 46.2, 6.2)):  # fmt: skip
        put("i_" + n, x, z, h)
    x, z = SWITCH
    put("sw_bar", x, z + 2.3, 3.2, 340.95, (0, 3.6, 5.0))
    put("sw_ring", x, z - 4.0, 3.4, 338.9, (0, 0.8, 8.0))
    return p


def fills(m):
    return [geo.box("fill_rear", (262, 1, 94), (0, 331.5, 9), m["void"], 0)]
