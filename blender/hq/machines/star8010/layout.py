"""Where things sit inside the 8010's processor cabinet. Frame of unit.py: x from the middle, y from the front, z from the floor, mm.

I1 = photo of an open 8010 from its right side; y and z on that side were read through a camera fitted to the covers (residuals
within 2 mm). Depths behind that plane follow the drawings of 600P84227. See sources.md, "Inside".
"""

from machines.star8010 import places as star8010_places

# --- boards: 381 x 271 mm with their fingers, from the flat scans -------------
LONG, HIGH = 381.0, 271.0
CARD_Y, CARD_Z = 19.0, 122.0
SLOTS = ("IOP", "OPT", "CP", "HSIO", "MCC", "MSC")  # slot 1 at the right (figures 3-2 and 4-2)
FULL = {"IOP": "Input/output processor board", "OPT": "Options board", "CP": "Central processor board", "HSIO": "High-speed input/output board",
        "MCC": "Memory control board", "MSC": "Memory storage board"}  # fmt: skip
PITCH = 19.6


def slot(n):
    """x of the laminate's middle in slot n = 1 to 6."""
    return -16.0 - PITCH * (n - 1)


# mask, copper, headers on the front edge as (foot, top, contacts), all z from the board's lower edge
BOARDS = {
    "IOP": ((44, 78, 50), (92, 142, 102), ((222, 247, 14), (200, 221, 8), (140, 199, 40), (64, 137, 50))),
    "OPT": ((62, 64, 28), (120, 124, 66), ((153, 208, 40), (55, 124, 50))),
    "CP": ((16, 56, 36), (70, 132, 92), ()),
    "HSIO": ((26, 62, 40), (82, 146, 104), ((198, 215, 10), (149, 182, 20), (67, 137, 50))),
    "MCC": ((24, 60, 38), (78, 140, 100), ()),
    "MSC": ((24, 60, 38), (78, 140, 100), ()),
}
# bare spots: (u, z, size) of crystals; electrolytics (u, z, upright?, length, colour)
CRYSTALS = {"IOP": ((123, 199), (151, 20), (208, 20)), "OPT": ((149, 243),), "HSIO": ((190, 186),)}
AXIALS = {"IOP": ((351, 221, 22, "alu"), (351, 59, 22, "alu"), (47, 71, 20, "cap"), (62, 30, 20, "cap")),
          "OPT": ((15, 236, 20, "bluecap"), (347, 233, 20, "bluecap"), (343, 187, 18, "alu"), (341, 48, 18, "alu"), (112, 22, 18, "alu"), (163, 249, 14, "alu")),
          "CP": ((350, 84, 18, "alu"), (350, 48, 18, "alu")),
          "HSIO": ((345, 73, 16, "alu"), (345, 38, 16, "alu"), (138, 192, 14, "red"))}  # fmt: skip


def chips(name):
    """[(u, z, pins, colour, [print])] of a board."""
    out = []
    for e in star8010_places.CHIPS.get(name, "").split():
        u, z, pins, col, text = e.split(",")
        out.append((float(u), float(z), int(pins), col, [t for t in text.split("/") if t]))
    return out


def small(name):
    out = []
    for e in star8010_places.SMALL.get(name, "").split():
        u, z, way, col = e.split(",")
        out.append((float(u), float(z), way == "v", col))
    return out


def body(pins):
    """Length and width of a chip's moulding, and the span of its legs."""
    ln = pins / 2 * 2.54 - (0 if pins < 24 else 0.8)
    wide = 6.4 if pins < 22 else 9.0 if pins == 22 else 13.8
    return ln, wide, wide + 1.6


BACKPLANE = (402.0, 405.0)  # y of the laminate; connectors in front, wiring behind

# --- right side, all SCALED from I1 --------------------------------------------
PSU = (-44.0, 143.0, 420.0, 574.0, 246.0, 527.0)  # x, y, z of the box
PSU_PLATE = (417.0, 575.6, 242.0, 529.0)  # y, z
J1 = (417.0, 440.0, 290.0, 366.0)  # notch in the plate
TERMINALS = ((543.0, 574.0, 367.0, 391.0), (543.0, 574.0, 281.0, 307.0))  # 5 V return, +5 V
J23 = ((120.0, 483.0), (120.0, 457.0))  # x, z of the white plugs on the front wall
AC = (88.0, 82.0, 314.0, 378.0, 454.0)  # x, y, z
AC_PLUGS = {
    "P1": (113, 2, 3),
    "P2": (145, 2, 1),
    "P3": (184, 5, 3),
    "P4": (255, 4, 3),
    "P5": (279, 1, 3),
}  # y, across, down
AC_Z = 436.0
FUSES = (159.0, 185.0, 212.0, 247.0, 280.0)
DISK = (10.0, 130.0, 53.0, 373.0, 146.0, 346.0)  # the cover
DISK_WINDOW = (61.0, 107.0, 176.0, 317.0)
DISK_HOLE = (303.0, 296.0, 35.5)
DISK_SLOTS = ((209.0, 11.0), (233.0, 11.0), (285.5, 11.0), (311.0, 17.0))  # y, width; z 160 to 208
DISK_SCREWS = ((129, 334), (244, 332), (350, 332), (365, 278), (364, 242), (366, 207), (130, 158))
LABEL = (288.0, 319.0, 206.0, 260.0)
TOP_CLIP = (159.0, 363.0, 349.0, 373.0)
FOOT_CLIP = (159.0, 176.0, 123.0, 152.0)
FILTER = (16.0, 86.0, 468.0, 570.0, 117.0, 194.0)
CAPACITOR = (112.0, 478.0, 569.0, 160.0, 23.0)  # x, y, y, z, radius
SIDE_PLATE = (129.5, 44.0, 334.0, 477.0, 580.0)  # x, y, z
# --- by the drawings only --------------------------------------------------------
DRIVE = (-108.6, 108.6, 34.0, 366.0, 478.0, 594.0)
FANS = ((-76.0, 122.0), (-76.0, 246.0))
FAN_Z = (404.0, 429.0)
TRANSFORMER = (-128.0, -56.0, 432.0, 516.0, 242.0, 334.0)
