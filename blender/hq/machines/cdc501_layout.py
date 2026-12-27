"""Measures of the CONTROL DATA 501 Line Printer, for both Pythons. Sources: cdc501.sources.md.

Machine frame, millimetres: x from the cabinet's left side to its right as seen from the front, y = 0 at the front of the side panels and
growing to the rear, z = 0 the floor. `SHIFT` moves it so that the middle of the footprint, stacker included, is the origin.
"""

import math

W, D, H = 1080.0, 673.0, 1298.0  # 42.5 x 26.5 x 51.1 in, the cabinet without its stacker
DEEP = 1005.0  # with the stacker behind it
SHIFT = (-W / 2, -DEEP / 2, 0.0)

# --- cabinet ------------------------------------------------------------------------------------
Z0 = 83.0  # lower edge of sill and side panels
PW = 25.5  # thickness of a side panel, as its front edge shows
SEAM = 86.0  # joint in the side, behind the front edge
SILL = 110.0
HEAD = 1212.0  # lower edge of the header
S1, S2 = 307.5, 771.0  # joints that divide header and top in three
COVER = 650.0  # rear end of the top cover
WINDOW = (330.0, 750.0, 30.0, 592.0)  # x, x, y, y in the top
PLINTH = (34.0, 27.0, 61.0)  # lower edge, set back at the ends, at the front
LIP = 1274.0  # lower edge of the top's turned-down rear

# --- doors --------------------------------------------------------------------------------------
DY, DBACK, GLASS = 22.0, 62.0, 57.0  # front face, rear face, front of the glass
DZ0, DZ1 = 112.5, 1211.0
JOINT = (535.8, 537.4)  # rear corners swing past one another
LEFT = (31.0, JOINT[0], 69.0, 521.0)  # door x, x, panes x, x
RIGHT = (JOINT[1], 1049.0, 557.0, 1013.0)
PANES, PTOP, PITCH, PH = 14, 1191.4, 76.82, 65.6
EDGE = 4.3  # width of the light line round a pane
POST = (529.0, 554.0, 4.0)  # x, x, front of the two rails in the middle
HINGE = (45.0, 30.0)  # x from the outer side, y of the axis
SWING = 92.0

# --- plate and buttons: middle of a cap and its lamp ------------------------------------------------
PLATE = (48.5, 283.5, 1242.5, 1271.5)
COLS = [917.3 + 41.5 * i for i in (-1.5, -0.5, 0.5, 1.5)]
ROWS = (1275.4, 1235.6)
FRAME, CAP = (41.2, 27.6), (35.4, 20.4)
WHITE = "#fff1cf"
KEYS = [
    ("POWER|ON", "lamp_power"), ("START", "lamp_ready"), ("SINGLE|SPACE", None), ("PAPER|OUT", "lamp_paper_out"),
    ("POWER|OFF", None), ("STOP", "lamp_stop"), ("PAGE|EJECT", None), ("PARITY ERR.|OVERRIDE", "lamp_parity_override"),
]  # fmt: skip
AUX = [("START", 967.0, 1151.0), ("STOP", 936.0, 1151.0), ("SPACE", 967.0, 1121.0), ("PAGE", 936.0, 1121.0)]

# --- stacker behind the cabinet ----------------------------------------------------------------------
SLOT = (222.0, 850.0, 1247.0, 1273.0)
STACKER = (212.0, 860.0, 560.0, 1243.0)  # x, x, z, z
LID = (245.0, 827.0, 677.0, 992.0)
SHELF = 1246.0

# --- paper: forms 14 7/8 in wide, 11 in from fold to fold -----------------------------------------
PX0, PX1 = 343.1, 720.9
XM = (PX0 + PX1) / 2
FORM = 279.4
PILE = (700.0, 979.4, SHELF, SHELF + 11)
SHEET = [
    (667.0, 1264.5), (690.0, 1267.0), (715.0, 1268.3), (745.0, 1268.4), (790.0, 1266.3), (840.0, 1263.0), (890.0, 1260.2), (940.0, 1258.8), (979.0, 1258.2),
    (992.0, 1256.8),
]  # fmt: skip
DRUM = (205.0, 1188.0, 56.0, 66.0)  # y, z, radius, radius of the housing
TILT = 40.0  # the hammers strike this far behind the drum's lowest line
LINE = (242.0, 1144.0)
SUPPLY = [(290.0, 401.0), (215.0, 412.0), (168.0, 440.0), (134.0, 500.0), (116.0, 580.0), (112.0, 700.0)]
WEB = [
    (112.0, 700.0), (112.0, 1008.0), (115.0, 1028.0), (125.0, 1045.5), (142.0, 1060.0), LINE, (320.0, 1209.5), (345.0, 1228.0), (372.0, 1241.0), (405.0, 1248.0),
    (480.0, 1254.0), (667.0, 1264.5),
]  # fmt: skip
STACK = (150.0, 429.4, 112.0, 400.0)

# --- mechanism: fronts of the two blocks beside it, scaled from figure 4 ---------------------------
FACE = 90.0
BLOCKS = ((28.0, 214.0), (850.0, 1052.0))
SHOULDER, CROWN = 1196.0, (205.0, 1258.0)  # front edge of the sloping top, its rear edge
KNOBS = (139.0, (1160.0, 1043.0, 860.0), 35.5)
RIBBON = ((128.0, 1122.0, 24.0), (318.0, 1243.0, 20.0))  # outer and inner roll: y, z, radius
INKED = (
    [(143.4, 1103.6), (186.0, 1099.5), (241.3, 1145.0), (274.0, 1173.8)],
    [(277.0, 1176.2), (300.5, 1233.2)],
)  # the ribbon from the outer roll to just past the print line, and on to the inner roll
SPLIT = (276.0, 1172.6)  # where the form is torn off when the printer is taken apart
SHAFTS = [(134.0, 1000.0), (134.0, 966.0), (352.0, 1205.0), (392.0, 1219.0)]  # y, z: lower tractors, upper tractors
BANK = (80.0, 50.0)  # hammer bank: length away from the drum, width
CARDS = (236.0, 834.0, 446.0, 640.0, 480.0, 790.0)
POWER = (236.0, 834.0, 446.0, 640.0, 118.0, 440.0)
READER = (440.0, 624.0, 172.0, 300.0, 832.0, 948.0)


def length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:], strict=False))


def pane(i):
    """Lower and upper edge of pane i, counted from the top."""
    top = PTOP - PITCH * i
    return top - PH, top
