"""Rear panel of the Kaypro II, from ebay-2026-12-22/kaypro-ii/267699528229/12 (panel seen square on).

`X` and `Z` turn that photograph's pixels (1500 wide) into the case frame: +X is on the viewer's left.
"""

import math

import geo
import ports as pt
from parts import wide

from machines import kaypro_case as kc
from machines import kaypro_keys as kk

FACE = -2.4  # outer face of the panel, just inside the rear edge of the hood
BACK = ((-1, 0, 0), (0, 0, 1))


def X(px):
    a, b = 79.0 + (px - 146) / 3.658, 79.0 + 139.7 + 41.4 + (px - 806) / 3.536
    u = a if px <= 657 else b if px >= 806 else 218.7 + (px - 657) / 149 * 41.4
    return kc.W / 2 - 1.0 - u


def Z(py):
    return 1.0 + (812 - py) / 3.6


SIZES = {"j4": 22.6, "j3": 3.9, "kb": 17.4, "j2": 33.4, "reset": 10.4, "on": 4.7, "off": 6.2, "f1": 3.5, "f2": 4.0, "bright": 20.0,
         "serial": 22.7, "box": 37.6, "nls": 12.8, "maker": 52.4, "street": 36.0, "town": 57.6}  # fmt: skip

J4, J2, J3, MAINS = (580, 176), (905, 172), (732, 246), (351.5, 738)


def text(m, arts, name, px, py):
    return wide(m, arts, name, SIZES[name], (X(px), FACE + 0.1, Z(py)), *BACK)


def sheet(m, arts):
    """Rear panel, one bent sheet with the floor: vents and connector openings cut through."""
    w = kc.W - 2 * kc.T - 0.8
    ob = geo.prism("rear", geo.rrect(w, kc.H - 2.6, 1.0, 1, 0, kc.H / 2 - 0.4), "y", FACE - kc.T, FACE, m["case"])
    zc, cuts = Z(281.5), []
    for i in range(12):
        for px, k in ((146, 3.658), (806, 3.536)):
            cuts.append(geo.prism("s", kc.at(kc.slot(6.6, 26.0), X(px + i * 12.7 * k), zc), "y", -9, 5, None))
    for (px, py), sw, sh in ((J2, 60.0, 15.8), (J3, 14.6, 19.6), (MAINS, 28.6, 21.6)):
        cuts.append(geo.box("s", (sw, 12, sh), (X(px), FACE, Z(py) - sh / 2), None, 0))
    cuts.append(geo.prism("s", kc.at(pt.dshape(42.0, 11.6, 2.7), X(J4[0]), Z(J4[1])), "y", -9, 5, None))
    geo.cut(ob, cuts, m["case"])
    out = [ob]
    for s in (-1, 1):
        out.append(geo.box("flange", (kc.T, 11.0, kc.H - 6), (s * (w / 2 - kc.T / 2), FACE - 6.5, 2.0), m["case"], 0))
    names = {"j4": (580, 215), "j3": (731, 294), "kb": (731, 306), "j2": (901, 213), "reset": (83, 327), "on": (48, 448), "off": (60, 582),
             "f1": (223, 616), "f2": (224, 633), "bright": (1345, 502), "serial": (394, 590), "box": (505, 587), "nls": (608, 596)}  # fmt: skip
    out += [text(m, arts, n, *q) for n, q in names.items()]
    left = X(638)
    for n, py in (("maker", 576), ("street", 593), ("town", 610)):
        out.append(wide(m, arts, n, SIZES[n], (left - SIZES[n] / 2, FACE + 0.1, Z(py)), *BACK))
    for i, c in enumerate("POWER"):
        w_ = {"W": 2.9, "O": 2.3}.get(c, 1.9)
        out.append(wide(m, arts, "v_" + c, w_, (X(117), FACE + 0.1, Z(488 + i * 13.6)), *BACK))
    out.append(geo.decal("p_fcc", 72.0, 30.4, (X(1101), FACE + 0.12, Z(597)), *BACK, m["plate"], arts["fcc"][0]))
    for px, py in ((461, 353), (1156, 349), (476, 683), (1142, 676), (424, 737), (279, 737)):
        out += pt.screw(m, arts, X(px), Z(py), FACE, 3.6)
    out.append(pt.turned("screw", [(pt.circle(r, 14), FACE + d) for r, d in ((3.0, -0.1), (3.0, 1.2), (2.2, 1.9))], m["brass"], X(125), Z(400), False, True))
    out.append(geo.box("slit", (4.6, 0.2, 0.8), (X(125), FACE + 1.88, Z(400) - 0.4), m["void"], 0))
    out += pt.screw(m, arts, X(377), Z(137), FACE, 2.4, 0.5)
    out.append(pt.plate("hole", pt.circle(1.6, 10), X(110), Z(135), FACE + 0.05, m["void"]))
    ring = [(4.6, -0.1), (4.6, 0.8), (2.0, 0.8), (2.0, -2.0)]
    out.append(pt.turned("washer", [(pt.circle(r, 16), FACE + d) for r, d in ring], m["steel"], X(695), Z(184)))
    out.append(pt.plate("hole", pt.circle(2.0, 12), X(695), Z(184), FACE + 0.1, m["void"]))
    return out


