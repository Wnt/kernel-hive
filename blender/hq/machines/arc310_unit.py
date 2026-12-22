"""Archimedes 310 system unit: front fascia with the drive opening, front moulding, lid, base pan.

Case frame, millimetres: x 0 in the middle, y 0 the foot of the raked front (at z 58), z 0 the bottom
of the case without its feet. Solved from nine photographs together, see arc310.sources.md.
The fascia is drawn upright and square ("flat") and then laid over by `rake`.
"""

import math

import geo
import ports
from commodore import plate

HW, D, H = 179.2, 406.0, 97.0
FOOT = 7.0
RAKE, DROP = 0.17, 0.18  # the front leans back; its grooves fall towards the rear
SEAM = 73.7  # joint of the lid behind the front moulding
FW, F0, F1, FD = 181.6, 53.0, 91.0, 61.0  # fascia: half width, bottom, top, depth
G1, G2, G3 = 85.3, 68.6, 60.2  # its three grooves


def pocket(name, loops, mat):
    """Lining of a recess: open at the first loop, closed at the last, its faces looking inwards."""
    ob = geo.loft(name, loops, mat, False, True)
    mid = sum((geo.Vector(p) for p in loops[0]), geo.Vector()) / len(loops[0])
    if sum(p.area * p.normal.dot(mid - p.center) for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def rake(ob):
    for v in ob.data.vertices:
        x, y, z = v.co
        v.co.y = y + RAKE * (z - 58)
        v.co.z = z - DROP * max(y, 0)
    return ob


def fascia(m, arts):
    k, zc = m["grey"], (F0 + F1) / 2

    def lp(i, y, r=3.6):
        return geo.xz(geo.rrect(2 * (FW - i), F1 - F0 - 2 * i, max(r - i, 0.6), 4, 0, zc), y)

    t = 2.5
    loops = [lp(i, a, 4.4) for i, a in geo.edge_arc(3.6, 4)]
    loops += [lp(0, FD - 0.6, 4.4), lp(0.6, FD, 4.4), lp(t, FD), lp(t, t), lp(t + 3, t)]
    ob = geo.loft("fascia", loops, k)
    gr = [(G1, 0.9), (G2, 0.9), (G3, 0.9)]
    d, r = 0.9, 2.8  # one cutter goes round front and flanks, following the rounded corners
    path = [(FW - d - r + r * math.cos(math.radians(a)), d + r + r * math.sin(math.radians(a))) for a in range(0, -91, -30)]
    path = [(FW - d, FD + 9), *path]
    u = [(-FW - 9, FD + 9), (-FW - 9, -9), (FW + 9, -9), (FW + 9, FD + 9), *path, *[(-x, y) for x, y in path[::-1]]]
    for z, w in gr:
        geo.cut(ob, [geo.prism("s", u, "z", z - w, z, None)], k)
    geo.cut(ob, [geo.box("s", (0.9, 4, G1 - G2 - 0.85), (x, -1.1, G2 - 0.02), None, 0) for x in (-164.3, 42.5, 153.2)], k)
    lx0, lx1 = -139.6, -63.7
    geo.cut(ob, [geo.box("s", (lx1 - lx0, 4, G1 - G2 - 0.85), ((lx0 + lx1) / 2, -1.2, G2 - 0.02), None, 0)], k)
    # ribbed band: a shallow recess with the ribs set in it, plain round the lamp and the button
    bands = [(-175.6, 109.2), (147.2, 175.4)]
    geo.cut(ob, [geo.box("s", (b - a, 4, G2 - G3 - 1.5), ((a + b) / 2, -1.3, G3 + 0.75), None, 0) for a, b in bands], k)
    out = [ob]
    for a, b in bands:
        pts, x = [], a + 0.2
        while x < b - 1.6:
            pts += [(x, 0.66), (x + 0.28, 0.02), (x + 1.42, 0.02), (x + 1.7, 0.66)]
            x += 2.0
        out.append(geo.loft("ribs", [[geo.Vector((q, y, z)) for q, y in [*pts, (b, 0.8), (a, 0.8)]] for z in (G3 + 0.72, G2 - 0.74)], k, False, False))
    # drive opening, lamp slot, power window, button slot: right through the wall
    dx0, dx1 = 51.7, 145.3
    geo.cut(ob, [geo.box("s", (dx1 - dx0, 14, G1 - G2 - 0.9), ((dx0 + dx1) / 2, 0, G2 + 0.5), None, 0)], k)
    geo.cut(ob, [geo.prism("s", geo.rrect(5.6, 1.5, 0.7, 2, 112.6, 62.9), "y", -5, 9, None),
                 geo.box("s", (25.4, 14, 6.2), (132.9, 0, 59.4), None, 0),
                 geo.box("s", (4.8, 14, 1.6), (-70.85, 0, 81.2), None, 0)], k)  # fmt: skip
    out += drive(m, dx0, dx1)
    out += [geo.box("dlamp", (6.4, 1.2, 2.4), (112.6, 1.6, 61.7), m["amber"], 0), geo.box("plamp", (5.6, 1.2, 2.4), (-70.85, 1.2, 80.8), m["lamp"], 0),
            geo.prism("eject", [(-3.6, 59.8), (-3.6, 63.0), (-1.7, 65.3), (9, 65.3), (9, 59.8)], "x", 120.7, 145.1, m["button"], 0.3, 2)]  # fmt: skip
    out += lab(m, arts, lx0, lx1)
    return [rake(o) for o in out]


def lab(m, arts, x0, x1):
    """Label sheet with its lamp window left open."""
    w, z0, z1, y = 74.8, G2 + 0.47, G1 - 0.44, 0.62
    cx = (x0 + x1) / 2
    wx0, wx1, wz0, wz1 = -73.25, -68.45, 81.2, 82.8
    u0, v0, u1, v1 = arts["label"][0]
    out = []
    a, b = cx - w / 2, cx + w / 2
    xs, zs = (a, wx0, wx1, b), (z0, wz0, wz1, z1)  # nine fields without the middle one: every corner is shared
    for p, q, r, s in [(xs[i], xs[i + 1], zs[j], zs[j + 1]) for i in range(3) for j in range(3) if (i, j) != (1, 1)]:
        rect = (u0 + (u1 - u0) * (p - a) / w, v0 + (v1 - v0) * (r - z0) / (z1 - z0), u0 + (u1 - u0) * (q - a) / w, v0 + (v1 - v0) * (s - z0) / (z1 - z0))
        out.append(geo.decal("p_label", q - p, s - r, ((p + q) / 2, y, (r + s) / 2), (1, 0, 0), (0, 0, 1), m["plate"], rect))
    return out


def drive(m, x0, x1):
    """What lines the opening: two lips that curve in to the slot, and the hollow for the fingers at the right."""
    k, xm = m["grey"], 120.5
    z0, z1 = G2 + 0.5, G1 - 0.4

    def arc(cz, sgn, ry, rz):
        return [(ry * (1 - math.cos(math.radians(a))), cz + sgn * rz * math.sin(math.radians(a))) for a in range(0, 91, 15)]

    low = [(0.1, z0 - 0.6), *arc(z0 + 0.6, 1, 5, 3.7), (6, z0 + 4.3), (6, z0 - 0.6)]
    top = [(0.1, z1 + 0.5), *arc(z1 - 0.8, -1, 4, 4.4), (6, z1 - 5.2), (6, z1 + 0.5)]
    out = [geo.prism("lipl", low, "x", x0 - 0.2, xm, k), geo.prism("lipt", top, "x", x0 - 0.2, xm, k)]
    out.append(geo.prism("scoop", [(0.3, z0 - 0.6), (0.3, z0), (9, z0 + 1.2), (9, z0 - 0.6)], "x", xm - 0.2, x1 + 0.2, k))
    for x in (x0 - 1.0, x1 + 0.0):
        out.append(geo.box("cheek", (1.2, 6.5, z1 - z0 + 1), (x + 0.5, 4.5, z0 - 0.5), k, 0))
    return out


def front(m):
    """Cream moulding behind the fascia: the sloping cap on top and the part that shows below."""
    k = m["cream"]
    arc = [(29.6 + 4 * math.cos(math.radians(a)) - 0.0, 91.6 + 4 * math.sin(math.radians(a))) for a in range(180, 86, -18)]
    outer = [(SEAM - 0.4, 97), *arc[::-1], (26.0, 90.2), (29, 88.8), (29, 32.4), (29.9, 30.2), (32, 29.3), (47, 28.9), (SEAM - 0.4, 28.6)]
    inner = [(SEAM - 0.4, 94.4), (37, 92.8), (37, 32), (SEAM - 0.4, 31.2)]
    sides = []
    ob = geo.prism("front", [*outer, (SEAM - 0.4, 31.2), (37, 32), (37, 92.8), inner[0]], "x", -HW + 0.2, HW - 0.2, k, 0.7, 2)
    geo.cut(ob, [geo.box("s", (112, 24, 31), (98.5, 34, 52), None, 0)], k)  # the drive looks through
    # seven slots under the left end of the fascia, seen only from below
    geo.cut(ob, [geo.box("s", (4.4, 14, 9), (-121.1 + 7.0 * i, 39.5, 25.5), None, 0) for i in range(7)], k)
    for s in (-1, 1):
        a, b = sorted((s * (HW - 0.4), s * (HW - 2.9)))
        sides.append(geo.prism("frontside", [(SEAM - 0.4, 94.6), (36, 93), (36, 31.8), (SEAM - 0.4, 31)], "x", a, b, k))
    return [ob, *sides]


def vents(z0, z1, n, h, cols, side, r=0.0):
    """Cutters: n slots of height h between z0 and z1, in the columns (y0, y1)."""
    p = (z1 - z0 - h) / (n - 1)
    x = side * HW
    return [geo.box("s", (9, b - a, h), (x, (a + b) / 2, z0 + p * i), None, r, 1) for a, b in cols for i in range(n)]


FRONT_COLS, REAR_COLS = ((93.7, 119.6), (122.4, 148.2)), ((300.3, 324.3), (326.9, 350.9), (353.5, 377.6))
LOW_FRONT, LOW_REAR = ((93.5, 119.5), (122.6, 148.3)), ((299.3, 324.6), (327.0, 352.2), (354.6, 379.9))
RECESS = (121.0, -3.4, -124.5)  # lid screws at the rear


def recess(x, top=94.4, g=0.0):
    """Outline of a screw recess, `g` larger all round: a square mouth in the lid's fold, a wider tray under it in the bezel."""
    a, b = 4.9 + g, 6.4 + g
    return [(x - a, top), (x + a, top), (x + a, 90.2), (x + b, 88.7 - g), (x - b, 88.7 - g), (x - a, 90.2)]


def lid(m):
    """Steel lid: one sheet folded round top and sides, its rear edge turned down over the bezel."""
    k, t = m["lid"], 1.0
    z0 = 29.0

    def prof(i, r):
        n = 4
        w = HW - i
        a = [(w, z0)] + [(w - r + r * math.cos(math.radians(q)), H - i - r + r * math.sin(math.radians(q))) for q in range(0, 91, 90 // n)]
        return a + [(-x, z) for x, z in a[::-1]]

    def ring(y, edge=0.0):  # `edge` thins the top sheet to a knife where the turned-down rear edge takes over
        return geo.xz([*prof(0, 2.6), *((x, z + edge if abs(x) < HW - 2.5 else z) for x, z in prof(t, 1.6)[::-1])], y)

    ob = geo.loft("lid", [ring(SEAM + 0.5), ring(D - 2.6), ring(D - 1.2, 0.95)], k)
    # the turned-down edge laps 1 mm over the bezel and stands 0.25 mm proud of it
    e = D + 0.25
    fold = [(D - 2.4, H - 0.4), (D - 1.2, H - 0.03), (D - 0.4, H - 0.5), (e, H - 1.9), (e, 89.6), (e - 1, 89.6), (e - 1, H - 2.3), (D - 2.4, H - 1)]
    lip = geo.prism("lidlip", fold, "x", -HW + 0.9, HW - 0.9, k)
    for s in (-1, 1):
        geo.cut(ob, vents(37.2, 84.3, 11, 2.6, FRONT_COLS, s), k)
        geo.cut(ob, vents(37.2, 84.3, 11, 2.6, REAR_COLS, s), k)
        geo.cut(ob, [geo.box("s", (9, 8.0, 10.6), (s * HW, 82.6, 49.2), None, 0)], k)
    out = []
    for x in RECESS:
        geo.cut(lip, [geo.box("s", (9.8, 8, 7.4), (x, D - 1, 87), None, 0)], k)
        out.append(pocket("dish", [geo.xz(recess(x), D - 0.05), geo.xz([(x + (a - x) * 0.97, b) for a, b in recess(x, 94.2)], D - 4.4)], k))
    for s in (-1, 1):  # dish round the side screws, with its scooped lower edge
        a = [geo.Vector((s * (HW + 0.02), y, z)) for y, z in ((78.6, 49.2), (86.6, 49.2), (86.6, 59.8), (78.6, 59.8))]
        b = [geo.Vector((s * (HW - 3.4), y, z)) for y, z in ((78.8, 52.4), (86.4, 52.4), (86.4, 59.6), (78.8, 59.6))]
        out.append(pocket("sidedish", [a, b], k))
    return [ob, lip, *out]


def side_screw(m, arts, s, y=82.4, z=55.4):
    x, r = s * (HW - 3.4), 3.0
    ob = geo.cylinder("sscrew", r, *sorted((x, x + s * 1.7)), "x", m["steel"], (y, z), 14, 0.5)
    rect = arts["cross"][0]
    return [ob, geo.decal("d_cross", 4, 4, (x + s * 1.76, y, z), (0, 1, 0), (0, 0, 1), m["decal"], rect)]


def screws(m, arts):
    out = []
    for x in RECESS:
        out += ports.screw(m, arts, x, 91.7, D - 4.5, 2.6, 2.4)
    return out + side_screw(m, arts, -1) + side_screw(m, arts, 1)


def base(m):
    """Lower tray: cream front end, then the painted steel pan with its vents, and four ribbed feet."""

    def tray(y0, y1, i, mat, name):
        w, t = HW - 0.2 - i, 1.2
        o = [(w, 2), (w, 22.4), (w - 0.6, 24.2), (w - 4.4, 27.4)]
        n = [(w - 4.4, 26.0), (w - 1.6, 23.6), (w - t, 22.0), (w - t, t)]
        pts = [(w - 2, 0), *o, *n]
        return geo.prism(name, [*pts, *[(-a, b) for a, b in pts[::-1]]], "y", y0, y1, mat)

    pan = tray(73.1, 393.2, 0, m["lid"], "pan")
    for s in (-1, 1):
        geo.cut(pan, vents(4.5, 15.6, 3, 2.6, LOW_FRONT, s), m["lid"])
        geo.cut(pan, vents(5.9, 17.0, 3, 2.6, LOW_REAR, s), m["lid"])
    nose = tray(50.0, 72.7, 0, m["cream"], "nose")
    x0 = HW - 0.2
    w = [(x0 - 2, 0), (x0, 2), (x0, 22.4), (x0 - 0.6, 24.2), (x0 - 4.4, 27.4)]
    w += [(-a, b) for a, b in w[::-1]]
    face = geo.prism("noseface", w, "y", 48, 51.6, m["cream"])
    # round hole in the nose for the keyboard plug
    kx, kz = KEY
    geo.cut(face, [geo.cylinder("s", 8, 40, 60, "y", None, (kx, kz), 28)], m["cream"])
    out = [pan, nose, face]
    for s in (-1, 1):  # side rails seen in the groove above the pan
        a, b = sorted((s * (HW - 3.6), s * (HW - 2.4)))
        out.append(geo.box("rail", (b - a, 392 - 48, 8), ((a + b) / 2, (392 + 48) / 2, 25), m["lid"], 0))
    for x, y in FEET:
        n = 16
        prof = [(11.5, 0.2), (11.5, -2), (9.6, -2.3), (10.6, -FOOT + 0.8), (9.8, -FOOT), (7.4, -FOOT), (7.0, -FOOT + 1), (4.6, -FOOT + 1), (4.2, -FOOT)]
        rings = [geo.xy([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z) for r, z in prof]
        out.append(geo.loft("foot", rings, m["rubber"], False, True))
    return out + under(m)


KEY = (141.0, 18.2)  # keyboard socket
FEET = ((-145, 92.8), (145, 92.8), (145, 388 - 1.5), (-145, 388 - 1.5))


def under(m):
    """Screws, pressed dimples and the approval label on the bottom of the pan."""
    out = []

    def disc(x, y, r, z, mat):
        p = geo.cylinder("uscrew", r, z, 0.3, "z", mat, (x, y), 12)
        out.append(p)

    for x, y in ((8, 79.8), (170, 79.4), (-162, 177.6), (-90, 177.6), (170, 231.8), (-74, 251.6), (-163.5, 377), (20.7, 397.5)):
        disc(x, y, 3.2, -0.9, m["tin"])
    for x, y in ((-120, 103.5), (-102.6, 103), (-90, 120), (-120.6, 135.2), (-103.2, 135.2)):
        disc(x, y, 3.6, -0.15, m["grout"])
    return out


def fills(m, arts):
    """Black stand-ins for what is not modelled: the inside behind vents and drive opening, the keyboard socket."""
    v = m["void"]
    out = [geo.box("fill_core", (2 * HW - 11, 316, 88), (0, 230, 3), v, 0), geo.box("fill_drive", (124, 3, 40), (98.5, 34, 50), v, 0),
           geo.box("fill_low", (2 * HW - 3.8, 316, 2.2), (0, 230, 1.3), v, 0), geo.box("fill_fan", (90, 26, 20), (-92, 54, 40), v, 0)]  # fmt: skip
    slot = [geo.box("fill_slot", (68, 6, 2.2), (86, 26, 75.6), m["socket"], 0.4, 1), geo.box("fill_catch", (15, 6, 2), (129, 27, 73.5), m["dark"], 0.4, 1)]
    kx, kz = KEY
    sock = [geo.box("fill_ksock", (22, 6, 22), (kx, 57, kz - 11), m["dark"], 0)]
    return out + slot + sock


def far(mat):
    def sect(y, w, z0, z1):
        return geo.xz([(w, z0), (w, z1), (-w, z1), (-w, z0)], y)

    body = geo.loft("f", [sect(SEAM, HW, 27, H), sect(D, HW, 27, H)], mat)
    cap = geo.prism("f", [(26, 90), (27, 95), (SEAM + 0.1, H), (SEAM + 0.1, 28), (30, 30)], "x", -HW, HW, mat)
    pan = geo.prism("f", [(HW - 2, 0), (HW, 2), (HW, 23), (HW - 4, 27.4), (-HW + 4, 27.4), (-HW, 23), (-HW, 2), (-HW + 2, 0)], "y", 48, D, mat)

    def lp(i, y):
        return geo.xz(geo.rrect(2 * (FW - i), F1 - F0 - 2 * i, 2, 1, 0, (F0 + F1) / 2), y)

    fr = rake(geo.loft("f", [lp(1.6, 0), lp(0, 2), lp(0, FD)], mat))
    return [body, cap, pan, fr]
