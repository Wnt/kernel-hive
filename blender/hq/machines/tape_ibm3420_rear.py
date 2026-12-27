"""Behind the deck of an IBM 3420: reel motors, capstan motor, air hoses, transfer valve, logic gate and the shelf of the cooling blower.

Places are read from two rear photos of a Model 5; the drawings of the maintenance manual, volume 2, show the same parts for all models.
From behind, x+ is at the viewer's left.
"""

from machines.tape_ibm3420_deck import AXIS, CAPSTAN, DECK, HUB
from machines.tape_ibm3420_kit import BACK, LEFT

Y = DECK + 20  # rear face of the casting
GATE = (342, 336, 1140)  # hinge of the logic gate
SHELF = 640


def reel_motor(k, right):
    """Reel motor. The file reel's has the air housing of the reel latch at its end, the machine reel's a bare end bell with a plate."""
    x = HUB if right else -HUB
    k.at(x, Y, AXIS)
    k.tube([(80, 0), (80, 14), (68, 16)], "cast", "y", 20)
    k.tube([(66, 16), (66, 120)], "motor", "y", 24)
    if right:
        k.tube([(72, 120), (74, 124), (74, 140), (68, 144), (30, 150)], "black", "y", 28)
        k.tube([(17, 150), (17, 188), (11, 190), (9, 176)], "motor", "y", 14)
    else:
        k.tube([(68, 120), (68, 158), (62, 166)], "alu", "y", 28)
        k.tube([(9, 166), (9, 169)], "steel", "y", 10)
    if k.fine:  # the shaft goes through the casting into the hub of the reel
        k.tube([(0.1, -7), (13, -7), (15, -5), (15, 0)], "steel", "y", 20)
        k.tube([(15, -2), (40, -2), (42, 0)], "cast", "y", 24)
    for i in range(4):
        k.at(x + (56 if i % 2 else -56), Y + 14, AXIS + (56 if i > 1 else -56))
        k.tube([(6, 0), (6, 8)], "steel", "y", 6)
    k.home()
    if not right:
        k.show("chart_b", 62, 30, x, Y + 166.6, AXIS + 28, BACK)
        for s in (-1, 1):
            k.slab(*sorted((x + s * 60, x + s * 76)), Y + 128, Y + 150, AXIS - 12, AXIS + 12, "black")
    k.rod(x, Y + 100, AXIS - 74, [(30, -14), (30, 10)], "steel", "z", 14)
    return k.out("reel_motor_file" if right else "reel_motor_machine")


def capstan_motor(k):
    x, z = CAPSTAN[0], CAPSTAN[1] + 26
    k.at(x, Y, z)
    k.tube([(58, 0), (58, 12), (48, 16), (48, 96), (44, 104), (40, 104)], "cast", "y", 24)
    k.tube([(34, 104), (34, 106)], "steel", "y", 16)
    if k.fine:
        k.tube([(0.1, -7), (8, -7), (9, -6), (9, 0)], "steel", "y", 16)
        k.tube([(9, -2), (30, -2), (32, 0)], "alu", "y", 20)
    k.home()
    k.bar(x - 20, z, x - 118, z - 50, 26, Y + 2, Y + 18, "cast")
    for dx, dz in ((0, 40), (-34, -18), (34, -18)):
        k.rod(x + dx, Y + 104, z + dz, [(4, 0), (4, 3)], "red", n=8)
    # its cord, short: over the housing to a plug on the arm, so that the motor can go forward with it
    pts = [
        (x + 8, Y + 106, z),
        (x + 2, Y + 124, z + 26),
        (x - 14, Y + 112, z + 62),
        (x - 34, Y + 70, z + 58),
        (x - 58, Y + 24, z + 6),
    ]
    k.rope(pts, 6, "rubber", 6, 3 if k.fine else 2)
    k.slab(x - 70, x - 48, Y + 18, Y + 32, z - 14, z + 8, "tile")
    return k.out("capstan_motor")


