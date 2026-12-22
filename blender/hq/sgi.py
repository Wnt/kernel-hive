"""Silicon Graphics parts: Indy system unit, 17-inch monitor, granite AT-101 keyboard,
three-button mouse, IndyCam.

MEASURED  Indy 3 x 16 x 14 in and 17-inch monitor 16.1 x 15.7 x 17.7 in, SGI Indy product
          guide 1994 (archive.org), whole inches for the system unit.
          Monitor shape front and rear, control strip order and vent layout: figure 30
          "Sony GDM17E11 Monitor", SGI monitor guide (erikarn.github.io/sgi).
SCALED    front, seam, louvres and badges from Commons "SGI indy front.jpg" and "Silicon
          Graphics Indy.jpg"; rear panel from "SGI indy back.jpg"; right flank from seller
          photos; monitor front from Commons "SGI Indy CRT Keyboard Mouse.jpg"; keyboard
          (part 9500900) from deskthority.net "Sgi granite 101.jpg", scaled by the 19.05 mm
          key pitch; IndyCam from Commons "IndyCam (1993).jpg".
ESTIMATED monitor depths behind the bezel (axonometric drawing), stand depth, mouse size
          and all relief. The museum's keyboard has Ctrl outside and Alt inside.
"""

import math

import geo
import pipeline as pl
from parts import connector, mark
from sgi_art import cube_paths

W, D, H = 406.0, 356.0, 76.0


def materials(a):
    g = {"grain": a}
    blue, gran = f"{a}/speck_blue.png", f"{a}/speck_gran.png"
    return {
        "blue": pl.material("blue", "#4296da", 0.56, speck=blue, normal=0.6, **g),
        "bluein": pl.material("blue_in", "#17486b", 0.7),
        "gran": pl.material("granite", "#bbbcb4", 0.56, speck=gran, **g),
        "kcase": pl.material("kcase", "#b3b6b3", 0.56, speck=gran, **g),
        "zinc": pl.material("zinc", "#c4c3bc", 0.42, 0.35, **g),
        "steel": pl.material("steel", "#c9c6bb", 0.3, 0.9),
        "gold": pl.material("gold", "#d3a02c", 0.35, 0.6),
        "chrome": pl.material("chrome", "#f4e9de", 0.3, 0.8),
        "dark": pl.material("dark", "#17171a", 0.6),
        "black": pl.material("black", "#232326", 0.42, **g),
        "cable": pl.material("cable", "#c3bfb0", 0.5),
        "ivory": pl.material("ivory", "#d9d6c6", 0.45),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sgi_decals.png", blend=True),
        "screen": pl.material("screen", "#14181c", 0.1),
        "tube": pl.material("tube", "#090b0d", 0.1),
        "plate": pl.material("plate", "#77786f", 0.5),
        "led": pl.material("led", "#3c5c46", 0.3),
        "key": pl.material("key", "#d6d2c5", 0.5, tex=f"{a}/at101.png"),
        "keymod": pl.material("keymod", "#9b9f9e", 0.5, tex=f"{a}/at101.png"),
    }


def wide(m, arts, name, w, at, *axes):
    """`mark` by the width of the print, which is what a photo gives."""
    return mark(m, arts, name, w / arts[name][1], at, *axes)


def badge(m, x, z, r, y):
    """Plated cube badge: round bars standing just proud of the case."""
    out = []
    for p in cube_paths(r * 0.93):
        out.append(geo.pipe("cube", [(x + a, z + b) for a, b in p], r * 0.112, y - r * 0.03, m["chrome"], 10, 0.9))
        geo.shade(out[-1], math.radians(50))
    return out


# --- system unit -----------------------------------------------------------


def seam(x, y):
    """Height of the slanting joint between lid and base."""
    return 26 + (x + 203) * 0.0553 + (y + D / 2) * 0.026


