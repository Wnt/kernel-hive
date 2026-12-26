"""Where everything sits inside the HP Visualize B160L: one table for the drawn boards and the parts.

Frame of hp.py (mm, front -y, +x on the right seen from the front, z up from the desk).

SCALED    main board: HP's service guide, Figure 26 (a straight-down drawing for the whole B series).  0.5225 mm a pixel lays
          its six rear sockets on those of the closed model within 1 mm.  Outline, keyholes, module sockets, shield, heat
          sink and header are read off the drawing.  The chips are not in it: they come from hBn5U5xAd3Y 15m40s (B132L,
          board A4190-66513), tied to the drawing by 15 keyholes, corners and heat sink posts (residual under 1 mm);
          at() turns the numbers of the tables, which were read with an older fit, into that frame.
          The battery stands where both photographed boards (B132L, B180L) have it, not where the drawing puts it.
          Storage tray: P79zeH299dA 00m05s, nearly straight down, scaled by its 146 x 101.6 mm disk.
          Fans, speaker: c85 and c21.  Power supply: P79zeH299dA 00m05s and 376949473603/01.
Chip prints are drawn only where the frame can be read; the other chips are left plain.
ESTIMATED heights of all parts on the boards, and of the sheets of the storage tray between the drives.
"""

FIT = (0.997114, -0.0252108, -3.19736, 0.0249082, 0.96375, -4.4719, -0.000276036, -0.0000961134)


def at(x, y):
    """Place on the board, from a reading of the photo.  In front of y = -112 the board is drawn out by up to 23 mm and
    moved by 5 mm, so that its controls meet the openings of the bezel; the drawing leaves that gap open (ESTIMATE)."""
    a, b_, c, d, e, f, g, h = FIT
    q = g * x + h * y + 1
    x, y = (a * x + b_ * y + c) / q, (d * x + e * y + f) / q
    t = max(0.0, -112 - y)
    return x - min(5.3, t * 0.27), y - 0.31 * t


ZF = 9.2  # top of the main tray's floor
ZB = 16.0  # top of the main board
BX0, BX1, BY0, BY1 = -74.0, 204.0, -208.0, 209.0
RX = 196.6  # right-hand edge of the main board at its header; the case is 198 mm wide inside at that height

OUTLINE = [(-66.4, 208.4), (-66.4, -123.3), (46, -123.3), (46, -186), (57, -207), (196, -207), (196, -112), (192, -115), (170.3, -114), (170.3, -50),
           (185, -43), (RX, -43), (RX, 131), (184.5, 131), (170.3, 139.5), (170.3, 163), (184.4, 164), (184.4, 208.4)]  # fmt: skip


def b(x, y, w, h):
    return *at(x, y), w, h


HP = ["hp", "1FT1-0002", "NPFT1C7289", "HONG KONG"]
# ref: (x, y, w, h), kind, pins a side, height, lines of print, turn of the print
CHIPS = {
    "U39": (b(90, 88, 32, 32), "qfp", 52, 3.6, HP, 0),
    "U27": (b(91, 39, 18, 14), "qfp", 22, 3.0, ["", "MOTOROLA"], 0),
    "U19": (b(142, 77, 15, 15), "qfp", 25, 2.8, [], -90),
    "U57": (b(58, 132, 16, 16), "plcc", 13, 3.6, [], 0),
    "U20": (b(128, 167, 20, 14), "sov", 24, 2.6, [], 0),
    "U21": (b(128, 142, 20, 14), "sov", 24, 2.6, [], 0),
    "U6": (b(170, -20, 15, 15), "plcc", 11, 3.4, ["CRYSTAL"], -90),
    "U70": (b(-42, -79, 11, 11), "plcc", 8, 3.2, [], 0),
    "U65": (b(-16, -76, 7, 7), "qfp", 12, 1.6, [], 0),
    "U67": (b(-29, 182, 13, 7), "sov", 24, 1.8, [], 0),
    "U72": (b(-43, 182, 13, 7), "sov", 24, 1.8, [], 0),
    "U40": (b(91, 12, 9, 5), "soh", 8, 1.8, [], 0),
    "U41": (b(91, 3, 9, 5), "soh", 8, 1.8, [], 0),
    "U45": (b(103, 14, 13, 8), "soh", 10, 2.4, [], 0),
    "U46": (b(103, 4, 13, 8), "soh", 10, 2.4, [], 0),
    "U7": (b(180, 29, 9, 5), "soh", 8, 1.8, [], 0),
    "U15": (b(160, 11, 9, 4.6), "soh", 8, 1.6, [], 0),
    "U17": (b(150, 6, 4.6, 7), "sov", 7, 1.6, [], 0),
    "U3": (b(187, -22, 4.6, 9), "soh", 8, 1.6, [], 0),
    "U4": (b(163, -126, 4.6, 8), "sov", 4, 1.6, [], 0),
    "U5": (b(180, -126, 5, 8), "sov", 4, 1.6, [], 0),
    "U14": (b(160, -91, 9, 4.6), "soh", 8, 1.6, [], 0),
    "U25": (b(125, -87, 6, 9), "soh", 10, 1.6, [], 0),
    "U22": (b(130, 118, 5, 9), "sov", 7, 1.6, [], 0),
    "U23": (b(130, 106, 5, 8), "sov", 7, 1.6, [], 0),
    "U58": (b(64, 163, 10, 5), "soh", 8, 1.8, [], 0),
    "U59": (b(53, 163, 10, 5), "soh", 8, 1.8, [], 0),
    "U51": (b(62, -129, 5, 9), "sov", 7, 1.6, [], 0),
    "U52": (b(62, -139, 5, 9), "sov", 7, 1.6, [], 0),
    "U43": (b(96, -177, 5, 8), "sov", 7, 1.6, [], 0),
    "U42": (b(90, -177, 5, 8), "sov", 7, 1.6, [], 0),
}  # fmt: skip
for i, y in enumerate((9, -36, -68)):  # frame buffer memory, legs left and right
    CHIPS[f"U{47 + i}"] = (b(71, y, 10, 18), "soh", 20, 2.6, [], -90)
    CHIPS[f"U{53 + i}"] = (b(57.5, y, 10, 18), "soh", 20, 2.6, [], -90)
