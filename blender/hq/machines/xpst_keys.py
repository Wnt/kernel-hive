"""Dell QuietKey, UK layout, 105 keys. Local frame: middle of the case at 0, 0; z 0 the desk, front -Y.

Pitch 19.05 mm fixes every place in the plan (xpst.sources.md); heights are estimates. The upper
moulding has a well for every block of keys; the lower shell sits inside it, below a seam. The rear feet are
folded in. The underside follows a US RT7D5JTW: that of the UK board on the photos was not seen.
"""

import math

import geo
import keyboard as kb
import ports
from commodore import rounded

from machines import xpst_input_art as print_art
from machines import xpst_live as live

U = kb.U
CW, CD, NOSE = 462.0, 167.0, 15.0
SLOPE = 5.2
TOP = (5.9, 5.0)
NAV, PAD, FIELD = 15.35 * U, 18.7 * U, 22.7 * U
KY = 60.0  # rear edge of the key field
RN = 26.3  # number row below the top of the function row
SINK = 4.6
CORD = (52.0, CD / 2, 17.0)  # where the cord leaves the case


def ztop(y):
    return NOSE + (y + CD / 2 - 9) * math.tan(math.radians(SLOPE))


def keys():
    """(caps with legends, low slabs of stepped keys, the ISO Enter's place)."""
    caps, slabs = [], []

    def add(x, r, s, w=1.0, tone="light", h=1.0):
        y = 0.0 if r < 0 else RN + r * U
        caps.append(
            kb.Key(x, y, w * U, h * U, print_art.legend(s) if s else (), tone, r, 0.75 if h == 1 and w < 6 else 0.4)
        )
        return x + w * U

    add(0, -1, "Esc", tone="dark")
    for i in range(12):
        add((2 + i + 0.5 * (i // 4)) * U, -1, f"F{i + 1}", tone="dark" if i // 4 == 1 else "light")
    x = 0
    for s in ("¬|`", "!|1", '"|2', "£|3", "$|4€", "%|5", "^|6", "&|7", "*|8", "(|9", ")|0", "_|-", "+|="):
        x = add(x, 0, s)
    add(x, 0, "BKSP", 2, "dark")
    x = add(0, 1, "TAB", 1.5, "dark")
    for s in (*"QWERTYUIOP", "{|[", "}|]"):
        x = add(x, 1, s)
    # Caps Lock: a cap of 1.25 units on a stepped base of 1.75
    slabs.append(kb.Key(1.27 * U, RN + 2 * U, 0.48 * U, U, (), "dark", 2, 0))
    add(0, 2, "Caps/Lock", 1.3, "dark")
    x = 1.75 * U
    for s in (*"ASDFGHJKL", ":|;", "@|'", "~|#"):
        x = add(x, 2, s)
    x = add(0, 3, "SHIFT", 1.25, "dark")
    for s in ("¦|\\", *"ZXCVBNM", "<|,", ">|.", "?|/"):
        x = add(x, 3, s)
    add(x, 3, "SHIFT", 2.75, "dark")
    x = 0
    for s in ("Ctrl", "WIN", "Alt"):
        x = add(x, 4, s, 1.25, "dark")
    x = add(x, 4, "", 6.25)
    for s in ("Alt Gr", "WIN", "MENU", "Ctrl"):
        x = add(x, 4, s, 1.25, "dark")
    for i, s in enumerate(("Print", "Scroll/Lock", "Pause")):
        add(NAV + i * U, -1, s, tone="dark")
    for i, s in enumerate(("Insert", "Home", "Page/Up", "Delete", "End", "Page/Down")):
        add(NAV + (i % 3) * U, i // 3, s, tone="dark")
    add(NAV + U, 3, "u", tone="dark")
    for i, s in enumerate("ldr"):
        add(NAV + i * U, 4, s, tone="dark")
    for i, s in enumerate(("Num/Lock", "/", "*", "-")):
        add(PAD + i * U, 0, s, tone="dark")
    for r, row in enumerate((("7|Home", "8|u", "9|PgUp"), ("4|l", "5|", "6|r"), ("1|End", "2|d", "3|PgDn"))):
        for i, s in enumerate(row):
            add(PAD + i * U, r + 1, "num:" + s)
    add(PAD + 3 * U, 1, "+", 1, "dark", 2)
    add(PAD + 3 * U, 3, "Entr", 1, "dark", 2)
    add(PAD, 4, "num:0|Ins", 2)
    add(PAD + 2 * U, 4, "num:.|Del")
    return caps, slabs, (13.5 * U, RN + U)


def layout():
    """Order of the legends: the caps, then the Enter key's picture."""
    caps, _slabs, (x, y) = keys()
    return [*caps, kb.Key(x, y, 1.5 * U, 2 * U, print_art.legend("ENTER"), "dark", 2, 0)]


def seat(ob):
    geo.move(ob, (-FIELD / 2, 0, 0))
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK)


def enter_key(m, rect, white):
    """The L-shaped Enter: 1.5 units above, 1.25 below."""
    import pipeline as pl

    x0, y0 = 13.5 * U, RN + U
    x1, y1, xm, ym = x0 + 1.5 * U, y0 + 2 * U, x0 + 0.25 * U, y0 + U

    def lp(i, z, back=0.0, r=1.0):
        front = i + (0.6 if i > 1 else 0) - back
        p = [
            (x1 - i, -y1 + front),
            (x1 - i, -y0 - i + back),
            (x0 + i, -y0 - i + back),
            (x0 + i, -ym + front),
            (xm + i, -ym + front),
            (xm + i, -y1 + front),
        ]
        return [geo.Vector((x, y, z)) for x, y in ports.rounded(p, r, 2)]

    ob = geo.loft(
        "caps_enter", [lp(0.45, 0), lp(2.45, 9.3, 0.8, 1.6), lp(2.9, 10.0, 0.8, 1.6)], m["keydark"], False, True
    )
    geo.shade(ob, math.radians(40))
    lay = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = (c.x - x0 - 2.9) / (1.5 * U - 5.8), (c.y + y1 - 2.9) / (2 * U - 5.8)
            lay[li].uv = (
                (rect[0] + (rect[2] - rect[0]) * u, rect[1] + (rect[3] - rect[1]) * v)
                if f.normal.z > 0.95
                else white[:2]
            )
    return ob


def case(m):
    y0, r = -CD / 2, 8.0
    pts = [(y0 + 3, 1.0)]
    pts += [
        (y0 + r + r * math.cos(math.radians(a)), NOSE - r + r * math.sin(math.radians(a)))
        for a in (200, 180, 160, 140, 120, 100, 90)
    ]
    yb = CD / 2
    pts += [
        (yb - 2.0, ztop(yb - 2)),
        (yb, ztop(yb) - 2.2),
        (yb, 12.0),
        (yb - 1, 11.0),
        (y0 + 15, 6.0),
        (y0 + 14.4, 1.0),
    ]
    ob = geo.prism("kcase", pts, "x", -CW / 2, CW / 2, m["board"], 1.6, 2)
    geo.shade(ob, math.radians(35))
    caps, _slabs, _e = keys()

    def block(x0, x1, r0, r1):
        return [k for k in caps if x0 - 1 <= k.x < x1 and r0 <= k.row <= r1]

    f = [(0, U), (2 * U, 6 * U), (6.5 * U, 10.5 * U), (11 * U, 15 * U), (NAV, PAD - 5)]
    cuts = [seat(kb.well(block(a, b, -1, -1), -5, 30, 0.7, 1.4)) for a, b in f]
    cuts += [
        seat(kb.well(block(0, NAV - 5, 0, 4), -5, 30, 0.7, 1.4)),
        seat(kb.well(block(NAV, PAD - 5, 0, 1), -5, 30, 0.7, 1.4)),
    ]
    cuts.append(seat(kb.well(block(PAD, FIELD, 0, 4), -5, 30, 0.7, 1.4)))
    g, ya, yb, yc = 0.7, RN + 3 * U, RN + 4 * U, RN + 5 * U
    t = [(NAV - g, -yc - g), (NAV + 3 * U + g, -yc - g), (NAV + 3 * U + g, -yb + g), (NAV + 2 * U + g, -yb + g),
         (NAV + 2 * U + g, -ya + g), (NAV + U - g, -ya + g), (NAV + U - g, -yb + g), (NAV - g, -yb + g)]  # fmt: skip
    cuts.append(seat(geo.prism("well", ports.rounded(t, 1.4, 2), "z", -5, 30, None)))
    geo.cut(ob, cuts, m["dark"])
    return ob


def underside(m, arts):
    """Lower shell as seen from below: raised rear section with folded feet, pads and the cord's channel."""
    mat, y0, yb = m["board"], -CD / 2, CD / 2
    ys = yb - 60  # step to the raised rear section
    prof = [
        (y0 + 14.8, 2.6),
        (y0 + 14.8, 6.8),
        (yb - 3.5, 13.0),
        (yb - 6, 8.0),
        (yb - 8, 0.9),
        (ys + 1.5, 0.9),
        (ys, 2.6),
    ]

    def end(x, k):  # the ends lean inwards
        return geo.yz(
            [
                (y, z if i in (1, 2) else z + (max(6.4, 8.0 * (y - y0) / CD + 5) - z) * k)
                for i, (y, z) in enumerate(prof)
            ],
            x,
        )

    h = CW / 2
    ob = geo.loft("kbase", [end(-h + 3.6, 0.9), end(-h + 8.5, 0), end(h - 8.5, 0), end(h - 3.6, 0.9)], mat)
    geo.cut(
        ob,
        [geo.prism("c", [(yb - 19, -1), (yb - 19, 6.5), (yb - 11.5, 6.5), (yb - 11, -1)], "x", -164, 164, None)],
        m["inner"],
    )
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                [(CORD[0] - 3.4, -1), (CORD[0] - 3.4, 9), (CORD[0] + 3.4, 9), (CORD[0] + 3.4, -1)],
                "y",
                yb - 13,
                yb + 2,
                None,
            )
        ],
        m["inner"],
    )
    geo.cut(
        ob,
        [geo.prism("c", geo.rrect(30, 47, 1, 1, s * 196, yb - 28.5), "z", -1, 6.2, None) for s in (-1, 1)],
        m["inner"],
    )
    geo.cut(
        ob,
        [geo.prism("c", geo.rrect(62.5, 15.5, 0.8, 1, s * 150, y0 + 27), "z", -1, 3.6, None) for s in (-1, 1)],
        m["dark"],
    )
    geo.shade(ob, math.radians(30))
    out = [ob]
    for s in (-1, 1):
        f = geo.prism("kfoot", geo.rrect(25, 37, [8, 1, 1, 8], 4, s * 196, yb - 26.5), "z", 1.3, 5.2, mat)
        geo.cut(f, [geo.prism("c", geo.rrect(16.4, 29, [5, 0.5, 0.5, 5], 3, s * 196, yb - 25), "z", 0, 7, None)], mat)
        out += [f, geo.prism("ktongue", geo.rrect(13, 23, [4, 0.6, 0.6, 4], 3, s * 196, yb - 21), "z", 1.5, 5.4, mat)]
        out += [geo.box("kslit", (1.8, 15, 0.3), (s * 196 + q, yb - 17, 1.3), m["groove"], 0) for q in (-3.4, 3.4)]
        out.append(geo.box("khinge", (31, 3.4, 3.6), (s * 196, yb - 8.6, 2.0), mat, 0.8, 1))
        out.append(geo.cylinder("kpad", 5.8, 0.0, 1.2, "z", m["rubber"], (s * 149, yb - 27), 18))
        out.append(geo.cylinder("khole", 3.3, 0.8, 1.0, "z", m["dark"], (s * 215, yb - 14), 14))
        out.append(geo.box("krubber", (60, 13.4, 3.4), (s * 150, y0 + 27, 0.1), m["rubber"], 0.4, 1))
    for x in (-213, -69, 77, 215):  # case screws in the front edge
        z = 0.96
        out.append(geo.cylinder("kscrewd", 3.3, z, z + 0.1, "z", m["dark"], (x, y0 + 8), 14))
        out.append(geo.cylinder("kscrew", 2.6, z - 0.04, z + 0.1, "z", m["brass"], (x, y0 + 8), 12))
        out.append(
            geo.decal("d_cross", 3.6, 3.6, (x, y0 + 8, z - 0.09), (-1, 0, 0), (0, 1, 0), m["decal"], arts["cross"][0])
        )
    out.append(rounded(m, arts, "kblabel", 70, 55, 2, (-5, ys - 34, 2.54), (-1, 0, 0), (0, 1, 0)))
    return out


