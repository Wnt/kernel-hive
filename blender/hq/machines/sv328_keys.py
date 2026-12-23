"""Keyboard of the SV-328: 87 sculpted caps in two greys and the plain blocks between them, laid on the slope of the case."""

import math

import geo
import keyboard
import pipeline as pl
from machines import sv328_art as prints
from machines import sv328_case as case
from parts import mark

S0 = 134.6  # rear edge of the first row, up the slope
DEPTH, TALL = 5.2, 12.0  # foot of the caps below the slope, height of a cap
SCULPT = {0: (0.5, 4), 1: (0.3, 3), 2: (0, 1), 3: (0, 0), 3.5: (0, 0), 4: (0.2, -2), 4.5: (0.2, -1), 5: (0.3, -3)}


def tint(ob, uv):
    lay = pl.layer(ob.data, "art").data
    for d in lay:
        d.uv = uv[:2]
    return ob


def step(m, art, key, end, row, top):
    """Low half of a stepped key: its front and rear run on in the skirt of the cap
    it belongs to. `key` is the x where it dips into that skirt, `end` its free end."""
    y0, y1 = row * prints.U, (row + 1) * prints.U
    t = (top - 2) / (TALL - 2.9)

    def lp(x, front, back, z):
        return geo.xy(geo.rrect(abs(end - key) - x, y1 - y0 - front - back, 0.7, 2, (key + end) / 2 - math.copysign(x / 2, end - key), -(y0 + back + y1 - front) / 2), z)

    f, b = 0.65 + 2.75 * t, 0.65 + 1.15 * t
    ob = geo.loft("block", [lp(0.4, 0.5, 0.5, 0), lp(0.5, 0.65, 0.65, 2), lp(1.0, f, b, top - 0.4), lp(1.35, f + 0.35, b + 0.35, top)], m["step"], False)
    return tint(ob, art["tones"]["d"])


def block(m, art, x0, x1, y0, y1, top, tone="m", lean=0.8):
    """Plain block of the keyboard; y toward the typist from the rear of the first row."""
    def lp(i, z):
        return geo.xy(geo.rrect(x1 - x0 - 2 * i, y1 - y0 - 2 * i, 0.9, 2, (x0 + x1) / 2, -(y0 + y1) / 2), z)

    ob = geo.loft("block", [lp(0.4, 0), lp(lean, top - 0.7), lp(lean + 0.2, top - 0.2), lp(lean + 0.75, top)], m["step"], False)
    return tint(ob, art["tones"][tone])


def lamp(m, x, y, z, lit):
    """Small window: a sunk black slot, or the lit lamp behind it."""
    return [geo.box("lampedge", (5.3, 2.2, 0.12), (x, -y, z), m["void"], 0), geo.box("lamp", (5.0, 1.9, 0.12), (x, -y, z + 0.05), m["led" if lit else "ledoff"], 0)]


def board(m, arts):
    art, u = arts["keys"], prints.U
    dark, light = [], []
    for (row, x, w, h, _, tone), rect in zip(prints.keys(), art["rects"], strict=True):
        k = keyboard.Key(x, (row if row != 3.5 else 2.5) * u, w, h, (), "k", row, 0.75 if tone != "s" else 0)
        if row == 3.5:
            k.y = 134.6 - 58.5 - u / 2
        elif row == 4.5:
            k.y = 4 * u
        k.rect = rect
        (dark if tone == "d" else light).append(k)
    p = []
    for ks, tone in ((dark, "d"), (light, "l")):
        p.append(keyboard.caps("caps", ks, {"k": m["key"]}, art["tones"][tone], prints.TOP, TALL, 1.1, SCULPT, 2.7, True, 2, False))
    low = 6.4
    y = lambda s: S0 - s  # noqa: E731
    p.append(block(m, art, -14.2, 32.2, 0.2, u - 0.4, low))  # either side of STOP
    p.append(step(m, art, 87.6, 99.2, 0, low))  # beside DEL
    p.append(step(m, art, -176.0, -182.2, 1, low))  # beside ESC
    p.append(block(m, art, -182.2, -164.2, y(78.4), y(39.4), low))  # round CAPS LOCK
    p.append(step(m, art, 81.9, 98.4, 4, low))  # beside the right SHIFT
    p.append(block(m, art, -182.2, -135.8, 5 * u + 0.3, 6 * u - 0.3, 8.0))  # POWER ON
    p.append(block(m, art, 55.6, 105.6, 5 * u + 0.3, 6 * u - 0.3, 7.4, lean=0.4))
    p.append(block(m, art, 100.0, 105.6, 0.4, 5 * u + 4, 7.4, lean=0.4))
    p += lamp(m, -170.6, y(43.6), low, False) + lamp(m, -170.4, 5.5 * u, 8.0, True)
    p.append(mark(m, arts, "poweron", 6.0, (-152.1, -5.5 * u, 8.04), (1, 0, 0), (0, 1, 0)))
    p.append(geo.box("keybed", (372, 121, 1.2), (-0.5, -57.6, -1.3), m["soft"], 0))
    a = case.on_slope(0, S0, -DEPTH)
    for o in p:
        keyboard.tilt_onto(o, case.ANGLE, a.y, a.z)
    return p


def far(m, arts):
    """Six bars for the rows and one for the pad."""
    out = []
    art = arts["keys"]
    for x0, x1 in ((-182, 99), (107, 183)):
        o = tint(geo.box("f", (x1 - x0, 114, 9.5), ((x0 + x1) / 2, -57.2, 0), m["key"], 0), art["tones"]["d"])
        out.append(o)
    a = case.on_slope(0, S0, -DEPTH)
    for (row, x, w, h, _, _), rect in zip(prints.keys(), art["rects"], strict=True):
        y = {3.5: S0 - 58.5 - prints.U / 2, 4.5: 4 * prints.U}.get(row, row * prints.U)
        out.append(geo.decal("f", w - 4, h - 4, (x + w / 2, -(y + h / 2) + 0.8, 11.5), (1, 0, 0), (0, 1, 0), m["key"], rect))
    for o in out:
        keyboard.tilt_onto(o, case.ANGLE, a.y, a.z)
    return out
