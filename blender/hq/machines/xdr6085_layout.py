"""Places inside the Xerox 6085 processor: chips on the four boards, backplane, cage, fan tray, drives.

Frame of xdr6085_unit. A card is described as seen from its component side, which faces the power supply (-x):
u millimetres from the rear edge towards the front, v from the lower edge up. Chips: (u, v, pins, row spacing in
tenths of an inch, "v" or "u" for the long axis, look, socketed). Sources and classes: xdr6085.sources.md, "Inside".
"""

from machines import xdr6085_rear as rear

CARD = (276.9, 406.4)  # 10.9 x 16 inches
Y_REAR, Z_LOW = 291.0, 62.5  # where u = 0 and v = 0 lie
BOARD_X = 5.0  # component face, from the middle of the card's plate

# --- the I/O processor, read off three service drawings ----------------------------------------------------------------
# each table keeps the pixels of its drawing: (x, y, pins, spacing, look, socketed)
_A = [
    (235, 325, 14, 3, "ttl", 0), (398, 160, 20, 3, "net2", 1), (470, 216, 48, 6, "i82586", 1), (536, 135, 20, 3, "als373", 0), (536, 275, 20, 3, "als373", 0),
    (536, 417, 20, 3, "als245", 0), (613, 166, 28, 6, "eprom", 2), (692, 166, 28, 6, "eprom2", 1), (613, 354, 28, 6, "eprom", 2), (692, 354, 28, 6, "eprom2", 1),
    (290, 437, 14, 3, "ttl", 0), (345, 418, 16, 3, "ls", 0), (410, 430, 16, 3, "pale", 0), (482, 432, 20, 3, "als244", 0), (290, 555, 14, 3, "ttl2", 0), (345, 548, 20, 3, "pal", 1),
    (420, 621, 40, 6, "fdc", 1), (492, 552, 14, 3, "ttl", 0), (545, 552, 20, 3, "als373", 0), (290, 680, 14, 3, "ttl2", 0), (334, 692, 14, 3, "ttl", 0), (492, 680, 20, 3, "als245", 0),
    (547, 684, 14, 3, "ls", 0), (617, 703, 16, 3, "pal", 1), (736, 714, 20, 3, "als374", 0),
]  # fmt: skip
_B = [
    (1020, 257, 8, 3, "ls", 0), (1020, 336, 14, 3, "ttl", 0), (1070, 250, 14, 3, "ttl2", 0), (1117, 262, 16, 3, "ls", 0), (1104, 398, 24, 6, "pio", 0), (1183, 140, 28, 6, "pic", 0),
    (1183, 322, 28, 6, "uart", 0), (1183, 504, 28, 6, "uart", 0), (1183, 700, 32, 6, "pale", 0), (1107, 148, 8, 3, "eeprom", 2), (1070, 545, 16, 3, "ls", 0), (1118, 543, 14, 3, "ttl", 0),
    (1068, 702, 14, 3, "ttl2", 0), (1116, 705, 14, 3, "ttl", 0), (1251, 90, 14, 3, "ttl", 0), (1251, 208, 20, 3, "als244", 0), (1251, 346, 14, 3, "ttl2", 0), (1251, 459, 16, 3, "ls", 0),
    (1251, 582, 16, 3, "ls", 0), (1251, 708, 20, 3, "als245", 0), (1300, 94, 20, 3, "als374", 0), (1302, 221, 20, 3, "als374", 0), (1304, 489, 20, 3, "als373", 0), (1302, 630, 18, 3, "ram", 0),
    (1302, 748, 14, 3, "ttl", 0), (1353, 92, 18, 3, "ram", 0), (1353, 232, 20, 3, "als245", 0), (1353, 366, 20, 3, "als245", 0), (1355, 503, 20, 3, "als373", 0), (1360, 633, 18, 3, "idprom", 2),
    (1358, 740, 14, 3, "ttl2", 0), (1402, 92, 18, 3, "ram", 0), (1405, 229, 20, 3, "als244", 0), (1405, 364, 20, 3, "als244", 0), (1407, 500, 20, 3, "als374", 0), (1411, 634, 16, 3, "ls", 0),
    (1411, 745, 16, 3, "ls", 0), (1455, 219, 16, 3, "ls", 0), (1492, 385, 24, 6, "prom", 1), (1465, 523, 14, 3, "ttl", 0), (1463, 633, 20, 3, "als374", 0), (1463, 745, 14, 3, "ttl2", 0),
    (1503, 80, 16, 3, "ls", 0), (1506, 194, 14, 3, "ttl", 0), (1516, 529, 16, 3, "ls", 0), (1516, 674, 16, 3, "ls", 0),
]  # fmt: skip
_C = [
    (1728, 80, 16, 3, "ls", 0), (1783, 80, 16, 3, "ls", 0), (1833, 80, 16, 3, "ls", 0), (1894, 57, 14, 3, "ttl", 0), (1943, 92, 20, 3, "als374", 0), (2000, 80, 16, 3, "ls", 0),
    (2054, 60, 14, 3, "ttl", 0), (2109, 60, 14, 3, "ttl2", 0), (2165, 62, 14, 3, "ttl", 0), (1728, 197, 16, 3, "ls", 0), (1783, 197, 16, 3, "ls", 0), (1833, 197, 16, 3, "ls", 0),
    (1893, 143, 16, 3, "ls", 0), (1945, 222, 16, 3, "ls", 0), (1998, 201, 16, 3, "ls", 0), (2057, 188, 16, 3, "ls", 0), (2109, 183, 16, 3, "ls", 0), (2168, 180, 20, 3, "als244", 0),
    (2221, 156, 16, 3, "ls", 0), (2278, 131, 20, 3, "als245", 0), (1889, 308, 16, 3, "ls", 0), (1737, 401, 16, 3, "ls", 0), (1783, 404, 20, 3, "als373", 0), (1833, 404, 20, 3, "als373", 0),
    (1890, 443, 16, 3, "ls", 0), (1953, 380, 22, 4, "am2910", 0), (1953, 552, 22, 4, "am2910", 0), (2042, 359, 24, 6, "prom", 1), (2042, 555, 24, 6, "prom", 1),
    (2153, 447, 40, 9, "rdc", 1), (2266, 328, 24, 6, "prom", 1), (1714, 547, 24, 6, "uart", 0), (1785, 565, 20, 3, "als374", 0), (1838, 563, 20, 3, "als374", 0), (1890, 578, 16, 3, "ls", 0),
]  # fmt: skip


