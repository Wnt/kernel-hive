"""Desk mates of the Deskpro 386s/20: the green-button Microsoft Mouse, its plug, and the cords.

Mouse frame: middle at 0, 0; buttons to the rear (+y), z 0 the desk. Sources: deskpro386.sources.md.
"""

import math

import geo
import ports

from machines import deskpro386_kbd as kbd
from machines import deskpro386_monitor as mon
from machines import deskpro386_rear as rear


def outline(d, n=9):
    """The mouse from above, drawn in by d: sides that bulge a little, the palm end (front) one full curve."""
    half = []
    for i in range(n):  # from the button end along the side
        t = i / (n - 1)
        half.append((27 + 6 * t + 1.7 * math.sin(math.pi * t), 54 - 80 * t))
    for i in range(1, 13):  # palm
        a = math.pi / 2 * i / 12
        half.append((33 * math.cos(a) ** 0.74, -26 - 26 * math.sin(a) ** 0.74))
    pts = half + [(-x, y) for x, y in half[-2::-1]]
    out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        out.append((p[0] + (b[1] - a[1]) / ln * d, p[1] - (b[0] - a[0]) / ln * d))
    return out


def crown(y):
    return 29.0 + (y + 52) * 0.05


def mouse(m, arts):
    """A block with one curved palm end, its button end cut off by a flat slope that meets the top in a crisp crease."""

    def lp(d, z):
        return geo.xy(outline(d), z)

    def top(d, a):
        return [geo.Vector((x, y, crown(y) - a)) for x, y in outline(d)]

    ob = geo.loft(
        "mouse",
        [lp(1.2, 0.5), lp(0.3, 1.6), lp(0, 4), *[top(3.6 + i, a) for i, a in reversed(geo.edge_arc(2.4, 4))]],
        m["mscase"],
    )
    a, b = geo.Vector((0, 30.0, crown(30))), geo.Vector((0, 52.6, 3.0))
    run, mid = (a - b).normalized(), a.lerp(b, 0.47)
    n = geo.Vector((0, -run.z, run.y))
    n = n if n.y > 0 else -n
    q = [a + run * 14, b - run * 14, b - run * 14 + n * 50, a + run * 14 + n * 50]
    geo.cut(ob, [geo.prism("s", [(p.y, p.z) for p in q], "x", -60, 60, None)], m["mscase"])
    geo.bevel(ob, 0.7, 2, 38)
    geo.shade(ob, math.radians(32))
    out = [ob]
    for s in (-1, 1):

        def lay(w, h, r, up, s=s):
            return [mid + geo.Vector((s * 9.4 + x, 0, 0)) + run * y + n * up for x, y in geo.rrect(w, h, r, 5)]

        out.append(
            geo.loft(
                "button",
                [
                    lay(11.8 - 2 * i, 20.5 - 2 * i, 2.8 - i * 0.6, h)
                    for i, h in ((0, -2), (0, 1.3), (0.4, 2.0), (1.1, 2.4), (2.2, 2.55))
                ],
                m["msgreen"],
                False,
                True,
            )
        )
        out.append(geo.loft("bgap", [lay(12.7, 21.4, 3.2, h) for h in (-1, 0.1)], m["void"], False, True))
    rect, asp = arts["ms"]
    out.append(
        geo.decal("sign", 21, 21 / asp, (-9, -33.5, crown(-33.5) + 0.08), (1, 0, 0), (0, 1, 0.05), m["decal"], rect)
    )
    hole = [geo.Vector((x, 0, 0)) + b + run * (5.2 + y) + n * 0.12 for x, y in ports.circle(3.0, 20)]
    out.append(geo.loft("chole", [[p - n for p in hole], hole], m["void"], False, True))
    return out


CORD = (0.0, 49.4, 7.2)  # where the mouse's cord comes straight out of its hole


def sleeve(m, mat, x, z, y0, y1, d0, d1, ribs):
    """Round ribbed strain relief."""
    st, step = [], (y1 - y0) / ribs
    for i in range(ribs):
        r, y = (d0 + (d1 - d0) * i / ribs) / 2, y0 + i * step
        st += [
            (ports.circle(r, 16), y),
            (ports.circle(r, 16), y + step * 0.62),
            (ports.circle(r - 0.9, 16), y + step * 0.66),
            (ports.circle(r - 0.9, 16), y + step),
        ]
    ob = ports.turned("relief", st, m[mat], x, z, False, True)
    geo.shade(ob, math.radians(40))
    return ob


def body(m, name, mat, x, z, st):
    """Moulded plug body with round corners: (width, height, radius, y) stations."""
    ob = geo.loft(name, [geo.xz(geo.rrect(w, h, r, 5, x, z), y) for w, h, r, y in st], m[mat])
    geo.shade(ob, math.radians(38))
    return ob


def ps2_plug(m, x, z, y):
    """Cord leaves at y + 30."""
    st = [
        (10.4, 10.4, 5.19, y),
        (10.4, 10.4, 5.19, y + 3.5),
        (12.4, 11.4, 4, y + 4.1),
        (12.4, 11.4, 4, y + 20),
        (10.6, 9.8, 4, y + 21),
    ]
    return [body(m, "mdplug", "cord", x, z, st), sleeve(m, "cord", x, z, y + 20.8, y + 30, 8, 6.4, 3)]


