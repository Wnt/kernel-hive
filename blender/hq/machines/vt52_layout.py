"""Places on the circuit boards of the VT52 and of the big parts inside its housing, in millimetres.

Read off the print set MP00035 (RUT, monitor and keyboard boards) and off the photograph of the open underside (DP board,
which has no drawing).  A board's table runs from the upper left corner of its component side, y down.
Sources and estimates: vt52.sources.md, "Inside".
"""

import math

BW = 457.2  # 18 inches: all four boards
HALF = BW / 2

# --- RUT board: ROM, UART and timing.  Hangs flat, components down, its front edge at the top of the drawing -----------
RUT_D, RUT_Y, LOGIC_Z = 268.7, 30.0, 62.0
_K = 4.354


def _r(px, py):
    return (px - 652) / _K, (py - 285) / _K


# x, y, pins, row spacing
RUT = [(*_r(x, y), n, 15.24 if n == 40 else 7.62) for x, y, n in (
    (760, 475, 16), (943, 434, 14), (1077, 438, 16), (1211, 432, 14), (1321, 420, 14), (1461, 425, 16), (1789, 418, 14), (1934, 417, 14),
    (2033, 416, 14), (2140, 432, 14), (2249, 432, 14), (2356, 426, 16), (2488, 470, 16),
    (760, 673, 16), (1043, 671, 16), (1333, 670, 16), (1472, 669, 16), (1756, 668, 16), (2488, 587, 14), (2489, 720, 14),
    (1000, 899, 14), (1141, 920, 14), (1296, 914, 14), (1510, 946, 14), (2270, 832, 14), (2390, 843, 14), (2489, 876, 14), (1791, 1044, 14),
    (1914, 1055, 14), (2035, 1032, 14), (2126, 1009, 14), (2325, 1037, 14),
    (811, 1194, 40), (968, 1198, 14), (969, 1310, 14), (1086, 1270, 16), (1215, 1270, 16), (1347, 1268, 16), (1480, 1279, 16), (1842, 1177, 14),
    (2277, 1297, 14))]  # fmt: skip
RUT_EMPTY = [
    _r(x, y) for x, y in ((900, 673), (1190, 671), (1612, 668), (1902, 667))
]  # bare holes in the photographed machine
ROTARY = [_r(2152, 655), _r(2346, 655)]
SLIDES = [_r(787, 878), _r(862, 878)]
PLUG_KEYS = _r(2207, 1242)  # 1 x 11, for the lead of the keyboard
CARD_EIA = _r(1810, 1242)  # middle of the interface card, 6 x 2 in
CRYSTAL = (228.6 + 12, 232.0)
SEAM_RUT = ((772, 1668, 5), (1812, 2168, 2))  # white edge connectors: drawing's x from and to, blocks
SEAM_X = [(_r(a, 0)[0], _r(b, 0)[0], n) for a, b, n in SEAM_RUT]

# --- DP board: data paths, memory and decoders.  Behind the RUT board, the same way up ---------------------------------
DP_D, DP_Y = 306.0, 299.4


def _d(u, v):
    """Point of the 2576 px photograph."""
    return HALF + (668.6 - v) / 2.205, (u - 1165) / 2.205


def _d1(px, py):
    return _d(1133.4 + 0.3215 * px, 173.9 + 0.3215 * py)


def _d2(px, py):
    return _d(1133.4 + 0.3294 * px, 652 + 0.3294 * py)


DP = [(*_d1(x, y), 14, 7.62) for x, y in (
    (640, 625), (362, 767), (685, 792), (830, 835), (1448, 415), (1712, 380), (1490, 235), (1705, 130), (1410, 578), (1822, 610), (1855, 752),
    (1477, 826), (1853, 880), (1884, 1066), (1925, 1190), (1558, 1258), (1185, 1440), (1910, 1505), (518, 120), (715, 115))]  # fmt: skip
DP += [(*_d2(x, y), 16, 7.62) for x, y in (
    (673, 163), (926, 170), (1103, 165), (1350, 218), (1565, 217), (1848, 220), (1877, 443), (690, 503), (898, 503), (1216, 567), (1395, 585),
    (1660, 607), (1908, 612), (1894, 810))]  # fmt: skip
DP.append((*_d1(668, 420), 24, 15.24))
MEMORY = [(*_d2(x, y), 16, 7.62) for x, y in (
    (562, 984), (744, 957), (928, 960), (1111, 962), (1295, 965), (1482, 967), (1670, 970),
    (562, 1262), (744, 1264), (925, 1268), (1107, 1270), (1290, 1272), (1476, 1276), (1661, 1278))]  # fmt: skip
