"""Compaq Internet Keyboard of the Presario 5000 and 7000 sets (2000-2001), 104 keys and 15 media buttons.
Local frame: x 0 the middle of the case, y 0 the rear edge of the number row, z 0 the desk, front -Y.

The plan is read off the set-up poster 237469-372: its picture of the keyboard was straightened with the 19.05 mm key
pitch as the scale (12 keys, fit within 6 pixels of 2000). U(...) below takes those plan coordinates: u to the right
from the left edge of the number row, v towards the typist. Shapes, legends and the media strip follow the frames of a real
one in video 41QVklCBflc (its red sticker and its card reader are left out). Heights are estimates (presario5000.sources.md).
"""

import math

import geo
import keyboard as kb

from machines import presario5000_live as live

P = kb.U
TOP = (6.0, 5.4)
SLOPE, Z0 = 5.0, 24.5  # slope of the top, its height at the rear edge of the number row
SINK = 6.0
MID = 219.0
FH = 14.6  # the function row's caps are not as deep as the others
CAPS = 1.38 * P  # the Caps Lock cap is stepped: its top is this wide
CORD = (236.0 - MID, 73.0, 14.0)  # where the cord leaves the rear


def ztop(y):
    return Z0 + y * math.tan(math.radians(SLOPE))


def U(u, v):
    return u - MID, -v


def big(s, x=1.7, y=5.4, h=4.0):
    return [("t", x, y, h, s)]


def two(a, b):
    return [("t", 2.4, 4.6, 3.2, a), ("t", 2.0, 11.6, 4.0, b)]


def small(s, h=2.3, x=1.4, y=8.0):
    """One or two lines, half way down the cap."""
    return [("t", x, y - (0.75 * h if "\n" in s else 0), h, s)]


def thick_arrow(d, x, y, s, ink):
    q = [(0.5, 0), (1, 0.42), (0.74, 0.42), (0.74, 1.3), (0.26, 1.3), (0.26, 0.42), (0, 0.42)]
    d.line([(x + a * s, y + b * s) for a, b in [*q, q[0], q[1]]], fill=ink, width=max(1, round(s * 0.11)), joint="curve")


def hook(d, x, y, s, ink):
    """Enter: an arrow to the left with its shaft turned up at the right end."""
    w = max(1, round(s * 0.09))
    d.line([(x + s, y), (x + s, y + s * 0.42), (x + s * 0.3, y + s * 0.42)], fill=ink, width=w)
    d.polygon([(x, y + s * 0.42), (x + s * 0.42, y + s * 0.2), (x + s * 0.42, y + s * 0.64)], fill=ink)


def tabs(d, x, y, s, ink):
    """Two arrows against their stops, back and on."""
    w = max(1, round(s * 0.07))
    for dy, way in ((0.0, 1), (1.35, -1)):
        a, b = (x, x + s) if way > 0 else (x + s, x)
        yy = y + dy * s
        d.line([(a, yy - s * 0.24), (a, yy + s * 0.24)], fill=ink, width=w)
        d.line([(a + way * s * 0.3, yy), (b, yy)], fill=ink, width=w)
        d.polygon([(a + way * s * 0.08, yy), (a + way * s * 0.42, yy - s * 0.17), (a + way * s * 0.42, yy + s * 0.17)], fill=ink)


def broken_bar(d, x, y, s, ink):
    w = max(1, round(s * 0.1))
    d.line([(x, y), (x, y + s * 0.4)], fill=ink, width=w)
    d.line([(x, y + s * 0.62), (x, y + s)], fill=ink, width=w)


def rule(d, x, y, s, ink):
    d.line([(x, y), (x + s, y)], fill=ink, width=max(1, round(s * 0.025)))


def bump(d, x, y, s, _ink):
    """The raised bar for the fingertip."""
    d.line([(x, y), (x + s, y)], fill=(214, 212, 206), width=max(1, round(s * 0.2)))
    d.line([(x, y + s * 0.13), (x + s, y + s * 0.13)], fill=(150, 148, 142), width=max(1, round(s * 0.08)))


BUMP = ("fn", 5.0, 11.8, 3.2, bump)


