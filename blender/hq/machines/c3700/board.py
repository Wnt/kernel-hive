"""System board of the hp workstation c3700 with its processor cooler, chipset cooler, memory, and the graphics card.
Places: inlayout.py, read from the photo of a bare board. Heights without a source are estimates (sources.md, "Inside").
"""

import math

from machines.c3700 import inlayout as ly
from machines.c3700 import layout as lay
from machines.gateway import boards as gateway_boards
from machines.dc5800.units import bx, pic

FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
OUT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # a to the front, h up, parts to the open left side
DOWN = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # a to the front, u to the open side, parts down: a card in its slot
UPRIGHT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    return gateway_boards.Kit({"gwin": arts["xt"]}, (at, rows))


def on_board(arts):
    return Kit(arts, (ly.FACE_X, ly.REAR, 0.0), OUT)


def chips(k):
    for px, py, w, h, name in ly.CHIPS:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        t = 2.4 if name == "bga" else 3.4 if da * dh > 250 else 1.7
        k.at(a, z, 0).box(da, dh, t, "chip", z=0.2, top=f"{name}{w}x{h}", taper=0.3)
    a, z = ly.spot(*ly.CLOCK[:2])
    k.at(a, z, 0).box(*ly.size(*ly.CLOCK[2:]), 15.0, "sblack", z=0.3, top="clock", taper=0.3)


def discretes(k):
    for x, y, a, b, c in ly.scatter():
        if a * b > 2.5:
            k.at(x, y, 0).box(a, b, 0.9 if c == "tan" else 1.2, c)
    for i, q in enumerate(ly.TANTS):
        da, dh = (4.3, 5.4) if i % 3 else (5.6, 4.4)
        k.at(*ly.spot(*q), 0).box(da, dh, 2.8, "tant", z=0.1, taper=0.2)
    for q in ly.CANS3:
        k.at(*ly.spot(*q), 0).box(7.4, 4.4, 2.6, "sblack", z=0.1, taper=0.3)
    for px, py, w, h, c in ly.CRYSTALS:
        k.at(*ly.spot(px, py), 0).box(*ly.size(w, h), 3.4, c, z=0.2, taper=0.3)


def sockets(k):
    for px, y0, y1 in ly.PCI:
        a0, h = ly.spot(px, y0)
        a1, _ = ly.spot(px, y1)
        k.at((a0 + a1) / 2, h, 0).box(a1 - a0, 8.4, 11.2, "ivory", z=0.2, top="pci64" if a1 - a0 > 100 else "pci32")
        k.at(a1 - 2.0, h, 0).box(4.0, 10.6, 9.0, "ivory", z=0.2)
    a0, _ = ly.spot(0, ly.DIMM_PY[0])
    a1, _ = ly.spot(0, ly.DIMM_PY[1])
    mid, ln = (a0 + a1) / 2, a1 - a0
    for px in ly.DIMMS:
        _, h = ly.spot(px, 0)
        k.at(mid + 1, h, 0).box(ln - 16, 6.4, 9.6, "slot", z=0.2, top="dimmslot")
        k.at(a0 + 5, h, 0).box(9.0, 6.4, 19.0, "slot", z=0.2)
        k.at(a1 - 5, h, 0).box(6.0, 6.4, 13.0, "slot", z=0.2)
        k.at(a1 - 2.0, h, 9.0).box(8.0, 4.8, 9.0, "ivory", z=0.0)
    for px, py, w, h, n, m in ly.POWER:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        k.at(a, z, 0).box(da, dh, 13.0, "white", z=0.2)
        for i in range(m):
            for j in range(n):
                p, q = a + (i - (m - 1) / 2) * da * 0.92 / m, z + (j - (n - 1) / 2) * dh * 0.92 / n
                k.at(p, q, 13.2).box(4.4, 4.4, 0.05, "ivoryd")
                k.at(p, q, 13.25).box(1.6, 1.6, 0.05, "tin")
    for px, py, w, h, n, m in ly.HEADERS:
        shroud(k, *ly.spot(px, py), *ly.size(w, h), m, n)
    for px, py, w, h in ly.WHITE:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        k.at(a, z, 0).box(da, dh, 8.0, "white", z=0.2)
        k.at(a, z, 8.2).box(da * 0.5, dh * 0.9, 0.05, "ivoryd")
    for px, py, w, h in ly.SMALLPLUGS:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        k.at(a, z, 0).box(da, dh, 7.0, "sblack", z=0.2)
        k.at(a, z, 7.2).box(da * 0.5, dh * 0.5, 0.05, "dark")


