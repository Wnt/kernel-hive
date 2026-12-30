"""NVIDIA GeForce 6800 Ultra DDL for the Power Mac G5: a card nearly as long as the slot allows, with a cooler that takes the
room of the next slot.

Places were read off Apple's photo of the card (Technology Overview of the displays, page 17), straightened with the length of
its AGP contacts: 41 of them, 1 mm apart, are the longest gold strip. The strip next to the bracket is hidden in the photo, so
the full length of 290 mm is an ESTIMATE; the contacts then meet the socket of the logic board.
Page: x from the bracket towards the front, y from the free edge to the contacts.
"""

import math

import geo
from machines.indy import boards as ib
from machines.indy.layout import Board
from machines.g5 import layout as lay
from machines.o2.boards import picture

CARD = Board((290.0, 106.0), (0, 0, 0))
EDGE = 98.0  # the board ends here, the contacts go on
TABS = ((17.5, 25.3), (34.6, 46.9), (49.0, 88.5), (90.2, 111.8), (113.9, 130.8))
HOOK = (133.5, 145.8)


def on(px, py):
    """Pixels of the straightened photo to the page."""
    return 15 + px * 0.206, (py - 200) * 0.19


def _p(px, py, w, h, tall, kind, *lines):
    return (*on(px, py), w, h, tall, kind, 0, lines)


PARTS = [
    _p(965, 305, 22, 19, 9.6, "box:iron"), _p(1115, 490, 11, 10, 4, "box:iron"), _p(1115, 558, 11, 10, 4, "box:iron"), _p(1236, 360, 11, 11, 3, "box:tin"),
    *[_p(775, y, 7.4, 11, 2.4, "box:pale") for y in (258, 390, 522)], *[_p(x, y, 4.6, 5.6, 1.8, "so:h") for y in (280, 332, 413, 462, 548, 592) for x in (778, 812)],
    _p(1255, 520, 7, 7, 1.8, "qfp", "?"), _p(1296, 290, 5, 4, 1.8, "so:v"), _p(1170, 595, 6, 4, 1.6, "so:h"), _p(1290, 630, 5, 5, 1.6, "so:h"), _p(786, 660, 4, 7, 1.6, "so:v"), _p(25, 660, 9, 9, 2, "qfp", "?"),
    _p(70, 232, 6, 5, 1.6, "so:v"), _p(100, 676, 5, 4, 1.6, "so:h"),
]  # fmt: skip
# where the capacitors stand: x, y, radius, height, colour of the band on top
CANS = [(1150, 295, 6.2, 13, "chip"), (1225, 292, 6.2, 13, "chip"), (1050, 405, 6.2, 13, "chip"), (1160, 392, 6.2, 13, "chip")]
CANS += [(x, y, 4.9, 11.4, "purple") for x, y in ((868, 312), (868, 422), (944, 408), (868, 577))]
CANS += [(x, y, 4.9, 11.4, "capblue") for x, y in ((975, 492), (1028, 492), (972, 600), (1030, 600))]
CANS += [(x, y, 4.9, 11.4, "capcyan") for x, y in ((1236, 488), (1232, 602))]
LABELS = [(995, 650, 19, 7), (960, 695, 19, 7), (1115, 700, 19, 6), (1318, 505, 5, 20)]
HOLES = [(838, 222), (830, 688), (880, 695), (1250, 700), (1312, 700), (620, 684)]
C, R = (43.0, 45.0), 33.0  # blower
DUCT = 124.0


def _card(x1, y, z0):
    d = CARD.size[1]
    return lambda px, py, up=0.0: (x1 - px, y + up, z0 + d - py)


def _cooler(k, m, at):
    out = []
    pts = []
    for i in range(25):
        t = math.pi / 2 + math.pi * i / 24
        r = R + max(0.0, i - 12) / 12 * 8
        pts.append((C[0] + r * math.cos(t), C[1] - r * math.sin(t)))
    pts += [(DUCT, 86), (DUCT, 12)]
    flat = [(at(*q)[0], at(*q)[2]) for q in pts]
    y = at(0, 0)[1]
    c = (at(*C)[0], at(*C)[2])
    body = geo.prism("shroud", flat, "y", y + 2.4, y + 15.6, m["bay"], 0.5, 1)
    out.append(geo.cut(body, [geo.cylinder("s", 22.6, y + 3.4, y + 20, "y", None, c, 36)], m["bay"]) or body)
    mid = (at(70, 49)[0], at(70, 49)[2])
    lid = [(mid[0] + (u - mid[0]) * 0.985, mid[1] + (v - mid[1]) * 0.98) for u, v in flat]
    lid = geo.prism("shroud", lid, "y", y + 15.5, y + 16.6, m["pale"], 0.3, 1)
    out.append(geo.cut(lid, [geo.cylinder("s", 22.6, y + 12, y + 20, "y", None, c, 36)], m["pale"]) or lid)
    ring = geo.cylinder("shroud", 28.6, y + 16.5, y + 17.0, "y", m["pale"], c, 40)
    out.append(geo.cut(ring, [geo.cylinder("s", 27.0, y + 12, y + 20, "y", None, c, 40)], m["pale"]) or ring)
    # wheel of the blower with its printed hub
    for i in range(38):
        k.m = geo.Matrix.Translation((c[0], y + 4, c[1])) @ geo.Matrix.Rotation(-math.pi / 2, 4, "X") @ geo.Matrix.Rotation(i * 2 * math.pi / 38, 4, "Z")  # fmt: skip
        k.box(5, 0.7, 10, "header", 19, 0, 0)
    k.at(c[0], y + 4, c[1], rx=-90)
    k.tube([(17, 0), (13, 0.6), (12.4, 8), (11, 9.6), (0, 9.6)], "black", n=26)
    k.at()
    picture(k, "hub", (c[0] + 7.4, y + 13.6, c[1] - 7.4), (-14.8, 0, 0), (0, 0, 14.8), 0.05)
    # dark collar, then the bare fins and their light end
    x, _, z = at(DUCT + 3, 49)
    out.append(geo.box("shroud", (6, 14.6, 76), (x, y + 9.6, z - 38), m["bay"], 0.4, 1))
    for i in range(27):
        x, _, z = at(DUCT + 17, 15 + i * 2.6)
        k.box(22, 12.4, 0.7, "fin", x, y + 8.6, z - 0.35, floor=True)
    x, _, z = at(DUCT + 17, 49)
    k.box(23, 1.6, 71, "tin", x, y + 2, z - 35.5, floor=True)
    x, _, z = at(DUCT + 28.6, 49)
    k.box(1.4, 13, 71, "pale", x, y + 8.8, z - 35.5, floor=True)
    for o in out:
        dark = o.data.materials[0].name == m["bay"].name
        o.data.materials.clear()
        o.data.materials.append(m["print"])
        ib.swatch(o, k.rects["black" if dark else "shroud"][0])
    for q in ((14, 27), (14, 62), (66, 14), (66, 84), (121, 14), (121, 84)):  # rivets of the lid
        k.at(*at(*q, 16.6), rx=-90)
        k.tube([(1.3, 0), (1.3, 0.3), (0, 0.4)], "silver", n=10)
    k.at()
    return out