def serial(m, arts):
    """J4: DB-25 socket in an all-plastic body, on two brass hexagon posts."""
    x, z, y = X(J4[0]), Z(J4[1]), FACE
    o = [(pt.dshape(41.4, 11.0, 2.4), y - 6), (pt.dshape(41.4, 11.0, 2.4), y + 4.4), (pt.dshape(40.4, 10.0, 2.0), y + 5.0), (pt.dshape(39.2, 8.6, 1.6), y + 5.0)]
    p = [pt.turned("dbody", o, m["black"], x, z), pt.plate("dface", pt.dshape(39.3, 8.7), x, z, y + 5.0, m["plate"], arts["db25"][0], (39.3, 8.7))]
    p.append(geo.box("dflange", (54, 1.6, 12.2), (x, y - 2.2, z - 6.1), m["black"], 0))
    return p + [pt.standoff(m, x + s * 23.52, z, y, 4.6, 2.75, "brass") for s in (-1, 1)]


def printer(m, arts):
    """J2: 36-way ribbon-type socket in its steel shell, with two wire bails folded outwards."""
    x, z, y = X(J2[0]), Z(J2[1]), FACE
    w, h = 47.6, 12.0
    sh = [(pt.dshape(w + 3.4, h + 2.6, 3.4), y - 0.4), (pt.dshape(w, h, 3), y + 0.8), (pt.dshape(w, h, 3), y + 7.4), (pt.dshape(w - 0.8, h - 0.8, 2.6), y + 8.0),
          (pt.dshape(w - 1.7, h - 1.7, 2.2), y + 7.4), (pt.dshape(w - 1.7, h - 1.7, 2.2), y + 1.0)]  # fmt: skip
    p = [pt.turned("cshell", sh, m["steel"], x, z), geo.box("cplate", (73, 1.2, 14.4), (x, y - 1.0, z - 7.2), m["steel"], 0.3, 1)]
    p.append(pt.plate("cface", pt.dshape(w - 1.7, h - 1.7, 2.2), x, z, y + 3.6, m["plate"], arts["cen"][0], (45.0, 9.4)))
    p.append(geo.box("ctongue", (40, 5.4, 2.3), (x, y + 4.0, z - 1.15), m["black"], 0.3, 1))
    for s in (-1, 1):
        c = x + s * 30.2
        p += pt.screw(m, arts, c, z, y - 0.2, 2.9)
        bail = [(c - s * 1.0, y + 0.8, z - 5.0), (c + s * 4, y + 2.4, z - 5.6), (c + s * 14, y + 7.0, z - 7.0), (c + s * 20.5, y + 9.5, z), (c + s * 14, y + 7.0, z + 7.6),
                (c + s * 4, y + 2.4, z + 6.0), (c - s * 1.0, y + 0.8, z + 5.2)]  # fmt: skip
        p.append(geo.tube("bail", bail, 0.55, m["steel"], 5, 3))
    return p


def switch(m):
    """Power rocker standing in the ON position: upper half pressed in."""
    x, z, y = X(55), Z(516), FACE
    fr = [(27.6, 30.6, 1.2, y - 0.2), (27.6, 30.6, 1.2, y + 1.4), (26.6, 29.6, 1.0, y + 2.0), (21.6, 19.4, 0.6, y + 2.0), (21.6, 19.4, 0.6, y - 3)]
    p = [geo.loft("swframe", [geo.xz(geo.rrect(w, h, r, 2, x, z), yy) for w, h, r, yy in fr], m["knob"], False, True)]
    # the lower half stands out as a blunt wedge with a ridge across, the upper half is flat between two lips
    prof = [(y - 3, z - 9.4), (y + 2.2, z - 9.3), (y + 5.8, z - 4.8), (y + 3.4, z - 0.4), (y + 1.9, z), (y + 0.7, z + 7.2), (y + 1.7, z + 7.8), (y + 1.7, z + 9.2), (y - 3, z + 9.4)]
    p.append(geo.prism("rocker", prof, "x", x - 10.4, x + 10.4, m["black"]))
    return p


