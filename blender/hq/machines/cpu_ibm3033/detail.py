"""Parts that come out of the opened IBM 3033 Processor: cards, a board, a regulator with its cold plate, a supply, a blower.

The look of cards, boards and the regulator follows photos of System/370 parts (a museum's pictures of a card, a board and a water cooled
regulator of 1974). Such parts were common to the family; that the 3033 had the very same ones is an ESTIMATE.
"""

import random

from machines.cpu_ibm3033 import layout as lay
from machines.cpu_ibm3033.art import LETTERS
from machines.cpu_ibm3033.gate import REG_FRONT
from machines.cpu_ibm3033.kit import cos, sin
from machines.cpu_ibm3033.layout import BOARD, BOARD_H, CARD_D, IN1, PLANE, REG

PLUG = 7  # how deep a card sits in its socket


def card_x(x, i):
    return x + BOARD[0] + 7 + lay.PITCH * i


def tops(k, x, z, letter):
    """The two black handles of a card with the letter of its place between them."""
    y = PLANE - CARD_D
    for a, b in ((z - 86, z - 4), (z - 182, z - 100)):
        k.slab(x - 2, x + 9.4, y, y + 11, a, b, "plastic")
    k.slab(x - 0.5, x + 7.5, y + 2, y + 10, z - 100, z - 86, "plastic")
    k.front(f"card{letter}", x, x + 7, z - 98.5, z - 87.5, y + 1.6)


def card_edge(k, x, z, i, rnd):
    """A card in its board: its edge, handles and the outline of its modules."""
    k.slab(x, x + 1.6, PLANE - CARD_D + 10, PLANE - 1, z - 184, z - 2, "card", floor=False)
    tops(k, x, z, LETTERS[i])
    col = rnd.choice(("module", "module", "smallred", "smallgreen"))
    for a, b in ((z - 88, z - 12), (z - 176, z - 100)):
        k.slab(
            x + 1.6, x + 6.6, PLANE - CARD_D + 14, PLANE - 24, a, b, col if rnd.random() < 0.8 else "deep", floor=False
        )


def card_full(k, x, z, i):
    """One card with its square metal modules and the small parts between them."""
    rnd = random.Random(38)
    y0, y1 = PLANE - CARD_D + 10, PLANE - 1
    k.slab(x, x + 1.6, y0, y1 - 14, z - 184, z - 2, "card")
    k.slab(x - 1.4, x + 3.4, y1 - 14, y1, z - 180, z - 6, "edge")
    tops(k, x, z, LETTERS[i])
    for r in range(11):
        for c in range(5):
            y, zz = y0 + 12 + 16 * c, z - 15 - 16 * r
            q = rnd.random()
            if q < 0.72:
                k.slab(x + 1.6, x + 6.8, y - 6.3, y + 6.3, zz - 6.3, zz + 6.3, "module", floor=False)
                k.slab(x + 6.8, x + 6.9, y - 4.6, y + 4.6, zz - 1, zz + 0.6, "deep", floor=False)
                k.slab(x + 6.8, x + 6.9, y - 4.6, y + 2, zz + 2, zz + 3.2, "deep", floor=False)
            elif q < 0.9:
                k.slab(
                    x + 1.6,
                    x + 5,
                    y - 2.4,
                    y + 2.4,
                    zz - 6.4,
                    zz + 6.4,
                    rnd.choice(("smallred", "smallgreen", "smallred")),
                    floor=False,
                )
            for s in (-1, 1):
                k.slab(x - 0.7, x, y - 5, y + 5, zz + s * 5 - 0.5, zz + s * 5 + 0.5, "copper", floor=False)


def board(k, x, z, open_socket):
    """A board out of its gate: black frame with ribs, twelve sockets, the pin side behind."""
    a, b = x + BOARD[0], x + BOARD[1]
    k.block(a, b, PLANE - 0.6, PLANE + 9, z - BOARD_H, z, "plastic")
    k.rear("pins", a + 3, b - 3, z - BOARD_H + 3, z - 3, PLANE + 9.4)
    for c, d in ((z - 6, z), (z - BOARD_H, z - BOARD_H + 6)):
        k.slab(a, b, PLANE - 8, PLANE, c, d, "plastic")
    for i in range(12):
        q = card_x(x, i)
        k.slab(
            q - 2.6,
            q + 4.4,
            PLANE - 5 if i == open_socket else PLANE - 0.9,
            PLANE,
            z - 182,
            z - 8,
            "gold" if i == open_socket else "plastic",
        )
    for i in range(24):  # pins that stand out behind
        q = a + 8 + 7.4 * i
        for zz in (z - 60, z - 130):
            k.slab(q, q + 0.8, PLANE + 9, PLANE + 18, zz, zz + 0.8, "gold")
    for s in (a + 5, b - 5):
        for zz in (z - 3, z - BOARD_H + 3):
            k.at(s, PLANE - 9.5, zz).tube([(2.6, 0), (3.2, 1.5)], "steel", "y", 8)
    k.at()