def system(m, arts):
    f, b = -D / 2, D / 2
    parts = []
    lid = [(-203, f), (196.5, f), (196.5, b + 5), (-203, b + 5)]
    base = [(-197, f), (-84, f), (203, f - 6), (199.5, b), (-197, b)]
    body = geo.hull("base", [(x, y, 2.5) for x, y in base], [(x, y, seam(x, y)) for x, y in base], m["blue"], 1.3)
    top = geo.hull("lid", [(x, y, seam(x, y) + 0.7) for x, y in lid], [(x, y, H) for x, y in lid], m["blue"], 1.5)
    core = [(-192, f + 4), (192, f + 4), (192, b - 4), (-192, b - 4)]
    parts.append(geo.hull("core", [(x, y, 20) for x, y in core], [(x, y, 62) for x, y in core], m["dark"]))
    # louvres: five in the lid, five in the base
    geo.cut(
        top,
        [geo.box("s", (107 if i < 4 else 113.5, 14, 2.3), (-144.2 if i < 4 else -141, f, 50.6 - 5.25 * i), None, 0) for i in range(5)],
        m["bluein"],
    )  # fmt: skip
    geo.cut(body, [geo.box("s", (104, 14, 2.2), (-136.4, f, 4.6 + 4.9 * i), None, 0) for i in range(5)], m["bluein"])
    # power button with its light pipe, volume triangles
    geo.cut(top, [geo.cylinder("s", 4.3, f - 5, f + 3, "y", None, (-172.7, 64.3), 28)], m["bluein"])
    geo.cut(top, [geo.box("s", (18, 5, 1.1), (-186.2, f, 63.8), None, 0)], m["bluein"])
    parts.append(geo.cylinder("pwr", 3.9, f + 0.3, f + 4, "y", m["black"], (-172.7, 64.3), 28, 0.4))
    parts.append(geo.box("pled", (6, 2, 0.9), (-181, f + 1.2, 63.9), m["dark"], 0))
    parts.append(geo.box("reset", (4.5, 2, 1.8), (-172.5, f + 1, 50.8), m["dark"], 0))
    for x, z, s in ((-121, 62.6, -1), (-106.6, 61.4, 1)):

        def tri(q):
            pts = [(-q, -q * 0.62), (q, -q * 0.62), (0, q * 1.08)]
            return [(x + a * s, z + c * s) for a, c in pts][::1]

        well = geo.prism("s", tri(7.2), "y", f - 4, f + 2, None)
        geo.cut(top, [well], m["dark"])
        parts.append(geo.prism("tri", tri(6.1), "y", f - 1.3, f + 3, m["black"], 0.8, 2))
    # floppy mouth in the right flank
    fl = f + 63
    geo.cut(top, [geo.box("s", (16, 97, 3.6), (196.5, fl, 52.5), None, 0)], m["dark"])
    geo.cut(top, [geo.box("s", (13, 33, 9), (196.5, fl - 1, 51.0), None, 0)], m["dark"])
    parts.append(geo.box("fd", (4, 86, 2.6), (191.5, fl, 53), m["black"], 0.3, 1))
    for y in (fl - 38, fl + 36):
        parts.append(geo.box("tick", (6, 2.2, 5), (199.6, y, seam(199, y) - 3), m["blue"], 0.6, 2))
    parts.append(geo.cylinder("dot", 0.9, 195, 202.7, "x", m["dark"], (fl + 28, 43), 10))
    slots = []
    for c in range(4):
        for r in range(6):
            slots.append(geo.box("s", (14, 24, 1.7), (201, b - 23 - 26.6 * c, 5 + 4.4 * r), None, 0))
    geo.cut(body, slots, m["dark"])
    geo.cut(top, [geo.box("s", (391, 30, 80), (0, b + 9, -12.3), None, 0)], m["blue"])
    geo.cut(body, [geo.box("s", (391, 30, 80), (0, b + 9, -4), None, 0)], m["blue"])
    parts += [body, top]
    yf = f - 0.25
    parts += badge(m, 104, 60, 9.0, f - 0.4)  # one Commons unit has it reglued further left
    parts.append(wide(m, arts, "indy", 48.5, (152.5, yf, 59.6)))
    base_y = f - 6 * (165 + 84) / 287 - 0.3
    parts.append(wide(m, arts, "sgw", 42.5, (164.5, base_y, 14), (1, -0.021, 0)))
    parts += rear(m, arts, b)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(geo.cylinder("foot", 9, 0, 3, "z", m["dark"], (sx * 170, sy * 145), 16))
    return parts


