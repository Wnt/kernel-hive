"""Power column V, plenum B and the rear of the power side of an opened DPS 8/70M cabinet. Draws into the Kit of dps8_racks_logic.py;
places from dps8_racks_slots.py."""

import math

from machines import dps8_racks_layout as lay
from machines import dps8_racks_slots as sl

X0, X1 = sl.V
Y = 92.0  # back of the front plates; their faces stand at 88
DEEP = 300.0  # ESTIMATE: no photo shows a regulator out of its bay
CLEAR, SHIFT = (
    75.0,
    44.0,
)  # forward until the front plate is clear of the column, then to the right to pass the edge of the open door
SLIDES = ("vh1", "vg1", "vf1")
TERMINALS = lay.D - 178  # where the regulators' output bars stand at the rear
MOTOR = (X0 + 146, sl.up(324))  # axis of the blower


def spot(loc):
    return next((a, b) for n, a, b in sl.COLUMN if n == loc)


def plate(k, loc, kind):
    """Front plate with its picture, the piano hinge at its left, two quarter-turn screws."""
    z0, z1 = spot(loc)
    k.bar(X0, X1, Y - 4, Y, z0 + 1.5, z1 - 1.5, "sheet")
    if kind != "blank":
        k.card("f_" + kind, X0 + 1, X1 - 1, z0 + 2.5, z1 - 2.5, Y - 4.3)
    if z0 > sl.up(1000):
        k.pin(X0 + 5, (z0 + z1) / 2, Y - 8, Y - 4, 0.1, "steel", 3)
        k.bar(X0 + 1, X0 + 7, Y - 7, Y - 4, z0 + 12, z1 - 12, "steel")
        for z in (z0 + 24, z1 - 24):
            k.pin(X1 - 9, z, Y - 8, Y - 4, 5, "steel", 10)
            k.pin(X1 - 9, z, Y - 8.4, Y - 8, 2, "void", 6)


def regulator(k, loc, kind):
    """A +5 V regulator: front as in open-01, the box behind it a plain ESTIMATE."""
    z0, z1 = spot(loc)
    plate(k, loc, kind)
    k.bar(X0 + 26, X1 - 54, Y, Y + DEEP, z0 + 8, z1 - 8, "sheet")
    for i in range(9):  # cooling slots in its lid
        k.bar(X0 + 50, X1 - 80, Y + 40 + i * 26, Y + 48 + i * 26, z1 - 8.2, z1 - 7.8, "void")
    if kind == "master":
        for x, z in ((112, 13), (166, 13)):
            k.pin(X0 + x, z0 + z, Y - 8, Y - 4, 3, "gold", 8)


