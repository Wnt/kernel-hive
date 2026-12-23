"""PDP-1, opened: the two DEC System Building Blocks that come out, types 1103 and 4106, with every part of their boards.
Board frame: X from the handle edge to the contacts, Y up, Z out of the component side. Places: pdp1_module_art.py."""

import math

from machines import pdp1_layout_in as li
from machines import pdp1_module_art as ma

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

T = 1.3  # sheet of the frame
BOARD = 3.6  # the board lies this far from the middle of the frame, towards the wiring side
OUT, IN = BOARD - li.MOD_T / 2, BOARD + li.MOD_T / 2  # the frame's rims along Z, seen from the component face


def place(k, y, zt):
    k.m = Matrix(((1, 0, 0, li.EDGE), (0, 0, -1, y + BOARD), (0, 1, 0, zt - li.BOX / 2 + ma.BH / 2), (0, 0, 0, 1)))
    return k


def lead(k, pts, r=0.42, col="lead"):
    k.wire(pts, r, col, 3)


def axial(k, kind, u0, v, u1, ln, r):
    keep, m = k.m, (u0 + u1) / 2
    z = r + 0.5
    k.m = keep @ Matrix.Translation((m, -v, z))
    h = ln / 2
    k.tube([(r * 0.8, -h), (r, -h + 0.4), (r, h - 0.4), (r * 0.8, h)], "bodybrown", "x", 8, "r_" + kind)
    k.m = keep
    lead(k, [(u0, -v, 0), (u0 + 0.5, -v, z * 0.8), (m - h, -v, z)])
    lead(k, [(m + h, -v, z), (u1 - 0.5, -v, z * 0.8), (u1, -v, 0)])


def bean(k, u, v, w, h):
    """Dipped mica capacitor, lying on its side."""
    keep = k.m
    k.m = keep @ Matrix.Translation((u, -v, 2.7)) @ Matrix.Diagonal((1, h / 4.8, 1, 1))
    r, a = 2.3, w / 2
    k.tube(
        [(0.7, -a), (1.7, -a + 0.7), (r, -a + 2), (r * 0.93, 0), (r, a - 2), (1.7, a - 0.7), (0.7, a)], "mica", "x", 8
    )
    k.m = keep


def disc(k, u, v, dia, up):
    """Ceramic disc bent flat over the board."""
    keep, r = k.m, dia / 2
    k.m = keep @ Matrix.Translation((u, -v, 1.2)) @ Matrix.Rotation(math.radians(5 * up), 4, "X")
    k.tube([(r * 0.8, 0), (r, 0.8), (r, 1.5), (r * 0.8, 2.3)], "ceramic", "z", 16)
    k.m = keep
    for s in (-1, 1):
        lead(
            k,
            [
                (u + s * 3.2, -v - up * r * 0.75, 2),
                (u + s * 3.6, -v - up * (r + 1.4), 1.4),
                (u + s * 3.7, -v - up * (r + 2), 0),
            ],
        )


def transistor(k, kind, u, v, r, ln, pads):
    keep = k.m
    z = r + 0.6 if kind == "1103" else 5.0
    k.m = keep @ Matrix.Translation((u, -v, z))
    a = ln / 2
    if kind == "4106":  # yellow sleeve shrunk over the can, base to the handle
        k.tube(
            [(2.4, -a), (3.4, -a + 0.3), (3.5, -a + 1.8), (r, -a + 3), (r, a - 2.2), (3.7, a - 0.6), (3.7, a)],
            "yellow",
            "x",
            12,
        )
        k.tube([(2.9, a + 0.02), (2.9, a + 0.05)], "fibre", "x", 10)
        base = u - a
    else:  # silver can in a brass clip, base to the contacts
        k.tube([(r * 0.9, -a), (r, -a + 0.4), (r, a - 1.4), (r * 1.1, a - 1.3), (r * 1.1, a)], "silver", "x", 12)
        k.tube([(r + 0.3, -a + 0.8), (r + 0.3, -a + 6.6)], "brass", "x", 8)
        base = u + a
    k.m = keep
    s = 1 if base > u else -1
    for i, (p, q) in enumerate(pads):
        d = (-1, 0, 1)[i] * 0.9 * (1 if pads[0][1] < pads[2][1] else -1)
        lead(
            k,
            [(base - s * 0.2, -v - d, z), (base + s * 2, -v - d * 1.6, z * 0.75), (p, -q, 0)],
            0.3,
            "goldlead" if kind == "4106" else "lead",
        )
        k.m = keep @ Matrix.Translation((p, -q, 0))
        k.tube([(1.0, 0), (0.7, 0.7)], "lead", "z", 6)
        k.m = keep


def frame(k):
    """Bent aluminium strip round three sides, its flaps under the wiring side, corner pieces and eyelets."""
    L, H = li.DEPTH, ma.BH
    o = (li.MOD_H - H) / 2
    r = 3.0
    for up in (1, -1):  # rounded corner between the handle edge and the long side
        cy, y0 = (o - r, 0.0) if up > 0 else (-H - o + r, -H)
        arc = [(r - r * math.cos(t), cy + up * r * math.sin(t)) for t in (math.pi / 2 * i / 3 for i in range(4))]
        pts = [*arc, (L, y0 + up * o)]
        inn = [(max(T, p[0]), p[1] - up * T * (0.3 if i == 0 else 1)) for i, p in enumerate(pts)]
        a = k._add([(x, y, -OUT) for x, y in pts] + [(x, y, -IN) for x, y in pts])
        b = k._add([(x, y, -OUT) for x, y in inn] + [(x, y, -IN) for x, y in inn])
        n = len(pts)
        for i in range(n - 1):
            q = [a + i, a + i + 1, a + n + i + 1, a + n + i]
            w = [b + i, b + n + i, b + n + i + 1, b + i + 1]
            e = [a + i, b + i, b + i + 1, a + i + 1]
            f = [a + n + i, a + n + i + 1, b + n + i + 1, b + n + i]
            for g in (q, w, e, f):
                k.poly(g if up < 0 else g[::-1], "alu")
    y1, y0 = o - r, -H - o + r
    k.bar(0.05, T, y0, y1, -IN, -OUT, "alu", "x-")


