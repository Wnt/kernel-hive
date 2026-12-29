"""Where everything inside the Atari TT030 sits. Plain data, read by tt030_inart.py, tt030_board.py and tt030_open.py.

The main board is the later one, CA400770, with the processor soldered on it. PX is x in the case's own frame, D is mm from the
board's rear edge towards the user; both were read off a photo of that board from above, squared up with the lengths of known pin
rows and with the case's own rear sockets. The screw holes of the case underneath, the ports and the pitch of the memory rows (10.16 mm) then showed
that frame to be 4.4 % short: `S` below stretches it, and everything agrees within about 3 mm. Case frame as in tt030_case.py. Sources: tt030.sources.md, "Inside".
"""

import math

S = 1.044
REAR = 274.7  # y of the board's rear edge: from the screw holes underneath and the ports in the left wall
ZT, ZU = 11.0, 9.4  # top and underside of the board: ESTIMATE from the heights of the sockets, +-1.5 mm
X0, X1, DEEP = -224.2, 231.6, 261.0  # the board


def sc(rows, i=0):
    """The same rows with the two numbers from column i on stretched to true millimetres."""
    return [(*q[:i], q[i] * S, q[i + 1] * S, *q[i + 2 :]) for q in rows]


def Y(d):
    return REAR - d


OUTLINE = [
    (X0, 0),
    (X1, 0),
    (X1, DEEP),
    (X0, DEEP),
    (X0, 221),
    (X0 + 7, 221),
    (X0 + 7, 206),
    (X0, 206),
    (X0, 177),
    (X0 + 8, 177),
    (X0 + 8, 113),
    (X0, 113),
]
# holes: x, d, radius, radius of the tinned ring
HOLES = sc(
    [
        (-187, 31, 1.9, 4.6),
        (-62.7, 31.3, 1.9, 4.6),
        (-191.9, 117.5, 1.9, 4.6),
        (-60, 118, 1.9, 4.6),
        (72.2, 61, 1.9, 3.6),
        (214.3, 100.7, 1.9, 3.0),
        (-66, 237.5, 2.0, 3.8),
        (87.2, 237, 2.0, 3.8),
        (-210, 245, 1.6, 2.6),
        (219, 246, 1.6, 2.6),
    ]
)
BOARD_SCREWS = sc([(-210, 245), (219, 246), (19, 246)])
POST = (
    149.0,
    REAR - 40.6,
    8.6,
)  # the base's boss with the long screw of the accessory cover comes up through the board here

