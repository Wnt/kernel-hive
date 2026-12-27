"""Rear of a main frame of the IBM 7094 in the opened model: the two hinged tail gates with their cables, what stands behind them, the wrapped
wires of the outer gates and the blower boxes. After figures 4-4, 4-5 and 13-4 of IBM's installation instructions of 1964 for the 7094 Model II."""

import random

from machines import cpu_ibm7094_case as case
from machines import ibm7094_gates as gates
from machines import ibm7094_ink as ink
from machines import ibm7094_inprint as pr
from machines.ibm7094_wire import W

PW, PH = 640, 720  # one tail gate
PITCH = PW / 9
FINE = 160  # height of the wide field with its fine rows
STEP = (PH - FINE) / 10
YP = case.D - 283
UP, LOW = (966, 1), (222, -1)  # foot of the upper gate E and of the lower gate F, and where the wide field lies
FW, FH = 370, 734
SPOTS = {
    1: ((2, 0), (3, 2), (2, 3), (4, 3), (3, 5), (4, 6), (6, 6), (6, 7), (5, 8), (2, 6)),
    -1: ((2, 9), (3, 8), (5, 9), (6, 8), (4, 6), (2, 5), (6, 5), (3, 3), (5, 3), (4, 2)),
}


def fine(k):
    """Fine rows of contacts in the wide part of a tail gate: sixteen rows, nine blocks."""
    p = ink.Pic(PW, FINE, k, "#8d8f89")
    for c in range(9):
        p.rect(PITCH * c + 3, 3, PITCH * (c + 1) - 3, FINE - 3, "#22201e")
        for r in range(16):
            y = 6 + 9.6 * r
            p.rect(PITCH * c + 5, y + 7, PITCH * (c + 1) - 5, y + 8, "#6c6455")
            for i in range(14):
                p.rect(PITCH * c + 7 + 4.2 * i, y, PITCH * c + 8.8 + 4.2 * i, y + 5.4, "#b39c58")
    return p.done()


def sheet(a):
    s = ink.Sheet("cpu_ibm7094_in", 2048, 2048, pr.FLAT)
    s.feed()
    s.add("wires", pr.wrapped(1.2, FW, FH, 28, 10, 7110, 760), 0.6)
    for i, seed in enumerate((3, 8, 21)):
        s.add(f"card_{i}", pr.card(2.4, seed), 0.55)
    s.add("card_back", pr.card(2.4, 5, True), 0.5)
    s.feed()
    s.add("fine", fine(2.2), 0.55)
    s.add("biscuit", gates.biscuit(3), 0.5)
    s.add("holes", pr.holes(2, 90, 60), 0.5, 0.2)
    s.add("lams", pr.stripes(2.4, 40, 60, 20), 0.45, 0.4)
    return {"in": s.save(a)}


def tower(arts, mat, cx):
    """Frame that carries both tail gates, with the strain relief bar at its foot."""
    k = W(arts, mat)
    y = YP - 8
    for s in (-1, 1):
        k.at(cx).slab(*sorted((s * 330, s * 348)), y - 14, y + 4, case.KICK, 1706, "gate", 1)
        for z in (300, 700, 860, 1050, 1300, 1640):
            k.on((cx + s * 339, y + 4, z), (-1, 0, 0)).screw(0, 0, 0, 4)
    k.at(cx)
    for z in (case.KICK, 945, 1692):
        k.slab(-330, 330, y - 14, y + 4, z, z + 14, "gate", 1)
    for z in (UP[0] + 40, UP[0] + 680, LOW[0] + 40, LOW[0] + 680):
        k.at(cx - 326, YP + 1, z).tube([(6, -16), (6, 16)], "steel", "z", 10)
    k.at(cx)
    return [k.out("tower")]


def biscuit(k, u, v, plug, rnd):
    k.slab(u - PITCH / 2 + 2, u + PITCH / 2 - 2, v - STEP / 2 + 1.5, v + STEP / 2 - 1.5, 0, 7, "white", 1)
    k.label("biscuit", PITCH - 6, STEP - 5, u, v, 7.3)
    if plug:
        k.slab(u - 29, u + 29, v - 22, v + 22, 8, 32, rnd.choice(("cable", "cable", "dark")), 3)
        k.slab(u - 9, u + 9, v - 9, v + 9, 32, 38, "steel", 1.5)
        k.slab(u - 16, u + 16, v - 34, v - 22, 12, 30, "black", 2)


