"""Where everything sits inside the Power Mac G4 Cube.

Read off four square-on photos of the bare core (Wikimedia Commons, Binarysequence), each straightened on the four corners of
the frame, whose size is known. The logic board was straightened twice, from two sides, and the two agree within 1 mm. The
top plate comes from a photo of the loose plate, straightened on its corners. Frame: that of `g4cube_case`, x to the right as
seen from the rear of a Cube standing on its head, y to the rear, z up from the desk, millimetres.

The boards are drawn as in the photos, with the machine on its head: page x runs along +x, page y along +z.
"""

from machines.indy.layout import Board
from machines.fuel.layout import scatter

FACE = 46.5  # y of the logic board's face
ORG = (-83.5, 73.0)  # x and z of its corner
MAIN = Board((167.0, 149.0), (ORG[0], -ORG[1], FACE))


def page(px, py):
    """Pixels of the straightened photo of the logic board, 9 to the millimetre."""
    return px / 9 - 85 - ORG[0], py / 9 + 66 - ORG[1]


def _p(px, py, w, h, tall, kind, rot=0, *lines):
    return (*page(px, py), w, h, tall, kind, rot, lines)


CHIP = (*page(792, 812), 40.0, 34.6)  # the bridge: green carrier and its lid
PARTS = [
    _p(514, 1090, 7.6, 16, 2.4, "ssop:h", 270, "PI6C", "180V", "Z0032NEC"), _p(532, 810, 7.6, 15.6, 2.4, "ssop:h", 90, "07F587K", "ALVCH16374"), _p(515, 664, 5.4, 10.6, 1.6, "ssop:h", 90, "IMI", "C5002BYB"),
    _p(522, 945, 7.8, 4.6, 1.5, "ssop:v", 180, "CK509"), _p(1272, 1090, 10, 10, 2, "qfp", 270, "MICRONAS", "DAC3550A C2"), _p(637, 312, 14, 14, 1.6, "qfp", 0, "TSB12LV26", "CA-07DVTRT", "F731652A"),
    _p(427, 196, 10, 10, 1.6, "qfp", 180, "LUCENT", "FW802 09"), _p(1180, 795, 9, 10, 4.4, "box:chip", 90, "JM05BY", "LMJ2679", "S-ADJ III"), _p(1255, 953, 10, 9, 4.4, "box:chip", 0, "SC", "EZ1583CM", "0025"),
    _p(575, 180, 4, 8.7, 1.6, "so:h", 0, "?"), _p(672, 183, 4.6, 4, 1.6, "so:v"), _p(880, 527, 4.9, 3.9, 1.6, "so:v", 0, "?"), _p(1370, 1076, 3, 3, 1.4, "box:chip"),
    _p(658, 437, 7.6, 7.6, 5, "box:chip"), _p(1285, 640, 12.4, 12.4, 6, "box:iron", 90, "EE", "285", "0030"), _p(628, 512, 11, 4.2, 3.4, "box:xtal", 0, "14.3180"), _p(1060, 985, 11, 4.2, 3.4, "box:xtal", 0, "D100H0I", "S0154"),
    _p(435, 290, 4.2, 4.2, 3, "box:xtal"), _p(955, 1037, 10.6, 3.2, 2.4, "box:black", 180, "D32.7G0"), _p(1108, 605, 4.3, 7.4, 2.9, "box:tant2"), _p(1165, 603, 4.3, 7.4, 2.9, "box:tant2"), _p(517, 395, 3.4, 2.4, 1.8, "box:tant2"),
    *[_p(x, y, w, h, 2.8, "box:iron", 0 if w > h else 90, "150", "J05") for x, y, w, h in ((555, 1210, 4.3, 7.2), (740, 1132, 7.2, 4.3), (1018, 1215, 4.3, 7.2), (1105, 1105, 7.2, 4.3), (1152, 690, 4.3, 7.2), (680, 126, 7.2, 4.3))],
    _p(585, 70, 4.6, 7.4, 3, "box:coil"), _p(470, 70, 4.6, 7.4, 3, "box:coil"), _p(1140, 530, 5, 4, 3, "box:coil"), _p(710, 50, 8, 5, 3, "box:chip"), _p(526, 60, 5, 5, 2, "so:v", 90, "EE119"), _p(1150, 1290, 5.6, 5.6, 1.8, "box:coil"),
    _p(690, 58, 2.0, 5, 1, "box:coil"), _p(795, 1293, 4.2, 2.6, 1.6, "box:tin"), _p(1395, 1183, 3.6, 2.2, 1.6, "box:tin"), _p(1327, 1280, 1.6, 3.4, 1.2, "box:tant2"),
    *[_p(x, y, 3.2, 1.5, 0.7, "box:blue") for x, y in ((585, 1042), (585, 1086))], _p(1412, 1146, 1.6, 3.2, 0.7, "box:blue"), _p(514, 178, 1.4, 3, 0.7, "box:blue"), _p(524, 208, 1.4, 3, 0.7, "box:blue"),
]  # fmt: skip
CANS = [
    (505, 440, 4.9),
    (590, 430, 3.2),
    (1065, 895, 5.1),
    (1160, 893, 3.2),
    (1328, 765, 3.2),
    (1325, 307, 5),
    (1330, 405, 5),
    (1335, 507, 4.1),
    (515, 292, 3.2),
]  # px, py, radius
SPRINGS = [(793, 593), (1083, 1213), (490, 1213)]  # spring screws of the processor; the first one is golden
RINGS = [(55, 1362), (1478, 1368), (728, 403), (30, 245)]
HOLES = [(880, 590), (702, 1040), (442, 1282)]
GOLD = [(748, 1200, 247, 60), (831, 1246, 82, 32)]
FIELDS = [
    (1022, 710, 24, 195),
    (1063, 710, 24, 195),
    (1203, 1183, 76, 20),
    (1203, 1230, 76, 20),
]  # empty places of connectors
DIMMS = (-73.5, -63.0, -52.5)  # x of the three memory sockets
DIMM = (133.4, 31.0)
DIMM_Z = (78.0, 211.4)
SLOT = (-40.2, 101.0, 190.0)  # x and z of the ivory slot for the riser
INLET = (70.6, 72.6, 131.0)  # x and z of the ivory socket for the converter
RISER_X = -40.2

