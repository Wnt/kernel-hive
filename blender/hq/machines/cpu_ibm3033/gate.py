"""Gate A of frames 02 and 03: five rows of four boards, a column of water cooled regulators beside each, four heat exchangers between the
rows, blowers above and below, hoses, and the dc bus.

Numbers and names: installation book INST 260, 291, 400 and REMOV 30. Look of boards, cards, covers and regulators: parts of other
System/370 machines of the same card technology (a 3803 and a 370 regulator of 1974). How they stand side by side is an ESTIMATE.
"""

from machines.cpu_ibm3033 import layout as lay
from machines.cpu_ibm3033.layout import BOARD, BOARD_H, CARD_D, COL, DUCT, FOOT, IN0, IN1, PLANE, REG, ROW, row_top, TOP

REG_D = 225
REG_FRONT = PLANE - REG_D
NAMES = {"02": "ABCD", "03": "DCBA"}  # the board places in the figure on INST 400 tell which way the letters run
BUS = "KJHGFEDCBA"
BUS_W = 300


def places(f):
    """(column, row, x of the column, top of the row)."""
    for c in range(4):
        for r in range(5):
            yield c, r, lay.GATE_X[f] + COL * c, row_top(r)


def structure(k, f, without=()):
    """The gate's own frame: rails between the rows, posts, the plate behind the boards with its pin side."""
    gx = lay.GATE_X[f]
    z0 = lay.ROWS_TOP - 5 * ROW
    for a in (gx - 24, gx + lay.GATE_W):
        k.slab(a, a + 24, PLANE - 30, PLANE + 60, z0 - 10, lay.ROWS_TOP + 6, "frame")
        k.slab(a, a + 24, IN0 + 4, PLANE - 30, z0 - 10, z0 + 14, "frame")
    for r in range(6):
        z = lay.ROWS_TOP - ROW * r - 3
        k.slab(gx, gx + lay.GATE_W, PLANE, PLANE + 26, z - 8, z + 8, "frame")
    for c, r, x, z in places(f):
        k.slab(x + 4, x + BOARD[0], PLANE + 2, PLANE + 8, z - BOARD_H, z, "chassis")
        if (c, r) in without:
            continue
        k.block(x + BOARD[0], x + BOARD[1], PLANE, PLANE + 9, z - BOARD_H, z, "plastic")
        k.rear("pins", x + BOARD[0] + 3, x + BOARD[1] - 3, z - BOARD_H + 3, z - 3, PLANE + 9.4)


def pipes(k, f, coarse=True):
    """Two copper pipes a column, supply and return, from the header at the foot to the vent at the top."""
    gx = lay.GATE_X[f]
    z0, z1 = 205, lay.ROWS_TOP + 14
    for c in range(4):
        x = gx + COL * c + 8
        for y in (PLANE - 196, PLANE - 166):
            k.at(x, y, 0).tube([(6.4, z0), (6.4, z1)], "copper", "z", 6 if coarse else 10)
            for r in range(5):
                z = row_top(r) - BOARD_H + 12
                k.at(x, y, z + (0 if y < PLANE - 180 else 24)).tube([(8.6, -7), (8.6, 7)], "brass", "z", 6)
        k.at()
    for i, y in enumerate((PLANE - 196, PLANE - 166)):  # headers: columns A and B on one loop, C and D on the other
        for p in (0, 2):
            a = gx + COL * p
            k.at(0, y, z0 - 8 + 26 * i).tube([(11, a - 2), (11, a + COL + 24)], "copper", "x", 10)
            k.at()


def hoses(k, f):
    """Return hoses arching over the bottom rail at the front, with their valves, as drawn for frame 02 on REMOV 30."""
    gx = lay.GATE_X[f]
    y = IN0 + 26
    for p in (0, 1):
        a = gx + (90 if p == 0 else 700)
        s = 1
        pts = [
            (a, y + 30, FOOT + 30),
            (a + 6 * s, y + 4, 200),
            (a + 70, y, 272),
            (a + 190, y, 276),
            (a + 292, y, 262),
            (a + 330, y + 8, 214),
            (a + 332, y + 40, 178),
        ]
        k.bend(pts, 13, "hose", 8, 4)
        k.at(a + 332, y + 40, 158).tube([(15, 0), (17, 5), (17, 20), (15, 24)], "brass", "z", 10)
        k.at(a + 332, y + 12, 168).tube([(6, -4), (6, 22)], "brass", "y", 8)
        k.at(a + 332, y + 6, 168)
        for r in (0, 45, 90, 135):
            k.at(a + 332, y + 6, 168, ry=r).box(46, 6, 6, "red", z=-3)
        k.at(a + 332, y + 60, 150).tube([(11, 0), (11, 54)], "copper", "z", 8)
        k.at(a, y + 30, FOOT + 46).tube([(16, -22), (16, 0)], "brass", "z", 10)
        k.at(a + 190, y, 276).tube([(15.5, -10), (15.5, 10)], "steel", "x", 10)
        k.at()


