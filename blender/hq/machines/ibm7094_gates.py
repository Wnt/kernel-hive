"""Rear of the 7151 console after figure 7.6-1 of IBM 223-6895: gates A to H side by side, the power supply in A, SMS cards in B to G and the
tail gate with its cable connectors in H. A gate stands on edge, front to back: cards look to +x, wrapped pins to -x."""

import random

from machines import ibm7094_inprint as pr
from machines import ibm7094_ink as ink
from machines import ibm7094_layout as lay
from machines.ibm7094_wire import W

COLS, ROWS = 17, 8
Y0, Y1 = 204, 482
Z0, Z1 = lay.GATE_Z[0] + 12, lay.GATE_Z[1] - 20
FW, FH = 262, 584
MID = (Y0 + Y1) / 2, (Z0 + Z1) / 2
ONE = (2, 9)


def at(i):
    return lay.W - 42 - lay.GATE_W * (i + 0.5)


def biscuit(k):
    """Signal connector with 40 contacts round a square latch."""
    p = ink.Pic(58, 56, k, "#cfc7ae")
    for r in range(7):
        for c in range(7):
            if 1 < r < 5 and 1 < c < 5:
                continue
            x, y = 7 + 7.3 * c, 6 + 7.3 * r
            pr.line(p, [(x - 2, y + 2), (x + 2, y - 2)], 1.9, "#4a3d22")
            pr.line(p, [(x - 1.6, y + 1.6), (x + 1.6, y - 1.6)], 0.9, "#c0a04a")
    p.rect(20, 19, 38, 37, "#6f7272")
    p.rect(22, 21, 36, 35, "#a9aba8")
    for x, y in ((25, 24), (33, 24), (25, 32), (33, 32)):
        pr.dot(p, x, y, 1.6, "#2a2a2c")
    return p.done()


def sheet(a):
    s = ink.Sheet("ibm7094_gates", 2048, 1280, pr.FLAT)
    s.feed()
    s.add("wires", pr.wrapped(1.8, FW, FH, COLS, ROWS, 7151, 300), 0.6)
    s.add("sockets", pr.sockets(1.8, FW, FH, COLS, ROWS), 0.6)
    for i, seed in enumerate((3, 8, 21)):
        s.add(f"card_{i}", pr.card(2.4, seed), 0.55)
    s.add("card_back", pr.card(2.4, 5, True), 0.5)
    s.add("biscuit", biscuit(3), 0.5)
    s.add("holes", pr.holes(2, 90, 60), 0.5, 0.2)
    s.add("lams", pr.stripes(2.4, 40, 60, 20), 0.45, 0.4)
    return {"gates": s.save(a)}


def frame(k, x):
    """Steel frame of a gate with its slide, handle and rear edge."""
    k.at(x)
    k.slab(-78, 60, Y0, Y0 + 3, Z0, Z1, "gate")
    k.slab(-78, 60, Y1 - 3, Y1, Z0, Z1, "gate")
    k.slab(-78, 60, Y0 + 3, Y1 - 3, Z0, Z0 + 3, "gate")
    k.slab(-78, 60, Y0 + 3, Y1 - 3, Z1 - 3, Z1, "gate")
    k.slab(-40, -20, Y0 - 6, Y1 + 4, Z1 + 1, Z1 + 5, "steel")
    k.wire([(-10, Y1, 470), (-10, Y1 + 24, 470), (-10, Y1 + 24, 390), (-10, Y1, 390)], 3.2, "bright", 6)
    for z in (Z0 + 20, Z1 - 20):
        k.on((x + 44, Y1, z), (-1, 0, 0)).screw(0, 0, 0, 5)
    k.at(x)


def edge(k, x, rnd):
    """What shows at the shut gate's edge: looms that come up from the floor of the console and turn in."""
    for i in range(3):
        u = x + 20 - 26 * i
        k.loom(
            [(u, Y1 + 5, Z0 + 6), (u + 3, Y1 + 9, 280), (u - 3, Y1 + 9, 420), (u + 2, Y1 + 5, 560 + 50 * i)],
            ("yellow", "yellow", rnd.choice(("white", "red"))),
            2.4,
            5,
            per=3,
            ties=(1, 2),
        )