def reset(m):
    x, z, y = X(75), Z(285), FACE
    n = 24

    def knurl(k, d):
        rs = [(6.6 - 0.45 * (i % 2)) * k for i in range(n)]
        return [geo.Vector((x + r * math.cos(2 * math.pi * i / n), y + d, z + r * math.sin(2 * math.pi * i / n))) for i, r in enumerate(rs)]

    p = [geo.loft("nut", [knurl(1, -0.1), knurl(1, 3.6), knurl(0.86, 4.6)], m["knob"], False, True)]
    s = [(pt.circle(3.9, 18), y + 4.4), (pt.circle(3.9, 18), y + 10.2), (pt.circle(3.5, 18), y + 10.9), (pt.circle(2.0, 18), y + 11.2)]
    return p + [pt.turned("button", s, m["red"], x, z, False, True)]


def fuse(m, arts):
    x, z, y = X(175), Z(627), FACE
    o = [(pt.circle(r, 24), y + d) for r, d in ((8.6, -0.1), (8.6, 8.0), (7.8, 9.0), (5.9, 9.0), (5.7, 7.8))]
    return [pt.turned("fuse", o, m["knob"], x, z), pt.plate("fusecap", pt.circle(5.8, 24), x, z, y + 7.9, m["plate"], arts["fuse"][0], (11.6, 11.6))]


def knob(m, arts):
    x, z, y = X(1356), Z(462), FACE
    n = 36

    def ring(r, d, f=0.0):
        rs = [r - f * (i % 6 == 0) for i in range(n)]
        return [geo.Vector((x + q * math.cos(2 * math.pi * i / n), y + d, z + q * math.sin(2 * math.pi * i / n))) for i, q in enumerate(rs)]

    p = [geo.loft("knob", [ring(9.0, 1.0), ring(9.0, 2.8), ring(7.4, 4.0, 0.7), ring(7.0, 15.2, 0.7), ring(6.6, 16.0), ring(5.9, 16.0)], m["knob"], False, False)]
    return p + [pt.plate("knobtop", pt.circle(6.0, 24), x, z, y + 16.05, m["plate"], arts["disc"][0], (12.0, 12.0))]


def handle(m):
    """Ribbed strap between two nickelled caps; it stands off the panel in a flat arch."""
    z = Z(469)
    a, b = X(293), X(1163)  # outer ends
    out = []
    for e, s in ((a, -1), (b, 1)):  # s points inwards
        c = e + s * 20.3
        steps = ((40.6, 27.0, 1.5, 0, 0), (40.6, 27.0, 2.2, 5.6, 0), (39.0, 25.4, 2.6, 8.2, 0.6), (35.5, 22.0, 2.6, 9.2, 1.2))
        out.append(geo.loft("cap", [geo.xz(geo.rrect(w, h, r, 2, c + s * dx, z), FACE + d) for w, h, r, d, dx in steps], m["steel"], False, True))
        out.append(geo.box("clip", (6.4, 7.6, 26.4), (e + s * 44.2, FACE + 7.0, z - 13.2), m["steel"], 1.2, 2))
    x0, x1 = a - 41.2, b + 41.2
    n, hh, ribs, loops = 16, 11.8, 10, []
    st = 2 * hh / ribs
    prof = [(-hh, -1.9)]
    for k in range(ribs):
        c0 = -hh + st * k
        prof += [(c0 + st * 0.12, 1.9), (c0 + st * 0.80, 1.9), (c0 + st * 0.96, 1.2)]
    prof += [(hh, 1.6), (hh, -1.9)]
    for i in range(n + 1):
        t = i / n
        dy = 20.0 * math.pi * math.cos(math.pi * t) / (x1 - x0)
        ln = math.hypot(1, dy)
        x, y = x0 + (x1 - x0) * t, FACE + 6.0 + 20.0 * math.sin(math.pi * t)
        loops.append([geo.Vector((x - dy / ln * d, y + d / ln, z + v)) for v, d in prof])
    strap = geo.loft("strap", loops, m["strap"])
    strap.data.materials.append(m["sheet"])  # its edges are dull and darker than the ribs
    for p in strap.data.polygons:
        if abs(p.normal.z) > 0.9 and abs(p.center.z - z) > hh - 0.2:
            p.material_index = 1
    return [*out, strap]