def shroud(k, a, z, da, dh, m, n):
    """Boxed header, m pins along a and n along h."""
    t = 1.2
    for q in (-1, 1):
        k.at(a, z + q * (dh - t) / 2, 0).box(da, t, 9.0, "sblack", z=0.2)
        k.at(a + q * (da - t) / 2, z, 0).box(t, dh - 2 * t, 9.0, "sblack", z=0.2)
    k.at(a, z, 0).box(da - 2 * t, dh - 2 * t, 1.6, "sblack", z=0.2)
    pa, ph = min(2.54, (da - 3) / max(m, 1)), min(2.54, (dh - 3) / max(n, 1))
    if m * n > 50:  # fine contacts of the two SCSI sockets: a tongue
        k.at(a, z, 1.8).box(max(1.6, da - 6 if da > dh else 1.8), max(1.8, dh - 6 if dh > da else 1.8), 5.4, "sheetd")
        return
    for i in range(m):
        for j in range(n):
            k.at(a + (i - (m - 1) / 2) * pa, z + (j - (n - 1) / 2) * ph, 1.8).box(0.64, 0.64, 5.4, "gilt")


def bodies(k):
    """Rear sockets from inside; the closed model has their faces."""
    for (px, w), deep, top, col in (((1306, 134), 26, 33, "sblack"), ((1180, 72), 19, 24, "tin"), ((1020, 82), 23, 15.4, "tin"), ((826, 240), 16, 14, "sblack"), ((624, 116), 21, 17.5, "tin"), ((499, 116), 21, 17.5, "tin"), ((266, 300), 12, 13, "tin")):  # fmt: skip
        _, h = ly.spot(px, 0)
        a0 = 7.2
        k.at(a0 + deep / 2, h, 0).box(deep, w / 5.0, top, col, z=0.2)
        if col == "sblack":
            n = 5 if px > 1000 else 13
            for i in range(n):
                k.at(a0 + deep + 0.05, h + (i - (n - 1) / 2) * 2.77, 0).box(1.2, 1.0, top * 0.7, "pin", z=0.2)
            for s in (-1, 1):
                k.at(a0 + 8, h + s * (w / 10 + 1.6), 0).box(16, 3.2, 8, "tin", z=0.2)
    a, h = ly.spot(1108, 170)
    k.at(a, h, 0).box(8, 6.6, 6.0, "wblue", z=0.2)


def coolers(k):
    """Two gold coolers between the memory sockets, the blue one of the chipset on four sprung posts."""
    for px, py, w, h in ly.GOLD:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        k.at(a, z, 0).box(da, dh, 4.6, "goldal", z=2.0)
        for i in range(ly.GOLDFINS + 1):
            q = (i - ly.GOLDFINS / 2) * (dh - 3) / ly.GOLDFINS
            short = i in (0, ly.GOLDFINS)
            k.at(a + (6 if short and i else -6 if short else 0), z + q, 6.6).box(
                da - (14 if short else 0), 1.5, 13.4, "goldal", taper=0.2
            )
        for s in (-1, 1):
            k.at(a + s * (da / 2 - 4.5), z + s * (dh / 2 - 4), 6.6).tube(
                [(3.0, 0), (3.0, 2.2), (0.4, 2.6)], "alu", "z", 10
            )
    px, py, w, h = ly.BLUE
    a, z = ly.spot(px, py)
    da, dh = ly.size(w, h)
    k.at(a, z, 0).box(da, dh, 4.0, "bluedk", z=3.0)
    n = 10
    for i in range(n):
        q = (i - (n - 1) / 2) * (dh - 2.4) / (n - 1)
        edge = i < 3 or i > n - 4
        k.at(a, z + q, 7.0).box(da - (22 if edge else 0), 1.5, 17.0, "blueal", taper=0.2)
    for q in ly.POSTS:
        k.at(*ly.spot(*q), 6.8).tube(
            [(3.0, 0), (3.0, 9), (4.8, 9), (4.8, 13.5), (4.2, 14.2), (1.8, 14.2), (1.8, 12.6)], "alu", "z", 16
        )
        for i in range(3):
            k.tube([(3.0, 1.0 + 2.7 * i), (4.0, 1.7 + 2.7 * i), (3.0, 2.4 + 2.7 * i)], "tin", "z", 12)


