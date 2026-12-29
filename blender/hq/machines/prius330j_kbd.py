"""Hitachi's 109-key Japanese keyboard, in its own frame: z 0 the desk, the user at -Y, x 0 the middle.

The hollow side profile, the groups of keys, the short space bar and the legends on the front of four keys are read off the
maker's pictures; the size follows from the key pitch. The legends on top follow the Japanese OADG 109 layout.
Sources: prius330j.sources.md.
"""

import math

import geo
import keyboard as kb
from parts import mark

from machines.dim8100_live import tag

U = kb.U
W, D = 454.0, 150.0
KX, KY = -217.2, 60.5  # left edge of the keys, rear edge of the function row
MAIN = 1.45  # rows between the top of the function row and the top of the number row
PAD, SIDE = 18.8, 15.4
SINK = 6.0
F = -D / 2
CORD = (150.0, D / 2, 15.0)


def ztop(y):
    """Hollow top: nearly level at the front, steep behind."""
    t = y - F
    return 17.0 + 0.05 * t + 0.00075 * t * t


def keys():
    """(keys, clusters for the wells, {key number: legend on its front})."""
    from machines import prius330j_art as pa

    caps, wells, fronts = [], [], {}

    def run(x, y, spec, row, front=None):
        for ent in spec:
            ent = (ent,) if isinstance(ent, str) else ent
            s, w, h, notch = (*ent, *(1, 1, None)[len(ent) - 1 :])
            if front and s in front:
                fronts[len(caps)] = front[s]
            caps.append(
                kb.Key(x * U, y * U, w * U, h * U, pa.legend(s) if s else (), "k", row, 0.7 if s else 0.0, notch)
            )
            x += w

    def group(start):
        wells.append(caps[start:])

    for x, spec in (
        (0, ["Esc"]),
        (1.9, ["F1", "F2", "F3", "F4"]),
        (6.4, ["F5", "F6", "F7", "F8"]),
        (10.9, ["F9", "F10", "F11", "F12"]),
        (SIDE, ["Print\nScreen", "Scroll\nLock", "Pause"]),
    ):
        n = len(caps)
        run(x, 0, spec, 0, {"Print\nScreen": "f_sys", "Pause": "f_brk"})
        group(n)
    r, n = MAIN, len(caps)
    run(0, r, pa.ROW1, 1)
    run(0, r + 1, [("Tab", 1.5), *pa.ROW2, ("ENTER", 1.5, 2, (0.25 * U, U, "bl"))], 2)
    run(0, r + 2, [("CAPS", 1.75), *pa.ROW3], 3)
    run(0, r + 3, [("Shift", 2.25), *pa.ROW4, ("Shift", 1.75)], 4)
    run(0, r + 4, [("Ctrl", 1.5), "WIN", ("Alt", 1.25), ("j:無変換", 1.5), ("", 2.5), ("j:前候補\n変換", 1.5), ("j:カタカナ\nひらがな", 1), "Alt", "WIN", "MENU", ("Ctrl", 1.75)], 4,
        {"j:前候補\n変換": "f_all", "j:カタカナ\nひらがな": "f_roma"})  # fmt: skip
    group(n)
    n = len(caps)
    run(SIDE, r, ["Insert", "Home", "Page\nUp"], 1)
    run(SIDE, r + 1, ["Delete", "End", "Page\nDown"], 2)
    group(n)
    n = len(caps)
    run(SIDE + 1, r + 3, ["a:u"], 4)
    group(n)
    n = len(caps)
    run(SIDE, r + 4, ["a:l", "a:d", "a:r"], 4)
    group(n)
    n = len(caps)
    run(PAD, r, ["Num\nLock", "n:/", "n:*", "n:-"], 1)
    run(PAD, r + 1, ["n:7|Home", "n:8|u", "n:9|PgUp", ("n:+", 1, 2)], 2)
    run(PAD, r + 2, ["n:4|l", "n:5|", "n:6|r"], 3)
    run(PAD, r + 3, ["n:1|End", "n:2|d", "n:3|PgDn", ("Enter", 1, 2)], 4)
    run(PAD, r + 4, [("n:0|Ins", 2), "n:.|Del"], 4)
    group(n)
    return caps, wells, fronts


def bend(ob, sink=0.0):
    """Lay an object built on the flat key plane (z 0) onto the hollow top."""
    geo.move(ob, (KX, KY, 0))
    for v in ob.data.vertices:
        v.co.z += ztop(v.co.y) - sink
    return ob


