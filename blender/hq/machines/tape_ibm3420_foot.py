"""Foot of an IBM 3420: the pneumatic supply with its two pumps, the multivolt power supply and the AC box.

The pneumatic supply follows the exploded drawing of the reference guide S229-5910 (page 14.2) and volume 2, 08-430; the supplies follow
a rear photo and volume 2, 08-570. Sizes are read from the drawings against the frame.
"""

from machines.tape_ibm3420_kit import BACK

PLATE = (238, 262)  # y of the cast mounting plate
VAC, MOT, PRE = (178, 420, 62), (178, 280, 68), (178, 164, 44)  # x, z, radius


def pneumatic(k):
    """Vacuum pump above, motor in the middle, pressure pump below, all on one cast plate, with their pulleys."""
    y0, y1 = PLATE
    k.slab(104, 252, y0, y1 - 12, 112, 494, "cast", 2)
    for x in (104, 246):
        k.slab(x, x + 6, y1 - 12, y1, 112, 494, "cast")
    for z in (112, 488):
        k.slab(110, 246, y1 - 12, y1, z, z + 6, "cast")
    k.slab(104, 252, y0 - 60, y0, 111, 120, "cast")
    x, z, r = VAC
    k.rod(x, y0, z, [(r - 4, -168), (r, -164), (r, 0)], "cast", n=24)
    k.rod(x + 20, y0 - 168, z + 16, [(18, -26), (18, 0)], "steel", n=14)
    x, z, r = MOT
    k.rod(x, y0, z, [(30, -236), (r - 6, -228), (r, -222), (r, -10), (r - 8, 0)], "motor", n=24)
    k.slab(x + 20, x + 74, y0 - 160, y0 - 90, z - 26, z + 26, "tile", 2)
    x, z, r = PRE
    k.rod(x, y0, z, [(r - 6, -92), (r, -88), (r, 0)], "cast", n=20)
    for i in range(6):
        k.rod(x, y0, z, [(r + 3, -80 + 13 * i), (r + 3, -76 + 13 * i)], "cast", n=20)
    k.slab(x - 24, x + 24, y0 - 82, y0 - 20, z + r - 8, z + r + 14, "cast")
    return k.out("pneumatic")


def drive(k):
    """Belts, pulleys and spring idlers."""
    y = PLATE[1]
    k.rod(MOT[0], y, MOT[1], [(56, 0), (56, 18), (30, 20), (30, 36)], "alu", n=28)
    k.rod(MOT[0], y - 12, MOT[1], [(12, 0), (12, 54)], "steel", n=10)
    k.rod(VAC[0], y - 12, VAC[1], [(20, 12), (20, 30), (10, 32)], "alu", n=20)
    k.rod(PRE[0], y - 12, PRE[1], [(38, 32), (38, 48), (12, 50)], "alu", n=24)
    k.belt(y + 2, 14, (VAC[0], VAC[1], 20.5), (MOT[0], MOT[1], 56.5), th=3.4, n=10)
    k.belt(y + 22, 12, (MOT[0], MOT[1], 30.5), (PRE[0], PRE[1], 38.5), th=3.4, n=10)
    for x0, z0, x1, z1 in ((126, 396, 136, 340), (230, 236, 226, 196)):
        k.bar(x0, z0, x1, z1, 14, y - 10, y - 3, "steel")
        k.rod(x1, y - 3, z1, [(13, 0), (13, 24)], "steel", n=14)
    return k.out("belts")


def covers(k):
    """Belt access covers at the rear, with the card of replacement dates."""
    k.slab(66, 332, 330, 336, 292, 474, "frame", 1)
    k.slab(66, 332, 330, 336, 92, 288, "frame", 1)
    for z in (270, 140):
        k.rod(80, 336, z, [(6, 0), (6, 6), (4, 9)], "nylon", n=10)
    k.show("replacement", 130, 170, 264, 336.8, 392, BACK)
    return k.out("belt_covers")


