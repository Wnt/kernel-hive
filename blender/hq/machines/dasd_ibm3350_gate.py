"""Logic gate of the Model A2 with its two boards, the CE panels, the sequence panel, and the tailgate with the channel cables.

LOC 2, LOC 4, LOC 6 and INST 4 of the maintenance manual: board A1 for the drives above, board A2 for the controller below, cards on the front
side, wrapped pins on the rear side, hinge at the module's left. Module sizes of the cards are IBM's MST cards; colours of boards are ESTIMATE."""

import random

from machines import dasd_ibm3350_inart as pic
from machines import dasd_ibm3350_layout as lay
from machines.ibm7094_wire import W

D = lay.D

X0, X1, Y0, Y1, Z0, Z1 = 34, 500, 262, 404, 112, 746
BW, BH = pic.BOARD
MID = (X0 + X1) / 2
ROWS = (Z1 - 12 - BH / 2, Z0 + 12 + BH / 2)
ONE = (0, 12)  # board and column of the card that is drawn out
EMPTY = {0: (0, 1, 18, 19), 1: (0, 1, 2, 17, 18, 19)}  # connector columns, LOC 2


def gate(arts, mat):
    k = W(arts, mat)
    a = lay.LEFT[0]
    rnd = random.Random(3350)
    k.at(a)
    for x0, x1, z0, z1 in (
        (X0, X0 + 4, Z0, Z1),
        (X1 - 4, X1, Z0, Z1),
        (X0 + 4, X1 - 4, Z0, Z0 + 4),
        (X0 + 4, X1 - 4, Z1 - 4, Z1),
    ):
        k.slab(x0, x1, Y0, Y1, z0, z1, "zinc")
    by = Y1 - 32
    for b, z in enumerate(ROWS):
        k.on((a + MID, by, z)).label("sockets", BW, BH)
        k.on((a + MID, by + 6, z), (-1, 0, 0)).label("wires", BW, BH)
        k.at(a)
        for x0, x1, z0, z1 in (
            (X0 + 4, MID - BW / 2, z - BH / 2, z + BH / 2),
            (MID + BW / 2, X1 - 4, z - BH / 2, z + BH / 2),
            (X0 + 4, X1 - 4, z + BH / 2, z + BH / 2 + 10),
            (X0 + 4, X1 - 4, z - BH / 2 - 10, z - BH / 2),
        ):
            k.slab(x0, x1, by - 4, by + 10, z0, z1, "sheet")
        k.on((a + MID - 180, by - 5, z + BH / 2 + 5)).label(("name_A1", "name_A2")[b], 30, 8)
        k.at(a)
        dx = (BW - 24) / 20
        for c in range(20):
            x = MID - BW / 2 + 12 + dx * (c + 0.5)
            for r in (0, 1):
                z0 = z + BH / 2 - 40 - 115 * (r + 1) + 2
                if c in EMPTY[b]:
                    for q in (0, 1):
                        if (c + q + r) % 4 != 3:
                            k.slab(x - 6, x + 6, by - 34, by, z0 + 57 * q, z0 + 57 * q + 48, "black", 1)
                            cable(k, x, by - 34, z0 + 57 * q + 24, rnd)
                    continue
                if (b, c, r) != (*ONE, 0):
                    card(k, x, by, z0, f"card_{rnd.randrange(5)}")
    # hinge posts and the terminal block on the hinge end
    for z in (Z0 + 60, Z1 - 60):
        k.at(a + X0 - 6, Y1 - 10, z).tube([(7, -26), (7, 26)], "steel", "z", 12)
        k.at(a)
    k.at(a + X1 - 26, Y0 + 30, Z1).tube([(16, 0), (16, 3)], "steel", "z", 16)
    k.at()
    return [k.out("logic_gate")]


def cable(k, x, y, z, rnd):
    """Flat cable from a connector, laced towards the left end of the gate."""
    d = 6 + rnd.random() * 12
    k.cord(
        [(x, y, z), (x - 3, y - 14, z - 4), (x - 9, y - d - 14, z - 30), (x - 9, y - d - 12, z - 46)],
        3.6,
        "cable",
        6,
        3,
    )


def card(k, x, by, z0, face):
    """Two-high card on edge, 82 mm deep towards the front; module cans on its right side."""
    d, h, t = 82, 111, 0.8
    u0, v0, u1, v1 = k.rects[face][0]
    n = k._add([(x + t, by, z0), (x + t, by, z0 + h), (x + t, by - d, z0 + h), (x + t, by - d, z0)])
    k.poly([n + 3, n + 2, n + 1, n], [(u1, v0), (u1, v1), (u0, v1), (u0, v0)])
    n = k._add([(x - t, by, z0), (x - t, by, z0 + h), (x - t, by - d, z0 + h), (x - t, by - d, z0)])
    k.poly([n, n + 1, n + 2, n + 3], "pcb")
    k.slab(x - 2.2, x + 2.2, by - d - 5, by - d, z0, z0 + h, "foil")