def _a(x, y):
    return (x - 217) / 4.55, 406.4 - (y - 60) / 4.55


def _b(x, y):
    return (x - 1000) / 4.55, 232 - (y - 122) / 4.55


def _c(x, y):
    return 276.9 - (2355 - x) / 5.5, (683 - y) / 5.5


def grid(us, vs, pins, axis, looks, spacing=3, sock=0, skip=()):
    """Even rows of chips; the looks go round in turn."""
    out = []
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            if not any(a <= u <= b and c <= v <= d for a, b, c, d in skip):
                look = looks[(i * 3 + j * 5 + i * j) % len(looks)]
                out.append((u, v, {"ttl": 14, "ttl2": 14, "ls": 16}.get(look, pins), spacing, axis, look, sock))
    return out


def steps(a, d, n):
    return [a + d * i for i in range(n)]


LOGIC = ("ls", "als244", "ttl", "als374", "als373", "ttl2", "als245")
IOP = [(*f(x, y), n, s, "v", look, k) for f, t in ((_a, _A), (_b, _B), (_c, _C)) for x, y, n, s, look, k in t]
# what the drawings leave out: the middle of the upper front half and the lower rear corner
IOP += grid(steps(137, 11.3, 12), steps(392, -29.5, 9), 20, "v", LOGIC)
IOP += grid(steps(38, 11.3, 8), (64, 36), 20, "v", LOGIC) + grid((128, 139.3), (100, 71, 42), 16, "v", LOGIC)
CANS = [(*_a(373, 308), 10, 17.5), (*_a(676, 711), 10, 17.5), (*_b(1030, 428), 10, 19)]  # oscillators: u, v, w, h
SWITCH = [(*_a(295, 312), 6, 19), (*_b(1453, 86), 6, 19), (*_b(1302, 362), 7, 21)]  # white parts
LCC = (*_a(660, 543), 21.0, 32.0)  # square chip carrier with a clamp at each side
SIP = [
    (*_a(422, 300), 28),
    (*_a(263, 460), 24),
    (*_a(744, 148), 28),
    (*_a(744, 370), 28),
    (*_b(1063, 122), 24),
    (*_c(2242, 572), 24),
]
ELCO = [(*_b(1107, 94), 8.4), (*_c(2113, 632), 7.0)]
RES = [(*_a(313, 140 + 11.7 * i), "u") for i in range(8)] + [
    (*_a(x, y), "u") for x, y in ((250, 763), (250, 775), (330, 747), (330, 760), (330, 773))
]
RES += [(*_c(2279, 481), "v"), (*_c(2283, 584), "v"), (*_b(1105, 638), "u")]
CAPS = [(*_a(x, y), "u") for x, y in ((298, 243), (298, 257), (384, 235), (384, 250), (290, 380), (290, 503), (290, 622), (337, 635), (283, 741), (535, 204), (531, 484), (546, 628), (404, 750), (491, 750), (591, 256), (672, 256), (591, 446), (672, 446), (736, 449), (615, 640), (672, 645))]  # fmt: skip
CAPS += [(*_b(x, y), "u") for x, y in ((1107, 185), (1171, 231), (1065, 310), (1253, 288), (1301, 296), (1355, 158), (1401, 156), (1451, 143), (1455, 289), (1167, 413), (1081, 489), (1167, 593), (1118, 603), (1068, 616), (1305, 562), (1357, 573))]  # fmt: skip
CAPS += [(*_c(x, y), "u") for x, y in ((1893, 216), (2005, 143), (2054, 123), (2110, 117), (2221, 89), (2279, 226), (2104, 272), (2155, 276), (1889, 378), (1947, 465), (2018, 465), (2243, 431), (1779, 478), (1830, 478), (1889, 512), (1717, 643), (1781, 641), (1834, 637), (1944, 636), (2018, 655))]  # fmt: skip
CHOKES = [(*_a(297, 84), 10), (*_a(388, 84), 11), (*_a(311, 105), 10)]