def small_works(k):
    """Cartridge motor, light source with its fibre bundles, switches and amber air tubes on the casting."""
    k.rod(43, Y, 1258, [(34, 0), (34, 58), (30, 60)], "zinc", n=20)
    k.slab(8, 78, Y, Y + 8, 1222, 1294, "steel")
    k.slab(24, 78, Y, Y + 60, 1396, 1444, "black", 2)
    k.rod(51, Y + 60, 1420, [(17, 0), (17, 8)], "steel", n=12)
    for i, (x, z) in enumerate(((100, 1190), (60, 1160), (10, 1186), (-20, 1230), (120, 1240), (-110, 1230))):
        k.cord(
            [(51, Y + 66, 1416), (51 + (x - 51) * 0.4, Y + 90, 1360), (x, Y + 60, 1280 - 8 * i), (x, Y + 22, z)],
            2.4,
            "rubber",
            5,
            3,
        )
    k.slab(-34, 0, Y + 40, Y + 104, 1204, 1376, "black", 1)
    k.show("chart_b", 60, 26, -17, Y + 104.6, 1246, {"right": (0, 0, 1), "up": (1, 0, 0)})
    for x, z, w in ((96, 1132, 30), (40, 1090, 36), (-120, 1216, 26), (110, 1060, 40), (0, 1050, 28)):
        k.slab(x - w / 2, x + w / 2, Y, Y + 26, z - 12, z + 12, "cream" if w > 34 else "zinc")
        k.rod(x, Y + 26, z, [(5, 0), (5, 10)], "steel", n=6)
    tubes = (
        ((150, 1090), (240, 1130), (236, 1050), (120, 1036)), ((96, 1132), (40, 1170), (-10, 1120), (-20, 1036)),
        ((-130, 1216), (-160, 1120), (-120, 1070), (-60, 1036)), ((40, 1090), (120, 1080), (136, 1072), (150, 1036)), ((226, 1240), (250, 1180), (246, 1110), (200, 1060)),
    )  # fmt: skip
    for i, q in enumerate(tubes):
        k.cord([(x, Y + 26 + 12 * (j % 3) + 5 * i, z) for j, (x, z) in enumerate(q)], 5, "amber", 6, 5)
    return k.out("small_works")


def valve(k):
    """Transfer valve: it leads the vacuum either to the threading channels or to the columns."""
    k.rod(20, Y + 62, 985, [(26, -58), (30, -56), (30, 60), (26, 62)], "cream", "x", 18)
    k.slab(82, 176, Y + 34, Y + 88, 962, 1008, "cream", 3)
    k.show("chart_b", 60, 24, 130, Y + 88.5, 986, BACK)
    for x in (-10, 44):
        k.rod(x, Y + 62, 985, [(31.5, -2), (31.5, 2)], "steel", "x", 18)
    k.slab(-90, -46, Y + 40, Y + 84, 960, 1000, "black")
    k.slab(-86, -50, Y + 84, Y + 84.6, 972, 992, "yellow")
    k.slab(-30, 60, Y, Y + 34, 968, 1002, "cast")
    return k.out("valve")


def hoses(k):
    """Cooling and vacuum hoses."""
    z = SHELF
    k.pipe(
        [
            (HUB, Y + 100, 1224),
            (HUB + 6, Y + 104, 1120),
            (HUB + 40, Y + 106, 980),
            (HUB + 20, Y + 112, 840),
            (HUB - 40, Y + 120, z + 6),
        ],
        30,
    )
    k.pipe(
        [
            (-HUB, Y + 100, 1224),
            (-HUB, Y + 110, 1100),
            (-HUB - 24, Y + 116, 940),
            (-HUB + 10, Y + 118, 800),
            (-HUB + 36, Y + 120, z + 6),
        ],
        30,
    )
    k.pipe(
        [(-17, Y + 84, 1200), (-4, Y + 124, 1080), (60, Y + 150, 940), (110, Y + 170, 800), (150, Y + 180, z + 6)],
        17,
        "hoseblue",
    )
    k.pipe(
        [(-75, Y + 96, 1085), (-74, Y + 104, 1040), (-60, Y + 108, 960), (-10, Y + 116, 926), (24, Y + 96, 956)],
        17,
        "hosebronze",
    )
    k.pipe(
        [
            (60, Y + 62, 950),
            (54, Y + 84, 860),
            (0, Y + 112, 780),
            (-80, Y + 112, 790),
            (-150, Y + 80, 940),
            (-212, Y + 50, 1130),
            (-222, Y + 30, 1220),
        ],
        17,
    )
    k.pipe([(0, Y + 62, 950), (0, Y + 58, 800), (0, Y + 58, z + 4)], 19, "hosebronze")
    return k.out("hoses")