def regulator(k, x, z):
    """The regulator: on its right face the copper cold plate with sixteen power transistors, on the left the control card."""
    x0, x1, y0, y1, zb = x + REG[0], x + REG[1], REG_FRONT, PLANE, z - BOARD_H
    m = x0 + 26
    for a, b in ((y0, y0 + 20), (y1 - 20, y1 - 1)):  # black side rails
        k.slab(x0, x1 - 6, a, b, zb + 4, z - 2, "plastic", 1.5)
    k.slab(x0 + 20, x0 + 22, y0 + 20, y1 - 20, zb + 18, z - 6, "board")
    k.slab(m, m + 9, y0 + 24, y1 - 34, zb + 20, z - 8, "copper", 1)
    f = m + 9
    for c in range(3):
        for r in range(6):
            if c == 1 and r == 5 or c == 0 and r == 0:
                continue
            yy = y0 + 48 + 47 * c
            zz = zb + 36 + 26 * r + (4 if c == 2 else 0)
            if zz > z - 18:
                continue
            k.at(f, yy, zz).tube([(12.4, 0), (12.4, 1.8)], "white", "x", 10)
            k.at(f, yy, zz).tube([(10.4, 1.8), (10.4, 8), (8.8, 9.6)], "can", "x", 14)
            for s in (-1, 1):
                k.at(f, yy + 15 * s, zz).tube([(3.2, 0), (3.2, 3.2)], "brass", "x", 6)
    k.at()
    # copper tube: a loop above the plate and two ends below, with couplings to the two pipes
    p = m + 4
    k.bend(
        [
            (p, y0 + 70, z - 8),
            (p, y0 + 70, z + 2),
            (p, y0 + 78, z + 5),
            (p, y0 + 112, z + 5),
            (p, y0 + 120, z + 2),
            (p, y0 + 120, z - 8),
        ],
        3.6,
        "copper",
        8,
        3,
    )
    for s, e in ((y0 + 60, y0 + 26), (y0 + 130, y0 + 50)):
        k.bend(
            [
                (p, s, zb + 22),
                (p, s - 3, zb + 10),
                (p, s - 12, zb + 6),
                (p, e + 8, zb + 6),
                (p - 6, e, zb + 8),
                (x0 + 6, e, zb + 12),
                (x0 + 1, e, zb + 12),
            ],
            3.6,
            "copper",
            8,
            3,
        )
        k.at(x0 + 1, e, zb + 12).tube([(6, 0), (7, 1.5), (7, 9), (5.6, 11)], "brass", "x", 8)
        k.at()
    # parts at the plug side
    for i in range(3):
        k.slab(m + 2, m + 14, y1 - 32, y1 - 22, zb + 60 + 32 * i, zb + 84 + 32 * i, "resistor", 1.5)
        k.slab(m + 2.5, m + 14.4, y1 - 32.4, y1 - 21.6, zb + 66 + 32 * i, zb + 68 + 32 * i, "deep")
    k.bend(
        [
            (m + 10, y1 - 27, zb + 140),
            (m + 18, y1 - 34, zb + 156),
            (f + 14, y1 - 56, zb + 160),
            (f + 8, y0 + 95, zb + 172),
        ],
        1.6,
        "wireblack",
        5,
        3,
    )
    k.slab(f, f + 9, y0 + 82, y0 + 100, zb + 164, zb + 180, "charcoal", 1)
    # control card on the other side
    c0 = x0 + 8
    k.slab(c0, c0 + 1.6, y0 + 44, y0 + 150, zb + 24, z - 30, "card")
    k.slab(c0 - 4, c0 + 12, y0 + 40, y0 + 166, z - 32, z - 22, "white")
    rnd = random.Random(1974)
    for r in range(6):
        for c in range(4):
            yy, zz = y0 + 58 + 26 * c, zb + 38 + 17 * r
            if (q := rnd.random()) < 0.35:
                k.at(c0, yy, zz).tube([(4.4, -6), (4.6, -5), (4.6, 0)], "can", "x", 8)
                k.at()
            else:
                k.slab(c0 - 4, c0, yy - 8, yy + 8, zz - 2, zz + 2, "resistor" if q < 0.8 else "phenol")
    # its front edge as in the closed machine
    k.front("regulator", x0, x1 - 6, zb + 4, z - 2, y0 - 0.4)


