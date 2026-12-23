"""Behind the cards of the opened cabinet: slotted sheet, sockets with guide pins at the open places, bare common wires and jumpers, wiring side
with its bundles, shelves with ringed holes, uprights and busbars; looms in the lower room. Frame of the cabinet. Sources: besm6.sources.md, "Inside"."""

import math
import random

from machines import besm6_inside_layout as inn
from machines import besm6_layout as lay
from machines.besm6_tez import Kit

HALF = lay.OPEN - 6
SHELF_Y = (300, 372)
RING_Y, RING_R, RING_STEP = 336, 15, 45
FEET = lay.CARD_FOOT
BARE_WIRES = (2, 6, 8, 14, 16, 30, 32)  # contacts with a common wire across all sockets


def strip_print(k, x0, x1, z0, z1, y, name, rear=False, part=(0, 1)):
    u0, v0, u1, v1 = k.rects[name][0]
    a, b = u0 + (u1 - u0) * part[0], u0 + (u1 - u0) * part[1]
    p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    k.quad([p[1], p[0], p[3], p[2]] if rear else p, (a, v0, b, v1))


def socket(k, x, foot, number):
    """Brown block with a head above and below, screw, tin number tag, and the two pins that guide a card."""
    y0, y1 = inn.SOCKET
    f = y0 + 3
    top = foot + lay.CARD_H
    k.bar(x - 4.6, x + 4.6, f, y1, foot + 14, top - 14, "brown", "ftd", {"r": "brown_lo"})
    strip_print(k, x - 4.6, x + 4.6, foot + 14, top - 14, f, "socket")
    for z0, z1, s in ((foot - 0.5, foot + 14, -1), (top - 14, top + 3, 1)):
        k.bar(x - 5.6, x + 5.6, f, y1, z0, z1, "brown", "", {"t": "brown_hi", "d": "brown_lo"})
        k.at(x, 0, top - 1.7 if s > 0 else foot + 1.7)
        k.tube([(1.2, 216.4), (1.45, 217), (1.45, f)], "steel", "y", 6)
        if s > 0:
            k.at(x, 0, top - 9)
            k.tube([(2.3, f - 1.0), (2.6, f - 0.4), (2.6, f)], "brass", "y", 9)
            k.bar(-2.2, 2.2, f - 1.15, f - 1.0, -0.3, 0.3, "ink", "b")
        k.at()
    strip_print(k, x - 4.5, x + 4.5, foot + 7, foot + 13, f - 0.4, f"tag{number}")


def jumpers(k, row, a, b, r):
    """Over a run of sockets: bare tinned wires straight across, and insulated ones in arcs from contact to contact."""
    foot, y = FEET[row], inn.SOCKET[0] + 1.0
    x0, x1 = inn.place_x(a) - 7, inn.place_x(b) + 7
    for i in BARE_WIRES:
        z = foot + 136 - 3.55 * i
        k.wire([(x0, y + 1, z), ((x0 + x1) / 2, y + 0.6, z - 0.4), (x1, y + 1, z)], 0.35, "solder", 3)
    for j in range(a, b + 1):
        x = inn.place_x(j) - 2
        for i in range(0, 36, 1 if b > a else 3):
            if i in BARE_WIRES or r.random() < 0.5:
                continue
            z = foot + 136 - 3.55 * i
            k.bar(x - 3.4, x, y, y + 1.6, z - 0.35, z + 0.35, "gold", "blrd")
            dz = r.choice((-1, 0, 1, -2, 2, -4)) * 3.55
            dz = min(max(dz, foot + 16 - z), foot + 138 - z)
            to = min(x + 13, x1)
            pts = [
                (x, y + 0.9, z),
                (x + 4, y + 0.6, z + 0.6),
                (x + 8.5, y + 2, z + dz * 0.4 + 0.6),
                (to, y + 6, z + dz),
            ]
            k.fine(pts, 0.6, r.choice(("cream", "cream", "white", "white", "teal", "ink", "tan")), 3, 2)


