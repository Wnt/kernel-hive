"""ThinkPad X200 keyboard unit: 89 US keys, the button panel behind them, TrackPoint and its three buttons.

One layout table serves the drawing board and the geometry. K coordinates: millimetres from the left end of the
key field, y towards the user from the rear edge of the number row; 19.05 mm pitch. The whole unit is printed as
one picture seen from above, so every legend falls where the straightened photos have it.
"""

import math

import geo

from machines import x200_marks as mk

U = 19.05
SHEET = (-1.5, -32.5, 287.5, 120.5)  # x0, y0, x1, y1 of the picture
PX = 12
KEY, BLUEKEY, PANEL = (33, 34, 37), (47, 59, 84), (30, 31, 33)
WHITE, BLUE = (226, 227, 224), (92, 138, 214)
STICK = (128.9, 55.6)


def XY(x, y):
    """K coordinates to the machine frame (X from its middle, Y from the middle of the 210 mm depth)."""
    return x - 142.9, 61.0 - y


def _icons():
    def arrow(way, big=1.0):
        def f(s, x, y, c):
            q = big
            a = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
            n = (-a[1], a[0])

            def p(t, w):
                return (x + (a[0] * t + n[0] * w) * q, y + (a[1] * t + n[1] * w) * q)

            s.line([p(-1.6, 0), p(0.8, 0)], 0.55 * q, c)
            s.line([p(0.1, -1.2), p(1.5, 0), p(0.1, 1.2)], 0.5 * q, c)
            s.poly([p(1.9, 0), p(0.4, -0.9), p(0.4, 0.9)], c)

        return f

    def shift(s, x, y, c):
        o = [(0, -2.0), (2.1, 0.2), (1.0, 0.2), (1.0, 2.0), (-1.0, 2.0), (-1.0, 0.2), (-2.1, 0.2), (0, -2.0)]
        s.line([(x + a, y + b) for a, b in o], 0.5, c)

    def tab(s, x, y, c):
        for f, dy in ((-1, -3.4), (1, 3.4)):
            s.line([(x - 3, y + dy), (x + 3, y + dy)], 0.5, c)
            s.poly([(x + f * 2.9, y + dy), (x + f * 1.2, y + dy - 1.2), (x + f * 1.2, y + dy + 1.2)], c)
            s.line([(x + f * 3.15, y + dy - 1.3), (x + f * 3.15, y + dy + 1.3)], 0.42, c)

    def enter(s, x, y, c):
        s.line([(x + 2.6, y - 1.6), (x + 2.6, y + 0.6), (x - 1.6, y + 0.6)], 0.7, c)
        s.poly([(x - 2.9, y + 0.6), (x - 1.1, y - 0.8), (x - 1.1, y + 2.0)], c)

    def back(s, x, y, c):
        s.line([(x - 1.4, y), (x + 1.8, y)], 0.75, c)
        s.poly([(x - 2.0, y), (x - 0.2, y - 1.5), (x - 0.2, y + 1.5)], c)

    def windows(s, x, y, c):
        """The waving flag: every level line is one S over both panes, the sides lean to the right."""
        w, h, gap = 4.7, 3.1, 0.13

        def at(u, v):
            return x + (u - 0.5) * w - (v - 0.5) * 1.1, y + (v - 0.5) * h - 0.42 * math.sin(2 * math.pi * u)

        for a0, a1 in ((0, 0.5 - gap / w), (0.5 + gap / w, 1)):
            for b0, b1 in ((0, 0.5 - gap / h), (0.5 + gap / h, 1)):
                t = [a0 + (a1 - a0) * i / 10 for i in range(11)]
                s.poly([at(u, b0) for u in t] + [at(u, b1) for u in reversed(t)], c)

    def menu(s, x, y, c):
        s.rect(x - 1.9, y - 2.4, x + 1.9, y + 2.4, c)
        for i in range(4):
            s.line([(x - 1.2, y - 1.5 + i * 0.9), (x + 1.2, y - 1.5 + i * 0.9)], 0.35, KEY)
        s.poly([(x + 0.3, y + 0.4), (x + 2.6, y + 2.3), (x + 1.4, y + 2.4), (x + 0.6, y + 3.0)], c)

    def page(f):
        def g(s, x, y, c):
            s.line(
                [
                    (x - 1.9, y + 1.4),
                    (x - 1.9, y - 1.4),
                    (x + 0.8, y - 1.4),
                    (x + 1.9, y - 0.3),
                    (x + 1.9, y + 1.4),
                    (x - 1.9, y + 1.4),
                ],
                0.36,
                c,
            )
            s.line([(x + 0.8, y - 1.4), (x + 0.8, y - 0.3), (x + 1.9, y - 0.3)], 0.3, c)
            s.poly([(x + f * 3.6, y), (x + f * 2.5, y - 1.0), (x + f * 2.5, y + 1.0)], c)

        return g

    def stop(s, x, y, c):
        s.rect(x - 1.2, y - 1.2, x + 1.2, y + 1.2, c)

    def play(s, x, y, c):
        s.poly([(x - 2.7, y - 1.2), (x - 2.7, y + 1.2), (x - 0.2, y)], c)
        s.rect(x + 0.4, y - 1.2, x + 1.2, y + 1.2, c)
        s.rect(x + 1.9, y - 1.2, x + 2.7, y + 1.2, c)

    def skip(f):
        def g(s, x, y, c):
            s.poly([(x - f * 1.5, y - 1.2), (x - f * 1.5, y + 1.2), (x + f * 1.0, y)], c)
            s.rect(x + f * 1.4 - 0.35, y - 1.2, x + f * 1.4 + 0.35, y + 1.2, c)

        return g

    def zoom(s, x, y, c):
        s.rect(x - 2.1, y - 1.7, x + 2.1, y + 1.7, t=0.35, line=c)
        s.oval(x, y - 0.1, 1.2, t=0.3, line=c)
        s.line([(x + 0.75, y + 0.75), (x + 1.7, y + 2.3)], 0.45, c)
        s.line([(x - 0.65, y - 0.1), (x + 0.65, y - 0.1)], 0.3, c)
        s.line([(x, y - 0.75), (x, y + 0.55)], 0.3, c)

    def lamp(s, x, y, c):
        s.rect(x - 0.7, y - 1.5, x + 0.7, y - 0.9, c)
        for a in (-1.5, -0.5, 0.5, 1.5):
            s.line([(x + a * 0.5, y - 0.6), (x + a * 1.1, y + 1.4)], 0.32, c)

    def sun(way):
        def g(s, x, y, c):
            s.oval(x, y, 0.75, t=0.3, line=c)
            for i in range(8):
                a = i * math.pi / 4
                s.line(
                    [
                        (x + 1.15 * math.cos(a), y + 1.15 * math.sin(a)),
                        (x + 1.65 * math.cos(a), y + 1.65 * math.sin(a)),
                    ],
                    0.28,
                    c,
                )
            f = -1 if way == "u" else 1
            s.poly([(x + 3.3, y + f * 1.3), (x + 2.6, y - f * 1.1), (x + 4.0, y - f * 1.1)], c)

        return g

    def lock(s, x, y, c):
        mk.lock(s, x, y, 3.2, c)
        s.rect(x - 0.7, y + 0.2, x + 0.7, y + 0.8, KEY)

    def sleep(s, x, y, c):
        mk.moon(s, x, y, 2.9, c)

    def batt(s, x, y, c):
        mk.battery(s, x, y, 3.0, c)

    def radio(s, x, y, c):
        mk.waves(s, x, y, 5.6, c)

    def show(s, x, y, c):
        s.rect(x - 3.6, y - 1.35, x - 0.8, y + 1.35, t=0.35, line=c, r=0.5)
        s.line([(x, y - 1.6), (x, y + 1.6)], 0.32, c)
        mk.laptop(s, x + 2.4, y, 3.6, c)

    def pad(s, x, y, c):
        s.rect(x - 3.9, y - 1.4, x - 2.6, y - 0.2, t=0.3, line=c)
        s.rect(x - 2.0, y - 1.4, x - 0.7, y - 0.2, t=0.3, line=c)
        s.rect(x - 2.9, y + 0.2, x - 1.6, y + 1.5, t=0.3, line=c)
        s.line([(x, y - 1.6), (x, y + 1.6)], 0.32, c)
        s.rect(x + 0.8, y - 1.4, x + 3.8, y + 1.4, t=0.35, line=c, r=0.3)
        s.line([(x + 0.8, y + 0.5), (x + 3.8, y + 0.5)], 0.3, c)

    def eject(s, x, y, c):
        mk.laptop(s, x - 1.9, y, 3.8, c)
        s.poly([(x + 2.4, y - 1.3), (x + 0.9, y + 0.4), (x + 3.9, y + 0.4)], c)
        s.rect(x + 0.9, y + 0.8, x + 3.9, y + 1.35, c)

    def store(s, x, y, c):
        s.rect(x - 4.0, y - 1.6, x - 0.4, y + 1.2, t=0.4, line=c)
        for i in range(3):
            s.line([(x - 3.5 + i * 0.8, y + 0.5), (x - 2.8 + i * 0.8, y - 0.9)], 0.32, c)
        s.poly([(x + 0.9, y + 0.6), (x - 0.7, y - 0.6), (x - 0.7, y + 1.8)], c)
        s.rect(x + 1.2, y - 1.6, x + 4.0, y + 1.6, t=0.4, line=c, r=0.7)
        s.line([(x + 1.2, y - 0.5), (x + 4.0, y - 0.5)], 0.35, c)

    def nlock(s, x, y, c):
        mk.padlock(s, x, y, 2.9, c, "1")

    def clock(s, x, y, c):
        mk.padlock(s, x, y, 3.4, c, "A")

    return {k: v for k, v in locals().items() if callable(v) and k not in ("arrow", "page", "skip", "sun")} | {
        "left": arrow("l", 1.25), "right": arrow("r", 1.25), "up": arrow("u", 1.25), "down": arrow("d", 1.25), "prev": page(-1), "next": page(1),
        "first": skip(-1), "last": skip(1), "bright": sun("u"), "dim": sun("d")}  # fmt: skip


