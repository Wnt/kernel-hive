"""The 540's desk set: slate 104-key USB keyboard with a mouse socket in its right side, and SGI's oval three-button mouse.

Read off the product guide's photos and figure 1-5 of the owner's guide; both shapes are close to the granite set of the O2 (sgi540.sources.md)."""

import math

import geo
import keyboard as kb
import ports
import sgi_input
from sgi_art import TOPCUT

from machines.sgi540_keys_art import layout
from machines.sgi540_kit import outward

W, FRONT, BACK = 456.0, -84.0, 84.0
SLOPE, ZC = 6.5, 27.0
YC = FRONT + 20.0 + 5 * kb.U
SOCKET = (W / 2 - 1.5, 62.0, 13.0)  # mouse socket in the right side


def top(y):
    return ZC + (y - YC) * math.tan(math.radians(SLOPE))


def plan(d):
    """Outline: straight front, the rear edge bowed, its corners cut."""
    f, r, w = FRONT + d, BACK - d, W / 2 - d
    back = [(w - 26, r - 5), (150, r - 1.6), (75, r), (0, r + 0.5), (-75, r), (-150, r - 1.6), (-w + 26, r - 5)]
    return [
        *geo.rrect(2 * w, 20, 5, 3, 0, f + 10)[:4],
        (w, 0),
        (w, r - 34),
        *back,
        (-w, r - 34),
        (-w, 0),
        *geo.rrect(2 * w, 20, 5, 3, 0, f + 10)[-4:],
    ]


def case(m):
    loops = [geo.xy(plan(d), z) for d, z in ((3, 1.6), (0.6, 3.0), (0, 5.4))]
    loops.append(geo.xy(plan(0), lambda x, y: top(y) - 4.6 + (1.0 if y > 40 else 0)))
    loops.append(geo.xy(plan(1.2), lambda x, y: top(y) - 1.4))
    loops.append(geo.xy(plan(4.5), lambda x, y: top(y)))
    ob = geo.loft("kbcase", loops, m["kbd"])
    outward(ob)
    geo.shade(ob, math.radians(35))
    return ob


def keyboard(m, arts):
    keys = layout()
    kb.assign(keys, arts["keys"])
    for k in keys:
        k.x -= 22.5 * kb.U / 2
    body = case(m)
    groups = {}
    for k in keys:
        u = (k.x + k.w / 2) / kb.U + 11.25
        gx = 0 if u < 15.1 else 1 if u < 18.4 else 2
        g = (gx, 0)
        if k.y < 0:
            g = (gx, 1, 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
        elif gx == 1:
            g = (gx, 0, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -8, 20, 0.6), SLOPE, YC, ZC)], m["kwell"])
    caps = kb.caps(
        "caps",
        keys,
        {"a": m["key"], "m": m["key"]},
        arts["keys"]["white"],
        TOPCUT,
        9.6,
        0.9,
        fine=True,
        seg=2,
        plain=True,
    )
    geo.move(caps, (0, 0, -3.0))
    kb.tilt_onto(caps, SLOPE, YC, ZC)
    parts = [body, caps]
    up = (0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE)))
    y = YC + 1.14 * kb.U
    x0 = 20.5 * kb.U - 11.25 * kb.U

    def on(name, x, yy, h):
        rect, asp = arts[name]
        parts.append(geo.decal("d_" + name, h * asp, h, (x, yy, top(yy) + 0.1), (1, 0, 0), up, m["decal"], rect))

    on("keyword", x0 + 6, y + 9, 5.1)
    for i, n in enumerate(("num", "caps", "scroll")):
        x = x0 - 16 + 16 * i
        on("l_" + n, x, y + 1.2, 3.6)
        lens = geo.box("klamp", (4.4, 2.0, 0.7), (x, y - 5, top(y - 5) - 0.2), m["lampoff"], 0.25, 1)
        lens["control"] = "lamp_" + n
        parts.append(lens)
    sx, sy, sz = SOCKET
    ring = ports.turned(
        "kbsock",
        [
            (ports.circle(6.4, 14), -1),
            (ports.circle(6.4, 14), 1.2),
            (ports.circle(5.0, 14), 1.2),
            (ports.circle(5.0, 14), -0.8),
        ],
        m["black"],
    )
    parts.append(geo.move(ring, (sx + 1.2, sy, sz), (0, 0, -90)))
    for x in (-1, 1):
        parts.append(geo.box("kfoot", (24, 6, 1.8), (x * 180, FRONT + 14, 0), m["blk"], 0))
        parts.append(geo.box("kfoot", (22, 8, 1.8), (x * 165, BACK - 24, 0), m["blk"], 0.4, 1))
    return parts


def mouse(m, arts):
    return sgi_input.mouse({**m, "gran": m["kbd"]}, arts)


def far(m):
    prof = [
        (FRONT, 2),
        (FRONT, top(FRONT) - 3),
        (FRONT + 5, top(FRONT)),
        (BACK - 5, top(BACK - 5)),
        (BACK, top(BACK) - 5),
        (BACK, 2),
    ]
    out = [geo.loft("f", [geo.yz(prof, x) for x in (-W / 2, W / 2)], m["kbd"])]
    a, b = FRONT + 22, BACK - 20
    out.append(geo.hull("f", [(-213, a, top(a) - 1), (213, a, top(a) - 1), (213, b, top(b) - 1), (-213, b, top(b) - 1)],
                        [(-211, a + 2, top(a) + 7), (211, a + 2, top(a) + 7), (211, b - 2, top(b) + 7), (-211, b - 2, top(b) + 7)], m["key"]))  # fmt: skip
    return out


def far_mouse(m):
    rings = [geo.xy(sgi_input.outline(63 * q, 112 * q), z) for q, z in ((1, 1), (1, 15), (0.86, 28), (0.45, 34))]
    return [geo.loft("f", [r[::4] for r in rings], m["kbd"])]