def exchanger(k, f, r):
    """Finned heat exchanger under row r, across the whole gate: the air of one row is cooled before it enters the next."""
    gx, z = lay.GATE_X[f], row_top(r) - BOARD_H - 72
    x0, x1 = gx + 20, gx + lay.GATE_W - 6
    y0 = PLANE - 156
    k.block(x0 + 14, x1 - 14, y0, PLANE - 6, z, z + 52, "steel", rear=True)
    k.tiled("front", "fins", x0 + 14, x1 - 14, z, z + 52, y0 - 0.4, (120, 52))
    for a in (x0, x1 - 14):
        k.slab(a, a + 14, y0 - 4, PLANE - 4, z - 3, z + 55, "chassis")
    for q in (14, 38):
        k.at(x1 - 10, y0 + 14, z + q).tube([(6, 0), (6, 22)], "copper", "x", 8)
    k.at()


def regulator(k, x, z):
    """A regulator seen as the closed machine shows it, on its edge."""
    k.block(x + REG[0], x + REG[1], REG_FRONT, PLANE, z - BOARD_H, z, "plastic", "regulator")


def cards(k, x, z, i):
    k.block(x + BOARD[0] + 2, x + BOARD[1] - 2, PLANE - CARD_D, PLANE, z - BOARD_H + 2, z - 2, "deep", f"cards{i % 3}")


def cover(k, x, z, name, i=0):
    """Tinned cover over the cards of one board, held by two clips."""
    a, b, y = x + BOARD[0] - 1, x + BOARD[1] + 1, PLANE - CARD_D - 14
    k.block(a, b, y, PLANE - 8, z - BOARD_H + 1, z - 1, "tin", f"cover{i % 2}")
    k.front(f"at{name}", a + 12, a + 32, z - 26, z - 12, y - 0.5)
    for q in (a + 40, b - 40):
        k.slab(q - 9, q + 9, y - 4, y + 8, z - 7, z + 3, "steel")
        k.slab(q - 9, q + 9, y - 4, y + 8, z - BOARD_H - 3, z - BOARD_H + 7, "steel")


def ducts(k, f, coarse=True, without=()):
    """Flat cables in the channel right of every board column, tied, with loops into the board edges."""
    gx = lay.GATE_X[f]
    for c in range(4):
        a, b = gx + COL * c + DUCT[0], gx + COL * c + DUCT[1]
        y = PLANE - 104
        z0, z1 = lay.ROWS_TOP - 5 * ROW + 24, lay.ROWS_TOP - 6
        for i in range(3):
            k.slab(
                a + 2,
                b - 2,
                y + 15 * i,
                y + 15 * i + 9,
                z0 + 30 * i,
                z1 - 24 * i,
                "flatcable" if i != 1 else "flatdark",
            )
        for r in range(5):
            zt = row_top(r)
            for q in (22, 104):  # ties round the bundle
                k.slab(a, b, y - 3, y + 42, zt - q - 4, zt - q + 4, "tie")
            if (c, r) in without:
                continue
            jumpers(k, a, zt, r, coarse)


def jumpers(k, a, zt, r, coarse=True):
    """Loops from the channel into the edge of one board, each with its plug."""
    y = PLANE - 104
    for q in range(1 if coarse else 4):
        zz = zt - 44 - q * 40
        pts = [(a + 22, y - 2, zz), (a + 6, y - 15, zz), (a - 1.5, y - 6, zz), (a - 2, PLANE - 28, zz)]
        k.ribbon(pts, (0, 0, 26), 2.4, "flatcable" if (q + r) % 2 else "flatdark", 2 if coarse else 4)
        k.slab(a - 3.8, a + 1.8, PLANE - 30, PLANE - 2, zz - 15, zz + 15, "plastic")


