"""VT-340 keyboard: cast blue tray, black cover, 73 keys (RAFI), name plate, cord.

Built flat: x from the middle of the case, y = v up the slope from the front edge of the switch frame, z = n above the cover's face;
`lay` tilts it by SLOPE and stands it on the table. Sizes: sources.md."""

import math

import geo
import keyboard as kb
from machines.vt340 import art as vt340_art
from parts import mark

U = kb.U
SLOPE = 14.5
FRAME = 17 * U
LEFT, RIGHT, BACK, FRONT = 18.5, 18.5, 41.3, 20.2  # margins of the cover round the frame of 17 x 7 keys
COVER, FLARE = 13.4, 4.8  # height of the cover's rim, how far it spreads
TRAY = 45.0
YF = -162.0  # the front line on which the case stands, machine frame
X0 = -(LEFT + FRAME + RIGHT) / 2 + LEFT  # left edge of the switch frame
VF, VB = -FRONT - FLARE, 7 * U + BACK + FLARE  # rim, front and rear
WX = (LEFT + FRAME + RIGHT) / 2 + FLARE
SCULPT = {1: (0.6, 4), 2: (0.2, 1), 3: (0.0, -2), 4: (0.3, -5)}


def lay(ob):
    a = math.radians(SLOPE)
    v, n = VF + 14.0, -(COVER + TRAY)
    y, z = v * math.cos(a) - n * math.sin(a), v * math.sin(a) + n * math.cos(a)
    return geo.move(ob, (0, YF - y, -z), (SLOPE, 0, 0))


def point(x, v, n):
    """The same for one point."""
    a = math.radians(SLOPE)
    v0, n0 = VF + 14.0, -(COVER + TRAY)
    return (x, YF + (v - v0) * math.cos(a) - (n - n0) * math.sin(a), (v - v0) * math.sin(a) + (n - n0) * math.cos(a))


def rect(grow, n, r, less=(0, 0), seg=5):
    """Plan loop of the case: rim outline grown by `grow`; less = (front, rear) further in."""
    a, b = VF - grow + less[0], VB + grow - less[1]
    return geo.xy(geo.rrect(2 * (WX + grow), b - a, max(r + grow, 0.4), seg, 0, (a + b) / 2), n)


def openings():
    """Holes of the cover, in keys from the left and from the front."""
    main = [(2.75, 0), (10.75, 0), (10.75, 1), (13.75, 1), (13.75, 2), (13.25, 2), (13.25, 3), (14, 3), (14, 4), (13.5, 4), (13.5, 5), (0.5, 5), (0.5, 4),
            (0, 4), (0, 3), (0.25, 3), (0.25, 2), (0.75, 2), (0.75, 1), (2.75, 1)]  # fmt: skip
    arrows = [(15.5, 0), (16.5, 0), (16.5, 1), (17, 1), (17, 2), (16.5, 2), (16.5, 3), (15.5, 3), (15.5, 2), (15, 2), (15, 1), (15.5, 1)]

    def box(a, b, r):
        return [(a, r), (b, r), (b, r + 1), (a, r + 1)]

    return [main, arrows, box(15.5, 16.5, 4), box(0, 4, 6), box(5, 10, 6), box(11, 12, 6), box(13, 17, 6)]


def cover(m, fine=True):
    k = m["black"]
    e = FLARE
    if not fine:
        return geo.loft("f", [rect(0, -COVER, 9, seg=2), rect(-e, 0, 9, seg=2)], k)
    ob = geo.loft("cover", [rect(-0.3, -COVER, 9), rect(-e + 0.6, -1.6, 9), rect(-e, -0.5, 9), rect(-e - 1.2, 0, 9)], k)
    geo.cut(ob, [geo.loft("s", [rect(-3.2, -COVER - 2, 9), rect(-e - 3.0, -3.0, 9)], None)], k)
    holes = [geo.prism("s", [(X0 + x * U, v * U) for x, v in q], "z", -9, 6, None) for q in openings()]
    geo.cut(ob, holes, k)
    return ob