def on_top(x, y, lift=0.12):
    a = math.radians(SLOPE)
    return geo.Vector((x, y - lift * math.sin(a), ztop(y) + lift * math.cos(a)))


def keyboard(m, arts):
    caps, slabs, _e = keys()
    rects = arts["keys"]["rects"]
    for k, r in zip(caps, rects, strict=False):
        k.rect = r
    white = arts["keys"]["white"]
    for k in slabs:
        k.rect = white
    mats = {"light": m["key"], "dark": m["keydark"]}
    sculpt = {-1: (0.8, 7), 0: (0.9, 7), 1: (0.2, 4), 2: (0, 0), 3: (0.2, -4), 4: (0.4, -6)}
    top = kb.caps("caps", caps, mats, white, TOP, 10.0, 0.8, sculpt, 1.7, True, 2, plain=True)
    low = kb.caps("caps_low", slabs, mats, white, (1.6, 3.0), 4.6, 0.3, {2: (0, 0)}, 1.2, False, 1, False)
    out = [case(m), seat(top), seat(low), seat(enter_key(m, rects[-1], white))]
    up = geo.Vector((0, 1, math.tan(math.radians(SLOPE)))).normalized()
    x0 = -CW / 2
    r, asp = arts["dellk"]
    out.append(geo.decal("d_dell", 26, 26 / asp, on_top(x0 + 16.5 + 13, 68.5), (1, 0, 0), up, m["decal"], r))
    r, asp = arts["quietkey"]
    out.append(geo.decal("d_qk", 24.6, 24.6 / asp, on_top(x0 + 45 + 12.3, 68.0), (1, 0, 0), up, m["decal"], r))
    x = PAD + 2 * U - FIELD / 2
    out.append(rounded(m, arts, "leds", 77, 23, 3, on_top(x, 53.5, 0.1), (1, 0, 0), up))
    for i, n in enumerate(("num", "caps", "scroll")):  # a flat bar over its printed place, 0.3 mm proud
        ob = geo.box("kled", (3.0, 0.9, 0.5), (0, 0, -0.2), m["ledoff"], 0.12, 1)
        geo.move(ob, (0, 0, 0), (SLOPE, 0, 0))
        out += live.tag("lamp_" + n, geo.move(ob, on_top(x - 29.6 + 25.4 * i, 53.5 + 5.9)))
    p = geo.rrect(77.4, 23.4, 3.2, 3)
    out.append(geo.tube("lrim", [on_top(x + a, 53.5 + b, 0) for a, b in [*p, p[0]]], 0.28, m["groove"], 4, 1))
    out += underside(m, arts)
    out.append(geo.cylinder("grommet", 4.2, CORD[1] - 1, CORD[1] + 6, "y", m["cable"], (CORD[0], CORD[2]), 14, 1.0))
    return out


def far(mat):
    pts = [(-CD / 2 + 3, 0), (-CD / 2, 8), (-CD / 2 + 6, NOSE), (CD / 2, ztop(CD / 2)), (CD / 2, 0)]
    f = KY - RN - 5 * U
    top = [(f, ztop(f) - 2), (f + 3, ztop(f) + 5.6), (KY - 2, ztop(KY) + 6.4), (KY, ztop(KY) - 2)]
    out = [geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)]
    for a, b in ((0, 15 * U), (NAV, NAV + 3 * U), (PAD, FIELD)):
        q = (
            top
            if a < PAD
            else [
                (f, ztop(f) - 2),
                (f + 3, ztop(f) + 5.6),
                (KY - RN - 2, ztop(KY - RN) + 6.4),
                (KY - RN, ztop(KY - RN) - 2),
            ]
        )
        out.append(geo.prism("f", q, "x", a - FIELD / 2, b - FIELD / 2, mat))
    return out


__all__ = ["keyboard", "layout", "far"]