def column(k, unit, bays):
    """Everything of zone V that stays: plates, shelves, dividing wall, switches; `bays` True where regulators and blower come out."""
    for loc, z0, z1 in sl.COLUMN:
        kind = sl.PLATES[unit][loc]
        if not (bays and loc in SLIDES):
            if loc in SLIDES and kind != "blank":
                regulator(k, loc, kind)
            else:
                plate(k, loc, kind)
        k.bar(X0, X1, Y + 2, TERMINALS - 40, z0 - 1.2, z0 + 1.2, "sheet")
    k.bar(X0, X1, Y + 2, TERMINALS - 40, sl.HIGH - 1, sl.HIGH + 1, "sheet")
    k.bar(X1 + 1, X1 + 3, Y - 4, lay.D - 122, sl.LOW, sl.HIGH, "sheet")
    k.bar(X0 - 2, X0 - 0.5, Y, TERMINALS - 40, sl.LOW, sl.HIGH, "sheet")
    k.bar(X0, X1, TERMINALS - 44, TERMINALS - 40, sl.up(460), sl.HIGH, "void")
    if unit != "cpu":  # running-time meter in VJ1 (open-01)
        z = spot("vj1")[0] + 52
        y = 60 if unit == "iom" else 68  # the memory unit's door has a box in front of it
        k.bar(X0 + 118, X0 + 222, y, Y - 4, z, z + 72, "soft")
        k.bar(X0 + 130, X0 + 174, y - 1, y, z + 22, z + 58, "cream")
    else:
        z0, z1 = spot("vj1")
        k.pin(X0 + 68, z1 - (z1 - z0) * 0.34, Y - 12, Y - 4, 5, "lampred", 12)
    if unit == "cpu":  # two plates, VE2 and VE1, side by side in the system manual's figure
        z0, z1 = spot("ve1")
        k.bar(X0 + 136.6, X0 + 137.6, Y - 4.3, Y - 4, z0 + 1.5, z1 - 1.5, "void")
    # mains breaker with its handle, the pressure switch with a tan tube beside it (open-01), the conduit to the mains box
    z0, z1 = spot("s02")
    k.bar(X0 + 84, X0 + 158, Y - 16, Y - 4, z0 + 26, z1 - 30, "plug")
    k.bar(X0 + 114, X0 + 128, Y - 34, Y - 16, z0 + 58, z0 + 78, "soft")
    k.bar(X0 + 8, X0 + 44, Y - 26, Y - 4, z0 + 18, z0 + 62, "grey")
    k.lead(
        [
            (X0 + 26, Y - 18, z0 + 62),
            (X0 + 24, Y - 24, z0 + 86),
            (X0 + 14, Y - 20, z0 + 104),
            (X0 + 8, Y - 6, z0 + 112),
        ],
        4,
        "tan",
        7,
        4,
    )
    g = sl.B[0]
    k.lead(
        [
            (X0 + 232, Y - 4, z0 + 64),
            (X0 + 246, Y - 30, z0 + 60),
            (g + 16, Y - 38, z0 + 30),
            (g + 42, Y - 32, z0 - 40),
            (g + 45, Y - 8, sl.up(330)),
        ],
        10,
        "hose",
        10,
        5,
    )


def plenum(k):
    """Zone B: the air duct, and the mains box at its foot."""
    a, b = sl.B
    k.bar(a, b, 84, lay.D - 114, sl.up(332), sl.HIGH, "duct")
    k.bar(a + 2, b - 2, 74, lay.D - 130, sl.LOW, sl.up(328), "sheet")
    k.card("p_warn", a + 4, b - 4, sl.up(197), sl.up(318), 73.7)
    y = lay.D - 113.6
    k.card("tri", a + 18, a + 62, sl.up(1690), sl.up(1690) + 40, y, True)
    for z in (1180, 760, 420):
        k.card("upright", a + 32, a + 49, sl.up(z), sl.up(z) + 76, y, True)
    for i in range(7):  # knurled thumbscrews (inside-04)
        for x in (a + 7, b - 7):
            k.pin(x, sl.up(370 + 228 * i), y, y + 12, 5.5, "steel", 10)


def power_rear(k, km, fine):
    """The rear of zone V: per regulator two aluminium terminal bars and black straps to the busbar over the plenum (inside-04, inside-06)."""
    y = TERMINALS
    for i, (_, z0, z1) in enumerate(sl.COLUMN):
        if 1 <= i <= 3:
            continue
        k.bar(X0 + 4, X1 - 6, y - 38, y - 8, z0 + 5, z1 - 5, "cap")
    for loc in SLIDES:
        z0, z1 = spot(loc)
        for q, x in enumerate((X0 + 92, X0 + 140)):
            km.bar(x - 14, x + 14, y - 38, y - 26, z0 + 14, z1 - 14, "rail")
            for j in range(4 if fine else 2):
                k.pin(x, z0 + 30 + j * (z1 - z0 - 60) / (3 if fine else 1), y - 26, y - 20, 6, "steel", 6)
            for j in range(3 if fine else 1):
                z = z0 + 34 + j * 30 + q * 9
                pts = [
                    (x, y - 20, z),
                    (x + 34, y + 2, z + 4),
                    (X1 - 18, lay.D - 116, z + 8),
                    (sl.B[0] + 14, lay.D - 98, z + 10),
                    (sl.B[1] - 14, lay.D - 98, z + 11),
                    (sl.CAGE[0] - 9, lay.D - 102, z + 12),
                ]
                k.lead(pts, 7 if fine else 9, "strap", 6, 3)
    x = X1 - 30
    k.lead(
        [
            (x, y - 6, sl.up(470)),
            (x - 6, y + 14, sl.up(640)),
            (x + 4, y + 16, sl.up(1000)),
            (x - 4, y + 12, sl.up(1420)),
            (x, y - 6, sl.up(1700)),
        ],
        9,
        "plug",
        7,
        5,
    )
    k.lead(
        [
            (x + 9, y - 6, sl.up(470)),
            (x + 5, y + 20, sl.up(640)),
            (x - 7, y + 22, sl.up(1000)),
            (x + 7, y + 20, sl.up(1420)),
            (x + 8, y - 6, sl.up(1700)),
        ],
        5,
        "white",
        6,
        5,
    )