def cover_open(k, x, z, name):
    """The cover of a board as it is in the hand: thin tinned sheet, strips of foam inside."""
    a, b, y = x + BOARD[0] - 1, x + BOARD[1] + 1, PLANE - CARD_D - 14
    lo, hi = z - BOARD_H + 1, z - 1
    k.block(a, b, y, y + 1.4, lo, hi, "tin", "cover1", rear=True)
    for c, d, e, f in (
        (a, b, hi - 1.2, hi),
        (a, b, lo, lo + 1.2),
        (a, a + 1.2, lo + 1.2, hi - 1.2),
        (b - 1.2, b, lo + 1.2, hi - 1.2),
    ):
        k.slab(c, d, y + 1.4, PLANE - 8, e, f, "tin")
    for i in range(3):
        k.slab(a + 6, b - 6, y + 1.4, y + 9, lo + 14 + 58 * i, lo + 58 + 58 * i, "foam")
    k.front(f"at{name}", a + 12, a + 32, z - 26, z - 12, y - 0.5)
    for q in (a + 40, b - 40):
        for c, d in ((z - 7, z + 3), (z - BOARD_H - 3, z - BOARD_H + 7)):
            k.slab(q - 9, q + 9, y - 4, y + 8, c, d, "steel")


def blower(k, x, y, z):
    """Double inlet blower: two scrolls on the shaft of the motor between them, on a mounting plate."""
    k.slab(x - 235, x + 235, y - 115, y + 115, z, z + 5, "steel")
    for s in (-1, 1):
        a, b = sorted((x + s * 78, x + s * 200))
        pts = [(y - 66, z + 5), (y + 66, z + 5)] + [
            (y + 66 * cos(t), z + 74 + (62 + t / 40) * sin(t)) for t in range(0, 181, 15)
        ]
        k.ex(pts, a, b, "blower")
        o = b if s > 0 else a
        k.on((o, y, z + 74), (0, s, 0))
        k.ring(42, 48, 0, 5, "steel", 20)
        k.tube([(42, 0.4), (42, 0.6)], "deep", "z", 20)
        for i in range(14):  # blades of the wheel
            t = 360 * i / 14
            n0 = k._add(
                [
                    (30 * cos(t), 30 * sin(t), 1),
                    (40 * cos(t + 12), 40 * sin(t + 12), 1),
                    (40 * cos(t + 20), 40 * sin(t + 20), 1),
                    (30 * cos(t + 8), 30 * sin(t + 8), 1),
                ]
            )
            k.poly([n0, n0 + 1, n0 + 2, n0 + 3], "can")
        k.tube([(9, 0.8), (9, 4)], "steel", "z", 10)
        k.at()
    k.at(x, y, z + 74).tube([(30, -78), (44, -70), (46, -58), (46, 58), (44, 70), (30, 78)], "charcoal", "x", 18)
    k.at()
    k.slab(x - 34, x + 34, y - 40, y + 40, z + 5, z + 34, "core")
    k.slab(x - 26, x + 26, y - 72, y - 44, z + 60, z + 96, "chassis", 2)
    k.bend(
        [(x, y - 72, z + 74), (x - 10, y - 92, z + 60), (x - 60, y - 98, z + 22), (x - 66, y - 104, z + 14)],
        4,
        "wireblack",
        6,
        4,
    )
    k.slab(x - 84, x - 50, y - 113, y - 95, z + 5, z + 22, "white")
    for a in (x - 224, x + 224):
        for b in (y - 104, y + 104):
            k.at(a, b, z + 5).tube([(5, 0), (4, 3)], "brass", "z", 6)
    k.at()


