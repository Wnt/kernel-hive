"""Keyboard of the VIP7801: pale wedge on a black foot, 108 keys, black strip with twelve write-on labels, cord to J1.

Deck frame: x from the middle, Y up the slope from the top edge of the digit row, both on the deck; `lay` puts it on the
desk frame of the keyboard, where y = 0 is the front edge of the deck and z = 0 the desk.
"""

import math

import geo
import keyboard as kb
from machines.vip7801 import art as vip7801_art
from machines.vip7801.case import inset
from parts import mark

U = kb.U
TILT = 12.5
SI, CO = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))
Y0, Y1 = -121.0, 104.0  # front and rear edge of the deck
HALF, LOW = 237.5, 241.0  # half width at the deck and at the lower edge
FRONT = 27.0  # height of the front face, square to the deck
BASE = 12.0  # black foot and rubber feet
MID = 11.25
FROW = 20.4  # lower edge of the function keys
ZF = BASE + FRONT * CO
BACK = ((Y1 - Y0) * CO, 14.0)  # y of the deck's rear edge; how much further the lower edge reaches
EXIT = (-150.0, BACK[0] + BACK[1] - 16, 7.0)


def lay(ob):
    return geo.move(ob, (0, -Y0 * CO, ZF - Y0 * SI), (TILT, 0, 0))


def deck(y):
    return ZF + y * SI / CO


def ring(q, e=0.0, drop=0.0, r=5.0, seg=4):
    """Outline between the lower edge (q = 0) and the deck (1), moved in by e, `drop` below the deck."""
    h = LOW + (HALF - LOW) * q - e
    a, b = FRONT * SI * (1 - q) + e, BACK[0] + BACK[1] * (1 - q) - e
    pts = geo.rrect(2 * h, b - a, max(r - e, 1.0), seg, 0, (a + b) / 2)
    return [geo.Vector((x, y, BASE + (deck(y) - BASE) * q - drop)) for x, y in pts]


def solid(name, mat, d=0.0):
    k = [(0, 0.8 + d, d - 0.0), (0.03, d, d), (0.5, d, d), (0.88, d, d)]
    loops = [ring(q, e, dr) for q, e, dr in k]
    loops += [ring(1, d + e, dr + d) for e, dr in ((0.35, 1.9), (1.0, 0.9), (2.0, 0.25), (3.4, 0.0))]
    return geo.loft(name, loops, mat)


def spot(x, r):
    """Upper left corner of a key in caps() coordinates."""
    return (x - MID) * U, (-FROW - U if r == vip7801_art.FN else r * U)


# wells in key pitches: main block with the space bar, pad, cluster, four groups of function keys
WELLS = [[(0, 0), (15.5, 0), (15.5, -4), (11.25, -4), (11.25, -5), (3.25, -5), (3.25, -4), (0, -4)], [(16, 0), (19, 0), (19, -5), (16, -5)],
         [(19.5, 0), (22.5, 0), (22.5, -5), (19.5, -5)]]  # fmt: skip
WELLS += [
    [(a, FROW / U + 1), (b, FROW / U + 1), (b, FROW / U), (a, FROW / U)]
    for a, b in ((0, 7.5), (8, 15.5), (16, 19), (19.5, 22.5))
]


def keys(m, arts):
    made = arts["keys"]
    sculpt = {-1: (0.6, 5), 0: (1.8, 7), 1: (1.0, 4), 2: (0.1, 0), 3: (0.0, -4), 4: (0.4, -7)}
    by = {}
    for (x, r, w, s, tone), rect in zip(vip7801_art.layout(), made["rects"], strict=True):
        px, py = spot(x, r)
        k = kb.Key(px, py, w * U, U, [], "a", int(r), 0.0 if w == 8 else 0.9)
        k.rect = rect
        by.setdefault(tone, []).append(k)
        del s
    out = []
    for tone, ks in by.items():
        ob = kb.caps(
            "caps_" + tone, ks, {"a": m["key"]}, made["flat"][tone], vip7801_art.TOPCUT, 11.6, 0.5, sculpt, 1.8, True, 2
        )
        geo.move(ob, (0, 0, -2.0))
        out.append(lay(ob))
    return out