# ref, x, d, pins, width between the rows, socket, printed lines. All stand with their pins along x, pin 1 at the left
CHIPS = sc([
    ("U801", -157, 36.5, 28, 15.24, 0, ("LMC1992CCN",)), ("U301", -109, 21.5, 14, 7.62, 0, ("GD75188", "9119")), ("U302", -83, 21.5, 14, 7.62, 0, ("GD75189A", "9125")),
    ("U303", -109, 32.5, 14, 7.62, 0, ("GD75188", "9119")), ("U304", -83, 32.5, 14, 7.62, 0, ("GD75189A", "9125")), ("U305", -109, 43, 14, 7.62, 0, ("GD75189A", "9125")), ("U306", -83, 43, 14, 7.62, 0, ("GD74HC367", "9129")),
    ("U501", -26, 35.5, 14, 7.62, 0, ("GD75188", "9119")), ("U502", 0, 35.5, 14, 7.62, 0, ("GD75189A", "9125")), ("U503", 26, 35.5, 14, 7.62, 0, ("GD75189A", "9125")), ("U504", 50, 35.5, 14, 7.62, 0, ("GD74LS74A", "9138")),
    ("U505", 77, 35.5, 20, 7.62, 0, ()), ("U506", 114, 35.5, 14, 7.62, 0, ()), ("U507", 164, 36.5, 14, 7.62, 0, ("AM26LS31PC",)), ("U500", 39.5, 54, 40, 15.24, 0, ("YAMAHA", "YM2149F", "JAPAN")),
    ("U508", 79, 50, 20, 7.62, 0, ()), ("U400", 115, 51.5, 28, 15.24, 0, ()), ("U401", 158, 53, 24, 15.24, 0, ("MC146818AP", "4A46D", "QLTA9203")),
    ("U802", -191, 50.5, 16, 7.62, 0, ()), ("U803", -191, 60, 16, 7.62, 0, ()), ("U804", -165, 73.5, 14, 7.62, 0, ("LF347N", "M9136")), ("U805", -164, 87.5, 16, 7.62, 0, ("DAC0800LCN",)), ("U806", -126, 57, 14, 7.62, 0, ("LF347N", "M9136")),
    ("U807", -121, 73.5, 8, 7.62, 0, ()), ("U808", -122, 85.5, 8, 7.62, 0, ("MF4CN-100",)), ("U809", -127, 98, 16, 7.62, 0, ("DAC0800LCN",)), ("U810", -166, 104, 20, 7.62, 0, ("MC74F374N", "XXCU9127")), ("U811", -128, 107.5, 20, 7.62, 0, ("MC74F374N", "XXCU9127")),
    ("U812", -196, 88, 8, 7.62, 0, ()), ("U813", -72, 109, 14, 7.62, 0, ("PC74HCT04P",)), ("U814", -149.5, 118.5, 16, 7.62, 0, ("MC3486P", "RQAJ9023")), ("U815", -127, 118, 14, 7.62, 0, ("DM74LS86N",)),
    ("U816", -105, 124, 14, 7.62, 0, ("SN74LS164N",)), ("U817", -83, 124, 14, 7.62, 0, ("SN74LS05N", "J8820")), ("U601", -173, 135.5, 24, 15.24, 0, ("S22BA", "9205", "EF6850P")), ("U602", -173, 154, 24, 15.24, 0, ("S22BA", "9205", "EF6850P")),
    ("U603", -148, 140.5, 14, 7.62, 0, ("P9152", "DM7407N")), ("U800", -104, 138.5, 48, 15.24, 0, ("C300579-001", "(C) ATARI 1988", "-19  B9030")), ("U604", -180, 171, 14, 7.62, 0, ("SN74LS05N", "J8820")), ("U605", -158.5, 171.5, 14, 7.62, 0, ("SN74LS164N",)),
    ("U901", -144, 185.5, 32, 15.24, 1, ("EO",)), ("U902", -93, 185.5, 32, 15.24, 1, ("OE",)), ("U903", -144, 203.8, 32, 15.24, 1, ("OO",)), ("U904", -93, 203.8, 32, 15.24, 1, ("EE",)),
    ("U701", -108, 227, 14, 7.62, 0, ("GD74LS02",)), ("U702", -83, 227, 20, 7.62, 0, ("GD74LS244",)), ("U703", -53.5, 227, 20, 7.62, 0, ("TIBPAL16R4-7CN",)), ("U704", -24.5, 227, 20, 7.62, 0, ("TIBPAL16L8-25CN",)), ("U705", 4, 227, 20, 7.62, 0, ("GD74LS244",)),
    ("U706", 30, 227, 14, 7.62, 0, ("GD74LS74A",)), ("U707", 57, 227, 20, 7.62, 0, ("SN74F244N",)), ("U708", 83, 227, 14, 7.62, 0, ("SN74F04N",)), ("U709", -108, 239, 14, 7.62, 0, ("SN74F74N",)), ("U710", -83, 239, 20, 7.62, 0, ("GD74LS244",)),
    ("U711", 124, 227, 16, 7.62, 0, ()), ("U712", 124, 239, 16, 7.62, 0, ()), ("U713", 179, 240, 16, 7.62, 0, ()), ("U210", 27, 70.5, 14, 7.62, 0, ("GD74LS02", "9206")), ("U211", 27, 83.5, 14, 7.62, 0, ("SN74F74N",)),
    ("U212", 75, 118.5, 14, 7.62, 0, ()), ("U213", 75, 129.5, 14, 7.62, 0, ("SN74F74N",)), ("U100", 74, 143, 16, 7.62, 0, ("TIBPAL16R4-7CN", "C301838-001")),
], 1)  # fmt: skip
RAM = sc(
    [
        (f"U{1 + c * 8 + i}", 178.0 + 27.0 * c, 123.2 + 9.6 * i, 20, 7.62, 0, ("TMS44C256", "-8N 9145"))
        for c in (0, 1)
        for i in range(8)
    ],
    1,
)
SMALL = sc([(6, 93.5), (6, 106.0), (11, 135), (152, 133.5), (152, 164)])  # small outline drivers, 20 leads: x, d
# square chips: ref, x, d, leads a side, pitch, body, in a socket, lines, turned in quarter turns
SQUARES = sc([
    ("scc", -94, 64, 11, 1.27, 16.6, 0, ("AM85C30-10JC", "202YF8T", "AMD"), 0), ("mfp1", -94, 105.5, 13, 1.27, 19.1, 0, ("ST", "MK68901Q-04", "F9145"), 0), ("mfp2", -52, 137.5, 13, 1.27, 19.1, 0, ("ST", "MK68901Q-04", "F9145"), 2),
    ("pll", -22, 62.5, 7, 1.27, 11.5, 0, (), 0), ("dac", -14.5, 101, 11, 1.27, 16.6, 0, ("S9212AE", "DP8516V"), 1), ("dma", 51, 79, 11, 1.27, 16.6, 0, (), 1),
    ("fpu", 43, 110, 17, 1.27, 24.2, 1, ("MC68882FN33A", "1C12R", "QEEL9206"), 1), ("video", -14.5, 137, 21, 1.27, 29.3, 1, ("9030KBB", "C398082-001A", "(C) ATARI 1990", "-31 I60801-01"), 1),
    ("funnel1", 82, 97, 17, 1.27, 24.2, 0, ("C301211-001", "(C) ATARI 1990", "B9030AD"), 0), ("funnel2", 119, 97, 17, 1.27, 24.2, 0, ("C301211-001", "(C) ATARI 1990", "B9030AD"), 0), ("funnel3", 157, 97, 17, 1.27, 24.2, 0, ("C301211-001", "(C) ATARI 1990", "B9030AD"), 0), ("funnel4", 191, 97, 17, 1.27, 24.2, 0, ("C301211-001", "(C) ATARI 1990", "B9030AD"), 0),
    ("scsi", 200.5, 38, 11, 1.27, 16.6, 0, ("LOGIC",), 1), ("cpu", 115, 133, 33, 0.635, 24.0, 0, ("MC68030FE33B", "09C74N", "QEEK9204", "MALAYSIA"), 2), ("mcu", 115, 176, 36, 0.65, 27.6, 0, ("9031TGB", "C301220-001A", "(C) ATARI 1990", "-31 I60704-01"), 1),
    ("glue", -35, 197, 21, 1.27, 29.3, 0, ("9138WMG", "C301705-001A", "(C) ATARI 1990", "-31 I60615-01"), 2), ("dmac1", 18, 197, 21, 1.27, 29.3, 0, ("9030LMB", "C301223-001A", "(C) ATARI 1990", "-31 I60613-01"), 2), ("dmac2", 66, 197, 21, 1.27, 29.3, 0, ("9030LMB", "C301223-001A", "(C) ATARI 1990", "-31 I60613-01"), 2),
], 1)  # fmt: skip
PARTS = {
    "ic_cpu": ("cpu",),
    "ic_fpu": ("fpu",),
    "ic_video": ("video",),
    "ic_custom": ("glue", "dmac1", "dmac2"),
    "ic_mcu": ("mcu",),
}
ROMS = ("U901", "U902", "U903", "U904")

