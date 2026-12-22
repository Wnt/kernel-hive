"""Amiga 3000 system unit: front moulding, sheet cover, front grille, drive fronts, chassis tray.

Local frame: x 0 in the middle, y 0 at the front face, z 0 the desk. `u` is the distance from the left edge of the
front as photographed. Sizes and sources: a3000.sources.md.
"""

import math

import geo
from parts import mark

W, D, H = 368.0, 394.0, 121.0  # 14 1/2 x 15 1/2 x 4 3/4 in
SEAM, STEP, T = 21.0, 36.0, 2.5  # depth of the front moulding, height of the overhang, plastic wall
BW = 347.0  # width of the lower part
REAR = 384.0  # plane of the rear panel, inside the rim of the cover
PORTS = (219.0, 308.0)  # opening for the keyboard and mouse ports in the right skirt
WALL = BW / 2 - 6.5  # outside of the chassis walls
# the tray across the front: ceiling, upright band, slope back out to the face
TRAY = [(0.0, 88.0), (10.0, 80.4), (10.0, 74.1), (0.0, 56.4)]
DRIVES = (157.6, 259.8)  # left end of each disk slot


def u(x):
    return x - W / 2


def slope(z):
    """Depth of the lower slope of the tray at height z."""
    return (z - 56.4) / 17.7 * 10.0


def sheet(path, t):
    """Closed section of a bent sheet along an open path: outside, then inside."""
    out, inn = [], []
    n = len(path)
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, n - 1)]
        d = geo.Vector((b[0] - a[0], b[1] - a[1])).normalized()
        out.append(p)
        inn.append((p[0] - d.y * t, p[1] + d.x * t))
    return out + inn[::-1]


def fillet(path, radii, seg=4):
    out = [path[0]]
    for a, p, b, r in zip(path, path[1:], path[2:], radii, strict=False):
        va, vb = geo.Vector(a) - geo.Vector(p), geo.Vector(b) - geo.Vector(p)
        va.normalize()
        vb.normalize()
        half = va.angle(vb) / 2
        t = r / math.tan(half)
        s, e = geo.Vector(p) + va * t, geo.Vector(p) + vb * t
        c = geo.Vector(p) + (va + vb).normalized() * (r / math.sin(half))
        a0 = math.atan2(s.y - c.y, s.x - c.x)
        da = (math.atan2(e.y - c.y, e.x - c.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(a0 + da * i / seg), c.y + r * math.sin(a0 + da * i / seg)) for i in range(seg + 1)]
    return [*out, path[-1]]


