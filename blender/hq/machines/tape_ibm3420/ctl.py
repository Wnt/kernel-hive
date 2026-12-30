"""IBM 3803 Model 2 Tape Control: covers, doors, operator's panel, logic gate with the customer engineer's panel, power.

Covers and gate follow the parts catalogue S132-0004; places are read from a front and a rear photo of a 3803 with its doors open.
"""

import math

from machines.ibm7094.kit import mark
from machines.tape_ibm3420.kit import BACK

W, F, B, H = 381.0, -374.65, 336.55, 1524.0  # 30 x 28 x 60 in; its front stands in line with the tape units
HINGE = (W - 1, F + 0.5, 700)
HINGE_REAR = (-W + 1, B - 0.5, 700)
DOOR = 1346  # top of the front door
ROWS = ((1178, 1421), (934, 1156), (678, 903))
COLS = ((24, 348), (-342, -8))  # column B with the CE panel, column A
GX, GY = 380, 300  # hinge side and rear face of the gate


def frame(k):
    for x in (-W + 6, W - 44):
        for y in (F + 40, B - 78):
            k.slab(x, x + 38, y, y + 38, 70, 1500, "frame")
        k.slab(x + 2, x + 36, F + 78, B - 78, 70, 108, "frame")
    for x in (-W + 8, W - 24):
        for z in (740, 1462):
            k.slab(x, x + 16, F + 78, B - 78, z, z + 38, "frame")
    for y in (F + 40, B - 78):
        for z in (70, 1462):
            k.slab(-W + 44, W - 44, y, y + 38, z, z + 38, "frame")
    k.slab(-W + 44, W - 44, F + 40, F + 78, 738, 780, "frame")
    k.slab(-W + 44, W - 44, F + 78, B - 78, 76, 82, "frame")
    for y0, y1 in ((F + 24, F + 28), (B - 26, B - 22)):
        k.slab(-W + 10, W - 10, y0, y1, 10, 78, "black")
    for x in (-W + 101.6, W - 101.6):
        for y in (F + 146, B - 121):
            k.rod(x, y, 38, [(38, -15), (38, 15)], "rubber", "x", 14)
            k.slab(x - 22, x + 22, y - 24, y + 24, 68, 76, "steel")
    return k.out("control_frame")


def top(k):
    k.slab(-W + 1, W - 1, F + 1, B - 1, 1504, 1524, "charcoal", 3)
    k.on((0, 60, 1524.4), (1, 0, 0), (0, 1, 0)).label("louvre", 660, 460)
    k.home()
    return k.out("control_top")


def sides(k):
    """Charcoal cover at the free end of the row; a black sheet towards the tape units."""
    r = k.new()
    k.slab(-W, -W + 5, F + 36, B - 36, 66, 1503, "charcoal")
    r.slab(W - 6, W - 2, F + 40, B - 40, 70, 1500, "frame")
    return [k.out("control_side_left"), r.out("control_side_right")]


def panel(k):
    """Operator's panel above the front door. Returns ([body], lamp)."""
    k.slab(-W + 1, W - 1, F + 26, F + 34, DOOR + 4, 1504, "black")
    for x0, x1, z0, z1 in (
        (-W + 1, W - 1, DOOR + 4, DOOR + 16),
        (-W + 1, W - 1, 1492, 1504),
        (-W + 1, -W + 13, DOOR + 16, 1492),
        (W - 13, W - 1, DOOR + 16, 1492),
    ):
        k.slab(x0, x1, F + 1, F + 26, z0, z1, "charcoal")
    k.slab(-W + 13, W - 13, F + 14, F + 26, 1472, 1492, "charcoal")
    for x0, x1 in ((-366, -110), (-106, 146)):  # places of the switches for more than one control unit, blank here
        for z0, z1 in ((1364, 1416), (1420, 1471)):
            k.slab(x0, x1, F + 10, F + 26, z0, z1, "charcoal", 1)
    k.slab(150, 366, F + 10, F + 26, 1364, 1471, "charcoal", 1)
    k.show("meter", 212, 104, 258, F + 9.6, 1417.5)
    for x in (291, 325):
        k.slab(x - 4, x + 4, F + 6, F + 10, 1433, 1449, "tile")
        k.at(x, F + 6, 1440, rx=-28)
        k.slab(-2.4, 2.4, -14, 0, -2.4, 2.4, "nylon")
        k.home()
    q = k.new()
    q.slab(296, 321, F + 6, F + 10, 1373, 1390, "nylon")
    q.show("power_on", 25, 17, 308.5, F + 5.7, 1381.5)
    return [k.out("control_panel")], mark(q.out("lamp_control_power"), "lamp_control_power")


