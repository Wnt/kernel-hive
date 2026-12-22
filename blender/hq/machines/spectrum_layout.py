"""ZX Spectrum 48K, main board Issue 4B: where everything on it sits. Plain data, no geometry.

SCALED  from a straight photo from above (muut-lahteet-2026-12-22/spectrum/sisus-48k-01, board marked SRC168, 1983 ISSUE 4B),
        squared up so that 10 px = 1 mm and the rear left corner is 0, 0; y runs to the front. The scale is that of the
        2.54 mm edge contacts: board 214.4 x 129.6 mm. The camera was about 180 mm above, so the tops of tall parts stand
        up to 10 % too far out: chips, connectors and cans are placed by their pads or corrected for their height.
        Heat sink: corners solved from two photos of an Issue 4A board (960304713238/01 and /04), about 3 mm.
"""

W, H = 2144, 1296
REAR = 138.9  # y of the board's rear edge in the case: the screws of the case then pass through the holes of the board
ZB, THICK = 6.6, 1.6  # top of the board, as in the slot of the closed model


def X(px):
    return px / 10 - W / 20


def Y(py):
    return REAR - py / 10


# part, reference, x, y, pins, wide, lift of the socket, lines printed on it
_NEC, _TI = ("NEC  IRELAND", "D416C-3"), ("TMS4532-15NL3", "P8428")
CHIPS = [
    ("ic_ula", "IC1", 756, 633, 40, 1, 3.6, ("FERRANTI", "ULA 6C001E-7", "8445")),
    ("ic_cpu", "IC2", 1485, 398, 40, 1, 0, ("Z8400APS", "Z80A CPU", "8438")),
    ("ic_rom", "IC5", 1712, 321, 28, 1, 0, ("CN62545N", "SBB23128P/VA", "© SINCLAIR", "8449")),
    *(("ram_lower", f"IC{13 - i}", 99 + 103 * i, 1074, 16, 0, 0, _NEC) for i in range(8)),
    *(("ram_upper", f"IC{22 - i}", 1214 + 102.7 * i, 791, 16, 0, 0, _TI) for i in range(4)),
    *(("ram_upper", f"IC{18 - i}", 1166 + 103.7 * i, 1074, 16, 0, 0, _TI) for i in range(4)),
    *(("mainboard", r, x, y, n, 0, 0, t) for r, x, y, n, t in (
        ("IC3", 983, 248, 16, ("PC74HCT157P", "HSH8436 BY")), ("IC4", 1135, 246, 16, ("PC74HCT157P", "HSH8436 BY")),
        ("IC26", 1288, 246, 16, ("PC74HCT157P", "HSH8436 BY")), ("IC25", 1003, 501, 16, ("PC74HCT157P", "HSH8436 BY")),
        ("IC24", 1134, 485, 14, ("SN74LS00N", "RQ8435M")), ("IC23", 1290, 485, 14, ("MALAYSIA 428BR", "SN74LS32N")),
        ("IC14", 300, 507, 16, ("ENGLAND 436A", "SN94459N")))),
]  # fmt: skip


def _col(x, *rows):
    return [(kind, x, y) for kind, ys in rows for y in ys]


# lying across the board: kind (a strip of spectrum_inart.STRIPS), x, y; leads 12.7 mm apart
ACROSS = [
    *_col(99, ("pink", (333,))), *_col(238, ("grey", (333,))),
    *_col(173, ("orange", (410, 563, 717, 770, 793, 821)), ("red", (437, 590, 615, 640)), ("violet", (461,)), ("cap", (489,)), ("pink", (666,)), ("green5", (691,)), ("blue", (743,))),
    *_col(408, ("red", (333,)), ("green", (359, 411)), ("pink", (385,))),
    *_col(427, ("red", (433, 563, 589, 640, 693, 839)), ("grey", (460, 485)), ("pink", (512, 866)), ("green", (613, 666, 813))),
    *_col(587, ("red", (475, 666)), ("violet", (590,)), ("green", (617,)), ("orange", (641, 846)), ("pink", (691,)), ("cap", (717, 743, 770, 798, 823))),
    *_col(753, ("cap", (143,)), ("green", (168,)), ("orange", (195, 218, 247, 269, 297, 323, 345))),
    *_col(922, ("violet", (688, 715, 738, 766, 791, 820, 843, 867)), ("red", (895, 919))),
    *_col(1081, ("red", (703, 727, 751, 779, 800, 827))),
    *_col(1023, ("green", (985, 1011)), ("red", (1037, 1061))),
    *[("pink", x, 941) for x in (125, 327, 537, 742)], *[("pink", x, 925) for x in (1102, 1259, 1412, 1569)],
    *[("drop", x, 1221) for x in (213, 430, 637, 840)], *[("pink", x, 1215) for x in (1172, 1322, 1475)],
    ("pink", 1267, 114), ("pink", 1767, 114),
    *_col(1742, ("orange", (531, 557, 581)), ("yellow", (608,)), ("diode", (631, 658, 683, 709, 735, 761, 787, 813))),
    *_col(1895, ("green", (562,)), ("green5", (611,)), ("diode", (638, 663)), ("red", (753,))),
    *_col(2049, ("pink", (535,)), ("green5", (560,)), ("cap", (587,)), ("red", (613,)), ("grey", (638, 665))), ("bluediode", 2055, 753),
    ("black", 1742, 936), ("black", 1899, 936), *_col(1745, ("violet", (986, 1013)), ("diode", (1038,))), ("blue", 1905, 996),
]  # fmt: skip
ALONG = [
    ("red", 510, 183),
    ("blue", 533, 183),
    ("cap", 555, 183),
    ("pink", 585, 183),
    ("diode", 613, 183),
    ("orange", 635, 183),
    ("cap", 660, 183),
]
POWER_R = (877, 243)  # the thick brown resistor R24
# electrolytic capacitors: x, y, lying along y, diameter, length; then which of them have a black sleeve instead of an indigo one
CANS = [(1932, 419, 0, 6.3, 13), (1932, 483, 0, 6.3, 13), (1932, 713, 0, 6.3, 13), (1925, 803, 0, 6.3, 13), (1682, 1218, 0, 6.3, 13),
        (1003, 1118, 0, 7.6, 15), (1000, 1198, 0, 7.6, 15), (881, 527, 1, 6.3, 12), (1620, 779, 1, 6.3, 12), (1592, 1068, 1, 6.3, 12),
        (56, 580, 1, 6.3, 12), (54, 808, 1, 6.3, 12)]  # fmt: skip
