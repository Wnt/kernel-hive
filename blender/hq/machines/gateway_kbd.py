"""Gateway 2000 AnyKey keyboard, model 2194002 (with Windows keys). Built in the frame the photo was rectified to: x right from
the left edge of the main key block, y away from the typist (so rows run down to negative y), z 0 the desk; `keyboard` moves it
to the middle of its case. Lies flat: tilt feet folded. Sources: gateway.sources.md.
"""

import math

import geo
import keyboard as kb

from machines import gateway_art as print_art
from machines import gateway_legends as legends
from machines.gateway_live import mark

U = kb.U
TOP = (6.2, 4.5)
X0, X1, REAR, FRONT, BOW = (
    -56.0,
    455.0,
    73.0,
    -108.0,
    14.0,
)  # case outline; the front edge bows out by BOW in the middle
CX, CY = (X0 + X1) / 2, (REAR + FRONT - BOW) / 2
STEP = 35.0  # front edge of the raised logo strip
Z_FRONT, Z_REAR = 16.0, 34.0  # height of the top at FRONT and at REAR
SINK, HIGH = 2.5, 11.0
MAIN, LEFT, NAV, PAD = 1.1, -45.0, 298.2, 366.8
FROW = -28.3
CORD = (112.0, REAR, 13.0)
LEDS = (306.8, 328.6, 350.4, 374.8)


def ztop(y):
    return Z_FRONT + (y - FRONT) * (Z_REAR - Z_FRONT) / (REAR - FRONT)