# lying parts: x, d, 1 = along y, look, length, radius, span in mm
CER, RES, SMALLRES = (4.0, 1.35, 7.6), (5.8, 1.15, 9.6), (4.2, 0.95, 7.6)


def row(x, d, dx, dd, n, along, look, size):
    return [(x + i * dx, d + i * dd, along, look, *size) for i in range(n)]


def caps(along, pts):
    return [(x, d, along, "ceramic", *CER) for x, d in pts]


AXIAL = sc([
    *caps(1, [(-175, 34), (-120, 22), (-120, 31), (-120, 42), (-95.8, 20), (-95.8, 31), (-95.8, 42), (-66, 20), (-71, 31), (-66, 42), (-113, 57), (-114, 73), (-108, 73), (-80, 71), (-184, 74), (-180, 85), (-178, 108), (-146, 97), (-146, 107), (-113.5, 95), (-113, 107), (-29.5, 94), (-29.5, 108), (-41, 120)]),
    *caps(1, [(-94, 124), (-137, 119), (13, 36), (37, 36), (40, 36), (62, 36), (92, 36), (126, 36), (131, 38), (175, 36), (12, 50), (92.5, 50), (174, 57), (15, 70), (15, 84), (15, 94), (15, 109), (36.5, 80), (64, 84), (65, 100), (100, 88), (100, 104), (138, 88), (137, 102), (173, 88), (173, 103), (207, 104), (4, 123), (62, 124)]),
    *caps(1, [(-160, 141), (-136.5, 141), (-70, 144), (-39.5, 140), (-166.5, 184), (-166.5, 202), (-115.8, 184), (-115.8, 202), (-54, 186), (-119.5, 227), (-97, 227), (-68, 227), (-39.5, 227), (-10, 227), (-119.5, 239), (-97, 239), (-14, 207), (99, 128), (131, 130), (92, 171), (134, 171), (46, 186), (37, 196), (86, 198), (90, 154)]),
    *caps(1, [(19, 226), (41, 227), (71.5, 227), (108, 227), (108, 240), (167.5, 226), (167.5, 240), (161, 139), (161, 169), (187, 43), *((x, 123.2 + 9.6 * i) for x in (191.5, 218.5) for i in range(8))]),
    *caps(0, [(-152, 27.5), (-139, 27.5), (-125, 27), (-167, 65.5), (-121, 50.5), (-121, 66), (-168, 94), (-157, 94), (-154, 111.5), (-74, 49), (-74, 116), (-116, 92), (-24, 51), (-24, 54), (-14, 75), (-8, 87.5), (-24, 75), (-43, 92), (-43, 95), (-43, 101), (-43, 105), (-182, 126), (-166, 126), (-165, 79.5), (-156, 79.5), (-144, 47), (-198, 41), (-186, 41), (-198, 44), (-186, 44)]),
    *caps(0, [(82, 79), (118, 80), (71, 113.5), (114, 113.5), (123, 117.5), (47, 30.5), (-42, 217), (-163, 166), (-182, 184), (13, 176.5), (73, 179), (11, 217), (113, 151), (110, 154.5), (108, 194.5), (134, 146.5)]),
    *((x, d, 0, "res_rrr", *RES) for x, d in ((124, 154.5), (83, 174), (165, 209.5), (180, 209.5), (-127, 127), (-178, 167.5), (-100, 149), (-92, 233.6), (27, 77), (165, 44), (-109, 50))), (-110, 57, 1, "res_noo", *RES), (-54, 200, 1, "res_rrr", *RES), (-34, 95, 1, "green", 7.0, 1.7, 12.0),
    *row(-170, 56, 2.8, 0, 5, 1, "res_noo", RES), *row(-137, 36.5, 2.9, 0, 6, 1, "res_noo", RES), *row(-28, 22, 3.1, 0, 5, 1, "res_noo", RES), *row(-47, 37, 3.2, 0, 4, 1, "res_rrr", RES), (-38, 55, 1, "res_noo", *RES), (-38, 70, 1, "res_noo", *RES), *row(-187, 193, 2.8, 0, 3, 1, "res_rrr", RES), *row(-176, 193, 2.8, 0, 3, 1, "res_noo", RES),
    *row(-28, 81.5, 0, 3.0, 2, 0, "res_rrr", RES), *row(54, 22, 2.62, 0, 13, 1, "res_noo", RES), *row(97, 35.5, 2.7, 0, 4, 1, "res_noo", RES), *row(134, 53, 2.8, 0, 3, 1, "res_rrr", RES), *row(190, 58, 3.0, 0, 7, 1, "res_noo", RES), *row(-203, 21, 0, 2.7, 2, 0, "res_noo", RES), *row(-190, 21, 0, 2.7, 2, 0, "res_noo", RES),
    *row(-144.6, 56, 2.9, 0, 4, 1, "res_ubu", SMALLRES), *row(-151.5, 73, 2.9, 0, 6, 1, "res_ubu", SMALLRES), *row(-150, 86, 2.9, 0, 6, 1, "res_ubu", SMALLRES), *row(-145, 101, 2.9, 0, 3, 1, "res_ubu", SMALLRES), *row(-191, 80, 2.9, 0, 2, 1, "res_noo", SMALLRES), *row(-196, 67, 0, 2.6, 2, 0, "res_noo", SMALLRES),
    *row(-81, 84, 3.0, 0, 3, 1, "res_gub", RES), *row(-76, 71, 3.0, 0, 3, 1, "res_noo", RES), *row(-49, 120, 2.8, 0, 3, 1, "res_noo", RES), *row(-150, 131, 0, 2.7, 2, 0, "res_rrr", RES), *row(-196, 96, 0, 2.7, 2, 0, "res_noo", SMALLRES), (-188, 106, 0, "res_noo", *RES),
])  # fmt: skip
# resistor packs standing on edge: x, d, length, look
PACKS = sc([(-147.5, 125, 21, "rpack"), (-94, 88.5, 21.5, "rpack"), (53, 134.5, 22, "rpack"), (77, 135.5, 22, "rpack"), (181, 233, 21, "rpack"), (120, 30.5, 22, "sip"), (160, 31, 21, "sip"), (-128, 169.5, 21, "sip"), (-107, 169.5, 21, "sip"), (-79, 169.5, 21, "sip"), (-107, 174.5, 21, "sip"), (124, 221, 19, "sip"), (124, 233.2, 19, "sip"), (3, 220.8, 21, "sip")])  # fmt: skip
WHITE = sc([(154, 122), (154, 153)])  # moulded resistor networks, 16 pins
CANS = sc([(-206, 30, 6.3, 11, "bluecan"), (-111, 82, 6.3, 11, "bluecan"), (-181, 95, 6.3, 11, "bluecan"), (-178, 121, 6.3, 11, "bluecan"), (-213, 9, 5, 11, "navy"), (-197, 9, 5, 11, "navy"), (-177, 45, 5, 11, "navy"), (-175.5, 54, 5, 11, "navy"), (-160, 47.5, 5, 11, "navy"), (-152, 48.5, 5, 11, "navy"), (-138, 44, 5, 11, "navy"), (-132, 44, 5, 11, "navy"),
        (-184, 63, 5, 11, "navy"), (-161, 63, 5, 11, "navy"), (-130, 68, 5, 11, "navy"), (-128.5, 77, 5, 11, "navy"), (-74, 59, 6.3, 11, "navy"), (-62.5, 53, 5, 11, "navy"), (-48, 84, 5, 11, "navy"), (-16, 82, 5, 11, "navy"), (153, 40, 5, 12, "capgrey")])  # fmt: skip
