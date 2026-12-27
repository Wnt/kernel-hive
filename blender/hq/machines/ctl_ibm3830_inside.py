"""What the covers of the IBM 3830-2 hide and only its opened form shows: figures LOC 6, LOC 8 and LOC 10."""

from machines.ctl_ibm3830_front import F0, REG
from machines.ctl_ibm3830_gate import card
from machines.ctl_ibm3830_layout import BULK, BULK_Z, CARD, SUPPLIES, WALL, PSH, PSW

Z = BULK_Z[0]


def sinks(k):
    """Heat sinks HS1 to HS3 with diodes CR1 to CR18 behind their plate."""
    a, b = BULK["one"]
    w = (b - a) / 3
    for i in range(3):
        c = a + w * (i + 0.5)
        k.slab(c - 72, c + 72, F0 + 16, F0 + 22, Z + 24, Z + 286, "shell")
        for s in (-62, -46, -30, 30, 46, 62):
            k.slab(c + s - 1.5, c + s + 1.5, F0 + 22, F0 + 58, Z + 24, Z + 286, "shell")
        for z in (Z + 50, Z + 258):
            for s in (-1, 1):
                k.bar(c + s * 52, 0, z, 6, F0 + 3, F0 + 16, "white", "y", 8)
        for j in range(6):
            z = Z + 52 + 41 * j
            k.bar(c, 0, z, 11, F0 + 22, F0 + 30, "steel", "y", 6)
            k.bar(c, 0, z, 7, F0 + 30, F0 + 42, "white", "y", 10)
            k.bar(c, 0, z, 2.6, F0 + 42, F0 + 58, "copper", "y", 6)
        k.on((c, F0 + 21.6, Z + 274), (-1, 0, 0)).label(f"tag_HS{i + 1}", 30, 11, 18, 0, 0.6)
        k.at(0, 0, 0)


def bank(k):
    """Filter capacitors of bulk supply 1 on their bracket, joined by bars W1 to W6."""
    x0, y0, z0, r = -262, -252, 455, 38
    k.slab(-306, 78, -112, -109, z0 - 12, 648, "zinc")
    k.slab(-306, 78, y0 + 20, -112, z0 - 12, z0 - 9, "zinc")
    for x in (-306, 75):
        k.slab(x, x + 3, y0 + 30, -112, z0 - 9, 648, "zinc")
    for i in range(5):
        for j in range(2):
            x, z = x0 + 74 + 78 * (i - 1), z0 + 32 + 82 * j
            if i == 4 and j:
                break
            k.bar(x + 4, 0, z, r, y0, -113, "can", "y", 18, 2)
            k.bar(x + 4, 0, z, r - 5, y0 - 1.4, y0, "black2", "y", 18)
            for s in (-1, 1):
                k.bar(x + 4, 0, z + s * 14, 6, y0 - 12, y0 - 1.4, "bright", "y", 6)
    for j in range(2):
        n = 4 - j
        for s in (-1, 1):
            z = z0 + 32 + 82 * j + s * 14
            k.slab(-276, -276 + 78 * n + 34, y0 - 7, y0 - 4, z - 9, z + 9, "copper")


def depths(k):
    """On the rear wall of the case: resonant capacitors C13 to C15; bulk supply 2; the transformers on their rails."""
    y = WALL - 6
    for i, z in enumerate((420, 510, 600)):
        k.on((142, y, z))
        k.slab(-46, 46, -28, 28, 0, 104, "can", 24)
        k.slab(-40, 40, -22, 22, 104, 106, "black2", 18)
        for s in (-1, 1):
            k.bar(s * 20, 0, 0, 7, 106, 118, "bright", "z", 6)
        k.label(f"tag_C{13 + i}", 30, 11, 0, 0, 106.3)
        k.at(0, 0, 0)
    for i in range(3):
        for z in (440, 540):
            k.bar(360 + 84 * i, 0, z, 36, -300, -130, "can", "y", 14, 2)
    k.slab(-450, 330, -330, -318, 124, 140, "zinc")
    k.slab(-450, 330, -120, -108, 124, 140, "zinc")
    for n, x, w in (("TA", -350, 150), ("TB", -190, 150), ("TC", -30, 150), ("T5-B", 96, 84), ("T4-A", 188, 84), ("T6-C", 280, 84)):  # fmt: skip
        k.transformer(x, -220, 140, w, 120, 180 if w > 100 else 150, 0)
        z = 140 + (180 if w > 100 else 150) * 0.81
        k.on((x, -280.6, z)).label("tag_" + n, 32, 11.6)
        k.at(0, 0, 0)
    for a, b, z in ((-400, 20, 322), (70, 310, 294)):  # BTB1 and BTB2
        k.on(((a + b) / 2, -196, z), (1, 0, 0), (0, 1, 0))
        k.at(0, 0, 0)
        k.slab(a, b, -212, -184, z, z + 5, "phenol")
        for i in range(int((b - a) / 30)):
            k.bar(a + 16 + 30 * i, -198, 0, 5, z + 5, z + 11, "bright", "z", 6)


def fans(k):
    """The two blowers over the regulators; each blows up through an opening of the deck."""
    top = 1460
    for x in (-240, 190):
        k.on((x, F0 + 58, 1318))
        k.tube([(84, -150), (96, -150), (96, 0), (62, 0), (58, 5), (52, 5), (52, -6)], "zinc", "z", 28)
        k.tube([(51, -30), (51, -29)], "void", "z", 24)
        k.blades(34, 51, 24, 22, -26, "zinc2")
        k.tube([(33, -29), (33, -2), (24, 3), (0, 4)], "motor", "z", 18)
        for i in range(3):
            k.m, keep = k.m @ k.m.Rotation(2.094 * i, 4, "Z"), k.m
            k.slab(-4, 4, 20, 60, 5, 8, "steel")
            k.m = keep
        k.at(0, 0, 0)
        k.slab(x - 90, x + 90, F0 + 62, F0 + 65, 1390, top - 2, "zinc")
        k.slab(x - 90, x - 87, F0 + 65, F0 + 206, 1390, top - 2, "zinc")
        k.slab(x + 87, x + 90, F0 + 65, F0 + 206, 1390, top - 2, "zinc")
        k.slab(x - 70, x + 70, F0 + 66, F0 + 206, 1206, 1224, "steelframe")
        k.cord([(x + 60, F0 + 200, 1300), (x + 130, F0 + 190, 1270), (x + 150, F0 + 200, 1214)], 4, "cable", 6, 4)


def lone_plug(k, name):
    from machines.ctl_ibm3830_front import plug

    x, z, down = SUPPLIES[name]
    s = -1 if down else 1
    k.on((x + PSW / 2, REG, z + PSH / 2), (s, 0, 0), (0, 0, s))
    plug(k, -PSW / 2, PSW / 2)
    k.at(0, 0, 0)


def lone_card(k):
    card(k, *CARD, "f", True)
