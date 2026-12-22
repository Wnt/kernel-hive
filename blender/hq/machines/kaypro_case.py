"""Case of the Kaypro II: sheet-metal hood, chassis, black front panel, tube bezel and two drive fronts.

Local frame: case standing flat, y 0 at its rear edge and front -Y, z 0 the lower edge of the hood.
"""

import math

import geo

from machines import kaypro_keys as kk
from machines.kaypro_art import SIDE, front_edge

W, H = 457.2, 203.2
T = 1.2  # sheet
PANEL = -315.0  # face of the black front panel
SLOTS = [20.7 + i * (295.0 - 20.7) / 28 for i in range(29)]  # side vents, from the rear edge


def slot(w, ln, seg=3):
    """Slot standing on end round 0, 0."""
    return geo.rrect(w, ln, w / 2 - 0.01, seg)


def at(pts, x, y):
    return [(a + x, b + y) for a, b in pts]


# --- hood ----------------------------------------------------------------------


def hood(m, arts):
    """Top and both sides are one folded sheet; its front edge slopes. Screws and latches stay on it."""

    def outline(w, h, r, seg=4):
        arc = [(w - r + r * math.sin(a), h - r + r * math.cos(a)) for a in (math.pi / 2 * (1 - i / seg) for i in range(seg + 1))]
        half = [(w, 0.0), *arc]
        return half + [(-x, z) for x, z in reversed(half)]

    ring = outline(W / 2, H, 2.6) + outline(W / 2 - T, H - T, 1.4)[::-1]
    ob = geo.loft("hood", [[geo.Vector((x, 0, z)) for x, z in ring], [geo.Vector((x, -front_edge(z), z)) for x, z in ring]], m["case"])
    cuts = [geo.prism("s", at(slot(4.9, 25.2), -y, 184.2), "x", -W / 2 - 5, W / 2 + 5, None) for y in SLOTS]
    geo.cut(ob, cuts, m["strap"])  # the edges of the slots lie in the shade of the case
    out = [ob]
    for s, name in ((-1, "side_l"), (1, "side_r")):
        c = (s * (W / 2 + 0.1), -SIDE[0] / 2, SIDE[1] / 2)
        out.append(geo.decal("d_side", *SIDE, c, (0, s, 0), (0, 0, 1), m["decal"], arts[name][0]))
        for y, z in ((4.6, 177.0), (308.3, 176.0), (26.8, 6.4), (290.6, 6.6)):
            out += kk.side_screw(m, arts, s, W / 2, -y, z, 3.6)
        out += latch(m, s)
    for y in (7.0, 258.0):  # flat heads, level with the top
        out.append(geo.cylinder("flat", 3.4, H - 0.3, H + 0.12, "z", m["steel"], (0, -y), 14))
        out.append(geo.decal("d_cross", 4.2, 4.2, (0, -y, H + 0.18), (1, 0, 0), (0, 1, 0), m["decal"], arts["cross"][0]))
    return out


def latch(m, s):
    """Black bracket that hooks over the catch of the keyboard: open towards the front and the case,
    with its spring arm inside and two dome nuts on the inner face of the hood."""
    x = W / 2
    prof = [(x + 0.1, -304), (x + 14.4, -304), (x + 14.4, -361), (x + 11.6, -362), (x + 0.6, -346)]  # drawn back: open
    ob = geo.prism("latch", prof, "z", 81.8, 112.8, m["latch"], 0.8, 2)
    geo.cut(ob, [geo.box("s", (11.4, 60.0, 25.0), (x + 5.7, -338.0, 84.8), None, 0)], m["latch"])
    arm = geo.prism("arm", [(x + 0.2, -320), (x + 0.2, -344), (x + 4.5, -347), (x + 4.5, -354), (x + 7.0, -354), (x + 7.0, -345), (x + 3.0, -341), (x + 3.0, -320)],
                    "z", 86.0, 108.6, m["latch"])  # fmt: skip
    out = [ob, arm]
    n = 12
    for z in (94.6, 104.0):

        def ring(r, d, k=n, z=z):
            return [geo.Vector((x - T - d, -340 + r * math.cos(2 * math.pi * i / k), z + r * math.sin(2 * math.pi * i / k))) for i in range(k)]

        out.append(geo.loft("dome", [ring(3.3, 2.6), ring(3.0, 4.0), ring(2.0, 5.4), ring(0.7, 6.0)], m["steel"], False, True))
        out.append(geo.loft("nut", [ring(4.1, -0.1, 6), ring(4.1, 2.4, 6), ring(3.4, 2.8, 6)], m["steel"], False, True))
    if s < 0:
        for o in out:
            o.data.transform(geo.Matrix.Scale(-1, 4, (1, 0, 0)))
            o.data.flip_normals()
    return out