def board(m, arts):
    k = on_board(arts)
    gateway_boards.sheet(k, "board", ly.OUTLINE, ly.BOX, "pcbe")
    chips(k)
    discretes(k)
    sockets(k)
    bodies(k)
    coolers(k)
    return [k.make("bits_board", m["inside"])]


def processor(m, arts):
    """Processor with its round cooler: a plate on four screws, a ring of slanting fins round a fan."""
    k = on_board(arts)
    px, py, w, h = ly.CPU
    a, z = ly.spot(px, py)
    da, dh = ly.size(w, h)
    k.at(a, z, 0).box(da * 0.7, dh * 0.7, 6.0, "ivoryd", z=0.2)
    k.at(a, z, 0).box(da, dh, 5.0, "alu", z=6.2, taper=0.6)
    for s in (-1, 1):
        for t in (-1, 1):
            k.at(a + s * (da / 2 - 7.5), z + t * (dh / 2 - 7), 11.2).tube(
                [(4.6, 0), (4.6, 4.0), (4.0, 4.6), (1.9, 4.6), (1.9, 3.4)], "tin", "z", 14
            )
    r, lo, hi, n = 34.0, 11.2, 66.0, 44
    a -= 2.0
    k.at(a, z, 0).tube([(30.0, lo), (30.0, 38.0), (0.5, 38.0)], "turbined", "z", 32)
    for i in range(n):
        for face in (1, -1):
            pts = []
            for u in (lo, hi):
                t = 2 * math.pi * i / n + 0.5 * (u - lo) / (hi - lo)
                pts.append(
                    [
                        (q * math.cos(t + e), q * math.sin(t + e), u)
                        for q, e in ((29.4, -0.036), (r, -0.036), (r, 0.036), (29.4, 0.036))
                    ]
                )
            if face < 0:
                continue
            j = k._add(pts[0] + pts[1])
            for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
                k.poly([j + q for q in f], "turbine")
    k.at(a, z, 0).tube([(18.6, 40), (18.6, 61.0), (17.8, 62.0)], "sblack", "z", 28)
    c = [(18.4 * math.cos(2 * math.pi * i / 28), 18.4 * math.sin(2 * math.pi * i / 28), 62.1) for i in range(28)]
    u0, v0, u1, v1 = k.rects["hub"][0]
    j = k._add(c)
    # the label reads towards the top of the machine, with the front to the right
    k.poly(
        [j + i for i in range(28)],
        [(u0 + (u1 - u0) * (0.5 + x / 37.4), v0 + (v1 - v0) * (0.5 + y / 37.4)) for x, y, _ in c],
    )
    for i in range(7):
        t = 2 * math.pi * i / 7
        q = [
            (18.2 * math.cos(t), 18.2 * math.sin(t), 58.0),
            (28.6 * math.cos(t + 0.16), 28.6 * math.sin(t + 0.16), 58.0),
            (28.6 * math.cos(t + 0.8), 28.6 * math.sin(t + 0.8), 45.0),
            (18.2 * math.cos(t + 0.6), 18.2 * math.sin(t + 0.6), 45.0),
        ]
        j = k._add(q)
        k.poly([j, j + 1, j + 2, j + 3], "blade")
        k.poly([j + 3, j + 2, j + 1, j], "blade")
    k.at()
    ea, ez = ly.spot(*ly.WHITE[2][:2])
    for i, c in enumerate(("wred", "sblack", "wyellow")):
        o = (i - 1) * 1.5
        k.lead(
            [
                (a + 28, z + o, 24),
                (a + 40, z + 4 + o, 12),
                (a + 52, z + 12 + o, 8),
                (ea - 2, ez - 14 + o, 9),
                (ea, ez + o, 9),
            ],
            0.75,
            c,
            5,
            5,
        )
    return [k.make("bits_cpu", m["inside"])]


