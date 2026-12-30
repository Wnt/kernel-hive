"""What stands inside the 7151 console. The front half is after a photo of the console without its kick plate; the marginal check panel after the
manual's text and drawing; the gates at the rear are in ibm7094_gates. Depths are ESTIMATE everywhere."""

import random

from machines.ibm7094 import layout as lay
from machines.ibm7094.case import desk
from machines.ibm7094.kit import K

W = lay.W


def relay_gate(arts, mat):
    """Black contact gate at the left, its wires laced in yellow bundles."""
    k = K(arts["in"], mat)
    x0, x1, z0, z1 = -500, -100, 132, 590
    k.slab(x0, x1, 6, 70, z0, z1, "relay")
    k.on(((x0 + x1) / 2, 5.6, (z0 + z1) / 2))
    k.label("relays", x1 - x0, z1 - z0)
    k.at()
    for z in (z0 + 12, z1 - 14):
        k.slab(x0 - 6, x1 + 6, 0, 6, z, z + 4, "frame")
    rnd = random.Random(5)
    for i in range(5):
        z = z1 - 8 - 89 * i - 26
        for j in range(34):  # comb of leads from the pins into the bundle
            u, d = x0 + 18 + 9.8 * j, rnd.choice((-18, -30, -42, 16))
            k.wire(
                [(u, 5, z + d), (u + 2, -5, z + d * 0.6), (u + 9, -5, z + 1)],
                1,
                rnd.choice(("yellow", "yellow", "wirered")) if j % 9 == 0 else "yellow",
                3,
            )
        k.wire([(x0 + 14, 1, z), (x0 + 130, -3, z + 6), (x1 - 60, -3, z - 3), (x1 - 14, -4, z - 22)], 6, "yellow", 6)
    k.wire([(x1 - 10, -2, z1 - 34), (x1 - 6, -4, 400), (x1 - 9, -4, 250), (x1 - 4, -2, z0 + 8)], 11, "yellow", 8)
    return [k.out("relay_gate")]


def power(arts, mat):
    """Power section at the right: rows of small parts above two rows of round capacitors, with a steel tube before them."""
    k = K(arts["in"], mat)
    x0, x1 = -50, 690
    k.slab(x0, x1, 60, 68, 130, 590, "phenol")
    for x, w in ((x0 + 74, 140), (x0 + 340, 372), (x1 - 100, 190)):
        k.on((x, 59.6, 470))
        k.label("components", w, 230)
    k.at()
    for r, z in enumerate((318, 252)):
        for i in range(8):
            x = 180 + 62 * i + 14 * r
            k.at(x, 0, z).tube([(20, 6), (23, 9), (23, 60)], "can", "y", 16)
            k.tube([(5, 1), (5, 6)], "steel", "y", 8)
            k.at()
            c = ("wirered", "wireblue", "yellow", "black")[(i + r) % 4]
            u = 180 + 62 * i + 14 * r
            k.wire([(u - 7, 4, z), (u - 14, -8, z + 24), (u + 20, -10, z + 40), (u + 48, 2, z + 6)], 1.8, c, 5)
    k.at()
    rnd = random.Random(9)
    for r in range(4):  # small parts that stand out of the rows
        for i in range(24):
            u, v = x0 + 26 + 30 * i, 566 - 56 * r
            if rnd.random() < 0.8:
                k.at(u, 52, v).tube(
                    [(4.5, -11), (4.5, 11)], rnd.choice(("coil", "can", "black", "brown", "relay")), "x", 8
                )
            k.at()
        k.slab(x0 + 6, x1 - 6, 50, 60, 540 - 56 * r, 543 - 56 * r, "can")
    for i, c in enumerate(("yellow", "wirered", "wireblue", "yellow", "black")):
        k.wire(
            [
                (x0 + 4, -4 + 5 * i, 300),
                (x0 + 30, -8 + 5 * i, 200 - 6 * i),
                (180, -4 + 4 * i, 166 - 5 * i),
                (420, -8 + 4 * i, 160 - 5 * i),
                (600, 0 + 4 * i, 172 - 5 * i),
                (650, 20, 330),
            ],
            4,
            c,
            6,
        )
    k.slab(x0, x1, 68, 190, 130, 142, "frame")
    for i in range(4):  # transformers: core at both ends, winding between
        a = -10 + 170 * i
        for x in (a, a + 98):
            k.slab(x, x + 22, 78, 180, 142, 260, "relay", 1)
        k.slab(a + 22, a + 98, 100, 158, 142, 164, "relay")
        k.slab(a + 22, a + 98, 100, 158, 238, 260, "relay")
        k.slab(a + 26, a + 94, 84, 174, 164, 238, "coil", 5)
        for x in (a + 11, a + 109):
            for y in (90, 168):
                k.slab(x - 4, x + 4, y - 4, y + 4, 260, 265, "can", 1)
    k.at(545, 20, 0).tube([(17, 130), (17, 590)], "can", "z", 16)
    k.at()
    for col, x in (("yellow", 610), ("wirered", 622), ("wireblue", 634)):
        k.wire([(x, 40, 588), (x + 14, 34, 450), (x - 6, 34, 300), (x - 60, 40, 170)], 5, col, 5)
    return [k.out("power_section")]


def loom(arts, mat):
    """Trunk cables at the left that run up to the lamp panels."""
    k = K(arts["in"], mat)
    for i in range(4):
        x = -690 + 24 * i
        k.wire(
            [(x + 60, 190, 134), (x + 20, 120, 160), (x, 80, 260), (x, 80, 600), (x + 6, 120, 730)],
            11,
            "yellow" if i != 2 else "brown",
            8,
        )
    for z in (300, 440, 580):
        k.slab(-704, -604, 66, 94, z, z + 8, "black")
    for i in range(3):
        k.wire(
            [(-620, 80, 250 + 90 * i), (-580, 60, 230 + 90 * i), (-530, 80, 260 + 80 * i), (-515, 110, 280 + 80 * i)],
            7,
            "yellow",
            6,
        )
    return [k.out("loom")]


def marginal(arts, mat):
    """Marginal check panel under the plain lid: two voltmeters, a row of keys and the toggles that vary the voltages."""
    k = K(arts, mat)
    x0, x1 = lay.LID + 12, W - 12
    n = lay.DESK
    desk(k, 0, n, -16)
    k.slab(x0, x1, 10, n - 8, -3, 0, "desk")
    for x, key in ((x0 + 88, "volts_low"), (x0 + 218, "volts_high")):
        k.slab(x - 58, x + 58, n - 118, n - 26, 0, 9, "black", 1.5)
        k.label(key, 106, 80, x, n - 72, 9.3)
    k.label("marginal", 230, 40, x0 + 146, 120, 0.3)
    for i in range(12):
        x = x0 + 146 - 115 + 24 + 17.6 * i - 6
        k.slab(x - 6.5, x + 6.5, 74, 98, 0, 6, "rocker2" if i % 2 else "rocker", 1)
    for i in range(4):
        desk(k, x0 + 310 + 28 * i, n - 60, -16)
        k.tube([(6, 0), (6, 2), (3.6, 3), (3.6, 6)], "steel", "z", 8)
        k.tube([(1.4, 5), (2.3, 18), (1.6, 19)], "steel", "z", 6)
    return [k.out("marginal")]