# --- memory board: five rows of eighteen in the drawing, the resistors and the drivers above them ----------------------
ROWS = steps(17, 24.4, 5)
MEB = grid(ROWS, steps(165, 11, 18), 16, "u", ("dram", "dram2"), sock=1)
MEB += [
    (u, v, 18, 3, "u", "als244", 0)
    for u, v in ((24, 380), (53, 380), (77, 380), (102, 380), (53, 392), (77, 392), (102, 392))
]
MEB += grid(steps(160, 28.6, 4), steps(20, 26.5, 15), 20, "u", LOGIC, skip=[(150, 215, 250, 300)])
MEB += grid(steps(24, 28.6, 4), steps(20, 26.5, 5), 20, "u", LOGIC)
MEB_RES = [(4 + 2.55 * i, 364, "v") for i in range(49)] + [(u + d, 153, "v") for u in ROWS for d in (-5, 0, 5)]
MEB_CAPS = [(u, v + 5.5, "u1") for u in ROWS for v in steps(165, 11, 18)]

# --- processor board: rows of six and one, 14.7 mm apart, 34 mm along; two gate arrays lower down (places a guess) -----
PLA = (102, 206, 60, 150)
_V = steps(376, -34, 11)
MPB = []
for _i in range(17):
    _u = 18 + 14.7 * _i
    for _j, _v in enumerate(_V):
        if PLA[0] <= _u <= PLA[1] and PLA[2] <= _v <= PLA[3]:
            continue
        if _i < 2:  # writable control store in sockets, one plain chip at the end of the row
            MPB.append((_u, _v, 20, 3, "v", "store", 1) if _j < 6 else (_u, _v, 14 if _i else 16, 3, "v", "ttl", 0))
        else:
            MPB.append((_u, _v, 20, 3, "v", ("als374", "as244", "als245", "as373", "ls")[(_i * 2 + _j) % 5], 0))
