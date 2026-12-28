"""Front of the IBM 3830-2 behind its doors: regulators, their blowers, the two bulk supplies and the bias supply. Figures LOC 2 to LOC 10."""

from machines.ctl_ibm3830_layout import (
    BOX, BULK, BULK_Z, CTL, DECK, FRONT_POSTS, FX, FY, MID, PSH, PSW, SEQ, SUPPLIES, WALL, Z1, T,
)  # fmt: skip

F0 = -FY + 6  # plane of the plates in front
REG = F0 + 34  # faces of the regulators, behind their cover
BX0, BX1 = -FX + FRONT_POSTS[1] + T, -FX + FRONT_POSTS[2]  # regulator bay


def regulator(k, name, card=True):
    """Finned heat sink with the regulator's face beside it. Those at the right stand on their heads, as PWR 50 notes."""
    x, z, down = SUPPLIES[name]
    s = -1 if down else 1
    k.on((x + PSW / 2, REG, z + PSH / 2), (s, 0, 0), (0, 0, s))
    a, b = -PSW / 2, PSW / 2
    c, d = -PSH / 2 + 2, PSH / 2 - 2
    k.slab(a + 12, a + 30, c, d, -220, -4, "shell")
    for i in range(4):
        k.slab(a + 3 * i, a + 3 * i + 1.4, c, d, -220, 0, "shell")
    for i in range(5):
        k.slab(a + 32 + 3 * i, a + 33.4 + 3 * i, c, d, -220, 0, "shell")
    for i in range(3):  # power transistors in the channel of the sink
        k.bar(a + 21, c + 24 + 48 * i, 0, 7.5, -4, 3, "bright", "z", 12)
    k.slab(a + 46, b, c, d, -220, -2, "zinc")
    k.label(name, b - a - 46, d - c, (a + 46 + b) / 2, 0, -1.8)
    for v in (64, 54.5, 45):
        k.screw(b - 6, v, -2, 3)
    for u, v in ((b - 25, -67), (b - 9, -67)):
        k.screw(u, v, -2, 3)
    if card:
        plug(k, a, b)
    k.at(0, 0, 0)


def plug(k, a, b):
    """The regulator card on edge in its slot, with its potentiometer."""
    u = a + 46 + 30
    k.slab(u - 1, u + 1, -58, 40, -1.6, 22, "pcb")
    k.slab(u - 7, u + 7, -58, 40, 22, 25, "phenol", 1)
    k.slab(u + 1, u + 11, 22, 34, 4, 18, "wireblue")
    k.bar(u + 6, 28, 0, 3, 18, 28, "brass", "z", 8)
    for i in range(4):
        k.bar(u + 6, 10 - 14 * i, 0, 4, 2, 15, "steel", "z", 8)


def bay(k, skip=(), inside=False):
    """Regulator bay: side channels, the fixed plate at the left, the air duct above PS 6."""
    z0, z1 = MID + 13, DECK
    k.slab(-26, -20, F0, WALL - 4, z0, z1, "zinc")
    k.slab(BX1 - 6, BX1, F0, WALL - 4, z0, z1, "zinc")
    k.slab(BX0, -44, F0, F0 + 3, z0, z1, "zinc")
    k.slab(-44, -20, F0 - 2, F0 + 3, z0, z1, "inner")
    for z in (z0 + 22, z0 + 230, z1 - 24):
        k.bar(-32, 0, z, 5, F0 - 6, F0 - 2, "bright", "y", 6)
        k.bar(BX0 + 14, 0, z, 5, F0 - 4, F0, "bright", "y", 6)
    if not inside:
        return
    k.slab(232, 344, F0 + 12, WALL - 30, 1058, 1062, "zinc")  # duct: open box over PS 6
    for x in (232, 341):
        k.slab(x, x + 3, F0 + 12, WALL - 30, 1062, 1198, "zinc")
    k.slab(235, 341, F0 + 12, F0 + 15, 1062, 1198, "zinc")
    for i in range(4):
        for j, c in enumerate(("red", "wireblue", "yellow")):
            x = 112 + 24 * i + 6 * j
            k.cord([(100, F0 + 16, 1180 - 75 * i - 10 * j), (x, F0 + 14, 1160 - 75 * i), (x + 6, F0 + 60, 1000 - 40 * i), (150 + 7 * j + 10 * i, WALL - 20, 770)], 2.6, c, 5, 3)  # fmt: skip
    for n in SUPPLIES:
        if n not in skip:
            regulator(k, n)