def keys():
    out = []

    def add(x, y, s, w=1.0, tone="light", h=1.0, r=2, dish=0.8):
        out.append(kb.Key(x, y, w * U, h * U, legends.legend(s) if s else (), tone, r, dish))
        return x + w * U

    def run(x, y, items, tone="light", r=2):
        for s in items:
            x = add(x, y, s, 1, tone, 1, r)
        return x

    run(LEFT, FROW, ("F11", "F12"), "dark", 0)
    run(MAIN + 1.2, FROW, ("Esc",), "dark", 0)
    run(40.3, FROW, ("F1", "F2", "F3", "F4"), "light", 0)
    run(125.6, FROW, ("F5", "F6", "F7", "F8"), "dark", 0)
    run(210.8, FROW, ("F9", "F10", "F11", "F12"), "light", 0)
    run(NAV, FROW, ("Print\nScreen\nSys Rq", "Scroll\nLock", "Pause\n\nBreak"), "dark", 0)
    run(PAD, FROW, ("Progrm\nMacro", "Suspnd\nMacro", "Repeat\nRate", "Remap"), "dark", 0)
    y = [1.1 + U * i for i in range(5)]
    for i in range(10):
        add(LEFT + (i % 2) * U, y[i // 2], f"F{i + 1}", tone="dark", r=1 + i // 2)
    x = run(
        MAIN,
        y[0],
        (
            "~\n`",
            "!\n1",
            "@\n2",
            "#\n3",
            "$\n4",
            "%\n5",
            "^\n6",
            "&\n7",
            "*\n8",
            "(\n9",
            ")\n0",
            "—\n-",
            "+\n=",
            "|\n\\",
        ),
        r=1,
    )
    add(x, y[0], "go:l", 1, "dark", 1, 1)
    x = add(MAIN, y[1], "TAB", 1.5, "dark", 1, 2, 0.4)
    ent = run(x, y[1], (*"QWERTYUIOP", "{\n[", "}\n]"))
    add(MAIN + 1.4 * U, y[2], "", 0.35, "step", 1, 3, 0)
    add(MAIN, y[2], "Caps Lock", 1.4, "dark", 1, 3, 0.4)
    x = run(MAIN + 1.75 * U, y[2], (*"ASDFGHJKL", ":\n;", "\"\n'"), r=3)
    add(ent, y[1], "", 1.5, "enter", 2, 3, 0)
    add(x, y[2], "ENTER", 2.25, "enter", 1, 3, 0)
    x = add(MAIN, y[3], "SHIFT", 2.25, "dark", 1, 4, 0.3)
    x = run(x, y[3], (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"), r=4)
    add(x, y[3], "SHIFT", 2.75, "dark", 1, 4, 0.3)
    x = MAIN
    for s, w, t in (
        ("Ctrl", 1.5, "dark"),
        ("WIN", 1, "dark"),
        ("Alt", 1.5, "dark"),
        ("", 7, "light"),
        ("Alt", 1.5, "dark"),
        ("WIN", 1, "dark"),
        ("MENU", 1.5, "dark"),
    ):
        x = add(x, y[4], s, w, t, 1, 4, 0.0 if w == 7 else 0.5)
    for j, row in enumerate(
        (
            ("Insert", "Home", "Page\nUp"),
            ("Delete", "End", "Page\nDown"),
            ("go:ul", "go:u", "go:ur"),
            ("go:l", "", "go:r"),
            ("go:dl", "go:d", "go:dr"),
        )
    ):
        run(NAV, y[j], row, "dark", min(j + 1, 4))
    run(PAD, y[0], ("Num\nLock", "/", "*", "-"), "dark", 1)
    for j, row in enumerate(
        (
            ("num:7|Home", "num:8|u", "num:9|Pg Up"),
            ("num:4|l", "num:5|bar", "num:6|r"),
            ("num:1|End", "num:2|d", "num:3|Pg Dn"),
        )
    ):
        run(PAD, y[j + 1], row, r=j + 2)
    add(PAD, y[4], "num:0|Ins", 2, "light", 1, 4, 0.3)
    add(PAD + 2 * U, y[4], "num:.|Del", r=4)
    for j, s in ((1, "PLUS"), (3, "PADENTER")):
        add(PAD + 3 * U, y[j], s, 1, "dark", 2, 3, 0.5)
    return out


def outline(inset=0.0):
    """Plan of the case, inset all round: round corners, bowed front edge, faintly bowed rear."""
    w, d = X1 - X0 - 2 * inset, REAR - FRONT - 2 * inset
    pts = geo.rrect_n(
        w,
        d,
        [max(24 - inset, 2), max(30 - inset, 2), max(30 - inset, 2), max(24 - inset, 2)],
        6,
        14,
        CX,
        (REAR + FRONT) / 2,
    )
    out = []
    for x, y in pts:
        t = max(0.0, 1 - ((x - CX) / (w / 2)) ** 2)
        s = max(0.0, (REAR - y) / (REAR - FRONT))
        out.append((x, y - BOW * t * s**3))
    return out


def case(m):
    def lp(inset, z=None, drop=0.0):
        return geo.xy(outline(inset), z if z is not None else (lambda x, y: ztop(y) - drop))

    side = [lp(5, 0.8), lp(2, 1.4), lp(0.4, 4.5), lp(0, 8)]
    ob = geo.loft("kcase", [*side, *(lp(i, None, a) for i, a in reversed(geo.edge_arc(4.5, 3)))], m["mon"])
    geo.shade(ob, math.radians(32))
    # the raised strip with the logo, its step facing the typist
    rear = [i for i, p in enumerate(outline()) if p[1] > STEP + 3]

    def strip(inset, up, y0):
        pts = outline(inset)
        pts = [(X1 - inset, y0), *(pts[i] for i in rear), (X0 + inset, y0)]
        return geo.xy(pts, lambda x, y: ztop(y) + up)

    s = geo.loft(
        "kstrip",
        [strip(0.35, -4.4, STEP), strip(0.6, -1.6, STEP), strip(2.0, 0.8, STEP), strip(4.4, 1.9, STEP + 0.9)],
        m["mon"],
        False,
        True,
    )
    geo.shade(s, math.radians(32))
    ks = keys()
    blocks = [
        [k for k in ks if k.y < -5 and a <= k.x < b]
        for a, b in ((-60, 0), (0, 30), (40, 120), (125, 205), (210, 290), (297, 360), (366, 460))
    ]
    blocks += [[k for k in ks if k.y > 0 and a <= k.x < b] for a, b in ((-60, 0), (0, 290), (297, 360), (366, 460))]
    for b in blocks:
        geo.cut(ob, [kb.well(b, 5.0, 60, 1.0, 2.4)], m["wellk"])
    return [ob, s]


def seat(ob):
    """From the flat key plane onto the sloping case top."""
    a = math.degrees(math.atan((Z_REAR - Z_FRONT) / (REAR - FRONT)))
    return kb.tilt_onto(ob, a, 0, ztop(0) - SINK)


def enter(m, upper, lower, white):
    """The tall Enter key as one L-shaped cap: two overlapping caps would shade each other in the baked light."""
    a, b, c = lower.x, lower.x + lower.w, upper.x
    e, f, g = -(lower.y + lower.h), -lower.y, -upper.y

    def lp(side, low, high, z):
        return geo.xy(
            [
                (a + side, e + low),
                (b - side, e + low),
                (b - side, g - high),
                (c + side, g - high),
                (c + side, f - high),
                (a + side, f - high),
            ],
            z,
        )

    s, lo, hi = 3.45, 3.5, 1.7
    out = [
        geo.loft(
            "caps",
            [
                lp(0.45, 0.45, 0.45, 0),
                lp(2.6, 2.65, 0.85, HIGH - 0.9),
                lp(3.0, 3.05, 1.25, HIGH - 0.2),
                lp(s, lo, hi, HIGH),
            ],
            m["keydark"],
            False,
            False,
        )
    ]
    geo.shade(out[0], math.radians(50))
    u0, v0, u1, v1 = lower.rect
    tw, th, cx, cy = lower.w - TOP[0], lower.h - TOP[1], (a + b) / 2, (e + f) / 2 + 0.9
    x0, x1, y0, y1 = a + s, b - s, e + lo, f - hi
    rect = (
        u0 + (u1 - u0) * ((x0 - cx) / tw + 0.5),
        v0 + (v1 - v0) * ((y0 - cy) / th + 0.5),
        u0 + (u1 - u0) * ((x1 - cx) / tw + 0.5),
        v0 + (v1 - v0) * ((y1 - cy) / th + 0.5),
    )
    out.append(
        geo.decal(
            "caps", x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2, HIGH), (1, 0, 0), (0, 1, 0), m["keydark"], rect
        )
    )
    out.append(
        geo.decal(
            "caps",
            x1 - c - s,
            g - hi - y1,
            ((x1 + c + s) / 2, (g - hi + y1) / 2, HIGH),
            (1, 0, 0),
            (0, 1, 0),
            m["keydark"],
            white,
        )
    )
    return out


def shelf(m, k):
    """Low step on the right of Caps Lock, one piece with the key: it starts inside the raised part's sloping side."""
    x0, x1, y0, y1 = k.x - 1.6, k.x + k.w, -(k.y + k.h), -k.y

    def lp(i, z):
        return geo.xy(
            [(x0, y0 + 0.45 + i), (x1 - 0.45 - i, y0 + 0.45 + i), (x1 - 0.45 - i, y1 - 0.45 - i), (x0, y1 - 0.45 - i)],
            z,
        )

    ob = geo.loft("caps", [lp(0, 0), lp(0.9, 4.0), lp(1.4, 4.5)], m["keydark"], False, True)
    geo.shade(ob, math.radians(30))
    return ob


LOGO_W, LOGO_X, LOGO_Y = 72.0, -31.0, 50.5  # GATEWAY2000 on the case: width, left end, middle


def logo(m, arts, on, up):
    """The raised G with its side wall, and the word beside it."""
    q = LOGO_W / print_art.LOGOW
    c = math.cos(math.atan((Z_REAR - Z_FRONT) / (REAR - FRONT)))
    k, top = print_art.MARKH / 269 * q, LOGO_Y + print_art.MARKH * q * c / 2
    pts = [(LOGO_X + (x - 212) * k, top - (y - 693) * k * c) for x, y in [*print_art.G_OUT, *print_art.G_IN[::-1]]]
    g = geo.loft("kbmark", [[on(x, y, z) for x, y in pts] for z in (1.6, 2.7)], m["gold"], False, True)
    geo.shade(g, math.radians(20))
    w, h = print_art.MARKW * q, print_art.MARKH * q
    out = [
        g,
        geo.decal("d_kbmark", w, h, on(LOGO_X + w / 2, LOGO_Y, 2.76), (1, 0, 0), up, m["decal"], arts["gwmark"][0]),
    ]
    ww, wh = 111 * q, 14.8 * q
    mid = LOGO_Y + (print_art.MARKH / 2 - print_art.WORDY - 7.4) * q * c
    out.append(
        geo.decal(
            "d_kblogo",
            ww,
            wh,
            on(LOGO_X + print_art.WORDX * q + ww / 2, mid, 2.0),
            (1, 0, 0),
            up,
            m["decal"],
            arts["gwword"][0],
        )
    )
    return out


def keyboard(m, arts):
    ks = keys()
    kb.assign(ks, arts["keys"])
    white = arts["keys"]["white"]
    mats = {"light": m["key"], "dark": m["keydark"]}
    sculpt = {0: (1.4, 7), 1: (1.2, 6), 2: (0.2, 2), 3: (0.0, -2), 4: (0.3, -5)}
    tall = [k for k in ks if k.tone == "enter"]
    step = next(k for k in ks if k.tone == "step")
    ks = [k for k in ks if k.tone not in ("enter", "step")]
    top = kb.caps("caps", ks, mats, white, TOP, HIGH, 0.9, sculpt, 1.5, True, 2, False, True)
    out = [*case(m), seat(top), *(seat(o) for o in [*enter(m, *tall, white), shelf(m, step)])]
    n = geo.Vector((0, -(Z_REAR - Z_FRONT), REAR - FRONT)).normalized()
    up = geo.Vector((0, n.z, -n.y))

    def on(x, y, lift=2.0):
        return geo.Vector((x, y, ztop(y) + lift))

    out += logo(m, arts, on, up)
    for x, s in zip(LEDS, ("l_num", "l_caps", "l_scroll", "l_prog"), strict=True):
        rect, asp = arts[s]
        h = 3.1 if s == "l_prog" else 6.2
        out.append(geo.decal("d_led", h * asp, h, on(x, 46.6 if h > 4 else 45.0), (1, 0, 0), up, m["decal"], rect))
        lamp = geo.box("led", (5.2, 1.2, 1.7), (x, STEP + 0.2, ztop(STEP) + 0.1), m["dark"], 0.2, 1)
        out += mark("lamp_program" if s == "l_prog" else "lamp_" + s[2:], lamp)
    a, b = on(2.6, 31.6, -0.25), on(288.5, 31.6, -0.25)  # raised rib over the function keys
    out.append(geo.box("krib", (b.x - a.x, 1.3, 1.1), ((a.x + b.x) / 2, a.y, a.z), m["mon"], 0.4, 1))
    for x, y in ((X0 + 30, FRONT + 6), (X1 - 30, FRONT + 6), (X0 + 34, REAR - 16), (X1 - 34, REAR - 16)):
        out.append(geo.cylinder("kfoot", 6, 0, 2.5, "z", m["rubber"], (x, y), 14))
    out.append(geo.cylinder("kboot", 4.6, REAR - 3, REAR + 4, "y", m["cord"], (CORD[0], CORD[2]), 14, 0.8))
    return [geo.move(o, (-CX, -CY, 0)) for o in out]


def cord_start():
    return (CORD[0] - CX, REAR + 3 - CY, CORD[2])


def far(mat):
    pts = outline(0)[::4]
    ob = geo.loft("f", [geo.xy(pts, 0.8), geo.xy(pts, lambda x, y: ztop(y))], mat)
    out = [ob]
    for x0, x1, y0, y1 in ((LEFT, LEFT + 2 * U, -96, -1), (MAIN, MAIN + 15 * U, -96, -1), (NAV, NAV + 3 * U, -96, -1), (PAD, PAD + 4 * U, -96, -1),
                           (LEFT, LEFT + 2 * U, 9.4, 28), (MAIN, MAIN + 15 * U, 9.4, 28), (NAV, PAD + 4 * U, 9.4, 28)):  # fmt: skip
        a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        b = [(x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x1 - 3, y1 - 1.4), (x0 + 3, y1 - 1.4)]
        out.append(geo.loft("f", [geo.xy(a, lambda x, y: ztop(y) - 1), geo.xy(b, lambda x, y: ztop(y) + 8.4)], mat))
    return [geo.move(o, (-CX, -CY, 0)) for o in out]
