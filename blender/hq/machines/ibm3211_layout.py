"""Measures of the IBM 3211 Printer with its 3811 Control Unit, for both Pythons. Sources: ibm3211.sources.md.

Machine frame, millimetres: x from the printer's left side to the viewer's right, y = 0 at the front panels and growing to the rear,
z = 0 the floor. `SHIFT` moves it so that the middle of the footprint is the origin.
"""

import math

W1, W2, D = 1450.0, 706.0, 740.0  # printer, control unit, depth
W = W1 + W2
SHIFT = (-W / 2, -D / 2, 0.0)
SPLIT = 1446.0  # seam between printer and control unit
SLAB, Z1 = 1155.0, 1186.0  # the dark top plate
Z0 = 92.0  # lower edge of the panels
PLINTH = (31.0, 12.0)  # set back at the ends, at front and rear
TOP = 1150.0  # upper edge of the panels, a shadow gap under the plate
WELL = (240.0, 1344.0, 126.0, 714.0)  # opening in the top plate under the hood: x, x, y, y

# --- front panels: x0, x1, z0, z1 -------------------------------------------------------------
COLUMN = (6.0, 229.0, Z0, TOP)
FLAP = (233.0, 1444.0, 731.0, TOP)
LOW_L = (233.0, 478.0, Z0, 727.0)
LOW_R = (1014.0, 1444.0, Z0, 727.0)
CONTROL = (1448.0, 2155.0, Z0, TOP)
DOOR = (481.0, 1011.0, Z0 + 1, 724.0)  # white frame round the forms window
DOOR_IN = (506.0, 986.0, 121.0, 697.0)

# --- hood ---------------------------------------------------------------------------------------
HX0, HSEAM, HX1 = 27.0, 219.5, 1363.0  # left end, slit beside the operator's panel, right end
HY0, HY1, HREAR, HTOP = 116.0, 156.0, 735.0, 1360.0  # front at the foot, front at the top, rear, height
LEAN = math.atan2(HY1 - HY0, HTOP - Z1)
WINDOW = (481.0, 1000.0, 1197.0, 1348.0)  # x, x, z, z in the front
SKYLIGHT = (481.0, 1000.0, 172.0, 304.0)  # x, x, y, y in the top
PANEL = (36.0, 215.0, 1192.5, 1357.5)
KEY = (24.0, 19.0)
COLS = (59.0, 92.3, 125.6, 158.9, 192.2)
ROWS = (1326.0, 1293.0, 1260.0, 1227.0)
COUNTER = (1328.0, 1340.5, 44.0, 16.0)

# Figure 12: legend, control name (None: a plain key or a blank), lit colour: PRINTER READY from figure 1, the others ESTIMATE
WHITE, RED = "#fff1cf", "#ff4a2e"
KEYS = [
    ("POWER ON", "lamp_power", WHITE), ("VACUUM", "lamp_vacuum", WHITE), ("PLATEN", "lamp_platen", WHITE), ("CANCEL", None, None),
    ("CARRIAGE|STOP/|RELEASE", "lamp_carriage_stop", WHITE),
    ("END OF|FORM", "lamp_end_of_form", WHITE), ("PRINT|CHECK", "lamp_print_check", RED), ("CARRIAGE|CHECK", "lamp_carriage_check", RED),
    ("SINGLE|CYCLE", None, None), ("CARRIAGE|SPACE", None, None),
    ("FORM|CHECK", "lamp_form_check", RED), ("RIBBON|CHECK", "lamp_ribbon_check", RED), ("COVER", "button_cover", None),
    ("CHECK|RESET", "lamp_check_reset", WHITE), ("CARRIAGE|RESTORE", "lamp_carriage_restore", WHITE),
    ("STACKER", "lamp_stacker", WHITE), ("", None, None), ("", None, None), ("PRINTER|READY", "lamp_printer_ready", WHITE), ("STOP", None, None),
]  # fmt: skip

# --- names on the front: middle x, middle z, width -------------------------------------------
NAMES = [
    ("ibm", 79.0, 1118.5, 32.0),
    ("n3211", 151.0, 1116.5, 32.0),
    ("ibm", 1523.0, 1120.5, 32.0),
    ("n3811", 1595.0, 1119.0, 32.0),
]
PLATES = [(115.0, 1117.0), (1559.0, 1119.5)]

# --- paper: 14 7/8 inches wide ------------------------------------------------------------------
PX0, PX1 = 482.0, 859.8
FORM = 279.4
PLANE = 200.0  # y of the sheet at the print line


def arc(cy, cz, r, a0, a1, n):
    return [
        (
            cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


ROLL = (PLANE + 44, 1280.0, 42.0)  # y, z and radius of the roller the sheet bends over
SHEET = [
    (PLANE, 1165.0),
    (PLANE, 1210.0),
    *arc(ROLL[0], ROLL[1], 44.0, 180, 88, 12),
    (330.0, 1322.0),
    (400.0, 1317.0),
]  # (y, z), from the print line on
WEB = [(400.0, 1317.0), (480.0, 1311.0), *arc(512.0, 1243.0, 66.0, 84, 0, 8), (578.0, 1160.0), (578.0, 846.0)]
FALL = [(578.0, 844.0), (566.0, 806.0), (530.0, 776.0), (460.0, 762.6)]  # the last bit, down to the pile
CLIMB = [(PLANE, 692.0), (PLANE, 1000.0), (PLANE, 1165.0)]  # from the forms window up through the tractors
SUPPLY = [
    (PLANE, 690.0),
    (PLANE, 483.0),
    (229.0, 352.0),
    (257.0, 224.0),
    (250.0, 195.0),
    (228.0, 176.0),
    (190.0, 166.0),
    (120.0, 159.0),
    (50.0, 154.5),
    (8.5, 152.5),
]
STACK = (8.0, 287.4, 130.0, 152.0)  # y, y, z, z of the unprinted forms
PILE = (415.0, 694.4, 622.0, 762.0)  # the printed ones in the stacker


def length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:], strict=False))


# --- inside: places ESTIMATE ----------------------------------------------------------------------
BAY = (476.0, 1016.0, 24.0, 424.0, 94.0, 726.0)
LINE = 1106.0  # print line, 14 lines of 1/6 inch under the first line that can be seen
OUTLET = (430.0, 912.0, 600.0, 1120.0)  # stacker opening in the rear
REARPANEL = (975.0, 985.0, 100.0, 150.0)  # middle x, middle z, width, height