def flag(d, x, y, s, ink):
    """The waving four-pane window with its trail of dots."""

    def p(a, b):
        return x + s * (0.42 + 0.72 * a), y + s * (0.1 + 0.86 * b - 0.1 * math.sin(a * math.pi) + 0.06 * a)

    w = max(1, round(s * 0.09))
    for a in (0, 0.5, 1):
        d.line([p(a, 0), p(a, 1)], fill=ink, width=w)
    for b in (0, 0.5, 1):
        d.line([p(i / 8, b) for i in range(9)], fill=ink, width=w, joint="curve")
    r = s * 0.035
    for i in range(4):
        for k in range(7):
            cx, cy = x + s * (0.02 + 0.11 * i), y + s * (0.13 + 0.14 * k - 0.02 * i)
            q = r * (0.6 + 0.2 * i)
            d.ellipse((cx - q, cy - q, cx + q, cy + q), fill=ink)


def menu(d, x, y, s, ink):
    w = max(1, round(s * 0.09))
    d.rectangle((x, y, x + s * 0.8, y + s), outline=ink, width=w)
    for i in range(3):
        d.line([(x + s * 0.18, y + s * (0.26 + 0.22 * i)), (x + s * 0.62, y + s * (0.26 + 0.22 * i))], fill=ink, width=w)
    d.line([(x + s * 0.55, y + s * 0.5), (x + s * 1.05, y + s * 1.05)], fill=ink, width=w * 2)


def keys():
    """The sculpted caps; the four of the arrows are built apart."""
    out = []

    def add(u, v, items, w=1.0, h=P, row=2, hk=1.0, dish=0.8):
        out.append(kb.Key(u, v, w * P, h * hk, items, "key", row, dish))
        return u + w * P

    v = -21.6
    out.append(kb.Key(0, v, 22.6, FH, small("Esc", 2.4, 2.4, 5.4), "key", 0, 0.5))
    for n, start in enumerate((36.0, 121.8, 207.6)):
        for i in range(4):
            out.append(kb.Key(start + i * P, v, P, FH, small(f"F{4 * n + i + 1}", 2.4, 2.6, 5.0), "key", 0, 0.5))
    for i, s in enumerate(("Prt Scrn\nSys Rq", "Scroll\nLock", "Pause\nBreak")):
        line = [] if i == 1 else [("fn", 1.5, 4.1, 9.6 if i == 0 else 7.0, rule)]
        out.append(kb.Key(290.6 + i * P, v, P, FH, [("t", 1.6, 3.4, 2.0, s.split("\n")[0]), ("t", 1.6, 6.8, 2.0, s.split("\n")[1]), *line], "key", 0, 0.5))

    u = 0
    for a, b in ("~`", "!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+="):
        u = add(u, 0, two(a, b), row=1)
    add(u, 0, [("a", 3.0, 4.6, 4.4, "l"), ("t", 8.6, 8.0, 2.4, "Backspace")], 2, row=1)
    u = add(0, P, [("t", 1.6, 8.0, 2.4, "Tab"), ("fn", 7.6, 4.2, 4.8, tabs)], 1.5, row=2)
    for s in "QWERTYUIOP":
        u = add(u, P, big(s), row=2)
    for a, b in ("{[", "}]"):
        u = add(u, P, two(a, b), row=2)
    add(u, P, [("fn", 4.0, 1.4, 3.6, broken_bar), ("t", 3.0, 11.0, 3.8, "\\")], 1.5, row=2)
    add(0, 2 * P, small("Caps\nLock", 2.4), CAPS / P, row=3)
    u = 1.75 * P
    for s in "ASDFGHJKL":
        u = add(u, 2 * P, [*big(s), BUMP] if s in "FJ" else big(s), row=3)
    for a, b in (":;", "\"'"):
        u = add(u, 2 * P, two(a, b), row=3)
    add(u, 2 * P, [("fn", 3.0, 5.0, 4.6, hook), ("t", 8.8, 8.0, 2.4, "Enter")], 2.25, row=3)
    u = add(0, 3 * P, [("fn", 2.0, 3.8, 4.4, thick_arrow), ("t", 7.4, 8.0, 2.5, "Shift")], 2.25, row=4)
    for s in "ZXCVBNM":
        u = add(u, 3 * P, big(s), row=4)
    for a, b in ("<,", ">.", "?/"):
        u = add(u, 3 * P, two(a, b), row=4)
    add(u, 3 * P, [("fn", 2.0, 3.8, 4.4, thick_arrow), ("t", 7.4, 8.0, 2.5, "Shift")], 2.75, row=4)
    u = add(0, 4 * P, small("Ctrl", 2.5, 2.6), 1.5, row=5)
    u = add(u, 4 * P, [("fn", 4.4, 4.0, 5.2, flag)], 1.25, row=5)
    u = add(u, 4 * P, small("Alt", 2.5, 2.6), 1.25, row=5)
    u = add(u, 4 * P, (), 5.5, row=5, dish=0)
    u = add(u, 4 * P, small("Alt", 2.5, 2.6), 1.25, row=5)
    u = add(u, 4 * P, [("fn", 4.4, 4.0, 5.2, flag)], 1.25, row=5)
    u = add(u, 4 * P, [("fn", 5.0, 4.2, 4.6, menu)], 1.25, row=5)
    add(u, 4 * P, small("Ctrl", 2.5, 2.6), 1.75, row=5)

    x = 290.6
    for i, s in enumerate(("Insert", "Home", "Page\nUp")):
        add(x + i * P, 0, small(s, 2.2, 1.9), row=1)
    for i, s in enumerate(("Delete", "End", "Page\nDown")):
        add(x + i * P, P, small(s, 2.2, 1.9), row=2)
    x = 354.8
    for i, s in enumerate(("Num\nLock", "/", "*", "-")):
        add(x + i * P, 0, small(s, 2.2, 2.0) if i == 0 else [("t", 5.2, 8.6, 3.6, s)], row=1)

    def num(i, v, a, b, row, w=1.0):
        low = [("a", 4.0, 8.0, 3.6, b)] if b in ("l", "r", "u", "d") else [("t", 3.2 if w == 1 else 1.8, 11.4, 2.2, b)] if b else []
        add(x + i * P, v, [("t", 1.9, 5.2, 4.0, a), *low, *([BUMP] if a == "5" else [])], w, row=row)

    for i, (a, b) in enumerate((("7", "Home"), ("8", "u"), ("9", "Pg Up"))):
        num(i, P, a, b, 2)
    for i, (a, b) in enumerate((("4", "l"), ("5", ""), ("6", "r"))):
        num(i, 2 * P, a, b, 3)
    for i, (a, b) in enumerate((("1", "End"), ("2", "d"), ("3", "Pg Dn"))):
        num(i, 3 * P, a, b, 4)
    num(0, 4 * P, "0", "Ins", 5, 2)
    num(2, 4 * P, ".", "Del", 5)
    out.append(kb.Key(x + 3 * P, P, P, 2 * P, [("t", 5.4, 17.6, 3.6, "+")], "key", 3, 0.8))
    out.append(kb.Key(x + 3 * P, 3 * P, P, 2 * P, [("t", 3.0, 17.4, 2.2, "Enter")], "key", 4, 0.8))

    return out


