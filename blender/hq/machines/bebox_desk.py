"""Keyboard, mouse and the cords of the BeBox, the display's among them. Be packed "101 Key Keyboard" and "Serial Mouse" without a make: the plain 104-key
keyboard that stands beside two BeBoxes in photos (bebox.sources.md, "Desk set"), and the Microsoft Mouse 2.0 of the gateway set, imported, not
copied, here on the serial plug that Be's packing list asks for. Keyboard frame: middle of the case at 0, 0, z 0 the desk, the typist at -Y.
"""

import math

import geo
import keyboard as kb
import ports

from machines import bebox_live as live
from machines import bebox_rear as rear
from machines import gateway_cables as leads
from machines import gateway_legends as legends
from machines import gateway_monitor as mon
from machines import gateway_mouse as mouse
from machines import place

U = kb.U
TOP = (6.2, 4.6)
X0, X1, REAR, FRONT = -15.0, 22.5 * U + 15.0, 25.0, -145.2  # case round the key field, whose rear left corner is 0, 0
CX, CY = (X0 + X1) / 2, (REAR + FRONT) / 2
Z_FRONT, Z_REAR = 17.0, 34.0
SINK, HIGH = 2.5, 10.5
NAV, PAD, MAIN = 15.25 * U, 18.5 * U, 1.5 * U
CORD = (62.0, REAR, 13.0)
TURN = math.degrees(-0.2)  # as the display beside the tower stands
SCREEN = (420.0, 40.0, 0.0)  # where bebox.json puts the display
KEYS, MOUSE = (362.0, -262.0, 0.0), (640.0, -304.0, 0.0)
LEDS = (("l_num", 19.0), ("l_caps", 20.5), ("l_scroll", 22.0))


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

    add(0, 0, "Esc", 1, "dark", 1, 0)
    run(2 * U, 0, ("F1", "F2", "F3", "F4"), "light", 0)
    run(6.5 * U, 0, ("F5", "F6", "F7", "F8"), "dark", 0)
    run(11 * U, 0, ("F9", "F10", "F11", "F12"), "light", 0)
    run(NAV, 0, ("Print\nScreen\nSys Rq", "Scroll\nLock", "Pause\n\nBreak"), "dark", 0)
    y = [MAIN + U * i for i in range(5)]
    x = run(
        0,
        y[0],
        ("~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n="),
        r=1,
    )
    add(x, y[0], "BACK", 2, "dark", 1, 1, 0.4)
    x = add(0, y[1], "TAB", 1.5, "dark", 1, 2, 0.4)
    x = run(x, y[1], (*"QWERTYUIOP", "{\n[", "}\n]"))
    add(x, y[1], "|\n\\", 1.5)
    x = add(0, y[2], "Caps Lock", 1.75, "dark", 1, 3, 0.4)
    x = run(x, y[2], (*"ASDFGHJKL", ":\n;", "\"\n'"), r=3)
    add(x, y[2], "ENTER", 2.25, "dark", 1, 3, 0.4)
    x = add(0, y[3], "SHIFT", 2.25, "dark", 1, 4, 0.3)
    x = run(x, y[3], (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"), r=4)
    add(x, y[3], "SHIFT", 2.75, "dark", 1, 4, 0.3)
    x = 0
    for s, w, t in (
        ("Ctrl", 1.25, "dark"),
        ("WIN", 1.25, "dark"),
        ("Alt", 1.25, "dark"),
        ("", 6.25, "light"),
        ("Alt", 1.25, "dark"),
        ("WIN", 1.25, "dark"),
        ("MENU", 1.25, "dark"),
        ("Ctrl", 1.25, "dark"),
    ):
        x = add(x, y[4], s, w, t, 1, 4, 0.0 if w > 6 else 0.5)
    run(NAV, y[0], ("Insert", "Home", "Page\nUp"), "dark", 1)
    run(NAV, y[1], ("Delete", "End", "Page\nDown"), "dark", 2)
    add(NAV + U, y[3], "go:u", 1, "dark", 1, 4)
    run(NAV, y[4], ("go:l", "go:d", "go:r"), "dark", 4)
    run(PAD, y[0], ("Num\nLock", "/", "*", "-"), "dark", 1)
    for j, row in enumerate(
        (
            ("num:7|Home", "num:8|u", "num:9|Pg Up"),
            ("num:4|l", "num:5|", "num:6|r"),
            ("num:1|End", "num:2|d", "num:3|Pg Dn"),
        )
    ):
        run(PAD, y[j + 1], row, r=j + 2)
    add(PAD, y[4], "num:0|Ins", 2, "light", 1, 4, 0.3)
    add(PAD + 2 * U, y[4], "num:.|Del", r=4)
    for j, s in ((1, "PLUS"), (3, "PADENTER")):
        add(PAD + 3 * U, y[j], s, 1, "dark", 2, 3, 0.5)
    return out


def blocks(ks):
    """The keys by the opening of the case they stand in."""
    out = [
        [k for k in ks if k.y < 5 and a <= k.x < b] for a, b in ((-1, 5), (30, 115), (120, 205), (207, 285), (288, 350))
    ]
    out += [[k for k in ks if k.y > 5 and k.x < 285], [k for k in ks if 5 < k.y < 65 and 288 < k.x < 350]]
    return out + [[k for k in ks if k.y > 80 and 288 < k.x < 350], [k for k in ks if k.y > 5 and k.x > 350]]


def seat(ob):
    """From the flat key plane onto the sloping case top."""
    a = math.degrees(math.atan((Z_REAR - Z_FRONT) / (REAR - FRONT)))
    return kb.tilt_onto(ob, a, 0, ztop(0) - SINK)


def case(m, ks):
    def lp(inset, z=None, drop=0.0):
        r = max(7 - inset, 1.5)
        return geo.xy(
            geo.rrect(X1 - X0 - 2 * inset, REAR - FRONT - 2 * inset, r, 5, CX, CY),
            z if z is not None else (lambda x, y: ztop(y) - drop),
        )

    # two shells: the joint runs round the edge at half height
    side = [lp(3.5, 0.8), lp(1.2, 1.4), lp(0.4, 8.0), lp(1.1, 8.1), lp(1.1, 8.9), lp(0, 9.0)]
    ob = geo.loft("kcase", [*side, *(lp(i, None, a) for i, a in reversed(geo.edge_arc(4.0, 3)))], m["ivory"])
    geo.shade(ob, math.radians(32))
    for b in blocks(ks):
        if b[0].y > 80 and b[0].x < 350 and b[0].x > 288:  # the arrows stand in an opening of T shape
            geo.cut(ob, [kb.well([k for k in b if k.y < 95], 5.0, 60, 1.0, 1.6)], m["wellk"])
            b = [k for k in b if k.y > 95]
        geo.cut(ob, [kb.well(b, 5.0, 60, 1.0, 1.6)], m["wellk"])
    return ob


def keyboard(m, arts):
    ks = keys()
    kb.assign(ks, arts["keys"])
    sculpt = {0: (1.4, 7), 1: (1.2, 6), 2: (0.2, 2), 3: (0.0, -2), 4: (0.3, -5)}
    out = [
        case(m, ks),
        seat(
            kb.caps(
                "caps",
                ks,
                {"light": m["key"], "dark": m["keydark"]},
                arts["keys"]["white"],
                TOP,
                HIGH,
                0.9,
                sculpt,
                1.5,
                True,
                2,
                False,
                True,
            )
        ),
    ]
    n = geo.Vector((0, -(Z_REAR - Z_FRONT), REAR - FRONT)).normalized()
    up = geo.Vector((0, n.z, -n.y))
    for s, u in LEDS:
        rect, asp = arts[s]
        out.append(geo.decal("d_led", 4.4 * asp, 4.4, (u * U, 5.0, ztop(5.0) + 0.12), (1, 0, 0), up, m["decal"], rect))
        out += live.tag(
            "lamp_" + s[2:], geo.box("led", (4.6, 1.8, 1.0), (u * U, -1.6, ztop(-1.6) - 0.4), m["keyled"], 0.3, 1)
        )
    for x, y in ((X0 + 30, FRONT + 12), (X1 - 30, FRONT + 12), (X0 + 30, REAR - 16), (X1 - 30, REAR - 16)):
        out.append(geo.cylinder("kfoot", 6, 0, 2.5, "z", m["rubber"], (x, y), 14))
    out.append(geo.cylinder("kboot", 4.4, REAR - 3, REAR + 7, "y", m["cord"], (CORD[0], CORD[2]), 14, 0.8))
    return [geo.move(o, (-CX, -CY, 0)) for o in out]


def far(mat):
    def lp(i, z):
        return geo.xy(geo.rrect(X1 - X0 - 2 * i, REAR - FRONT - 2 * i, 6, 1, CX, CY), z)

    out = [geo.loft("f", [lp(1, 0.8), lp(0, 9), lp(0, lambda x, y: ztop(y))], mat)]
    for b in blocks(keys()):
        x0, x1, y0, y1 = (
            min(k.x for k in b),
            max(k.x + k.w for k in b),
            -max(k.y + k.h for k in b),
            -min(k.y for k in b),
        )
        a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        c = [(x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x1 - 3, y1 - 1.4), (x0 + 3, y1 - 1.4)]
        out.append(
            geo.loft("f", [geo.xy(a, lambda x, y: ztop(y) - 1), geo.xy(c, lambda x, y: ztop(y) + HIGH - SINK)], mat)
        )
    return [geo.move(o, (-CX, -CY, 0)) for o in out]


def din_plug(m, x, y, z):
    """Moulded 5-pin DIN plug: steel collar, round grip with three grooves, short relief. The cord leaves at y + 40."""
    s = [(7.6, 0.4), (7.9, 0.8)]
    for i in range(3):
        d = 5.0 + 4.6 * i
        s += [(7.9, d), (7.2, d + 0.3), (7.2, d + 1.6), (7.9, d + 1.9)]
    s += [(7.9, 22), (6.4, 25), (4.2, 28), (3.8, 40)]
    b = ports.turned("kplug", [(ports.circle(r, 24), y + d) for r, d in s], m["cord"], x, z, False, True)
    geo.shade(b, 0.6)
    return [
        b,
        ports.turned("kcollar", [(ports.circle(6.7, 24), y - 1.5), (ports.circle(6.7, 24), y + 0.6)], m["steel"], x, z),
    ]


def turned(x, y, at):
    """A place in the frame of the keyboard, the mouse or the display, on the desk."""
    a = math.radians(TURN)
    return at[0] + x * math.cos(a) - y * math.sin(a), at[1] + x * math.sin(a) + y * math.cos(a)


def cord(name, pts, r, mat, n):
    """A smooth lead that does not sink into the desk."""
    return geo.tube(name, [(p.x, p.y, max(p.z, r + 0.1)) for p in leads.path(pts, 20, 0.27)], r, mat, n, 1)


def cables(m):
    """The cords of keyboard and mouse run between the display and the tower to its rear, over the display's cable."""
    y0, b, cx = -rear.D / 2, REAR - CY, CORD[0] - CX

    def k(x, y, z):
        return (*turned(x, y, KEYS), z)

    def low(pts, r):
        return [(x, y, max(z + r + 0.1, r + 0.1)) for x, y, z in pts]

    # keyboard
    r, (px, py, pz) = 2.6, (rear.U(25.4), y0 + rear.D + 2.2, 218.0)
    out = din_plug(m, px, py, pz)
    d = leads.drop(px, py + 38, pz, 1, 0)
    out.append(cord("kcord", [k(cx, b + 5, CORD[2]), k(cx, b + 12, CORD[2] - 1), k(cx - 6, b + 20, 6), k(cx - 24, b + 25, 2.7), k(-200, b + 24, 2.7), (146, -70, 2.7), (138, 40, 2.7), (140, 190, 2.7),
                                    (144, 236, 7), (147, 264, 11.6), (151, 284, 6), *low(d[1:3], r), *d[3:]], r, m["cord"], 8))  # fmt: skip
    # mouse: first of the four serial ports
    r, (qx, qy, qz) = 2.1, (rear.V(97.4), y0 + rear.YL, 285.8)
    out += ports.dsub_plug(m, qx, qz, qy, 31, 14.5, 30, "mcord", 25.0, 4.5, 2.6, 6)
    e = leads.drop(qx, qy + 45, qz, 1, 32)
    t = mouse.CORD
    f = turned(0, 1, (0, 0))
    s = turned(t[0], t[1], MOUSE)
    out.append(cord("mcord", [(s[0] - 2 * f[0], s[1] - 2 * f[1], t[2]), (s[0] + 7 * f[0], s[1] + 7 * f[1], t[2] - 0.5), (s[0] + 17 * f[0] - 2, s[1] + 17 * f[1], t[2] - 4), (s[0] + 30 * f[0] - 12, s[1] + 30 * f[1], 2.2),
                                    k(205, b + 32, 2.2), k(60, b + 34, 2.2), k(-90, b + 34, 2.2), k(-205, b + 38, 2.2), (160, -50, 2.2), (150, 50, 2.2), (154, 190, 2.2), (161, 236, 7), (165, 264, 11.2), (166, 292, 6), (150, 318, 2.2),
                                    (112, 330, 2.2), *low(e[:3], r), *e[3:]], r, m["mcord"], 8))  # fmt: skip
    # display
    vx, vy, vz = rear.U(rear.VGA_U), y0 + rear.YR - 0.9, rear.SLOT0 - 6.3 - 20.32 * rear.VGA_SLOT
    out += leads.vga_plug(m, vx, vy, vz)
    g = vy + 49

    def w(x, y, z):  # from where the cable leaves the display; -151 as in mon_bebox
        return (*turned(mon.EXIT[0] + x, mon.EXIT[1] - 151 + y, SCREEN), z)

    ez = mon.EXIT[2]
    out.append(cord("vcable", [w(0, -3, ez), w(0, 9, ez - 0.6), w(0, 22, ez - 7), w(-1, 30, ez - 24), w(-4, 36, 38), w(-14, 40, 13), w(-36, 40, 4.4), (290, 272, 4.4), (220, 264, 4.4), (150, 264, 4.4),
                                     (100, 270, 4.4), (72, 281, 7), (56, 287, 24), (vx, g + 31, vz - 80), (vx, g + 31, vz - 42), (vx, g + 24, vz - 17), (vx, g + 11, vz - 4), (vx, g, vz)], 4.1, m["cable"], 10))  # fmt: skip
    return out


def build(m, arts):
    """(keyboard, mouse, cords) in the desk frame."""
    return (
        place(keyboard(m, arts), KEYS, TURN),
        place(mouse.mouse({**m, "mon": m["ivory"]}, arts), MOUSE, TURN),
        cables(m),
    )


def far_solids(m):
    return place(far(m["ivory"]), KEYS, TURN) + place(mouse.far(m["ivory"]), MOUSE, TURN)
