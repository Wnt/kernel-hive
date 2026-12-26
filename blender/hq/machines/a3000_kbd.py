"""Amiga 3000 keyboard (Commodore 313323-02, KKQ-E94YC), 94 keys. Local frame: middle of the case at 0, 0; z 0 the desk.

Keys and prints are laid out on a flat plane whose origin is the rear edge of the function keys, then tipped onto
the sloping deck with `seat`. Sources: a3000.sources.md.
"""

import math

import geo
import keyboard as kb
import pipeline as pl
import ports
from commodore import plate
from parts import mark

from machines import a3000_art as print_art
from machines import a3000_live as live

U = kb.U
W, D = 490.0, 178.0
TOP = (6.4, 5.0)
Z = 0.8  # rubber pads
FRONT, SLOPE = 11.5 + Z, 7.9  # height of the top at the front edge, degrees
X0 = -W / 2 + 20.5  # left edge of the main block
KY = D / 2 - 31.0  # rear edge of the function keys
MAIN = 1.55 * U  # the number row starts this far below it
HIGH = 11.0
EXIT = (176.0, D / 2 + 17.0, 23.5)
LINE = MAIN + 4 * U  # where the front apron starts


def ztop(y):
    return FRONT + (y + D / 2 - 2) * math.tan(math.radians(SLOPE))


def seat(ob):
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY))


