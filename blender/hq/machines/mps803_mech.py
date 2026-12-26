"""What lies under the top cover of the MPS-803 and is seen through its window: platen, knob, release lever, print head on its bar,
drive belt and the ribbon cassette. After the photographs of an opened printer and the exploded views of the service manual.
All in the body frame of mps803_layout.py."""

import math

import bits
import geo
from machines import mps803_layout as lay
from machines.mps803_case import slab


def star(r, depth, n, cx, cy):
    """Outline of a knurled wheel or a gear."""
    out = []
    for i in range(n):
        for f, q in ((0.0, r - depth), (0.22, r), (0.56, r), (0.78, r - depth)):
            a = math.tau * (i + f) / n
            out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


def knob(m):
    x0, x1, x2, r, g = lay.KNOB
    s, t, _ = lay.PLATEN
    a = geo.prism("knob", star(r, 0.7, 60, s, t), "x", x0, x1, m["knob"])
    b = geo.prism("knob", star(g, 1.5, 38, s, t), "x", x1 - 0.2, x2, m["knob"])
    return [a, b]


def platen(m, arts):
    s, t, r = lay.PLATEN
    k = bits.Kit(arts["flat"])
    k.at(0, s, t)
    k.tube([(r - 0.5, -125.5), (r, -125), (r, 125), (r - 0.5, 125.5)], "rubber", "x", 40)
    k.tube([(4.0, -143), (4.0, 143)], "zinc", "x", 14)
    for q in (-1, 1):
        k.tube([(6.5, q * 132 - 3.4), (6.5, q * 132 + 3.4)], "ivory", "x", 18)
        k.tube([(5.4, q * 139 - 3), (5.4, q * 139 + 3)], "white", "x", 18)
    return [k.make("bits_platen", m["print"], 30)]


def lever(m):
    """Paper release, at OPEN as the manual asks with the tractor unit."""
    x, w, s0, s1 = lay.LEVER
    pts = [(s1 - 8.6, -14), (s1 - 1.2, -14), (s1 - 1.0, 1.6), (s1 - 2.2, 3.4), (s1 - 4.6, 3.6), (s1 - 7.2, 1.2), (s1 - 8.6, -2.0)]
    return [geo.prism("lever", pts, "x", x - w / 2 + 1, x + w / 2 - 1, m["knob"], 0.4, 1)]


def carriage(m, arts):
    """Print head with its fins on the brown carriage; the brown paper guide stands behind it, in front of the platen."""
    s, t, r = lay.BAR
    k = bits.Kit(arts["flat"])
    x = lay.HEAD
    k.at(0, s, t)
    k.tube([(r, -140), (r, 140)], "zinc", "x", 16)
    for q in (-1, 1):
        k.tube([(6, q * 141 - 3), (6, q * 141 + 3)], "ivory", "x", 18)
    k.at(x)
    k.box(30, 13, 9, "brown", y=s, z=t - 6)
    k.box(20, 14, 12, "brown", y=lay.BELT[0], z=-34)
    k.box(12, 9, 14, "brown", x=8, y=lay.RAIL[0] - 1.5, z=-33)
    k.box(9, 0.4, 5, "void", x=8, y=lay.RAIL[0] - 6.2, z=-27)
    ps, pt, pr = lay.PLATEN
    face = ps - pr - 0.8
    k.box(37, 1.0, 14.5, "brown", y=face - 0.9, z=pt - 11, taper=0)
    n = [k._add([(q, face - 0.4, pt + 3.5), (q, face - 1.4, pt + 3.5), (q, face + 2.0, pt + 10.6), (q, face + 3.0, pt + 10.6)]) for q in (-18.5, 18.5)]
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n[0] + i, n[1] + i, n[1] + j, n[0] + j], "brown")
    k.poly([n[0] + i for i in range(4)], "brown")
    k.poly([n[1] + i for i in reversed(range(4))], "brown")
    for i in range(5):  # fins of the head
        k.box(26, 8.6, 1.0, "finned", y=s - 1.6, z=-17.6 + 1.9 * i)
    k.box(23, 7.6, 9, "finned", y=s - 1.6, z=-18)
    k.box(9, 6, 3.4, "finned", y=s + 3.0, z=-11.5)
    k.at(x, s - 5.4, -20).tube([(10.5, 0), (10.5, 8), (9, 9.4)], "black", "z", 24)
    k.at(x, s - 5.4, -10.6)
    for i in range(8):
        a = math.tau * i / 8
        k.box(1.6, 1.6, 0.5, "tooth", x=6 * math.cos(a), y=6 * math.sin(a))
    return [k.make("bits_head", m["print"], 35)]


