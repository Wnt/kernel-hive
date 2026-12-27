"""Keyboard of the Dialogue 80: bottom shell, upper shell, black top plate, 98 keys on their steel frame, and its lead.

Built flat in the frame of dialogue80_layout.py (z = 0 the face of the plate, y = 0 the second key row) and laid on the slope
by `lay`, which ends in the keyboard's own frame: origin on the desk under the middle of the plate.
"""

import math

import geo
import keyboard as kb
from machines import dialogue80_art as da
from machines import dialogue80_layout as lay
from machines import dialogue80_live as live
from parts import mark

PW, PD, PR, PX, PY = lay.PLATE
SIN, COS = math.sin(math.radians(lay.KTILT)), math.cos(math.radians(lay.KTILT))
SPLIT = -13.0  # parting line of the two shells, below the plate
OPEN = [
    (-229, -31),
    (-197, -31),
    (-197, -52),
    (224, -52),
    (224, 53),
    (138.5, 53),
    (138.5, 81),
    (71, 81),
    (71, 72),
    (-229, 72),
]
TABS = (-181, -109, -37, 35, 107, 179)  # clips of the plate, x
FLOOR = 8.0  # underside of the shell above the desk


def lay_on(ob):
    return geo.move(ob, (-PX, -PY * COS, lay.KMID - PY * SIN), (lay.KTILT, 0, 0))


def spot(x, y, z=0.0):
    """The same for one point."""
    return x - PX, (y - PY) * COS - z * SIN, lay.KMID + (y - PY) * SIN + z * COS


def ring(g, z, seg=7):
    return geo.xy(geo.rrect(PW + 2 * g, PD + 2 * g, PR + g, seg, PX, PY), z)