def layout():
    return keys()


def outline(grow=0.0):
    """Plan of the lower case, clockwise seen from below: rear corners tight, front corners wide, front edge a shallow bow."""
    w, r, f = 228 + grow, 40.5 + grow, -112.5 - grow
    pts = [(-w, r - 3), (-w + 3, r)] + [(w - 3, r), (w, r - 3)]
    side = [(w, r - 40), (w - 1.0, r - 80), (w - 2.4, f + 30)]
    corner = [(w - 2.4 - 24 * (1 - math.cos(math.radians(t))) - 1, f + 21 - 24 * math.sin(math.radians(t))) for t in (15, 32, 50, 68, 84)]
    front = [(x, f - 3 + 5.0 * (1 - (x / 195) ** 2)) for x in (185, 140, 90, 45)]
    right = side + corner + front
    return pts + right + [(0, f + 2)] + [(-x, y) for x, y in reversed(right)]


# the section of the body, softly rolled: how far in at the sides, how far in at the front, height (above the desk, or below the top)
ROLL = [(6.0, 7.0, 2.0, None), (1.6, 2.0, 4.6, None), (0.0, 0.0, 8.2, None), (0.4, 0.5, None, 5.4), (1.7, 2.4, None, 2.8), (3.8, 5.6, None, 1.0), (6.4, 10.0, None, 0.0)]


