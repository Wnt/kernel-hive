"""Compaq Enhanced keyboard with Windows keys, and the Compaq/Logitech M-S69 wheel mouse. Each round its own origin:
x 0 in the middle, y 0 at the front edge (keyboard) or the tail (mouse), z 0 the desk. Sources: deskproen.sources.md.
"""

import math

import commodore as cbm
import geo
import keyboard as kb
import parts
import ports

from machines import deskproen_art as print_art
from machines.deskproen_kit import cling, curve, ribbon, tree

U = kb.U
TOP = (6.0, 4.6)
KW, KD, KH = 457.2, 165.1, 38.1
SLOPE = 4.6  # degrees, of the key plane
X0 = -KW / 2 + 13.5  # left edge of the keys
Y0 = 147.0  # rear edge of the function keys, on the key plane
CORD = (-168.0, KD - 1, 19.0)
MCORD = (6.0, 122.0, 10.0)


def layout():
    big, mid, small = 3.9, 2.35, 1.9

    def one(s):
        return [("t", 1.5, 4.6, big, s)]

    def two(a, b):
        return [("t", 1.6, 4.3, 3.0, a), ("t", 1.6, 9.9, 3.0, b)]

    def word(*rows):
        return [("t", 1.4, 3.6 + i * 2.95, mid if len(rows) < 3 else small, s) for i, s in enumerate(rows)]

    def fn(f, x, y, s):
        return ("fn", x, y, s, f)

    keys = []

    def line(x, y, spec, r):
        got, _ = kb.row(x, y, spec, row=r)
        keys.extend(got)

    nav, pad = 15.38 * U, 18.76 * U
    line(0, 0, [(1, word("Esc"))], 0)
    for g in range(3):
        line((2 + g * 4.5) * U, 0, [(1, word(f"F{g * 4 + i + 1}")) for i in range(4)], 0)
    line(nav, 0, [(1, word("Print", "Screen", "SysRq")), (1, word("Scroll", "Lock")), (1, word("Pause", "Break"))], 0)
    y = 1.36 * U
    num = [two(a, b) for a, b in zip("~!@#$%^&*()_+", "`1234567890-=", strict=True)]
    line(0, y, [*((1, n) for n in num), (2, [("a", 1.6, 1.8, 3.0, "l"), ("t", 6.2, 4.2, mid, "Backspace")])], 0)
    line(0, y + U, [(1.5, [("a", 8.6, 1.2, 2.8, "l"), ("a", 8.6, 4.2, 2.8, "r"), ("t", 1.4, 4.0, mid, "Tab")]), *((1, one(c)) for c in "QWERTYUIOP"),
                    (1, two("{", "[")), (1, two("}", "]")), (1.5, two("|", "\\"))], 1)  # fmt: skip
    line(0, y + 2 * U, [(1.75, word("Caps", "Lock")), *((1, one(c)) for c in "ASDFGHJKL"), (1, two(":", ";")), (1, two('"', "'")),
                        (2.25, [("a", 1.6, 1.8, 3.2, "l"), ("t", 6.4, 4.2, mid, "Enter")])], 2)  # fmt: skip
    sh = [fn(print_art.shift, 1.6, 1.6, 2.9), ("t", 6.0, 4.2, mid, "Shift")]
    line(0, y + 3 * U, [(2.25, sh), *((1, one(c)) for c in "ZXCVBNM"), (1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/")), (2.75, sh)], 3)
    win, app = [fn(print_art.windows, 1.6, 1.6, 3.4)], [fn(print_art.menu, 1.6, 1.6, 3.2)]
    line(0, y + 4 * U, [(1.5, word("Ctrl")), (1.25, win), (1.25, word("Alt")), (5.75, ()), (1.25, word("Alt")), (1.25, win), (1.25, app), (1.5, word("Ctrl"))], 4)
    line(nav, y, [(1, word("Insert")), (1, word("Home")), (1, word("Page", "Up"))], 0)
    line(nav, y + U, [(1, word("Delete")), (1, word("End")), (1, word("Page", "Down"))], 1)
    ar = {w: [("a", 1.6, 1.8, 3.4, w)] for w in "lrud"}
    line(nav + U, y + 3 * U, [(1, ar["u"])], 3)
    line(nav, y + 4 * U, [(1, ar["l"]), (1, ar["d"]), (1, ar["r"])], 4)

    def pk(a, b=None, way=None):
        out = [("t", 1.5, 4.4, 3.2, a)]
        if b:
            out.append(("t", 1.5, 9.4, small, b))
        if way:
            out.append(("a", 1.5, 7.2, 2.8, way))
        return out

    line(pad, y, [(1, word("Num", "Lock")), (1, one("/")), (1, one("*")), (1, one("-"))], 0)
    line(pad, y + U, [(1, pk("7", "Home")), (1, pk("8", way="u")), (1, pk("9", "Pg Up"))], 1)
    line(pad, y + 2 * U, [(1, pk("4", way="l")), (1, pk("5")), (1, pk("6", way="r"))], 2)
    line(pad, y + 3 * U, [(1, pk("1", "End")), (1, pk("2", way="d")), (1, pk("3", "Pg Dn"))], 3)
    line(pad, y + 4 * U, [(2, pk("0", "Ins")), (1, pk(".", "Del"))], 4)
    keys.append(kb.Key(pad + 3 * U, y + U, U, 2 * U, one("+"), row=2))
    keys.append(kb.Key(pad + 3 * U, y + 3 * U, U, 2 * U, word("Enter"), row=3))
    return keys


def deck(y):
    """Height of the case top."""
    return 16.2 + (y - 12) * math.tan(math.radians(SLOPE))


def keyboard(m, arts):
    mat = m["shell"]

    def lp(inset, z, back=0.0):
        """Plan outline, a little narrower at the rear; z may follow the slope."""
        pts = []
        for x, y in geo.rrect(KW - 2 * inset, KD - 2 * inset, [max(1, 7 - inset), max(1, 15 - inset), max(1, 15 - inset), max(1, 7 - inset)], 5, 0, KD / 2):
            x *= 1 - 0.022 * y / KD
            pts.append(geo.Vector((x, y - back * y / KD, z(y) if callable(z) else z)))
        return pts

    def top(d):
        return lambda y: deck(max(y, 12)) - d - (max(0, 14 - y) / 14) ** 2 * 4.0

    body = geo.loft("kbody", [lp(3, 0), lp(1.2, 1.0), lp(0.4, 6), lp(0, lambda y: top(4)(y)), lp(0.6, top(1.7)), lp(2.0, top(0.5)), lp(4.2, top(0))], mat)
    geo.shade(body, math.radians(35))
    keys = layout()
    kb.assign(keys, arts["keys"])
    groups = [[keys[0]], *(keys[1 + 4 * g:5 + 4 * g] for g in range(3)), keys[13:16]]
    y = 1.36 * U
    rest = keys[16:]
    nav0, pad0 = 15.3 * U, 18.7 * U
    groups += [[k for k in rest if k.x < nav0], [k for k in rest if nav0 <= k.x < pad0 and k.y < y + 2.5 * U], [k for k in rest if nav0 <= k.x < pad0 and k.y > y + 3.5 * U],
               [k for k in rest if nav0 <= k.x < pad0 and y + 2.5 * U < k.y < y + 3.5 * U], [k for k in rest if k.x >= pad0]]  # fmt: skip

    def seat(ob):
        kb.tilt_onto(ob, SLOPE, Y0, deck(Y0) - 6.0)
        return geo.move(ob, (X0, 0, 0))

    for i, g in enumerate(groups):
        w = kb.well(g, 0.4, 30, 0.9)
        if i == 8:  # the single arrow key above the row of three: keep the two cuts apart
            w = kb.well(g, 0.4, 30, 0.88)
        geo.cut(body, [seat(w)], m["black"])
    cap = kb.caps("caps", keys, {"a": m["key"]}, arts["keys"]["white"], TOP, 9.6, 1.1, {0: (1.6, 8), 1: (0.9, 5), 2: (0.2, 1), 3: (0.2, -3), 4: (0.6, -7)}, fine=True, seg=2, skirt=False, plain=True)
    out = [body, seat(cap)]
    up, nrm = geo.Vector((0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE)))), geo.Vector((0, -math.sin(math.radians(SLOPE)), math.cos(math.radians(SLOPE))))

    def on(x, yk):
        """Point of the case top by key-plane coordinates."""
        yy = Y0 - yk * math.cos(math.radians(SLOPE))
        return geo.Vector((X0 + x, yy, deck(yy))) + nrm * 0.12

    out.append(cbm.plate(m, arts, "kbpanel", 76, 12.5, on(20.76 * U, 0.42 * U), (1, 0, 0), up))
    out.append(parts.wide(m, arts, "kbwarn", 56, on(16.88 * U, 3.78 * U), (1, 0, 0), up))
    for sx in (-1, 1):
        out.append(geo.box("kfoot", (26, 10, 1.6), (sx * 190, 16, -0.6), m["foot"], 0.4, 1))
        out.append(geo.box("kleg", (34, 14, 2), (sx * 185, 146, -0.4), mat, 0.6, 1))
    x, y, z = CORD
    out.append(ports.grip("kcord", ports.relief(8, y - 1, y + 14, 4, 6), m["cable"], x, z))
    return out


# --- mouse ---------------------------------------------------------------

LONG = 123.0  # length of the mouse
HALF = curve([(0, 0.3), (0.35, 4.2), (1.2, 7.8), (2.6, 11.3), (5, 15), (11, 20.2), (20, 24), (37, 28.4), (55, 31.2), (70, 32), (85, 31.5), (99, 30.3), (109, 28.4), (113.5, 27), (115.6, 24.6), (118.5, 18.2), (121, 11), (122.5, 5), (LONG, 0.5)])
RISE = curve([(0, 19), (14, 28), (35, 36.5), (55, 38.2), (76, 35.4), (97, 28.5), (112, 21.8), (LONG, 17)])


def mouse(m, arts):
    n = 26
    ys = [LONG * (0.5 - 0.5 * math.cos(math.pi * i / n)) for i in range(n + 1)]
    plan = [(HALF(y), y) for y in ys] + [(-HALF(y), y) for y in reversed(ys)]
    mid = LONG / 2

    def ring(k, h):
        return [geo.Vector((x * k, mid + (y - mid) * k, 3.0 + (RISE(mid + (y - mid) * k) - 3.0) * h)) for x, y in plan]

    # sides stand nearly upright to over half the height, then a definite shoulder and a flat dome
    ks = [(0.965, 0.0), (0.988, 0.06), (1.0, 0.22), (0.995, 0.46), (0.978, 0.62), (0.942, 0.745), (0.88, 0.84), (0.78, 0.905), (0.62, 0.955), (0.42, 0.984), (0.2, 0.998), (0.05, 1.0)]
    body = geo.loft("mouse", [ring(*q) for q in ks], m["mon"], False, True)
    geo.shade(body, math.radians(60))
    base = geo.loft("mousebase", [ring(0.94, -0.06), ring(0.965, 0.0)], m["under"], True, False)
    t = tree(body)
    down = geo.Vector((0, 0, -1))

    def drop(x, y):
        return t.ray_cast(geo.Vector((x, y, 90)), down)[0]

    def beside(s, y, h):
        """Point on the side wall at the part h of the local height."""
        return t.ray_cast(geo.Vector((s * 60, y, 3 + (RISE(y) - 3) * h)), geo.Vector((-s, 0, 0)))[0]

    def seam(pts, k=2, w=0.62, up=0.09):
        """Dark joint laid on the shell as a flat band that follows every facet."""
        path = []
        for a, b in zip(pts, pts[1:], strict=False):
            path += [a.lerp(b, i / k) for i in range(k)]
        path.append(pts[-1])
        at = [t.find_nearest(q)[:2] for q in path]
        rows = []
        for i, (q, nor) in enumerate(at):
            along = at[min(i + 1, len(at) - 1)][0] - at[max(i - 1, 0)][0]
            side = along.cross(nor).normalized() * w / 2
            rows.append([(t.find_nearest(q + side * s)[0] + nor * up) for s in (-1, 1)])
        return ribbon("mline", rows, m["dark"])

    bow = lambda x: 83.5 + 9.5 * (x / 29) ** 2  # noqa: E731
    arc = [drop(x, bow(x)) for x in [-26.5 + 53 * i / 12 for i in range(13)]]
    ends = {s: [beside(s, bow(29.5), h) for h in (0.7, 0.6)] for s in (-1, 1)}
    out = [body, base, seam([*reversed(ends[-1]), *arc, *ends[1]], 4, 0.62, 0.16)]
    for s in (-1, 1):  # the joint between the button and the side below it, from the end of the arc to the front corner
        out.append(seam([beside(s, y, 0.6) for y in (bow(29.5), 99, 105, 110, 114.5)]))
    out.append(seam([drop(0, y) for y in (83.7, 88, 92, 97)]))
    out.append(seam([drop(0, y) for y in (112.6, 115.5, 118.5)]))
    # wheel in its oval opening
    wy = 105.0
    z = drop(0, wy).z
    sl = (drop(0, wy + 7).z - drop(0, wy - 7).z) / 14
    n = 24
    ring2 = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    oval = lambda a, b, h: [geo.Vector((a * c, wy + b * s, z + h + b * s * sl)) for c, s in ring2]  # noqa: E731
    hole = [[drop(a * c, wy + b * s) + geo.Vector((0, 0, h)) for c, s in ring2] for a, b, h in ((6.0, 8.0, 0.1), (5.3, 7.2, 0.1))]
    out.append(geo.loft("wheelhole", hole, m["dark"], False, True))
    out.append(geo.loft("mwheel", [oval(5.4, 7.3, -0.4), oval(5.3, 7.1, 0.7), oval(4.6, 6.2, 1.8), oval(3.2, 4.4, 2.6), oval(1.2, 1.8, 3.0)], m["wheel"], False, True))
    out.append(cling(t, m, arts, "logogrey", 20.5, (-17.0, 76.0, 90), (1, 0.0, 0), (0.0, 1, 0), down, 12, 6, 0.25))
    for x, y in ((-17.4, 115), (17.4, 115), (-17, 25), (17, 25)):
        out.append(geo.cylinder("mpad", 4, 0, 1.4, "z", m["pad"], (x, y), 12, 0))
    out.append(geo.cylinder("mring", 20, 0.5, 1.6, "z", m["under"], (0, 55), 24, 0))
    out.append(geo.cylinder("mball", 8.0, 0.3, 1.7, "z", m["ball"], (0, 55), 14, 0))
    x, y, z = MCORD
    out.append(ports.grip("mcord", ports.relief(5.6, y - 4, y + 4, 2, 4.4), m["cable"], x, z))
    return out


def far(k):
    """Solids for the far version: keyboard, block of keys, mouse."""
    slab = geo.loft("f", [geo.xy(geo.rrect(KW - 4, KD, 9, 1, 0, KD / 2), z) for z in (0, lambda x, y: deck(max(y, 6)))], k, False)
    out = [slab]
    for x0, x1, y0, y1 in ((0, 14.98, 0, 1), (15.38, 18.38, 0, 1), (0, 14.98, 1.36, 6.36), (15.38, 18.38, 1.36, 3.36), (15.38, 18.38, 5.36, 6.36), (18.76, 22.76, 1.36, 6.36)):
        p0, p1 = Y0 - y1 * U + 1, Y0 - y0 * U - 1
        q = [(X0 + x0 * U + 1, p0), (X0 + x1 * U - 1, p0), (X0 + x1 * U - 1, p1), (X0 + x0 * U + 1, p1)]
        t = [(u + (3 if i in (0, 3) else -3), v + (3 if i < 2 else -2)) for i, (u, v) in enumerate(q)]
        out.append(geo.loft("f", [geo.xy(q, 8), geo.xy(t, lambda u, v: deck(v) + 4.2)], k, False))
    return out


def far_mouse(k):
    ys = [LONG * (0.5 - 0.5 * math.cos(math.pi * i / 14)) for i in range(15)]
    plan = [(HALF(y), y) for y in ys] + [(-HALF(y), y) for y in reversed(ys)]
    mid = LONG / 2
    ob = geo.loft("f", [[geo.Vector((x * s, mid + (y - mid) * s, 1 + (RISE(mid + (y - mid) * s) - 1) * h)) for x, y in plan] for s, h in ((0.98, 0), (0.99, 0.5), (0.95, 0.74), (0.78, 0.91), (0.4, 0.99))], k, False)
    geo.shade(ob, math.radians(60))
    return [ob]
