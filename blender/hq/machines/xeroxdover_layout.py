"""Measures of the Xerox Dover, millimetres. Origin on the floor under the middle of the footprint, front -Y.

The camera of the museum's front photo was solved with the length in the Xerox 7000 manual, 65 in over both end boxes. The body then comes at
41 in without its covers, as published. `Y(depth)` turns a depth behind the front frame into a y. What the photo from above gives has some
2 mm a picture point: `top(px, py)`. Sources and what is an ESTIMATE: xeroxdover.sources.md.
"""

import math


def Y(depth):
    return depth - 390.0


def top(px, py):
    """Place (x, y) of a point of the photo from above."""
    return -628.6 + 2.01 * px, Y(686 - 2.05 * py)


W = 1651.0  # over the receiving tray and the paper feeder
XL, XR = -825.5, 825.5
# --- body ---
BX = (-663.0, 612.0)  # outer sides of the front picture frame
FRAME_Z = (392.0, 1044.0)
FRAME_D = 46.0  # its depth
REAR = 785.0  # depth of the rear face
HOLE = (-649.0, 595.0, 408.0, 1028.0)  # opening of the front frame
DOOR_SPLIT = -24.0
DOOR = (-642.0, 588.0, 411.0, 1022.0)
DOOR_D = 12.0  # depth of the doors' face behind the frame's
RAIL = (22.0, 11.0)  # bright strip over the blue, and under it
WALL = 2.0
# --- plinth and casters ---
PLINTH = (-650.0, 608.0, 125.0, 390.0)
PLINTH_D = (30.0, 755.0)
CASTERS = [(-560.0, 120.0), (409.0, 120.0), (-560.0, 670.0), (409.0, 670.0)]
WHEEL = 38.0
# --- top covers ---
SPLIT = 80.0  # joint of the two covers
LID_L = 820.0  # hinge to front edge
LID_H = 88.0
HINGE = (800.0, 1049.0)  # depth and height of the hinge line
LID_DEG = 65.0
LID_Z = HINGE[1]
H = LID_Z + LID_H
STRUTS = (-619.0, 111.0)  # x of the two gas springs
STRUT_FOOT = (676.0, 1032.0)  # depth and height of the ball on the deck
STRUT_BALL = (311.0, 22.0)  # from the hinge along the cover, and up into it
# --- receiving tray ---
TRAY_X = (-825.5, -667.0)
TRAY_D = (113.0, 586.0)
TRAY_Z = (652.0, 1000.0)
TRAY_T = 28.0  # thickness of its two side panels
SLOPE = 35.5  # of the floor, up towards the machine
PAPER = (215.9, 279.4)
SHEET_Y = Y((113.0 + 586.0) / 2)
FLOOR0 = (-817.0, 664.0)  # low end of the floor
FLOOR_L = 236.0
PILE = 5.0  # blank sheets under the last one
# --- paper feeder ---
FEED_X = (620.0, 825.5)
FEED_D = (47.0, 690.0)
FEED_Z = (233.0, 645.0)
FEED_T = 42.0
CHUTE = [(613.0, 150.0), (752.0, 150.0), (783.0, 224.0), (613.0, 224.0)]
CHUTE_D = (67.0, 670.0)
UNILEVER = (756.0, 486.0, 21.0, 645.0, 60.0)  # x, depth, width, foot, height
# --- on the deck, from the photo from above ---
LH = (-583.0, -434.0, 77.0, 470.0, 905.0, 1034.0)  # logic power supply: x, depth, z
CAGE = (-502.0, -157.0, 579.0, 700.0, 838.0, 1026.0)
CARD_D = [596.0, 621.0, 648.0, 673.0]  # depth of each card's component side
CARD = (337.0, 176.0)
RELAY = (-498.0, -160.0, 512.0, 558.0)  # slanted Relay Module: x, depth of its lower and upper edge
SLOT = (-361.0, 96.0, 92.0, 505.0)  # base plate of the laser scanner
SLOT_Z = 936.0
SHELF = (-66.0, 598.0, 520.0, 780.0, 985.0)  # yellow shelf at the rear right
WELL = (-66.0, 62.0)
CONSOLE = (222.0, 540.0, 592.0, 990.0, 50.0, 186.0)  # x, depth and height of its lower edge, tilt, length
DRUMLID = (126.0, 398.0, 86.0, 496.0, 1036.0)
TONERLID = (398.0, 574.0, 86.0, 490.0, 1038.0)
# --- behind the front doors, from the photos in the 7000 manual ---
DRUM = (204.0, 721.0, 120.0)
DRUM_D = (96.0, 486.0)
BRUSH = (10.0, 706.0, 62.0)
FUSER = (-241.0, -89.0, 438.0, 676.0)
DRAWER = (-87.0, 340.0, 432.0, 586.0)
PLATE_D = (70.0, 520.0)  # front and rear frame of the engine