def layout():
    keys = []

    def add(x, r, s, w=1.0, tone="white", h=1.0, row=None):
        y = r if r < 0 else MAIN + r * U
        y = 0.0 if r < 0 else y
        keys.append(
            kb.Key(
                X0 + x * U,
                y,
                w * U,
                h * U,
                print_art.legend(s) if s else (),
                tone,
                0 if r < 0 else r if row is None else row,
                0.5 if w < 4 else 0,
            )
        )
        return x + w

    add(0, -1, "Esc", tone="grey")
    for i in range(10):
        add((1.55 if i < 5 else 2.15) + 1.25 * i, -1, f"F{i + 1}", 1.25, "grey")
    x = add(0, 0, "~\n`", 1.5, "grey")
    for s in ("!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n=", "¦\n\\"):
        x = add(x, 0, s)
    add(x, 0, "BKSP", 1, "grey")
    x = add(0, 1, "TAB", 2, "grey")
    for s in (*"QWERTYUIOP", "{\n[", "}\n]"):
        x = add(x, 1, s)
    x = add(add(0, 2, "Ctrl", 1.25, "grey"), 2, "CAPS", 1, "grey")
    for s in (*"ASDFGHJKL", ":\n;", "\"\n'"):
        x = add(x, 2, s)
    x = add(0, 3, "SHIFT", 2.75, "grey")
    for s in (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"):
        x = add(x, 3, s)
    add(x, 3, "SHIFT", 2.75, "grey")
    x = add(add(0.75, 4, "Alt", 1.25, "grey"), 4, "AMIGA", 1.25, "grey")
    x = add(x, 4, "", 9, "bar")
    add(add(x, 4, "AMIGA2", 1.25, "grey"), 4, "Alt", 1.25, "grey")
    add(add(16, 0, "Del", 1.5, "grey"), 0, "Help", 1.5, "grey")
    add(17, 2, "arrow:u")
    for i, w in enumerate("ldr"):
        add(16 + i, 3, "arrow:" + w)
    for r, row in enumerate(("()/*", "789-", "456+", "123")):
        for i, s in enumerate(row):
            add(19.5 + i, r, s, tone="grey" if r == 0 or i == 3 else "white")
    add(add(19.5, 4, "0", 2), 4, ".")
    add(22.5, 3, "ENTER2", 1, "grey", 2)
    return keys


def poly(pts, x0=X0):
    """Corner list in key units (x right, y towards the typist from the number row) to flat millimetres."""
    return [(x0 + x * U, -(MAIN + y * U)) for x, y in pts]


def wells():
    """Cutters round the key blocks; the main one follows the shorter bottom row."""
    g = 0.07
    main = [
        (-g, -g),
        (15.5 + g, -g),
        (15.5 + g, 4 + g),
        (14.75 + g, 4 + g),
        (14.75 + g, 5 + g),
        (0.75 - g, 5 + g),
        (0.75 - g, 4 + g),
        (-g, 4 + g),
    ]
    arrows = [
        (17 - g, 2 - g),
        (18 + g, 2 - g),
        (18 + g, 3 - g),
        (19 + g, 3 - g),
        (19 + g, 4 + g),
        (16 - g, 4 + g),
        (16 - g, 3 - g),
        (17 - g, 3 - g),
    ]

    def rect(a, b, c, d):
        return [(a - g, c - g), (b + g, c - g), (b + g, d + g), (a - g, d + g)]

    f = -1.55
    return [
        main,
        arrows,
        rect(16, 19, 0, 1),
        rect(19.5, 23.5, 0, 5),
        rect(0, 1, f, f + 1),
        rect(1.55, 7.8, f, f + 1),
        rect(8.4, 14.65, f, f + 1),
    ]


def dig(ob, dark):
    for w in wells():
        geo.cut(ob, [seat(geo.prism("s", ports.rounded(poly(w), 1.3, 2), "z", -7.5, 20, None))], dark)


def enter(m, rects):
    """The two-row Enter key: lower part 2.25 units, upper part 1.5 units wide."""
    x1, x2, xr = X0 + 13.25 * U, X0 + 14 * U, X0 + 15.5 * U
    a, b, c = MAIN + U, MAIN + 2 * U, MAIN + 3 * U

    def loop(i, front, back, z, r):
        p = [
            (xr - i, -a - back),
            (xr - i, -c + front),
            (x1 + i, -c + front),
            (x1 + i, -b - back),
            (x2 + i, -b - back),
            (x2 + i, -a - back),
        ]
        return geo.xy(ports.rounded(p, r, 2), lambda x, y: z)

    ls = [
        loop(0.45, 0.45, 0.45, 0, 0.7),
        loop(0.55, 0.55, 0.55, 2, 0.8),
        loop(2.7, 3.0, 1.0, HIGH - 0.9, 1.9),
        loop(3.1, 3.4, 1.4, HIGH - 0.2, 1.6),
        loop(3.5, 3.8, 1.8, HIGH, 1.4),
    ]
    ob = geo.loft("enter", ls, m["keygrey"], False, True)
    geo.shade(ob, math.radians(50))
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        lay[lp.index].uv = rects["white"][:2]
    out = [ob]
    # the bent arrow, printed on the lower right of the top
    px, py, s = X0 + 14.05 * U, -(MAIN + 2.52 * U), 14.0
    k = m["ink"]
    zt = HIGH + 0.03
    for p in (
        [(px + s, py + 13.6), (px + s - 0.6, py + 13.6), (px + s - 0.6, py), (px + s, py)],
        [(px + 2, py + 0.3), (px + 2, py - 0.3), (px + s, py - 0.3), (px + s, py + 0.3)],
        [(px, py), (px + 3.6, py + 1.6), (px + 3.6, py - 1.6)],
    ):
        out.append(geo.face("d_enter", geo.xy(p, zt), (0, 0, 1), k))
    return out


LOW = {(0, 0): "NumL", (1, 0): "ScrL", (3, 0): "PrtSc", (0, 1): "Home", (1, 1): "u", (2, 1): "Pg Up", (0, 2): "l", (2, 2): "r", (0, 3): "End",
       (1, 3): "d", (2, 3): "Pg Dn", (0.5, 4): "Ins", (2, 4): "Del"}  # fmt: skip


def low_legends(m, arts):
    """Second functions printed on the front flanks of the keypad."""
    out = []
    for (i, r), s in LOW.items():
        x = X0 + (20 + i) * U
        yb = -(MAIN + (r + 1) * U)
        a, b = (yb + 0.55, 2.0), (yb + TOP[1] / 2 - 0.5 + 0.9, HIGH - 0.8)
        t = 0.74
        h = 3.0 if len(s) == 1 else 2.1
        n = geo.Vector((0, -(b[1] - a[1]), b[0] - a[0])).normalized()
        at = geo.Vector((x + 1.4, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) + n * 0.12
        out.append(mark(m, arts, "low_" + s, h, at, (1, 0, 0), (0, b[0] - a[0], b[1] - a[1])))
    return out


def case(m):
    k = m["kbd"]
    f, r = -D / 2, D / 2
    top = [
        (f + 0.4, FRONT - 2.2),
        (f + 2.2, FRONT),
        (r - 9, ztop(r - 9)),
        (r - 2.6, ztop(r - 2.6) - 1.2),
        (r, ztop(r) - 6),
    ]
    seam = [(r, 26.5), (f, 6.2)]
    upper = geo.prism("ktop", [*top, *seam][::-1], "x", -W / 2, W / 2, k, 1.7, 3)
    low = [(f, 5.6), (r, 25.9), (r - 1, 21.5), (r - 5, 18.4), (r - 10, 17.4), (f + 3.5, 0.6 + Z), (f + 0.6, 2.2 + Z)]
    lower = geo.prism("kbottom", low, "x", -W / 2, W / 2, k, 1.2, 2)
    dark = geo.prism(
        "kseam", [(f + 1, 4.6), (r - 1, 24.9), (r - 1, 27.4), (f + 1, 7.2)], "x", -W / 2 + 0.9, W / 2 - 0.9, m["seam"]
    )
    base = geo.prism(
        "kbase", [(f + 5, 2.0 + Z), (r - 15, 18.5), (r - 23, Z), (f + 7, Z)], "x", -W / 2 + 4, W / 2 - 4, k, 0.8, 2
    )
    # wells of the two folding feet
    geo.cut(base, [geo.box("s", (19, 52, 6), (x, r - 46, -2), None, 0) for x in (-185, 185)], k)
    # raised plate behind the number row, fading out towards it, and the apron in front
    y1 = 10.2
    yl = -(MAIN - 3.6)
    plan = [(-W / 2 + 10, yl), (W / 2 - 10, yl), (W / 2 - 10, KY - KY + y1 + 11.6), (-W / 2 + 10, y1 + 11.6)]
    plan = ports.rounded(plan, 5, 4)
    rise = 2.2

    def h(y):
        return 0.9 + (rise - 0.9) * (y - yl) / (y1 + 11.6 - yl)

    ins = [(x * (1 - 1.6 / (W / 2 - 10)), y + (-1.4 if y > 0 else 0)) for x, y in plan]
    deck = geo.loft(
        "deck",
        [
            [geo.Vector((x, y, -3)) for x, y in plan],
            [geo.Vector((x, y, h(y) - 0.5)) for x, y in plan],
            [geo.Vector((x, y, h(y))) for x, y in ins],
        ],
        k,
    )
    seat(deck)
    a0, a1 = -LINE, -(KY + D / 2 - 3.5)
    apron = geo.hull("apron", [(-W / 2 + 1.6, a1, -2), (W / 2 - 1.6, a1, -2), (W / 2 - 1.6, a0, -2), (-W / 2 + 1.6, a0, -2)],
                     [(-W / 2 + 1.6, a1, 0.05), (W / 2 - 1.6, a1, 0.05), (W / 2 - 1.6, a0, 0.9), (-W / 2 + 1.6, a0, 0.9)], k, 0.35, 2)  # fmt: skip
    seat(apron)
    for ob in (upper, deck, apron):
        dig(ob, m["dark"])
    # eight grooves right of F10 and in the two gaps of the function row
    ribs = []
    for i in range(8):
        y = -3.4 - 2.3 * i
        for x0, x1 in ((X0 + 14.75 * U, 226.0), (X0 + 1.12 * U, X0 + 1.43 * U), (X0 + 7.92 * U, X0 + 8.28 * U)):
            ribs.append(seat(geo.box("s", (x1 - x0, 0.9, 5), ((x0 + x1) / 2, y, h(y) - 0.7), None, 0)))
    geo.cut(deck, ribs, m["kgroove"])
    out = [upper, lower, dark, base, deck, apron]
    for x in (-1, 1):
        for a, y in ((219, 52), (198, -80)):
            out.append(geo.cylinder("pad", 4, 0, Z + 0.2, "z", m["white"], (x * a, y), 12))
        # the foot lies folded in its well, its hinge end at the rear, with an opening through it
        out.append(geo.box("foldfoot", (17.4, 36, 2.4), (x * 185, r - 38.4, Z + 0.3), k, 0.4, 1))
        out.append(geo.box("footslot", (9, 14, 0.2), (x * 185, r - 30, Z + 0.24), m["dark"], 0))
    for x in (-212, 0, 212):
        for y, z in ((f + 8.4, Z - 0.3), (r - 7.5, 17.0)):
            out.append(geo.cylinder("kscrew", 2.7, z, z + 2, "z", m["steel"], (x, y), 10, 0))
            out.append(geo.box("kcross", (2.6, 0.6, 0.1), (x, y, z - 0.05), m["dark"], 0))
    return out


def keyboard(m, arts):
    keys = layout()
    kb.assign(keys, arts["keys"])
    mats = {"white": m["keywhite"], "grey": m["keygrey"], "bar": m["kbd"]}
    sculpt = {0: (0.6, 2), 1: (0.2, 0.5), 2: (0, -1), 3: (0, -2.5), 4: (0, -3)}
    caps = kb.caps("caps", keys, mats, arts["keys"]["white"], TOP, HIGH, 0.9, sculpt, 1.7, True, 2)
    parts = [caps, *enter(m, arts["keys"]), *low_legends(m, arts)]
    out = [seat(geo.move(p, (0, 0, -2.2))) for p in parts]
    out.append(live.caps_lens(m, X0, MAIN + 2 * U, U, TOP, HIGH, seat))
    out += case(m)
    logo = mark(m, arts, "kbd", 12.0, (W / 2 - 41, 12.6, 2.03), (1, 0, 0), (0, 1, 0.0273))
    out.append(seat(logo))
    out.append(plate(m, arts, "klabel", 82, 51, (0, 0, Z - 0.05), (-1, 0, 0), (0, 1, 0)))

    def ring(r, d):
        return [
            geo.Vector(
                (EXIT[0] + r * math.cos(math.tau * i / 14), D / 2 + d, EXIT[2] + r * math.sin(math.tau * i / 14))
            )
            for i in range(14)
        ]

    st = [ring(5.2, -1), ring(5.2, 1.6)]
    for i in range(5):
        r, y = 4.6 - 0.25 * i, 2 + 3 * i
        st += [ring(r, y), ring(r, y + 1.7), ring(r - 0.9, y + 1.9), ring(r - 0.9, y + 2.8)]
    boot = geo.loft("boot", st, m["cable"], False, True)
    geo.shade(boot, math.radians(40))
    return [*out, boot]


def far(mat):
    f, r = -D / 2, D / 2
    body = geo.prism(
        "f",
        [(f, 3), (f + 1, FRONT), (r - 6, ztop(r - 6) + 1), (r, 30), (r, 24), (r - 8, 18), (r - 25, 0.5), (f + 10, 0.5)],
        "x",
        -W / 2,
        W / 2,
        mat,
    )
    out = [body]
    for a, b, c, d in (
        (0, 15.5, 0, 4),
        (0.75, 14.75, 4, 5),
        (16, 19, 0, 1),
        (16, 19, 3, 4),
        (17, 18, 2, 3),
        (19.5, 23.5, 0, 5),
        (0, 14.65, -1.55, -0.55),
    ):
        out.append(
            seat(
                geo.box(
                    "f",
                    ((b - a) * U - 3, (d - c) * U - 3, 12),
                    (X0 + (a + b) / 2 * U, -(MAIN + (c + d) / 2 * U), -3),
                    mat,
                    0,
                )
            )
        )
    return out