LYING = sc([(-44.5, 62, 1, 21, 8.0, "bluecan"), (-4, 50, 0, 15, 5.5, "navy")])
TRANSISTORS = sc([(-40, 24), (-66, 72), (-66, 83), (-198, 176), (-176, 178), (203, 66), (203, 73), (206, 60)])
METAL = sc(
    [(-97, 82, 19.8, 12.2, "AXO-100"), (31, 135, 19.8, 12.2, "32.215905"), (-72.5, 97, 13.0, 9.0, "2.4576")]
)  # clocks in steel cans
FILTERS = sc(
    [
        *((-116 + 2.7 * i, 12) for i in range(7)),
        *((-91 + 2.7 * i, 12) for i in range(7)),
        *((-2 + 2.9 * i, 13) for i in range(9)),
        *((29 + 2.9 * i, 13) for i in range(4)),
        *((89 + 2.75 * i, 23) for i in range(10)),
    ]
)
BLOBS = sc(
    [(-69, 9), (-6, 28.5), (6, 28.5), (31, 29), (-205, 11), (-190, 11), (-201, 79), (-200, 74), (-198, 100)]
)  # flat blue capacitors
BEADS = sc(
    [
        *((-58 + 3.4 * i, 13) for i in range(4)),
        *((54 + 2.62 * i, 12.5) for i in range(13)),
        (180, 14),
        (188, 14),
        (208, 12),
        (215, 13),
        (196, 14),
    ]
)
DIN96 = {
    "tt_ram": (-109 * S, 157.5 * S),
    "st_rear": (149 * S, 70 * S),
    "st_front": (149 * S, 201.5 * S),
}  # white sockets, 3 x 32 contacts, for the memory boards
HEADERS = sc(
    [(219.5, 48, 2, 25), (183, 38, 2, 17)]
)  # pins for the ribbons of the hard and the floppy disk: x, d, columns, rows
FRONT_PLUGS = sc([(-19, 236.5, 67), (50, 236.5, 67)])  # ribbons to the VME backplane
POWER = (-55.7 * S, 81.5 * S, 12)
SWITCHES = (181 * S, 226 * S)
BATTERY = (146.5 * S, 9.5)