GFX = Board((82.6, 147.0), (-22.4, -72.0, 71.0))


def _g(px, py, w, h, tall, kind, rot=0, *lines):
    return (px / 9 - 63.9, py / 9 - 8.0, w, h, tall, kind, rot, lines)


GFX_SINK = (815 / 9 - 63.9, 848 / 9 - 8.0, 45.6)
_RAM = ("0018    3-1", "MT 48LC1M16A1", "TG   -7 S E")
GFX_PARTS = [
    *[_g(1122, y, 20.6, 10.2, 1.1, "tsop:v", 0, *_RAM) for y in (704, 846, 984, 1120)], *[_g(x, 1290, 10.2, 20.4, 1.1, "tsop:h", 270, *_RAM) for x in (680, 826, 970, 1118)],
    _g(1090, 335, 14, 11.4, 3, "plcc", 0), _g(645, 457, 4.6, 11.4, 3.2, "box:xtal", 90, "29.4F0C"), _g(957, 520, 4.9, 4, 1.6, "so:v", 180, "431AC"), _g(683, 543, 4, 4.4, 1.6, "so:h", 90, "431AC"), _g(1030, 598, 4.9, 4, 1.6, "so:v", 180, "431AC"),
    _g(1055, 540, 8, 6.4, 2.4, "box:chip", 180, "5V", "305"), _g(1030, 448, 4.4, 6.4, 1.2, "ssop:h", 180, "VHCT"), _g(1118, 448, 4.4, 6.4, 1.2, "ssop:h", 180, "VHCT"), _g(875, 280, 4.4, 6.4, 1.2, "ssop:h", 180, "V174A"), _g(645, 217, 3, 5, 1.2, "ssop:h"),
    *[_g(x, y, w, h, 2.2, "box:tant2") for x, y, w, h in ((926, 605, 3, 4.6), (1248, 680, 3, 4.6), (1208, 1215, 3, 4.6), (992, 1156, 4.6, 3))],
    *[_g(x, y, w, h, 2.2, "box:iron", 0 if w > h else 90, "22-16") for x, y, w, h in ((612, 298, 3, 4.6), (612, 362, 3, 4.6), (785, 560, 3, 4.6), (755, 455, 3, 4.6), (1090, 605, 3, 4.6), (632, 1115, 4.6, 3), (905, 1068, 4.6, 3))],
]  # fmt: skip

# DC-to-DC board: page x along +y, page y along +z; its parts look to -x
DC = Board((37.0, 144.0), (47.0, -72.0, -71.6))


def _d(y, z, *q):
    return (y - 47, z - 72, *q)