MPB_ALU = [(*p, 40, 6, "v", "am2901", 0) for p in ((120, 128), (142, 128), (164, 128), (186, 128))]
MPB_ARRAYS = [(126, 80, 29), (176, 80, 29)]  # u, v, side
MPB_CAPS = [
    (18 + 14.7 * i, v - 17, "u")
    for i in range(17)
    for v in _V
    if not (PLA[0] <= 18 + 14.7 * i <= PLA[1] and PLA[2] <= v - 17 <= PLA[3])
]

# --- display and memory board: no drawing; numbers of chips from the schematics, places a guess --------------------------
DCM = grid(steps(60, 24.4, 6), steps(30, 14.5, 9), 16, "u", ("dram", "dram2"))
DCM += grid(steps(216, 26, 2), steps(30, 14.5, 9), 20, "u", LOGIC) + grid(
    steps(24, 26, 9), steps(172, 14, 4), 20, "u", LOGIC
)
DCM += grid(steps(24, 26, 9), steps(332, 14, 5), 20, "u", LOGIC, skip=[(0, 60, 340, 406)])
DCM_ARRAYS = [(60, 284, 34), (120, 284, 29), (180, 284, 29)]
DCM_CAPS = [(u, v + 7.2, "u1") for u in steps(60, 24.4, 6) for v in steps(30, 14.5, 9)]
DCM_CAN = [(30, 375, 13, 20.5), (30, 350, 13, 20.5)]

# --- backplane, behind the front cover: rows of pins of the sockets on its other side -----------------------------------
SLOT = [rear.card_x(i) for i in range(1, 6)]
BP_Y = (8.4, 10.8)
BP = (-113.0, 113.0, 45.0, 503.0)
BP_CUT = (-12.0, 452.0)  # the corner the switch module needs: x < , z >
J_UP = (376.0, 55)  # middle height, pins in a row
J_LOW, J_C5 = (116.0, 32), (438.0, 32)
J_SUPPLY, J_DISK, J_FAN = (-69.0, 345.0, 32), (-81.0, 190.0, 32), ((-88.0, 78.0), (-57.0, 78.0))
CONN_X = -2.0  # row of pins against the component face of a card
BP_SCREWS = [(10, 494), (97, 494), (-106, 346), (-90, 276), (-56, 276), (107, 278), (-97, 55), (107, 55)]
BP_STAYS = (38, 276)
BAR = (270.0, 284.0)
SHIELD_Y = (4.0, 4.8)
SHIELD_HOLES = [(50, 448), (-66, 392), (66, 392), (-66, 268), (66, 268), (-66, 150), (66, 150)]

# --- cage, supply, disk, fan tray --------------------------------------------------------------------------------------------
SIDE_X, WALL = 113.0, -14.4
CAGE = (11.2, 281.0, 58.0, 470.0)  # y front and rear, z floor and deck
SHELF = 278.0
PSU = (-108.0, -48.6, 24.0, 255.0, 281.5, 503.0)
DISK = (-100.0, -58.6, 50.0, 253.0, 98.0, 244.0)  # 5 1/4-inch half-height drive standing on its side
ADAPT = (-77.0, 17.5, 44.0, 105.0, 260.0)  # board: x of its face, y0, y1, z0, z1
TRAY = (-111.0, 111.0, 18.0, 283.0, 17.5, 55.0)
FANS = [(-48.0, 141.0), (53.0, 90.0), (53.0, 205.0)]
FAN = 92.0