def canister(k):
    """Air filter of the pressure pump, on the shelf, and its pressure regulator."""
    x, y = 232, 28
    k.rod(x, y, SHELF, [(56, 0), (56, 52), (48, 60)], "black", "z", 20)
    k.rod(x, y, SHELF + 60, [(40, 0), (42, 4), (42, 56), (40, 60)], "phenolic", "z", 20)
    k.rod(x, y, SHELF + 120, [(43, 0), (43, 30), (24, 44), (8, 50)], "black", "z", 20)
    return k.out("canister")


def gate(k):
    """Hinged black gate with the unit's logic. Its wrapped side looks to the rear, the air comes up through its foot."""
    x0, x1, y0, y1, z0, z1 = 62, 316, 206, 330, 880, 1432
    k.slab(x0, x1, y0, y1, z0, z1, "frame", 2)
    k.slab(x0 + 22, x1 - 22, y1, y1 + 5, z0 + 60, z1 - 40, "pcb")
    k.show("gate3420", x1 - x0 - 60, 430, (x0 + x1) / 2, y1 + 5.4, 1160, BACK)
    for z in (980, 1060, 1150, 1240, 1330):
        for x in (x0 + 34, x1 - 34):
            k.slab(x - 12, x + 12, y1 + 6, y1 + 13, z, z + 9, "tile")
    for x, s in ((x0 + 26, 1), (x1 - 26, -1)):
        k.cord(
            [(x, y1 + 12, 965), (x + 6 * s, y1 + 16, 1080), (x - 2 * s, y1 + 14, 1200), (x + 5 * s, y1 + 14, 1340)],
            4,
            "yellow",
            5,
        )
    k.show("chart_a", 85, 230, x0 - 0.6, 268, 1240, LEFT)
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    b = [(146, 225, 806), (232, 225, 806), (232, 311, 806), (146, 311, 806)]
    n, m = k._add(a), k._add(b)
    for i in range(4):
        j = (i + 1) % 4
        k.poly([m + i, m + j, n + j, n + i], "frame")
    k.slab(x0 + 30, x1 - 30, y0 - 3, y0, z0 + 30, z1 - 30, "gold", 1)
    for z in (960, 1360):
        k.slab(316, 338, y1 - 14, y1 - 4, z, z + 34, "steel")
    return k.out("gate")


def gate_hose(k):
    k.pipe([(189, 268, 797), (190, 272, 755), (196, 250, 700), (201, 218, 646)], 40, "hosegrey", False)
    return k.out("gate_hose")


def harness(k):
    """Looms and flat cables along the right post."""
    x = 330
    k.loom(
        [(x, 288, 1430), (x + 2, 290, 1100), (x + 2, 288, 700), (x - 2, 342, 480), (x - 4, 342, 180)],
        ("orange", "yellow", "wblue", "orange", "nylon", "yellow"),
        2.2,
        5,
        (1, 0, 0),
        4,
        (1, 2, 3),
    )
    k.loom(
        [(x - 20, 180, 1452), (120, 150, 1456), (-60, 130, 1452), (-120, 60, 1440)],
        ("yellow", "tile", "yellow", "yellow"),
        2.2,
        4.4,
        (0, 1, 0),
        4,
    )
    k.loom(
        [(-330, 270, 1190), (-334, 230, 1210), (-338, 120, 1196), (-338, 60, 1190)],
        ("yellow",) * 5,
        1.8,
        3.4,
        (0, 0, 1),
        3,
    )
    k.loom(
        [(-344, 258, 712), (-318, 290, 700), (-326, 312, 668), (-330, 330, 652)],
        ("orange", "tile", "yellow", "red", "wblue"),
        2,
        4.4,
        (0, 1, 0),
        3,
    )
    return k.out("harness")


def shelf(k):
    """Box across the unit: the cooling blower and the resistors of the reel motors, with the air distribution."""
    for a, b in ((-336, 0), (0, 336)):
        k.slab(a, b, -190, 334, 500, SHELF, "black")
    k.slab(-336, 336, 334, 341, 476, 506, "frame")
    k.slab(-190, 96, 336, 342, 440, 480, "zinc")
    k.slab(-150, -128, 334, 339, 590, 616, "black")
    for x in (-154, 134, 150, 201):
        k.rod(
            x,
            60 if x != 201 else 218,
            SHELF,
            [(44 if x == 201 else 32, 0), (44 if x == 201 else 32, 5)],
            "black",
            "z",
            16,
        )
    return k.out("shelf")