def shell(m):
    pts = outline()

    def lp(a, b, z, d):
        k = [(x * (1 - a / 228), (y + 36) * (1 - (b if y < -36 else a) / 77) - 36) for x, y in pts]
        return geo.xy(k, z if d is None else lambda _x, y: max(8.6, ztop(y) - d))

    return geo.loft("kcase", [lp(*r) for r in ROLL], m["cream"])


def seat(ob, lift=0.0):
    """From the flat key plane (u, v already in x, -y) onto the sloping top."""
    geo.move(ob, (-MID, 0, 0))
    return kb.tilt_onto(ob, SLOPE, 0, Z0 - SINK + lift)


STRIP = [(36, 60.5), (50, 63.4), (75, 66.0), (110, 68.4), (150, 70.4), (190, 71.7), (219, 72.0), (250, 71.7), (290, 70.4), (330, 67.6), (365, 63.8), (413, 56.8)]


def rear_edge(u):
    for (a, p), (b, q) in zip(STRIP, STRIP[1:], strict=False):
        if u <= b:
            return p + (q - p) * max(0.0, (u - a) / (b - a))
    return STRIP[-1][1]


def foot(u):
    return 43.6 + 2.6 * (1 - ((u - 216) / 180) ** 2)


def section(u):
    """Cross-section of the media strip at u: (y, z) from the low step at its front over the crown to the rear."""
    r, f = rear_edge(u), foot(u)
    base, crown = ztop(f), 33.4
    d = r - f
    return [(f - 0.6, base - 3), (f, base + 0.2), (f + 0.9, base + 1.2), (f + d * 0.36, base + 2.9), (f + d * 0.66, crown - 0.5), (f + d * 0.82, crown - 0.3), (r - 2.6, crown - 2.4),
            (r - 0.7, crown - 6), (r, crown - 11), (r - 0.6, 12), (r - 5, 6), (f - 0.6, 6)]  # fmt: skip


def on_strip(u, t):
    """Point on the strip's upper face, t 0 at its foot and 1 behind the crown."""
    s = section(u)[1:8]
    way = [math.dist(a, b) for a, b in zip(s, s[1:], strict=False)]
    q, i = t * sum(way), 0
    while i < 5 and q > way[i]:
        q, i = q - way[i], i + 1
    a, b, q, i = s[i], s[i + 1], q / way[i], 0
    return geo.Vector((u - MID, a[0] + (b[0] - a[0]) * (q - i), a[1] + (b[1] - a[1]) * (q - i)))


def strip_z(u, y):
    s = section(u)[1:7]
    for (a, p), (b, q) in zip(s, s[1:], strict=False):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a), math.atan2(q - p, b - a)
    return s[-1][1], 0


def strip(m, arts):
    us = [36, 36.6, 38.4, 50, 75, 110, 150, 190, 219, 250, 290, 330, 365, 396, 408, 411, 412.6, 413]
    ends = {0: 0.9, 1: 0.95, 2: 0.99, 14: 0.985, 15: 0.94, 16: 0.86, 17: 0.78}  # both ends simply round over
    loops = []
    for i, u in enumerate(us):
        s = section(u)
        if i in ends:
            k = ends[i]
            y0 = (s[0][0] + s[8][0]) / 2
            s = [(y0 + (y - y0) * (0.5 + 0.5 * k), 8 + (z - 8) * k if z > 8 else z) for y, z in s]
        loops.append([geo.Vector((u - MID, y, z)) for y, z in s])
    out = [geo.loft("kstrip", loops, m["cream"])]
    rect = arts["violet"][0]

    # the panel lies flush in the strip, from its foot over its crown; its ends lean outwards to the rear
    def at(a, b):
        t = b + 0.5
        return on_strip(218.6 + a * (141 + 8 * t), t) + geo.Vector((0, 0.15 * t, 0.26))

    out.append(geo.wrap_decal("violet", at, m["decal"], rect, 14, 10))
    return out


def lobe(m, u, v, pts, h=2.5, k=0.8, mat="latch", rim=True):
    """Media button with the outline `pts` (mm round u, v), standing square on the strip in a shallow dish."""
    x, y = U(u, v)
    z, a = strip_z(u, y)
    n, up = geo.Vector((0, -math.sin(a), math.cos(a))), geo.Vector((0, math.cos(a), math.sin(a)))
    c = geo.Vector((x, y, z))
    mx, my = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
    size = max(math.hypot(p[0] - mx, p[1] - my) for p in pts)

    def ring(d, lift):
        q = 1 + d / size
        return [c + geo.Vector((mx + (px - mx) * q, 0, 0)) + up * (my + (py - my) * q) + n * lift for px, py in pts]

    out = [geo.loft("kbut", [ring(0, -1), ring(0, h - k), ring(-k, h)], m[mat], False, True)]
    if rim:
        out.append(geo.loft("krim", [ring(0.9, 0.12), ring(0.1, 0.26)], m["recess"], False, False))
    return out, (c, n, up)