def memory(m, arts):
    """Four modules; black chips on both faces."""
    k = on_board(arts)
    a0, _ = ly.spot(0, ly.DIMM_PY[0])
    a1, _ = ly.spot(0, ly.DIMM_PY[1])
    mid, w, t = (a0 + a1) / 2 + 1, 82.0, 38.0
    k.at()
    for i in ly.FITTED:
        _, h = ly.spot(ly.DIMMS[i], 0)
        for s, name in ((1, "dimm"), (-1, "dimm_b")):
            y = h + 0.7 * s
            q = [(mid + s * w, y, 5.0), (mid - s * w, y, 5.0), (mid - s * w, y, 5.0 + t), (mid + s * w, y, 5.0 + t)]
            k.at().quad(q, name)
            for j in range(12):
                u = mid + (j - 5.5) * 13.2
                y0, y1 = (h + 0.7, h + 1.9) if s > 0 else (h - 1.9, h - 0.7)
                bx(k, u - 5.6, u + 5.6, y0, y1, 16.0, 38.0, "chip")
            bx(k, mid - 9, mid - 3, *((h + 0.7, h + 2.4) if s > 0 else (h - 2.4, h - 0.7)), 26, 29, "tant")
        bx(k, mid - w, mid + w, h - 0.7, h + 0.7, 5.0 + t, 5.05 + t, "pcbe")
        for q in (-w, w):
            bx(k, mid + q - 0.03, mid + q + 0.03, h - 0.7, h + 0.7, 5, 5 + t, "pcbe")
    return [k.make("bits_ram", m["inside"])]


CARD_AT = (90.0, lay.POCKET - 3.0, ly.CARD_H)


def card(m, arts):
    """Graphics card in slot 2: full length, bright heat sinks on its lower face, a stiffening rail along the free edge."""
    k = Kit(arts, CARD_AT, DOWN)
    ln, high = 312.0, 100.0
    pts = [(0, 11), (40, 11), (40, 0), (168, 0), (168, 11), (ln, 11), (ln, high), (0, high)]
    gateway_boards.sheet(k, "card", pts, (0, 0, ln, high), "pcbe")
    for a, u, w, h, n, r in (
        (95, 52, 62, 58, 14, 15),
        (200, 56, 54, 50, 13, 14),
    ):  # pin coolers, wound inductor, memory
        k.at(a, u, 0).box(w, h, 5.0, "alu", z=1.4)
        for i in range(n):
            for j in range(n):
                if (i + j) % 1 == 0 and r:
                    pass
            q = (i - (n - 1) / 2) * (w - 2) / (n - 1)
            for j in range(4):
                k.at(a + q, u + (j - 1.5) * h / 4, 6.4).box(1.5, h / 4 - 2.2, 9.6, "sheet", taper=0.1)
        for s in (-1, 1):
            k.at(a + s * (w / 2 + 4), u - s * 14, 0).tube([(2.6, 0.2), (2.6, 11), (3.6, 11), (3.6, 13)], "tin", "z", 10)
    k.at(154, 92, 0).box(272, 3.0, 9.0, "alu", z=0.0)
    for a, u in (
        (146, 30),
        (146, 46),
        (146, 62),
        (146, 78),
        (242, 26),
        (242, 42),
        (242, 58),
        (242, 74),
        (44, 30),
        (44, 46),
        (44, 62),
    ):
        k.at(a, u, 0).box(11, 13, 1.2, "chip", z=0.1, taper=0.1)
    k.at(276, 74, 0).box(16, 16, 9.0, "sblack", z=0.2)
    k.at(276, 74, 9.2).tube([(6, 0), (6, 2.0), (3, 2.2)], "copper", "z", 14)
    for a, u in ((262, 40), (268, 26), (286, 40), (286, 26), (254, 86), (294, 60)):
        k.at(a, u, 0).box(7.2, 4.4, 2.8, "tant", z=0.1, taper=0.2)
    k.at(14, 60, 0).box(12, 36, 8, "white", z=0.2)
    k.at(8, 30, 0).box(13, 30, 11, "wblue", z=0.2)
    k.at(308, 56, 0).box(8, 88, 1.2, "alu", z=0.0)
    return [k.make("bits_card", m["inside"])]


__all__ = ["Kit", "bx", "pic"]
