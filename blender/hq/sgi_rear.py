"""Rear of the SGI Indy: sheet metal, every connector, and the plugs that go into them.

SCALED    laid out in the pixels of Commons "SGI indy back.jpg" (2353 wide).
MEASURED  mating faces, contact pitch and count: DE/DA/DB-size shells, 13W3, 8-way modular
          jack, mini-DIN and IEC 60320 C14 (their standards).
ESTIMATED how far the shells and standoffs stand out; moulding of the cable plugs.
"""

import math

import geo
from parts import mark, wide

SLOPE = math.tan(math.radians(10))


def dee(w, h, r=1.7, seg=2):
    """D-sub outline about its centre, x/z, wide side up."""
    dx = (h - 2 * r) * SLOPE
    out = []
    corners = ((-w / 2 + r + dx, -h / 2 + r, 180, 260), (w / 2 - r - dx, -h / 2 + r, 280, 360),
               (w / 2 - r, h / 2 - r, 0, 90), (-w / 2 + r, h / 2 - r, 90, 180))  # fmt: skip
    for x, z, a, b in corners:
        for i in range(seg + 1):
            t = math.radians(a + (b - a) * i / seg)
            out.append((x + r * math.cos(t), z + r * math.sin(t)))
    return out


def dsub(m, arts, x, y, z, size, face, out=5.4, nuts=7.0, gold=False):
    """Female connector looking +Y: folded flange, drawn shell, insulator with its contacts,
    and hollow hexagonal standoffs `nuts` long."""
    w, h = size

    def at(d, yy, r=1.7):
        return [geo.Vector((x + a, yy, z + b)) for a, b in dee(w + d, h + d, r + d / 2)]

    loops = [at(3.4, y - 0.4, 2.0), at(3.4, y + 0.7, 2.0), at(2.6, y + 1.1), at(1.3, y + 1.4), at(0.9, y + 2.2),
             at(0.9, y + out - 0.3), at(0.5, y + out), at(0.1, y + out), at(0, y + out - 0.8)]  # fmt: skip
    made = [geo.loft("shell", loops, m["steel"], False, True)]
    made.append(mark(m, arts, face, h, (x, y + out - 0.72, z), (-1, 0, 0)))
    if nuts:
        for s in (-1, 1):
            c = (x + s * (w / 2 + 4.6), z)
            made.append(geo.cylinder("nut", 2.4, y, y + nuts, "y", m["gold" if gold else "steel"], c, 6))
            made.append(geo.cylinder("bore", 1.25, y + nuts, y + nuts + 0.06, "y", m["dark"], c, 10))
    return made


def ring(name, r1, r0, y0, y1, c, mat, n=16, depth=2.0):
    """Turned collar with a real bore."""

    def at(r, y):
        q = [2 * math.pi * i / n for i in range(n)]
        return [geo.Vector((c[0] + r * math.cos(a), y, c[1] + r * math.sin(a))) for a in q]

    e = min(0.35, (r1 - r0) / 3)
    loops = [at(r1, y0), at(r1, y1 - e), at(r1 - e, y1), at(r0 + e / 2, y1), at(r0, y1 - e), at(r0, y1 - depth)]
    return geo.loft(name, loops, mat, False, True)


def din(m, arts, x, y, z, face):
    return [
        ring("din", 5.6, 4.7, y - 0.4, y + 1.3, (x, z), m["steel"], 18, 1.2),
        mark(m, arts, face, 9.8, (x, y + 0.2, z), (-1, 0, 0)),
    ]


def slot(w, h, x, y, z, r=1.2):
    return geo.prism("s", geo.rrect(w, h, min(r, h * 0.49), 1 if h < 5 else 2, x, z), "y", y - 6, y + 4, None)