def plate(k, row):
    """The slotted sheet with brass eyelets, seen where a place has no socket."""
    foot = FEET[row]
    js = sorted(j for r, j in inn.BARE if r == row)
    if not js:
        return
    x0, x1 = inn.place_x(js[0]) - 7.5, inn.place_x(js[-1]) + 7.5
    y = 266
    for z0, z1 in ((foot - 1, foot + 14), (foot + 139, foot + 161)):
        k.bar(x0, x1, y, y + 1.5, z0, z1, "sheet", "b")
        for j in js:
            k.at(inn.place_x(j), 0, z1 - 6 if z0 < foot else z0 + 6)
            k.tube([(1.2, y - 0.6), (1.9, y - 0.7), (2.6, y - 0.1)], "brass", "y", 10)
            k.at()
    for j in js:
        x = inn.place_x(j)
        k.bar(x - 2.2, x + 2.2, y, y + 1.5, foot + 14, foot + 139, "sheet", "btd")


def front_side(arts, mat):
    """All that one sees through the gaps between the cards."""
    k = Kit(arts)
    r = random.Random(66)
    pulled = {(q[0], q[1]) for q in inn.PULLED.values()}
    f, g = lay.CARD_Y + 0.4, lay.CARD_Y + inn.DEEP
    for row, foot in enumerate(FEET):
        places = lay.runs(lay.CARDS[inn.UNIT][row])
        for a, b in inn.gaps(row):
            x0, x1 = inn.place_x(a) - 7.5, inn.place_x(b) + 7.5
            wide = min(1, (x1 - x0) / 75)
            strip_print(
                k, x0, x1, foot - 6, foot + lay.CARD_H + 6, inn.SOCKET[1], "gap", part=(0.05, 0.05 + 0.9 * wide)
            )
            some = [j for j in range(a, b + 1) if (row, j) not in inn.BARE]
            for j in some:
                socket(k, inn.place_x(j), foot, lay.SLOTS - j)
            if some:
                jumpers(k, row, some[0], some[-1], r)
            for j, name, x, back in (
                (a - 1, "side_ur" if a % 2 else "side_u", x0 - 0.75, False),
                (b + 1, "side_back", x1 + 0.75, True),
            ):
                if 0 <= j < lay.SLOTS and places[j] != "." and (row, j) not in pulled:
                    top = foot + lay.CARD_H
                    q = [(x, f, foot), (x, g, foot), (x, g, top), (x, f, top)]
                    k.quad([q[1], q[0], q[3], q[2]] if back else q, name)
        plate(k, row)
    return k.make("bits_front", mat)