def mark(m, arts, at, name, s, dx=0.0, dy=0.0, lift=2.6):
    c, n, up = at
    rect, asp = arts["k_" + name]
    return geo.decal("d_kicon", s * asp, s, c + geo.Vector((dx, 0, 0)) + up * dy + n * lift, (1, 0, 0), up, m["decal"], rect)


def disc(r, n=16, x=0.0, y=0.0, a0=0.0, a1=360.0):
    full = a1 - a0 >= 360
    return [(x + r * math.cos(t), y + r * math.sin(t)) for t in [math.radians(a0 + (a1 - a0) * i / (n if full else n - 1)) for i in range(n)]]


def media(m, arts):
    out = []

    def on(u, q):
        """v of a point `q` of the way from the strip's rear edge to its foot."""
        return -rear_edge(u) + (q + 0.1) * (rear_edge(u) - foot(u))

    def key(u, q, r, name=None, s=4.6, **kw):
        obs, at = lobe(m, u, on(u, q), disc(r, 15), **kw)
        out.extend(obs)
        if name:
            out.append(mark(m, arts, at, name, s, lift=kw.get("h", 2.5) + 0.1))

    key(52, 0.52, 5.4, "play", 3.6)
    # back and on: two drops that meet at a narrow waist
    waist = [*disc(5.6, 11, -7.4, 0, 38, 322), (-1.6, -2.2), (1.6, -2.2), *disc(5.6, 11, 7.4, 0, -142, 142), (1.6, 2.2), (-1.6, 2.2)]
    obs, at = lobe(m, 79.6, on(79.6, 0.46), waist)
    out += obs
    out += [mark(m, arts, at, "rew", 3.4, -7.4), mark(m, arts, at, "fwd", 3.4, 7.4)]
    c, n, up = at
    out.append(geo.loft("kslit", [[c + geo.Vector((dx, 0, 0)) + up * dy + n * z for dx, dy in ((-0.3, -2.9), (0.3, -2.9), (0.3, 2.9), (-0.3, 2.9))] for z in (1.6, 2.54)], m["dark"], False, True))
    key(108, 0.40, 5.4, "stop", 2.8)
    key(128, 0.36, 5.4, "eject", 3.4)
    for u in (156, 176, 195.6, 239, 259, 278.6):
        key(u, 0.40, 5.3, h=2.6, k=1.1)
    key(218, 0.42, 7.9, "i", 9.0, h=3.0, k=1.2)
    key(305, 0.42, 5.3, "?", 5.2)
    key(324, 0.43, 5.3, "person", 5.2)
    # volume: two drops leaning together, mute a crescent below them
    v = on(352.5, 0.42)
    for s, name in ((-1, "minus"), (1, "plus")):
        drop = [*disc(5.4, 12, -6.3, 1.0, 38, 296), (-0.5, -3.6), (-0.5, 0.6)] if s < 0 else [(0.5, 0.6), (0.5, -3.6), *disc(5.4, 12, 6.3, 1.0, -116, 142)]
        obs, at = lobe(m, 352.5, v, drop, rim=False)
        out += obs
        out.append(mark(m, arts, at, name, 3.6, s * 6.0, 1.2))
    crescent = [(-7.6, -5.2), (-5.6, -6.9), (-3, -8.2), (0, -8.7), (3, -8.2), (5.6, -6.9), (7.6, -5.2), (5, -5.0), (2.4, -4.6), (0, -4.2), (-2.4, -4.6), (-5, -5.0)]
    obs, at = lobe(m, 352.5, v, crescent, k=0.6, rim=False)
    out += obs
    out.append(mark(m, arts, at, "mute", 2.8, 0, -6.4))
    key(380, 0.52, 6.0, "moon", 5.4)
    x, y = U(305, on(305, 0.42) + 8.4)
    z, a = strip_z(305, y)
    rect, asp = arts["help"]
    out.append(geo.decal("d_help", 8.0, 8.0 / asp, (x, y, z + 0.14), (1, 0, 0), (0, math.cos(a), math.sin(a)), m["decal"], rect))
    return out