def rear(m, arts, b, thin=False):
    """Seen from behind, so +x is on the left. Returns the parts by owner: panel, psu, board,
    gfx. `thin` makes the panel sheet metal that the connectors can leave."""
    y = b
    p, ps, bd, gf = [], [], [], []

    def X(px, row=1250):
        return -(px - 1127) * (0.180 + 0.006 * (row - 1100) / 300)

    def Z(py):
        return 4.2 + (1400 - py) * 0.207

    def slab(x0, x1, z0, z1, yy, mat, t=2.0, r=0.4):
        return geo.box("p", (abs(x1 - x0), t, z1 - z0), ((x0 + x1) / 2, yy - t / 2, z0), m[mat], r, 1)

    def hole(px, py, rad, n=10):
        return geo.cylinder("s", rad, y - 6, y + 4, "y", None, (X(px, py), Z(py)), n)

    def screw(px, py, rad=2.9):
        c = (X(px, py), Z(py))
        head = geo.cylinder("screw", rad, y + 0.8, y + 2.6, "y", m["steel"], c, 12, 0.7)
        cross = [
            geo.box("x", (*q,), (c[0], y + 2.62, c[1] - q[2] / 2), m["dark"], 0) for q in ((3, 0.1, 0.7), (0.7, 0.1, 3))
        ]
        return [head, *cross]

    split = X(1646)
    dots = [(px, py) for px in (591, 647, 903, 958, 1014, 1070) for py in (1229, 1265)]
    dots += [(px, 1379) for px in (671, 719, 845, 893, 1010, 1116, 1276, 1323, 1370, 1481, 1527)]
    cuts = [hole(px, py, 2.3) for px, py in dots if px != 647]
    cuts += [slot(4.6, 1.7, X(px, 1301), y, Z(1301), 0.8) for px in (158, 225, 292, 359, 427, 495)]
    jacks = (954, 1067)
    mouth = [(-6, -4.6), (-3.1, -4.6), (-3.1, -6.6), (3.1, -6.6), (3.1, -4.6), (6, -4.6), (6, 4.2), (-6, 4.2)]
    plate = slab(194.5, split + 0.5, 3.5, 67.4, y + 0.4, "zinc", 1.2, 0)
    geo.cut(plate, cuts, m["zinc"])
    # clearances for the connectors
    gaps = [
        (370, 1248, 41.6, 11.8),
        (772, 1257, 41, 11),
        (777, 1336, 27.8, 11.6),
        (1430, 1258, 41.6, 11.8),
        (1430, 1340, 43.4, 9.8),
    ]
    gaps += [(px, 1330, 15.6, 13.2) for px in jacks]
    for px, py, hw in ((370, 1248, 23.6), (777, 1336, 16.7), (1430, 1258, 23.6)):
        geo.cut(
            plate,
            [geo.cylinder("s", 2.3, y - 6, y + 4, "y", None, (X(px, py) + s * hw, Z(py)), 8) for s in (-1, 1)],
            m["zinc"],
        )
    rounds = [
        (176, 1244, 6),
        (626, 1322, 6),
        (546, 1330, 5),
        *((px, 1336, 4.2) for px in (197, 265, 331, 400, 467)),
    ]
    rounds += [(px, py, 6) for px in (1160, 1237) for py in (1266, 1326)]
    for px, py, w, h in gaps:
        geo.cut(plate, [slot(w, h, X(px, py), y, Z(py), 1)], m["zinc"])
    for q in rounds:
        geo.cut(plate, [hole(*q, 18)], m["zinc"])
    p.append(plate)
    # power supply: punched grille and C14 inlet
    case = slab(split - 0.5, -194.5, 3.5, 67.4, y + 0.4, "zinc", 3)
    vents = []
    for j, py in enumerate((1234, 1263, 1293, 1325, 1353, 1383)):
        for i, px in enumerate((1682, 1748, 1829, 1909, 1990, 2072, 2148)):
            if j < 1 or i > 1:
                vents.append(slot(6.4 if i == 0 else 12.8, 3.9, X(px, py), y, Z(py)))
    geo.cut(case, vents, m["zinc"])
    ps.append(case)
    ps.append(geo.box("in", (97, 1, 56), ((split - 194.5) / 2, y - (12 if thin else 3.6), 6), m["dark"], 0))
    if not thin:
        p.append(geo.box("fill_dark", (388.6, 1, 63), (0, y - 3.9, 3.6), m["dark"], 0))
    cx, cz = X(1716, 1339), Z(1339)
    geo.cut(case, [geo.box("s", (20, 12, 25), (cx, y, cz - 12.5), None, 0)], m["zinc"])
    body = geo.prism("inlet", geo.rrect(22.8, 28, 1.6, 3, cx, cz), "y", y - 6, y + 2.2, m["black"], 0.6, 2)
    keyed = [(-8.6, -9.8), (8.6, -9.8), (8.6, 6), (5, 10.2), (-5, 10.2), (-8.6, 6)]
    geo.cut(body, [geo.prism("s", [(cx + a, cz + c) for a, c in keyed], "y", y - 5, y + 6, None)], m["black"])
    ps.append(body)
    for dx, dz in ((-4.6, -2.5), (4.6, -2.5), (0, 3)):
        ps.append(geo.box("pin", (2, 6, 5), (cx + dx, y - 2.2, cz + dz - 2.5), m["steel"], 0.3, 1))
    # option slots: a cover plate, the finger recess beside it and a cross-head screw
    for a, c, h, s in ((126, 509, 98, 525), (644, 1035, 616, 1048)):
        p.append(slab(X(a, 1158), X(c, 1158), Z(1186), Z(1130), y + 0.95, "zinc", 1.2, 0.25))
        rim = [
            (X(h, 1158) + 6.4 * math.cos(q * math.pi / 10), Z(1158) + 6 * math.sin(q * math.pi / 10))
            for q in range(-5, 6)
        ]
        rim = [(X(a, 1158) + abs(u - X(h, 1158)) + 0.3, v) for u, v in rim]
        p.append(geo.prism("finger", rim, "y", y + 0.3, y + 0.52, m["zinc"], 0))
        p.append(geo.box("lip", (0.9, 0.5, 11.4), (X(a, 1158) + 0.3, y + 0.5, Z(1158) - 5.7), m["dark"], 0))
        p += screw(s, 1168)
    # graphics board
    gf += din(m, arts, X(176), y, Z(1244), "f_ser")
    vx, vz = X(370), Z(1248)
    gf += dsub(m, arts, vx, y, vz, (38, 8.3), "f_13w3", 6.2, 9)
    for k in (-14.6, 8.6, 14.6):  # coaxial contacts, first one on the photo's left
        gf.append(ring("coax", 2.6, 1.7, y + 5.3, y + 5.8, (vx - k, vz), m["gold"], 12, 0.4))
        gf.append(geo.cylinder("core", 0.75, y + 5.3, y + 6, "y", m["gold"], (vx - k, vz), 8))
    # main board, upper row
    bd.append(geo.box("yoke", (42, 1.4, 11.8), (X(771, 1255), y + 0.5, Z(1257) - 5.9), m["steel"], 0.4, 1))
    bd += dsub(m, arts, X(774), y + 0.8, Z(1259), (24.2, 8.3), "f_d15", 6.4, 0)
    for s in (-1, 1):
        bd.append(geo.cylinder("lock", 2.5, y + 1, y + 2.2, "y", m["steel"], (X(774) + s * 17, Z(1257)), 14))
        bd.append(geo.box("cut", (4, 0.1, 0.8), (X(774) + s * 17, y + 2.22, Z(1257) - 0.4), m["dark"], 0))
    # lower row
    for px in (197, 265, 331, 400, 467):
        c = (X(px, 1336), Z(1336))
        bd.append(ring("jack", 3.7, 1.75, y - 0.4, y + 2.2, c, m["steel"], 12, 1.4))
        bd.append(geo.cylinder("bore", 1.75, y + 0.7, y + 0.85, "y", m["dark"], c, 12))
    c = (X(546, 1330), Z(1330))
    bd.append(ring("rca", 4.5, 3.6, y - 0.4, y + 9, c, m["steel"], 22, 1.2))
    bd.append(ring("ins", 3.55, 1.6, y + 6, y + 8.4, c, m["yellow"], 20, 1.0))
    bd.append(geo.cylinder("bore", 1.6, y + 7.4, y + 7.5, "y", m["dark"], c, 12))
    bd += din(m, arts, X(626, 1322), y, Z(1322), "f_svid")
    bd += dsub(m, arts, X(777, 1336), y, Z(1336), (24.2, 8.0), "f_d60", 5.6, 7, gold=True)
    for px in jacks:
        x, z = X(px, 1330), Z(1330)
        shell = geo.box("rj", (15.6, 4.2, 13.2), (x, y - 1.2, z - 7.1), m["steel"], 0.3, 1)
        geo.cut(shell, [geo.prism("s", [(x + u, z + v) for u, v in mouth], "y", y - 2.6, y + 4, None)], m["dark"])
        bd += [shell, mark(m, arts, "f_rj", 9.4, (x, y - 2.5, z - 0.6), (-1, 0, 0))]
    for px in (1160, 1237):
        for py in (1266, 1326):
            bd += din(m, arts, X(px, py), y, Z(py), "f_ps2" if px == 1160 else "f_ser")
    bd += dsub(m, arts, X(1430), y, Z(1258), (38, 8.3), "f_d25", 6.0, 6)
    bd += dsub(m, arts, X(1430, 1340), y, Z(1340), (36, 6.4), "f_scsi", 5.6, 0)
    for s in (-1, 1):  # the SCSI socket's latch ears
        bd.append(geo.box("ear", (1.4, 5, 8.6), (X(1430, 1340) + s * 20.6, y + 2.6, Z(1340) - 4.3), m["steel"], 0.4, 1))
    # latch: housing with two ears and the padlock eye
    lx, lz = X(1225, 1146), Z(1146)
    shape = [(-14, 8), (-14, -4), (-10, -9), (10, -9), (14, -4), (14, 8)]
    lat = geo.prism("latch", [(lx + u, lz + v) for u, v in shape], "y", y - 0.5, y + 2.6, m["black"], 0.7, 2)
    geo.cut(lat, [geo.box("s", (19, 4, 12), (lx, y + 2.6, lz - 5.5), None, 1.2, 2)], m["dark"])
    p.append(lat)
    for s in (-1, 1):
        p.append(geo.box("ear", (4.4, 4.6, 7), (lx + s * 13.4, y + 1.6, lz + 3.4), m["black"], 0.9, 2))
    p.append(geo.box("bar", (33, 5, 2.6), (lx, y + 1.4, lz + 9), m["black"], 0.7, 2))
    eye = geo.move(
        ring("eye", 8, 4.6, -1.6, 1.6, (0, 0), m["steel"], 24, 3.2), (X(1227, 1160), y + 3.4, Z(1164)), (34, 0, 0)
    )
    p.append(eye)
    lf, q = (-1, 0, 0), y + 0.46

    def pic(name, px, py, h):
        p.append(mark(m, arts, name, h, (X(px, py), q, Z(py)), lf))

    pic("cube", 1376, 1158, 7.4)
    p.append(wide(m, arts, "sgk", 27, (X(1480, 1160), q, Z(1160)), lf))
    p.append(wide(m, arts, "corners", 39.5, (X(1456, 1140), q, Z(1137)), lf))
    pic("label", 1588, 1274, 43)
    for n, px, py in (("screen", 540, 1252), ("mouse", 1157, 1216), ("1", 1236, 1222), ("keys", 1158, 1375),
                      ("2", 1234, 1378), ("phones", 199, 1373), ("mic", 267, 1373), ("line", 335, 1372),
                      ("line", 402, 1372), ("line", 470, 1372), ("cam", 549, 1376), ("cam", 630, 1376),
                      ("cam", 778, 1377), ("phone", 953, 1376), ("net", 1065, 1378), ("par", 1428, 1299),
                      ("scsi", 1428, 1376)):  # fmt: skip
        pic("r_" + n, px, py, 5.4 if n != "screen" else 7.6)
    return {"panel": p, "psu": ps, "board": bd, "gfx": gf}