EDGE_DP = (348.6, 425.4, 10.0)  # free white edge connector beside the seam: from, to, y
CARD_CHAR = _d1(1018, 790)  # middle of the character generator card
HEADER_DP = _d2(381, 1265)
SILVER_DP = _d2(1968, 1392)
SHIELD_DP = _d1(2060, 200)
NUTS = [_d1(1455, 1467), _d1(2048, 1468), _d2(1405, 1490), _d2(1905, 1500)]
LEADS_DP = (_d1(0, 440)[0], _d2(0, 1100)[0])  # two bundles leave the rear edge here

# --- monitor and power supply board.  Stands behind the tube, components to the rear ------------------------------------
MH, MON_Y, MON_TOP = 203.2, 592.0, 304.0


def _m(px, py):
    return (px - 389) / 3.053, (py - 393) / 3.209


# body lying up the board or along it: x, y, length, radius, lead span, colour, upright
MON_BIG = [(*_m(x, y), ln, r, span, c, up) for x, y, ln, r, span, c, up in (
    (632, 548, 40, 6.5, 52, "captop", 0), (625, 703, 38, 5.6, 50, "captop", 0), (806, 722, 37, 5.2, 48, "captop", 0),
    (1540, 812, 87, 11.5, 98, "captop", 0), (1228, 800, 38, 5.6, 52, "captop", 1), (620, 790, 32, 5.6, 44, "captop", 1),
    (533, 780, 16, 4.0, 24, "captop", 1), (1722, 800, 15, 4.0, 40, "darkblue", 1), (1690, 470, 18, 3.6, 26, "darkblue", 1),
    (1420, 570, 15, 3.6, 24, "darkblue", 1))]  # fmt: skip
MON_DROPS = [(*_m(x, y), c) for x, y, c in (
    (584, 640, "darkblue"), (628, 640, "darkblue"), (676, 640, "orange"), (720, 640, "orange"), (760, 640, "orange"), (915, 640, "orange"),
    (956, 640, "orange"), (430, 478, "darkblue"), (980, 480, "darkblue"), (816, 832, "redbrown"))]  # fmt: skip
MON_WATT = [(*_m(x, y), up) for x, y, up in (  # two-watt resistors with their rings
    (560, 490, 1), (640, 495, 1), (910, 455, 1), (1540, 440, 1), (1565, 440, 1), (1590, 440, 1), (1625, 520, 1), (1650, 520, 1), (1537, 650, 1),
    (1485, 645, 1), (565, 830, 1), (590, 830, 1))]  # fmt: skip
MON_RES = [_m(x, y) for x, y in (
    (440, 600), (425, 605), (450, 635), (418, 668), (432, 668), (453, 668), (470, 668), (484, 668), (503, 668), (518, 668), (530, 610), (490, 545),
    (506, 545), (520, 545), (560, 750), (572, 750), (585, 750), (481, 800), (495, 800), (518, 800), (433, 860), (446, 860), (459, 860), (472, 860),
    (433, 908), (447, 908), (466, 908), (535, 908), (548, 908), (618, 935), (632, 935), (775, 440), (820, 440), (848, 455), (877, 455), (890, 455),
    (826, 515), (838, 515), (846, 630), (862, 630), (880, 630), (843, 690), (862, 690), (1232, 690), (1244, 690), (1258, 690), (1272, 690), (1297, 690),
    (1318, 690), (1330, 690), (1350, 690), (1280, 645), (1313, 640), (1368, 640), (1435, 455), (1450, 455), (1470, 455), (1430, 500), (1442, 500),
    (1455, 500), (1535, 500), (1447, 560), (1497, 560), (1530, 560), (1570, 620), (1588, 620), (1568, 670), (1580, 670), (1592, 670), (1508, 730),
    (1577, 730), (1618, 745), (1645, 755), (1660, 755), (1672, 755), (1205, 880), (1510, 455), (1655, 440))]  # fmt: skip
MON_DIPS = [
    (*_m(x, y), n) for x, y, n in ((510, 592, 8), (505, 867, 14), (1493, 485, 8), (1617, 657, 8), (1343, 640, 8))
]
MON_CANS = [_m(x, y) for x, y in ((512, 492), (793, 460), (795, 510), (862, 512), (448, 800), (565, 795), (625, 872), (1260, 648), (1378, 682),
                                  (1542, 730), (1594, 752), (1632, 440))]  # fmt: skip
MON_WIRES = [(*_m(x, a), _m(x, b)[1]) for x, a, b in (  # blue wires laid straight up the board
    (1322, 572, 905), (1338, 680, 990), (1354, 742, 990), (1407, 558, 740), (1487, 780, 1000), (1312, 742, 905))]  # fmt: skip
