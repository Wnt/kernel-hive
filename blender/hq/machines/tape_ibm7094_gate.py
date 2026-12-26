"""Rear logic gate of a 729 with its SMS cards, the CE panel and the blowers below it, and the read preamplifiers. After figures 7, 7A and 20 of
the CE manual 223-6988; colours after photos of an SMS gate in a museum. x runs from the middle of the unit."""

import random

from machines import tape_ibm7094_case as case
from machines import tape_ibm7094_inart as pic
from machines.ibm7094_wire import W

X0, X1, Z0, Z1 = -256, 240, 772, 1690
Y0, Y1 = 204, 332
FW, FH, COLS, ROWS = pic.GATE
FX, FZ = -8, 1310  # middle of the field
FILL = (
    ((0, 26),),
    ((0, 11),),
    ((0, 26),),
    ((0, 9), (11, 26)),
    ((7, 9), (17, 23)),
    ((0, 5),),
    ((0, 7),),
    ((0, 7), (9, 14)),
    ((0, 14),),
)
ONE = (3, 20)  # row and place of the card that is drawn out


def place(row, i):
    return FX - FW / 2 + FW / COLS * (i + 0.5), FZ + FH / 2 - FH / ROWS * (row + 1) + 5


def gate(arts, mat, cx):
    k = W(arts, mat)
    rnd = random.Random(7094)
    k.at(cx)
    a, b, c, d = FX - FW / 2, FX + FW / 2, FZ - FH / 2, FZ + FH / 2
    for x0, x1, z0, z1 in ((X0, a, Z0, Z1), (b, X1, Z0, Z1), (a, b, d, Z1), (a, b, Z0, c)):
        k.slab(x0, x1, Y1 - 24, Y1, z0, z1, "gate", 0.8)
    for x0, x1, z0, z1 in (
        (X0, X0 + 4, Z0, Z1),
        (X1 - 4, X1, Z0, Z1),
        (X0 + 4, X1 - 4, Z0, Z0 + 4),
        (X0 + 4, X1 - 4, Z1 - 4, Z1),
    ):
        k.slab(x0, x1, Y0, Y1 - 24, z0, z1, "gate")
    # card side: sockets, rails, cards
    y = Y1 - 14
    k.on((cx + FX, y, FZ)).label("sockets", FW, FH)
    for r in range(ROWS + 1):
        z = FH / 2 - FH / ROWS * r
        k.slab(-FW / 2, FW / 2, z - 2, z + 2, 0, 12, "alu")
    for r, spans in enumerate(FILL):
        for i0, i1 in spans:
            for i in range(i0, i1):
                if (r, i) == ONE or rnd.random() < 0.04:
                    continue
                x, z = place(r, i)
                k.on((cx, y, 0)).sms(x, z, 3, f"card_{rnd.randrange(4)}", rnd, 3, 92)
    # row K: cables that plug in like cards, and the looms at the side
    for i in range(12):
        x, z = place(9, 2 + 2 * i)
        k.on((cx, y, 0))
        k.slab(x - 4, x + 4, z + 4, z + 60, 2, 26, ("white", "black")[i % 4 == 3], 1.5)
        k.at(cx)
        col = "white" if i < 5 else "black"
        k.loom(
            [
                (x, y - 26, z + 32),
                (x + 4, y - 60, z + 10),
                (x + 40 - 3 * i, y - 82, z - 22),
                (190, y - 80, z - 26 + 2 * i),
                (222, y - 66, z + 60 + 8 * i),
            ],
            (col, "cable"),
            2.6,
            5.4,
            (0, 0.3, 1),
            3,
        )
    for i, z in enumerate((1010, 1160, 1310, 1460, 1600)):
        k.at(cx)
        k.slab(204, 236, y - 90, y - 26, z - 3, z + 3, "white", 1)
    k.cord([(222, y - 58, 990), (224, y - 58, 1200), (222, y - 58, 1450), (218, y - 58, 1640)], 15, "rubber", 10)
    k.cord([(222, y - 58, 990), (226, y - 62, 900), (232, y - 60, 800)], 13, "cable", 10)
    # rear face: pins and wrapped wires
    k.on((cx + FX, Y1 - 13, FZ), (-1, 0, 0)).label("wires", FW, FH)
    for r in range(ROWS + 1):
        z = FH / 2 - FH / ROWS * r
        k.slab(-FW / 2, FW / 2, z - 1.6, z + 1.6, 0, 3.4, "alu")
        for s in (-1, 1):
            k.slab(s * (FW / 2 + 9) - 6, s * (FW / 2 + 9) + 6, z - 8, z + 8, 13, 16, "alu", 0.6)
            k.screw(s * (FW / 2 + 9), z, 16, 3)
    wires(k, rnd)
    k.slab(-FW / 2, FW / 2, -FH / 2 - 12, -FH / 2 + 2, 13, 18, "white", 1)
    ce(k, cx)
    protectors(k, cx)
    blowers(k, cx)
    k.at(cx)
    for z in (860, 1230, 1600):
        k.at(cx + X1 + 5, Y1 - 6, z).tube([(6, -26), (6, 26)], "steel", "z", 12)
    k.at(cx)
    return [k.out("logic")]