def rear(m, arts, b):
    """Metal rear, laid out in the pixels of "SGI indy back.jpg" (2353 wide). Seen from
    behind, so +x is on the left."""
    y = b
    p = []

    def X(px, row=1250):
        return -(px - 1127) * (0.180 + 0.006 * (row - 1100) / 300)

    def Z(py):
        return 4.2 + (1400 - py) * 0.207

    def slab(x0, x1, z0, z1, yy, mat, t=2.0, r=0.4):
        return geo.box("p", (abs(x1 - x0), t, z1 - z0), ((x0 + x1) / 2, yy - t / 2, z0), m[mat], r, 1)

    def flat(px, py, w, h, mat, out=0.3, r=0.3, t=2.5):
        return geo.box("p", (w, t, h), (X(px, py), y + out + 0.4 - t / 2, Z(py) - h / 2), m[mat], r, 1)

    def rnd(px, py, rad, mat, out, n=14, t=3):
        return geo.cylinder("r", rad, y + 0.4 - t, y + 0.4 + out, "y", m[mat], (X(px, py), Z(py)), n)

    def din(px, py):
        out = [rnd(px, py, 5.6, "steel", 0.9, 20), rnd(px, py, 4.5, "dark", 1.1, 18)]
        for a in (35, 90, 145, 215, 325):
            x, z = X(px, py) + 2.6 * math.cos(math.radians(a)), Z(py) + 2.6 * math.sin(math.radians(a))
            out.append(geo.box("pin", (1.1, 1, 1.1), (x, y + 1.2, z - 0.5), m["steel"], 0))
        return out

    def dsub(px, py, w, h, inner="dark", nuts=True, pins=0):
        out = [flat(px, py, w + 13, h + 3.5, "steel", 0.6, 0.5), flat(px, py, w, h, "steel", 5.4, 1.4, 7)]
        out.append(flat(px, py, w - 1.6, h - 1.8, inner, 5.7, 0.9, 7))
        if nuts:
            for s in (-1, 1):
                q = geo.cylinder("nut", 2.3, y, y + 5.5, "y", m["steel"], (X(px, py) + s * (w / 2 + 4), Z(py)), 6)
                out.append(q)
        for i in range(pins):
            x = X(px, py) + ((i + 0.5) / pins - 0.5) * (w - 6)
            for dz in (-1.3, 1.3):
                out.append(geo.box("pin", (1, 1, 1), (x + dz * 0.5, y + 6, Z(py) + dz - 0.5), m["steel"], 0))
        return out

    split = X(1646)
    p.append(slab(194.5, split + 0.5, 3.5, 67.4, y + 0.4, "zinc", 5))
    psu = slab(split - 0.5, -194.5, 3.5, 67.4, y + 0.4, "zinc", 3)
    vents = []
    for j, py in enumerate((1234, 1263, 1293, 1325, 1353, 1383)):
        for i, px in enumerate((1682, 1748, 1829, 1909, 1990, 2072, 2153)):
            if j > 1 and i < 2:
                continue
            w = 6 if i == 0 else 12.6
            vents.append(geo.box("s", (w, 8, 3.6), (X(px, py), y, Z(py) - 1.8), None, 0))
    geo.cut(psu, vents, m["dark"])
    p.append(psu)
    p.append(geo.box("in", (105, 2, 56), ((split - 194.5) / 2, y - 4.6, 6), m["dark"], 0))
    # mains inlet
    p.append(flat(1716, 1339, 22.5, 27.5, "black", 1.6, 1.6, 6))
    p.append(flat(1716, 1337, 17, 20, "dark", 1.9, 2.2, 6))
    for dx, dz in ((-3.6, -1.5), (3.6, -1.5), (0, 4.5)):
        p.append(geo.box("pin", (2, 3, 5.5), (X(1716, 1337) + dx, y + 1.4, Z(1337) + dz - 2.7), m["steel"], 0.2, 1))
    # option slots, their finger tabs and screws
    for a, c, h, s in ((126, 509, 98, 525), (644, 1035, 616, 1048)):
        p.append(slab(X(a, 1158), X(c, 1158), Z(1186), Z(1130), y + 1.0, "zinc", 1.5, 0.3))
        p.append(rnd(h, 1158, 5.6, "zinc", 0.45, 20, 1))
        p.append(rnd(s, 1168, 2.9, "steel", 1.8, 14))
    p += din(176, 1244)
    p += dsub(370, 1248, 37, 9.5, pins=0)
    for px in (281, 404, 440):
        p.append(rnd(px, 1262, 2.3, "gold", 5.9, 12))
        p.append(rnd(px, 1262, 1.0, "dark", 6.1, 8))
    for i in range(5):
        for dz in (-1.3, 1.3):
            x = X(312 + 14 * i, 1262)
            p.append(geo.box("pin", (1, 1, 1), (x, y + 6, Z(1258) + dz), m["steel"], 0))
    for px in (591, 647, 903, 958, 1014, 1070):
        p += [rnd(px, py, 2.3, "dark", 0.12, 14) for py in (1229, 1265)]
    p.append(flat(771, 1255, 41, 11, "steel", 1.0, 0.6))
    p += dsub(774, 1258, 24, 9, nuts=False, pins=8)
    for px in (158, 225, 292, 359, 427, 495):
        p.append(flat(px, 1301, 4.3, 1.4, "dark", 0.12, 0))
    for px in (197, 265, 331, 400, 467):
        p += [rnd(px, 1336, 3.7, "steel", 1.6, 18), rnd(px, 1336, 1.8, "dark", 1.8, 12)]
    p += [
        rnd(546, 1330, 4.4, "steel", 7.5, 18),
        rnd(546, 1330, 2.9, "gold", 7.8, 16),
        rnd(546, 1330, 1.2, "dark", 8, 10),
    ]
    p += din(626, 1322)
    p += dsub(777, 1336, 24, 9, pins=10)
    for px in (954, 1067):
        p.append(flat(px, 1330, 15.5, 13.5, "steel", 0.7, 0.4))
        p.append(flat(px, 1330, 12.6, 8.6, "dark", 0.9, 0))
        p.append(flat(px, 1347, 5, 3.4, "dark", 0.9, 0))
    for px in (671, 719, 845, 893, 1010, 1116, 1276, 1323, 1370, 1481, 1527):
        p.append(rnd(px, 1379, 2.2, "dark", 0.12, 14))
    for px in (1160, 1237):
        for py in (1266, 1326):
            p += din(px, py)
    p += dsub(1430, 1258, 39, 9, pins=13)
    p += dsub(1430, 1340, 37, 7, pins=16)
    # latch with its padlock ring
    p.append(flat(1225, 1146, 28, 17, "black", 2.0, 2.5, 5))
    p.append(flat(1225, 1108, 33, 3.2, "black", 3.2, 0.6, 6))
    ring = geo.cylinder("ring", 7.6, y + 2, y + 4, "y", m["steel"], (X(1227, 1160), Z(1168)), 24, 0.4)
    geo.cut(ring, [geo.cylinder("s", 4.3, y, y + 9, "y", None, (X(1227, 1160), Z(1168)), 20)], m["steel"])
    p.append(ring)
    # the lid's rear lip: two pull tabs
    p.append(geo.box("tab", (36, 8, 5), (X(1050, 1080), b + 5.5, 65.5), m["blue"], 1, 2))
    p.append(geo.box("tab", (23, 9, 6.5), (X(1229, 1080), b + 4.5, 70.5), m["blue"], 1, 2))
    lf, q = (-1, 0, 0), y + 0.62

    def pic(name, px, py, h):
        p.append(mark(m, arts, name, h, (X(px, py), q, Z(py)), lf))

    pic("cube", 1376, 1158, 7.4)
    p.append(wide(m, arts, "sgk", 27, (X(1480, 1160), q, Z(1160)), lf))
    pic("label", 1588, 1274, 43)
    for n, px, py in (("screen", 540, 1252), ("mouse", 1157, 1216), ("1", 1236, 1222), ("keys", 1158, 1375),
                      ("2", 1234, 1378), ("phones", 199, 1373), ("mic", 267, 1373), ("line", 335, 1372),
                      ("line", 402, 1372), ("line", 470, 1372), ("cam", 549, 1376), ("cam", 630, 1376),
                      ("cam", 778, 1377), ("phone", 953, 1376), ("net", 1065, 1378), ("par", 1428, 1299),
                      ("scsi", 1428, 1376)):  # fmt: skip
        pic("r_" + n, px, py, 5.4 if n != "screen" else 7.6)
    return p