ICON = _icons()


def layout():
    """Rows of dicts: x0, x1, y0, y1, kind, marks. A mark is (dx, dy, cap height or None, text or icon, colour)."""
    out = []

    def key(x0, x1, y0, y1, kind="n", *marks):
        out.append({"box": (x0, x1, y0, y1), "kind": kind, "marks": marks})

    def row(y, x, keys):
        for w, *marks in keys:
            key(x * U, (x + w) * U, y, y + U, "n", *marks)
            x += w

    def two(a, b, extra=None):
        """Legends one above the other; the signs are cut larger than the figures."""
        size = {"{": 3.5, "}": 3.5, "[": 3.3, "]": 3.3, "<": 4.6, ">": 4.6, ",": 4.8, ".": 4.8, "+": 4.4}
        m = [(3.0, 6.0, size.get(a, 3.6), a, WHITE), (3.0, 12.7, size.get(b, 4.1), b, WHITE)]
        return (1, *m, *([(8.6, 12.3, 2.7, extra, WHITE)] if extra else []))

    def let(c, extra=None):
        return (1, (3.0, 7.3, 4.4, c, WHITE), *([(9.1, 12.0, 2.6, extra, WHITE)] if extra else []))

    def word(w, s, dx=2.6, *more):
        return (w, (dx, 8.8, 2.35 if s == "Backspace" else 2.6, s, WHITE), *more)

    n = [two("~", "`"), *(two(a, b) for a, b in zip("!@#$%^", "123456")), two("&", "7", "7"), two("*", "8", "8"), two("(", "9", "9"),
         two(")", "0", "/"), two("_", "-"), two("+", "="), word(2, "Backspace", 9.2, (6.0, 7.7, None, "back", WHITE))]  # fmt: skip
    row(0, 0, n)
    row(U, 0, [word(1.5, "Tab", 2.6, (14.0, 7.6, None, "tab", WHITE)), *(let(c) for c in "QWERTY"), let("U", "4"), let("I", "5"), let("O", "6"), let("P", "*"),
               two("{", "["), two("}", "]"), (1.5, (3.2, 6.0, 3.3, "¦", WHITE), (3.2, 12.3, 3.3, "\\", WHITE))])  # fmt: skip
    row(2 * U, 0, [word(1.75, "CapsLk", 2.6, (17.6, 7.6, None, "clock", WHITE)), *(let(c) for c in "ASDFGH"), let("J", "1"), let("K", "2"), let("L", "3"),
                   (1, (3.8, 6.2, 4.6, ":", WHITE), (3.8, 12.4, 4.6, ";", WHITE), (8.6, 12.0, 3.0, "-", WHITE)),
                   (1, (3.4, 6.8, 4.2, "\"", WHITE), (3.6, 13.0, 4.2, "'", WHITE))])  # fmt: skip
    key(12.75 * U, 15 * U, 2 * U, 3 * U, "enter", (6.8, 7.4, None, "enter", WHITE), (11.0, 8.7, 2.6, "Enter", WHITE))
    row(3 * U, 0, [word(2.25, "Shift", 7.6, (4.4, 7.6, None, "shift", WHITE)), *(let(c) for c in "ZXCVBN"), let("M", "0"), two("<", ",", ), two(">", ".", "."),
                   two("?", "/", "+"), (2.75, (7.0, 7.6, None, "shift", WHITE), (10.4, 8.8, 2.6, "Shift", WHITE))])  # fmt: skip
    y0, y1 = 4 * U, 5 * U
    for x0, x1, *m in ((0, 18.5, (2.6, 8.4, 2.6, "Fn", BLUE)), (18.5, 41, (2.6, 8.4, 2.6, "Ctrl", WHITE)), (41, 57, (7.7, 7.6, None, "windows", WHITE)),
                       (57, 76, (2.6, 8.4, 2.6, "Alt", WHITE)), (76, 175.5, (5.0, 8.0, None, "zoom", BLUE)), (175.5, 194.5, (3.0, 8.4, 2.6, "Alt", WHITE)),
                       (194.5, 213, (5.0, 7.2, None, "menu", WHITE)), (213, 231, (3.0, 8.4, 2.6, "Ctrl", WHITE))):  # fmt: skip
        key(x0, x1, y0, y1, "n", *m)
    for i, (a, b) in enumerate((([("prev", 6.6, WHITE)], [("left", 5.2, WHITE), ("first", 11.6, BLUE)]), ([("up", 5.4, WHITE), ("stop", 11.8, BLUE)], [("down", 5.4, WHITE), ("play", 11.6, BLUE)]),
                                ([("next", 5.8, WHITE)], [("right", 4.8, WHITE), ("last", 11.4, BLUE)]))):  # fmt: skip
        x0, x1 = 232 + 17.92 * i, 232 + 17.92 * (i + 1)
        key(x0, x1, 74.6, 86.3, "f", *((dx, 4.6, None, n, c) for n, dx, c in a))
        key(x0, x1, 86.3, 98.2, "f", *((dx, 4.6, None, n, c) for n, dx, c in b))
    f = [(0, 17.9, ()), (17.9, 35.8, ("lock", 4.0)), (35.8, 53.6, ("batt", 4.8)), (53.6, 71.5, ("sleep", 4.2)), (79, 97, ("radio", 5.6)), (97, 115, ()),
         (115, 133, ("show", 6.6)), (133, 151, ("pad", 6.8)), (160, 178, ("eject", 6.4)), (178, 196, ()), (196, 214, ()), (214, 231.5, ("store", 6.4))]  # fmt: skip
    for i, (x0, x1, ic) in enumerate(f):
        key(
            x0,
            x1,
            -14.3,
            -0.9,
            "f",
            (2.4, 4.6, 2.6, f"F{i + 1}", WHITE),
            *([(ic[1], 7.4, None, ic[0], BLUE)] if ic else []),
        )
    key(0, 17.9, -29.0, -14.6, "f", (2.4, 5.2, 2.6, "Esc", WHITE))
    for i, (a, b, *ic) in enumerate((("PrtSc", "SysRq"), ("ScrLk", "NmLk", "nlock"), ("Pause", "Break"))):
        key(
            178 + 18 * i,
            196 + 18 * i - (i == 2) * 0.5,
            -26.6,
            -14.6,
            "f",
            (2.0, 4.0, 2.4, a, WHITE),
            (2.0, 7.6, 2.2, b, BLUE),
            *([(12.4, 6.4, None, ic[0], BLUE)] if ic else []),
        )
    for i, (a, ia, b, ib) in enumerate(
        (("Insert", None, "Delete", None), ("Home", "bright", "End", "dim"), ("PgUp", "lamp", "PgDn", None))
    ):
        x0, x1 = 237.9 + 16 * i, 253.9 + 16 * i
        for s, ic, q0, q1 in ((a, ia, -26.6, -14.6), (b, ib, -14.3, -0.9)):
            key(x0, x1, q0, q1, "f", (1.8, 4.1, 2.4, s, WHITE), *([(4.4, 7.0, None, ic, BLUE)] if ic else []))
    return out