def board(k, kind):
    """The whole module in its board frame."""
    H, W = ma.BH, ma.BW
    k.quad([(T, -H, 0), (W, -H, 0), (W, 0, 0), (T, 0, 0)], f"c_{kind}")
    k.quad([(ma.BF, -H, -1.6), (0, -H, -1.6), (0, 0, -1.6), (ma.BF, 0, -1.6)], f"f_{kind}")
    frame(k)
    # handle edge with its label and number, a hair over the bent strip
    o, r = (li.MOD_H - H) / 2, 3.0
    u0, v0, u1, v1 = k.rects["e_" + kind][0]
    cut = (v1 - v0) * r / li.MOD_H
    k.quad(
        [(-0.05, -H - o + r, -OUT), (-0.05, -H - o + r, -IN), (-0.05, o - r, -IN), (-0.05, o - r, -OUT)],
        (u1, v0 + cut, u0, v1 - cut),
    )
    # flap of the handle edge under the wiring side, with slanted ends, and the two corner pieces at the contacts
    z = -IN
    n = k._add([(0, o - 1, z), (0, -H - o + 1, z), (8, -H + 8, z), (8, -8, z)])
    k.poly([n, n + 1, n + 2, n + 3][::-1], "alu")
    n = k._add([(8, -8, z), (8, -H + 8, z), (8, -H + 8, z + 1.2), (8, -8, z + 1.2)])
    k.poly([n, n + 1, n + 2, n + 3], "aludark")
    for s, y in ((1, 0.0), (-1, -H)):
        q = lambda d, s=s, y=y: y - s * d  # noqa: E731
        p = [(li.DEPTH - 32, q(-1)), (li.DEPTH, q(-1)), (li.DEPTH, q(12)), (li.DEPTH - 18, q(12))]
        n = k._add([(a, b, z) for a, b in p])
        k.poly([n, n + 1, n + 2, n + 3] if s > 0 else [n + 3, n + 2, n + 1, n], "alu")
        for zz, col in ((z - 0.02, 1), (0, 0)):  # eyelets on both sides
            keep = k.m
            k.m = keep @ Matrix.Translation((159, q(5.4), zz)) @ Matrix.Rotation(math.pi if col else 0, 4, "X")
            if not col:
                k.bar(-5.5, 6, -5.8, 6.2, 0, 4.4, "alu", "z-")
                k.m = k.m @ Matrix.Translation((0, 0, 4.4))
            k.tube([(3.2, 0), (3.2, 0.5), (2.0, 0.8), (1.9, 0.2)], "eyelet", "z", 10)
            k.tube([(1.8, 0.25), (1.8, 0.3)], "void", "z", 8)
            k.m = keep
    for zz, turn in ((0, 0), (z, math.pi)):  # eyelet at the middle of the handle edge
        keep = k.m
        k.m = keep @ Matrix.Translation((4.4, -H / 2, zz)) @ Matrix.Rotation(turn, 4, "X")
        k.tube([(4.0, 0.05), (4.0, 0.4), (2.2, 0.7), (1.9, 0.3)], "eyelet", "z", 12)
        k.tube([(1.7, 0.35), (1.7, 0.4)], "void", "z", 8)
        k.m = keep
    # connector: blue body in two halves, 22 gold contacts, solder lugs with their looped leads
    k.bar(W + 0.6, 165, -101.4, -9.2, 0.2, 7.6, "connector")
    k.bar(W + 5.6, W + 5.9, -100, -10.6, 7.6, 7.65, "void", "z-")
    v0 = ma.PINS[kind]
    for i in range(22):
        y = -(v0 + ma.PIN * i)
        k.bar(165, li.DEPTH + 1.5, y - 1.15, y + 1.15, 2.2, 4.4, "goldlead", "x-")
        k.bar(148.4, W + 0.6, y - 0.95, y + 0.95, 3.4, 4.4, "goldlead", "x+")
        k.bar(147.2, 150.8, y - 1.2, y + 1.2, 4.4, 5.1, "lead", "z-")
        lead(k, [(ma.SOLDER_U, y, 0), (ma.SOLDER_U - 0.4, y - 0.3, 2.6), (143.6, y - 0.9, 4.9), (147.5, y, 4.9)], 0.36)
        if v0 + ma.PIN * i > 97.5:
            break
    for a in ma.AXIAL[kind]:
        axial(k, *a)
    for a in ma.MICA[kind]:
        bean(k, *a)
    for i, (u, v, dia) in enumerate(ma.DISC[kind]):
        disc(k, u, v, dia, (1, 1)[i] if kind == "4106" else (-1, 1)[i])
    for u0, v, u1, wired in ma.JUMP[kind]:
        for u in (u0, u1):
            keep = k.m
            k.m = keep @ Matrix.Translation((u, -v, 0))
            k.tube([(1.0, 0), (0.8, 1.6)], "lead", "z", 6)
            k.m = keep
        if wired:
            lead(k, [(u0, -v, 1.5), (u1, -v, 1.5)], 0.4)
    for c in ma.CANS[kind]:
        transistor(k, kind, *c)
    k.m = Matrix.Identity(4)
