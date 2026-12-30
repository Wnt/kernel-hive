"""Inside of the Consul 254 below the type basket. The photos show the basket, the ribbon, the carriage and the relay contacts at the rear;
the motor, its roller, the magnets and the contacts of the keys follow the usual build of an electric type bar machine and are an ESTIMATE."""

import bits
from machines.consul254 import layout as lay
from machines.consul254.keys import keys, onto


def frame(m, arts):
    """Two side plates with cross bars that carry the works."""
    k = bits.Kit(arts["flat"])
    for s in (-1, 1):
        x = s * 141
        a = [(x - 1.2, y, z) for y, z in ((-58, 14), (150, 14), (150, 88), (60, 88), (30, 80), (-58, 80))]
        b = [(x + 1.2, y, z) for _, y, z in a]
        n, q = k._add(a), k._add(b)
        k.poly([n + i for i in reversed(range(6))], "dull")
        k.poly([q + i for i in range(6)], "dull")
        for i in range(6):
            j = (i + 1) % 6
            k.poly([n + i, n + j, q + j, q + i], "steel")
    for y, z in ((-54, 74), (146, 82), (146, 20)):
        k.at(0, y, z).tube([(4, -140), (4, 140)], "steel", "x", 10)
    k.at()
    return [k.make("bits_frame", m["flat"])]


def motor(m, arts):
    k = bits.Kit(arts["flat"])
    k.at(80, 108, 50)
    k.tube([(10, -48), (24, -46), (29, -40), (29, 40), (24, 46), (10, 48)], "iron", "x", 26)
    k.tube([(4, 48), (4, 54, "brass"), (10, 54), (10, 57)], "steel", "x", 14)
    for i in range(7):
        k.box(3, 60, 1, "deep", x=(i - 3) * 9, z=27.6, y=0)
    k.at()
    k.box(70, 46, 5, "steel", x=80, y=108, z=15)
    for x in (52, 108):
        k.box(8, 8, 8, "iron", x=x, y=108, z=20)
    k.at(8, 118, 18).tube([(13, 0), (13, 52), (11, 53)], "dull", "z", 18)  # its capacitor
    k.at(8, 118, 71).box(14, 8, 3, "tan")
    k.at()
    k.wire([(6, 116, 74), (14, 112, 82), (34, 108, 72), (42, 106, 60)], 1.3, "red", 5)
    k.wire([(10, 120, 74), (20, 118, 84), (40, 114, 70), (44, 110, 56)], 1.3, "blue", 5)
    return [k.make("bits_motor", m["flat"])]


def roller(m, arts):
    """The turning roller from which each type bar takes its blow."""
    k = bits.Kit(arts["flat"])
    k.at(0, 36, 56)
    k.tube([(4, -134), (4, -122), (12, -122), (12, 118), (4, 118), (4, 124), (17, 124), (17, 131), (4, 131), (4, 134)], "black", "x", 24)
    for i in range(23):
        k.tube([(12.3, -116 + 10 * i), (12.3, -115 + 10 * i)], "iron", "x", 16)
    k.at()
    return [k.make("bits_roller", m["flat"])]


def magnets(m, arts):
    """Magnets that release the types, in three rows of sixteen, with their diodes: the habr article describes an 8 x 8 matrix."""
    k = bits.Kit(arts["flat"])
    k.box(272, 58, 2, "board", y=-22, z=17)
    for r in range(3):
        for i in range(16):
            x, y = (i - 7.5) * 16.4, -42 + 19 * r
            k.at(x, y, 19)
            k.tube([(5.6, 0), (5.6, 1, "copper"), (5.1, 1), (5.1, 15, "tan"), (5.6, 15), (5.6, 16, "steel"), (2, 16), (2, 17)], "tan", "z", 10)
            k.box(5, 15, 1.2, "steel", y=1, z=17.4)
            if r < 2:
                k.at(x, y + 9.4, 19.6).tube([(0.6, -4), (1.4, -2.6, "black"), (1.4, 2.4), (0.6, 4)], "black", "x", 6)
    k.at()
    for i in range(8):
        k.wire([(-132 + 4 * i, 4 - i, 19), (-138 + 3 * i, 6, 30 + i), (-134 + 3 * i, 20, 24)], 0.7, ("red", "wire", "green", "white")[i % 4], 4)
    return [k.make("bits_magnets", m["flat"])]


def contacts(m, arts):
    """Under the key plate: a frame of rods, a pair of contact springs for each key, the coding bars."""
    k = bits.Kit(arts["flat"])
    h = lay.PLATE[1]
    for key in keys():
        x, y = key.x + key.w / 2, -key.y - key.h / 2
        k.box(3, 3, 17, "steel", x=x, y=y, z=-19)
        k.box(1, 9, 5, "brass", x=x + 3, y=y, z=-20)
    k.box(286, h - 8, 2, "board", y=-h / 2 - 4, z=-22)
    for i in range(7):
        k.box(278, 2, 5, "steel", y=-14 - 17 * i, z=-27)
    for s in (-1, 1):
        k.box(2, h - 6, 26, "dull", x=s * 144, y=-h / 2 - 4, z=-28)
    k.box(60, 12, 9, "white", x=90, y=-20, z=-31)
    return onto([k.make("bits_contacts", m["flat"])])