def pegs(m):
    """Four posts for winding up the mains cord: leg, and a plate with a keyhole open towards the middle."""
    out = []
    for s in (-1, 1):
        for z in (176.0, 28.0):
            cx, y = s * (kc.W / 2 - 34.0), FACE + 23.5
            top = geo.box("peg", (47.0, 7.4, 24.0), (cx, y + 3.7, z - 12.0), m["latch"], 1.4, 2)
            hole = [(-25.5, 2.2), (-25.5, -2.2), *((-1.6 + 4.5 * math.cos(q), 4.5 * math.sin(q)) for q in (math.radians(-151 + 302 * i / 14) for i in range(15)))]
            geo.cut(top, [geo.prism("s", [(cx + s * a, b + z + (1.0 if z < 100 else 2.6)) for a, b in hole], "y", y - 5, y + 12, None)], m["latch"])
            up = z < 100  # the leg is off centre: towards the middle of the panel in height
            leg = geo.box("peg", (22.0, 24.6, 15.0), (cx - s * 11.0, FACE + 12.2, z - (11.6 if up else 5.6)), m["latch"], 0.8, 1)
            rib = geo.box("peg", (3.0, 24.0, 26.0), (cx + s * 1.6, FACE + 12.0, z - (9.0 if up else 17.0)), m["latch"], 0.4, 1)
            out += [top, leg, rib]
    return out


def mains(m):
    """IEC inlet snapped into the sheet."""
    x, z, y = X(MAINS[0]), Z(MAINS[1]), FACE
    o = [(geo.rrect(w, h, r, 3), y + d) for w, h, r, d in ((31.6, 25.0, 3, -0.1), (31.6, 25.0, 3, 1.8), (30.4, 23.8, 2.6, 2.6), (25.0, 18.0, 3, 2.6), (25.0, 18.0, 3, -15))]
    return [pt.turned("inlet", o, m["black"], x, z, False, True), *pt.blades(m, x, z, y)]


def mains_plug(m):
    """Grey right-angled cord connector as on the photographed unit; its cord leaves to the viewer's left."""
    x, z, y = X(MAINS[0]), Z(MAINS[1]), FACE
    s = [(23.6, 16.6, 2.5, y - 8), (23.6, 16.6, 2.5, y + 2.8), (27.0, 23.0, 3.5, y + 3.2), (27.0, 23.0, 3.5, y + 21), (24.6, 20.6, 4, y + 24.4), (20, 16, 4, y + 25.2)]
    n, c = 12, y + 14.0

    def ring(r, d):
        return [geo.Vector((x + d, c + r * math.cos(2 * math.pi * i / n), z + r * 1.05 * math.sin(2 * math.pi * i / n))) for i in range(n)]

    neck = [ring(*q) for q in ((8.0, 12.6), (7.8, 24.0), (6.6, 25.0), (6.4, 33.0), (4.4, 34.0))]
    return [pt.grip("cplug", s, m["cordgrey"], x, z), geo.loft("cneck", neck, m["cordgrey"], False, True)], (x + 33.5, c, z)


def rear(m, arts):
    x, z = X(J3[0]), Z(J3[1])
    p = sheet(m, arts) + serial(m, arts) + printer(m, arts) + switch(m) + reset(m) + fuse(m, arts) + knob(m, arts) + handle(m) + pegs(m) + mains(m)
    frame = [(geo.rrect(w, h, r, 2), FACE + d) for w, h, r, d in ((15.6, 20.6, 0.8, -0.1), (15.6, 20.6, 0.8, 0.8), (13.2, 15.6, 0.3, 0.8))]
    return p + [pt.turned("j3rim", frame, m["black"], x, z), *kk.socket(m, x, z, FACE + 0.6, "black", 14.6, 18.0)]


def far(mat):
    """Handle and cord pegs, coarse: they stand too far off the panel to be baked onto it."""
    a, b, z = X(293), X(1163), Z(469)
    arch = [(a, 0), (a, 8), (a - 44, 10), (0.5 * (a + b), 28), (b + 44, 10), (b, 8), (b, 0), (b + 40, 0), (b + 46, 6), (0.5 * (a + b), 24), (a - 46, 6), (a - 40, 0)]
    out = [geo.loft("f", [[geo.Vector((x, FACE + d, z + h)) for x, d in arch] for h in (-12.5, 12.5)], mat)]
    out.append(geo.box("f", (26, 24, 22), (X(MAINS[0]), FACE + 12, Z(MAINS[1]) - 11), mat, 0))  # mains plug
    for s in (-1, 1):
        for h in (176.0, 28.0):
            cx = s * (kc.W / 2 - 34.0)
            out.append(geo.box("f", (47, 7.4, 24), (cx, FACE + 27.2, h - 12), mat, 0))
            out.append(geo.box("f", (22, 24, 15), (cx - s * 11, FACE + 12, h - (11.6 if h < 100 else 5.6)), mat, 0))
    return out
