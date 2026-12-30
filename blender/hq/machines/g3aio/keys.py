"""AppleDesign Keyboard (M2980, 1994), the keyboard sold with the Power Macintosh G3 All-in-One. Its keys and legends are those of the
Extended Keyboard II (shared/apple_ext2_input.py); the case is its own: a slab with a rounded front, a ledge behind the keys whose crease is
bowed, and a white label with the three lamps. x = 0 the middle, y = 0 the front edge, z = 0 the desk."""

import math

import art
import geo
import keyboard as kb
import ports
from commodore import plate
from machines.shared import apple_ext2_input as inp
from machines.quadra800.marks import INK, Label, NARROW, SERIF
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

U = kb.U
W, D, FRONT, BACK, FLAT = 470.0, 180.0, 16.0, 36.0, 152.0
TILT = math.degrees(math.atan((BACK - FRONT) / FLAT))
SOCKETS = ((-W / 2 + 4.0, 166.0, 17.0), (W / 2 - 4.0, 166.0, 17.0))
LABEL = (inp.PAD + 1.36 * U, inp.FY - 9.2, 50.0, 17.6)  # middle, size


def deck(x, y):
    """The ledge behind the crease climbs a little; the crease is nearest the keys at both ends."""
    z = FRONT + (BACK - FRONT) * min(y, 170.0) / FLAT
    c = 153.0 + 11.0 * (1 - (2 * x / W) ** 2)
    return z + (min(3.6, (y - c) * 0.3) if y > c else 0.0)


def lay(ob):
    return geo.move(ob, (0, 0, FRONT), (TILT, 0, 0))


def slab(m):
    """The case as sections side by side, rounded at both ends; every section has its own place of the crease."""
    n = 14
    loops = []
    ends = [(W / 2, 5.0, 5.0), (W / 2 - 0.9, 2.2, 2.0), (W / 2 - 2.6, 0.7, 0.6), (W / 2 - 5.5, 0.0, 0.0)]
    inner = [(W / 2 - 5.5) * (1 - 2 * i / n) for i in range(1, n)]
    for x, s, drop in [
        *((-x, s, q) for x, s, q in ends),
        *((-x, 0.0, 0.0) for x in inner),
        *((x, s, q) for x, s, q in reversed(ends)),
    ]:
        c = 153.0 + 11.0 * (1 - (2 * x / W) ** 2)

        def top(y, x=x, drop=drop):
            return deck(x, y) - drop

        pts = [(2.4 + s, 5.4), (0.5 + s, 6.4), (s, 8.2), (s, FRONT - 5.4 - drop * 0.6), (0.9 + s, FRONT - 2.4 - drop * 0.8), (2.8 + s, FRONT - 0.6 - drop), (6.0 + s, top(6.0)), (c, top(c)), (c + 5, top(c + 5)),
               (174.0 - s, top(174)), (177.6 - s, top(175) - 0.9), (179.4 - s, top(176) - 3.4), (180.0 - s, top(176) - 7.0), (180.0 - s, 8.2), (178.0 - s, 5.4)]  # fmt: skip
        loops.append([Vector((x, y, z)) for y, z in pts])
    ob = geo.loft("deck", loops, m["case"])
    geo.shade(ob, math.radians(26))
    return ob


def case(m):
    top = slab(m)
    keys = inp.key_list()

    def group(fn):
        return lay(kb.well([q for q in keys if fn(q)], -8.0, 8.0, 0.7, 1.0))

    kx, ky, nav, pad = inp.KX, inp.KY, inp.NAV, inp.PAD
    y = ky - 4 * U
    fs = [lambda q: q.x < nav - 5 and -q.y < ky + 1, lambda q: -q.y > ky + 1 and abs(q.x - kx) < 1]
    fs += [lambda q, i=i: -q.y > ky + 1 and abs(q.x - (kx + (2 + i * 4.5 + 1.5) * U)) < 1.6 * U for i in range(3)]
    fs += [lambda q: -q.y > ky + 1 and nav - 1 < q.x < nav + 2.5 * U, lambda q: -q.y > ky + 1 and q.x > pad]
    fs += [
        lambda q: nav - 1 < q.x < nav + 2.5 * U and ky - U - 1 < -q.y < ky + 1,
        lambda q: q.x > pad - 1 and -q.y < ky + 1,
    ]
    fs += [lambda q: nav - 1 < q.x < nav + 2.5 * U and -q.y < y + 1]
    geo.cut(top, [group(fn) for fn in fs], m["gap"])
    geo.cut(top, [group(lambda q: abs(q.x - nav - U) < 1 and abs(-q.y - ky + 3 * U) < 1)], m["gap"])
    for s, (sx, sy, sz) in zip((-1, 1), SOCKETS, strict=True):
        geo.cut(
            top,
            [geo.prism("c", geo.rrect(14.2, 13.0, 5.6, 4, sy, sz), "x", *sorted((sx, sx + s * 30)), None)],
            m["case"],
        )
    base = geo.box("kbbase", (W - 14, D - 14, 5.0), (0, D / 2, 1.4), m["case"], 1.0, 1)
    return [top, base]


