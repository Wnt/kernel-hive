"""PDP-11/70, opened: where everything stands. World frame of pdp1170/model.py: floor z = 0, middle of the two racks x = 0,
front -y, millimetres; the processor drawer at rest in the right-hand rack. Sources: pdp1170/sources.md, "Inside"."""

PITCH = 12.7  # one module slot to the next
ROW = 66.4  # one connector row (A to F) to the next
BOARD = (216.0, 398.5)  # hex module: handle edge to contacts, height
MID = 8.0  # contacts, length

# --- the drawer -----------------------------------------------------------------------------------------------------
TRAVEL = 680.0
SLOT1 = -290.0  # y of slot 1; the higher numbers go to the rear
CARD_X, CARD_Z = 72.0, 386.0  # front edge and foot of the modules
CAGE = (50.0, 306.0, -312.0, 280.0)  # x of the open side and of the wire side, y front and rear
TOP_Z, RAIL_Z = (800.0, 860.0), (366.0, 384.0)  # box over the cage; drilled rail under it
FANBOX = (318.0, 365.0)
LABEL = (575.0, 106.0)
FANS = [-262.0 + 123 * i for i in range(5)]  # y of the five upper fans
SLIDE = (806.0, 886.0)
STANDOFFS = [(y, z) for y in (-215, -95, 85, 195) for z in (470, 588, 712)]


def slot(n):
    return SLOT1 + PITCH * (n - 1)


HEX = (6, 7, 8, 10, 11, 12, 14, 15, 16, 18, 20, 21, 22, 24)  # hex boards that stay in
OUT = {"processor": 9, "cache": 17, "disk": 41}
# short boards: slot, lowest and highest row (A is the top one), handle colour, number on the uppermost handle
SHORT = [
    (1, "F", "E", "magenta", ""),
    (13, "F", "C", "magenta", "M8139"),
    *((n, "B", "A", "magenta", "M5904") for n in (25, 26, 27)),
    (25, "F", "C", "magenta", "M8151"),
    (26, "F", "C", "magenta", "M8152"),
    (31, "D", "C", "green", "G7273"),
    (35, "D", "C", "green", "G7273"),
    (38, "D", "C", "green", "G7273"),
    (39, "D", "C", "green", "G7273"),
    (42, "F", "C", "magenta", ""),
    (43, "D", "C", "green", ""),
    (44, "B", "A", "magenta", ""),
    (44, "F", "C", "magenta", ""),
]
BUS = (27, "F", "C", "magenta", "M8153")  # comes out too
TABS = {
    "high": (292, 227, 152, 94),
    "mid": (227, 152),
    "three": (292, 227, 94),
}  # stiffener tabs over the foot of a board

# module utilization label: slot -> (upper text, text from row C down)
RH = [("M8150", "MDP"), ("M5904", "MBS A"), ("M5904", "MBS B"), ("M5904", "MBS C")]
RHC = [None, ("M8151", "CST"), ("M8152", "AWR"), ("M8153", "BCT")]
LABELS = {
    2: ("M8126", "FRH"), 3: ("M8127", "FRL"), 4: ("M8128", "FRM"), 5: ("M8129", "FXP"), 6: ("M8130", "DAP"), 7: ("M8131", "GRA"),
    8: ("M8132", "IRC"), 9: ("M8123", "RAC"), 10: ("M8134", "PDR"), 11: ("M8135", "TMC"), 12: ("M8136", "UBC"), 14: ("M8137", "SAP"),
    15: ("M8138-YA", "SSR"), 16: ("M8140", "SCC"), 17: ("M8142", "CCB"), 18: ("M8143", "ADM"), 20: ("M8144", "DTM"), 21: ("M8145", "CDP"),
    22: ("M8141", "MAP"), **{24 + i: RH[i % 4] for i in range(16)},
}  # fmt: skip
LOWER = {13: ("M8139", "TIG"), 40: ("M7800-YA", "DL11"), **{24 + i: RHC[i % 4] for i in range(16) if i % 4}}
UNUSED = (13, 19, 23)
GROUPS = [(1, 1, "MISC"), (2, 5, "FLOATING POINT*"), (6, 13, "CENTRAL PROCESSOR"), (14, 16, "MEMORY MGT."), (17, 21, "CACHE MEMORY"), (22, 22, "MAP"), (23, 23, ""),
          (24, 27, "RH70 CONTROLLER A*"), (28, 31, "RH70 CONTROLLER B*"), (32, 35, "RH70 CONTROLLER C*"), (36, 39, "RH70 CONTROLLER D*"), (40, 44, "SMALL PERIPHERAL CONT.")]  # fmt: skip
VOLTAGE = (1, 2, 13, 17, 25, 26, 27, 29, 30, 31, 33, 34, 35, 37, 38, 39, 40, 41, 42, 44)

# power connectors of the backplane, upper and lower row: (slot they stand at, colour of the leads)
PLUGS = {
    792.0: ((10.2, "wirered"), (16.1, "wireblack"), (19.6, "wirered"), (23.2, "wireblack"), (28.1, "wirered"), (34.2, "wireblack")),
    779.5: ((12.2, "wireblack"), (18.4, "wireblue"), (23.7, "wireyellow"), (32.1, "wireblack")),
}  # fmt: skip

