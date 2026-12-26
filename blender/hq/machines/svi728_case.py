"""Spectravideo SVI-728: the two halves of the case, the keyboard and the underside.
Millimetres; x = 0 the middle, y = 0 the front edge and 215 the rear, z = 0 the flat underside (the feet reach to -2.8).
The profile was solved from four photos at once with the outer size on the carton: svi728.sources.md."""

import math

import geo
import keyboard as kb
import pipeline as pl
from commodore import rounded
from machines import svi728_art as prints
from machines import svi728_live as live
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

HW, D, WALL, H = 202.5, 215.0, 2.5, 69.2
KINK = 140.8  # foot of the hump; the parting line levels off there too
CREST = 148.4  # its front edge
OPEN = (-180.6, 180.6, 18.4, 131.4)  # keyboard opening
PANE = (-74.2, 159.6, 197.4, 67.3)  # the lower field on the hump: x, x, rear edge, height
UP, REAR, DOWN = (0, 1, 0), (-1, 0, 0), (0, 0, 1)
FEET = ((-159.6, 43.3), (159.6, 43.3), (-159.6, 189.4), (159.6, 189.4))


def deck(y):
    """Upper surface in front of the hump and of the ledge beside it."""
    return 37.0 + (57.2 - 37.0) * y / KINK if y < KINK else 57.2 - 1.8 * (y - KINK) / (D - KINK)


def seam(y):
    return 25.5 + (39.4 - 25.5) * min(y, KINK) / KINK


# --- upper half -------------------------------------------------------------------------------


