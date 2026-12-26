"""Compaq Enhanced Keyboard, 102 keys, Italian layout as delivered with the photographed machine.

Local frame: middle of the case at 0, 0; front -y; z 0 the desk. Sources: deskpro386.sources.md.
"""

import math

import commodore as cbm
import geo
import keyboard as kb
import ports

from machines import deskpro386_art as print_art
from machines import deskpro386_live as live
from machines import deskpro386_unit as unit

U = kb.U
CW, CD = 470.0, 178.0
TOP = (6.2, 5.0)
X0, KY = -217.5, 25.4  # left edge of the main block, rear edge of the number row
FY = -40.6  # function row, in key coordinates (down is positive)
NAV, PAD = 75.2, 141.0
SLOPE = 5.2
SINK = 5.0
F0 = 18.4  # height of the panel at y = -85


def ztop(y):
    return F0 + (y + 85) * math.tan(math.radians(SLOPE))


def keys():
    """(caps with legends, low slabs under stepped caps, key rows per well)."""
    caps, slabs, wells = [], [], []

    def add(x, r, s, w=1.0, tone="light", h=1, y=None):
        y = r * U if y is None else y
        k = kb.Key(x, y, w * U, h * U, print_art.legend(s), tone, r if y >= 0 else 0, 0.7)
        caps.append(k)
        return x + w * U

    def run(x, r, names, w=1.0, tone="light", y=None):
        a = len(caps)
        for s in names:
            x = add(x, r, s, w, tone, y=y)
        return x, caps[a:]

    esc = X0
    add(esc, 0, "w:Esc", tone="dark", y=FY)
    wells.append(caps[-1:])
    for x, names, tone in ((-178.5, ("F1", "F2", "F3", "F4"), "light"), (-91.3, ("F5", "F6", "F7", "F8"), "dark"), (-7.95, ("F9", "F10", "F11", "F12"), "light"),
                           (NAV, ("Stamp", "Bloc|Scorr", "Pause"), "dark")):  # fmt: skip
        wells.append(run(x, 0, ["w:" + n for n in names], 1.0, tone, FY)[1])
    a = len(caps)
    x, _ = run(
        X0, 0, ("¦\n\\", "!\n1", '"\n2', "£\n3", "$\n4", "%\n5", "&\n6", "/\n7", "(\n8", ")\n9", "=\n0", "?\n'", "^\nì")
    )
    add(x, 0, "BKSP", 2, "dark")
    x = add(X0, 1, "TAB", 1.5, "dark")
    x, _ = run(x, 1, (*"QWERTYUIOP", "é\nè", "*\n+"))
    slabs.append(kb.Key(x, U, 1.5 * U, U, (), "dark", 2, 0))
    add(x + 0.25 * U, 1, "ENTER", 1.25, "dark", 2)
    slabs.append(kb.Key(X0, 2 * U, 1.75 * U, U, (), "dark", 2, 0))
    add(X0, 2, "CAPS", 1.42, "dark")
    run(X0 + 1.75 * U, 2, (*"ASDFGHJKL", "ç\nò", "°\nà", "§\nù"))
    x = add(X0, 3, "SHIFT", 1.25, "dark")
    x, _ = run(x, 3, (">\n<", *"ZXCVBNM", ";\n,", ":\n.", "—\n-"))
    add(x, 3, "SHIFT", 2.75, "dark")
    e = [0, 1.5, 2.5, 12.5, 13.5, 15]
    wells.append(
        [
            (X0 + e[i] * U, r * U)
            for i, r in ((0, 0), (5, 0), (5, 5), (4, 5), (4, 4), (3, 4), (3, 5), (2, 5), (2, 4), (1, 4), (1, 5), (0, 5))
        ]
    )
    for x, s, w in ((0, "w:Ctrl", 1.5), (2.5, "w:Alt", 1.5), (4, "", 7), (11, "w:Alt Gr", 1.5), (13.5, "w:Ctrl", 1.5)):
        add(X0 + x * U, 4, s, w, "dark" if s else "light")
    caps[-3].dish = 0
    a = len(caps)
    run(NAV, 0, ("w:Ins", "a:h", "w:Pag^"), 1, "dark")
    run(NAV, 1, ("w:Canc", "w:Fine", "w:Pagv"), 1, "dark")
    wells.append(caps[a:])
    add(NAV + U, 3, "a:u", tone="dark")
    run(NAV, 4, ("a:l", "a:d", "a:r"), 1, "dark")
    wells.append([(NAV + i * U, r * U) for i, r in ((1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (0, 5), (0, 4), (1, 4))])
    a = len(caps)
    run(PAD, 0, ("w:Bloc|Num", "m:/", "m:*", "m:-"), 1, "dark")
    run(PAD, 1, ("n:7|h", "n:8|u", "n:9|Pag^"))
    run(PAD, 2, ("n:4|l", "n:5|", "n:6|r"))
    run(PAD, 3, ("n:1|Fine", "n:2|d", "n:3|Pagv"))
    add(PAD, 4, "n:0|Ins", 2)
    add(PAD + 2 * U, 4, "n:.|Canc")
    add(PAD + 3 * U, 1, "m:+", 1, "dark", 2)
    add(PAD + 3 * U, 3, "w:Invio", 1, "dark", 2)
    wells.append(caps[a:])
    return caps, slabs, wells


def layout():
    return keys()[0]


def seat(ob, dz=0.0):
    """From the flat key plane onto the sloping case top."""
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK + dz)