def front_door(k):
    k.slab(-W + 1, W - 1, F, F + 4, 84, DOOR, "blue", 0)
    for x0, x1, z0, z1 in (
        (-W + 1, -W + 5, 84, DOOR),
        (W - 5, W - 1, 84, DOOR),
        (-W + 5, W - 5, 84, 88),
        (-W + 5, W - 5, DOOR - 4, DOOR),
    ):
        k.slab(x0, x1, F + 4, F + 30, z0, z1, "blue")
    k.slab(-W + 5, W - 5, F + 4, F + 6, 88, DOOR - 4, "white")
    for x in (-200, 60):
        k.slab(x, x + 140, F + 6, F + 22, 96, DOOR - 12, "white", 4)
    k.show("plate3803", 106, 21, W - 100, F - 0.6, DOOR - 48)
    for z in (300, 1180):
        k.slab(-W + 10, -W + 34, F + 22, F + 32, z, z + 44, "steel")
    return [mark(k.out("control_front_door"), "door_control_front")]


def rear_door(k):
    k.slab(-W + 1, W - 1, B - 5, B, 84, 1498, "white")
    for x0, x1, z0, z1 in (
        (-W + 1, -W + 5, 84, 1498),
        (W - 5, W - 1, 84, 1498),
        (-W + 5, W - 5, 84, 88),
        (-W + 5, W - 5, 1494, 1498),
    ):
        k.slab(x0, x1, B - 30, B - 5, z0, z1, "white")
    for x in (-260, -40, 180):
        k.slab(x, x + 90, B - 16, B - 5, 100, 1480, "white", 3)
    for z in (300, 1180):
        k.slab(W - 40, W - 12, B - 32, B - 16, z, z + 44, "steel")
    return [mark(k.out("control_rear_door"), "door_control_rear")]


def gate(k):
    """Frame of the logic gate with six places, and the cooling boxes with their chart cards at its foot."""
    y0, y1 = 168, 276
    for x0, x1 in ((-350, -342), (-8, 24), (348, 356)):
        k.slab(x0, x1, y0, y1, 660, 1440, "frame")
    for z0, z1 in ((1421, 1440), (1156, 1178), (903, 934), (660, 678)):
        k.slab(-342, -8, y0, y1, z0, z1, "frame")
        k.slab(24, 348, y0, y1, z0, z1, "frame")
    k.ex([(150, 540), (276, 540), (292, 560), (276, 660), (150, 660)], -300, 316, "black")
    k.ex([(170, 420), (262, 420), (286, 440), (262, 540), (170, 540)], -262, 278, "black")
    for x, z, n, (a, b) in (
        (190, 604, "chart_b", (268, 292)),
        (-150, 604, "chart_c", (268, 292)),
        (160, 484, "chart_c", (268, 286)),
        (-140, 484, "chart_b", (268, 286)),
    ):
        dz, dy = 100, -16 if b == 292 else -24
        k.on((x, b + 0.8 + dy * 0.44, z - 0), (-1, 0, 0), (0, dy, dz)).label(n, 178, 86, 0, 0, 0.6)
        k.home()
    return k.out("control_gate")


def boards(k):
    """Five boards with their wrapped sides to the rear, screws round their edges, and the flat cables between them."""
    y = 276
    for c, (x0, x1) in enumerate(COLS):
        for r, (z0, z1) in enumerate(ROWS):
            if (c, r) == (0, 0):
                continue
            k.slab(x0 + 2, x1 - 2, y - 14, y + 2, z0 + 2, z1 - 2, "tile")
            k.show(
                "wires_a" if (c + r) % 2 else "wires_b",
                x1 - x0 - 22,
                z1 - z0 - 22,
                (x0 + x1) / 2,
                y + 2.6,
                (z0 + z1) / 2,
                BACK,
            )
            for i in range(5):
                for z in (z0 + 7, z1 - 7):
                    k.rod(x0 + 14 + (x1 - x0 - 28) * i / 4, y + 2, z, [(4, 0), (4, 3)], "nylon", n=6)
            s = x0 + 8 if c == 0 else x1 - 8
            for i in range(3):
                z = z0 + 50 + 60 * i
                k.slab(s - 12, s + 12, y + 3, y + 12, z, z + 9, "tile")
                k.cord(
                    [(s, y + 9, z + 4), (8 + (10 if c == 0 else -10), y + 18, z + 14), (8, y + 14, z + 30)],
                    1.8,
                    "rubber",
                    4,
                    3,
                )
    for i in range(6):
        k.wire([(1 + 3 * i, y + 5, 1430), (1 + 3 * i, y + 5, 700)], 1.6, "pink", 4)
    k.cord([(8, y + 6, 1440), (8, y + 10, 1300)], 7, "yellow", 6)
    for z in (1167, 918):
        k.loom([(-300, y + 6, z), (-150, y + 12, z + 4), (0, y + 10, z - 4)], ("pink",) * 4, 1.4, 2.6, (0, 0, 1), 3)
    return k.out("control_boards")


