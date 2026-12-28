"""Works of the IBM 711, read from figures 1.0-2 (left side), 1.0-3A (rear), 1.0-3B (right side), 2.0-1 and 3.1-1 of the CE manual.

The scale of each figure is the 24 inches between the casters. "Left" and "right" are the machine's own in the manual's words; here x is to the right
as one stands before the reader, so the manual's left side is +x.
"""

from machines import ibm71x_parts as parts
from machines import reader_ibm711_case as case
from machines.ibm7094_kit import K

FX, FY = 357, 354  # half width and half depth of the frame
SHELF = 440
FUSE = 328  # face of the fuse panel


def frame(arts, mat):
    """Welded angle iron: four posts, rails at the top, in the middle and at the foot, and the shelf of the drive."""
    k = K(arts, mat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = sorted((sx * FX, sx * (FX - 26)))
            c, d = sorted((sy * FY, sy * (FY - 5)))
            k.slab(a, b, c, d, 88, 768, "frame")
            a, b = sorted((sx * FX, sx * (FX - 5)))
            c, d = sorted((sy * FY, sy * (FY - 26)))
            k.slab(a, b, c, d, 88, 768, "frame")
        for z, h in ((380, 26), (744, 24)):
            a, b = sorted((sx * FX, sx * (FX - 5)))
            k.slab(a, b, -FY + 26, FY - 26, z, z + h, "frame")
    for z, h in ((380, 26), (744, 24)):
        k.slab(-FX + 26, FX - 26, FY - 5, FY, z, z + h, "frame")
    for a, b in ((-FX + 26, 18), (266, FX - 26)):
        k.slab(a, b, -FY, -FY + 5, 380, 406, "frame")
    k.slab(262, 286, -206, -180, 406, 768, "frame")
    k.slab(-FX + 6, FX - 6, -170, FY - 6, SHELF - 6, SHELF, "zinc")
    for x in (-250, 250):
        k.slab(x - 20, x + 20, -168, FY - 8, 406, SHELF - 6, "frame")
    return [k.out("frame")]


def feed(arts, mat):
    """Card feed unit: black side plates, feed rolls, brush holders, and on its left side the gears."""
    k = K(arts, mat)
    plate = [
        (-172, SHELF + 6),
        (96, SHELF + 6),
        (128, 520),
        (128, 620),
        (76, 742),
        (-120, 742),
        (-150, 700),
        (-160, 560),
    ]
    for a, b in ((-300, -292), (-78, -70)):
        k.ex(plate, a, b, "crackle")
    # rolls on the way of the card: from the hopper to the rear, down, and forward to the drum
    for y, z, r, c in (
        (-96, 716, 9, "rubber"),
        (-94, 690, 9, "steel"),
        (-52, 690, 22, "steel"),
        (-28, 660, 9, "rubber"),
        (-24, 610, 22, "steel"),
        (4, 580, 9, "rubber"),
        (-20, 545, 9, "steel"),
        (-60, 512, 9, "rubber"),
        (-86, 500, 9, "steel"),
    ):
        k.at(0, y, z).tube([(r, -291), (r, -79)], c, "x", 16)
    k.at()
    for y, z, t in ((-30, 716, 20), (18, 622, 60)):  # control brushes and read brushes, 80 in a row
        k.at(-183, y, z, rx=t)
        k.slab(-100, 100, -6, 6, 4, 26, "bakelite", 1)
        for i in range(20):
            k.slab(-96 + 10 * i, -91 + 10 * i, -1, 1, -5, 4, "copper", floor=False)
    k.at()
    # gears on the left side of the unit
    parts.wheel(k, -69, -34, 592, 72, 9, "alu", 5)
    for y, z, r in (
        (-96, 706, 17),
        (-62, 722, 15),
        (-28, 700, 19),
        (22, 672, 17),
        (56, 640, 19),
        (62, 590, 15),
        (40, 540, 19),
        (6, 505, 17),
        (-70, 498, 21),
        (-112, 520, 24),
    ):
        parts.wheel(k, -69, y, z, r, 7, "gear", 0, 24)
    # contact strips and the cover plate on its right side
    k.on((-300.5, 0, 0), (0, -1, 0))
    for x, z, w, h, t in ((108, 640, 14, 74, 0), (132, 520, 14, 90, 0), (-112, 560, 12, 64, 0), (30, 476, 60, 13, 0)):
        k.slab(x - w / 2, x + w / 2, z - h / 2, z + h / 2, 0, 12, "white", 0.8)
        n = round(max(w, h) / 13)
        for i in range(n):
            u = (i + 0.5) / n - 0.5
            k.slab(
                x + (u * w if w > h else 0) - 2.5,
                x + (u * w if w > h else 0) + 2.5,
                z + (u * h if h > w else 0) - 2.5,
                z + (u * h if h > w else 0) + 2.5,
                12,
                14,
                "zinc",
                floor=False,
            )
    k.m = case_turn(k.m, -20, 596, 26)
    k.slab(-46, 46, -95, 95, 14, 20, "zinc", 1.0)
    k.at()
    parts.loom(
        k,
        [(-311, -96, 700), (-314, -40, 732), (-314, 60, 724), (-314, 112, 640), (-313, 106, 520), (-311, 70, 450)],
        7,
        7,
    )
    return [k.out("feed")]


def case_turn(m, x, y, deg):
    from math import radians

    from mathutils import Matrix

    return m @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(radians(deg), 4, "Z")


def motor(arts, mat):
    """Upright drive motor with its pulley."""
    k = K(arts, mat)
    k.at(74, -88, 0).tube(
        [
            (38, 532),
            (45, 540),
            (45, 602),
            (46.5, 603),
            (46.5, 612),
            (45, 613),
            (45, 672),
            (38, 682),
            (18, 686),
            (18, 700),
        ],
        "motor",
        "z",
        28,
    )
    k.tube([(9, 508), (9, 532)], "steel", "z", 12)
    k.at()
    k.slab(38, 110, -124, -52, SHELF, 508, "crackle")
    k.at(74, -88, 700).tube([(12, 0), (12, 26), (7, 30)], "black", "z", 14)
    k.at()
    parts.loom(k, [(100, -60, 560), (150, 0, 640), (170, 90, 700), (200, 180, 720)], 13, 9)
    return [k.out("motor")]


def drive(arts, mat):
    """Gear reduction, the continuously running shaft with the clutch disk, and the belt pulley."""
    k = K(arts, mat)
    k.slab(60, 176, 0, 112, SHELF, 456, "zinc")
    k.slab(66, 170, 6, 106, 456, 560, "alu", 4)
    k.slab(60, 176, 2, 110, 560, 570, "zinc", 1.5)
    for x, y in ((66, 8), (170, 8), (66, 104), (170, 104)):
        k.at(x, y, 570).tube([(5, 0), (5, 4)], "steel", "z", 8)
    k.at(0, 56, 612).tube([(9, -30), (9, 300)], "steel", "x", 14)
    k.at()
    parts.wheel(k, 20, 56, 612, 38, 12, "gear", 0, 28)
    parts.wheel(k, 20, 14, 570, 24, 12, "gear", 0, 22)
    parts.wheel(k, 20, 56, 530, 40, 12, "gear", 4, 28)
    k.at(-26, 56, 612).tube([(27, 0), (27, 10)], "steel", "x", 24)  # clutch disk with four teeth
    for i in range(4):
        k.at(-26, 56, 612, rx=90 * i)
        k.slab(-1, 11, -4, 4, 24, 28, "void", floor=False)
    k.at(186, 56, 508).tube([(66, 0), (70, 2), (66, 7), (70, 12), (66, 14)], "alu", "x", 40)
    k.tube([(16, -10), (16, 22)], "steel", "x", 14)
    k.at()
    for y, z, w in ((40, 640, 26), (74, 640, 26)):
        k.slab(188, 212, y - 5, y + 5, 570, z, "zinc")
    k.slab(-14, 42, 136, 318, 518, 745, "zinc", 3)  # cover of the gear train to the cams
    return [k.out("drive")]


def timer(arts, mat):
    """Dynamic timer: a disk with degrees round it, on the running shaft, in a drum, over its box."""
    k = K(arts, mat)
    k.at(244, 234, 634).tube([(82, 0), (84, 2), (84, 44), (80, 46)], "zinc", "x", 40)
    k.tube([(76, 46.2), (76, 47)], "black", "x", 40)
    k.tube([(62, 47.1), (62, 48)], "grey", "x", 36)
    k.tube([(28, 48.1), (28, 49)], "white", "x", 28)
    k.tube([(5, 49), (5, 54)], "steel", "x", 10)
    for i in range(36):
        k.at(244, 234, 634, rx=10 * i)
        k.slab(47, 47.8, -0.7, 0.7, 65, 74, "white", floor=False)
    k.at()
    k.slab(210, 292, 162, 307, SHELF, 551, "zinc", 1.5)
    k.at(292, 210, 516).tube([(8, 0), (8, 8), (5, 9)], "black", "x", 14)
    k.at()
    k.slab(150, 244, 226, 242, 626, 642, "steel")
    return [k.out("timer")]


def cam_unit(arts, mat):
    """Card feed circuit breakers: 34 cams on three shafts, their contacts and terminal strips."""
    k = K(arts, mat)
    for x in (-326, -48):
        k.ex([(136, SHELF), (330, SHELF), (334, 560), (300, 744), (176, 744), (136, 560)], x, x + 6, "alu")
    parts.cams(k, -312, -190, 262, 680, 9, 24, 1)
    parts.cams(k, -160, -56, 262, 680, 7, 24, 2)
    parts.cams(k, -312, -60, 236, 596, 18, 27, 3)
    parts.cams(k, -312, -60, 192, 530, 10, 25, 4)
    k.on((0, 336, 0), (-1, 0, 0))
    k.slab(50, 322, 552, 614, -5, 0, "white")
    for a, b, n in ((56, 176, 0), (196, 316, 0), (56, 176, 1), (196, 316, 1)):
        z = 556 - 88 * n
        k.quad([(a, z, 6), (b, z, 6), (b, z + 54, 6), (a, z + 54, 6)], "contacts")
        k.slab(a, b, z, z + 54, 0, 5.8, "bakelite")
    k.slab(50, 322, 464, 526, -5, 0, "white")
    k.at()
    parts.loom(
        k,
        [(-300, 344, 462), (-200, 350, 452), (-100, 350, 456), (-40, 344, 520), (-46, 336, 640), (-60, 320, 736)],
        9,
        8,
    )
    # digit emitter on the right end
    k.at(-326, 210, 500).tube([(37, -5), (40, -3), (40, 0)], "bakelite", "x", 28)
    k.tube([(14, -7), (14, -5)], "copper", "x", 16)
    k.at()
    return [k.out("cam_unit")]


def gate_side(arts, mat):
    """Relay gate behind the right side cover: 19 wire contact relays, and five more below."""
    k = K(arts, mat)
    x = -FX + 30
    for z in (100, 344):
        k.slab(x, x + 24, -318, 214, z, z + 10, "zinc")
    for y in (-318, 204):
        k.slab(x, x + 24, y, y + 10, 100, 354, "zinc")
    k.slab(x + 20, x + 24, -308, 204, 110, 344, "crackle")
    k.on((x + 14, 0, 0), (0, -1, 0))
    k.m = k.m @ flip()
    parts.relays(k, -200, 304, 226, 262, 19, 0, 30)
    parts.relays(k, -200, -70, 124, 160, 5, 3, 30)
    k.on((x + 2, 0, 0), (0, -1, 0))
    k.m = k.m @ flip()
    parts.wires(k, -196, 300, -8, 268, 312, 38, 7, "wire", 14)
    parts.wires(k, -196, -74, -8, 164, 196, 10, 8, "wire", 12)
    k.at()
    parts.loom(
        k, [(x + 6, 130, 190), (x + 2, 40, 170), (x + 2, -80, 150), (x + 4, -200, 130), (x + 8, -290, 126)], 12, 8
    )
    return [k.out("gate_side")]


def flip():
    """From a face frame (x right, y up, z out) to the frame of `relays` (x right, -y out, z up)."""
    from mathutils import Matrix

    return Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


def gate_rear(arts, mat):
    """Relay gate at the rear: three rows of relays and a panel with resistors."""
    k = K(arts, mat)
    y = FY - 34
    k.on((0, y, 0), (-1, 0, 0))
    for z in (100, 352):
        k.slab(-212, 300, z, z + 10, -20, 6, "zinc")
    for x in (-212, 292):
        k.slab(x, x + 8, 110, 352, -20, 6, "zinc")
    k.slab(-204, 292, 110, 352, -20, -16, "crackle")
    k.m = k.m @ flip()
    parts.relays(k, -201, 288, 288, 340, 28, 1, 30)
    parts.relays(k, -122, 288, 232, 276, 13, 4, 30)
    parts.relays(k, -56, 288, 178, 224, 7, 2, 30)
    k.on((0, y, 0), (-1, 0, 0))
    k.slab(-198, -72, 118, 214, -14, -8, "zinc")
    for i in range(5):
        k.at(188 - 22 * i, y + 4, 0).tube([(8, 128), (8, 182)], "white", "z", 14)
    k.at(150, y + 6, 202).tube([(6, -44), (6, 44)], "bakelite", "x", 12)
    k.at()
    parts.loom(k, [(120, y + 14, 130), (20, y + 18, 156), (-120, y + 18, 150), (-270, y + 14, 140)], 10, 8)
    return [k.out("gate_rear")]


def fuse_panel(arts, mat):
    """Fuse panel behind the left side cover: signal fuses, cartridge fuses, terminal blocks and the outlet."""
    k = K(arts, mat)
    k.on((FUSE, 0, 0), (0, 1, 0))
    k.slab(-324, 74, 98, 374, -5, 0, "zinc")
    k.slab(-324, 74, 368, 374, 0, 16, "zinc")
    k.slab(-324, -318, 98, 368, 0, 16, "zinc")
    k.slab(68, 74, 98, 368, 0, 16, "zinc")
    k.slab(-180, -66, 262, 322, 0, 10, "bakelite")  # seven signal fuses
    for i in range(7):
        x = -171 + 16 * i
        k.slab(x - 3, x + 3, 276, 312, 10, 17, "black", 1)
        k.slab(x - 5, x + 5, 306, 318, 10, 14, "brass", floor=False)
        k.slab(x - 5, x + 5, 266, 278, 10, 14, "brass", floor=False)
    for i in range(3):  # cartridge fuses
        x = -206 + 38 * i
        k.slab(x - 15, x + 15, 112, 208, 0, 9, "bakelite")
        k.at(FUSE + 18, x, 0).tube([(7, 128), (7, 192)], "white", "z", 14)
        k.at(FUSE + 18, x, 0).tube([(8, 122), (8, 138)], "brass", "z", 14)
        k.at(FUSE + 18, x, 0).tube([(8, 182), (8, 198)], "brass", "z", 14)
        k.on((FUSE, 0, 0), (0, 1, 0))
    for x0, x1, z in ((-314, -190, 296), (-90, 46, 206)):
        k.quad([(x0, z, 10), (x1, z, 10), (x1, z + 26, 10), (x0, z + 26, 10)], "contacts")
        k.slab(x0, x1, z, z + 26, 0, 9.8, "bakelite")
    k.slab(-316, -262, 232, 262, 0, 12, "white", 1)
    k.slab(-300, -268, 112, 208, 0, 14, "black", 2)  # convenience outlet
    for z in (136, 178):
        for d in (-5, 5):
            k.slab(-284 + d - 1, -284 + d + 1, z, z + 9, 14, 14.4, "void", floor=False)
    k.at()
    x = FUSE + 12
    for i in range(10):  # wires that hang from the terminals and turn up into the hole of the panel
        a, d = -80 + 12.4 * i, 5 + 3 * i
        parts.loom(
            k,
            [
                (x, a, 208),
                (x + 8 + i % 3 * 4, a + 6, 176 - d),
                (x + 9, 30 + 2 * i, 146 - i),
                (x + 8, 58, 170 + 2 * i),
                (x + 3, 60, 226 + 4 * i),
                (x - 8, 44, 262 + 4 * i),
            ],
            2.2,
            5,
            "wire_w" if i % 3 else "loom",
            3,
        )
    for i in range(7):
        parts.loom(
            k, [(x + 4, -171 + 16 * i, 318), (x + 8, -168 + 14 * i, 338), (x + 6, -100, 348)], 1.8, 4, "wire_w", 3
        )
    parts.loom(k, [(x, -318, 350), (x + 2, -240, 346), (x + 4, -150, 352), (x + 2, -40, 346), (x - 6, 30, 340)], 8, 8)
    parts.loom(
        k, [(x + 2, -250, 292), (x + 6, -262, 240), (x + 4, -226, 222), (x + 8, -170, 226), (x + 4, -96, 236)], 5, 7
    )
    return [k.out("fuse_panel")]


def harness(arts, mat):
    """Looms that join the shelf with the gates below it."""
    k = K(arts, mat)
    parts.loom(k, [(300, 60, 360), (292, 110, 300), (250, 150, 220), (230, 240, 170), (236, 270, 170)], 16, 9)
    parts.loom(k, [(280, 100, 370), (200, 180, 330), (60, 200, 300), (-140, 220, 320), (-280, 250, 330)], 14, 9)
    parts.loom(k, [(-290, 250, 360), (-300, 236, 300), (-296, 240, 200), (-280, 250, 120)], 18, 9)
    parts.loom(k, [(-200, 330, 420), (0, 334, 424), (200, 330, 418)], 11, 8)
    return [k.out("harness")]


def connector_pins(arts, mat):
    k = K(arts, mat)
    k.on((0, case.D - 58, 0), (-1, 0, 0))
    k.m = k.m @ flip()
    parts.connector(k, -294, -4, 97, 366, 74)
    return [k.out("connector")]