for i, (x, y) in enumerate(((18, 36), (-6, 36), (5, 19), (-13, 19), (-33, 25))):  # latches beside the memory sockets
    CHIPS[f"U{61 + i if i < 4 else 69}"] = (b(x, y, 18, 9), "sov", 28, 2.2, [], 0)
for i, (y, white) in enumerate(((-15, 1), (-35, 0), (-56, 1), (-77, 0))):  # firmware
    CHIPS[f"U{29 + i}"] = (b(100.2, y, 14, 11.4), "plcc", 8, 3.4, [], -90)
for i, y in enumerate((-95, -106.5, -124.5, -137)):
    CHIPS[f"U{33 + i}"] = (b(100, y, 14, 9), "soh", 10, 2.4, [], 0)
ROMS = {"U29": "rom0", "U31": "rom1"}  # these two carry a white label

# gold tantalum capacitors
TANT = [b(*r) for r in (
    (90, 123, 4.2, 8), (84.6, 123, 4.2, 8), (79, 123, 4.2, 8), (72, 113.5, 8, 4.6), (171, 81, 7, 4), (173, 75, 7, 4), (170, 42, 6, 4), (159.8, 29, 4.6, 7),
    (159.8, 19, 4.6, 7), (136, 184, 7, 4), (134, 121, 8, 4), (126, 96, 3.6, 7), (142, 105, 4, 5), (129.5, 8, 7, 4), (147, -26, 4.6, 8), (147, -36, 4.6, 8),
    (175, -34, 8, 4), (121, -119, 8, 4), (64, -11, 4, 8), (65, -111, 7, 4), (72, -145, 4, 5), (55, -137, 6, 4.2), (132, -175, 8, 4), (186, -181, 5, 3.4),
    (-21, 150, 4.6, 8), (-24, 85, 4.6, 8), (15, -71, 4.4, 8), (9, -71, 4.4, 8), (-15, -91, 9, 4), (-36, -51, 4, 8), (-35, -61, 4, 8), (-35, 9, 4, 8), (-41, 9, 4, 8),
    (-36, 1, 8, 4), (166, 166, 9, 5))]  # fmt: skip