# --- 17-inch monitor (Sony GDM-17E11) ---------------------------------------

MW, MH = 399.0, 336.0
SHELL, DEPTH = 122.0, 450.0
OW, OH, OZ = 339.0, 252.0, 6.5  # opening and its centre above the bezel's
RASTER = (314.0, 235.5)
MZ, TILT = 73.0, -4.0  # bezel bottom above the stand's foot; back-tilt


def bow(x):
    return -5.5 * (1 - (2 * x / MW) ** 2)


def monitor(m, arts):
    parts = []

    def lp(w, h, r, y, cz=0.0, bend=1.0):
        return [geo.Vector((x, y + bend * bow(x), z)) for x, z in geo.rrect_n(w, h, r, 4, 8, 0, cz)]

    loops = [lp(OW - 11, OH - 11, 4, 22, OZ, 0.6), lp(OW - 9.5, OH - 9.5, 4, 11, OZ, 0.8)]
    loops += [lp(OW - 1.4, OH - 1.4, 3.5, 1.2, OZ), lp(OW + 0.6, OH + 0.6, 4, 0, OZ)]
    for i, y in geo.edge_arc(5, 4):
        loops.append(lp(MW - 2 * i, MH - 2 * i, max(9 - i * 0.7, 5), y))
    loops += [
        lp(MW, MH, 9, SHELL - 1.5, 0, 0),
        lp(MW - 3, MH - 3, 8, SHELL, 0, 0),
        lp(MW - 12, MH - 12, 8, SHELL, 0, 0),
    ]
    bez = geo.loft("bezel", loops, m["gran"], False, True)
    geo.shade(bez, math.radians(24))
    parts.append(bez)
    ring = [lp(OW - 9, OH - 9, 4, 13, OZ, 0.9), lp(OW - 21, OH - 13.5, 3, 14.5, OZ, 0.9)]
    parts.append(geo.loft("gasket", ring, m["dark"], False, False))
    glass, edge = geo.crt_glass(OW - 9, OH - 9, 6, 21.5, OZ, RASTER, m["screen"], m["tube"], vert=0.0)
    parts.append(edge)
    parts += housing(m, arts)
    lo = -MH / 2
    # the case tapers in under the bezel, with two slanted vents a side
    chin = geo.hull("chin", [(-168, 24, lo - 19), (168, 24, lo - 19), (176, SHELL + 20, lo - 19), (-176, SHELL + 20, lo - 19)],
                    [(-196, 7, lo + 3), (196, 7, lo + 3), (196, SHELL - 2, lo + 3), (-196, SHELL - 2, lo + 3)],
                    m["gran"], 2.0)  # fmt: skip
    vents = []
    for s in (-1, 1):
        v = geo.box("s", (2.6, 12, 13), (0, 0, -6.5), None, 0)
        vents.append(geo.move(v, (s * 173, 12, lo - 7.5), (0, s * -18, 0)))
        v = geo.box("s", (12, 60, 3), (0, 0, -1.5), None, 0)
        vents.append(geo.move(v, (s * 184, 75, lo - 7), (0, 0, 0)))
    geo.cut(chin, vents, m["dark"])
    parts.append(chin)
    # control strip under the bezel
    prof = [(3, lo + 4), (3, lo - 13.6), (8, lo - 18), (60, lo - 19.5), (60, lo + 4)]
    st = geo.prism("strip", prof, "x", -157, 157, m["gran"])
    geo.bevel(st, 1.6, 2, 40)
    parts.append(st)
    zc, yy = lo - 4.6, 2.9

    def at(px):
        return (px / 3.01 + 217.6 - 506.5) * 0.757

    parts.append(geo.cylinder("rst", 1.5, yy - 0.15, yy + 1, "y", m["dark"], (at(297), zc), 12))
    for px, w, h in ((357, 5, 4), (797, 23, 4), (929, 16.4, 4), (996, 16.4, 4), (1117, 16.4, 4), (1184, 16.4, 4)):
        parts.append(geo.box("btn", (w, 5, h), (at(px), yy + 0.6, zc - h / 2 + 0.6), m["ivory"], 0.9, 2))
    for px in (465, 513, 562, 612, 660, 1325, 1365):
        parts.append(geo.box("led", (4.4, 1, 1.9), (at(px), yy + 0.3, zc), m["led" if px != 1325 else "dark"], 0.2, 1))
    parts.append(geo.box("sp", (0.7, 1, 12), (at(1345), yy + 0.4, lo - 11), m["dark"], 0))
    for s, px in zip(("RESET", "CTRL", "C.TEMP", "CONV.", "GEOM.", "SIZE", "CENT.", "SELECT"),
                     (297, 357, 465, 513, 562, 612, 660, 797), strict=True):  # fmt: skip
        parts.append(mark(m, arts, "m_" + s, 2.5, (at(px), yy - 0.1, lo - 10)))
    parts.append(mark(m, arts, "m_POWER", 4.6, (at(1285), yy - 0.1, lo - 4.6)))
    z = lo + 24
    parts += badge(m, -2.7, z, 9.6, bow(0) - 0.4)
    parts.append(wide(m, arts, "silicon", 34, (-34.5, bow(28) - 0.35, z)))
    parts.append(wide(m, arts, "graphics", 42, (30.3, bow(28) - 0.35, z)))
    for ob in [*parts, glass]:
        geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 190, lo))
    parts += stand(m)
    return parts, glass