def bay_cover(k):
    """Plate over the regulators at the right."""
    x0, x1, z0, z1 = -18, BX1 - 8, MID + 15, DECK - 2
    k.slab(x0, x1, F0 - 2, F0 + 1, z0, z1, "zinc")
    k.slab(x0, x0 + 3, F0 + 1, F0 + 26, z0, z1, "zinc")
    k.slab(x1 - 3, x1, F0 + 1, F0 + 26, z0, z1, "zinc")
    for x in (x0 + 12, x1 - 12):
        for z in (z0 + 20, (z0 + z1) / 2, z1 - 20):
            k.bar(x, 0, z, 5, F0 - 5, F0 - 2, "bright", "y", 6)


def fan_cover(k):
    k.slab(BX0 + 2, BX1 - 2, F0 - 3, F0, DECK + T + 2, Z1 - T - 2, "zinc")
    for x in (BX0 + 16, 30, BX1 - 16):
        for z in (DECK + 44, Z1 - 44):
            k.bar(x, 0, z, 5, F0 - 7, F0 - 3, "bright", "y", 6)


def deck(k):
    """Top plate with the two outlets of the blowers."""
    z = Z1 - T - 8
    a, b = F0 + 26, WALL - 28
    xs = (BX0 + 4, -330, -150, 100, 280, BX1 - 4)
    for i in (0, 2, 4):
        k.slab(xs[i], xs[i + 1], a, b, z, z + 3, "zinc")
    for i in (1, 3):
        k.slab(xs[i], xs[i + 1], a, a + 50, z, z + 3, "zinc")
        k.slab(xs[i], xs[i + 1], b - 40, b, z, z + 3, "zinc")
        k.slab(xs[i], xs[i + 1], a + 50, b - 40, z - 6, z - 4, "void")


def bulk(k, inside=False):
    """Front of the bulk supplies: window plate, plates of the heat sinks, breaker panel; pierced plate below."""
    z0, z1 = BULK_Z
    y = F0
    k.slab(-600, 610, y + 3, WALL - 4, z1, z1 + 3, "zinc")
    k.slab(-600, -597, y + 3, WALL - 4, 130, z1, "zinc")
    k.slab(607, 610, y + 3, WALL - 4, 130, z1, "zinc")
    a, b = BULK["window"]
    k.frame(a, b - 1, y, y + 3, z0, z1, 52, "zinc", "y")
    if not inside:
        k.slab(a + 52, b - 53, y + 30, y + 32, z0 + 52, z1 - 52, "void")
    if not inside:
        sink_plate(k, "one")
    sink_plate(k, "two")
    breakers(k)
    k.slab(-597, 607, y + 2, y + 20, z0 - 22, z0 - 2, "steelframe")


def sink_plate(k, which):
    a, b = BULK[which]
    z0, z1 = BULK_Z
    k.slab(a + 1, b - 1, F0, F0 + 3, z0, z1, "zinc")
    n = 6 if which == "one" else 3
    for i in range(n):
        for z in (z0 + 60, z1 - 60):
            k.bar(a + (b - a) * (i + 0.5) / n, 0, z + (20 if i % 2 else 0), 5, F0 - 4, F0, "bright", "y", 6)
    k.slab((a + b) / 2 - 34, (a + b) / 2 + 34, F0 - 0.5, F0, 500, 550, "label")


def breakers(k):
    """CP11 to CP18 one above the other, two empty places below: figure LOC 8."""
    a, b = BULK["cp"]
    z0, z1 = BULK_Z
    x = (a + b) / 2
    k.slab(a + 1, b - 1, F0, F0 + 3, z0, z1, "zinc")
    k.on((x, F0, 0))
    k.slab(-19, 19, z0 + 14, z1 - 18, 0, 1.5, "black2")
    for i in range(8):
        z = z1 - 33 - 28 * i
        k.slab(-18, 18, z - 12.5, z + 12.5, 1.5, 6, "black")
        k.slab(-9, 8, z - 4, z + 7, 6, 20, "cardedge", 3)
        k.label(f"CP{11 + i}", 20, 8, 42, z, 0.4)
        for s in (-1, 1):
            k.screw(s * 25, z - 6 * s, 0, 3.4)
    k.at(0, 0, 0)