def supply_inside(k, box):
    """What stands in the chassis of PS5: transformer, chokes, filter capacitors, rectifiers on their heat sinks."""
    x0, x1, z0, z1, y0 = box
    y1 = IN1 - 62
    t = 118
    e = x1 - t
    k.slab(x0, e, y0, y1, z0, z0 + 3, "chassis")
    k.slab(x0, x0 + 2, y0, y1, z0 + 3, z1 - 3, "chassis")
    k.slab(e - 2, e, y0, y1, z0 + 3, z1 - 3, "chassis")
    k.slab(x0 + 2, e - 2, y1 - 2, y1, z0 + 3, z1 - 3, "chassis")
    cx = x0 + 165
    k.slab(cx - 58, cx + 58, y1 - 170, y1 - 60, z0 + 3, z0 + 28, "core")
    k.slab(cx - 58, cx + 58, y1 - 170, y1 - 60, z1 - 66, z1 - 42, "core")
    for q in (-36, 36):
        k.slab(cx + q - 22, cx + q + 22, y1 - 184, y1 - 46, z0 + 28, z1 - 66, "coil", 5)
        k.slab(cx + q - 22.4, cx + q + 22.4, y1 - 184.4, y1 - 45.6, z0 + 74, z0 + 86, "yellow")
    for i in range(5):
        for j in range(2):
            a, b = x0 + 256 + 33 * i, y0 + 46 + 66 * j
            k.at(a, b, z0 + 3).tube(
                [(15, 0), (15, 128), (13, 131, "deep")], "can" if (i + j) % 3 else "wireblack", "z", 14
            )
            for s in (-5, 5):
                k.at(a + s, b, z0 + 134).tube([(2.6, 0), (2.6, 6)], "brass", "z", 6)
        k.at()
    k.slab(x0 + 246, min(x0 + 406, e - 10), y0 + 50, y0 + 58, z0 + 139, z0 + 142, "copper")
    k.slab(x0 + 246, min(x0 + 406, e - 10), y0 + 100, y0 + 108, z0 + 139, z0 + 142, "copper")
    for i in range(9):  # rectifier heat sink behind the capacitors
        a = x0 + 250 + 15 * i
        k.slab(a, a + 3, y1 - 150, y1 - 50, z0 + 40, z0 + 120, "core")
    k.slab(x0 + 246, x0 + 380, y1 - 104, y1 - 96, z0 + 30, z0 + 128, "core")
    for i in range(3):
        k.at(x0 + 272 + 42 * i, y1 - 104, z0 + 132).tube([(9, -8), (9, 8), (5, 10), (5, 18)], "brass", "z", 8)
    k.at()
    for i in range(3):
        k.bend(
            [
                (x0 + 272 + 42 * i, y1 - 104, z0 + 150),
                (x0 + 262 + 30 * i, y1 - 110, z1 - 24),
                (cx + 20 - 20 * i, y1 - 110, z1 - 26),
                (cx + 30 - 25 * i, y1 - 110, z1 - 44),
            ],
            3.6,
            ("wirered", "wireblack", "yellow")[i],
            6,
            4,
        )
    k.slab(x0 + 100, x0 + 236, y0 + 22, y0 + 24, z0 + 20, z1 - 36, "board")
    rnd = random.Random(5)
    for i in range(6):
        for j in range(5):
            a, b = x0 + 114 + 21 * i, z0 + 32 + 21 * j
            q = rnd.random()
            if q < 0.3:
                k.at(a, y0 + 22, b).tube([(6, -14), (6, 0)], "can", "y", 8)
                k.at()
            else:
                k.slab(
                    a - 7,
                    a + 7,
                    y0 + 17,
                    y0 + 22,
                    b - 2.4,
                    b + 2.4,
                    rnd.choice(("resistor", "phenol", "deep", "smallgreen")),
                )


def supply_cover(k, box):
    """Perforated front and top of PS5, one bent sheet."""
    x0, x1, z0, z1, y0 = box
    y1, e = IN1 - 62, x1 - 118
    k.slab(x0 + 0.5, e - 0.5, y0, y1 - 1, z1 - 2.5, z1, "chassis")
    k.tiled("top", "holes", x0 + 30, e - 30, y0 + 40, y1 - 40, z1 + 0.4, (100, 60))
    k.slab(x0 + 92, e - 0.5, y0 - 0.2, y0 + 2, z0 + 4, z1 - 2.5, "chassis")
    k.tiled("front", "holes", x0 + 96, e - 8, z0 + 10, z1 - 10, y0 - 0.5, (100, 60))


