"""Case of the Apple IIGS round its own origin: x = 0 the middle, y = 0 the nose, z = 0 the desk.
Mouldings: lid (grooved cover), base (nose, side walls, floor). The rear panel is iigs_rear.py.
Figures: iigs.sources.md; walls 2.5 mm.
"""

import math

import geo
from commodore import plate
from parts import mark

W, D, H = 284.0, 341.3, 117.0
LY = 40.3  # front of the lid
SLOTS = [i * 10.0 for i in range(-13, 14)]
SIDE = [105.5, 95.0, 84.6, 74.2]


def rise(y):
    return 0.0 if y < LY else (y - LY) * 0.1105


def plan(side, front, back, z, r=3.0, seg=3):
    """Outline of the base at its walls' insets, with a break in each side where the slope begins."""
    x, y0, y1 = W / 2 - side, front, D - back
    r = max(r, 0.05)
    pts = []
    for cx, cy, a0 in ((x - r, y0 + r, -90), (x - r, y1 - r, 0), (-x + r, y1 - r, 90), (-x + r, y0 + r, 180)):
        arc = [(cx + r * math.cos(math.radians(a0 + 90 * i / seg)), cy + r * math.sin(math.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
        if a0 == 0:
            pts.append((x, LY))
        pts += arc
        if a0 == 90:
            pts.append((-x, LY))
    return geo.xy(pts, z)


def lid(m):
    """Cover: straight front, side edge climbing to the rear, grooved top and flanks."""
    k = m["case"]
    cy, dy = (LY + D) / 2, D - LY

    def lp(i, z, r=3.0):
        return geo.xy(geo.rrect(W - 2 * i, dy - 2 * i, max(r - i * 0.6, 0.6), 3, 0, cy), z)

    def low(d):
        return lambda x, y: 34.5 + d + (y - LY) * 0.1095

    loops = [lp(0.5, low(0)), lp(0, low(0.5)), *[lp(i, H - v) for i, v in reversed(geo.edge_arc(2.6, 3))]]
    ob = geo.loft("lid", loops, k)
    geo.cut(ob, [geo.loft("in", [lp(2.5, 10), lp(2.5, H - 2.5)], None)], k)
    geo.cut(ob, [geo.box("g", (2.3, 266.5, 4), (x, 203.7, H - 1.2), None, 0) for x in SLOTS], m["shade"])
    geo.cut(ob, [geo.box("t", (2.3, 214, 8), (x, 203, H - 6), None, 0) for x in SLOTS if abs(x) > 15], k)
    geo.cut(ob, [geo.box("s", (4, 268.4, 2.1), (s * (W / 2 + 0.7), 203.6, z - 1.05), None, 0) for s in (-1, 1) for z in SIDE], m["shade"])
    geo.cut(ob, [geo.box("b", (261.4, 20, 95), (0, D, 10), None, 0)], k)  # the rear is open below its top band
    geo.cut(ob, [geo.box("w", (4.6, 12, 9.5), (s * 134.9, D, 77.6), None, 0) for s in (-1, 1)], k)
    geo.shade(ob, math.radians(28))
    return ob


def lid_inside(m, arts):
    """Sheet-metal shield against the inside of the lid, its rear half slotted, and the clips along both sides."""
    z = 112.4
    p = [geo.box("shieldback", (272, 296, 0.4), (0, 192, z + 0.4), m["black"], 0), geo.box("shield", (272, 296, 0.4), (0, 192, z), m["tin"], 0)]
    p.append(mark(m, arts, "lid_slots", 152, (0, 254, z - 0.08), (-1, 0, 0), (0, 1, 0)))
    p += [geo.box("lidclip", (2.4, 7, 3), (s * 138.4, y, 66 if y > 200 else 58), m["tin"], 0) for s in (-1, 1) for y in (92, 160, 228, 296)]
    return p


def badge(m, arts):
    rect, asp = arts["word"]
    from machines.iigs_art import WORD_H, WORD_W

    y = LY - 0.06
    n = 13.8 / 0.725
    ring = mark(m, arts, "apple", n, (-113.2 + n * 0.0045, y, 55.9))
    return [ring, geo.decal("d_word", WORD_W, WORD_H, (-101.68 + (58 / 50) + WORD_W / 2, y, 61 - 34 / 50 - WORD_H / 2), (1, 0, 0), (0, 0, 1), m["decal"], rect)]


# columns of the vents in the floor, and which of them each row has
COLS = [127.5, 119.4, 111.4, 103.4, 86.1, 78.0, 70.1, 62.1, 54.1, 40.3, 32.3, 24.3, 16.3, -13.7, -21.7, -29.7, -37.7, -51.7, -59.8, -67.9, -75.9, -83.8, -101.6, -109.7, -117.9, -126.1]
A, B, C, DD, E, F = range(4), range(4, 9), range(9, 13), range(13, 17), range(17, 22), range(22, 26)
VENTS = {313: (2, 3, *B, *C, *DD, *E, 22, 23), 278: (*A, 5, 7, 8, *C, 13, 14, 15, *E, *F), 249.6: (*A, 4, 6, 7, 8, *C, *DD, *E, *F),
         221.4: (*A, 6, 7, 8, 10, 11, 12, *DD, *E, *F), 193.2: (*A, 20, 21, *F), 158.2: (0, 1, 3, 21, 24, 25), 130: (*A, 20, 21, 22, 23), 115.6: F,
         101.4: (2, 3, 20, 21, 22, 23), 67.4: (2, 3, *B, 11, 12, 14, 15, 16, 17, 18, 19, *F), 39: (*B, *C, *DD, 17, 19, 20)}  # fmt: skip


def pill(x, y, w=5.2, h=13.0):
    """Round-ended vent."""
    r = w / 2
    return [(x + r * math.cos(math.radians(t)), y + (h / 2 - r) * s + r * math.sin(math.radians(t))) for s, t0 in ((1, 0), (-1, 180)) for t in range(t0, t0 + 181, 45)]


def base(m):
    """Nose, ridge along the sides, parting groove, walls and floor in one moulding."""
    k = m["case"]

    def z(v, nose=0.0):
        return lambda x, y: v + rise(y) + nose * min(max(y, 0) / LY, 1)

    loops = [
        plan(8, 16, 2.5, 5.5), plan(2, 5.0, 1.5, 9.5), plan(1.4, 3.6, 1.5, 12.5), plan(1.0, 1.6, 1.5, z(19.8)), plan(1.6, 2.2, 2, z(20.5)), plan(3.2, 3.8, 3, z(20.6)),
        plan(3.2, 3.8, 3, z(23.6)), plan(0.6, 0.6, 0.5, z(23.7)), plan(0, 0, 0, z(24.4)), plan(0, 0, 0, z(26.2, 5.0)), plan(0.5, 0.5, 0.3, z(27.4, 5.2)),
        plan(1.6, 1.8, 1.2, z(28, 5.4)), plan(3.4, 4.0, 3, z(28.3, 5.5)),
    ]  # fmt: skip
    ob = geo.loft("base", loops, k)
    geo.cut(ob, [geo.box("bay", (268, 290.5, 120), (0, 192.75, 8), None, 0)], k)
    geo.cut(ob, [geo.box("nose", (260, 30, 11.5), (0, 34, 8.4), None, 0)], k)
    geo.cut(ob, [geo.box("rear", (263, 24, 90), (0, 347, 8), None, 0)], k)
    geo.cut(ob, [geo.prism("v", pill(COLS[c], y), "z", 2, 12, None) for y, cs in VENTS.items() for c in cs], k)
    geo.cut(ob, [geo.prism("r", geo.rrect(9.4, 9.4, 4.6, 3, s * 130, 30), "z", 2, 11, None) for s in (-1, 1)], k)
    geo.cut(ob, [geo.box("c", (w, 12, 6), (x, y, 3), None, 0) for x, y, w in ((104.5, 36, 16), (2, 30, 14), (-103, 36, 16))], k)
    geo.shade(ob, math.radians(28))
    return ob


def underside(m, arts):
    from machines.iigs_rear import disc

    k, p = m["case"], []
    for s in (-1, 1):
        p.append(geo.box("foot", (13.4, 27, 6.4), (s * 126.4, 328.5, 0), m["foot"], 1, 1))
        p.append(geo.box("foot", (14, 27, 6.4), (s * 126.4, 91.5, 0), m["foot"], 1, 1))
        p.append(geo.cylinder("screw", 3.2, 6.6, 9, "z", m["steel"], (s * 130, 30), 12))
    for x, y, w in ((104.5, 34, 13), (2, 28, 11), (-103, 34, 13)):
        p.append(geo.box("clip", (w, 5, 3), (x, y, 5.8), k, 0.8, 1))
    # small square holes over the clips of the inner shield
    for x, y, w, h, turn in ((87.9, 232.8, 7.6, 4.2, 0), (41.1, 232.8, 7.6, 4.2, 0), (6.3, 236, 7.6, 4.2, 0), (125.5, 210.7, 7.6, 4.2, 0), (-79.8, 85.2, 7.8, 4.2, 0),
                             (124.1, 74.3, 7.8, 4.2, 0), (38.7, 75, 7.8, 4.2, 0), (-81.6, 62.8, 17, 5, 0), (-94.2, 133.7, 7.6, 4.2, 35), (-125.1, 133.7, 7.6, 4.2, -35), (-104, 84, 20, 5, 4)):  # fmt: skip
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        p.append(geo.decal("cliphole", w, h, (x, y, 5.43), (-c, q, 0), (q, c, 0), m["void"], (0, 0, 0, 0)))
    p += [disc("cliphole", r, 5.43, m[n], (1, y), 12) for r, n, y in ((3.0, "void", 315), (3.0, "groove", 65), (2.0, "void", 65))]
    p.append(geo.box("nub", (2, 26, 2), (0.8, 277, 3.8), k, 0.4, 1))
    p.append(disc("gate", 9.8, 5.42, m["groove"], (0.6, 205), 24))
    p.append(disc("gate", 9.3, 5.36, k, (0.6, 205), 24))
    p.append(plate(m, arts, "label", 128.5, 67, (0.8, 127.5, 5.42), (-1, 0, 0), (0, 1, 0)))
    return p


def lamp(m):
    """Dark window of the power lamp, lying in the sloping top of the nose."""
    y0, y1, x = 13.5, 26.5, 113.0

    def top(y):
        return 28.3 + 5.5 * min(y / LY, 1) + 0.12

    ring = [[(sx * (1.15 + d) + x, y0 - d if e else y1 + d, top(y0 if e else y1) + z) for sx, e in ((-1, 1), (1, 1), (1, 0), (-1, 0))] for d, z in ((0.0, 0.0),)]
    return [geo.face("lamp", ring[0], (0, 0, 1), m["lampoff"])]


def insides(m):
    """Black stand-ins: what the open grooves and the floor vents show while the bay is empty."""
    return [geo.box("fill_top", (270, 292, 1), (0, 191, 110), m["black"], 0), geo.box("fill_floor", (262, 280, 1), (0, 190, 12), m["black"], 0), geo.box("fill_nose", (256, 26, 0.6), (0, 34, 9), m["black"], 0)]