def strip(m, arts):
    """Black strip above the function keys: twelve labels, two lamps."""
    z = 0.35
    out = [geo.box("strip", (428.6, 43.0, 0.7), (0, 63.5, -0.35), m["black"], 0)]
    for i in range(12):
        x = ((2 if i < 6 else 2.5) + i - MID) * U
        out.append(geo.prism("label", geo.rrect(15.8, 19.4, 2.6, 3, x, 54.3), "z", z - 0.1, z + 0.12, m["case"]))
    for n, lens, x, h, y in (("lit", "greenoff", 129.4, 2.6, 57.0), ("ready", "redoff", 206.0, 5.4, 58.6)):
        out.append(mark(m, arts, n, h, (x, y, z + 0.06), (1, 0, 0), (0, 1, 0)))
        out.append(geo.cylinder("lamp" + n, 1.6, z - 0.1, z + 0.9, "z", m[lens], (x, 50.6), 12, 0.5))
    x = (0.75 - MID) * U  # INIT on the front slope of CLEAR/RESET
    out.append(mark(m, arts, "init", 2.4, (x, FROW + 1.72, 5.0), (1, 0, 0), (0, 0.29, 1)))
    return [lay(o) for o in out]


def keyboard(m, arts):
    """(fixed parts, parts of the lift-off upper shell)."""
    c = m["case"]
    top = solid("ktop", c)
    under = solid("s", None, 3.0)
    for v in under.data.vertices:
        if v.co.z < BASE + 1:
            v.co.z = BASE - 5
    geo.cut(top, [under], c)
    geo.cut(
        top,
        [lay(geo.prism("s", inset([((x - MID) * U, y * U) for x, y in q], -0.9), "z", -9, 12, None)) for q in WELLS],
        c,
    )
    lid = [top, *strip(m, arts)]
    parts = keys(m, arts)
    b = m["rear"]
    y1 = BACK[0] + BACK[1]
    plan = [
        geo.xy(geo.rrect(2 * (LOW - e), y1 - f - e, 4, 2, 0, (f + y1 - e) / 2), z)
        for e, f, z in ((3.4, 9.5, BASE + 1.5), (3.4, 9.5, BASE - 0.4), (17, 26, BASE - 1.0), (18, 27, 3.0))
    ]
    parts.append(geo.loft("kpan", plan, b))
    parts.append(lay(geo.box("switchplate", (440, 142, 1.2), (0, -27, -5.6), m["void"], 0)))
    for x in (-222, 222):  # posts that carry the switch plate
        for y in (30, 160):
            parts.append(geo.cylinder("kpost", 3.5, BASE, deck(y) - 7.0, "z", b, (x, y), 10))
    for x in (-190, 190):
        for y in (48, 195):
            parts.append(geo.cylinder("kfoot", 9, 0, 3.4, "z", m["cord"], (x, y), 16, 0.6))
    return parts, lid


def cord(m, start, plug):
    """Round cord from the rear of the keyboard's foot, between keyboard and cabinet, round the left side to J1."""
    k = m["cord"]
    r = 3.1
    x, y, z = start
    px, py, pz = plug
    path = [(x, y - 3, z), (x, y + 6, z), (x - 12, y + 15, r + 1), (x - 50, y + 17, r), (x - 92, y + 24, r), (x - 112, y + 56, r), (x - 116, y + 150, r), (x - 113, y + 280, r),
            (x - 112, y + 390, r), (x - 96, y + 462, r), (x - 40, y + 500, r), (px - 30, py + 38, r + 0.5), (px - 6, py + 40, 12), (px, py + 26, pz - 8), (px, py + 8, pz), (px, py - 2, pz)]  # fmt: skip
    return [geo.tube("kcord", path, r, k, 10, 7), geo.cylinder("grommet", 4.6, y - 2, y + 3, "y", k, (x, z), 14, 0.5)]