def shell(m):
    n = 12
    ys = [F + 1.2 + (D - 4.2) * i / n for i in range(n + 1)]
    top = [(y, ztop(y)) for y in ys]
    z1 = ztop(D / 2)
    # rear edge falls to the desk behind; the underside is arched between the front edge and the rear block
    side = [
        *top,
        (D / 2 - 0.8, z1 - 1.6),
        (D / 2, z1 - 4),
        (D / 2, 8.0),
        (D / 2 - 2.0, 5.5),
        (28, 5.5),
        (10, 6.5),
        (F + 14, 4.6),
        (F + 0.4, 4.6),
        (F, 6.0),
        (F, ztop(F) - 1.6),
    ]
    ob = geo.prism("kshell", side, "x", -W / 2, W / 2, m["pale"], 1.1, 2)
    low = [(F + 2.2, 1.6), (F + 2.2, 7), (D / 2 - 3, 7), (D / 2 - 3, 2.2), (34, 2.2), (22, 5.0), (F + 22, 3.4)]
    return ob, geo.prism("kbase", low, "x", -W / 2 + 2, W / 2 - 2, m["pale"])


def keyboard(m, arts):
    top, low = shell(m)
    caps, wells, fronts = keys()
    kb.assign(caps, arts["keys"])
    for w in wells:
        tool = kb.well(w, 0, 1, 0.9, 1.4)
        geo.move(tool, (KX, KY, 0))
        for v in tool.data.vertices:
            v.co.z = 60.0 if v.co.z > 0.5 else 8.0
        geo.cut(top, [tool], m["kwell"])
    white = arts["keys"]["white"]
    sculpt = {0: (0.6, 1), 1: (0.3, 0), 2: (0.0, 0), 3: (0.0, 0), 4: (0.4, 0)}
    from machines.prius330j_art import TOP

    out = [
        top,
        low,
        bend(kb.caps("caps", caps, {"k": m["key"]}, white, TOP, 12.4, 0.9, sculpt, 1.3, False, 1, False), SINK),
    ]
    lean = lambda y: (0, 1, (ztop(y + 1) - ztop(y - 1)) / 2)  # noqa: E731
    for i, name in fronts.items():  # printed on the sloping front of the cap
        k = caps[i]
        y0, y1 = KY - k.y - k.h + 0.5, KY - k.y - k.h + TOP[1] / 2 + 0.9
        x = KX + k.x + k.w / 2
        a, b = geo.Vector((x, y0, ztop(y0) - SINK)), geo.Vector((x, y1, ztop(y1) - SINK + 12.0))
        up = (b - a).normalized()
        c = a.lerp(b, 0.72)
        out.append(mark(m, arts, name, 2.7, c + geo.Vector((0, -up.z, up.y)) * 0.12, up=up))
    x0 = KX + PAD * U
    y = KY - 0.42 * U
    out.append(mark(m, arts, "hitachi", 3.5, (x0 + 2.0 * U, y + 3, ztop(y + 3) + 0.12), up=lean(y)))
    for i, name in enumerate(("num", "caps", "scroll")):
        x, q = x0 + (0.62 + 1.38 * i) * U, KY - 0.98 * U
        lens = geo.box("kled", (4.2, 1.7, 1.3), (0, 0, -0.9), m["kledoff"], 0.3, 1)
        out += tag("lamp_" + name, geo.move(lens, (x, q, ztop(q)), (math.degrees(math.atan(lean(q)[2])), 0, 0)))
        out.append(mark(m, arts, "l_" + name, 2.1, (x, q + 3.2, ztop(q + 3.2) + 0.1), up=lean(q)))
    for s in (-1, 1):
        for y, z in ((F + 9, 0.0), (D / 2 - 14, 0.0)):
            out.append(geo.box("kfoot", (22, 9, 3.6), (s * 186, y, z), m["rubber"], 0))
    x, y, z = CORD
    ring = [
        geo.xz([(x + r * math.cos(math.tau * i / 12), z + r * math.sin(math.tau * i / 12)) for i in range(12)], y + d)
        for r, d in ((4.0, -1.5), (4.0, 1.0), (3.0, 1.5), (2.5, 10))
    ]
    out.append(geo.loft("kboot", ring, m["cable"], False, True))
    return out


def far(k):
    ys = [F, F + 50, F + 100, D / 2 - 3]
    out = [geo.prism("f", [*((y, ztop(y) - 0.4) for y in ys), (D / 2, 30), (D / 2, 1), (F, 3)], "x", -W / 2, W / 2, k)]
    top = KY - MAIN * U
    for x0, x1, y0, y1 in (
        (0, 15, top - 5 * U, top),
        (SIDE, SIDE + 3, top - 2 * U, top),
        (SIDE, SIDE + 3, top - 5 * U, top - 3 * U),
        (PAD, PAD + 4, top - 5 * U, top),
        (0, 1, KY - U, KY),
        (1.9, 14.9, KY - U, KY),
        (SIDE, SIDE + 3, KY - U, KY),
    ):
        n = 3 if y1 - y0 > 30 else 1
        line = [(y0 + 2 + (y1 - y0 - 4) * i / n, ztop(y0 + (y1 - y0) * i / n) + 6.8) for i in range(n + 1)]
        out.append(geo.prism("f", [(y0, ztop(y0) - 1), *line, (y1, ztop(y1) - 1)], "x", KX + x0 * U, KX + x1 * U, k))
    return out


__all__ = ["CORD", "far", "keyboard", "keys"]