def flat(name, m, arts, art_name, w, u, v, lift=0.12):
    rect, asp = arts[art_name]
    x, y = U(u, v)
    a = math.radians(SLOPE)
    up = (0, math.cos(a), math.sin(a))
    return geo.decal(name, w, w / asp, (x, y, ztop(y) + lift), (1, 0, 0), up, m["decal"], rect)


def slab(name, pts, h, mat, r=0.4):
    """Flat shape (u, v) lying on the sloping top, h proud."""
    p = [U(u, v) for u, v in pts]
    return geo.loft(name, [geo.xy(p, lambda _x, y: ztop(y) - 1.5), geo.xy(p, lambda _x, y: ztop(y) + h)], mat)


def lamps(m, arts):
    out = [slab("kled", [(p[0], -p[1]) for p in geo.rrect(69, 26.6, 3.4, 4, 390.5, 15.0)], 0.3, m["field"])]
    names = {"mail": "mail", "moon": "standby", "1": "num", "A": "caps", "down": "scroll"}
    for u, n in zip((366.4, 379.2, 391.8, 404.4, 417), names, strict=True):
        x, y = U(u, -10.6)
        out.append(geo.cylinder("kdiode", 1.1, ztop(y) - 1, ztop(y) + 0.4, "z", m["black"], (x, y), 10))
        live.tag("lamp_" + names[n], out[-1])
        rect, asp = arts["k_" + n]
        a = math.radians(SLOPE)
        x, y = U(u, -17.8)
        out.append(geo.decal("d_led", 3.4 * asp, 3.4, (x, y, ztop(y) + 0.42), (1, 0, 0), (0, math.cos(a), math.sin(a)), m["decal"], rect))
    return out


def arrow_bay(m):
    """The grey insert round the cursor keys, one sheet: half a circle at the rear, straight sides, rolled over the front."""
    cols = [math.pi * (1 - i / 14) for i in range(15)]
    rows = []
    for t in cols:
        u, v = 323.4 + 33.6 * math.cos(t), 85.5 - 34 * math.sin(t)
        x, y0 = U(u, v)
        f = -115.5 + 5.0 * (1 - (x / 195) ** 2)
        ys = [(y0 + 0.2, 1.2), (y0, -0.22), (y0 * 0.5 - 50, -0.22)]
        line = [geo.Vector((x, y, ztop(y) - d)) for y, d in ys]
        for _a, b, z, d in reversed(ROLL[1:]):
            y = (f + 36) * (1 - b / 77) - 36
            line.append(geo.Vector((x, y - 0.22 * (d is None or d > 2), z if d is None else max(8.6, ztop(y) - d) + 0.22 * (d < 6))))
        rows.append(line)
    for k, dx in ((0, -0.2), (-1, 0.2)):  # its edges reach down into the body
        rows.insert(0 if k == 0 else len(rows), [p + geo.Vector((dx, 0, -1.2)) for p in rows[k]])
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    return geo._link("kbay", bm, m["field"])


ARROWS = [(321, 66.4, 90), (299.2, 82.4, 180), (321, 87.4, -90), (342.8, 82.4, 0)]


