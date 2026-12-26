"""Cooling of the IBM z14 behind its fronts, after IBM's drawings of the radiator unit (SG24-8451 figure 2-28, SG24-8251 figure 2-26):
the blower with its wheel, the radiator with the bends of its pipes, the pump. Colours are an ESTIMATE."""

import math

from machines import ibmz14_layout as lay
from machines.ibmz14_inkit import D


def blower(s, x, z, deep=230.0):
    """Box with a round inlet in its top and the wheel of curved blades in it; in the rear frame."""
    d0, d1, (w, h) = D + 60.5, D + 60.5 + deep, lay.MDA
    x0, x1, top = x + 1, x + w - 1, z + h - 1
    s.lie("lid", x0, x1, d0, d1, z + 1, -1)
    s.flanks("flank", x0, x1, d0, d1, z + 1, top)
    s.quad([(x1, d1, z + 1), (x0, d1, z + 1), (x0, d1, top), (x1, d1, top)], s.rects["flank"][0])
    cx, cy, r, n = (x0 + x1) / 2, (d0 + d1) / 2 + 6, 104, 32
    ring, edge = [], []
    for i in range(n):  # the top with a round opening
        c, q = math.cos(i * math.tau / n), math.sin(i * math.tau / n)
        t = min(
            (x1 - cx if c > 0 else cx - x0) / max(abs(c), 1e-6), (d1 - cy if q > 0 else cy - d0) / max(abs(q), 1e-6)
        )
        ring.append((cx + r * c, cy + r * q))
        edge.append((cx + t * c, cy + t * q))
    for corner in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)):
        edge[min(range(n), key=lambda i: math.dist(edge[i], corner))] = corner
    a = s._add([(*p, top) for p in edge])
    b = s._add([(*p, top) for p in ring])
    e = s._add([(cx + (p[0] - cx) * 0.93, cy + (p[1] - cy) * 0.93, top - 16) for p in ring])
    g = s._add([(cx + (p[0] - cx) * 1.05, cy + (p[1] - cy) * 1.05, top - 150) for p in ring])
    for i in range(n):
        j = (i + 1) % n
        s.poly([a + i, a + j, b + j, b + i], "in_steel")
        s.poly([b + i, b + j, e + j, e + i], "in_alu")
        s.poly([e + i, e + j, g + j, g + i], "in_black")
    s.poly([g + i for i in range(n)], "in_black2")
    with s.inset(cx, cy, top - 150):  # motor and wheel
        s.tube([(46, 0), (46, 60), (40, 84), (24, 96), (24, 104), (0.5, 105)], "in_black2", "z", 20)
        s.tube([(16, 105), (16, 107)], "in_bright", "z", 14)
        for i in range(30):
            t = i * math.tau / 30
            p = [(64, t), (78, t + 0.12), (90, t + 0.3)]
            q = [(u * math.cos(v), u * math.sin(v)) for u, v in p]
            for k in (0, 1):
                f = [(*q[k], 4), (*q[k + 1], 4), (*q[k + 1], 126), (*q[k], 126)]
                for way in (f, f[::-1]):
                    m = s._add(way)
                    s.poly([m, m + 1, m + 2, m + 3], "in_core")
        ringed = [(math.cos(i * math.tau / 32), math.sin(i * math.tau / 32)) for i in range(32)]
        m = s._add([(92 * c, 92 * q, 128) for c, q in ringed] + [(63 * c, 63 * q, 128) for c, q in ringed])
        for i in range(32):
            j = (i + 1) % 32
            s.poly([m + i, m + j, m + 32 + j, m + 32 + i], "in_black2")
    for u in (x0 + 12, x1 - 12):
        for y in (d0 + 12, d1 - 12):
            s.screw_top(u, y, top, 3.4)
    s.box(70, 40, 6, "in_black2", x1 - 46, d0 + 24, top)  # terminal cover and its lead
    s.hose(
        [
            (x1 - 46, d0 + 44, top + 3),
            (x1 - 40, d0 + 60, top + 8),
            (x1 - 16, d0 + 74, top + 6),
            (x1 - 8, d0 + 40, top + 4),
        ],
        3,
        "in_black",
        6,
    )


def radiator(s, y=440.0):
    """Heat exchanger behind the blowers: fins between two tube plates, the copper bends of its pipes at one side; rear frame."""
    x0, x1, z0, z1 = 100, 684, 180, 700
    s.picture("fins", (620, 520), 64, z0, y)
    s.block(64, 684, y + 0.5, y + 90, z0, z1, "in_steel")
    s.block(x0 - 3, x0, y - 40, y + 90, z0, z1, "in_alu2")
    for i in range(12):
        z = z0 + 26 + i * 40
        for a in (y - 26, y + 18):
            s.bend(x0 - 3, a, a + 26, z + (10 if a > y else 0), 26, 5)
    s.block(x0, x1, y - 40, y + 0.4, z1 - 6, z1, "in_alu2")
    for z in (z0 + 40, z1 - 40):  # headers
        s.rod(0, y - 52, z, 17, x0, x1, "in_copper", "x", 14)


def pump(s, x):
    """Pump unit behind its front: motor drive with cooling fins, the pump under it, its two pipes and couplings, handles."""
    z, d0, d1 = 161, D + 126.5, D + 426
    x0, x1 = x + 1, x + 151
    for a, b in ((x0, x0 + 2), (x1 - 2, x1)):
        s.block(a, b, d0, d1, z, z + 573, "in_steel")
    s.flanks("flank", x0 - 0.2, x1 + 0.2, d0, d1, z, z + 573)
    s.lie("lid", x0, x1, d0, d1, z, -1)
    s.block(x0, x1, d1 - 2, d1, z, z + 573, "in_steel")
    top = z + 573
    s.block(x0 + 2, x1 - 2, d0, d0 + 24, top - 3, top, "in_steel")
    s.block(x0 + 2, x1 - 2, d1 - 60, d1, top - 3, top, "in_steel")
    s.fins(x0 + 6, x1 - 6, d0 + 30, d1 - 66, top - 70, 64, 17, "v", "in_alu")  # drive electronics under fins
    for y in (d0 + 12, d1 - 14):
        for u in (x0 + 10, x1 - 10):
            s.screw_top(u, y, top, 3.6)
    m = (x0 + x1) / 2
    s.wire([(m - 40, d1 - 34, top), (m - 40, d1 - 34, top + 2), (m - 34, d1 - 34, top + 2), (m + 34, d1 - 34, top + 2), (m + 40, d1 - 34, top + 2), (m + 40, d1 - 34, top)], 3, "in_blue", 8)  # fmt: skip