def bus(k, f):
    """The dc bus: vertical copper bars K to A in five sections, on cross bars, with the cables from the supplies bolted on."""
    x0 = lay.FRAMES["03"][0] + 58 if f == "03" else lay.GATE_X["02"] + lay.GATE_W + 32
    w = BUS_W - 74 if f == "03" else 190
    y = -1300
    zt = lay.ROWS_TOP
    zb = zt - 5 * ROW
    for r in range(6):
        z = zt - ROW * r
        k.slab(x0, x0 + w, y + 10, y + 26, z - 14, z + 14, "phenol")
    xs = {}
    for i, c in enumerate(BUS):
        a = x0 + 8 + (w - 16) * (i + 0.5) / 10
        xs[c] = a
        if c in "HEC":
            continue
        for r in range(5):
            if c == "K" and r > 1 or c == "B" and r not in (2, 3):
                continue  # these two bars are short in the drawing
            z = zt - ROW * r
            k.slab(a - 7, a + 7, y, y + 10, z - ROW + 5, z - 5, "copper")
        k.front(f"bus{c}", a - 7, a + 7, zt + 6, zt + 20, y + 9)
    k.slab(x0, x0 + w, y + 10, y + 14, zt + 2, zt + 24, "chassis")
    k.slab(x0 - 6, x0 + w + 6, y + 80, y + 84, zb - 8, zt + 20, "chassis")
    out = [xs, y]
    for c, r, h in (
        ("J", 1, 200),
        ("J", 2, 60),
        ("F", 1, 210),
        ("F", 2, 40),
        ("A", 1, 220),
        ("A", 2, 210),
        ("G", 2, 120),
        ("G", 2, 215),
        ("D", 2, 70),
        ("D", 2, 200),
        ("F", 3, 60),
        ("J", 3, 60),
    ):
        a, z = xs[c], zt - ROW * r - h
        k.slab(a - 8, a + 8, y - 5, y, z - 26, z + 14, "steel")
        for q in (4, -16):
            k.at(a, y - 5, z + q).tube([(4.4, -4), (4.4, 0)], "brass", "y", 6)
        k.at()
        if f == "03":  # over to the clamps at the edge of frame 04
            e = x0 - 90
            zz = 1090 - 14 * "JFAGD".index(c) - 60 * (r - 1)
            col = "wireblack" if c in "JD" else "wirered"
            k.bend(
                [
                    (a, y - 7, z - 24),
                    (a - 6, y - 30, z - 60),
                    (x0 + 6, y - 44, zz - 14),
                    (e + 30, y - 40, zz),
                    (e - 40, y - 36, zz + 4),
                ],
                6,
                col,
                6,
                2,
            )
        else:
            k.bend(
                [(a, y - 7, z - 24), (a, y - 26, z - 70), (a + 4, y - 30, zb + 40), (a, y + 10, 110)],
                6,
                "wireblack" if c in "JD" else "wirered",
                6,
                2,
            )
    return out


def bottom_blowers(k, f):
    """Two blowers below the boards; those above stand in the top housing."""
    gx = lay.GATE_X[f]
    for i in range(2):
        a = gx + 40 + 600 * i
        k.slab(a, a + 520, PLANE - 150, IN1 - 70, 92, 290, "blower")
        k.tiled("front", "holes", a + 12, a + 508, 104, 278, PLANE - 150.6, (100, 60))
        k.slab(a + 200, a + 320, PLANE - 162, PLANE - 150, 120, 190, "chassis")


def gate(k, f, covers, coarse=True, without=(), loose=(), bare=()):
    """`without`: boards left out, `loose`: regulators left out, `bare`: boards whose cover is left out."""
    structure(k, f, without)
    pipes(k, f, coarse)
    hoses(k, f)
    bus(k, f)
    bottom_blowers(k, f)
    ducts(k, f, coarse, without)
    crossing(k, f)
    for r in range(4):
        exchanger(k, f, r)
    for c, r, x, z in places(f):
        if (c, r) not in loose:
            regulator(k, x, z)
        if (c, r) in without:
            continue
        if covers and (c, r) not in bare:
            cover(k, x, z, NAMES[f][c] + str(r + 1), c + r)
        elif coarse and (c, r) not in bare:
            cards(k, x, z, 2 * c + r)


def crossing(k, f):
    """Flat cables of every row that pass between the gate and frame 08, behind the boards."""
    x0, x1, _, _ = lay.FRAMES[f]
    gx = lay.GATE_X[f]
    a, b = (gx + lay.GATE_W - 10, x1 + 2) if f == "03" else (gx + 10, x0 - 2)
    m = (a + b) / 2
    for r in range(5):
        z = row_top(r) - 70
        for i in range(4):
            y = PLANE + 40 + 14 * i
            k.ribbon(
                [(a, y, z - 34 * (i % 2)), (m, y - 26, z - 16 - 34 * (i % 2)), (b, y - 6, z - 6 - 34 * (i % 2))],
                (0, 0, 32),
                3,
                "flatcable" if i % 2 else "flatdark",
                2,
            )
        k.slab(m - 6, m + 6, PLANE + 8, PLANE + 62, z - 70, z + 6, "tie")


def backs(k, f):
    """What closes the view behind the gate: the rear covers from inside."""
    x0, x1, _, _ = lay.FRAMES[f]
    k.slab(x0 + 2, x1 - 2, IN1 + 1, IN1 + 3, FOOT, TOP, "void")