def one_card(arts, mat):
    k = W(arts, mat)
    b, c = ONE
    dx = (BW - 24) / 20
    k.at(lay.LEFT[0])
    card(k, MID - BW / 2 + 12 + dx * (c + 0.5), Y1 - 32, ROWS[b] + BH / 2 - 40 - 115 + 2, "card_2")
    return [k.out("logic_card")]


def ce(arts, mat):
    """CE panel with the CE mode panel under it, on the rear side between the two drives."""
    k = W(arts, mat)
    x, y, z = lay.LEFT[1] + 76, 398, 936
    k.slab(x - 65, x + 65, y - 34, y, z - 58, z + 222, "sheet", 1)
    k.on((x, y + 0.6, z + 111), (-1, 0, 0)).label("ce", 130, 222)
    for s in (-1, 1):
        k.on((x, y + 0.6, z + 111), (-1, 0, 0))
        k.m = k.m @ k.m.Translation((s * 31, 21, 0))
        k.tube([(12, 0), (12, 12), (10, 14)], "black", "z", 20)
        k.slab(-1, 1, 2, 11, 14, 14.6, "white", floor=False)
    k.on((x + 29, y + 0.6, z + 58), (-1, 0, 0)).tube([(10, 0), (10, 14), (8, 16)], "black", "z", 20)
    for u, v in ((0, 96), (-33, 56)):
        k.on((x + u, y + 0.6, z + v), (-1, 0, 0)).tube(
            [(5, 0), (5, 4), (2.4, 4), (2.8, 16), (1.5, 18)], "bright", "z", 10
        )
    k.on((x, y + 0.6, z - 29), (-1, 0, 0)).label("ce_mode", 130, 58)
    for u in (23, -25):
        k.on((x + u, y + 0.6, z - 31), (-1, 0, 0)).tube([(8, 0), (8, 4), (3, 4), (3.4, 18), (2, 20)], "bright", "z", 10)
    k.at()
    return [k.out("ce_panel")]


def tailgate(arts, mat):
    """Bus and tag connectors at the left end of the A2, light grey into black, with the cables that leave through the floor."""
    k = W(arts, mat)
    a, y, z = lay.LEFT[0] + 96, 196, 120
    k.slab(a - 76, a + 76, y, y + 4, z, z + 234, "sheet")
    for h in (z + 10, z + 204):  # it hangs on the end of the frame
        k.slab(a - 94, a - 70, y + 4, y + 24, h, h + 20, "sheet")
        k.slab(a - 94, a - 90, y - 60, D - 34, h, h + 20, "sheet")
    k.on((a, y - 0.5, z + 117)).label("tailgate", 150, 230)
    k.at()
    for i in range(4):
        h = z + 234 - 24 - 46 * i
        k.slab(a - 22, a + 70, y - 26, y, h - 15, h + 15, "black", 1)
        k.slab(a - 20, a + 68, y - 78, y - 26, h - 13, h + 13, ("cable", "black")[i % 2], 2)
        for u in (-15, 63):
            k.at(a + u, y - 78, h).tube([(3.5, -6), (3.5, 0)], "bright", "y", 8)
            k.at()
        for q in (0, 1):
            x = a + 8 + 32 * q
            s = 20 * (3 - i)  # the upper cables pass before the lower plugs
            k.cord(
                [
                    (x, y - 78, h),
                    (x, y - 100 - s, h - 8),
                    (x + 4, y - 122 - s, h - 60),
                    (x + 2, y - 126 - s, 60),
                    (x, y - 126 - s, 4),
                ],
                8,
                ("cable", "dark")[i % 2],
                8,
                4,
            )
    k.slab(a - 14, a + 64, y - 200, y - 112, 92, 96, "rubber", 1)  # edging of the hole in the base
    for u in (0, 36):
        k.slab(a + u - 12, a + u + 12, y - 20, y, z + 6, z + 26, "white", 1)
    return [k.out("tailgate")]


def sequence(arts, mat):
    """Relay board of the sequence panel, seen from the rear beside the AC compartment."""
    k = W(arts, mat)
    a = lay.LEFT[1]
    x, y, z = a + 150, 334, 670
    k.slab(x - 119, x + 119, y - 10, y - 3, z - 149, z + 149, "sheet")
    for u in (-90, 90):
        k.slab(x + u - 10, x + u + 10, y - 9, y - 4, z + 149, 862, "sheet")
        k.slab(x + u - 10, x + u + 10, y - 9, 364, 862, 867, "sheet")
    k.on((x, y - 2.6, z), (-1, 0, 0)).label("sequence", 230, 290)
    for r in range(4):
        for c in range(5):
            u, v = -115 + 29 + 42 * c, 145 - 35 - 52 * r
            k.slab(u - 14, u + 14, v - 16, v + 16, 0, 20, "can", 2)
    k.at()
    return [k.out("sequence_panel")]