def slope(t, up=0.0):
    """(x, z) on the floor of the tray, t along it from the low end and `up` off it."""
    a = math.radians(SLOPE)
    return FLOOR0[0] + t * math.cos(a) - up * math.sin(a), FLOOR0[1] + t * math.sin(a) + up * math.cos(a)


def sheet(up=None):
    """Low (left) and high (right) edge of the printed sheet."""
    up = 2.4 + PILE if up is None else up
    return slope(8.0, up), slope(8.0 + PAPER[0], up)


def console(u, v, up=0.0):
    """Point of the console: u from its left edge, v up its slope, `up` off its face."""
    x0, _, d, z, tilt, _ = CONSOLE
    a = math.radians(tilt)
    return x0 + u, Y(d) + v * math.cos(a) - up * math.sin(a), z + v * math.sin(a) + up * math.cos(a)


# places on the console from drawing 216478 (page 136), u from the left, v from the lower edge
def _p(px, py):
    return (px - 290) * 318 / 1230, (1680 - py) * 318 / 1230


LAMPS = {
    "lamp_check": (*_p(568, 1073), "CHECK", "red"),
    "lamp_papertray": (*_p(568, 1112), "PAPER TRAY", "red"),
    "lamp_paperpath": (*_p(568, 1151), "PAPER PATH", "red"),
    "lamp_ready": (*_p(800, 1091), "READY", "green"),
    "lamp_notready": (*_p(800, 1130), "NOT READY", "red"),
}
LEDS = {
    "lamp_laser_other": (*_p(533, 1583), "amber"),
    "lamp_laser_power": (*_p(615, 1583), "amber"),
    "lamp_local": (*_p(909, 1578), "red"),
    "lamp_remote_normal": (*_p(985, 1578), "red"),
}
TOGGLE = _p(806, 1579)
METERS = [_p(572, 1415), _p(805, 1415)]
KEYS = {
    "button_power": (*_p(1167, 1100), 43.5, 21.7),
    "button_start": (*_p(1173, 1412), 42.4, 40.3),
    "button_stop": (*_p(1175, 1607), 42.4, 19.6),
}
SCREWS = [_p(325, 1112), _p(327, 1415), _p(1480, 1103), _p(1487, 1410)]


def card():
    """A plain logic board: the manual names the parts of each module, no picture shows their layout well."""
    from machines.ibm5160_layout import Board

    w, h = CARD
    b = Board("xdv", w, h, [(0, 0, 0, 0), (w, 0, w, 0), (w, h, w, h), (0, h, 0, h)])
    for r in range(4):
        for c in range(9):
            b.dip(32 + 34 * c, 30 + 32 * r, 16 if (r + c) % 3 else 14, "", 90)
    b.many("tantblue", [(32 + 34 * c, 46 + 32 * r) for r in range(3) for c in range(0, 9, 3)], 0)
    return b