# --- plugs, each pointing +Y away from the panel at `at` ----------------------------


def sleeve(m, x, y, z, r, length, ribs=5):
    """Tapered, ribbed strain relief."""
    loops, n = [], 8
    for i in range(ribs * 2 + 1):
        t = i / (ribs * 2)
        rad = r * (1 - 0.38 * t) - (0.55 if i % 2 else 0)
        for d in (0, length / (ribs * 2) * 0.55):
            ring_ = [2 * math.pi * k / n for k in range(n)]
            loops.append(
                [geo.Vector((x + rad * math.cos(a), y + length * t + d, z + rad * math.sin(a))) for a in ring_]
            )
    return geo.loft("relief", loops, m["cable"])


def video_plug(m, at, w=46.0, h=15.0):
    """13W3 hood with thumbscrews; the cable leaves it at y + 52."""
    x, y, z = at
    rr = geo.rrect

    def lp(a, c, r, d):
        return geo.xz(rr(a, c, r, 3, x, z), y + d)

    hood = [
        lp(w - 2, h - 2, 2, 0),
        lp(w, h, 2.6, 0.9),
        lp(w, h, 2.6, 20),
        lp(w - 6, h, 3, 25),
        lp(18, h - 2, 4, 35),
        lp(15, 12, 5, 37),
    ]
    out = [geo.loft("hood", hood, m["cable"]), sleeve(m, x, y + 36, z, 6.4, 18)]
    for s in (-1, 1):
        c = (x + s * (w / 2 - 4.6), z)
        out.append(geo.cylinder("stem", 1.5, y - 1, y + 21, "y", m["cable"], c, 8))
        out.append(geo.cylinder("thumb", 3.4, y + 21, y + 30, "y", m["cable"], c, 10))
    for i in range(3):  # finger ridges on top and below
        out.append(geo.box("grip", (w - 18, 1.4, h + 0.9), (x, y + 6 + i * 4, z - h / 2 - 0.45), m["cable"], 0.4, 1))
    return out


def din_plug(m, at):
    """Moulded mini-DIN plug, flat on top; the cable leaves it at y + 34."""
    x, y, z = at
    pts = [(6.1 * math.cos(q * math.pi / 6), 6.1 * math.sin(q * math.pi / 6)) for q in range(12)]
    pts = [(x + a, z + min(c, 5.2)) for a, c in pts]
    body = geo.prism("dinplug", pts, "y", y + 1.6, y + 20, m["cable"], 0.8, 2)
    out = [
        body,
        geo.cylinder("skirt", 4.5, y - 1, y + 2, "y", m["cable"], (x, z), 14),
        sleeve(m, x, y + 19.6, z, 3.9, 14, 4),
    ]
    for i in range(3):
        out.append(geo.box("rib", (7, 1, 0.8), (x, y + 6 + i * 3, z + 4.9), m["cable"], 0.3, 1))
    return out