DC_PARTS = [
    *[_d(79, z, 3.9, 4.9, 1.6, "so:h", 0, ("?",)) for z in (97, 103, 109, 115, 147, 153, 159)], _d(76, 131, 4.4, 9, 1.4, "ssop:h", 0, ("?",)), _d(72.6, 199, 10, 9, 4.4, "box:chip", 90, ("LM2678", "S-ADJ")),
    _d(71, 106, 4.3, 7.2, 2.8, "box:iron", 90, ("150",)), _d(71, 114, 4.3, 7.2, 2.8, "box:iron", 90, ("150",)), _d(72, 121.5, 5, 6.6, 1.4, "box:chip", 0, ("DALE",)), _d(80, 75.5, 6, 4, 3, "box:cream", 0, ()),
]  # fmt: skip
DC_UNDER = [  # as seen from +x, turned round half a turn
    *[_d(y, 216 + 72 - z, 4, 6.8, 2.8, "box:iron", 90, ("150", "107")) for y, z in ((69, 85), (63, 85), (69, 94.5), (63, 94.5), (63, 104), (63, 113.4))], *[_d(73.6, 216 + 72 - z, 4.6, 4, 1.8, "box:tin", 0, ()) for z in (97, 101.4, 105.6, 108.6, 149.6, 153.6, 157.6, 161.4)],
    *[_d(y, 216 + 72 - z, 8, 5.6, 2.4, "box:chip", 0, ("?",)) for y, z in ((73, 114), (71.6, 167), (70, 185))], _d(69.4, 216 + 72 - 77, 7, 3.4, 1.2, "box:iron", 180, ("132",)), _d(73, 216 + 72 - 85, 3.6, 6, 1.4, "box:chip", 90, ("DALE",)),
    _d(71.6, 216 + 72 - 192.6, 4.6, 3.4, 1.8, "box:tin", 0, ()),
]  # fmt: skip
CPU = Board((98.0, 112.0), (0, 0, 0))
MODEM = (54.4, 55.6)
MODEM_AT = (2.3, 70.4)

# top plate, looking down on it with the rear at the bottom
OPENING = (126.0, 89.8, 18.0, 1.5)  # width, depth, corner, middle y
BUTTON = (0.0, 49.8, 13.4, 16.0)
TONGUE = (0.0, -47.0, 16.0)
SLOTS = [(130.0, 5.6, 0.6, -74.6), (144.0, 11.4, 0.0, 74.1)]  # width, depth, middle


def _busy(parts, more):
    return [q[:4] for q in parts] + more


def points():
    main = [(*page(x, y), 2 * r + 2, 2 * r + 2) for x, y, r in CANS] + [
        (*page(x, y), 9, 9) for x, y in (*SPRINGS, *RINGS, *HOLES)
    ]
    main += [(*page(x, y), w / 9 + 1, h / 9 + 1) for x, y, w, h in (*GOLD, *FIELDS)] + [(*CHIP[:2], 42, 42)]
    main += [(x - ORG[0], 72, 9, 140) for x in DIMMS] + [
        (SLOT[0] - ORG[0], 72, 12, 94),
        (INLET[0] - ORG[0], 28, 12, 62),
        (74, 146, 126, 12),
    ]
    gfx = [(GFX_SINK[0], GFX_SINK[1], 48, 48), (74, 32, 6, 50), (34, 119, 18, 13), (77.4, 82, 6, 60)]
    return {
        "g4cube_main": scatter(MAIN.size, _busy(PARTS, main), 520, 900, 21),
        "g4cube_mainb": scatter(MAIN.size, [(64, 80, 60, 60)], 260, 1500, 22),
        "g4cube_gfx": scatter(GFX.size, _busy(GFX_PARTS, gfx), 430, 420, 23),
        "g4cube_gfxb": scatter(GFX.size, [(37, 60, 46, 46)], 170, 700, 27),
        "g4cube_dc": scatter(DC.size, _busy(DC_PARTS, [(21, 14, 19, 19), (18, 70, 19, 16), (19, 90, 13, 24), (26, 109, 14, 13)]), 90, 260, 24),
        "g4cube_dcb": scatter(DC.size, _busy(DC_UNDER, [(12, 46, 8, 40), (8, 14, 16, 18), (6, 114, 12, 60)]), 60, 200, 25),
        "g4cube_riser": scatter((141.0, 39.0), [(66, 32, 96, 14)], 26, 340, 26),
    }  # fmt: skip
