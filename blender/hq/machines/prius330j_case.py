"""System unit of the FLORA Prius 330J: 78 x 300 x 321.6 mm standing on two flat wings.

Own frame: x 0 the middle, y 0 the front, rear +Y, z 0 the underside of the case (10 mm over the desk). Size, seams and the places
on the front from Hitachi's dimension drawing of the same case and from photos of the front. Sources: prius330j.sources.md.
"""

import math

import geo
import ports
from parts import mark

from machines import prius330j_live as live
from machines.dim8100_live import tag

W, D, H = 78.0, 321.6, 300.0
BEZEL = 29.5
JOIN = 18.0  # x where the cover meets the fixed side, on top and underneath
FOOT = 10.0
COLUMN = -16.8  # joint between the drive column and the rest of the front
CD = (-36.3, -19.3, 158.0, 289.0)
SLOT = (-32.4, -28.0, 18.5, 111.0)
JACKS = ((13.5, 49.0), (13.5, 36.5), (13.5, 24.0))
IRDA = (-11.8, -0.6, 17.5, 46.5)
POWER = (11.9, 264.1)
LAMPS = (("power", 6.0, 243.0, "power"), ("hd", 11.9, 222.0, "disk"), ("standby", 6.0, 202.0, "sleep"))
CANOPY = [57 + 15.7 * i for i in range(16)]  # y of the slots in the fixed side
T = 1.2