def video_plug(m, x, z, y):
    """Cord leaves at y + 54."""
    out = [
        body(
            m,
            "dplug",
            "cable",
            x,
            z,
            [(30, 14, 1.6, y + 5.6), (31, 15, 2.2, y + 6.4), (31, 15, 2.2, y + 35.5), (28, 13, 3, y + 38)],
        )
    ]
    out += [
        sleeve(m, "cable", x, z, y + 37.5, y + 54, 12.4, 9.4, 4),
        geo.box("dnose", (15.2, 5.6, 7.0), (x, y + 2.9, z - 3.5), m["steel"], 0.6, 1),
    ]
    for s in (-1, 1):
        t = [(ports.circle(r, 16), y + d) for r, d in ((2.4, 37), (2.4, 49.4), (1.8, 50))]
        out.append(ports.turned("dthumb", t, m["cable"], x + s * 12.5, z, False, True))
    return out


def mouse_plug(m, x, y, z):
    """The mouse's flat DB-25 hood on a slim DB-25 to DE-9 adapter, long enough to hold the hood behind the video plug. Cord leaves at y + 113."""
    s = [
        (30, 12.4, 2, y + 5.8),
        (31, 13, 2.4, y + 6.6),
        (31, 13, 2.4, y + 55),
        (53, 14, 2.4, y + 64),
        (53, 14, 2.4, y + 68),
    ]
    nose = geo.box("dnose", (15.2, 5.8, 7), (x, y + 3, z - 3.5), m["steel"], 0.6, 1)
    rim = geo.box("dnose", (53, 2.4, 12.4), (x, y + 69.2, z - 6.2), m["steel"], 0.6, 1)
    hood = [
        (53.2, 14.2, 1.6, y + 70.4),
        (54, 15, 2, y + 71),
        (54, 15, 2, y + 103),
        (54, 12, 2, y + 112),
        (52.6, 10.6, 1.6, y + 113),
    ]
    return [body(m, "adapter", "hood", x, z, s), nose, rim, body(m, "mshood", "mscase", x, z, hood)]


def cords(m, u, mp, kp, sp):
    """u, mp, kp, sp: places of the unit, monitor, keyboard and mouse on the desk. Returns (keyboard's, mouse's, display's)."""
    out, tail = [], []

    def at(name):
        cu, cz = rear.CONNECTORS[name]
        return u[0] - cu, u[1] + rear.PORTY, u[2] + cz

    # keyboard: straight cord round the right side of the unit
    x, y, z = at("keyboard")
    out += ps2_plug(m, x, z, y + 1.6)
    e = y + 1.6 + 30
    sx, sy = kp[0] + kbd.CORD[0], kp[1] + kbd.CORD[1]
    side = u[0] + 200.5 + 16
    out.append(geo.tube("cord", [(sx, sy - 6, 14), (sx, sy + 5, 12), (sx + 40, sy + 13, 3), (side - 80, sy + 15, 3), (side - 10, sy + 26, 3), (side + 2, u[1] + 40, 3), (side + 4, u[1] + 200, 3),
                                 (side + 2, u[1] + 380, 3), (side - 24, u[1] + 440, 3), (x + 40, u[1] + 458, 3), (x + 5, e + 34, 8), (x, e + 12, z - 3), (x, e - 1, z)], 2.4, m["cord"], 10, 5))  # fmt: skip
    # video: thick dark cable down from the display
    x, y, z = at("vga")
    video = video_plug(m, x, z, y)
    ex, ey, ez = (p + q for p, q in zip(mon.EXIT, mp, strict=True))
    e = y + 54
    video.append(geo.tube("video", [(ex, ey - 2, ez), (ex, ey + 14, ez - 2), (ex + 8, ey + 40, ez - 34), (ex + 14, ey + 62, 90), (ex + 6, ey + 88, 22), (ex - 26, ey + 104, 5), 
                                  (x + 34, e + 78, 5), (x + 9, e + 58, 6), (x + 1, e + 30, z - 6), (x, e + 10, z - 1), (x, e - 1, z)], 4.2, m["cable"], 12, 6))  # fmt: skip
    # mouse
    x, y, z = at("serial")
    tail += mouse_plug(m, x, y, z)
    e = y + 113
    s = sp[0] + CORD[0], sp[1] + CORD[1], CORD[2]
    side += 14
    tail.append(geo.tube("mscord", [(s[0], s[1] - 4, s[2] + 0.4), (s[0], s[1] + 9, s[2] - 0.6), (s[0] + 5, s[1] + 56, 2.4), (s[0] - 14, s[1] + 110, 2.4), (side + 8, s[1] + 190, 2.4), (side + 6, u[1] + 320, 2.4),
                                   (side - 4, u[1] + 460, 2.4), (side - 50, e + 58, 2.4), (x + 76, e + 78, 2.4), (x + 14, e + 50, 5), (x, e + 14, z - 3), (x, e - 1, z)], 2.0, m["mscord"], 10, 5))  # fmt: skip
    return out, tail, video


def far(mat):
    def half(d, z):
        p = outline(d, 3)
        return p[:3] + p[6:23:4] + p[-3:]

    lps = [
        [(x, min(y, e), z if z < 9 else crown(min(y, e))) for x, y in half(d, z)]
        for d, z, e in ((0, 0.5, 53), (3.6, 30, 30), (5, 30, 30))
    ]
    return [geo.loft("f", [[geo.Vector(p) for p in lp] for lp in lps], mat, False)]