BLACK_CANS = (2, 5, 6, 8, 9)
TRANSISTORS = [("TR1", 107, 367), ("TR2", 199, 369), ("TR3", 360, 527), ("TR8", 545, 530), ("TR9", 622, 530), ("TR6", 1213, 232), ("TR7", 1725, 1082),
               ("TR4", 1990, 868), ("TR5", 2050, 872)]  # fmt: skip
SOCKETS = {"KB1": (372, 743, 5, 19.4), "KB2": (1772, 885, 8, 25.8)}  # x, y, ways, length in mm
CRYSTALS = {"X1": (555, 287), "X2": (597, 384)}
MODULATOR = (83, 475, 8, 310)  # x0, x1, y0, y1 of the can
MOD_H = 17.0
SPEAKER = (1938, 1125)
COIL = (2064, 305)
REGULATOR = (1961, 178)  # the bolt
FINGERS = [1867 - 25.4 * i for i in range(28)]  # contacts of the edge connector from the right
KEYWAY = 1278
HOLES = [(32, 449), (32, 1269), (2112, 449), (2112, 1269), (1052, 39)]  # on the axes of the five case screws
SCREW = (1065, 873)  # the one screw of the board itself
SIDE_HOLE = (2094, 843)
LINKS = [(890, 24), (890, 49), (890, 74), (985, 24), (985, 49), (985, 74)]

# heat sink: outline of the plate, the bend at its right end and the foot under the regulator
SINK = [(632, 15), (1016, 15), (1016, 55), (1027, 74), (1055, 84), (1083, 74), (1094, 55), (1094, 15), (1520, 15), (1520, 30), (1880, 30), (1880, 240),
        (1527, 240), (1527, 345), (1094, 345), (1094, 327), (1020, 327), (1020, 345), (632, 345)]  # fmt: skip
EDGE_PATCH = (300, 507)  # under IC14: colour of the board's sawn edges, kept in the picture of the board
SINK_Z, SHEET = 21.9, 1.4
PADS_FOAM = [(1770, 48), (1770, 212)]


def pads():
    """Every soldered lead: x, y, size."""
    out = []
    for _, _, x, y, n, wide, _, _ in CHIPS:
        w = 76.2 if wide else 38.1
        out += [(x + s * w, y + (i - (n / 2 - 1) / 2) * 25.4, 9) for i in range(n // 2) for s in (-1, 1)]
    out += [(x + s * 63.5, y, 9) for _, x, y in ACROSS for s in (-1, 1)]
    out += [(x, y + s * 63.5, 9) for _, x, y in ALONG for s in (-1, 1)]
    out += [(POWER_R[0], POWER_R[1] + s * 100, 11) for s in (-1, 1)]
    for x, y, turned, _, ln in CANS:
        d = ln * 5 + 33
        out += [(x + s * d * (1 - turned), y + s * d * turned, 11) for s in (-1, 1)]
    out += [(x + d, y, 8) for _, x, y in TRANSISTORS for d in (-13, 0, 13)]
    out += [(x + (i - (n - 1) / 2) * 25.4, y - 18, 9) for x, y, n, _ in SOCKETS.values() for i in range(n)]
    out += [(x + s * d, y, 9) for (x, y), d in ((CRYSTALS["X1"], 25), (CRYSTALS["X2"], 25)) for s in (-1, 1)]
    out += [(2122, 178 + d, 11) for d in (-25.4, 0, 25.4)]
    out += [(x + s * 36, y, 8) for x, y in LINKS for s in (-1, 1)]
    return out


# inside of the top half, from photos 407439101304/05 and 960272239535/14, in mm of the case: (x, y[, radius])
PINMARKS = [
    (-44, 19, 4),
    (0, 19, 4),
    (43.5, 18.5, 4),
    (-47.6, 76.4, 3),
    (-47.6, 87, 3),
    (44.6, 88, 4),
    (-41, 134, 4),
    (42.5, 134, 4),
]
BOSSES = [(-82, 32.7), (-2.7, 31), (76.8, 30.6), (-77.6, 71.8), (2.4, 71), (83.5, 70)]
DOME = (0, 76)
CLIPS = [(-89, 14.6, 1), (89, 14.6, 1), (-89, 92.6, -1), (89, 92.6, -1)]  # x, y, which way the foot points
