"""Where everything sits inside the Power Macintosh G3 All-in-One: plain data, no geometry.

The logic board is Apple 820-0991-A of 1997-98 (part 661-2063). Its table is in the pixels of one straight photograph of the real board in its
carrier, 3.14 pixels a millimetre with the rear connectors below; `mm` turns them into u (from the edge under the SCSI port towards
the PCI slots) and v (from the rear edge forward). The three PCI slots fix scale and place: they stand behind the three slot covers.
Sources, grades and estimates: g3aio.sources.md, "Inside".
"""

K = 3.14
W, H = 275.5, 205.4
X, Y, Z = 128.5, 434.0, 125.5  # the parts' side of the board: corner u = 0, v = 0 in the machine's own frame


def mm(px, py):
    return (px - 70) / K, (860 - py) / K


def area(x0, y0, x1, y1):
    """Box in the photograph -> middle u, v and size along u, v."""
    (u0, v0), (u1, v1) = mm(x0, y1), mm(x1, y0)
    return (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0


# chips: name, box in the photograph, height, legs on the short sides (n along v, n along u), print
CHIPS = [
    ("grackle", (222, 475, 286, 538), 2.4, 0, 0, "@lid"),
    ("heathrow", (195, 600, 270, 676), 2.6, 0, 0, "@apple|343S0190-A|(M) 1997 APPLE|HEATHROW"),
    ("rage", (555, 675, 655, 775), 3.2, 40, 40, "@ati|3D RAGE PRO|215GP3BUA22|TAIWAN"),
    ("qfp1", (340, 513, 383, 555), 2.2, 22, 22, "MPC930|AFA"),
    ("qfp2", (358, 698, 412, 752), 2.6, 26, 26, "SWIM3|343S1184|1997"),
    ("sg0", (600, 480, 663, 540), 1.6, 25, 0, "SEC KOREA|KM4132G271B|Q-10"),
    ("sg1", (600, 565, 663, 622), 1.6, 25, 0, "SEC KOREA|KM4132G271B|Q-10"),
    *((f"so{i}", b, 1.8, 10, 0, "") for i, b in enumerate(((322, 428, 351, 472), (366, 428, 396, 472), (320, 568, 346, 612), (362, 568, 390, 613), (306, 635, 334, 675), (275, 725, 298, 778), (318, 710, 345, 768)))),
    ("so7", (768, 768, 832, 806), 2.4, 0, 14, "CUDA|341S0788"),
    ("so8", (468, 736, 502, 762), 1.8, 0, 8, ""),
    ("so9", (430, 745, 452, 765), 1.6, 6, 0, ""),
]  # fmt: skip
MODULE = (163, 214, 366, 400)  # processor module
SINK = (196, 214, 362, 401)  # its heat sink
DIMMS = [(404, 225, 422, 696), (432, 225, 450, 696), (464, 225, 482, 696)]
ROM = (518, 268, 536, 700)
SODIMM = (555, 434, 642, 652)
PERCH = (684, 380, 712, 772)  # brown slot of the audio and video card
PCI = [(738, 474, 772, 750), (802, 474, 834, 750), (866, 474, 899, 750)]
VRM = (582, 214, 600, 402)
BATTERY = (680, 219, 720, 344)
POWER = (70, 530, 110, 662)
HEADERS = [  # colour, box, height, rows, pins
    ("wwhite", (78, 318, 108, 420), 9.0, 2, 10),
    ("simmdark", (80, 710, 266, 740), 9.0, 2, 20),
    ("simmdark", (80, 745, 266, 776), 9.0, 2, 20),
    ("wwhite", (65, 780, 286, 810), 9.0, 2, 25),
    ("molex", (764, 230, 786, 260), 6.0, 1, 3),
    ("molex", (802, 230, 818, 260), 6.0, 1, 2),
    ("molex", (827, 230, 866, 260), 6.0, 1, 5),
    ("molex", (836, 290, 856, 376), 5.0, 1, 8),
    ("wwhite", (890, 254, 906, 312), 6.0, 2, 6),
    ("wwhite", (913, 340, 932, 520), 7.0, 2, 18),
]
CANS = [
    (193, 425),
    (175, 562),
    (123, 635),
    (147, 635),
    (125, 660),
    (90, 435),
    (512, 705),
    (640, 412),
    (755, 462),
    (881, 465),
    (887, 327),
    (880, 787),
    (607, 386),
    (370, 628),
    (370, 652),
]
COILS = [(613, 292, 664, 306), (613, 316, 664, 352), (648, 206, 672, 250)]
SCREWS = [(97, 232), (921, 232), (100, 838), (905, 838)]
REAR = [  # behind the connectors of the rear: kind, box, height
    ("steel", (84, 812, 246, 850), 12.4),
    ("tin", (285, 802, 340, 868), 12.6),
    ("tin", (346, 802, 396, 868), 14.4),
    ("tin", (413, 792, 466, 866), 27.0),
    ("simmdark", (480, 814, 602, 852), 12.4),
]
SILK = [
    ("APPLE COMPUTER, INC.", 838, 392, 2.4, 180),
    ("820-0991-A", 838, 408, 2.4, 180),
    ("\u00a9 1997-98", 838, 424, 2.4, 180),
    ("PCI", 786, 440, 1.6, 180),
    ("FLOPPY", 122, 470, 1.6, 180),
    ("SDRAM DIMMS ONLY", 392, 330, 1.5, 90),
    ("ROM DIMM", 545, 330, 1.5, 90),
    ("SGRAM", 652, 556, 1.4, 180),
    ("J19", 118, 520, 1.3, 180),
    ("SCSI", 296, 795, 1.4, 180),
    ("IDE 0", 280, 706, 1.3, 180),
    ("POWER", 775, 222, 1.2, 180),
    ("SPEAKER", 810, 270, 1.2, 180),
    ("I22", 880, 430, 1.4, 180),
]
"""Tracks: number, pitch, points in the photograph."""
TRACKS = [
    (24, 1.0, (400, 250), (366, 250)), (22, 1.0, (400, 500), (384, 520), (300, 520)), (20, 1.0, (222, 560), (222, 598)), (18, 1.0, (560, 560), (490, 560)), (16, 1.0, (736, 480), (716, 480)),
    (26, 1.0, (736, 600), (716, 600)), (14, 1.0, (800, 480), (774, 480)), (14, 1.0, (864, 480), (836, 480)), (24, 1.0, (800, 560), (774, 560)), (24, 1.0, (864, 560), (836, 560)), (12, 1.2, (680, 700), (657, 700)),
    (20, 1.0, (270, 610), (300, 610)), (16, 1.0, (196, 640), (112, 600)), (10, 1.4, (720, 280), (762, 300), (800, 360)), (8, 1.4, (800, 270), (800, 330), (760, 380)), (18, 1.0, (400, 620), (346, 620)),
]  # fmt: skip

# --- the machine's own frame, millimetres --------------------------------------------------------------
DECK, FRONT_DECK, STEP = 268.0, 194.0, 200.0  # the main chassis: rear and front deck, depth of the step between them
FLOOR = 69.5
CARRIER = (-150.0, 131.0, 222.0, 435.5, 113.0, 165.0)  # sheet-steel box round the logic board: x, y, z
CD_BODY = (-73.0, 73.0, 24.4, 214.0, 75.0, 116.6)
ZIP_BODY = (-106.4, -5.4, 24.0, 172.0, 139.4, 164.8)
FLOPPY_BODY = (7.0, 108.6, 25.0, 175.0, 139.0, 164.4)
DISK = (-51.0, 50.6, 240.0, 386.0, 83.6, 109.0)
TIN = (-56.0, 56.0, 356.0, 384.0, 271.0, 398.0)  # screened box of the video board
PSU = (72.0, 143.0, 222.0, 429.4, 274.0, 398.0)
ANALOG = (-140.0, 122.0, 426.0, 274.0, 402.0)  # x of the board, y0, y1, z0, z1
SPEAKER = (116.0, 164.0, 46.0, 142.0, 84.0, 178.0)
YOKE = (196.0, 262.0)
NECK = 350.0