def notch(c, mat):
    """Lining of the power button's notch, only the faces that show: buried ones just behind the front glint through."""
    a, b, y0, y1, z0, z1 = c - 12.15, c + 12.15, 1.0, 6.4, 97.05, 117.2
    p, q, r, s = c - 11.4, c + 11.4, 101.6, 113.2  # hole for the button

    def strip(x0, x1, za, zb):
        return geo.face("nook", [(x0, y1, za), (x1, y1, za), (x1, y1, zb), (x0, y1, zb)], (0, -1, 0), mat)

    out = [strip(a, b, z0, r), strip(a, b, s, z1), strip(a, p, r, s), strip(q, b, r, s)]
    for x, n in ((a, 1), (b, -1)):
        out.append(geo.face("nook", [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (n, 0, 0), mat))
    out.append(geo.face("nook", [(a, y0, z0), (b, y0, z0), (b, y1, z0), (a, y1, z0)], (0, 0, 1), mat))
    ring = [(p, r), (q, r), (q, s), (p, s)]
    for (x0, za), (x1, zb), n in zip(ring, ring[1:] + ring[:1], ((0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0)), strict=True):
        out.append(geo.face("nook", [(x0, y1, za), (x1, y1, zb), (x1, 9.0, zb), (x0, 9.0, za)], n, mat))
    return out


def bezel(m, arts):
    """Front moulding: a tray open to the rear, its top and underside falling towards the face."""

    def lp(i, y, r=4.5):
        lead = 3.0 * (1 - min(y, SEAM) / SEAM)
        z0, z1 = STEP + 1.2 * lead + i, H - lead - i
        return geo.xz(geo.rrect(W - 2 * i, z1 - z0, max(r - i, 1), 5, 0, (z0 + z1) / 2), y)

    loops = [lp(i, a) for i, a in geo.edge_arc(1.8, 3)]
    loops += [lp(0, SEAM - 0.3), lp(0.3, SEAM), lp(T, SEAM), lp(T, T)]
    ob = geo.loft("bezel", loops, m["cream"])
    x0, x1 = u(14), u(360)
    cream = m["cream"]
    geo.cut(ob, [geo.box("s", (x1 - x0, 30, 88 - 56.4), ((x0 + x1) / 2, 0, 56.4), None, 0)], cream)
    # hairlines beside the badge field
    geo.cut(ob, [geo.box("s", (0.9, 1.2, 40), (u(x), 0, 80), None, 0) for x in (14.4, 75.6)], m["groove"])
    # notch of the power button, open to the top
    geo.cut(ob, [geo.box("s", (24.4, 13, 30), (u(348), 0, 97), None, 0)], cream)
    nook = notch(u(348), cream)

    # the tray: a sheet of plastic along its section, with the slots through it
    t = [(-0.02, 88.4), (0.0, 88.0), (10.0, 80.4), (10.0, 74.1)]
    for z in (62.45, 61.55):  # the line across the slope
        t.append((slope(z), z))
    t[-1:-1] = [(slope(62.45) + 0.9, 62.45), (slope(61.55) + 0.9, 61.55)]
    t += [(slope(57.2), 57.2), (slope(57.2) + 0.5, 57.0), (0.0, 56.4)]
    inner = [(2.5, 55.8), (12.5, 73.5), (12.5, 81.6), (2.6, 89.2)]
    tray = geo.prism("tray", t + inner, "x", x0, x1, cream)
    wall = [(2.4, 86.2), (10.0, 80.4), (10.0, 74.1), (2.4, 60.65)]  # behind the thickness of the moulding
    ends = [geo.face("trayend", [(x, p, q) for p, q in wall], (n, 0, 0), cream) for x, n in ((x0, 1), (x1, -1))]
    tools = []
    for s in DRIVES:
        tools.append(geo.box("s", (91, 30, 6.3), (u(s + 45.5), 6, 74.1), None, 0))
    geo.cut(tray, tools, cream)
    geo.cut(tray, [geo.box("s", (30, 30, 18.7), (u(s + 46), 6, 67.3), None, 0) for s in DRIVES], cream)
    geo.cut(tray, [geo.box("s", (24.4, 30, 6.8), (u(s + 79.6), 6, 62.1), None, 0) for s in DRIVES], m["void"])
    geo.cut(tray, [geo.box("s", (5.6, 30, 1.3), (u(s + 9.4), 6, 61.4), None, 0) for s in DRIVES], m["void"])
    geo.cut(tray, [geo.box("s", (10.2, 30, 2.3), (u(x), 10, 76.2), None, 0) for x in (31, 61.2)], cream)
    geo.shade(tray, math.radians(20))
    out = [ob, *nook, tray, *ends]
    for s in DRIVES:  # finger notch above and below the slot
        a, b = u(s + 31), u(s + 61)
        out.append(geo.prism("lip", [(7.2, 86.4), (10.0, 80.4), (12.2, 80.4), (12.2, 86.4)], "x", a, b, cream, 0.3, 1))
        out.append(geo.prism("lip", [(12.2, 71.8), (9.6, 71.8), (8.0, 67.9), (3.6, 67.2), (4.4, 66.4), (12.2, 66.4)], "x", a, b, cream, 0.3, 1))
    out.append(mark(m, arts, "front", 24.6, (u(45.2), -0.06, 102.4)))
    n = geo.Vector((0, -17.7, 10.0)).normalized()
    up = geo.Vector((0, 10.0, 17.7)).normalized()
    for name, x in (("power", 31), ("hard", 61.8)):
        at = geo.Vector((u(x), slope(69.6), 69.6)) + n * 0.06
        out.append(mark(m, arts, name, 2.7, at, (1, 0, 0), up))
    return out


def grille(m):
    """Lower front moulding: four rows of eight slots, bars standing proud between them, a lip at the foot."""
    w = BW + 0.6
    ob = geo.box("grille", (w, 2.4, 34), (0, 24.4, 3.2), m["cream"], 0.4, 1)
    cells = []
    for z in (10.6, 16.4, 22.2, 28.0):
        for i in range(8):
            cells.append(geo.box("s", (38.4, 20, 2.3), ((i - 3.5) * 41.5, 26, z - 0.6), None, 0))
    geo.cut(ob, cells, m["cream"])
    out = [ob, geo.box("griplip", (w, 9.4, 6.2), (0, 24.7, 3.0), m["cream"], 1.0, 2)]
    for s in (-1, 1):
        out.append(geo.box("cheek", (2.4, 6, 34), (s * (w / 2 - 1.2), 26.5, 3.2), m["cream"], 0.4, 1))
    for z in (12.7, 18.5, 24.3):
        out.append(geo.box("bar", (w - 5, 4.2, 3.0), (0, 22.4, z), m["cream"], 1.0, 2))
    out.append(geo.box("fill_grille", (w - 8, 1, 28), (0, 26.8, 6), m["void"], 0))
    return out


def cover(m):
    """Sheet cover in one piece: top, flanks, the fold under the overhang and the skirts below."""
    a, b = W / 2 - 0.2, BW / 2
    t = 1.0
    half = [(-b, STEP + 0.4), (-a, STEP + 0.4), (-a, H), (a, H), (a, STEP + 0.4), (b, STEP + 0.4)]
    path = fillet(half[::-1], [2.4, 3.0, 3.0, 2.4], 4)
    out = [geo.prism("cover", sheet(path, t), "y", SEAM + 0.5, D, m["cover"])]
    for s in (-1, 1):
        pts = [(29.5, 3.4), (REAR, 3.4), (REAR, STEP + 1.3), (29.5, STEP + 1.3)]
        if s > 0:
            p0, p1 = PORTS
            pts = [(29.5, 3.4), (p0, 3.4), (p0, STEP - 0.6), (p1, STEP - 0.6), (p1, 3.4), (REAR, 3.4), (REAR, STEP + 1.3), (29.5, STEP + 1.3)]
        x0, x1 = sorted((s * (b - t), s * b))
        out.append(geo.prism("skirt", pts, "x", x0, x1, m["cover"]))
        if s > 0:  # the edges at the ports are folded in
            for y0, y1 in ((p0 - 3.2, p0), (p1, p1 + 3.2)):
                out.append(geo.box("fold", (5.6, y1 - y0, STEP - 4), (b - 2.5, (y0 + y1) / 2, 3.4), m["cover"], 0.9, 2))
    neck = [geo.xz(geo.rrect(W - 2 * i, H - STEP - 2 * i, 4, 4, 0, (H + STEP) / 2 + 0.2), y) for i, y in ((1.7, SEAM - 0.5), (1.7, SEAM + 1.4))]
    out.append(geo.loft("joint", neck, m["seam"], False, False))
    return out


def side_screws(m, arts, s):
    """The two painted screws of one skirt (s -1 left, 1 right) with their cup washers."""
    out = []
    for y in (57.0, 365.0):
        x = s * BW / 2

        def ring(r, d, x=x, y=y, s=s):
            return [geo.Vector((x + s * d, y + r * math.cos(math.tau * i / 16), 18.5 + r * math.sin(math.tau * i / 16))) for i in range(16)]

        out.append(geo.loft("washer", [ring(6.0, -0.2), ring(6.0, 0.5), ring(5.2, 1.3), ring(4.0, 1.5), ring(3.9, 2.0), ring(2.4, 2.9)], m["cover"], False, True))
        out.append(geo.decal("d_cross", 4.4, 4.4, (x + s * 2.95, y, 18.5), (0, s, 0), (0, 0, 1), m["decal"], arts["cross"][0]))
    return out


def drive(m):
    """What shows of one 3.5 in drive through the front: eject button, disk well, spindle hub. Origin at the left end of its slot."""
    a = []
    a.append(geo.box("eject", (23.4, 9, 5.8), (79.6, 5.0, 62.6), m["cream"], 0.6, 2))
    # the well: five dark walls, taken out when the case opens
    z0, z1 = 66.6, 86.0
    f, r = [(x, 11.5, z) for x, z in ((-0.6, z0), (91.6, z0), (91.6, z1), (-0.6, z1))], [(x, 53.0, z) for x, z in ((-7, z0), (98, z0), (98, z1), (-7, z1))]
    for q, n in (((0, 1), (0, 0, 1)), ((1, 2), (-1, 0, 0)), ((2, 3), (0, 0, -1)), ((3, 0), (1, 0, 0))):
        a.append(geo.face("fill_well", [f[q[0]], f[q[1]], r[q[1]], r[q[0]]], n, m["void"]))
    a.append(geo.face("fill_well", r, (0, -1, 0), m["void"]))
    a.append(geo.box("fill_bed", (88, 36, 2.4), (45.5, 33, 70.0), m["bed"], 0.4, 1))
    a.append(geo.cylinder("fill_hub", 13.5, 72.4, 74.2, "z", m["zinc"], (46, 29.5), 24, 0))
    a.append(geo.cylinder("fill_pin", 2.4, 74.2, 76.4, "z", m["zinc"], (46, 27.5), 10, 0))
    for x in (10, 81):
        a.append(geo.box("fill_guide", (13, 4.5, 3.8), (x, 17.5, 73.6), m["dark"], 0.4, 1))
        a.append(geo.box("fill_guide", (5, 3, 2.2), (x + 8, 15.5, 75.4), m["bed"], 0.3, 1))
    return a


def drives(m, arts):
    out = []
    for s in DRIVES:
        for p in drive(m):
            out.append(geo.move(p, (u(s), 0, 0)))
    for x, c in ((31, "green"), (61.2, "led")):  # lenses of the lamps
        out.append(geo.box("led", (9.7, 6, 1.9), (u(x), 13.6, 76.4), m[c], 0.2, 1))
    # power button: a cap on the switch of the supply
    cap = geo.box("button", (22.2, 9.4, 10.6), (u(347.8), 3.9, 102.1), m["button"], 1.3, 3)
    out += [cap, geo.box("stem", (8, 16, 6), (u(347.8), 15.5, 104), m["dark"], 0)]
    out.append(mark(m, arts, "io", 4.3, (u(347.8), -0.87, 107.2)))
    out.append(geo.box("fill_front", (W - 14, 1, 24), (0, 19, 38.5), m["void"], 0))
    return out


def chassis(m):
    """Steel tray with its side walls and the low front flange, and four rubber feet."""
    w = 2 * WALL
    out = [geo.box("pan", (w, REAR - 32, 1), (0, (REAR + 32) / 2, 3.2), m["galv"], 0),
           geo.box("panfront", (w, 1, 32), (0, 34.6, 3.2), m["galv"], 0),
           geo.box("wall", (1, REAR - 72, 104), (-WALL + 0.5, (REAR + 36) / 2, 3.2), m["galv"], 0),
           geo.box("wall", (1, REAR - 72, 104), (WALL - 0.5, (REAR + 36) / 2, 3.2), m["galv"], 0)]  # fmt: skip
    for x in (-150, 150):
        for y in (62, 352):
            out.append(geo.cylinder("foot", 9, 0, 3.4, "z", m["rubber"], (x, y), 20))
    return out