def gate(arts, mat, i, full):
    """One card gate; only a gate that comes out has all its cards and loose wires."""
    k = W(arts["gates"], mat)
    rnd = random.Random(80 + i)
    x = at(i)
    k.at()
    frame(k, x)
    k.on((x - 58, *MID), (0, 1, 0)).label("sockets", FW, FH)
    dx, dz = FW / COLS, FH / ROWS
    for r in range(ROWS + 1):
        k.slab(-FW / 2, FW / 2, FH / 2 - dz * r - 1.8, FH / 2 - dz * r + 1.8, 0, 10, "alu")
    for r in range(ROWS):
        for c in range(COLS):
            if (r, c) == ONE and full or rnd.random() < 0.1 or (not full and c < COLS - 2):
                continue
            k.on((x - 57, *MID), (0, 1, 0))
            k.sms(
                -FW / 2 + dx * (c + 0.5),
                FH / 2 - dz * (r + 1) + 5,
                2,
                f"card_{rnd.randrange(3)}",
                rnd,
                4 if full else 0,
            )
    k.on((x - 62, *MID), (0, -1, 0)).label("wires", FW, FH)
    for r in range(ROWS + 1):
        k.slab(-FW / 2, FW / 2, FH / 2 - dz * r - 1.6, FH / 2 - dz * r + 1.6, 0, 3, "alu")
    if full:
        loose(k, rnd, 230)
    k.at()
    edge(k, x, rnd)
    return [k.out(f"gate_{'abcdefgh'[i]}")]


def loose(k, rnd, n):
    """The uppermost wrapped wires, over the printed field."""
    dx, dy = FW / COLS, FH / ROWS

    def pin(r, c):
        q = rnd.randrange(16)
        return -FW / 2 + dx * (c + 0.35 + 0.3 * (q % 2)), FH / 2 - dy * (r + 0.12 + 0.05 * q)

    for i in range(n):
        r, c = rnd.randrange(ROWS), rnd.randrange(COLS)
        x0, y0 = pin(r, c)
        x1, y1 = pin(min(ROWS - 1, r + (0, 1, 3)[i % 3]), rnd.randrange(COLS) if i % 3 < 2 else c)
        m, h = (y0 + y1) / 2 + rnd.uniform(-8, 8), rnd.uniform(4, 11)
        k.cord(
            [(x0, y0, 0.4), (x0 + (x1 - x0) * 0.15, m, h), (x0 + (x1 - x0) * 0.85, m, h + 1), (x1, y1, 0.4)],
            0.8,
            "yellow",
            3,
            2,
        )


def card(arts, mat, i):
    k = W(arts["gates"], mat)
    k.on((at(i) - 57, *MID), (0, 1, 0))
    k.sms(
        -FW / 2 + FW / COLS * (ONE[1] + 0.5), FH / 2 - FH / ROWS * (ONE[0] + 1) + 5, 2, "card_1", random.Random(4), 10
    )
    return [k.out("sms_card")]