def kick(k):
    """Pierced plate before the transformers."""
    k.slab(-595, 605, F0 - 1, F0 + 1, 130, 340, "charcoal")
    for i in range(8):
        k.on((-520 + 150 * i, F0 - 1.3, 235)).label("perforated", 150, 190)
    k.at(0, 0, 0)


def bias(k):
    """PS 15: four capacitors in a strap before the transformer, terminal strip TB2."""
    x0, x1, z0, z1, y0 = 404, 548, 930, 1180, -300
    k.slab(x0, x1, y0 + 74, y0 + 77, z0, z1, "zinc")
    k.slab(x1 - 3, x1, y0 - 10, y0 + 74, z0 + 20, z1 - 20, "zinc")
    k.slab(x0, x1, y0 + 77, WALL - 2, z0 + 60, z0 + 63, "zinc")
    for i in range(4):
        z = z0 + 44 + 54 * i
        k.bar(0, y0 + 40, z, 24, x0 + 6, x1 - 30, "can", "x", 14, 2)
    k.slab(x0 + 48, x0 + 56, y0 + 12, y0 + 16, z0 + 14, z1 - 14, "white")
    k.on((x1 - 14, y0 - 10, (z0 + z1) / 2), (0, 0, -1), (1, 0, 0)).strip(0, 0, 0, 8, 20, 26, (None, None))
    k.at(0, 0, 0)
    k.slab(x0, x0 + 3, -340, y0 + 74, z0, z0 + 20, "zinc")


def cables(k):
    """Left bay: duct of the air at its foot and the cables that come down from the gate."""
    k.slab(-722, -600, -345, -90, 126, 720, "zinc")
    for z in (200, 420, 640):
        k.bar(-700, 0, z, 5, -349, -345, "bright", "y", 6)
        k.bar(-622, 0, z, 5, -349, -345, "bright", "y", 6)
    k.slab(-500, -474, -340, WALL, 752, 1464, "zinc")
    k.slab(-560, -500, -250, -120, 1010, 1300, "zinc", 2)  # box of TB10
    k.on((-530, -250.4, 1155), (0, 0, -1), (1, 0, 0)).strip(0, 0, 0, 10, 20, 34, ("red", "yellow"))
    k.at(0, 0, 0)
    cols = ("cable", "cablegrey", "cable", "ribbon", "cable", "cablegrey", "ribbon")
    for i, c in enumerate(cols):
        x = -700 + 17 * i
        k.cord([(x, -60, 1440), (x, -120, 1400), (x + 4, -180 - 6 * i, 1200), (x, -200 - 8 * i, 900), (x + 3, -190, 724)], 7, c, 7, 4)  # fmt: skip
    for z in (1290, 960):
        k.slab(-712, -588, -262, -256, z, z + 8, "steel")
        k.slab(-712, -706, -262, -60, z, z + 8, "steel")


def ends(k):
    """Front ends of the power boxes with their breakers, figure LOC 10."""
    x0, x1, y0, _ = BOX
    for (z0, z1), rows in (
        (SEQ, ((9, 60), (10, 96), (6, 132))),
        (CTL, ((1, 50), (2, 76), (3, 102), (4, 128), (5, 154))),
    ):
        k.slab(x0, x1, y0, y0 + 3, z0, z1, "zinc")
        for n, down in rows:
            z = z1 - down
            k.on((x1 - 80, y0, z))
            k.tube([(8, 0), (8, 3), (5, 4), (5, 2)], "steel", "z", 10)
            k.wire([(0, 0, 2), (0, 5, 15)], 2.6, "bright", 6)
            k.label(f"CP{n}", 20, 8, 28, 0, 0.4)
            k.at(0, 0, 0)
    for n, z in ((7, 880), (8, 830)):
        k.on((x1 - 80, y0, z))
        k.breaker(0, 0, 22, 40)
        k.label(f"CP{n}", 20, 8, 30, 0, 0.4)
        k.at(0, 0, 0)


def fixed(k, skip=(), inside=False):
    """The near model leaves out what stands behind screwed covers."""
    bay(k, skip, inside)
    if inside:
        deck(k)
    bulk(k, inside)
    bias(k)
    cables(k)