def picture():
    """The unit from above, 12 px per mm."""
    x0, y0, x1, y1 = SHEET
    s = mk.Sheet(x1 - x0, y1 - y0, PX, PANEL)
    for k in layout():
        a, b, c, d = k["box"]
        if k["kind"] == "enter":
            s.rect(a - x0, c - y0, b - x0, d - y0, BLUEKEY)
        else:
            s.rect(a - x0, c - y0, b - x0, d - y0, KEY)
        for dx, dy, size, what, ink in k["marks"]:
            x, y = a + dx - x0, c + dy - y0
            if size is None:
                ICON[what](s, x, y, ink)
            elif what == "-":
                s.rect(x, y - 1.9, x + (3.1 if size > 4 else 2.4), y - 1.2, ink)
            elif what in "/+." and dx > 8:  # the small signs of the number pad
                s.text(x, y, 3.4 / 0.72, what, "Nimbus Sans:bold", ink)
            elif what == "*":
                s.text(x, y + 0.9, size / 0.72 * 1.35, what, "Nimbus Sans:bold", ink)
            elif what == "_":
                s.rect(x, y - 0.6, x + 5.2, y + 0.2, ink)
            else:
                heavy = what in "+<>;:,./?"
                s.text(x, y, size / 0.72, what, "Nimbus Sans:bold" if heavy else "Nimbus Sans", ink)
                q = 0.1 if len(what) > 1 or what in "@&%" else 0.2
                if not heavy:  # the legends are bolder than the regular weight, thinner than the bold one
                    for ex, ey in ((q, 0), (0, -q / 2), (q, -q / 2)):
                        s.text(x + ex, y + ey, size / 0.72, what, "Nimbus Sans", ink)
    for x in (100.0, 157.2):  # the raised bars on F and J, drawn: light edge above, shade below
        y = 2 * U + 12.4 - y0
        s.rect(x - 2.2 - x0, y - 0.35, x + 2.2 - x0, y + 0.05, (74, 75, 79))
        s.rect(x - 2.2 - x0, y + 0.05, x + 2.2 - x0, y + 0.3, (16, 16, 18))
    # button panel behind the function keys
    for x, way in ((28.5, "mute"), (41.2, "down"), (53.6, "up")):
        mk.speaker(s, x - x0, -28.8 - y0, 2.5, WHITE, way)
    s.rect(65.3 - x0, -25.7 - y0, 83.7 - x0, -21.3 - y0, (50, 84, 152))
    s.text(74.5 - x0, -26.9 - y0, 3.9, "ThinkVantage", "Nimbus Sans Narrow:bold", WHITE, "ms", wide=0.74)
    s.oval(160.5 - x0, -24 - y0, 1.0, ink=(250, 252, 250))
    mk.onoff(s, 168.2 - x0, -28.6 - y0, 2.4, WHITE)
    # TrackPoint: soft rim cap with its raised dots
    cx, cy = STICK[0] - x0, STICK[1] - y0
    s.oval(cx, cy, 5.2, ink=(196, 34, 40))
    for i in range(-5, 6):
        for j in range(-5, 6):
            px, py = (i + (j % 2) / 2) * 0.72, j * 0.62
            if math.hypot(px, py) < 3.5:
                s.oval(cx + px, cy + py, 0.2, ink=(150, 20, 26))
    for a, b in ((98.6, 118.4), (134.8, 154.8)):  # red strips of the two outer buttons
        s.rect(a - x0, 115.2 - y0, b - x0, 116.4 - y0, (206, 44, 44))
    for i in range(7):
        s.oval(126.75 + (i - 3) * 2.75 - x0, 101.6 - y0, 0.62, ink=(168, 200, 214))
    return s.done()