# rear sockets: x of the middle, width of the body, height of its middle
SOCKETS = {
    "scsi": (201.5, 53),
    "acsi": (64.1, 40),
    "printer": (9.2, 53),
    "monitor": (-38, 31),
    "modem2": (-74.5, 31),
    "modem1": (-110.7, 31),
}

# --- units above the board, case frame: x0, x1, y0, y1, z0, z1 ---
PSU = (-196.4, -66.0, 123.0, 278.4, 26.5, 79.0)
FAN = (-158.7, 43.9, 60.0)  # middle (x, z) and size, behind the grille
CAGE = (-49.0, 84.0, 99.6, 278.2, 27.0, 54.0)
SPEAKER = (-20.0, 44.0, 214.0, 276.0, 54.0, 72.0)
BACKPLANE = (-55.0, 87.0, 109.7, 13.5, 50.0)  # x from, to, y of its face, z from, to
TTRAM_Z = 26.0  # underside of the memory boards on their sockets: ESTIMATE
FDD = (-44.2, 57.4, 41.0 + 9.6, 41.0 + 150.0, 61.5, 86.9)
FDD_PLATE = (-57.0, 62.6, 52.0, 197.0, 57.0)
HDD = (96.0, 197.6, 52.0, 198.0, 45.0, 86.0)
SCREWS = [
    (-65.5, 242),
    (75.4, 211),
    (223.7, 169.6),
    (-200.3, 152),
    (228.5, 38),
    (91, 27.3),
    (-68.9, 26.7),
    (-228.5, 38),
]  # as the marks underneath, where the top cover has its posts