# --- power ----------------------------------------------------------------------------------------------------------
PSU_X = (350.0, 468.0)  # open side, back
PSU_Y = (-180.0, 302.0)  # transformer end, regulator end
PSU_Z = {"lower": 236.0, "upper": 492.0}  # undersides
PSU_H, TRAFO_Y = 250.0, -36.0
PSU_BACK = 498.0  # back of the fan housing, which stands out behind the transformer end
REG = (62.0, 150.0, 108.0)  # width, height, depth of an H744
REG_PITCH = 66.0
FILLED = {"upper": ("D", "C", "B"), "lower": ("L", "K", "J", "H")}
PLACES = {"upper": "EDCBA", "lower": "LKJH-"}  # from the rear end forward
CONTROL = (55.0, 466.0, 60.0, 350.0, 96.0, 226.0)  # 861: x, y, z


def reg_y(unit, name):
    return PSU_Y[1] - 6 - REG_PITCH * (PLACES[unit].index(name) + 0.5)


# --- memory frame MJ11 ----------------------------------------------------------------------------------------------
MJ = (-478.0, -43.2, -330.0, 305.0, 91.0, 356.1)  # x, y, z
MJ_TRAVEL = 360.0
MJ_SLOT1 = -260.6 - 12.5 * PITCH
MJ_CARD = (-316.0, 326.0)  # y of the front end, z of the handle edge
MJ_LIST = (
    ["G116 SIN", "H224C STK", "G236 DRV"] * 4 + ["M8147 MCT", "M8149 MXR"] + ["G116 SIN", "H224C STK", "G236 DRV"] * 4
)

# --- RL02 number 1, left rack -----------------------------------------------------------------------------------------
RL = (-480.5, -40.5, -343.0, 259.0, 893.0, 1151.0)  # x, y, z of the body
RL_TRAVEL, RL_HINGE = 440.0, 40.0  # y where the cartridge cover ends
RL_WELL = (-260.5, -145.0, 176.0)  # middle x, y, radius

# --- M7762, pixels of the squared photo: handle edge right, row A down ----------------------------------------------------
CORNERS = ((60, 83), (847, 42), (42, 1547), (864, 1562))  # contacts/F, handles/F, contacts/A, handles/A


def rl11(x, y):
    """Pixel -> (mm from the handle edge, mm over the foot of the board)."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = CORNERS
    s, t = 0.5, 0.5
    for _ in range(6):
        t = (y - ay - (by - ay) * s) / (cy - ay + (dy - cy - by + ay) * s)
        s = (x - ax - (cx - ax) * t) / (bx - ax + (dx - cx - bx + ax) * t)
    return BOARD[0] * (1 - s), BOARD[1] * t


def _row(y, *xs):
    return [(x, y) for x in xs]


DIPS = [  # 14 to 20 legs: middle
    (455, 115), *_row(262, 180, 227, 285, 341, 400), *_row(241, 475, 541, 609, 670, 722, 780),
    (191, 372), (287, 360), (347, 360), (398, 358), *_row(346, 474, 541, 609, 671, 721, 780), (189, 497), (257, 497), *_row(454, 398, 474, 609, 671, 721, 781),
    *_row(558, 332, 398, 474, 541, 721, 781), (191, 685), *_row(664, 330, 398, 474, 541, 609, 671, 721, 782), *_row(766, 330, 398, 474, 541, 609, 667, 721, 782),
    (189, 830), (257, 828), *_row(872, 332, 398, 474, 541, 609, 690), (186, 965), (257, 962), *_row(976, 396, 474, 541, 609, 688),
    *_row(1081, 189, 255, 330, 396, 455, 513, 570, 628, 690), (186, 1188), *_row(1190, 388, 455, 513, 570, 628, 688), *_row(1298, 394, 452, 512, 573, 626, 687),
    (440, 1412), *_row(1385, 571, 626, 686), (262, 1495), *_row(1499, 570, 617, 668, 718),
]  # fmt: skip
SMALL = [(252, 1167), (325, 1167)]  # eight legs
WIDE = [
    (150, 137, 34),
    (205, 135, 34),
    (262, 135, 34),
    (323, 135, 34),
    (396, 133, 48),
    (525, 123, 50),
    (603, 120, 50),
    (686, 117, 50),
    (765, 113, 50),
    (772, 882, 52),
]  # 24 legs
WHITE = [(609, 553), (674, 549)]  # chips under a pale sticker
CRYSTAL, HEADER, SOCKET = (330, 978), (766, 1322), (262, 670)
BLUECAPS = [(147, 272), (145, 488), (147, 720), (138, 985), (136, 1225), (163, 1335), (130, 1470), (150, 1495)]
BLOCKS = [(221, 1497, "guidew"), (294, 1497, "guidew"), (197, 1490, "yellowcap")]
CANS = [(180, 1385, 3.7), (222, 1378, 2.2), (478, 1480, 3.2)]
RESISTORS = [
    (a, y) for y in (1015, 1035, 1054, 1074, 1093, 1113, 1131, 1467, 1485, 1504, 1522, 1540) for a in (762, 785)
]
