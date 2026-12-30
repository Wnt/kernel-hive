"""Tilt and swivel stand of the Apple Multiple Scan 20 Display, and its two leads."""

import math

import geo
import ports
from commodore import plate
from parts import mark

from machines.mon_ms20.rear import INLET, LEAD, PANEL

FOOT, Y0, Y1, BULGE = 312.0, -213.0, 121.0, 11.0  # width, front corners, rear edge, how far the front edge bows out
SWIVEL = -89.0
# DA-15 socket of the computer's video card in this display's frame (layout of the pm9500 set): its middle and the bracket's plane
HOST, SCREWS = (-383.9, 137.25, 128.0), 33.32


def plan(inset, z, seg=3, n=7):
    w, d = FOOT - 2 * inset, Y1 - Y0 - 2 * inset
    out = []
    for x, y in geo.rrect_n(w, d, max(2.5, 7 - inset * 0.3), seg, n, 0, (Y0 + Y1) / 2):
        if y < 0:
            y -= BULGE * max(0.0, 1 - (2 * x / w) ** 2)
        out.append((x, y))
    return geo.xy(out, z)


def disc(r, z, n):
    return [(r * math.cos(math.tau * i / n), SWIVEL + r * math.sin(math.tau * i / n), z) for i in range(n)]


BOWL = ((66, 36), (74, 38), (84, 45), (92, 55), (106, 74), (128, 106))


def stand(m, arts):
    g = m["paint"]
    base = geo.loft(
        "base",
        [
            plan(i, z)
            for i, z in (
                (1.2, 0.8),
                (0, 2.0),
                (0, 17.6),
                (0.8, 19.2),
                (2.6, 20.2),
                (28, 24.2),
                (29.5, 24.4),
                (60, 24.8),
            )
        ],
        g,
    )
    geo.cut(base, [geo.cylinder("s", 5.6, Y1 - 2.4, Y1 + 9, "y", None, (0, 10.5), 18)], m["black"])
    for s in (-1, 1):
        lo, hi = sorted((s * (FOOT / 2 - 2.4), s * (FOOT / 2 + 9)))
        geo.cut(base, [geo.cylinder("s", 5.6, lo, hi, "x", None, (Y1 - 49, 10.5), 18)], m["black"])
    geo.cut(base, [geo.cylinder("s", 6.0, Y1 - 12, Y1 + 9, "y", None, (-45, 0.4), 16)], m["gap"])
    geo.shade(base, math.radians(30))
    out = [base]
    out.append(plate(m, arts, "din4", 9.8, 9.8, (0, Y1 - 2.3, 10.5), (-1, 0, 0), (0, 0, 1)))
    for s in (-1, 1):
        out.append(plate(m, arts, "din4", 9.8, 9.8, (s * (FOOT / 2 - 2.3), Y1 - 49, 10.5), (0, s, 0), (0, 0, 1)))
    out.append(geo.box("clip", (7, 3, 2.6), (-45, Y1 - 5, 18.6), m["hole"], 0.4, 1))
    neck = geo.loft(
        "neck",
        [
            disc(r, z, 36)
            for r, z in ((87, 23), (87, 27.4), (79.5, 28.4), (79, 31.6), (72.5, 32.6), (72, 35.6), (62, 36.4))
        ],
        g,
    )
    low, high = (
        geo.loft("bowl", [disc(r, z, 36) for r, z in part], m["dome"], False, False) for part in (BOWL[:3], BOWL[3:])
    )
    for o in (neck, low, high):
        geo.shade(o, math.radians(28))
    (r0, z0), (r1, z1) = BOWL[2], BOWL[3]

    def band(u, v):
        t, r = u * math.tau, r0 + (r1 - r0) * (v + 0.5)
        return r * math.sin(t), SWIVEL + r * math.cos(t), z0 + (z1 - z0) * (v + 0.5)

    out += [neck, low, high, geo.wrap_decal("d_bowl", band, m["print"], arts["dome"][0], 36, 1)]
    return out + [geo.box("pad", (24, 14, 1.2), (x, y, -0.1), m["rubber"], 0) for x in (-128, 128) for y in (-190, 98)]


def leads(m, arts):
    """The fixed video lead to the computer's video card, and the mains lead, cut on the desk behind."""
    hx, hy, hz = HOST
    y = hy + 1.45  # the moulded body starts behind the face of the case
    out = [
        o for o in ports.dsub_plug(m, hx, hz, y, 31, 14.6, 40, "cable", SCREWS, 8.6) if not o.name.startswith("dthumb")
    ]
    for s in (-1, 1):  # thumbscrews along both sides
        c = ports.circle
        shaft = [
            (c(1.4, 10), hy + 5.1),
            (c(1.4, 10), y + 10),
            (c(3.0, 10), y + 10),
            (c(3.0, 10), y + 42),
            (c(2.2, 10), y + 43),
            (c(0.6, 10), y + 43.3),
        ]
        out.append(ports.turned("dscrew", shaft, m["cable"], hx + s * SCREWS / 2, hz, False, True))
    out.append(mark(m, arts, "i_plug", 7.4, (hx, y + 22, hz + 7.38), (-1, 0, 0), (0, -1, 0)))
    x, z = LEAD
    e = y + 56
    pts = [
        (x, PANEL, z),
        (x, PANEL + 16, z),
        (x - 2, PANEL + 34, z - 8),
        (x - 6, PANEL + 47, z - 40),
        (x - 14, PANEL + 50, 90),
        (x - 34, PANEL + 54, 26),
    ]
    pts += [(x - 80, PANEL + 62, 5.2), (x - 170, PANEL + 70, 5.0), (-270, PANEL + 66, 11.0), (-336, PANEL + 52, 14)]
    pts += [(-372, PANEL + 36, 44), (hx, e + 34, hz - 34), (hx, e + 14, hz - 5), (hx, e - 3, hz)]
    out.append(geo.tube("video", pts, 4.3, m["cable"], 8, 5))
    mx, mz = INLET
    q = PANEL + 1.0
    out.append(ports.iec_plug(m, mx, mz, q, mat="plug"))
    q += 58
    pts = [
        (mx, q - 3, mz),
        (mx, q + 10, mz - 3),
        (mx + 2, q + 24, mz - 40),
        (mx + 6, q + 24, 80),
        (mx + 18, q + 26, 18),
        (mx + 44, q + 34, 4),
        (mx + 72, q + 48, 3.8),
        (mx + 98, q + 54, 3.8),
    ]
    out.append(geo.tube("mains", pts, 3.6, m["plug"], 8, 5))
    return out


def far(m):
    g = m["paint"]
    return [
        geo.loft("far_base", [plan(i, z, 1, 2) for i, z in ((0, 0.8), (3, 22))], g),
        geo.loft("far_bowl", [disc(r, z, 8) for r, z in ((72, 24), (72, 36), (126, 104))], g),
    ]


__all__ = ["far", "leads", "stand"]