CRYSTALS = [
    (*b(124, 126, 0, 0)[:2], 1, 0),
    (*b(-38, 147, 0, 0)[:2], 0, 0),
    (*b(167, 120, 0, 0)[:2], 0, 0),
]  # silver cans: x, y, lying along x
BLACKS = [
    b(63, 107, 6, 10),
    b(-4, -82, 6, 13),
    b(152, -57, 6, 6),
    b(152, -70, 6, 6),
    b(163, 108, 5, 8),
    b(54, -151, 6, 5),
]
SMD = [b(186.5 - 2.6 * i, 12 - 3.1 * j, (i + j) % 2, 0)[:3] for i in range(5) for j in range(4)]
SMD += [b(158 - 2.4 * i, -30 - 2.6 * j, (i * j) % 2, 0)[:3] for i in range(4) for j in range(5)]
SMD += [b(-1 - 2.7 * i, -115 + 3.0 * j, (i + j) % 2, 0)[:3] for i in range(3) for j in range(3)]
SMD += [b(94 - 3.0 * j, 68 - 2.6 * i, 0, 0)[:3] for i in range(6) for j in range(4)]
SMD += [b(-40 - 3 * j, 0 - 5.2 * i, (i + j) % 2, 0)[:3] for i in range(13) for j in range(2)]
SMD += [b(20 - 5.6 * i, -56, 1, 0)[:3] for i in range(9)] + [b(20 - 5.6 * i, -60, 1, 0)[:3] for i in range(9)]
SMD += [b(176 - 3.0 * i, -164, 1, 0)[:3] for i in range(18)] + [b(176 - 3.0 * i, -160, 1, 0)[:3] for i in range(12)]
SMD += [b(72 - 14 * i, 34 - 6 * j, 0, 0)[:3] for i in range(2) for j in range(2)]
SMD += [b(110 - 2.5 * i, 136 + 3 * j, (i + j) % 2, 0)[:3] for i in range(4) for j in range(2)]
SMD += [b(171, 114 - 4.6 * i, 0, 0)[:3] for i in range(14)]

HOLES = [(147.9, -83.6), (59.6, -83.6), (-28.8, -83.6), (176.0, 122.3), (176.0, 53.3), (59.6, 171.4), (59.6, 44.4), (-28.8, 171.4), (-38.7, 58.0), (112.3, 117.6)]  # fmt: skip

CPU = (-7.6, -28.5, 51.0)
SINK = (-7.6, -28.5, 53.8, 78.9)  # finned heat sink, fins along y
POSTS = [(CPU[0] + i * 22.4, CPU[1] + j * 35.2) for i in (-1, 1) for j in (-1, 1)]  # its four threaded posts
SIMMS = [36.6 - 11.2 * i for i in range(6)]  # memory sockets
SIMM_Y = (49.1, 163.0)
CACHES = [41.8, 30.3]  # white sockets of the cache boards
CACHE_Y = (-107.0, 31.4)
BATTERY = at(130, 36)
J23 = (-62.4, -40.2, 20.4, 94.0)  # to the backplane: x, y, w, h
J24 = (-62.4, 160.7, 20.4, 47.0)
HEADER = (185.5, 90.2, 10.0, 81.0)  # 50 pins to the disk cable
FOIL = (193.0, 106.9, 4.4, 32.0)
DRIVE_POWER = (192.4, 48.4, 7.4, 16.0)
CD_SOUND = (193.2, 67.4, 5.0, 8.0)
VIDEO_PLUG = (112.3, 154.2, 5.0, 52.0)  # connector for extra picture memory
PINSINK = (*at(93, 158), 32.0)
SHIELD = (-19.9, 54.9, 176.6, 208.0, 30.0)  # aluminium over the network parts: x0, x1, y0, y1, z
WARNING = b(131, -16, 24, 27)
GREEN = b(80, -162, 36, 12)

# --- backplane: x of its faces, then the sockets on its left (y, z of the middle, length) ---
SUPPORT = (-77.6, -76.6)  # galvanised plate
PLANE = (-82.6, -81.0)
PLANE_Y, PLANE_Z = (-142.0, 192.0), (12.0, 97.0)
PCI = [(142.0, 92.6), (142.0, 81.4)]
EISA = (126.0, 68.6, 128.0)
GSC = [(-44.0, 88.0), (-44.0, 73.0)]

# --- drives, supply, fans ---
PSU = (-213.0, -86.0, -118.0, 208.0, 10.0, 58.0)
FANS = [(-147.0, -172.0), (-11.0, -172.0)]
FAN = (92.0, 32.0)  # side, depth
FAN_Z = 57.0
# controls under the drives, (x, z) in mm: measured in three photos squared up on the front (sources: "Front, second look")
POWER, POWER_LAMP, MUTE, VOLUME = (63.6, 21.4), (79.1, 20.3), (123.8, 20.6), (148.4, 20.9)
JACKS = ((181.7, 20.6), (197.0, 20.6))
STATUS = {"heartbeat": 93.9, "hd": 98.5, "net_0": 103.2, "net_1": 107.9}  # LED 4, 3, 2, 1: x of their windows
SPEAKER = (-79.0, -193.0, 45.6, 66.0)
SHROUD = (-201.0, 41.5, -196.0, -148.0)

TX0, TX1, TX2 = 44.0, 213.0, 178.0  # storage tray: left wall, right wall, right wall at the cable gap
TY0, TY1 = -203.0, 217.0
TZ = 30.4  # its floor
TZ2 = 64.0  # floor over the port sheet
TOP = 89.0
CD = (51.6, 200.4, -212.0, -24.0, 31.4, 73.2)
DISK = (60.0, 161.6, 6.0, 152.0, 44.0, 69.4)