def grow(pts, d):
    """Square-cornered outline moved out by d."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True))
    s = d if area > 0 else -d
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        ax, ay = (p[0] > a[0]) - (p[0] < a[0]), (p[1] > a[1]) - (p[1] < a[1])
        bx, by = (b[0] > p[0]) - (b[0] < p[0]), (b[1] > p[1]) - (b[1] < p[1])
        out.append((p[0] + s * (ay + by), p[1] - s * (ax + bx)))
    return out


def upper(m):
    """Light shell: the rim round the plate and the deck under it with the opening for the keys."""
    r = lay.KRIM
    s = [(-60, -5.6), (r - 2.4, -5.6), (r - 2.4, SPLIT + 0.4), (r, SPLIT + 0.4), (r, -3.2), (r - 0.8, -0.6), (r - 2.4, 1.1), (r - 4.2, 1.7),
         (1.6, 1.7), (0.6, 1.2), (0.4, 0.4), (0.4, -3.0), (-60, -3.0)]  # fmt: skip
    ob = geo.loft("kupper", [ring(*q) for q in s], m["kshell"])
    geo.cut(ob, [geo.prism("s", OPEN, "z", -30, 30, None)], m["kshell"])
    geo.cut(ob, [geo.box("s", (15, 6, 9), (x, 99, -9), None, 0) for x in TABS], m["dark"])
    return lay_on(ob)


def plate(m, arts):
    """Black top plate with its four openings, and the silver Cray label in a shallow well."""
    ob = geo.loft("kplate", [ring(-0.2, -2.8), ring(-0.2, -0.5), ring(-0.6, 0)], m["kplate"])
    for pts in lay.OPENINGS:
        geo.cut(ob, [geo.prism("s", grow(pts, 1.3), "z", -0.7, 5, None)], m["kplate"])
    for pts in lay.OPENINGS:
        geo.cut(ob, [geo.prism("s", pts, "z", -9, 9, None)], m["dark"])
    walls = [
        geo.loft(
            "kwall",
            [geo.xy(grow(p, q), z) for q, z in ((0, -0.8), (0, -7), (1, -7), (1, -0.8))],
            m["kplate"],
            closed=True,
        )
        for p in lay.OPENINGS
    ]
    geo.cut(ob, [geo.box("s", (54, 13.5, 6), (-187, 86, -1.1), None, 0)], m["kplate"])
    lab = mark(m, arts, "label", 10.5, (-187, 86, -1.0), (1, 0, 0), (0, 1, 0))
    return [lay_on(o) for o in (ob, *walls, lab)]


def keys(m, arts):
    out = []
    for tone in "ab":
        ks = []
        for (x, r, w, h, t, s), rect in zip(lay.keys(), arts["keys"]["rects"], strict=True):
            if t != tone:
                continue
            k = kb.Key(
                lay.KX + x * lay.U,
                -lay.KY + (r - 0.5) * lay.U,
                w * lay.U,
                h * lay.U,
                [],
                "a",
                r,
                0.0 if w > 4 else 0.45,
            )
            k.rect = rect
            if s == live.KEY:
                lamp = k.x + k.w / 2, -k.y - k.h / 2 + 0.5, rect
            ks.append(k)
        flat = dict.fromkeys((-1.5, 0, 1, 2, 3, 4), (0, 0))
        ob = kb.caps(
            "caps", ks, {"a": m["key"]}, arts["keys"]["mid"][tone], da.TOP, 14.0, 0.6, flat, 1.5, True, 2, plain=True
        )
        geo.move(ob, (0, 0, -5))
        if tone == "a":
            out += [lay_on(o) for o in live.window(ob, *lamp, m["key"])]
        out.append(lay_on(ob))
    return out


def frame(m):
    """Black steel plate that carries the key switches."""
    pts = [(-229.5, 80), (-229.5, -51.5), (222, -51.5), (222, 80)]
    return lay_on(geo.prism("kframe", pts, "z", -11.2, -9.6, m["dark"]))


def lower(m, arts):
    """Bottom shell: a tray with a raised rim, a flat panel in the middle of its underside and four pads."""
    r = lay.KRIM

    def laid(g, z):
        return [geo.Vector(spot(p.x, p.y, p.z)) for p in ring(g, z)]

    def flat(g, z):
        return geo.xy(geo.rrect(PW + 2 * g, PD * COS + 2 * g, PR + g, 7, 0, 0), z)

    loops = [flat(-4, FLOOR + 2.4), flat(r - 6, FLOOR + 5), laid(r - 2.4, SPLIT - 0.4), laid(r, SPLIT - 0.4), laid(r, SPLIT - 2.2),
             flat(r - 0.4, FLOOR + 6.6), flat(r - 2.6, FLOOR + 2.8), flat(r - 7, FLOOR + 0.4), flat(-3, FLOOR), flat(-3.6, FLOOR + 1.2), flat(-5, FLOOR + 1.2)]  # fmt: skip
    ob = geo.loft("klower", loops, m["kshell"])
    x, y = lay.CORD
    hole = geo.rrect(15, 11, 5.4, 4, x, y - 2)
    geo.cut(ob, [geo.prism("s", hole, "z", -5, FLOOR + 20, None)], m["dark"])
    cups = [geo.cylinder("s", 10, -5, FLOOR + 1.9, "z", None, (sx * 208, 60), 24) for sx in (-1, 1)]
    geo.cut(ob, cups, m["kshell"])
    geo.cut(ob, [geo.cylinder("s", 3.6, -5, FLOOR + 9, "z", None, (px, -74), 14) for px in (-172, 0, 172)], m["dark"])
    parts = [ob]
    for sx in (-1, 1):
        parts.append(geo.cylinder("kfoot", 9.2, 0.4, FLOOR + 2, "z", m["dark"], (sx * 208, 60), 24, 0.6))
        parts.append(geo.cylinder("kfoot", 6.5, 0.4, FLOOR + 2, "z", m["dark"], (sx * 208, -57), 20, 0.6))
    parts.append(mark(m, arts, "taiwan", 5.0, (0, -20, FLOOR + 1.1), (1, 0, 0), (0, -1, 0)))
    return parts


def cord(m, end):
    """Grey lead: out below the rear edge, a slack bend on the desk and into the front of the display's foot. Keyboard frame."""
    x, y = lay.CORD
    ex, ey, ez = end
    r = 3.4
    pts = [(x, y - 2, 13), (x - 0.5, y, 7), (x - 4, y + 9, r + 0.3), (x - 26, y + 40, r), (x - 34, y + 76, r), (x - 6, y + 104, r),
           ((x + ex) / 2 + 14, (y + 104 + ey) / 2 + 8, r + 0.4), (ex, ey - 22, r + 3), (ex, ey, ez)]  # fmt: skip
    return [geo.tube("lead", pts, r, m["cable"], 10, 7)]


def far(c, k):
    """Silhouette of the keyboard for the distant version."""

    def lp(g, z):
        return [geo.Vector(spot(p.x, p.y, p.z)) for p in ring(g, z, 2)]

    low = geo.loft(
        "f",
        [
            geo.xy(geo.rrect(PW - 4, PD - 8, PR, 2, 0, 0), 2),
            lp(lay.KRIM, SPLIT),
            lp(lay.KRIM - 1, 0),
            lp(0.2, 1.2),
            lp(0, 0),
        ],
        c,
    )
    out = [low]
    for x0, x1, y0, y1 in (
        (-226, 67, -28, 49),
        (-191, 28, -47, -28),
        (75, 135, -48, 48),
        (75, 135, 58, 77),
        (142, 220, -48, 48),
    ):
        out.append(lay_on(geo.box("f", (x1 - x0, y1 - y0, 8.5), ((x0 + x1) / 2, (y0 + y1) / 2, 0.1), k, 0)))
    return out