STEPS = ["Turn out the screws underneath", "Lift off the narrow lid with the hard disk", "Swing the top cover up and stand it behind", "Unscrew the two disk drives", "Lift out the power supply", "Pull off the two memory boards", "Take out the VME housing", "Lift out the main board", "Draw the chips"]  # fmt: skip
LIFT = 62.0


def quad_pads(x, d, n, pitch, body):
    out = []
    for i in range(n):
        a = (i - (n - 1) / 2) * pitch
        r = body / 2 + 0.6
        out += [(x + a, d - r), (x + a, d + r), (x - r, d + a), (x + r, d + a)]
    return out


def dip_pads(x, d, pins, wide):
    n = pins // 2
    return [(x + (i - (n - 1) / 2) * 2.54, d + s * wide / 2) for s in (-1, 1) for i in range(n)]


def through_pads():
    """Every hole with solder in it."""
    out = [p for _, x, d, n, w, *_ in (*CHIPS, *RAM) for p in dip_pads(x, d, n, w)]
    out += [p for x, d in WHITE for p in dip_pads(x, d, 16, 7.62)]
    for x, d, along, *_, span in AXIAL:
        out += [(x + s * span / 2 * (1 - along), d + s * span / 2 * along) for s in (-1, 1)]
    for x, d, ln, _ in PACKS:
        n = round(ln / 2.54)
        out += [(x + (i - (n - 1) / 2) * 2.54, d) for i in range(n)]
    for x, d in DIN96.values():
        out += [(x + (i - 15.5) * 2.54, d + (j - 1) * 2.54) for i in range(32) for j in range(3)]
    for x, d, c, r in HEADERS:
        out += [(x + (j - (c - 1) / 2) * 2.54, d + (i - (r - 1) / 2) * 2.54) for i in range(r) for j in range(c)]
    return [p for p in out if X0 + 1 < p[0] < X1 - 1 and 1 < p[1] < DEEP - 1]


def ring(r, n, x=0.0, y=0.0):
    return [(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n)) for i in range(n)]