def on(x, y, dz=0.0):
    return geo.Vector((x, y, ztop(y) + dz))


def notched(pts, g=0.25):
    """Well cutter with a stepped outline: `pts` clockwise in key coordinates, moved out by g."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        d = [(p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])]
        n = [(v / math.hypot(u, v), -u / math.hypot(u, v)) for u, v in d]
        out.append((p[0] + g * (n[0][0] + n[1][0]), -(p[1] + g * (n[0][1] + n[1][1]))))
    return geo.prism("well", ports.rounded(out, 1.0, 2), "z", -5.0, 30, None)


def case(m, wells):
    def lp(i, z=None, a=0.0):
        """Outline drawn in by i, flat at height z or a below the sloping top."""
        return [
            geo.Vector((px, py, ztop(py) - a if z is None else z))
            for px, py in geo.rrect(CW - 2 * i, CD - 2 * i, 3.2 - i * 0.7, 5)
        ]

    ob = geo.loft("kcase", [lp(1, 0), lp(0, 1), *[lp(i, None, a) for i, a in reversed(geo.edge_arc(2.4, 4))]], m["mon"])

    def tray(x0, x1, y0, y1, r, deep):
        lps = []
        for g, d in ((0.5, 3), (0.5, 0), (0, -deep)):
            lps.append(
                [
                    on(px, py, d)
                    for px, py in geo.rrect(x1 - x0 + 2 * g, y1 - y0 + 2 * g, r + g, 3, (x0 + x1) / 2, (y0 + y1) / 2)
                ]
            )
        return geo.loft("s", lps, None)

    x, y = 182.0, KY + 29.6
    geo.cut(
        ob,
        [
            geo.loft(
                "s",
                [
                    [on(px, py, d) for px, py in geo.rrect(60 + 2 * g, 20 + 2 * g, 9.9 + g, 7, x, y)]
                    for g, d in ((0.5, 3), (0.5, 0), (0, -0.9), (-0.6, -1.4))
                ],
                None,
            )
        ],
        m["mon"],
    )
    # shallow troughs with a moulded edge round each block of keys, then the wells themselves
    top, low = KY - FY, KY - 5 * U
    for x0, x1, y0, y1 in (
        (X0, NAV + 3 * U, top - U, top),
        (X0, X0 + 15 * U, low, KY),
        (NAV, NAV + 3 * U, KY - 2 * U, KY),
        (PAD, PAD + 4 * U, low, KY),
    ):
        geo.cut(ob, [tray(x0 - 0.7, x1 + 0.7, y0 - 0.7, y1 + 0.7, 1.4, 1.0)], m["mon"])
    for w in wells:
        geo.cut(ob, [seat(kb.well(w, -5.0, 30, 0.25, 1.0) if isinstance(w[0], kb.Key) else notched(w))], m["dark"])
    return ob, (x, y)


def keyboard(m, arts):
    caps, slabs, wells = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for k in slabs:
        k.rect = white
    mats = {"light": m["key"], "dark": m["keydark"]}
    sculpt = {0: (0.8, 5), 1: (0.3, 3), 2: (0, 0), 3: (0, -2), 4: (0.2, -4)}
    low = kb.caps("caps_low", slabs, mats, white, (2.4, 2.4), 7.6, 0.2, {2: (0, 0)}, 1.2, False, 2, plain=True)
    top = kb.caps("caps", caps, mats, white, TOP, 13.6, 0.8, sculpt, 1.7, True, 2, skirt=False)
    ob, (bx, by) = case(m, wells)
    out = [ob, seat(low), seat(top)]
    up = geo.Vector((0, 1, math.tan(math.radians(SLOPE)))).normalized()
    ins = geo.loft(
        "kbadge",
        [
            [on(px, py, d) for px, py in geo.rrect(55 - 2 * i, 14.6 - 2 * i, 7.2 - i, 7, bx, by)]
            for i, d in ((0, -2), (0, -0.7), (0.4, -0.4))
        ],
        m["mon"],
        False,
        True,
    )
    out += [ins, cbm.rounded(m | {"plate": m["badge"]}, arts, "small", 54, 13.8, 6.8, on(bx, by, -0.33), (1, 0, 0), up)]
    # lamps: on the step of Caps Lock, and in the caps of Num Lock and Scroll Lock
    for n, x, y, h in (
        ("caps", X0 + 1.58 * U, 2.62 * U, 7.6),
        ("scroll", NAV + 1.72 * U, FY + 4.6, 15.3),
        ("num", PAD + 0.78 * U, 4.6, 15.3),
    ):
        out.append(seat(geo.cylinder("lampring", 1.9, h - 2, h + 0.25, "z", m["dark"], (x, -y), 14)))
        out += live.tag("lamp_" + n, seat(geo.cylinder("klamp", 1.3, h - 1, h + 0.4, "z", m["led"], (x, -y), 10)))
    # legends on the front faces of the caps
    for n, x, y in (("f_[", X0 + 11.5 * U, 1), ("f_]", X0 + 12.5 * U, 1), ("f_@", X0 + 10.75 * U, 2), ("f_#", X0 + 11.75 * U, 2),
                    ("f_R Sist", NAV, None), ("f_Inter", NAV + 2 * U, None)):  # fmt: skip
        rect, asp = arts[n]
        ky = (FY if y is None else y * U) + U
        t = 0.62
        y0, z0, y1, z1 = -ky + 0.55, 2.0, -ky + (TOP[1] - 1) / 2 + 0.8, 12.7
        at = (x + (4.2 + asp * 1.2 if asp < 2 else U / 2), y0 + (y1 - y0) * t - 0.3, z0 + (z1 - z0) * t)
        out.append(seat(geo.decal("sign", 2.6 * asp, 2.6, at, (1, 0, 0), (0, y1 - y0, z1 - z0), m["decal"], rect)))
    return out + feet(m)


def feet(m):
    out = [geo.box("kpad", (40, 9, 1.6), (s * 180, -72, -0.0), m["rubber"], 0.4, 1) for s in (-1, 1)]
    for ob in out:
        geo.move(ob, (0, 0, -0.6))
    return out


CORD = (-60.0, CD / 2, 14.0)  # where the cord leaves the rear edge


def far(mat):
    pts = [
        (-CD / 2, 0),
        (-CD / 2, ztop(-CD / 2) - 1),
        (-CD / 2 + 1, ztop(-CD / 2)),
        (CD / 2 - 1, ztop(CD / 2) - 0.1),
        (CD / 2, ztop(CD / 2) - 1),
        (CD / 2, 0),
    ]
    ob = geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)
    a, b = KY - 5 * U, KY
    out = [unit.shed(ob, lambda c, v: v.z < -0.9)]
    for x0, x1, y0, y1 in (
        (X0, X0 + 15 * U, a, b),
        (PAD, PAD + 4 * U, a, b),
        (NAV, NAV + 3 * U, b - 2 * U, b),
        (NAV, NAV + 3 * U, a, a + U),
        (X0, NAV + 3 * U, b - FY - U, b - FY),
    ):
        p = [(y0, ztop(y0) - 3), (y0 + 1.5, ztop(y0) + 8), (y1 - 2, ztop(y1) + 7.6), (y1, ztop(y1) - 3)]
        out.append(unit.shed(geo.prism("f", p, "x", x0, x1, mat), lambda c, v: v.z < -0.9))
    return out