def upper_shell(name, mat, inset=0.0):
    """Sections across the machine from the front to the rear; each runs over the flange, the ledge and the hump."""
    n = 4

    def arc(x, z, r):
        return [(x - r + r * math.cos(a), z - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]

    def section(y, ledge, top, pull=0.0, r1=2.2, r2=2.0, lean=0.0, low=None):
        i = inset
        low = seam(y) + 0.3 - (8 if i else 0) if low is None else low
        rise = max(top - ledge, 0.0)
        half = 196.6 - 3.4 * rise / 12.0 - i - pull  # the flanks of the hump lean in
        flange = 201.0 - i - pull
        right = [(HW - i - pull, low), *arc(flange, ledge - i, max(r1 - i * 0.6, 0.5))]
        right += [(196.8 - i - pull, ledge - i), *arc(half, top - i + (0.002 if rise < 0.01 else 0), min(r2, max(rise * 0.8, 0.02)))]
        back = lambda z: y + (-lean * (z - low) if lean else 0)  # noqa: E731
        return [Vector((x, back(z), z)) for x, z in right] + [Vector((-x, back(z), z)) for x, z in reversed(right)]

    i, loops = inset, []
    for back, down, pull in ((0.0, 2.6, 2.4), (0.35, 1.3, 1.1), (1.1, 0.4, 0.35), (2.4, 0.0, 0.0)) if not i else ((0, 0, 0),):
        y = i + back
        loops.append(section(y, deck(y) - down, deck(y) - down, pull))
    loops.append(section(KINK + i * 0.5, deck(KINK), deck(KINK)))
    for y, z in ((KINK + 0.5, deck(KINK) + 0.8), (CREST - 1.0, H - 1.5), (CREST - 0.1, H - 0.4), (CREST + 1.2, H)):
        loops.append(section(y + i * 0.5, deck(KINK), z))
    lean = 1.5 / 30.0
    rear = ((2.6, 0.0, 0.0), (1.0, 0.45, 0.4), (0.25, 1.3, 1.2), (0.0, 2.6, 2.6)) if not i else ((0, 0, 0),)
    for back, down, pull in rear:
        y = D - i - back
        loops.append(section(y, deck(y) - down * 0.3, H - down, pull, lean=lean * (1 if back < 2 else 0.6)))
    return geo.loft(name, loops, mat)


def slab(x0, x1, y0, y1, z0, z1, r=1.0, grow=0.0):
    """Cutter over a rectangle of the plan; z0 and z1 may be functions of y; `grow` widens its top."""
    a = geo.rrect(x1 - x0, y1 - y0, r, 3, (x0 + x1) / 2, (y0 + y1) / 2)
    b = geo.rrect(x1 - x0 + 2 * grow, y1 - y0 + 2 * grow, r + grow, 3, (x0 + x1) / 2, (y0 + y1) / 2)
    f = lambda z: (lambda x, y: z(y)) if callable(z) else z  # noqa: E731
    return geo.loft("t", [geo.xy(a, f(z0)), geo.xy(b, f(z1))], None)


def upper(m):
    ob = upper_shell("upper", m["case"])
    geo.cut(ob, [upper_shell("in", None, WALL)], m["case"])
    x0, x1, y0, y1 = OPEN
    geo.cut(ob, [slab(x0, x1, y0, y1, 20, lambda y: deck(y) + 6)], m["case"])
    geo.cut(ob, [slab(x0, x1, y0, y1, lambda y: deck(y) - 1.3, lambda y: deck(y) + 1.3, 1.0, 3.4)], m["case"])  # sloped lip
    a, b, rear, low = PANE
    geo.cut(ob, [geo.loft("t", [geo.xy(geo.rrect(b - a - 1.6, rear - 124.8, 0.3, 1, (a + b) / 2, (124 + rear) / 2), low), geo.xy(geo.rrect(b - a + 2, rear - 121, 1.0, 1, (a + b) / 2, (124 + rear) / 2), 71)], None)], m["case"])
    dz, dy = H - deck(KINK), CREST - KINK
    for x in (a + 0.1, b - 0.1):  # the joint runs on down the front of the hump
        q = [(KINK - 0.4, deck(KINK) - 0.5), (KINK + 0.75, deck(KINK) - 0.4), (CREST + 0.75, H - 0.4), (CREST - 0.4, H + 0.2)]
        geo.cut(ob, [geo.prism("t", [(y - 0.2 * dy / dz, z) for y, z in q], "x", x - 0.4, x + 0.4, None)], m["case"])
    # the sunk field for the name of a cartridge: deep at the rear, running out to nothing in front
    r0, r1, f0, f1 = -69.2, 45.2, 168.8, 191.1
    wedge = [[(r0 + 3.2, f0, low - 0.02), (r1 - 3.2, f0, low - 0.02), (r1 - 3.2, f1 - 3.4, low - 2.4), (r0 + 3.2, f1 - 3.4, low - 2.4)],
             [(r0, f0, low + 0.03), (r1, f0, low + 0.03), (r1, f1, low + 0.03), (r0, f1, low + 0.03)]]  # fmt: skip
    under = [Vector((x, y, z - (0.2 if y == f0 else 0))) for x, y, z in wedge[0]]
    bed = geo.box("bed", (118, 25, 4.8), (-12, 179.9, low - 5.4), m["case"], 0)
    for o in (ob, bed):
        geo.cut(o, [geo.loft("t", [under, [Vector(p) for p in wedge[1]], [Vector((x, y, z + 3)) for x, y, z in wedge[1]]], None)], m["case"])
    for o in (ob, bed):
        geo.cut(o, [live.hole()], m["case"])
    ys = [189.0 - 4.9 * i for i in range(8)]
    geo.cut(ob, [geo.box("t", (103.2, 2.5, 8), (102.1, y, low - 5.5), None, 0) for y in ys], m["case"])
    pads = []
    for x in (178.0, -178.0):
        pad = geo.prism("pad", geo.rrect(16.0, 19.4, 1.0, 2, x, 49.0), "y", D - 3.4, D + 0.7, m["case"], 0.4, 1)
        pads.append(pad)
    hole = [geo.cylinder("t", 2.0, D - 8, D + 4, "y", None, (x, 50.0), 14) for x in (178.4, -178.4)]
    for p, h in zip(pads, hole, strict=True):
        h2 = h.copy()
        h2.data = h.data.copy()
        geo.cut(p, [h], m["void"])
        geo.bpy.context.collection.objects.link(h2)
        geo.cut(ob, [h2], m["void"])
    pads += [geo.cylinder("boss", 3.4, D - 9, D - 4.6, "y", m["void"], (x, 50.0), 10) for x in (178.4, -178.4)]
    louvre = []
    for y in ys:  # sloping slats close the view into the case, but for the last bit on the right
        q = [(y - 1.35, low - 0.75), (y - 1.35, low - 1.5), (y + 3.2, low - 3.4), (y + 3.2, low - 2.6)]
        louvre.append(geo.prism("slat", q, "x", 50.4, 151.0, m["slat"]))
        louvre.append(geo.decal("shade", 100.4, 0.7, (100.8, y + 0.95, low - 1.5), (1, 0, 0), UP, m["shade"], (0, 0, 0, 0)))
    geo.shade(ob, math.radians(32))
    return [ob, bed, live.door(m, low), *live.tub(m), *pads, *louvre, geo.box("fill_dark", (110, 58, 0.4), (102, 178, low - 7.4), m["dim"], 0)]


def plates(m, arts):
    flat = lambda name, w, h, x, y: geo.decal("p_" + name, w, h, (x, y, H + 0.05), (1, 0, 0), UP, m["plate"], arts[name][0])  # noqa: E731
    return [rounded(m, arts, "badge", 90.0, 17.0, 0.7, (-135.7, 166.6, H + 0.06), (1, 0, 0), UP), flat("msx", 15.8, 6.6, 176.0, 163.0)]


# --- lower half -------------------------------------------------------------------------------


def outline(half, y0, y1, z, r0, r1):
    """Plan loop, from the front right corner on, with a point at the kink on both sides."""
    p = geo.rrect(2 * half, y1 - y0, (r0, r1, r1, r0), 3, 0, (y0 + y1) / 2)
    p = p[:4] + [(half, KINK)] + p[4:12] + [(-half, KINK)] + p[12:]
    f = z if callable(z) else (lambda y: z)
    return [Vector((x, y, f(y))) for x, y in p]


def lower(m, holes):
    """`holes`: list of (cutters, material) from svi728_ports.py, cut one lot at a time."""
    i = WALL
    drop = lambda d: (lambda y: seam(y) - d)  # noqa: E731
    shell = [outline(192.7 - q, 18.0 + q * 0.6, 209.6 - q, z, 5, 4) for q, z in ((2.2, 0.0), (1.1, 0.3), (0.3, 1.1), (0.0, 2.2))]
    shell += [outline(195.4, 3.0, 211.3, drop(3.0), 5, 4), outline(HW, 0.0, D, drop(3.0), 5, 4), outline(HW, 0.0, D, drop(0.3), 5, 4)]
    shell += [outline(HW - i, i, D - i, drop(0.3), 3, 2), outline(HW - i, i, D - i, drop(1.2), 3, 2), outline(195.4 - i, 3.6 + i, 211.3 - i, drop(5.0), 3, 2),
              outline(192.7 - i, 18.0 + i, 209.6 - i, i, 3, 2)]  # fmt: skip
    ob = geo.loft("lower", shell, m["case"])
    for cutters, mat in holes:
        geo.cut(ob, cutters, mat)
    slots = [geo.box("t", (2.0, 40.0, 6), (s * (x + 5.105 * k), y, -2), None, 0) for s, x, y in ((1, 15.4, 112.2), (-1, 15.4, 112.2), (1, 35.4, 57.5), (-1, 35.4, 57.5)) for k in range(20)]
    geo.cut(ob, slots, m["case"])
    front = [geo.prism("t", FRONT, "x", s * (25.7 + 5.1 * k) - 1.0, s * (25.7 + 5.1 * k) + 1.0, None) for s in (1, -1) for k in range(26)]
    geo.cut(ob, front, m["case"])
    geo.cut(ob, [geo.cylinder("t", 3.35, -3, 9, "z", None, q, 14) for q in DEEP], m["void"])
    geo.cut(ob, [geo.cylinder("t", 4.4, -3, 17, "z", None, q, 16) for q in SCREWS], m["case"])
    geo.shade(ob, math.radians(32))
    lip = [outline(HW - 1.0 - q, 1.0 + q, D - 1.0 - q, lambda y, d=d: seam(y) + d, 4, 3) for q, d in ((0, -1.0), (0, 1.2), (1.2, 1.2), (1.2, -1.0))]
    p = [ob, geo.loft("tongue", lip, m["gap"], closed=True), geo.box("fill_dark", (376, 178, 0.4), (0, 114, 6.4), m["void"], 0)]
    p += [geo.prism("fill_front", [(24.6, 1.5), (25, 1.5), (12.6, 19.5), (12.2, 19.5)], "x", *sorted((s * 22, s * 156)), m["void"]) for s in (1, -1)]
    for q in DEEP:
        p.append(geo.cylinder("boss", 4.6, 2.0, 9.6, "z", m["void"], q, 14))
        geo.cut(p[-1], [geo.cylinder("t", 3.35, 1, 9, "z", None, q, 14)], m["void"])
    for x, y in SCREWS:
        tube = geo.cylinder("boss", 5.6, 0, 19, "z", m["case"], (x, y), 14)
        geo.cut(tube, [geo.prism("t", [(-5, 36.2), (19.2, -0.5), (19.2, -10), (-5, -10)], "x", x - 9, x + 9, None)], m["case"])
        geo.cut(tube, [geo.cylinder("t", 4.4, -3, 17, "z", None, (x, y), 16)], m["case"])
        p += [tube, geo.cylinder("screw", 3.3, 13.6, 17, "z", m["steel"], (x, y), 12, 0.5)]
        p += [geo.box("cross", (u, v, 0.3), (x, y, 13.5), m["void"], 0) for u, v in ((4.2, 0.9), (0.9, 4.2))]
    return p


# front slots in section (y, z): 5 mm of the flat underside, round the edge and 18 mm up the slope
FRONT = [(22.8, -4.0), (22.8, 4.0), (21.6, 4.0), (11.7, 17.4), (6.1, 13.2), (18.8, -4.0)]
DEEP = ((186.6, 202.0), (-75.9, 202.0), (-184.4, 202.0))  # the rear screw holes
SCREWS = ((-176.4, 11.9), (0.6, 11.9), (176.4, 11.9))


def underside(m, arts):
    p = []
    for x, y in FEET:
        ring = [geo.xy([(x + r * math.cos(math.tau * k / 18), y + r * math.sin(math.tau * k / 18)) for k in range(18)], z) for r, z in ((14.6, 0.1), (13.0, -0.45), (10.4, -1.2), (9.4, -1.5))]
        p.append(geo.loft("dome", ring, m["case"], False, True))
        p.append(geo.cylinder("foot", 8.7, -2.8, -1.4, "z", m["rubber"], (x, y), 18, 0.3))
    # frame round the channel switch
    f = geo.box("frame", (19.8, 20.8, 1.2), (182.0, 185.8, -1.0), m["case"], 0.3, 1)
    geo.cut(f, [slab(174.1, 189.9, 177.4, 194.2, -3, -0.4, 0.3)], m["case"])
    p.append(f)
    p.append(geo.decal("slot", 5.0, 10.0, (185.6, 185.7, -0.45), REAR, UP, m["void"], (0, 0, 0, 0)))
    p.append(geo.box("nub", (3.2, 3.6, 0.8), (185.6, 188.6, -0.7), m["black"], 0.2, 1))
    p.append(mark(m, arts, "CH34", arts["h"]["CH34"], (181.0, 185.7, -0.46), (0, 1, 0), (1, 0, 0)))
    p.append(mark(m, arts, "CHANNEL", arts["h"]["CHANNEL"], (176.3, 185.7, -0.46), (0, 1, 0), (1, 0, 0)))
    flat = lambda name, w, h, x, y: geo.decal("p_" + name, w, h, (x, y, -0.06), REAR, UP, m["plate"], arts[name][0])  # noqa: E731
    p += [flat("fcc", 101.5, 40.5, 0.2, 166.8), flat("serial", 43.5, 5.2, 0.9, 83.1)]
    p.append(rounded(m, arts, "rating", 50.5, 40.0, 1.0, (0.2, 57.3, -0.06), REAR, UP))
    p.append(geo.decal("d_tested", 28.5, 20.5, (148.0, 154.5, -0.06), (-1, -0.3, 0), (-0.3, 1, 0), m["decal"], arts["tested"][0]))
    p.append(geo.decal("d_passed", 13.6, 9.0, (176.4, 96.3, -0.06), (-1, 0.28, 0), (0.28, 1, 0), m["decal"], arts["passed"][0]))
    for n, x in (("EXPANSION", -12.6), ("PRINTER", -112.6), ("CASSETTE", -158.2)):
        p.append(mark(m, arts, n, arts["h"][n], (x, 205.2, -0.05), REAR, UP))
    return p


# --- keyboard ---------------------------------------------------------------------------------

TILT = math.degrees(math.atan2(57.2 - 37.0, KINK))
KEY_AT, KEY_H = (29.0, 35.2), 10.6  # the plane the caps stand on, under the middle of the front row; height of the caps


def key_list():
    out = []
    for name, r, x, w, _ in prints.keys():
        out.append(kb.Key(prints.X0 + x * kb.U, -(6 - r) * kb.U - kb.U / 2 + 0.8, w * kb.U, kb.U, (), "k", 0, 0.0 if name == "SPACE" else 0.75))
    return out


def tray(name, x0, x1, r0, r1, h, mat, slope=2.0, foot=0.45, front=3.1, rear=1.95):
    """Plain cover beside a key: from key width x0 to x1, over rows r0 to r1 (6 the front), h over the key plane.
    Its front and rear walls lie just outside the skirt of the key."""
    a, b = prints.X0 + x0 * kb.U, prints.X0 + x1 * kb.U
    y0, y1 = (6 - r1 - 0.5) * kb.U, (6 - r0 + 0.5) * kb.U
    lp = lambda i, f, r, z: geo.xy([(a + i, y0 + f), (b - i, y0 + f), (b - i, y1 - r), (a + i, y1 - r)], z)  # noqa: E731
    return geo.loft(name, [lp(foot, foot, foot, 0.0), lp(slope, front, rear, h - 0.3), lp(slope + 0.3, front + 0.3, rear + 0.3, h)], mat, False, True)


def keyboard(m, arts):
    keys = key_list()
    kb.assign(keys, arts["keys"])
    caps = kb.caps("caps", keys, {"k": m["key"]}, arts["keys"]["side"], top=prints.KEY_TOP, height=KEY_H, back=0.8, sculpt={0: (0.0, -TILT)}, r_top=2.6, seg=2, skirt=False)
    s, q = m["keyside"], m["keyplate"]
    low, h = [], 7.7
    low.append(tray("stopbar", 7.5, 10.0, 1, 1, h, q))
    low.append(tray("escstep", -1.2, -0.5, 2, 2, 6.6, s))
    low.append(tray("delstep", 12.5, 13.5, 1, 1, h, q))
    low.append(tray("shiftstep", 12.0, 13.5, 5, 5, h, q))
    low += [tray("capsrear", -1.2, -0.25, 4, 4.18, h, q), tray("capsfront", -1.2, -0.25, 4.82, 5, h, q), tray("poweron", -1.2, 1.25, 6, 6, h, q, front=1.8)]
    low += [tray("blank", 11.25, 13.875, 6, 6, h, q, 1.0, front=1.6, rear=0.0), tray("divider", 13.5, 13.875, 1, 5, h, q, 1.0, front=0.0)]
    u = lambda x: prints.X0 + x * kb.U  # noqa: E731
    for n, x, y in (("lampcaps", u(-1.2) + 9.0, 19.05 - 3.2), ("lamppower", u(-1.2) + 11.3, 1.0)):
        low.append(geo.box(n, (5.0, 1.7, 0.5), (x, y, h - 0.2), m["ledred"], 0.2, 1))
    low.append(mark(m, arts, "power_on", 3.0, (u(-1.2) + 29.8, 1.0, h + 0.05), (1, 0, 0), UP))
    x0, x1, y0, y1 = OPEN
    c = math.cos(math.radians(TILT))
    low.append(geo.box("frame", (x1 - x0 + 5, (y1 - y0) / c + 5, 1.0), ((x0 + x1) / 2, (75 - KEY_AT[0]) / c, -0.9), m["black"], 0))
    for o in (caps, *low):
        kb.tilt_onto(o, TILT, *KEY_AT)
    return [caps, *low]


__all__ = ["D", "FEET", "H", "HW", "KINK", "OPEN", "deck", "keyboard", "lower", "pl", "plates", "seam", "underside", "upper"]