def tail(arts, mat):
    """Tail gate in H: four columns between rails, three signal connectors at the foot of each, and three power connectors below at a slant."""
    k = W(arts["gates"], mat)
    rnd = random.Random(12)
    x = at(7) - 20
    k.at(x)
    k.slab(-3, 0, Y0, Y1, Z0 + 60, Z1, "sheet")
    k.slab(-3, 40, Y0, Y0 + 3, Z0 + 60, Z1, "gate")
    k.slab(-3, 40, Y1 - 3, Y1, Z0 + 60, Z1, "gate")
    k.slab(-24, 34, Y0, Y1, Z0, Z0 + 4, "gate")
    k.slab(0, 34, Y0, Y0 + 3, Z0 + 4, Z0 + 60, "gate")
    k.slab(0, 34, Y1 - 3, Y1, Z0 + 4, Z0 + 60, "gate")
    k.on((x - 3, MID[0], 0), (0, -1, 0))
    top = Z1
    for c in range(5):
        u = -132 + 66 * c
        k.slab(u - 4, u + 4, Z0 + 66, top - 6, 0, 16, "alu", 0.6)
        for v in (Z0 + 74, top - 16):
            k.screw(u, v, 16, 3.6)
    k.slab(-132, 132, top - 30, top - 14, 2, 8, "alu")
    for c in range(4):
        u = -99 + 66 * c
        k.slab(u - 28, u + 28, 398, 416, 1, 12, "alu", 1)
        for s in (-1, 1):
            k.screw(u + s * 18, 407, 12, 4)
        for r in range(3):
            v = 240 + 64 * r
            k.slab(u - 28.6, u + 28.6, v - 28, v + 28, 0, 9, "white", 1)
            k.label("biscuit", 56, 54, u, v, 9.4)
            # cable side: forty open wires that gather in a loom
            for j in range(7):
                a = u - 21 + 7 * j
                w = (c - 1.5) * 9 + j * 1.6
                k.cord(
                    [
                        (a, v + (-1) ** j * 14, 9.6),
                        (a, v + (-1) ** j * 14 - 4, 24 + 2 * r),
                        (u + (a - u) * 0.4, v - 28, 30 + 7 * r),
                        (u + w * 0.2, 196, 30 + 5 * r),
                    ],
                    1.3,
                    rnd.choice(("yellow", "yellow", "white", "red", "black")),
                    3,
                    3,
                )
        for r in range(3):
            k.cord(
                [
                    (u, 210, 30 + 5 * r),
                    (u, 190, 34 + 5 * r),
                    (u + 2, 168, 42 + 5 * r),
                    (u, Z0 + 14, 42 + 5 * r),
                    (u - 4, Z0 - 6, 43 + 5 * r),
                ],
                5.4,
                "cable",
                8,
                3,
            )
    # inner side: wires to the gates
    k.on((x, MID[0], 0), (0, 1, 0))
    for c in range(4):
        u = -99 + 66 * c
        for r in range(3):
            v = 240 + 64 * r
            k.slab(u - 26, u + 26, v - 26, v + 26, 0, 7, "phenol", 1)
            for j in range(8):
                a = u - 21 + 6 * j
                k.cord(
                    [
                        (a, v + (-1) ** j * 12, 7),
                        (a + 3, v + 26, 15 + 2 * r),
                        (u + (j - 4) * 2.4, 420 + 4 * r, 16 + 4 * r),
                        (u + (j - 4) * 2.4, 560, 14 + 4 * r),
                    ],
                    1.2,
                    "yellow",
                    3,
                    3,
                )
        k.slab(u - 18, u + 18, 540, 546, 4, 32, "white", 1)
        k.cord([(u, 545, 18), (u + 4, 620, 22), (u + 10, 700, 14)], 9, "yellow", 8)
    # power connectors
    for y, n, w in ((-86, 26, 96), (6, 9, 46), (82, 19, 74)):
        k.on((x - 6, MID[0] + y, Z0 + 32), (0, -1, 0), (-0.5, 0, 0.87))
        k.slab(-w / 2, w / 2, -19, 19, 0, 12, "black", 2)
        k.slab(-w / 2 - 5, w / 2 + 5, -22, 22, -2, 0, "steel")
        for i in range(n):
            for v in (-11, -4, 4, 11):
                g = -w / 2 + 5 + (w - 10) * (i + 0.5) / n
                if i % 2 == 0:
                    k.slab(g - 0.9, g + 0.9, v - 1, v + 1, 12, 16, "brass")
        k.tube([(3, 12), (3, 22), (2, 24)], "bright", "z", 8)
    k.at()
    return [k.out("tail_gate")]


def supply(arts, mat):
    """Power supply in place A. The figure gives the place; the parts follow the front of the power section in the photo."""
    from machines.tape_ibm7094_power import transformer

    k = W(arts["gates"], mat)
    x = at(0)
    k.at()
    frame(k, x)
    k.at(x)
    k.slab(-60, -57, Y0 + 3, Y1 - 3, Z0 + 3, Z1 - 3, "sheet")
    transformer(k, 0, Y0 + 80, Z0 + 4, 100, 120, 150)
    transformer(k, 0, Y1 - 60, Z0 + 4, 84, 84, 110)
    for r in range(3):
        z = 330 + 66 * r
        k.slab(-57, 56, Y0 + 3, Y1 - 3, z - 34, z - 31, "sheet")
        for c in range(5):
            y = Y0 + 34 + 52 * c
            k.at(x + 6, y, z - 30).tube([(21, 0), (22, 1), (22, 52), (20, 54)], ("blue", "can", "blue")[r], "z", 18)
            for s in (-1, 1):
                k.at(x + 6 + s * 8, y, z - 30).tube([(3, 53), (3, 60)], "brass", "z", 6)
            k.at(x)
    k.on((x - 57, MID[0], 0), (0, 1, 0))
    for v in (552, 640):
        k.on((x - 57, MID[0], v), (0, 1, 0))
        rows = k.strip(0, 0, 0, 16, 15, 34)
        for s, row in zip((-1, 1), rows, strict=True):
            for i, (u, w, h) in enumerate(row):
                k.cord(
                    [(u, w, h), (u + 2, w + s * 8, h + 12), (u + 9, w + s * 14, h + 6), (u + 14, w + s * 16, 3)],
                    1.7,
                    ("yellow", "red", "white", "blue", "black")[(i + (s > 0)) % 5],
                    4,
                    3,
                )
    for i in range(6):
        k.at(x - 40, Y0 + 30 + 42 * i, 706).tube([(6, -16), (6, 16)], "white" if i % 2 else "resdark", "y", 12)
    k.at()
    edge(k, x, random.Random(1))
    return [k.out("power_gate")]