def tail(arts, mat, cx, which):
    """Tail gate E (which = 1, wide field above) or F (-1, wide field below) with its frame cables and external cables."""
    foot, way = UP if which > 0 else LOW
    k = W(arts, mat)
    rnd = random.Random(40 + way)
    mid = foot + PH / 2
    face = lambda: k.on((cx, YP, mid), (-1, 0, 0))  # noqa: E731
    face()
    a, b = (PH / 2 - FINE, PH / 2) if way > 0 else (-PH / 2, -PH / 2 + FINE)
    k.slab(-PW / 2, PW / 2, a, b, -4, 0, "sheet")
    k.label("fine", PW - 4, FINE - 4, 0, (a + b) / 2, 0.4)
    for s in (-1, 1):
        k.slab(*sorted((s * PW / 2, s * (PW / 2 - 8))), a, b, 0, 14, "alu")
    k.slab(-PW / 2 + 8, PW / 2 - 8, a, a + 5, 0, 14, "alu")
    k.slab(-PW / 2 + 8, PW / 2 - 8, b - 5, b, 0, 14, "alu")
    for c in range(10):
        k.slab(-PW / 2 + PITCH * c - 1.5, -PW / 2 + PITCH * c + 1.5, a + 5, b - 5, 0, 10, "alu")
    lo = -PH / 2 if way > 0 else -PH / 2 + FINE
    x0 = -PW / 2 + PITCH * 2
    k.slab(x0, x0 + PITCH * 5, lo, lo + STEP * 10, -4, 0, "sheet")
    for c in range(6):
        k.slab(x0 + PITCH * c - 3, x0 + PITCH * c + 3, lo, lo + STEP * 10, 0, 12, "alu", 0.6)
    place = lambda c, r: (x0 + PITCH * (c - 2 + 0.5), lo + STEP * (r + 0.5))  # noqa: E731
    spots = SPOTS[way]
    for c in range(2, 7):
        for r in range(10):
            biscuit(k, *place(c, r), (c, r) in spots, rnd)
    # hinged side plate and the plain sheets beside the narrow field
    for s in (-1, 1):
        e = s * (PITCH * 2.5 + 4)
        k.slab(*sorted((e, s * PW / 2)), lo, lo + STEP * 10, -4, -2, "gate")
        for r in range(4):
            k.screw(s * (PW / 2 - 12), lo + 60 + 150 * r, -2, 3.6)
    ends = list(spots)
    if way > 0:
        for (c, r), (c1, r1) in ((ends[0], ends[2]), (ends[1], ends[3]), (ends[9], ends[4])):
            (u, v), (p, q) = place(c, r), place(c1, r1)
            k.cord(
                [
                    (u, v - 34, 21),
                    (u + 14, v - 62, 44),
                    ((u + p) / 2 + 20, min(v, q) - 60, 66),
                    (p - 14, q - 62, 46),
                    (p, q - 34, 21),
                ],
                7.5,
                "cable",
                9,
                6,
            )
        for i, (c, r) in enumerate(ends[5:9]):  # through the side to the next frame
            u, v = place(c, r)
            k.cord(
                [(u, v - 34, 21), (u + 6, v - 58, 40), (200, v - 70 + 4 * i, 56), (260, v - 58, 46), (286, v - 54, 42)],
                7.5,
                "cable",
                9,
                5,
            )
    else:
        for i, (c, r) in enumerate(ends):
            u, v = place(c, r)
            g = -238 + 52 * i
            d = 40 + 11 * (i % 4)
            k.cord(
                [
                    (u, v - 34, 21),
                    (u + (g - u) * 0.1, v - 62, d),
                    (u + (g - u) * 0.55, (v - 60 + b) / 2, d + 26),
                    (g, b - 40, 70),
                    (g, a + 24, 58),
                    (g + 2, a - 12, 58),
                ],
                8.5,
                "cable" if i % 3 else "dark",
                9,
                5,
            )
            k.at(cx - g, YP + 58, foot + 8).tube([(9, -8), (14, -6), (14, 6), (9, 8)], "black", "z", 14)
            face()
        k.slab(-300, 300, a, a + 16, 44, 48, "steel")
        k.slab(-300, 300, a, a + 16, 68, 72, "steel")
        for s in (-1, 1):
            k.slab(s * 296 - 4, s * 296 + 4, a, a + 16, 0, 72, "steel")
    # wire side: yellow leads from each connector into looms that run to the hinge
    k.on((cx, YP - 4, mid), (1, 0, 0))
    for c in range(9):
        k.slab(-PW / 2 + PITCH * c + 6, -PW / 2 + PITCH * (c + 1) - 6, a + 6, b - 6, 0, 5, "phenol")
        for j in range(9):
            u = -PW / 2 + PITCH * (c + 0.14 + 0.09 * j)
            k.cord(
                [
                    (u, a + 14 + 15 * (j % 9), 5),
                    (u + 3, (a + b) / 2 + (j - 4) * 5, 15),
                    (u + 34, (a + b) / 2 + (j - 4) * 2.5, 19),
                ],
                1,
                rnd.choice(("yellow", "yellow", "yellow", "red", "white")),
                3,
                2,
            )
    k.cord(
        [
            (PW / 2 - 20, (a + b) / 2, 20),
            (0, (a + b) / 2 - 2, 23),
            (-PW / 2 + 40, (a + b) / 2, 22),
            (-PW / 2 + 16, (a + b) / 2 - way * 60, 20),
        ],
        10,
        "yellow",
        8,
        5,
    )
    for c in range(5):
        for r in range(10):
            u, v = -(x0 + PITCH * (c + 0.5)), lo + STEP * (r + 0.5)
            k.slab(u - 25, u + 25, v - 20, v + 20, 0, 6, "phenol")
            for j in range(5):
                a0, w = u - 18 + 9 * j, v + (12, -12, 6, -6, 13)[j]
                k.cord(
                    [(a0, w, 6), (a0 - 6, v + 3 * (j - 2), 15), (u - 32, v + 2 * (j - 2), 17)],
                    1.1,
                    "yellow" if (j + r) % 6 else "white",
                    3,
                    2,
                )
    for r in range(10):
        v = lo + STEP * (r + 0.5)
        k.cord(
            [
                (150, v, 17),
                (0, v - 3, 19),
                (-190, v + 2, 19),
                (-262, max(lo + 14, min(lo + STEP * 10 - 14, v - way * 14)), 20),
                (-290, max(lo + 16, min(lo + STEP * 10 - 16, v - way * 50)), 20),
            ],
            5,
            "yellow",
            6,
            4,
        )
        for u in (110, -20, -150):
            k.slab(u - 2, u + 2, v - 8, v + 8, 12, 26, "tie", 1)
    k.cord(
        [(-290, lo + 18, 20), (-294, lo + 200, 24), (-290, lo + 400, 24), (-292, lo + STEP * 10 - 18, 20)],
        13,
        "yellow",
        9,
        5,
    )
    return [k.out("tail_e" if way > 0 else "tail_f")]