def card_side(k):
    """Front side of the gate: chromated covers over the cards."""
    y = 168
    for c, (x0, x1) in enumerate(COLS):
        for r, (z0, z1) in enumerate(ROWS):
            if (c, r) == (0, 0):
                k.slab(x0 + 4, x1 - 4, y + 30, y + 34, z0 + 4, z1 - 4, "frame")
                for i in range(3):
                    k.rod(x0 + 70 + 90 * i, y + 30, z0 + 60, [(17, -26), (17, 0)], "steel", n=12)
                continue
            k.slab(x0 + 3, x1 - 3, y - 10, y, z0 + 3, z1 - 3, "gold", 2)
            k.show("gold_b", x1 - x0 - 14, z1 - z0 - 14, (x0 + x1) / 2, y - 10.5, (z0 + z1) / 2)
            for x in (x0 + 40, x1 - 40):
                k.slab(x - 14, x + 14, y - 15, y - 10, z1 - 12, z1 + 2, "steel")
    return k.out("control_card_covers")


def mst_card(k, x, z, y0, out=0.0):
    """One MST card on edge, its contacts in the board at the rear: metal can modules on both halves, a latch at the front edge."""
    y1 = y0 - 62 - out
    k.slab(x - 0.8, x + 0.8, y1, y1 + 62, z - 34, z + 34, "pcb")
    for i in range(3 if out else 1):
        for j in range(5):
            k.slab(x + 0.8, x + 4.6, y1 + 8 + 17 * i, y1 + 20 + 17 * i, z - 30 + 12.6 * j, z - 20 + 12.6 * j, "can")
    k.slab(x - 2.4, x + 4.8, y1 - 4, y1, z - 34, z + 34, "nylon")


def cards(k):
    """Cards behind the covers: every place of the boards is drawn filled, which is ESTIMATE."""
    y = 168
    for c, (x0, x1) in enumerate(COLS):
        for r, (z0, z1) in enumerate(ROWS):
            if (c, r) == (0, 0):
                continue
            k.slab(x0 + 6, x1 - 6, y + 64, y + 68, z0 + 6, z1 - 6, "tile")
            for q in range(3):
                for i in range(19):
                    if (c, r, q, i) != (1, 1, 1, 11) and (
                        7 * i + 5 * q + 3 * r + c
                    ) % 11:  # that one is drawn by itself
                        mst_card(k, x0 + 18 + (x1 - x0 - 36) * i / 18, z0 + (z1 - z0) * (q + 0.5) / 3, y + 64)
    return k.out("control_cards")


def ce_at(k, px, py, z=0.0):
    """Stand on the CE panel at a point of the square-on photo, right and up as the reader sees it."""
    s, t = 331 / 2230, 234 / 1560
    cx, cz = (COLS[0][0] + COLS[0][1]) / 2, 1304
    return k.on((cx + 165.5 - (px - 30) * s, 280 + z, cz + 117 - (py - 30) * t), (-1, 0, 0), (0, 0, 1))