# --- chassis --------------------------------------------------------------------


def floor(m):
    """Bottom sheet with three rows of vents, its upright lip at the front, side flanges and rubber feet."""
    w = W - 2 * T - 0.8
    ob = geo.box("floor", (w, 329.0, T), (0, -331.0 + 164.5, 0.4), m["case"], 0)
    xs = [12.7 * (i - 14.5) for i in range(30)]
    gaps = (7, 15)  # the front row is 7 + 7 + 14, a screw in either gap
    rows = [(31.0, xs), (110.0, xs), (202.0, [x for i, x in enumerate(xs) if i not in gaps])]
    cuts = [geo.prism("s", at(slot(5.6, 25.0, 2), x, -y), "z", -5, 6, None) for y, r in rows for x in r]
    geo.cut(ob, cuts, m["case"])
    out = [ob]
    out.append(geo.box("lip", (w, T, 11.4), (0, PANEL - 1.0, 0.5), m["case"], 0.3, 1))
    out.append(geo.box("lip", (w, 1.4, 3.0), (0, -331.0, 0.4), m["case"], 0.5, 1))
    for s in (-1, 1):
        out.append(geo.box("flange", (T, 311.0, 12.0), (s * (w / 2 - T / 2), -158.5, 0.5), m["case"], 0))
        for y in (20.0, 296.0):
            out.append(kk.foot(m, s * 203.0, -y, 13.0, 9.4, 0.5))
    for x, y in ((-204, 42), (-89, 57), (-196, 165), (-213, 215.5), (-95.2, 214), (6.4, 220), (204, 42), (196, 165)):
        out.append(geo.move(geo.cylinder("screw", 3.4, 0, 1.5, "z", m["steel"], (0, 0), 10, 0.6), (x, -y, 0.45), (180, 0, 0)))
    return out


def front(m, arts):
    """Black sheet that carries the tube bezel, the drives, the print and the power lamp."""
    from parts import wide

    z0, z1, w = 11.5, 201.2, W - 2 * T - 2.0
    ob = geo.box("panel", (w, T, z1 - z0), (0, PANEL + T / 2, z0), m["sheet"], 0)
    geo.cut(ob, [geo.box("s", (206, 8, 160), (-102.5, PANEL, 20), None, 0), geo.box("s", (146.0, 8, 169.0), (143.5, PANEL, 13.6), None, 0)], m["sheet"])
    out = [ob]
    for name, x, z, wd in (("t_a", 36.8, 139.0, 13.0), ("t_p", 36.4, 89.3, 11.6), ("t_b", 36.2, 52.5, 13.0)):
        out.append(wide(m, arts, name, wd, (x, PANEL - 0.1, z)))
    out += lamp(m, 36.1, PANEL, 96.8, True)
    for x in (-178.0, -2.0, 175.5):
        out += front_screw(m, arts, x, PANEL - 1.6, 5.4)
    # dark behind the foremost side vents, where the stand-in for the insides ends
    out += [geo.box("fill_side", (8, 22, 40), (s * 218, -298.0, 162), m["void"], 0) for s in (-1, 1)]
    return out + bezel(m)


