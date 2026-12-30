"""Where everything sits on the logic board of the Power Macintosh 9500: plain data, no geometry.

The board is Apple 820-0563. The table is in millimetres (u, v) of one straight picture of the real board, squared up: u runs from the rear
edge with the connectors to the front, v from the upper edge (as it stands in the case) down. The board stands on the right of the case with
its parts facing left, so the picture is what one sees from the left. Sources, grades and estimates: sources.md, "Inside".
"""

W, H = 324.0, 350.0
X, YR, ZT = (
    80.0,
    377.0,
    375.8,
)  # parts' side of the board; y of its rear edge, z of its upper edge in the computer's own frame


def at(u, v):
    """(u, v) -> y, z in the computer's own frame."""
    return YR - u, ZT - v


OUTLINE = [(0, 0), (324, 0), (324, 350), (249, 350), (247.5, 346.5), (233.5, 346.5), (232, 350), (78, 350), (76.5, 346.5), (66.5, 346.5), (65, 350), (0, 350)]  # fmt: skip
HOLES = [(162.5, 104, 2.6), (166, 181, 1.8), (216, 181, 1.8), (316.5, 188.5, 1.8), (6, 340, 1.8), (318, 6, 1.6)]
SLOT = (208.5, 186, 15, 2.5)  # middle, length, width

# chips: name, u0, v0, u1, v1, height, pins on the u sides, pins on the v sides, print, turn of the print (degrees, against the clock)
CHIPS = [
    ("q1", 71, 50, 99, 77, 3.6, 52, 52, "@apple|-|-|-|-", 0),
    ("q2", 71, 147, 99, 175, 3.6, 52, 52, "@apple|-|-|-|-", 0),
    ("q3", 132, 143, 160, 171, 3.6, 52, 52, "@apple|-|-|-|-", 0),
    ("q4", 160, 243, 188, 270, 3.6, 52, 52, "@apple|-|-|-", 90),
    ("q5", 159, 292, 187, 319, 3.6, 52, 52, "@apple|-|-|-", 0),
    ("q6", 251, 241, 276, 268, 3.6, 52, 52, "@ti|343S1141|-|(M) \u00a9 1994 APPLE", 90),
    ("q7", 250, 288, 275, 315, 3.6, 52, 52, "@ti|343S1141|-|(M) \u00a9 1994 APPLE", 90),
    ("vlsi", 48, 31, 60, 51, 2.9, 30, 20, "VLSI|-|-", 90),
    ("so1", 68, 32, 77, 40, 2.4, 0, 8, "", 0),
    ("net", 37, 83, 53, 102, 3.4, 11, 11, "-|-|-", 90),
    ("t1", 46, 57, 58, 65, 5.6, 0, 8, "", 0),
    ("t2", 46, 71, 58, 79, 5.6, 0, 8, "", 0),
    ("so2", 18, 60, 26, 75, 2.4, 10, 0, "-", 90),
    ("so3", 14, 161, 32, 170, 2.4, 0, 12, "-", 0),
    ("sound", 34, 190, 51, 207, 4.2, 11, 11, "@crystal|CS4217-KL|-", -90),
    ("p1", 127.5, 248.5, 138.5, 259.5, 3.6, 7, 7, "-|-", 0),
    ("p2", 127.5, 296.5, 138.5, 307.5, 3.6, 7, 7, "-|-", 0),
    *((f"b{i}", u, 217, u + 7.4, 224, 1.8, 0, 7, "", 0) for i, u in enumerate((133, 143.4, 153.6))),
    ("tag1", 202, 208, 222, 217, 2.6, 0, 16, "-|-", 0),
    ("tag2", 202, 222, 222, 230, 2.6, 0, 14, "-|-", 0),
    *((f"sr{i}", 208, v, 227, v + 19, 3.4, 13, 13, "-|-|-", 0) for i, v in enumerate((235, 258, 281.6, 304.6))),
    *((f"rom{i}", u, 191, u + 13.6, 219, 3.0, 0, 0, "-|-|-", 90) for i, u in enumerate((227, 248.8, 269.2, 290.2))),
]  # fmt: skip