def ce_panel(k):
    """Customer engineer's panel: 27 lamps, 9 toggle switches, 3 rotary switches with pointers, 3 with sixteen places."""
    cx = (COLS[0][0] + COLS[0][1]) / 2
    k.slab(cx - 165.5, cx + 165.5, 274, 280, 1187, 1421, "black")
    k.show("ce", 331, 234, cx, 280.4, 1304, BACK)
    k.show("letters", 320, 11.6, cx, 281, 1181, BACK)
    n = 12
    red, row = (
        "red",
        [(x, 232) for x in (903, 991, 1070, 1153, 1238, 1322, 1405, 1640, 1727, 1809, 1892, 1973, 2057, 2140)],
    )
    lamps = [(x, y, red) for x, y in row] + [
        (586, 478, "orange"),
        (353, 220, "orange"),
        (520, 222, "green"),
        (993, 610, "yellow"),
    ]
    lamps += [(x, 615, "can") for x in (1124, 1209, 1290, 1375, 1508, 1588, 1674, 1756, 1885, 1970, 2052, 2136)]
    for x, y, c in lamps:
        ce_at(k, x, y)
        if k.fine:
            k.tube([(4.6, 0), (4.6, 2.4), (3.4, 2.4)], "tile", "z", n)
        k.tube([(3.4, 0), (3.2, 4.4), (1.6, 5.6)], c, "z", n)
    for x, y in (
        (186, 217),
        (795, 226),
        (1534, 236),
        (183, 475),
        (172, 1085),
        (300, 1088),
        (565, 1088),
        (168, 1370),
        (300, 1370),
        (434, 1370),
    ):
        ce_at(k, x, y).tube([(7.4, 0), (7.4, 1.4), (4.6, 1.6), (4.6, 7), (3.4, 7)], "steel", "z", n)
        k.wire([(0, 0, 6), (-4, -4, 18)], 1.9, "tile", 6)
    k.round = True
    for x, y, a in ((250, 800, -38), (710, 795, 20), (780, 1222, 20)):
        ce_at(k, x, y).tube([(12.6, 0), (12.6, 9), (11.4, 11)], "tile", "z", 14)
        t = math.radians(a)
        d, e = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        p = [
            (-13 * d[0], -13 * d[1]),
            (-5 * d[0] - 10 * e[0], -5 * d[1] - 10 * e[1]),
            (18 * d[0], 18 * d[1]),
            (-5 * d[0] + 10 * e[0], -5 * d[1] + 10 * e[1]),
        ]
        b = k._add([(x1, y1, z) for z in (9, 15) for x1, y1 in p])
        k.poly([b + 4, b + 5, b + 6, b + 7], "charcoal")
        for i in range(4):
            j = (i + 1) % 4
            k.poly([b + i, b + j, b + 4 + j, b + 4 + i], "tile")
    for x in (1238, 1618, 1998):
        ce_at(k, x, 1225).label("dial", 49, 49, 0, 0, 1.2)
        k.tube([(10.2, 1), (10.2, 20)], "keywhite", "z", 14)
        k.tube([(8.6, 20), (8.6, 20.6)], "black", "z", 14)
    k.round = False
    for x, y in ((355, 67), (1960, 90), (70, 334), (2230, 358), (52, 1250), (2226, 1272), (328, 1526), (1950, 1542)):
        ce_at(k, x, y).tube([(3, 0), (3, 1.6)], "tile", "z", 6)
    k.home()
    return k.out("control_ce_panel")


def dc_supply(k):
    """DC supply: capacitors and regulator boards behind one large cover, hinged at its foot, and the fan below."""
    k.slab(-168, 282, -180, 90, 330, 700, "zinc", 1)
    if k.fine:  # seen when the cover is down: capacitors below, regulator boards above
        for i in range(6):
            x = -128 + 74 * i
            k.rod(x, -215, 344, [(30, 0), (30, 128), (27, 132)], "can", "z", 20)
            k.rod(x, -215, 476, [(27, 0), (27, 3)], "black", "z", 20)
            for s in (-1, 1):
                k.rod(x + 11 * s, -215, 479, [(4.5, 0), (4.5, 9)], "brass", "z", 8)
        k.slab(-130, 244, -224, -206, 489, 493, "copper")
        for i in range(4):
            x = -154 + 108 * i
            k.slab(x, x + 98, -186, -182, 512, 694, "pcb")
            k.slab(x + 6, x + 92, -214, -186, 650, 688, "tile")
            for j in range(3):
                k.rod(x + 20 + 29 * j, -186, 624, [(9, -10), (9, 0)], "steel", n=12)
                k.rod(x + 20 + 29 * j, -200, 556, [(8, -16), (8, 18)], "can", "z", 10)
            for j in range(5):
                k.slab(x + 12 + 16 * j, x + 18 + 16 * j, -191, -186, 586, 606, "brass" if j % 2 else "red")
            k.slab(x + 10, x + 88, -198, -186, 516, 530, "nylon")
    k.slab(-160, 274, -250, -180, 246, 336, "nylon", 1)
    for i in range(3):
        k.slab(-150 + 140 * i, -30 + 140 * i, -256, -250, 254, 328, "can", 1)
    k.slab(-60, 200, -230, 40, 150, 236, "black", 2)
    k.rod(70, -234, 192, [(38, 0), (38, 4)], "tile", n=20)
    for i in range(4):
        k.cord(
            [
                (-120 + 90 * i, -254, 260),
                (-116 + 92 * i, -270, 200),
                (-90 + 84 * i, -262, 170),
                (-44 + 70 * i, -228, 164),
            ],
            5,
            "rubber",
            6,
            3,
        )
    return k.out("control_dc")