def works(m, arts):
    """The floor of the mechanism, side plates, belt, ribbon guide and rail."""
    k = bits.Kit(arts["flat"])
    k.at()
    x0, x1, s0, s1 = lay.MECH
    f = -37.0
    k.box(x1 - x0 - 1, 66 - s0, 1.4, "tray", x=(x0 + x1) / 2, y=(s0 + 66) / 2, z=f)
    k.box(286, 10, 10, "tray", y=8.5, z=f + 1)
    for q in (-1, 1):
        k.box(3, 52, 24, "tray", x=q * 146.5, y=26 - 7, z=f + 1.2)
        k.box(10, 9, 13, "ivory", x=q * 139.5, y=lay.PLATEN[0], z=f + 1.2)
        k.at(q * 128, 14, f + 11).screw(3, 0, 1.6)
        k.at()
    k.box(284, 1.1, 5.4, "rubber", y=lay.BELT[0], z=lay.BELT[1] - 2.7)
    for i in range(94):
        k.box(1.5, 0.7, 5.0, "tooth", x=-141 + 3 * i, y=lay.BELT[0] - 0.8, z=lay.BELT[1] - 2.5)
    for q in (-1, 1):
        k.at(q * 141, lay.BELT[0] + 1.5, lay.BELT[1]).tube([(5.4, -5), (5.4, -4), (4, -4), (4, 4), (5.4, 4), (5.4, 5)], "ivory", "z", 20)
    k.at()
    k.box(298, 1.8, 8, "white", y=lay.RAIL[0], z=lay.RAIL[1] - 6)
    k.box(300, 2.5, 26, "tray", y=lay.ROOF - 1, z=f + 1)
    # chute that leads the paper under the platen
    ps, pt, pr = lay.PLATEN
    rows = [k._add([(q * 128, ps + (pr + 2.6) * math.cos(a), pt + (pr + 2.6) * math.sin(a)) for q in (-1, 1)]) for a in (math.radians(20 - 25 * i) for i in range(9))]
    for a, b in zip(rows, rows[1:], strict=False):
        k.poly([a, a + 1, b + 1, b], "tray")
    return [k.make("bits_works", m["print"], 35)]


def guide(m, arts):
    """The blue piece at the right end that turns the ribbon round."""
    k = bits.Kit(arts["flat"])
    k.at()
    gx, gs = 145.5, 12.5
    k.box(20, 28, 9, "blue", x=gx, y=gs, z=-21)
    k.box(8, 32, 3, "blue", x=gx + 5, y=gs, z=-12)
    k.at(gx + 5, gs, -9).tube([(3.6, 0), (3.6, 2.2), (3, 2.8)], "blue", "z", 14)
    k.at()
    for ds in (-11, 0, 11):
        k.box(7, 4, 14, "blue", x=gx - 12, y=gs + ds, z=-26, taper=0.4)
    return [k.make("bits_guide", m["print"], 35)]


def ribbon(m, arts):
    """Ribbon cassette at the left and the ribbon, which runs to the guide at the right."""
    x0, x1, s0, s1, t0, t1 = lay.CASSETTE
    c = m["knob"]
    box = slab("cassette", (x0, x1), (s0, s1), (t0, t1), c, 0.8, 1)
    out = [box, slab("cassette", (x1 - 12, x1 + 6), (s1 - 11, s1 + 5), (t0 + 3, t1), c, 0.6, 1), slab("cassette", (x0 + 1, x0 + 14), (s1 - 6, s1 + 8), (t0 + 3, t1), c, 0.6, 1)]
    k = bits.Kit(arts["flat"])
    k.at(x0 + 16, -26, t1 - 0.4).tube([(5.4, 0), (5.4, 1.6), (3.4, 1.8), (3.4, 6), (2.8, 6.6)], "tooth", "z", 14)
    k.at(x0 + 20, -8, t1 - 0.2).tube([(4.6, 0), (4.6, 0.7), (2.8, 0.7), (2.8, 0.3)], "tooth", "z", 18)
    k.at()
    k.box(100, 9.4, 0.25, "hood", x=x0 + 68, y=-26, z=t1)
    k.box(3, 3, 0.2, "void", x=x1 - 3, y=s1 - 4, z=t1)
    gx = 145.5
    pts = [(x0 + 8, 5.5), (-118, 24.0), (lay.HEAD - 16, 24.6), (lay.HEAD, 25.0), (lay.HEAD + 16, 24.6), (gx - 12, 23.0), (gx - 15, 8), (x1 + 4, 0.5)]
    for t in (0.06, -0.06):
        n = [k._add([(x, s + t, -26), (x, s + t, -18.2)]) for x, s in pts]
        for a, b in zip(n, n[1:], strict=False):
            q = [a, b, b + 1, a + 1]
            k.poly(q if t < 0 else q[::-1], "ribbon")
    out.append(k.make("bits_ribbon", m["print"], 35))
    return out