# --- geometry ---------------------------------------------------------------------------------------


def print_uv(ob, rect):
    """Lay the picture over an object from above."""
    import pipeline as pl

    u0, v0, u1, v1 = rect
    x0, y0, x1, y1 = SHEET
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        co = ob.data.vertices[lp.vertex_index].co
        kx, ky = co.x + 142.9, 61.0 - co.y
        lay[lp.index].uv = (u0 + (u1 - u0) * (kx - x0) / (x1 - x0), v1 - (v1 - v0) * (ky - y0) / (y1 - y0))
    return ob


def open_below(ob):
    """Drop what looks down: the unit is unwrapped from above, where a hidden bottom would lie under its own top."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.05], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def cap(k, mat, solid=False):
    """One sculptured cap: straight foot, sides leaning in, long front apron, lightly dished top."""
    x0, x1, y0, y1 = k["box"]
    fk = k["kind"] == "f"
    side, back, front = (1.7, 0.9, 3.3) if fk else (1.95, 0.95, 4.9)
    top = 0.1 if fk else 0.35

    near, far = (2.4, 1.2) if fk else (3.6, 1.4)  # the two corners towards the user are much rounder

    def ring(l, b, r, f, z, rad):
        w, h = (x1 - x0) - l - r, (y1 - y0) - b - f
        X, Y = XY(x0 + l + w / 2, y0 + b + h / 2)
        return geo.xy(geo.rrect(w, h, rad, 2, X, Y), z)

    g = 0.42
    loops = [ring(g, g, g, g, -5.2, 0.9), ring(g + 0.1, g + 0.05, g + 0.1, g + 0.15, -2.9, 0.9), ring(side - 0.35, back - 0.15, side - 0.35, front - 0.55, top - 0.45, (near, far, far, near)),
             ring(side + 0.1, back + 0.25, side + 0.1, front + 0.1, top, (near - 0.2, far - 0.1, far - 0.1, near - 0.2)), ring(side + 2.6, back + 2.4, side + 2.6, front + 2.0, top - 0.22, 1.2)]  # fmt: skip
    ob = geo.loft("caps", loops, mat, solid, True)
    geo.shade(ob, math.radians(28))
    return ob


def caps(mat):
    obs = []
    for k in layout():
        x0, x1, y0, y1 = k["box"]
        if k["marks"] and k["marks"][0][3] == "CapsLk":
            k["box"] = (x0, 28.0, y0, y1)
        near = x0 < STICK[0] + 6 and x1 > STICK[0] - 6 and y0 < STICK[1] + 6 and y1 > STICK[1] - 6 and x1 - x0 < 25
        ob = cap(k, mat, near)
        if near:
            geo.cut(ob, [geo.cylinder("c", 6.0, -9, 4, "z", None, XY(*STICK), 28)])
            geo.shade(ob, math.radians(28))
        obs.append(ob)
    return obs


def button(name, spans, mat):
    """TrackPoint button: (y, x0, x1, z) stations towards the user, closed by a floor at -5."""

    def row(y, a, b, z, bottom=-5.0):
        (xa, ya), (xb, yb) = XY(a, y), XY(b, y)
        e = 0.5
        return [
            geo.Vector(p)
            for p in (
                (xa, ya, bottom),
                (xa, ya, z - e),
                (xa + e, ya, z),
                (xb - e, yb, z),
                (xb, yb, z - e),
                (xb, yb, bottom),
            )
        ]

    ob = geo.loft(name, [row(*s) for s in spans], mat)
    geo.shade(ob, math.radians(35))
    return ob


def unit(m, arts):
    """Everything that lifts out with the keyboard."""
    k, rect = m["key"], arts["keys"][0]
    out = caps(k)
    # frame and tray under the caps
    edge = [(-0.6, -29.6), (18.4, -29.6), (18.4, -31.8), (176.2, -31.8), (176.2, -27.4), (286.2, -27.4), (286.2, 99.0), (231.6, 99.0), (231.6, 96.0),
            (157.6, 96.0), (157.6, 119.0), (96.4, 119.0), (96.4, 96.0), (-0.6, 96.0)]  # fmt: skip
    a, b = XY(27.2, 2 * U + 0.5), XY(1.75 * U - 0.4, 3 * U - 0.4)  # the low step at the end of Caps Lock
    out.append(
        geo.box("capstep", (b[0] - a[0], a[1] - b[1], 3.2), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -5.2), k, 0.6, 2)
    )
    out.append(geo.prism("tray", [XY(*p) for p in edge], "z", -6.6, -5.0, m["trayc"]))
    x, y = XY(143, 41)
    out.append(geo.box("tray", (291, 108, 1.2), (x, y, -6.9), m["trayc"], 0, 1))  # flange under the edge of the case
    for x0, x1 in ((71.7, 78.8), (151.2, 159.8), (231.8, 237.6)):  # blanks between the key groups
        y0, y1 = (-26.2 if x0 > 200 else -13.6), -1.2  # the right-hand one runs on past both rows
        X, Y = XY((x0 + x1) / 2, (y0 + y1) / 2)
        out.append(geo.box("blank", (x1 - x0, y1 - y0, 3.6), (X, Y, -5.0), k, 0.5, 1))
    # strip with the volume, ThinkVantage and power buttons, sloping up to the rear
    X0, X1 = XY(19.3, 0)[0], XY(175.4, 0)[0]
    prof = [(-31.4, -5), (-31.4, -0.5), (-30.9, 0.0), (-18.0, -0.7), (-16.6, -1.6), (-16.2, -5)]
    pan = geo.loft("strip", [geo.yz([(61.0 - y, z) for y, z in prof], x) for x in (X0, X1)], k)
    cuts = [geo.cylinder("c", 3.75, -1.7, 3, "z", None, XY(x, -23.5), 22) for x in (28.5, 41.2, 53.6)]
    X, Y = XY(74.5, -23.5)
    cuts.append(geo.box("c", (19.0, 5.0, 4), (X, Y, -1.7), None, 0))
    cuts.append(geo.cylinder("c", 6.2, -1.6, 3, "z", None, XY(160.5, -24), 32))
    geo.cut(pan, cuts)
    geo.shade(pan, math.radians(30))
    out.append(pan)
    for x in (28.5, 41.2, 53.6):
        c = XY(x, -23.5)
        r = [
            geo.xy([(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for a in (i * math.pi / 10 for i in range(20))], z)
            for q, z in ((3.2, -1.8), (3.2, 0.2), (2.8, 0.6), (1.4, 0.4))
        ]
        out.append(geo.loft("vol", r, k, False))
    out.append(geo.box("vantage", (18.2, 4.2, 2.3), (X, Y, -1.8), k, 0.5, 2))
    c = XY(160.5, -24)
    r = [geo.xy([(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for a in (i * math.pi / 14 for i in range(28))], z)
         for q, z in ((5.7, -1.8), (5.7, -0.5), (5.2, -0.1), (3.4, -0.7), (1.4, -0.9), (1.05, -0.85))]  # fmt: skip
    out.append(geo.loft("power", r, k, False))
    # TrackPoint cap
    c = XY(*STICK)
    r = [geo.xy([(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for a in (i * math.pi / 14 for i in range(28))], z)
         for q, z in ((4.4, -2.4), (4.35, 0.3), (4.1, 1.15), (3.2, 1.6), (1.4, 1.75))]  # fmt: skip
    out.append(geo.loft("stick", r, k, False))
    # the button block: bar, two outer buttons with their red strips, middle button with the dots
    out.append(button("bar", [(96.2, 97.2, 156.8, -0.9), (99.0, 97.2, 156.8, -0.7)], k))
    prof = (
        (99.4, -1.0),
        (103.0, -1.25),
        (109.5, -1.45),
        (112.4, -0.7),
        (113.8, 0.15),
        (115.3, 0.25),
        (116.6, -0.5),
        (117.6, -2.2),
    )

    def inner(y, a=115.2, b=121.0):
        return a + (b - a) * (y - 99.4) / 18.2

    out.append(button("left", [(y, 97.2, inner(y) - 0.45, z) for y, z in prof], k))
    out.append(button("right", [(y, 253.5 - inner(y) + 0.45, 156.8, z) for y, z in prof], k))
    mid = (
        (99.4, -1.2),
        (102.7, -1.25),
        (104.0, -0.3),
        (106.0, -0.05),
        (113.0, -0.15),
        (116.6, -0.4),
        (117.4, -1.0),
        (117.8, -2.6),
    )
    out.append(button("middle", [(y, inner(y) + 0.1, 253.5 - inner(y) - 0.1, z) for y, z in mid], k))
    for ob in out:
        if ob.name.startswith("tray"):
            continue
        open_below(ob)
        print_uv(ob, rect)
    return out