def distribution(arts, mat, cx):
    """Power distribution of the frame: buses, terminal blocks, circuit protectors, relays for the marginal checks, and the looms to the gates.
    IBM's texts name the parts; form and place are ESTIMATE."""
    k = W(arts, mat)
    y = 150
    face = lambda x=0, z=0: k.on((cx + x, y, z), (-1, 0, 0))  # noqa: E731
    k.at(cx).slab(-300, 300, y - 3, y, 300, 1640, "sheet")
    for z in (330, 960, 1600):
        for s in (-1, 1):
            face().screw(s * 285, z, 0, 5)
    # copper buses, one for each voltage, on insulators
    face()
    for i in range(5):
        u = -268 + 26 * i
        k.slab(u - 7, u + 7, 360, 1610, 22, 26, "copper")
        for z in (400, 800, 1200, 1570):
            k.slab(u - 9, u + 9, z - 9, z + 9, 0, 22, "phenol", 1)
            k.screw(u, z, 26, 5)
        for r in range(9):
            v = 470 + 120 * r + 14 * i
            k.screw(u, v, 26, 3.4)
            k.cord(
                [(u, v, 29), (u + 10, v + 8, 46), (-120, v + 16 - 6 * i, 44), (-104, v + 10 - 5 * i, 20)],
                2.4,
                ("red", "white", "yellow", "blue", "black")[i],
                5,
                4,
            )
    # terminal blocks, upright
    for c, x in enumerate((78, -14)):
        for z in (520, 800, 1080):
            k.on((cx + x, y, z), (0, 0, 1), (1, 0, 0))
            rows = k.strip(0, 0, 0, 14, 17, 40)
            for s, row in zip((-1, 1), rows, strict=True):
                for i, (u, v, w) in enumerate(row):
                    k.cord(
                        [(u, v, w), (u + 2, v + s * 8, w + 8), (u + 8, v + s * 15, w - 2), (u + 30, v + s * 16, 5)],
                        1.9,
                        ("white", "yellow", "red", "black", "blue", "yellow")[(i * 2 + c + (s > 0)) % 6],
                        4,
                        3,
                    )
    # circuit protectors and relays
    face()
    for r in range(2):
        for i in range(9):
            u, v = -60 + 38 * i, 1290 + 84 * r
            k.slab(u - 15, u + 15, v - 32, v + 32, 0, 44, "black", 2)
            k.slab(u - 4, u + 4, v - 8, v + 8, 44, 56, "white", 1)
            for q in (-26, 26):
                k.screw(u, v + q, 44, 3.4)
    for r in range(3):
        for i in range(3):
            k.on((cx - 160 - 46 * i, y, 470 + 130 * r), (-1, 0, 0), (0, 0, 1)).relay(0, 0, 0, 38, 62, 76)
    face()
    for i in range(3):
        k.at(cx - 206, y + 60, 880 + 78 * i).tube(
            [(30, -34), (32, -32), (32, 32), (30, 34)], ("blue", "can", "blue")[i], "x", 22
        )
        k.at(cx - 168, y + 60, 880 + 78 * i).slab(-4, 8, -12, 12, -5, 5, "brass", 1)
    # looms across the top and down to the gates
    for i in range(6):
        k.at(cx)
        k.cord(
            [
                (-290 + 20 * i, y + 20, 1530),
                (-280 + 22 * i, y + 52, 1580 + 7 * i),
                (-60, y + 60, 1604 + 8 * i),
                (180, y + 56, 1600 + 8 * i),
                (270 + 5 * i, y + 40, 1540),
                (276 + 6 * i, y + 34, 900),
                (272 + 6 * i, y + 30, 320),
            ],
            6,
            ("yellow", "yellow", "white", "yellow", "cable", "yellow")[i],
            7,
            4,
        )
    for x in (-200, -40, 120):
        k.slab(x - 4, x + 4, y + 40, y + 74, 1590, 1656, "tie", 1)
    for z in (450, 800, 1150):
        k.slab(262, 318, y + 20, y + 52, z, z + 8, "tie", 1)
    return [k.out("distribution")]