LATCH = 171.0
DIMMS = [35, 45.5, 56, 66.7, 77.3, 88, 98.5, 109, 139, 149.5, 160, 170]  # v of the sockets, B6 to B1, A6 to A1
DIMM = (178.0, 314.0)
KEYS = (203.0, 246.0)
ROM = (162.0, 284.0, 125.0)  # u0, u1, v: the light socket, empty: the ROM is soldered
ROMKEYS = (203.0, 237.0)
CPU = (91.0, 199.5, 201.0)
CPUKEY = 138.5
PCI = (32.0, 119.0)
PCIS = [221 + 20.32 * i for i in range(6)]
PCIKEY = 99.8

# connectors along the upper edge: their leads go off upwards
SCSI, SCSI2 = (15.5, 1, 86, 11), (16, 15, 85, 21)
POWER22, SPEAKER, AUDIO = (98, 0, 146, 13), (151, 3, 157, 14), (161, 2, 170, 15)
FLOPPY, POWER10 = (172.5, 1, 206, 11), (210, 2, 231, 12)
BATTERY = (259, 7, 293, 24)
COILS = [(248.5, 8), (248.5, 20)]
FAN, LEDS, SWITCH = (170, 333.5), (297, 300, 320, 314), (297.5, 330)
CUDA = (41, 177.5)

CANS = [(105.5, 30), (117.5, 30), (128, 30), (149.5, 30), (173.5, 25.6), (195, 25.6), (303, 27), (163, 47), (162, 89), (168, 98), (158, 127), (250, 178), (303, 178), (303, 263), (31, 75), (39, 75), (64, 77),
        (46, 109), (37, 44), (37, 52), (46, 132), (16, 154), (113, 153), (56.5, 190), (56.5, 200), (56.5, 209), (31.5, 212.5), (40.5, 212.5), (49.5, 212), (77, 190), (86, 190), (68, 190), (38, 338), (61.5, 338),
        (110, 338), (136, 325)]  # fmt: skip
# small parts: colour, middle u, v, size along u, v, height
SMALL = [
    ("mica", 139, 31, 7, 9, 5), ("mica", 33, 58, 6, 5, 4), ("mica", 34, 66, 6, 5, 4), ("mica", 22, 80, 8, 7, 5), ("cream", 43, 118, 9, 9, 7), ("cream", 21, 182, 11, 11, 8), ("crystal", 32, 180, 5, 9, 3.4),
    ("crystal", 50, 178, 3, 9, 3), ("tantblack", 73, 131, 9, 11, 5), ("tantblack", 84, 131, 9, 11, 5), ("capblack", 236, 340, 12, 4, 2),
    *(("cream", 20 + 9 * i, 339, 6, 4, 3) for i in range(2)), *(("cream", 118 + 7 * i, 42, 4.6, 3, 2) for i in range(6)), *(("cream", 118 + 7 * i, 48, 4.6, 3, 2) for i in range(6)),
    ("tant", 142, 184, 5, 3, 2.2), ("tant", 188, 186, 5, 3, 2.2), ("tantblack", 194, 282, 4, 6, 2.6), ("tantblack", 240, 282, 4, 6, 2.6), ("tantblack", 282, 278, 4, 6, 2.6),
]  # fmt: skip
EMPTY = [(124, 272, 136, 282, 9, 0), (170, 271, 180, 279, 7, 0), (170, 321, 180, 329, 7, 0)]
# print: text, u, v, height of the letters, turn
SILK = [("820-0563-02  APPLE COMPUTER, INC. \u00a9 1994", 313.6, 225, 2.0, 90)]
SILK += [(s, 318.4, v, 1.8, 0) for s, v in zip(("B6", "B5", "B4", "B3", "B2", "B1", "A6", "A5", "A4", "A3", "A2", "A1"), DIMMS, strict=True)]  # fmt: skip
# where the photo is full of small chips: u0, v0, u1, v1, how many
DENSE = [(4, 52, 34, 160, 90), (30, 20, 70, 215, 190), (60, 80, 110, 145, 60), (100, 20, 172, 60, 40), (100, 140, 132, 190, 40), (125, 210, 205, 345, 130), (190, 232, 206, 326, 60), (228, 230, 250, 330, 60),
         (277, 228, 312, 330, 50), (8, 210, 32, 340, 40), (160, 60, 170, 180, 30)]  # fmt: skip
