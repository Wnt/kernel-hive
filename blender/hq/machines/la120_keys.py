"""LA120 keyboard: black trapezoid panel with its plates, indicator lamps, 83 caps. Built flat (x, s up the slope, h off the panel)."""

import geo
import keyboard as kb

from commodore_live import named
from machines import la120_art as la
from machines import la120_case as case
from machines.apple_live import lamp, middle
from parts import mark


LAMPS = ("online", "local", "altset", "spare", "cts", "dsr", "setup", "paper")  # from the left; the fourth has no legend


def controls(upper, keyboard):
    """Placed objects. The clear cover hinges on its two tabs and drops towards the user, as in la120_open.py."""
    out = {"lamp_" + n: lamp("keyboard", named(keyboard, "led_" + n), "#ff2414") for n in (*LAMPS, "column")}
    clear = named(upper, "cover", "cover_edge", "cover_tab", "cover_rib")
    y, z = middle(named(upper, "cover_tab"))[1:]
    return out | {"lid_paper": {"of": "terminal", "parts": clear, "at": (0, y - 5.0, z - 5.0), "name": "Clear cover over the paper",
                                "open": {"axis": (1, 0, 0), "deg": 72, "move": (0, 0, 5), "time": 0.6}}}  # fmt: skip


def block(u0, u1, v0, v1):
    x0, s1 = la.place(u0, v0)
    x1, s0 = la.place(u1, v1)
    return x0, x1, s0, s1


# openings in the panel, key columns and rows as steps: one round the main keys, one round the keypad
MAIN = [(-2.0, -2.5), (-0.5, -2.5), (-0.5, -1.5), (9.0, -1.5), (9.0, -2.5), (13.0, -2.5), (13.0, -1.5), (14.0, -1.5), (14.0, -0.5), (13.5, -0.5),
        (13.5, 1.5), (13.25, 1.5), (13.25, 2.5), (9.5, 2.5), (9.5, 3.5), (0.5, 3.5), (0.5, 2.5), (-2.75, 2.5), (-2.75, 0.5), (-2.0, 0.5)]  # fmt: skip


def opening(pts, grow=0.8):
    p = [la.place(u, v) for u, v in pts]
    out = []
    n = len(p)
    for i, q in enumerate(p):  # every corner is square: push it out along both of its sides
        a, b = p[i - 1], p[(i + 1) % n]
        dx = dy = 0
        for e, f in ((a, q), (q, b)):
            if abs(e[0] - f[0]) < 0.01:
                dx = grow if f[1] < e[1] else -grow
            else:
                dy = grow if f[0] > e[0] else -grow
        out.append((q[0] + dx, q[1] + dy))
    return geo.prism("s", out, "z", -9, 9, None)


def panel(m, arts):
    ob = geo.loft("panel", [geo.xy(case.trapeze(0), -2.6), geo.xy(case.trapeze(0), -0.4), geo.xy(case.trapeze(-0.5), 0.0)], m["panel"])
    p = la.PAD_U
    geo.cut(ob, [opening(MAIN)], m["dark"])
    geo.cut(ob, [opening([(p - 0.5, -2.5), (p + 3.5, -2.5), (p + 3.5, 2.5), (p - 0.5, 2.5)])], m["dark"])
    w, h = la.PLATES["strip"]
    cx, cs = la.STRIP_X + w / 2, la.STRIP_S + h / 2
    geo.cut(ob, [geo.box("s", (w, h, 3), (cx, cs, -0.8), None, 0)], m["panel"])
    ax = ((1, 0, 0), (0, 1, 0))
    parts = [ob, mark(m, arts, "strip", h, (cx, cs, -0.72), *ax), mark(m, arts, "setup", la.PLATES["setup"][1], (-217.5, 80, 0.08), *ax),
             mark(m, arts, "badge", la.PLATES["badge"][1], (215.5, 140.2, 0.08), *ax)]  # fmt: skip
    for i, name in enumerate(LAMPS):  # 5 mm lamps behind the film of the strip: hardly seen while they are dark
        at = (la.LED_X + la.LED_PITCH * i, la.LED_S)
        parts.append(geo.cylinder("led_" + name, 2.5, -0.8, -0.66, "z", m["ledoff"], at, 16))
    for ds in (-1, 1):  # the figure 1 in the last place of the number display
        parts.append(geo.box("led_column", (0.45, 1.7, 0.1), (la.DIGIT_X + 0.95, la.DIGIT_S + ds * 0.95, -0.74), m["digitoff"], 0))
    parts.append(geo.box("keybed", (334, 122, 0.3), (0, 73, -2.9), m["dark"], 0))
    parts.append(geo.box("keybed", (84, 104, 0.3), (218, 82, -2.9), m["dark"], 0))
    return [case.tilt(o) for o in parts]


def keys(m, arts):
    ks, low = la.keys()
    kb.assign(ks, arts["keys"])
    white = arts["keys"]["white"]
    for k in low:
        k.rect = white
    sculpt = {-2: (1.6, 3), -1: (0.9, 1), 0: (0.2, -3), 1: (0.0, -6), 2: (0.2, -8), 3: (-1.0, -6)}
    mats = {"a": m["key"]}
    up = kb.caps("caps", ks, mats, white, la.TOPCUT, 13.0, 0.6, sculpt, 1.7, True, 2)
    down = kb.caps("caps_low", low, mats, white, (3.0, 5.0), 7.5, 0.4, sculpt, 1.0, False, 1, True, True)
    return [case.tilt(geo.move(o, (0, 0, -4))) for o in (up, down)]


def far(m):
    """The key field as three low slabs."""
    out = []
    p = la.PAD_U
    for u0, u1, v0, v1, h in ((-2.0, -0.5, -2.5, -1.5, 9), (9, 13, -2.5, -1.5, 9), (-2.0, 13.5, -1.5, 0.5, 8), (-2.75, 13.4, 0.5, 2.5, 8), (0.5, 9.5, 2.5, 3.5, 7),
                              (p - 0.5, p + 3.5, -2.5, 2.5, 8)):  # fmt: skip
        x0, x1, s0, s1 = block(u0, u1, v0, v1)
        out.append(case.tilt(geo.box("f", (x1 - x0, s1 - s0, h + 2), ((x0 + x1) / 2, (s0 + s1) / 2, -2), m["case"], 0)))
    return out