def discs(x, z, y, stations, n):
    return [geo.xz([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y - d) for r, d in stations]


def lamp(m, x, y, z, lit):
    ring = geo.cylinder("ring", 3.7, y - 0.4, y + 0.5, "y", m["black"], (x, z), 20)
    return [ring, geo.loft("led", discs(x, z, y, ((2.6, 0.4), (2.5, 1.5), (1.6, 2.5), (0.5, 2.9)), 20), m["lit" if lit else "lamp"], False, True)]


def front_screw(m, arts, x, y, z, r=3.4):
    head = geo.loft("screw", discs(x, z, y, ((r, -0.2), (r * 0.94, 0.5), (r * 0.6, 1.3), (r * 0.25, 1.6)), 14), m["steel"], False, True)
    return [head, geo.decal("d_cross", r * 1.15, r * 1.15, (x, y - 1.68, z), (1, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0])]


def barrel(w, h, r, bow, cx, cz, seg=4, n=8):
    """Rounded rectangle whose sides swell by `bow` in the middle; w x h is measured over the swell."""
    out = []
    a, b = w / 2 - bow, h / 2 - bow
    for x, z in geo.rrect_n(2 * a, 2 * b, r, seg, n):
        kx, kz = max(0.0, 1 - (z / b) ** 2), max(0.0, 1 - (x / a) ** 2)
        out.append((cx + x * (1 + bow / a * kx), cz + z * (1 + bow / b * kz)))
    return out


TUBE = (-99.2, 100.4)  # middle of the picture tube
GLASS = (PANEL - 1.0, 380.0)  # depth of the middle of the glass, and its radius: a 9 in tube
RASTER = (177.8, 123.8)  # 7 x 4 7/8 in, technical manual page 7-1


def bezel(m):
    """Black frame: flat narrow rim, broad slopes, and an inner lip that runs back to the curved glass."""
    cx, cz, w, h = -102.2, 100.0, 223.0, 175.0
    x, z = TUBE

    def lp(g, y, r):
        return geo.xz(geo.rrect_n(w - 2 * g, h - 2 * g, r, 4, 8, cx, cz), y)

    def lip(w_, h_, r, d):
        return [geo.Vector((px, geo.tube_y(px - x, pz, z, *GLASS) + d, pz)) for px, pz in barrel(w_, h_, r, 3.4, x, z)]

    loops = [lp(0, PANEL + 0.5, 5), lp(0, PANEL - 9.6, 5), lp(0.7, PANEL - 11.3, 4.6), lp(2.2, PANEL - 12.0, 4), lp(5.0, PANEL - 11.6, 4),
             lip(187.4, 139.4, 9.0, -4.0), lip(185.0, 137.0, 8.0, -2.6), lip(184.6, 136.6, 8.0, 1.0)]  # fmt: skip
    # the tube behind it, as far as the bay leaves room: closes the view from behind
    back = [lip(197.0, 149.0, 9.0, 0.9), geo.xz(barrel(196.0, 148.0, 9.0, 3.4, x, z), PANEL + 27.0), geo.xz(barrel(176.0, 128.0, 12.0, 3.4, x, z), PANEL + 29.0)]
    return [geo.loft("bezel", loops, m["ramp"], False, False), geo.loft("tubeback", back, m["tubeback"])]


def tube(m):
    """(picture, unlit border): one curved face."""
    screen, edge = geo.crt_face(194, 146, GLASS[1], GLASS[0], TUBE[1], RASTER, m["screen"], m["tube"], 10)
    for ob in (screen, edge):
        geo.move(ob, (TUBE[0], 0, 0))
    return screen, edge


def drive(m, lit):
    """Front of a full-height 5.25-inch drive; origin in the middle of its face, y 0 the face."""
    w, h = 149.1, 85.6
    ob = geo.box("drive", (w, 14.0, h), (0, 7.0, -h / 2), m["panel"], 0.8, 2)
    rim = geo.box("slotrim", (w - 1.2, 3.0, 14.4), (0, 0.4, -1.2), m["panel"], 0.9, 2)
    x0, x1 = -20.0, 20.0
    # opening for the fingers: a ramp from the face back to the level of the slot, 35 % of the front high, then the dark throat behind the door
    way = [(-9, -24.6), (0, -24.6), (12.0, 5.6), (22, 5.6), (22, 37.6), (-9, 37.6)]
    geo.cut(ob, [geo.prism("s", way, "x", x0, x1, None)], m["ramp"])
    geo.cut(rim, [geo.prism("s", way, "x", x0, x1, None)], m["panel"])
    for a, b in ((-69.0, x0 - 1.5), (x1 + 1.5, 69.0)):  # disk slot either side, with bevelled lips
        for o in (ob, rim):
            sl = [geo.xz(geo.rrect(b - a + 2 * g, 4.4 + 2 * g, 0.3, 1, (a + b) / 2, 6.0), y) for g, y in ((2.6, -1.5), (0, 1.6), (0, 22.0))]
            geo.cut(o, [geo.loft("s", sl, None)], m["panel"])
    geo.shade(ob, math.radians(20))  # the ramp ends in a crisp edge
    geo.shade(rim, math.radians(20))
    out = [ob, rim, geo.box("throat", (w - 6, 1.0, 72), (0, 14.2, -30), m["void"], 0)]
    # the door, folded up inside the top of the opening, with its two hinge lugs
    out.append(geo.box("door", (38.8, 9.0, 4.6), (0, 3.2, 32.6), m["sheet"], 0.7, 1))
    for s in (-1, 1):
        out.append(geo.box("lug", (8.0, 3.0, 4.2), (s * 13.0, 3.6, 27.6), m["sheet"], 0.4, 1))
    out.append(geo.box("lug", (18.0, 1.4, 1.6), (0, 6.0, 29.6), m["sheet"], 0.2, 1))
    return out + lamp(m, -42.0, 0.0, -17.8, lit)


def drives(m):
    out = []
    for z, lit in ((139.4, True), (53.4, False)):
        out += [geo.move(p, (143.5, PANEL - 2.5, z)) for p in drive(m, lit)]
    return out


SILL = 8.4  # floor of the mouth in the far version, clear below the drives and the panel


def far(mat):
    e0, e1 = front_edge(0), front_edge(H)
    body = geo.prism("f", [(0, 0), (-e0, 0), (-e1, H), (0, H)], "x", -W / 2, W / 2, mat)
    mouth = geo.prism("s", [(-400, SILL), (PANEL, SILL), (PANEL, H - 1.5), (-400, H - 1.5)], "x", -W / 2 + 1.5, W / 2 - 1.5, None)
    geo.cut(body, [mouth], mat)
    # a well behind the glass, so that the tube is not buried in the block
    geo.cut(body, [geo.box("s", (206, 60, 160), (-102.2, PANEL, 20), None, 0)], mat)
    lip = [geo.Vector((x, geo.tube_y(x - TUBE[0], z, TUBE[1], *GLASS) + 1.0, z)) for x, z in barrel(184.6, 136.6, 8, 3.4, *TUBE, 2, 6)]
    rims = [geo.xz(geo.rrect_n(w, h, 5, 2, 6, -102.2, 100.0), y) for w, h, y in ((223, 175, PANEL), (219, 171, PANEL - 12))]
    out = [body, geo.loft("f", [*rims, lip], mat, False, False)]
    out += [geo.box("f", (14, 57, 31), (s * (W / 2 + 7.1), -333, 81.8), mat, 0) for s in (-1, 1)]
    out += [geo.box("f", (18, 18, 13), (s * 203, -y, -13), mat, 0) for s in (-1, 1) for y in (20, 296)]
    return out


def far_paint(m):
    """Painted over the finished front before the far bake: at that size slots, seams and small print need plain strokes."""
    y = PANEL - 4.4

    def quad(mat, x0, x1, z0, z1, d=0.0):
        return geo.face("paint", [(x0, y - d, z0), (x1, y - d, z0), (x1, y - d, z1), (x0, y - d, z1)], (0, -1, 0), m[mat])

    out = []
    for z in (139.4, 53.4):
        x, w, h = 143.5, 74.6, 42.8
        low = max(z - h, 12.4)  # clear of the lip, which the lower drive stands behind
        out.append(quad("p_front", x - w, x + w, low, z + h, -0.3))
        out += [quad("p_dark", x - w - 1, x + w + 1, q - 0.9, q + 0.9) for q in (z - h, z + h) if q > low - 1]
        out += [quad("p_dark", x + s * w - 0.9, x + s * w + 0.9, low, z + h) for s in (-1, 1)]
        out += [quad("p_dark", a, b, z + 3.2, z + 9.0) for a, b in ((x - 70, x - 21), (x + 21, x + 70))]
        out += [quad("p_dark", x - 20, x + 20, z + 5.6, z + 38), quad("p_ramp", x - 20, x + 20, z - 24.6, z + 5.6), quad("p_door", x - 19, x + 19, z + 33, z + 37, 0.2)]
    for x, z, w in ((36.8, 139.0, 13.0), (36.4, 89.3, 11.6), (36.2, 52.5, 13.0)):
        out += [quad("p_sheet", x - 8.5, x + 8.5, z - 2.6, z + 2.6), quad("p_print", x - w / 2, x + w / 2, z - 0.55, z + 0.55, 0.2)]
    return out