def ring(k, x, y, z):
    n = 8
    rows = [(RING_R - 3, z + 2.2), (RING_R + 0.5, z + 2.4), (RING_R + 1.5, z)]
    a = [
        k._add([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), h) for i in range(n)])
        for r, h in rows
    ]
    for p, q in zip(a, a[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([p + i, q + i, q + j, p + j], "sheet_lo" if p == a[0] else "sheet")
    k.poly([a[0] + i for i in range(n)], "void")


def rear_side(arts, mat):
    k = Kit(arts)
    r = random.Random(1967)
    y = inn.REAR
    for row, foot in enumerate(FEET):
        flip = (0, 1) if row % 2 else (1, 0)
        strip_print(k, -HALF - 14, HALF + 14, foot - 10, foot + 163, y, "rear", True, flip)
        low = FEET[row + 1] + 163 if row < 3 else foot - 42
        strip_print(k, -HALF - 14, HALF + 14, low, foot - 10, y + 1, "bus", True, flip)
        # shelf with ringed holes for the bundles that go from row to row
        z = foot + 158
        k.bar(-HALF, HALF, *SHELF_Y, z, z + 2, "sheet", "", {"b": "steel"})
        n = int(2 * (HALF - 25) / RING_STEP)
        spots = [(i - n / 2) * RING_STEP for i in range(n + 1)]
        for x in spots:
            ring(k, x, RING_Y, z + 2)
        # white wires along the row, black bundle climbing across it, colours between
        for _ in range(14):
            x0 = r.uniform(-HALF + 5, HALF - 420)
            x1 = min(HALF - 5, x0 + r.uniform(300, 900))
            h, v = foot + r.uniform(14, 146), y + r.uniform(3, 16)
            pts = [
                (x0, y + 1, h + r.uniform(-14, 14)),
                (x0 + 22, v, h),
                ((x0 + x1) / 2, v + r.uniform(-2, 3), h + r.gauss(0, 5)),
                (x1 - 22, v, h + r.gauss(0, 6)),
                (x1, y + 1, h + r.uniform(-16, 16)),
            ]
            k.fine(pts, 0.95, r.choice(("white", "white", "cream", "white", "teal", "blue")), 3, 2)
        c = ((-330, 260), (170, 380), (-420, -160), (300, 120))[row]
        for _ in range(9):
            d, e = r.uniform(-7, 7), r.uniform(-5, 5)
            across = c[1] - c[0]
            pts = [
                (c[0] + 4 * d, y + 2, foot + 20 + 3 * d),
                (c[0] + across * 0.3 + d, y + 17 + e * 0.5, foot + 60 + d),
                (c[0] + across * 0.72 + d, y + 19 + e * 0.5, foot + 118 + d),
                (c[1] + d, RING_Y + e, z - 3),
            ]
            k.fine(pts, 1.5, "ink", 4, 3)
        # through the rings: thin bundles down to the sockets, and up to the row above
        for x in spots:
            for _ in range(r.choice((1, 2, 2, 3))):
                d, e = r.uniform(-7, 7), r.uniform(-7, 7)
                drop = r.uniform(30, 125)
                pts = [
                    (x + d, RING_Y + e, z + 3),
                    (x + d * 0.8, RING_Y - 5 + e, z - 18),
                    (x + d * 1.4 + r.uniform(-9, 9), y + 14, z - drop * 0.7),
                    (x + r.uniform(-24, 24), y + 1, z - drop),
                ]
                k.fine(pts, 1.0, r.choice(("white", "white", "cream", "white", "ink", "blue")), 3, 2)
            if row and r.random() < 0.75:
                d, e = r.uniform(-6, 6), r.uniform(-6, 6)
                up = FEET[row - 1] + r.uniform(4, 40)
                col = r.choice(("white", "ink", "blue", "white", "cream"))
                for q in (-1.4, 1.4):
                    pts = [
                        (x + d + q, RING_Y + e, z + 3),
                        (x + d + q, RING_Y + e - 4, z + 24),
                        (x + q + r.uniform(-14, 14), y + 13, (z + up) / 2 + 12),
                        (x + q + r.uniform(-16, 16), y + 1, up),
                    ]
                    k.fine(pts, 1.0, col, 3, 2)
        # supply leads: black, each with a grey sleeve at its lug on the busbars
        if row < 3:
            for x in (-440, -310, -175, -40, 120, 260, 405, 520):
                for i in range(3):
                    zz, dx = foot - 16 - 6 * i, 9 * i + r.uniform(-3, 3)
                    k.wire([(x + dx, y + 2, zz), (x + dx + 5, y + 8, zz - 14)], 2.0, "sleeve", 6)
                    k.fine(
                        [
                            (x + dx + 5, y + 8, zz - 13),
                            (x + dx + 9, y + 13, zz - 34),
                            (x + dx + 4, y + 11, foot - 85),
                            (x + dx + 2, y + 1, foot - 96),
                        ],
                        1.3,
                        "ink",
                        3,
                        2,
                    )
    strip_print(k, -HALF - 14, HALF + 14, FEET[0] + 163, 1876, y, "void_strip", True)
    for i in range(-6, 7):  # aluminium uprights
        k.bar(i * 90 - 5, i * 90 + 5, 384, 392, 936, 1852, "steel", "td", {"l": "sheet", "r": "sheet"})
    for z in (930, 1846):
        k.bar(-HALF, HALF, 380, 394, z, z + 6, "sheet", "")
    # lower room: a dark rail under the last row, looms down to the floor, floor sheet
    k.bar(-HALF, HALF, 262, 300, 900, 908, "void", "")
    k.bar(-HALF - 20, HALF + 20, 44, lay.D - 40, 78, 81, "floor", "d")
    for x, col, w, n in (
        (-392, "loom", 9, 8),
        (-60, "ink", 7, 7),
        (-36, "ink", 7, 7),
        (250, "loom", 9, 8),
        (275, "loom", 7, 7),
        (470, "ink", 8, 7),
    ):
        pts = [
            (x + 30, y + 14, 985),
            (x + 20, 318, 890),
            (x, 322, 690),
            (x - 12, 300, 430),
            (x - 6, 292, 220),
            (x - 10, 296, 81),
        ]
        k.fine(pts, w, col, n, 4)
    return k.make("bits_rear", mat)