def wires(k, rnd):
    """The uppermost wires as real leads over the printed field; frame of the rear face."""
    dx, dy = FW / COLS, FH / ROWS

    def pin(r=None, c=None):
        c = rnd.randrange(COLS) if c is None else c
        r = rnd.randrange(ROWS) if r is None else r
        q = rnd.randrange(16)
        return -FW / 2 + dx * (c + 0.35 + 0.3 * (q % 2)), FH / 2 - dy * (r + 0.12 + 0.05 * q)

    for i in range(160):
        r, c = rnd.randrange(ROWS), rnd.randrange(COLS)
        x0, y0 = pin(r, c)
        if i % 3 == 0:
            x1, y1 = pin(min(ROWS - 1, r + rnd.randrange(4)), min(COLS - 1, c + rnd.randrange(2)))
        elif i % 3 == 1:
            x1, y1 = pin(r)
        else:
            x1, y1 = pin(min(ROWS - 1, r + 1))
        h = rnd.uniform(5, 13)
        e = -FH / 2 + 30
        y1 = max(y1, e)
        m = (y0 + y1) / 2 + rnd.uniform(-8, 8)
        k.cord(
            [(x0, y0, 0.4), (x0 + (x1 - x0) * 0.15, m, h), (x0 + (x1 - x0) * 0.85, m, h + 1), (x1, y1, 0.4)],
            0.85,
            "yellow" if i % 11 else "white",
            3,
            2,
        )
    for s in (-1, 1):  # laced bundles down both edges
        for i in range(5):
            x = s * (FW / 2 - 6 - 2.4 * i)
            k.cord(
                [(x, FH / 2 - 20, 6), (x + s, 60, 8 + i % 2), (x, -120, 8), (x + s, -FH / 2 + 24, 6)],
                1.1,
                "yellow",
                3,
                2,
            )


def ce(k, cx):
    z = 844
    k.on((cx + FX, Y1, z), (-1, 0, 0)).label("ce", 440, 72, 0, 0, 0.3)
    for i in range(5):
        x = -172 + 26 * i
        toggle(k, cx, x, z + 4)
    k.on((cx + FX + 220 - 200, Y1, z + 4), (-1, 0, 0))
    k.tube([(11, 0.4), (10, 5), (5, 6)], "black", "z", 20)
    k.slab(-4, 4, -17, 17, 5, 15, "black", 2)
    for i in range(7):
        toggle(k, cx, 20 + 25.5 * i, z + 3)


def toggle(k, cx, x, z):
    k.on((cx + FX - x, Y1, z), (-1, 0, 0))
    k.tube([(5.4, 0.4), (5.4, 3), (3.4, 3.4), (3.4, 5)], "steel", "z", 10)
    k.tube([(1.7, 5), (2.6, 15), (1.6, 16.5)], "bright", "z", 8)


def protectors(k, cx):
    """DC circuit protectors on a plate at the hinged side."""
    k.on((cx + 270, Y1 - 6, 1365), (-1, 0, 0))
    k.slab(-26, 26, -116, 116, -3, 0, "paint")
    for i in range(6):
        y = 92 - 34 * i
        k.slab(-16, 8, y - 14, y + 14, 0, 18, "black", 1.5)
        k.slab(-7, -1, y - 3, y + 7, 18, 25, "white", 1)
        k.screw(16, y, 0, 3.4)


def blowers(k, cx):
    """Two small fans in a perforated box under the gate."""
    k.at(cx)
    k.slab(-190, 176, Y0 + 14, Y1 - 8, 694, 768, "gate", 1)
    k.on((cx - 7, Y1 - 8, 731), (-1, 0, 0)).label("holes", 352, 66, 0, 0, 0.3)
    for x in (-100, 84):
        k.at(cx + x, (Y0 + Y1) / 2 + 3, 0, rx=180).tube([(46, -694), (48, -691), (44, -690)], "steel", "z", 28)
        k.at(cx + x, (Y0 + Y1) / 2 + 3, 690.5)
        k.tube([(44, 0), (44, 1.6)], "void", "z", 28)
        k.blades(14, 42, -1.5, 5, 1.4, "steel", 0.1, 0.8)
        k.tube([(16, -5), (16, 0)], "motor", "z", 16)


def card(arts, mat, cx):
    """The one that comes out, with more parts on it."""
    k = W(arts, mat)
    x, z = place(*ONE)
    k.on((cx, Y1 - 14, 0)).sms(x, z, 3, "card_1", random.Random(4), 10, 92)
    return [k.out("sms_card")]


def preamp(arts, mat, cx):
    """Seven read amplifiers behind the blue cover, one above the other, with their screens."""
    k = W(arts, mat)
    y = case.DECK
    rnd = random.Random(35)
    k.at(cx)
    k.slab(-88, 88, y - 6, y - 1, 640, 1124, "alu", 0.6)
    for s in (-1, 1):
        k.slab(*sorted((s * 84, s * 88)), y - 42, y - 6, 640, 1124, "alu")
    for i in range(7):
        z = 650 + 67 * i
        k.on((cx, y - 12, z + 32))
        k.label("card_%d" % (i % 4), 114, 60, -20, 0, 0.8)
        k.slab(-77, 37, -30, 30, -0.8, 0.7, "cardedge")
        k.slab(40, 52, -29, 29, 0, 20, "black", 1.5)
        for j in range(5):
            u, v = -62 + 21 * j, rnd.uniform(-20, 20)
            if j % 2:
                k.at(cx + u, y - 12.8, z + 32 + v).tube([(5.5, -8), (6, -7), (6, 0)], "steel", "y", 10)
            else:
                k.on((cx, y - 12.8, z + 32)).slab(
                    u - 7, u + 7, v - 2.4, v + 2.4, 0, 5, ("res", "resdark")[j // 2 % 2], 1
                )
        for q in (-28, 28):
            k.on((cx, y - 12, z + 32)).screw(-72, q * 0.9, 0.8, 2.6)
        k.at(cx)
        k.loom(
            [(52, y - 24, z + 32), (66, y - 30, z + 34), (74, y - 22, z + 50), (76, y - 16, min(1120, z + 84))],
            ("yellow", "black", "red"),
            1.5,
            3.2,
            (0, 0, 1),
            3,
        )
    return [k.out("preamp")]