def supply(k):
    """Multivolt supply: zinc box with the transformer, capacitors and rectifiers inside its open top, fuses at the rear."""
    x0, x1, y0, y1, z0, z1 = -170, 60, -40, 322, 111, 432
    k.slab(x0, x1, y1 - 4, y1, z0, z1, "zinc")
    k.show("supply", x1 - x0 - 2, z1 - z0 - 4, (x0 + x1) / 2, y1 + 0.5, (z0 + z1) / 2, BACK)
    k.slab(x0, x1, y0, y0 + 4, z0, z1, "zinc")
    for x in (x0, x1 - 3):
        k.slab(x, x + 3, y0 + 4, y1 - 4, z0, z1 - 60, "zinc")
    k.slab(x0 + 3, x1 - 3, y0 + 4, y1 - 4, z0, z0 + 4, "zinc")
    if k.fine:  # nothing of it shows while the unit is whole
        k.slab(x0 + 20, x0 + 150, y0 + 30, y0 + 160, z0 + 4, z0 + 40, "steel")
        k.slab(x0 + 34, x0 + 136, y0 + 40, y0 + 150, z0 + 40, z0 + 190, "copper", 4)
        k.slab(x0 + 20, x0 + 150, y0 + 30, y0 + 160, z0 + 190, z0 + 226, "steel")
        for i in range(6):
            k.rod(
                x1 - 42 - 64 * (i % 2),
                y0 + 200 + 46 * (i // 2),
                z0 + 4,
                [(22, 0), (22, 170), (20, 172)],
                "can",
                "z",
                14,
            )
            for dx in (-8, 8):
                k.rod(
                    x1 - 42 - 64 * (i % 2) + dx, y0 + 200 + 46 * (i // 2), z0 + 176, [(4, 0), (4, 8)], "brass", "z", 6
                )
        k.slab(x1 - 80, x1 - 4, y0 + 30, y0 + 160, z0 + 200, z0 + 206, "alu")
        for i in range(6):
            k.slab(x1 - 78 + 13 * i, x1 - 74 + 13 * i, y0 + 30, y0 + 160, z0 + 150, z0 + 200, "alu")
        k.loom(
            [
                (x1 - 40, y0 + 200, z0 + 200),
                (x1 - 100, y0 + 200, z0 + 236),
                (x0 + 90, y0 + 110, z0 + 246),
                (x0 + 84, y0 + 80, z0 + 228),
            ],
            ("red", "tile", "yellow", "wblue"),
            2.4,
            6,
            (0, 1, 0),
            4,
        )
    for i in range(4):
        x, z = -40 - 26 * (i % 2), 406 - 32 * (i // 2)
        k.rod(x, y1, z, [(9, 0), (9, 4), (7, 6), (7, 20)], "resbrown", n=10)
    k.rod(-104, y1, 392, [(9, 0), (9, 5)], "steel", n=12)
    k.slab(-40, 40, y1, y1 + 12, 112, 124, "alu")
    return k.out("supply")


def ac_box(k):
    x0, x1, y0, y1, z0, z1 = -296, -182, 110, 324, 111, 440
    k.slab(x0, x1, y0, y1, z0, z1, "zinc", 1)
    k.show("acbox", 110, 200, (x0 + x1) / 2, y1 + 0.5, 210, BACK)
    k.show("warning", 98, 62, (x0 + x1) / 2, y1 + 0.6, 352, BACK)
    for x, z in ((-206, 262), (-236, 254), (-262, 274), (-216, 206)):
        k.rod(x, y1, z, [(8, 0), (8, 5), (5, 6), (5, 16)], "black", n=10)
    k.rod((x0 + x1) / 2, y1, 140, [(26, 0), (26, 16), (22, 18)], "black", n=16)
    return k.out("ac_box")


def signal(k):
    """Signal connector in the lower corner, on the cable of the tape control."""
    k.slab(252, 330, 276, 336, 84, 100, "zinc")
    k.slab(262, 320, 272, 337, 100, 176, "tile", 2)
    for i in range(4):
        k.slab(264, 318, 337, 339, 108 + 17 * i, 118 + 17 * i, "zinc")
    k.cord([(290, 306, 176), (300, 312, 210), (342, 318, 330), (345, 318, 480), (345, 318, 900)], 7, "nylon", 6)
    return k.out("signal")