def pins(arts, mat, cx, i):
    """Wrapped yellow wires on the pin side of one outer gate; it covers the printed field of the closed model."""
    k = W(arts, mat)
    rnd = random.Random(i)
    x, wire = cx + case.gate_x(i), -1 if i % 2 == 0 else 1
    y0 = -case.D + 16
    dx, dy = FW / 28, 1 / 10
    for y in (y0 + 20, y0 + 410):
        for z0, z1 in ((case.KICK + 34, 939), (959, case.H - 60)):
            h = z1 - z0
            k.on((x + wire * 62.5, y + FW / 2, (z0 + z1) / 2), (0, wire, 0)).label("wires", FW, h)
            for r in range(11):
                k.slab(-FW / 2, FW / 2, h / 2 - h * dy * r - 1.6, h / 2 - h * dy * r + 1.6, 0, 4, "alu")
            for j in range(120):
                r, c = rnd.randrange(10), rnd.randrange(28)
                a, b = -FW / 2 + dx * (c + 0.4), h / 2 - h * dy * (r + 0.15 + 0.045 * rnd.randrange(16))
                c1, r1 = rnd.randrange(28) if j % 3 else c, min(9, r + (0, 1, 2)[j % 3])
                p, q = -FW / 2 + dx * (c1 + 0.6), h / 2 - h * dy * (r1 + 0.15 + 0.045 * rnd.randrange(16))
                m = (b + q) / 2
                k.cord(
                    [(a, b, 0.4), (a + (p - a) * 0.15, m, 5), (a + (p - a) * 0.85, m, 6), (p, q, 0.4)],
                    0.8,
                    "yellow" if j % 12 else "red",
                    3,
                    2,
                )
    return [k.out(f"pins_{i}")]


def blower(arts, mat, cx, i):
    """Blower box under a gate: plates with screws on top, filter windows at the sides."""
    k = W(arts, mat)
    x, y0 = cx + case.gate_x(i), -case.D + 16
    for y in (y0 + 205, y0 + 595):
        k.at(x, y)
        z0, z1 = case.KICK - 62, case.KICK + 12
        k.slab(-64, 64, -150, 150, z0, z1, "sheet", 1)
        for s in (-1, 1):
            k.on((x + s * 64, y, (z0 + z1) / 2), (0, s, 0))
            k.label("holes", 270, 54, 0, 0, 0.3)
            for a, b, c, d in (
                (-141, 141, 27, 33),
                (-141, 141, -33, -27),
                (-141, -135, -27, 27),
                (135, 141, -27, 27),
                (-3, 3, -27, 27),
            ):
                k.slab(a, b, c, d, 0, 3, "alu")
        k.at(x, y - 151, (z0 + z1) / 2).tube([(26, 0), (28, -4), (28, -26), (20, -32), (5, -33)], "motor", "y", 20)
        k.at()
    return [k.out(f"blower_{i}")]