def housing(m, arts):
    """Tapered back: a ribbed hood over a plain lower box, split by a groove."""
    lo = -MH / 2
    y0, y1 = SHELL - 1, DEPTH
    p = []

    def lerp(a, b, t):
        return a + (b - a) * t

    def half(t):
        return lerp(192, 124, t)

    def crease(t):
        return lo + lerp(262, 166, t)

    def crown(t):
        return lo + lerp(329, 204, t)

    def hood(t, out):
        y, w = lerp(y0, y1 - 4, t), half(t) + out - 0.8
        z0, z1 = crease(t) + 2.4, crown(t) + out
        pts = [(w, z0), (w, z1 - 9)]
        pts += [(w - 9 + 9 * math.cos(a), z1 - 9 + 9 * math.sin(a)) for a in (0.4, 0.8, 1.2)]
        pts += [(w - 9, z1), (-w + 9, z1)]
        pts += [(-w + 9 - 9 * math.sin(a), z1 - 9 + 9 * math.cos(a)) for a in (0.4, 0.8, 1.2)]
        pts += [(-w, z1 - 9), (-w, z0)]
        return geo.xz(pts, y)

    loops = []
    n = 25
    for i in range(n):  # ribs run round the hood: slots across the top, uprights at the sides
        a = 0.03 + 0.88 * i / n
        s = 0.88 / n
        loops += [hood(a, -2.2), hood(a + s * 0.30, -2.2), hood(a + s * 0.34, 0), hood(a + s * 0.96, 0)]
    loops = [hood(0, 0), hood(0.028, 0), *loops, hood(0.93, 0), hood(0.993, 0), hood(1.0, -2)]
    ob = geo.loft("hood", loops, m["gran"])
    geo.shade(ob, math.radians(30))
    p.append(ob)
    core = geo.hull("core", [(-187, y0, lo + 255), (187, y0, lo + 255), (187, y0, lo + 268), (-187, y0, lo + 268)],
                    [(-119, y1 - 5, lo + 159), (119, y1 - 5, lo + 159), (119, y1 - 5, lo + 174), (-119, y1 - 5, lo + 174)],
                    m["dark"])  # fmt: skip
    p.append(core)

    def lower(t, inset=0.0):
        y, w = lerp(y0, y1, t), half(t) - inset
        z0, z1 = lo + 4 + inset, crease(t) - inset
        return geo.xz(geo.rrect(2 * w, z1 - z0, [6, 1.5, 1.5, 6], 3, 0, (z0 + z1) / 2), y)

    box = geo.loft("lower", [lower(0), lower(0.991), lower(0.997, 1), lower(1.0, 3)], m["gran"])
    slots = []
    ang = math.degrees(math.atan2(68, y1 - y0))
    for s in (-1, 1):
        for i in range(34):
            t = 0.05 + 0.90 * i / 33
            h = lerp(96, 32, t)
            sl = geo.box("s", (7, 3.4, h), (0, 0, 0), None, 0)
            geo.move(sl, (s * half(t), lerp(y0, y1, t), lo + 14), (0, 0, s * ang))
            slots.append(sl)
    slots.append(geo.box("s", (190, 60, 26), (0, y1, lo + 2), None, 0))
    geo.cut(box, slots, m["dark"])
    geo.shade(box, math.radians(28))
    p.append(box)
    yb = y1 - 29.5
    p.append(geo.box("rpan", (188, 2, 24), (0, yb, lo + 4), m["ivory"], 0.3, 1))
    p.append(geo.box("iec", (28, 6, 21), (72, yb + 3, lo + 5.5), m["black"], 1.5, 2))
    p.append(geo.box("iecin", (21, 6, 14), (72, yb + 3.5, lo + 9), m["dark"], 2, 2))
    p += connector(m, 10, lo + 16, 38, 10, yb + 2)
    p.append(geo.cylinder("knob", 3.4, yb, yb + 5, "y", m["black"], (-62, lo + 16), 16))
    p.append(mark(m, arts, "type", 30, (-22, y1 + 0.25, lo + 73), (-1, 0, 0)))
    return p


def stand(m):
    """Swivel bowl, round neck and the wedge foot."""

    def circ(r, z, n=36):
        cy = 175
        pts = [(r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return geo.xy(pts, z)

    neck = [circ(86, 22), circ(76, 28), circ(70.5, 32), circ(68, 36), circ(67, 47), circ(66, 49), circ(62, 49)]
    bowl = [circ(60, 47)]
    for i in range(7):
        a = i / 6
        bowl.append(circ(66 + 62 * a**0.8, 50 + 24 * a**1.6))
    foot = geo.hull("foot", [(-150, 18, 0), (150, 18, 0), (146, 318, 0), (-146, 318, 0)],
                    [(-148, 20, 17), (148, 20, 17), (136, 316, 34), (-136, 316, 34)], m["gran"], 2.2)  # fmt: skip
    return [foot, geo.loft("neck", neck, m["gran"]), geo.loft("bowl", bowl, m["gran"])]