def dc_cover(k, stay=True):
    """`stay`: the strip that hangs before the cover in the photo; it is off when the cover is down."""
    k.slab(-168, 282, -254, -250, 338, 708, "gold")
    k.show("gold_a", 446, 366, 57, -254.5, 523)
    for x0, x1 in ((-168, -164), (278, 282)):
        k.slab(x0, x1, -250, -182, 338, 708, "gold")
    k.slab(-164, 278, -250, -182, 704, 708, "gold")
    k.slab(-160, 274, -258, -250, 328, 340, "brass")
    k.show("chart_d", 130, 130, 56, -255, 622)
    if stay:
        k.slab(-32, -14, -268, -264, 112, 440, "zinc")
    return k.out("control_dc_cover")


def ac_box(k):
    """AC box with the main breaker, behind the left post; it reaches through to the rear."""
    k.slab(-346, -216, -286, 40, 100, 612, "gold", 1)
    k.slab(-336, -226, -290, -286, 520, 588, "black")
    for i in range(4):
        k.slab(-328 + 26 * i, -312 + 26 * i, -298, -290, 540, 566, "nylon")
    k.show("chart_a", 84, 150, -281, -286.6, 430)
    k.slab(-300, -254, -286.8, -286, 310, 336, "yellow")
    k.slab(-312, -125, 120, 300, 134, 409, "gold", 1)
    k.slab(-296, -190, 300, 304, 262, 320, "black")
    for i in range(3):
        k.slab(-286 + 32 * i, -266 + 32 * i, 304, 312, 278, 304, "tile")
    k.slab(-262, -206, 300, 300.8, 372, 392, "nylon")
    k.slab(-232, -196, 300, 300.8, 340, 356, "red")
    for i in range(4):
        k.slab(-124, -84, 220, 280, 200 + 50 * i, 232 + 50 * i, "nylon", 1)
    return k.out("control_ac")


def cables(k):
    """Bus and tag cables of the tape units and the channel in front of the gate, connectors, mains cord."""
    n, per = (8, 4) if k.fine else (5, 2)
    for i in range(4):
        k.rope(
            [
                (-332 + 12 * i, -270, 1335),
                (-330 + 12 * i, -276, 1000),
                (-332 + 12 * i, -272, 800),
                (-330 + 12 * i, -210, 690),
            ],
            5.4,
            "cable",
            n,
            per,
        )
    for i in range(6):
        q, h = 9 * i, 11 * i
        k.rope(
            [
                (-262 + q, -60, 690),
                (-276 + q, -110, 880),
                (-190 + q, -150 + q, 1030 - h),
                (-10, -160 + q, 1090 - h),
                (170 - q, -140 + q, 1010 - h),
                (238 - q, -90, 850),
                (244 - q, -60, 690),
            ],
            7.5,
            "cable",
            n,
            per,
        )
    for i in range(4):
        k.rope(
            [
                (120, 96, 1090 - 18 * i),
                (200, 20 + 20 * i, 1108 - 16 * i),
                (272 - 6 * i, -40 + 22 * i, 1010),
                (280 - 6 * i, -40 + 24 * i, 690),
            ],
            10,
            "cable",
            n + 1,
            per,
        )
    k.slab(236, 330, -66, -52, 940, 980, "steel")
    k.slab(-150, -90, 50, 100, 1080, 1170, "tile", 3)
    k.rope([(-120, 70, 1084), (-112, 20, 1020), (-60, -10, 880), (-50, -20, 690)], 12, "cable", n + 1, per)
    for i in range(5):  # channel connectors in the lower corner
        k.slab(306, 344, 220, 286, 250 + 70 * i, 312 + 70 * i, "cream" if i % 2 else "zinc", 2)
    for i in range(4):  # signal connectors of the tape units
        k.slab(-20, 64, 150, 200, 236 + 62 * i, 290 + 62 * i, "phenolic" if i % 2 else "tile", 2)
    pts = []
    for i in range(28):  # two turns and a quarter, then along the floor to the AC box
        t = math.tau * i / 12
        pts.append((74 + (118 - i) * math.cos(t), 186 + 3.2 * i, 240 - (92 - 0.6 * i) * math.sin(t)))
    k.rope([*pts, (0, 274, 158), (-60, 262, 158), (-122, 240, 170)], 14, "cable", n + 2, 2 if k.fine else 1)
    for i in range(5):
        k.cord(
            [(330 - 12 * i, 268, 150), (290 - 10 * i, 280, 128), (230 - 8 * i, 270, 110), (200, 240, 96)],
            4,
            ("green", "brass", "copper", "brass", "copper")[i],
            5,
            3,
        )
    return k.out("control_cables")