def keyboard(m, arts):
    keys = inp.key_list()
    kb.assign(keys, arts["keys"])
    sculpt = {0: (1.6, 7), 1: (0.6, 3), 2: (0.0, -1), 3: (0.2, -5), 4: (0.4, -7), 5: (0.2, -7), 6: (1.8, 8)}
    caps = kb.caps(
        "caps", keys, {"key": m["key"]}, arts["keys"]["white"], inp.TOP, 9.2, 0.9, sculpt, 1.5, True, 1, False, True
    )
    lay(caps)
    p = case(m)
    x, y, w, h = LABEL
    p.append(lay(plate(m, arts, "k_lamps", w, h, (x, y, 0.16), (1, 0, 0), (0, 1, 0))))
    for i, n in enumerate(("num", "caps", "scroll")):
        p.append(lay(geo.box("lamp" + n, (4.4, 1.6, 0.34), (x + (i - 1) * 17.6 - 1.6, y - 6.4, 0.06), m["ledoff"], 0)))
    p.append(mark(m, arts, "k_sunk", 7.8, (0, 169.0, deck(0, 169.0) + 0.24), (1, 0, 0), (0, 1, 0.43)))
    p.append(plate(m, arts, "k_label2", 90, 44, (10, 92, 1.34), (-1, 0, 0), (0, 1, 0)))
    for yy, pw in ((12, 400), (166, 80)):
        for xx in (0,) if yy == 12 else (-160, 160):
            p.append(geo.box("pad", (pw, 5, 1.6), (xx, yy, 0), m["foot"], 0.5, 1))
    m2 = {**m, "print": m["plate"]}
    for s, (sx, sy, sz) in zip((-1, 1), SOCKETS, strict=True):
        for o in ports.minidin(m2, arts, 0, 0, 0, "k_din", 4.75, 0.8):
            p.append(geo.move(o, (sx + s * 1.2, sy, sz), (0, 0, -90 * s)))
    return {"keys": [caps], "case": p}


def far(m):
    def lp(y, z0, z1):
        return [Vector((-W / 2, y, z0)), Vector((W / 2, y, z0)), Vector((W / 2, y, z1)), Vector((-W / 2, y, z1))]

    k = m["case"]
    out = [geo.loft("f", [lp(0, 3, FRONT), lp(FLAT, 3, BACK), lp(D, 3, 42)], k)]
    kx, ky, fy, nav, pad = inp.KX, inp.KY, inp.FY, inp.NAV, inp.PAD
    for x0, x1, y0, y1 in (
        (kx, kx + 15 * U, ky - 5 * U, ky),
        (pad, pad + 4 * U, ky - 5 * U, ky),
        (nav, nav + 3 * U, ky - 2 * U, ky),
        (kx + 2 * U, kx + 15 * U, fy - U, fy),
        (nav, nav + 3 * U, fy - U, fy),
    ):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        out.append(lay(geo.loft("f", [geo.xy(pts, 0), geo.xy(pts, 9)], k, False, True)))
    return out


# --- artwork ---------------------------------------------------------------------------------------


def _lamps():
    """White label over the lamps, 50 x 17.6 mm: num lock, caps lock, scroll lock."""
    a = Label(50, 17.6, 12, (232, 231, 226), INK)
    for i, w in enumerate(("num", "caps", "scroll")):
        x = 3.4 + i * 17.6
        a.text(x, 5.2, w, 1.9, font=NARROW)
        a.text(x, 8.6, "lock", 1.9, font=NARROW)
    return a.done()


def _label():
    a = Label(90, 44, 5, (224, 223, 217))
    a.apple(5, 4.4, 4.6)
    a.text(12, 9.2, "AppleDesign Keyboard", 3.4, 39, SERIF)
    a.lines(12, 15.4, 2.6, 1.5, (("Apple Computer, Inc.", 16), ("Cupertino, CA 95014", 16)), SERIF)
    a.text(12, 25, "Family Number: M2980", 1.6, 20)
    a.lines(48, 15.4, 2.4, 1.4, (("Tested to comply with FCC standards.", 30), ("FOR HOME OR OFFICE USE", 24)))
    a.round_mark(52, 28, 2.6, "SA", 2.2)
    a.ru(62, 30, 4.4)
    a.text(12, 38.6, "\u00a9 1994 Apple Computer, Inc.", 1.3, 22)
    return a.done()


def prints(put):
    from machines.quadra800.marks import sunk_apple

    put("k_lamps", _lamps())
    put("k_label2", _label())
    put("k_sunk", sunk_apple(6.6, 22))


__all__ = ["art", "far", "keyboard", "prints"]