def graphics_card(m, arts):
    """The card lies flat over the divider, parts upwards. Its bracket and sockets come from the closed model."""
    k = ib.loose(arts)
    w, d = CARD.size
    x1, y, z0 = 206.0, 303.6, lay.FACE + 5
    at = _card(x1, y, z0)
    e = d - EDGE
    k.box(w, 1.6, EDGE, "cardblue", x1 - w / 2, y - 0.8, z0 + e, floor=True)
    picture(k, "card", (x1, y, z0 + e), (-w, 0, 0), (0, 0, EDGE), 0.02, (0, e / d, 1, 1))
    picture(k, "cardback", (x1 - w, y - 1.6, z0 + e), (w, 0, 0), (0, 0, EDGE), 0.02, (0, e / d, 1, 1))
    for a, b in (*TABS, HOOK):
        gold = (a, b) != HOOK
        k.box(b - a, 1.6, e, "goldtab" if gold else "cardblue", x1 - (a + b) / 2, y - 0.8, z0, floor=True)
        if gold:
            picture(k, "card", (x1 - a, y, z0), (a - b, 0, 0), (0, 0, e), 0.02, (a / w, 0, b / w, e / d))
            picture(k, "card", (x1 - b, y - 1.6, z0), (b - a, 0, 0), (0, 0, e), 0.02, (b / w, 0, a / w, e / d))
    for px, py, a, b, tall, *_ in PARTS:
        x, _, z = at(px, py)
        k.box(a, tall, b, "chip", x, y + tall / 2, z - b / 2, floor=True)
        part = ((px - a / 2) / w, 1 - (py + b / 2) / d, (px + a / 2) / w, 1 - (py - b / 2) / d)
        picture(k, "card", (x + a / 2, y + tall, z - b / 2), (-a, 0, 0), (0, 0, b), 0.02, part)
    for px, py, r, tall, band in CANS:
        k.at(*at(*on(px, py)), rx=-90)
        k.tube([(r + 0.3, 0), (r + 0.3, 1.2), (r, 1.2), (r, tall - 2), (r * 0.93, tall - 1.6), (r, tall - 1.2), (r, tall - 0.4), (r * 0.9, tall)], "silver", n=18)  # fmt: skip
        k.tube([(r * 0.9, tall), (0, tall)], "white", n=18)
        x, _, z = at(*on(px, py))
        pts = [(-0.84, 0.18), (0.84, 0.18), (0.56, 0.66), (-0.56, 0.66)]
        k.at()
        k.quad([(x + a * r, y + tall + 0.05, z - b * r) for a, b in pts], k.rects[band][0])
    k.at()
    out = _cooler(k, m, at)
    # finned sinks on the memory along the free edge
    x, _, z = at(77, 5)
    k.box(62, 2, 10, "tin", x, y + 3, z - 5, floor=True)
    for i in range(14):
        x = at(48 + i * 4.4, 0)[0]
        k.box(1.4, 11, 10, "tin", x, y + 8.6, z - 5, floor=True)
    # lead of the blower to its white plug
    a = at(20, 74, 5)
    b = at(46, 87, 6)
    for s in (0, 1):
        way = [tuple(p + (q - p) * i / 14 for p, q in zip(a, b, strict=True)) for i in range(15)]
        way = [(p[0], p[1] + math.cos(i * 1.57 + s * math.pi), p[2] + math.sin(i * 1.57 + s * math.pi)) for i, p in enumerate(way)]
        k.wire(way, 0.7, "black" if s else "red", 6)
    x, _, z = at(48, 88)
    k.box(6, 7, 5, "white", x, y + 3.5, z - 2.5, floor=True)
    # sockets behind the bracket
    for py in (26.1, 73.0):
        x, _, z = at(4.5, py)
        k.box(8, 10, 38, "silver", x, y + 5.2, z - 19, floor=True)
    return [*out, k.make("bits", m["print"])]


def busy():
    more = [(*on(x, y), 2 * r + 2, 2 * r + 2) for x, y, r, *_ in CANS] + [(*on(x, y), w + 2, h + 2) for x, y, w, h in LABELS]
    return [q[:4] for q in PARTS] + more + [(70, 48, 170, 80), (80, 102, 160, 12)]