def filter_front(k, back=False):
    """Screen in an aluminium frame before the blower; the same stands behind it."""
    y0, y1 = (lay.D - 192, lay.D - 176) if back else (72, Y)
    z0, z1 = sl.LOW, sl.up(458)
    for a, b, c, d in (
        (X0, X1, z0, z0 + 9),
        (X0, X1, z1 - 9, z1),
        (X0, X0 + 9, z0 + 9, z1 - 9),
        (X1 - 9, X1, z0 + 9, z1 - 9),
    ):
        k.bar(a, b, y0, y1, c, d, "steel")
    for y, rear in ((y0 + 7, False), (y1 - 3, True)):
        k.card("mesh", X0 + 9, X1 - 9, z0 + 9, z1 - 9, y, rear)


def blower(k):
    """Centrifugal blower: scroll with its inlet ring to the front, wheel, motor behind, outlet up into the plenum side. The system manual's
    cabinet figure shows ring and square; the rest is an ESTIMATE."""
    cx, cz = MOTOR
    n = 28
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 88 + 16 * i / n
        out.append((cx + r * math.cos(t), cz + r * math.sin(t)))
    f0, f1 = 130, 300
    a = k._add([(x, f0, z) for x, z in out])
    b = k._add([(x, f1, z) for x, z in out])
    ring = [(cx + 62 * math.cos(2 * math.pi * i / n), cz + 62 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    c = k._add([(x, f0, z) for x, z in ring])
    e = k._add([(x, f0 + 14, z) for x, z in ring])
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, b + i, b + j, a + j][::-1], "doorbox")
        k.poly([a + i, a + j, c + j, c + i], "doorbox")
        k.poly([c + i, c + j, e + j, e + i], "steel")
    k.poly([e + i for i in range(n)], "void")
    k.poly([b + i for i in reversed(range(n))], "doorbox")
    for i in range(18):
        t = 2 * math.pi * i / 18
        k.at(cx + 50 * math.cos(t), 134, cz + 50 * math.sin(t), ry=-math.degrees(t) + 35)
        k.box(16, 6, 1.4, "grey", 0, 0, 0)
    k.at()
    k.pin(cx, cz, 128, 144, 18, "steel", 16)
    k.pin(cx, cz, f1, f1 + 110, 52, "soft", 18)
    k.bar(cx - 78, cx + 78, 150, 390, sl.LOW + 6, sl.LOW + 14, "frame")
    for x in (cx - 60, cx + 60):
        k.bar(x - 6, x + 6, 160, 290, sl.LOW + 14, cz - 60, "frame")


def rear_space(k):
    """The rear of zone W: boxes and leads (inside-04)."""
    x0, x1 = sl.W[0] + 8, sl.W[1] - 30
    y = lay.D - 178
    k.bar(x0 - 6, sl.W[1], y - 2, y, sl.LOW + 240, sl.HIGH, "void")
    for z in (1560, 1250, 940, 630):
        k.bar(x0 + 46, x1, y, y + 18, sl.up(z), sl.up(z) + 150, "soft")
        k.bar(x0 + 56, x0 + 100, y + 18, y + 20, sl.up(z) + 100, sl.up(z) + 114, "cream")
    for i in range(3):
        x = x0 + 12 + i * 12
        k.lead(
            [
                (x, y + 12, sl.up(440)),
                (x + 4, y + 22, sl.up(800)),
                (x - 3, y + 24, sl.up(1200)),
                (x + 2, y + 12, sl.up(1700)),
            ],
            5,
            ("plug", "grey", "plug")[i],
            6,
            4,
        )