def tray(m, fine=True):
    b = m["blue"]
    t = -COVER
    if not fine:
        return geo.loft("f", [rect(-5, t - TRAY, 9, (9, 2), 2), rect(0, t, 9, seg=2)], b)
    loops = [rect(-15, t - TRAY, 6, (9, 2)), rect(-9.2, t - TRAY + 1.4, 9, (9, 2)), rect(-6.2, t - TRAY + 5.2, 11, (8, 2)), rect(-0.1, t - 1.6, 10), rect(0, t - 0.8, 10), rect(-0.8, t, 10)]
    ob = geo.loft("tray", loops, b)
    geo.cut(ob, [geo.loft("s", [rect(-12, t - TRAY + 5, 6, (9, 2)), rect(-5, t + 3, 7)], None)], b)
    notch = geo.box("s", (46, 30, 22), (2, VB - 6, t - TRAY - 1), None, 0)
    geo.cut(ob, [notch], b)
    return ob


def foot(m, fine=True):
    """Wedge under the rear on which the case stands level."""
    lo, hi = [], []
    for x, v in geo.rrect(2 * WX - 52, 128, 10 if fine else 0.5, 4 if fine else 1, 0, VB - 19 - 64):
        top = point(x, v, -COVER - TRAY + 1.5)
        low = point(x * 0.985, v, -COVER - TRAY - 30)
        lo.append(geo.Vector((x * 0.985, low[1] - low[2] * (top[1] - low[1]) / (top[2] - low[2]), 0.0)))
        hi.append(geo.Vector(top))
    out = [geo.loft("kbfoot" if fine else "f", [lo, hi], m["blue"])]
    if fine:  # the way out of the cord
        y = point(0, VB - 19, -COVER - TRAY)[1]
        geo.cut(out[0], [geo.box("s", (46, 40, 26), (2, y, 3), None, 0)], m["dark"])
    return out


def caps(m, arts, plain=False):
    ks = vt340_art.keys()
    kb.assign(ks, arts["keys"])
    parts = []
    for tone, white in arts["keys"]["white"].items():
        mine = [k for k in ks if k.tone == tone and k.w < 100]
        ob = kb.caps("caps_" + tone, mine, {tone: m["key"]}, white, vt340_art.TOPCUT, 14.0, 0.4, SCULPT, 2.2, True, 3)
        parts.append(ob)
    bar = [k for k in ks if k.w > 100]
    parts.append(kb.caps("caps_bar", bar, {"a": m["key"]}, arts["keys"]["white"]["a"], (9.0, 7.6), 13.4, 1.0, SCULPT, 1.6, False, 3))
    for ob in parts:
        geo.move(ob, (X0, 0, -3.4))
    return parts


def far_keys(mat):
    """The rows of keys as plain bars."""
    out = []
    for a, b, r in ((2.75, 10.75, 0), (0.75, 13.75, 1), (0.25, 13.25, 2), (0, 14, 3), (0.5, 13.5, 4), (0, 4, 6), (5, 10, 6), (11, 12, 6), (13, 17, 6), (15.5, 16.5, 4), (15.5, 16.5, 2), (15, 17, 1), (15.5, 16.5, 0)):
        x0, x1, v = X0 + a * U, X0 + b * U, r * U
        lo = [geo.Vector(p) for p in ((x0 + 0.5, v + 0.5, -1), (x1 - 0.5, v + 0.5, -1), (x1 - 0.5, v + U - 0.5, -1), (x0 + 0.5, v + U - 0.5, -1))]
        hi = [geo.Vector(p) for p in ((x0 + 3.3, v + 3, 10), (x1 - 3.3, v + 3, 10), (x1 - 3.3, v + U - 2.5, 10), (x0 + 3.3, v + U - 2.5, 10))]
        out.append(geo.loft("f", [lo, hi], mat))
    return out


def plate(m, arts):
    x, v = X0 - 2.6 + 20.8, 8.45 * U
    base = geo.box("badge", (41.6, 9.2, 0.8), (x, v, -0.1), m["zinc"], 0.25, 1)
    return [base, mark(m, arts, "badge", 9.2, (x, v, 0.78), (1, 0, 0), (0, 1, 0))]


def keyboard(m, arts):
    """(case, cover, keys)."""
    under = [geo.box("fill_switches", (FRAME, 7 * U, 5), (X0 + FRAME / 2, 3.5 * U, -9.5), m["dark"], 0)]
    top = [cover(m), *plate(m, arts)]
    keys = caps(m, arts)
    for ob in (*under, *top, *keys):
        lay(ob)
    box = lay(tray(m))
    label = mark(m, arts, "type", 16, point(-32, VB + 0.05 - 0.6, -COVER - TRAY + 32), (-1, 0, 0), (0, math.sin(math.radians(SLOPE + 7)) * -1, 1))
    return [box, *foot(m), label], top, keys, under