def arrows(m, arts):
    """Four D-shaped caps, their round ends outwards."""
    out = []
    rect, _asp = arts["k_tri"]
    for u, v, turn in ARROWS:
        cu, su = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        x, y = U(u, v)

        def lp(grow, z, along=0.0, cu=cu, su=su, x=x, y=y):
            r = 9.2 + grow
            p = [(-10.0 - grow + 2, -r), *[(1.4 + r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(-90, 91, 18)], (-10.0 - grow + 2, r), (-10.0 - grow, r - 2), (-10.0 - grow, 2 - r)]
            q = [(x + a * cu - b * su, y + a * su + b * cu + along) for a, b in p]
            return geo.xy(q, lambda _x, yy: ztop(yy) + z)

        out.append(geo.loft("kgap", [lp(0.45, 0.34), lp(-0.2, 0.36)], m["dark"], False, False))
        out.append(geo.loft("karrow", [lp(0, 0.2), lp(-0.4, 3.5), lp(-1.5, 7.2, 0.4), lp(-2.2, 7.9, 0.5), lp(-3.2, 8.0, 0.5), lp(-6.0, 7.7, 0.5)], m["cap"], False, True))
        a = math.radians(SLOPE)
        ax, ay = x + 4.6 * cu, y + 4.6 * su + 0.5
        way, side = geo.Vector((cu, su * math.cos(a), su * math.sin(a))), geo.Vector((su, -cu * math.cos(a), -cu * math.sin(a)))
        out.append(geo.decal("d_tri", 4.4, 4.4, (ax, ay, ztop(ay) + 7.98), side, way, m["decal"], rect))
    return out


def plain_tops(ob):
    """One face for the middle of every cap: the dish is in its normals anyway."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    for f in [f for f in bm.faces if len(f.verts) == 8]:
        geo.bmesh.ops.dissolve_faces(bm, faces=[f, *{g for e in f.edges for g in e.link_faces if g is not f}])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def keyboard(m, arts):
    caps = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    ob = shell(m)
    main = [k for k in caps if k.y > -5 and k.x < 287]
    blocks = [main, [k for k in caps if k.y > -5 and 287 < k.x < 352], [k for k in caps if k.y > -5 and k.x > 352]]
    blocks += [[k for k in caps if k.y < -5 and a <= k.x < b] for a, b in ((-1, 30), (30, 118), (118, 204), (204, 288), (288, 350))]
    for b in blocks:
        geo.cut(ob, [seat(kb.well(b, -2.0, 30, 0.35, 1.2))], m["recess"])
    out = [ob, *strip(m, arts), *media(m, arts), *lamps(m, arts), arrow_bay(m), *arrows(m, arts)]
    mats = {"key": m["key"]}
    sculpt = {0: (0.4, 4), 1: (0.6, 4), 2: (0.2, 2), 3: (0, 0), 4: (0, -2), 5: (0.2, -4), 6: (0.6, -2)}
    out.append(seat(plain_tops(kb.caps("caps", caps, mats, white, TOP, 14.0, 0.8, sculpt, 1.5, True, 1, False, True))))
    # the low step at the right of Caps Lock
    x0, x1 = CAPS - 3.4, 1.75 * P
    step = geo.hull("kstep", [(x0, -3 * P + 0.5, 0), (x1 - 0.5, -3 * P + 0.5, 0), (x1 - 0.5, -2 * P - 0.5, 0), (x0, -2 * P - 0.5, 0)],
                    [(x0, -3 * P + 3.0, 9.6), (x1 - 2.4, -3 * P + 3.0, 9.6), (x1 - 2.4, -2 * P - 2.2, 9.6), (x0, -2 * P - 2.2, 9.6)], m["cap"], 0.7, 2)  # fmt: skip
    out.append(seat(step))
    out += [flat("d_kmark", m, arts, "kmark", 37.6, 221.6, -29.6), flat("d_warn", m, arts, "warning", 60, 319.4, 44.8)]
    for s in (-1, 1):
        out.append(geo.box("kfoot", (24, 10, 2.4), (s * 190, -96, 0), m["rubber"], 0))
        out.append(geo.box("kfoot", (24, 10, 6.4), (s * 190, 26, 0), m["rubber"], 0))
    x, y, z = CORD
    out.append(geo.cylinder("krelief", 4.2, y - 6, y + 8, "y", m["cord"], (x, z), 10))
    return out


def far(mat):
    a = geo.prism("f", [(-112, 4), (-113, 14), (-106, ztop(-106)), (38, ztop(38)), (40.5, 26), (40.5, 4)], "x", -228, 228, mat)
    b = geo.prism("f", section(219)[::2], "x", 36 - MID, 412 - MID, mat)
    t = [seat(geo.hull("f", [(x0, y0, 4), (x1, y0, 4), (x1, y1, 4), (x0, y1, 4)], [(x0 + 3, y0 + 3, 14), (x1 - 3, y0 + 3, 14), (x1 - 3, y1 - 2, 14), (x0 + 3, y1 - 2, 14)], mat))
         for x0, x1, y0, y1 in ((0, 286, -95, 0), (290, 348, -38, 0), (354, 431, -95, 0), (0, 348, 7, 21.6))]  # fmt: skip
    return [a, b, *t]