def b(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def pill(x0, x1, z0, z1, seg=6):
    return geo.rrect(x1 - x0, z1 - z0, (x1 - x0) / 2 - 0.01, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def shell(m, sign):
    """The removable cover (-1, on the left) or the fixed side with the slots (1): sheet folded over top and bottom."""
    x, j, r = sign * W / 2, JOIN + (0.25 if sign > 0 else -0.25), 1.8
    q = [(math.cos(math.pi / 8 * i), math.sin(math.pi / 8 * i)) for i in range(5)]
    c = [(x - sign * r + sign * r * a, H - r + r * s) for a, s in reversed(q)]
    n = [(x - sign * r + sign * (r - T) * a, H - r + (r - T) * s) for a, s in reversed(q)]
    out = [(j, H), *c, *[(p, H - z) for p, z in reversed(c)], (j, 0)]
    inner = [(j, H - T), *n, *[(p, H - z) for p, z in reversed(n)], (j, T)]
    ob = geo.prism("cover" if sign < 0 else "side", [*out, *reversed(inner)], "y", BEZEL + 0.5, D - 3.0, m["shell"])
    if sign > 0:
        tools = [b("c", x - 3, x + 3, y - 1.0, y + 1.0, z, z + 12.0, None) for y in CANOPY for z in (29.0, 259.0)]
        geo.cut(ob, tools, m["void"])
    return ob


def bezel(m, arts):
    k = m["shell"]

    def lp(i, y):
        return geo.xz(geo.rrect(W - 2 * i, H - 2 * i, max(3.0 - i, 0.4), 3, 0, H / 2), y)

    ob = geo.loft("bezel", [lp(2.9, 0), lp(1.5, 0.35), lp(0.45, 1.4), lp(0, 3.2), lp(0, BEZEL)], k)
    geo.shade(ob, math.radians(32))
    geo.cut(ob, [b("c", -W / 2 + 2.6, W / 2 - 2.6, 3.4, BEZEL + 5, 2.6, H - 2.6, None)], m["zinc"])
    x0, x1, z0, z1 = CD
    geo.cut(ob, [b("c", x0, x1, -2, 6, z0, z1, None)], m["dark"])
    x0, x1, z0, z1 = SLOT
    notch = geo.prism(
        "c",
        [(x1 - 1, 55), (x1 + 0.2, 55), (x1 + 1.7, 58), (x1 + 1.7, 73), (x1 + 0.2, 76), (x1 - 1, 76)],
        "y",
        -2,
        6,
        None,
    )
    geo.cut(ob, [b("c", x0, x1, -2, 6, z0, z1, None)], m["black"])
    geo.cut(ob, [notch], m["black"])
    geo.cut(ob, [b("c", -36.2, -32.0, -2, 6, 92.0, 104.6, None)], m["black"])
    geo.cut(ob, [b("c", -25.1, -23.2, -2, 6, 36.8, 41.0, None)], m["black"])
    geo.cut(ob, [b("c", COLUMN - 0.2, COLUMN + 0.2, -2, 0.7, -1, H + 1, None)], m["seam"])
    px, pz = POWER
    geo.cut(ob, [geo.cylinder("c", 8.8, -2, 6, "y", None, (px, pz), 40)], m["dark"])
    for x, z in JACKS:
        geo.cut(ob, [geo.cylinder("c", 4.0, -2, 6, "y", None, (x, z), 24)], m["black"])
    geo.cut(ob, [geo.prism("c", pill(*IRDA), "y", -2, 6, None)], m["black"])
    for _, x, z, _ in LAMPS:  # shallow cone round the lamp
        cone = geo.loft(
            "c",
            [geo.xz(ports.circle(r, 24, x, z), y) for r, y in ((4.6, -0.7), (3.7, 0.0), (1.25, 2.1), (1.25, 6))],
            None,
        )
        geo.cut(ob, [cone], k)
    out = [ob]
    # what sits in the front
    ring = [
        geo.xz(ports.circle(r, 40, px, pz), y) for r, y in ((8.4, 5), (8.4, 0.35), (7.9, -0.15), (5, -0.4), (1.5, -0.5))
    ]
    button = geo.loft("power", ring, k, False, True)
    out += tag("button_power", button, mark(m, arts, "power", 4.0, (px, -0.62, pz)))
    out.append(
        geo.prism("irda", pill(IRDA[0] + 0.3, IRDA[1] - 0.3, IRDA[2] + 0.3, IRDA[3] - 0.3), "y", 0.5, 3.2, m["irda"])
    )
    for x, z in JACKS:
        rim = [
            (ports.circle(3.8, 20), 0.8),
            (ports.circle(2.2, 20), 0.6),
            (ports.circle(1.8, 20), 1.0),
            (ports.circle(1.8, 20), 12),
        ]
        jk = geo.loft("jackface", [geo.xz(ports.at(p, x, z), y) for p, y in rim], m["black"], False, True)
        out.append(jk)
    for name, x, z, s in LAMPS:
        out += tag("lamp_" + name, geo.cylinder("lens", 1.2, 1.7, 4.5, "y", m["lamp"], (x, z), 14, 0))
        out.append(mark(m, arts, s, 3.4, (x - 13.2, -0.06, z)))
    out.append(mark(m, arts, "hitachi", 4.3, (9.9, -0.06, 283.6)))
    # two rows of fine holes along the right side, clips in the corners
    out.append(mark(m, arts, "perf", 14.0, (W / 2 + 0.06, 16.4, 152.0), (0, 0, 1), (0, -1, 0)))
    for z in (8.0, H - 8.0):
        out.append(geo.cylinder("clip", 1.0, W / 2 - 0.4, W / 2 + 0.05, "x", m["seam"], (5.6, z), 8))
    out += tag("button_fd0", b("fdeject", -35.8, -32.6, -1.0, 3, 92.6, 104.0, m["dark"], 0.4))
    out += tag("lamp_fd0", b("fdlamp", -24.9, -23.4, 0.5, 3, 37.1, 40.7, m["lamp"]))
    return out + live.cd_drawer(m, arts, CD) + live.floppy(m, SLOT)


def stand(m):
    """Two wings under the case, 122.1 mm over all, their ends cut back."""
    out = []
    y0, y1 = BEZEL + 15.6, BEZEL + 269.6
    for s in (-1, 1):

        def lp(i, z_in, z_out, s=s):
            pts = [
                (11.1 + i, y0 + i),
                (39 - 1, y0 + i),
                (61.05 - i, y0 + 5.5 + i * 0.4),
                (61.05 - i, y1 - 5.5 - i * 0.4),
                (38, y1 - i),
                (11.1 + i, y1 - i),
            ]
            z = [z_in, z_in, z_out, z_out, z_in, z_in]
            v = [geo.Vector((s * x, y, h)) for (x, y), h in zip(pts, z, strict=True)]
            return v if s > 0 else v[::-1]

        wing = geo.loft("wing", [lp(1.0, 0.0, 0.0), lp(0, 0.8, 0.8), lp(0, 6.6, 1.8), lp(0.8, 7.4, 2.4)], m["slate"])
        out.append(wing)
        out.append(b("riser", *sorted((s * 12, s * 38)), y0 + 3, y1 - 3, 7.0, FOOT + 0.2, m["dark"]))
    for y in (y0 + 14, y1 - 26):  # joins the two halves
        out.append(b("bridge", -12, 12, y, y + 12, 2.0, 7.0, m["slate"]))
    for p in out:
        geo.move(p, (0, 0, -FOOT))
    return out


def core(m):
    """Dark filling behind the slots and seams of the closed model, hollow where the drives open."""
    x = W / 2 - T - 0.6
    ob = b("fill_core", -x, x, BEZEL - 2, D - 4, T + 0.5, H - T - 0.5, m["void"])
    x0, x1, z0, z1 = CD
    geo.cut(ob, [b("c", -x - 2, x1 + 2.2, 0, 160, z0 - 2.2, z1 + 2.2, None)], m["void"])
    x0, x1, z0, z1 = SLOT
    geo.cut(ob, [b("c", x0 - 2.2, x1 + 3.6, 0, 110, z0 - 2.2, z1 + 2.2, None)], m["void"])
    return ob


def far(k, dark):
    box = geo.xz
    body = geo.loft(
        "f",
        [
            box(geo.rrect(W - 5.8, H - 5.8, 0.6, 1, 0, H / 2), 0),
            box(geo.rrect(W, H, 2.4, 1, 0, H / 2), 3),
            box(geo.rrect(W, H, 2.4, 1, 0, H / 2), D),
        ],
        k,
    )
    x0, x1, z0, z1 = SLOT
    geo.cut(body, [b("c", x0, x1, -1, 5, z0, z1, None)], dark)
    y0, y1 = BEZEL + 15.6, BEZEL + 269.6
    out = [body]
    for s in (-1, 1):
        out.append(b("f", *sorted((s * 12, s * 38)), y0 + 3, y1 - 3, -FOOT, 1, k))
        out.append(
            geo.prism(
                "f",
                [(s * 11.1, -FOOT), (s * 61, -FOOT), (s * 61, -FOOT + 2), (s * 38, -FOOT + 7), (s * 11.1, -FOOT + 7)][
                    ::s
                ],
                "y",
                y0,
                y1,
                k,
            )
        )
    return out


__all__ = ["BEZEL", "CD", "D", "FOOT", "H", "JOIN", "SLOT", "T", "W", "b", "bezel", "core", "far", "shell", "stand"]