def supply_end(k, name, box):
    """Heat sink at the left and the output blocks at the right, both on the chassis."""
    x0, x1, z0, z1, y0 = box
    t = 118
    k.slab(x0, x0 + 91, y0, y0 + 3, z0 + 3, z1 - 3, "chassis")
    for i in range(9):
        q = x0 + 8 + 78 * i / 9
        k.slab(q, q + 3.4, y0 - 34, y0, z0 + 12, z1 - 40, "core")
    k.front(name, x0 + 28, x0 + 62, z1 - 26, z1 - 13, y0 - 0.6)
    k.slab(x1 - t, x1, y0 + 26, IN1 - 62, z0, z1, "charcoal")
    m = (z0 + z1) / 2
    for e, z in (("E1", m + 48), ("E2", m - 48)):
        k.slab(x1 - t + 22, x1 - 16, y0 + 4, y0 + 26, z - 26, z + 18, "phenol")
        k.front(e, x1 - t + 60, x1 - t + 76, z + 20, z + 30, y0 + 25.4)
        for q in (x1 - t + 44, x1 - 38):
            k.slab(q - 12, q + 12, y0 - 1, y0 + 4, z - 20, z + 12, "copper")
            k.at(q, y0 - 1, z).tube([(6, -7), (6, 0)], "brass", "y", 8)
            k.at()


def swing_gate(k, x0, x1, y0, face=1):
    """One of the four gates of frame 05: three columns of six boards in a frame, cards to one side, pins to the other."""
    z0, z1, t = 150, 1690, 34
    for a, b in ((x0, x0 + t), (x1 - t, x1)):
        k.slab(a, b, y0 + 40, y0 + 90, z0, z1, "frame")
    for z in (z0, z1 - t):
        k.slab(x0 + t, x1 - t, y0 + 40, y0 + 90, z, z + t, "frame")
    k.slab(x0 + t, x1 - t, y0 + 53, y0 + 55, z0 + t, z1 - t, "frame")  # closes the frame between the boards
    w = (x1 - x0 - 2 * t) / 3
    h = (z1 - z0 - 2 * t) / 6
    for c in range(3):
        a = x0 + t + w * c
        k.slab(a + 196, a + w - 2, y0 + 36, y0 + 48, z0 + t, z1 - t, "flatdark" if c % 2 else "flatcable")
        for r in range(6):
            z = z0 + t + h * r + 22
            q = y0 + 50
            k.slab(a + 2, a + 192, q, q + 10, z - 4, z + 194, "plastic")
            if face > 0:
                k.block(a + 6, a + 188, q - 48, q, z, z + 188, "deep", f"cards{(c + r) % 3}")
                k.rear("pins", a + 5, a + 189, z, z + 190, q + 10.4)
            else:
                k.front("pins", a + 5, a + 189, z, z + 190, q - 0.4)
                k.block(a + 6, a + 188, q + 10, q + 58, z, z + 188, "deep")
                k.rear(f"cards{(c + r) % 3}", a + 6, a + 188, z, z + 188, q + 58.4)
            for i in range(2):
                zz = z + 60 + 70 * i
                k.ribbon(
                    [(a + 214, y0 + 34, zz), (a + 204, y0 + 14, zz), (a + 192, y0 + 14, zz), (a + 189, y0 + 44, zz)],
                    (0, 0, 24),
                    2.4,
                    "flatcable" if (r + i) % 2 else "flatdark",
                    2,
                )
    for i in range(4):  # cables to the hinge side
        k.bend(
            [
                (x1 - 60 - 12 * i, y0 + 30, 1650 - 10 * i),
                (x1 - 20, y0 + 22, 1500),
                (x1 - 12, y0 + 26 + 7 * i, 900),
                (x1 - 16, y0 + 40 + 6 * i, 180),
            ],
            5,
            "flatdark" if i % 2 else "flatcable",
            5,
            3,
        )


def tailgate(k, x0, x1, y0):
    """Tailgates 05Q above and 05T below, where the channel cables arrive from under the floor."""
    k.slab(x0, x1, y0 + 40, y0 + 46, 820, 1700, "chassis")
    k.tiled("front", "sockets", x0 + 10, x1 - 10, 832, 1690, y0 + 39.5, (120, 200))
    k.slab(x0, x1, y0 + 40, y0 + 46, 300, 800, "chassis")
    n = 10
    for i in range(n):  # bus and tag plugs, blocks A to K
        for j in range(2):
            a, z = x0 + 34 + (x1 - x0 - 68) * i / (n - 1), 690 - 210 * j
            k.slab(a - 13, a + 13, y0 - 4, y0 + 40, z - 62, z + 40, "charcoal", 2)
            k.slab(a - 13.4, a + 13.4, y0 - 4.4, y0 + 8, z - 4, z + 14, "white")
            k.bend(
                [
                    (a, y0 + 16, z - 60),
                    (a, y0 + 8, z - 130),
                    (a + 3 * j, y0 - 6 - 24 * j, 330 if j == 0 else 300),
                    (a, y0 + 10 - 10 * j, 120),
                ],
                10,
                "flatdark" if j else "wireblack",
                7,
                3,
            )