MON_LUGS = [_m(x, y) for x, y in ((1710, 455), (1710, 537), (1710, 615), (1710, 690))]  # rectifiers on long leads
SLIDER = (*_m(610, 433), 75.0, 15.5)
TRIM = [(*_m(437, 738), "trimred"), (*_m(495, 738), "lilac")]
COIL = _m(711, 800)
HV = _m(855, 960)
OUTPUT = _m(888, 820)
YELLOW = _m(850, 560)
GREY = _m(920, 545)
PLUGS_MON = (_m(608, 1021)[0], _m(1562, 1021)[0])
CAP_HOLES = [_m(x, y) for x, y in ((1665, 905), (1702, 945), (1520, 905))]
BLOCK = (339.0, 150.0)  # black terminal block under the large capacitor
SINK = 22.0  # half the width of the heat sink's web; its flanges reach 28 further

# --- keyboard board.  On the slope under the keys; x of the machine, q up the slope from the top key row -----------------
KEY_OUT = [(-246.3, 51.0), (-208.8, 51.0), (-208.8, 96.0), (6.6, 96.0), (6.6, 63.5), (21.8, 63.5), (21.8, 48.0), (37.7, 48.0), (37.7, 96.0),
           (210.8, 96.0), (210.8, -105.0), (24.9, -105.0), (24.9, -86.0), (8.6, -86.0), (8.6, -105.0), (-218.0, -105.0), (-218.0, -83.0),
           (-246.3, -83.0)]  # fmt: skip


def _q(px, py):
    return -215 + (px - 672) / 4.535, (672 - py) / 4.535


KEY_CHIPS = [(*_q(x, y), n, w) for x, y, n, w in (
    (812, 265, 14, 7.62), (915, 283, 14, 7.62), (1031, 290, 14, 7.62), (1170, 280, 14, 7.62), (1357, 305, 14, 7.62), (1505, 306, 14, 7.62),
    (1368, 399, 14, 7.62), (2368, 590, 14, 7.62), (1870, 1063, 14, 7.62), (2476, 1035, 14, 7.62), (2095, 318, 24, 15.24), (2042, 417, 16, 7.62),
    (2347, 352, 16, 7.62), (2358, 479, 16, 7.62))]  # fmt: skip
KEY_CAP = _q(2420, 255)
KEY_LEAD = (199.0, 78.0)
KEY_X0, KEY_Q1 = -246.3, 96.0
KEY_W, KEY_H = 457.1, 201.0
KEY_ROW, KEY_DROP = 107.0, 10.65
TILT = math.atan(0.2361)

# --- big parts ----------------------------------------------------------------------------------------------------------
CAP_WHITE = (-118.0, 505.0, 584.0, 18.5)  # x, y from and to, radius
CAP_BLUE = (-180.0, 465.0, 577.0, 26.5)
CAP_Z = 133.0
BAY = [(64, 292), (255, 292), (255, 588), (90, 588), (90, 362), (64, 362)]  # floor of the copier's bay
BAY_Z, DECK_Z = 109.0, 203.0


def jumpers(chips, w, d, n, seed, keep=(), pitch=2.54):
    """Groups of bare wire bridges, all running the way of the chips; none under a chip or another part."""
    import random

    r = random.Random(seed)
    shut = [(x, y, (wd + 4) / 2, (p * 1.27 + 4) / 2) for x, y, p, wd in chips] + [(x, y, a, b) for x, y, a, b in keep]
    out, tries = [], 0
    while len(out) < n and tries < 40000:
        tries += 1
        ln, rows = r.choice((10.2, 12.7, 12.7, 15.2, 20.3)), r.choice((2, 3, 5, 7, 8, 10))
        x, y = 6 + r.randrange(int((w - 12) / pitch)) * pitch, 6 + r.randrange(int((d - 12 - ln) / pitch)) * pitch
        for i in range(rows):
            xx, yy = x + i * pitch, y + r.choice((0, 0, 0, pitch))
            if xx > w - 6 or yy + ln > d - 5:
                continue
            if any(abs(xx - a) < p + 1 and yy - 1 < b + q and yy + ln + 1 > b - q for a, b, p, q in shut):
                continue
            out.append((xx, yy, yy + ln))
            shut.append((xx, yy + ln / 2, 0.6, ln / 2 + 0.6))
    return out


def discs(chips, w, d, every=2):
    """Terracotta disc capacitors at the ends of the chips."""
    out = []
    for i, (x, y, p, _) in enumerate(chips):
        if i % every:
            continue
        s = -1 if y > 20 else 1
        q = (x + (3 if i % 3 else -3), y + s * (p * 1.27 + 4.2))
        if (
            5 < q[0] < w - 5
            and 5 < q[1] < d - 5
            and all(abs(q[0] - a) > 8 or abs(q[1] - b) > n * 1.27 + 3 for a, b, n, _ in chips)
        ):
            out.append(q)
    return out
