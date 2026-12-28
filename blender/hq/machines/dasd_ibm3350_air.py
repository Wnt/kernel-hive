"""Air system of a 3350 module: the two blowers on one motor, the absolute filter and its hoses to the HDAs. After HDA 730 and LOC 2."""

import math

from machines import dasd_ibm3350_layout as lay
from machines.ibm7094_wire import W

BY, BZ = -100, 300  # axis of the blowers


def scroll(k, r, wide, out, col="zinc", n=26):
    """Snail housing about the local z axis, `wide` deep; its mouth opens along local y at the +x side, `out` long."""
    pts = [
        ((r * (0.80 + 0.2 * i / n)) * math.cos(t), (r * (0.80 + 0.2 * i / n)) * math.sin(t))
        for i in range(n + 1)
        for t in [-math.pi * 1.62 * (1 - i / n)]
    ]
    pts = [*pts, (r, out), (r * 0.12, out)]
    a, b = k._add([(x, y, 0) for x, y in pts]), k._add([(x, y, wide) for x, y in pts])
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        k.poly([a + i, a + j, b + j, b + i], col)
    hub = r * 0.52
    c = [(hub * math.cos(math.tau * i / m), hub * math.sin(math.tau * i / m)) for i in range(m)]

    # flat sides with the round intake: every outer corner goes to the nearest corner of the hole
    def side(z, base, flip):
        h = k._add([(x, y, z) for x, y in c])
        near = [min(range(m), key=lambda q, p=p: math.dist(c[q], p)) for p in pts]
        for i in range(m):
            j = (i + 1) % m
            q, s = near[i], near[j]
            step = (s - q) % m
            f = [base + i, base + j, h + s]
            k.poly(f[::-1] if flip else f, col)
            for u in range(min(step, m - 1)):
                g = [base + i, h + (q + u + 1) % m, h + (q + u) % m]
                k.poly(g[::-1] if flip else g, col)
        return h

    side(wide, b, False)
    side(0, a, True)
    return hub


def blowers(arts, mat):
    k = W(arts, mat)
    a = lay.LEFT[0]
    # HDA blower at the left, its intake to the left, its mouth up
    from bits import Matrix

    left = Matrix(((0, 0, -1, a + 190), (1, 0, 0, BY), (0, 1, 0, BZ), (0, 0, 0, 1)))
    right = Matrix(((0, 0, 1, a + 330), (1, 0, 0, BY), (0, 1, 0, BZ), (0, 0, 0, 1)))
    k.put(left @ Matrix.Diagonal((-1, 1, 1, 1)))
    hub = scroll(k, 128, 92, 134)
    k.tube([(hub + 7, 92), (hub + 7, 104), (hub, 104), (hub, 90)], "steel", "z", 28)
    wheel(k, hub, 20, 88)
    k.put(right)
    hub = scroll(k, 108, 84, 150)
    k.tube([(hub + 6, 84), (hub + 6, 92), (hub, 92), (hub, 82)], "steel", "z", 28)
    wheel(k, hub, 16, 80)
    # the motor between them, on a cradle
    k.at(a, BY, BZ).tube([(58, 192), (66, 200), (66, 320), (58, 328)], "motor", "x", 28)
    k.at(a, BY, BZ).tube([(67, 210), (67, 216)], "steel", "x", 28)
    k.at(a, BY, BZ).tube([(67, 304), (67, 310)], "steel", "x", 28)
    k.at()
    k.on((a + 260, BY - 66.6, BZ)).label("plate", 34, 44)
    k.at()
    for x in (a + 206, a + 298):
        k.slab(x, x + 18, BY - 62, BY + 62, 172, BZ - 52, "sheet")
    k.slab(a + 100, a + 412, BY - 80, BY + 80, 166, 172, "sheet")
    k.slab(a + 232, a + 288, BY - 30, BY + 26, BZ + 62, BZ + 92, "dark", 3)
    k.cord(
        [(a + 288, BY, BZ + 78), (a + 316, BY + 20, BZ + 96), (a + 322, BY + 70, BZ + 90), (a + 320, BY + 96, BZ + 40)],
        4.5,
        "rubber",
        8,
    )
    k.slab(a + 310, a + 330, BY + 88, BY + 108, BZ + 4, BZ + 40, "black", 2)
    return [k.out("blowers")]


def wheel(k, r, z0, z1, n=22):
    """Squirrel cage that shows in the intake."""
    k.tube([(r - 6, z0), (r - 6, z0 + 3)], "dark", "z", 28)
    k.tube([(14, z0), (14, z0 + 24), (7, z0 + 30)], "steel", "z", 14)
    for i in range(n):
        t = math.tau * i / n
        for s in (1, -1):
            p = [
                ((r - 5) * math.cos(t), (r - 5) * math.sin(t)),
                ((r - 17) * math.cos(t + 0.12), (r - 17) * math.sin(t + 0.12)),
            ][::s]
            q = k._add([(*p[0], z0 + 3), (*p[1], z0 + 3), (*p[1], z1), (*p[0], z1)])
            k.poly([q, q + 1, q + 2, q + 3], "alu")


def absolute(arts, mat):
    """Absolute filter: a sheet metal box in the middle of the module, a hose to each drive at its ends."""
    k = W(arts, mat)
    a = lay.LEFT[0]
    x0, x1, y0, y1, z0, z1 = a + 20, a + 626, -60, 236, 478, 650
    k.slab(x0, x1, y0, y1, z0, z1, "zinc", 5)
    for z in (z0 + 16, z1 - 24):
        k.slab(x0 - 3, x1 + 3, y0 - 3, y1 + 3, z, z + 8, "sheet")
    for x in (x0 + 30, x1 - 30):
        k.slab(x - 14, x + 14, y0 - 22, y0, z0, z0 + 4, "steel")
        k.at(x, y0 - 12, z0 + 4).tube([(7, 0), (7, 4), (4, 5)], "bright", "z", 8)
        k.at()
    k.on(((x0 + x1) / 2, y0 - 3.4, (z0 + z1) / 2 - 2)).label("pleat", 420, 92)
    k.at()
    for x in (a + 62, a + 588):
        k.slab(x - 38, x + 38, -58, 0, z1, z1 + 4, "steel", 1)
        k.at(x, -24, z1 + 4).tube([(32, 0), (32, 22), (29, 22), (29, 2)], "sheet", "z", 24)
        k.at()
    return [k.out("absolute_filter")]


def hoses(arts, mat):
    """Hose from the filter up to each HDA, with its clamps and the flat mouth that seals on the HDA's side."""
    out = []
    for n, x in ((0, lay.LEFT[0] + 62), (1, lay.LEFT[0] + 588)):
        k = W(arts, mat)
        top = lay.middle(n) - 176
        k.hose(
            [(x, -24, 679), (x, -24, 760), (x, -26, 850), (x - 1, -30, 930), (x + 2, -34, 972), (top - 16, -36, 994)],
            30,
            "rubber",
            16,
            6,
        )
        k.at(x, -24, 0).tube([(32.5, 684), (32.5, 694)], "bright", "z", 20)
        k.at()
        k.slab(x - 6, x + 6, -64, -55, 682, 696, "bright", 1)
        k.slab(top - 16, top - 2, -78, 4, 956, 1028, "black", 3)
        out.append([k.out(f"hose_{n}")])
    return out
