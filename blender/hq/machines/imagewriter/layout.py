"""Where everything on the Apple ImageWriter sits. Plain numbers, millimetres, read by the art stage and by Blender.

Case frame: x from the left side, y from the front, z from the lower edge of the case. SHIFT moves it to the desk frame.

MANUAL     over all 398 x 285 x 125 mm (ImageWriter User's Manual, Part I, appendix E).
SCALED     everything on the outside: cameras solved for the manual's cover photo and for Commons "Apple ImageWriter.jpg"
           from the corners of the 398 x 285 mm case, then the rays of a point crossed. Good to 2 or 3 mm. The rear from
           figure 1-5 in the same way, good to 4 mm.
ESTIMATE   how the 125 mm divide into feet, case and lever; everything inside, placed by figure 1-7 and Apple's parts drawings.
"""

import math

W, D, H = 398.0, 285.0, 110.0
FEET = 10.0
SHIFT = (-W / 2, -D / 2, FEET)

SEAM_L, SEAM_R = 19.4, 351.0  # the two joints that run round the case
CH = (32.5, 337.6)  # the channel between the raised sides, where the covers lie low
BAND = 12.5  # how far the front of the carrier cover stands back
SPLIT = 85.0  # lower edge of the carrier cover
LIP = (62.6, 60.4)  # finger ledge: height in front, height at the back
FLOOR = 98.0  # top of the covers in the channel
JOINT = 184.5  # carrier cover ends, paper cover begins
REAR = 268.6  # rear edge of the paper cover
WINDOW = (80.0, 332.0, 84.0, 152.0)
SLOT = (75.0, 326.0, 191.5)  # gap for single sheets, in the front edge of the paper cover
RIBS = [49.2 + 21.15 * i for i in range(14)]  # raised lines on the front of the carrier cover
FINGERS = [83.5 + 21.75 * i for i in range(12)]
REST_RIBS = [FINGERS[0] - 43.5, FINGERS[0] - 21.75, *FINGERS]

LID = (71.0, 141.5, 101.6, 103.2)  # clear lid: y from, to, z from, to
HINGE = (71.0, 99.5)
REST = (153.0, 279.0, 104.0, 105.6)  # clear ribbed sheet that the printed paper lies on

# control panel, a sunken plate that slopes up to the front: x, y, width, depth, height in front, fall to the rear in degrees
PANEL = (353.6, 14.6, 36.4, 64.4, 108.6, 8.3)
# name: middle u, v on the plate (0..1 from its left front corner), width, depth, height
BUTTONS = {
    "power": (0.47, 0.875, 16.0, 7.4, 7.6),
    "select": (0.74, 0.49, 9.6, 4.0, 6.6),
    "linefeed": (0.74, 0.30, 9.6, 4.0, 6.6),
    "formfeed": (0.74, 0.115, 9.6, 4.0, 6.6),
}
LAMPS = {"power": (0.245, 0.722), "paper": (0.735, 0.716), "select": (0.247, 0.512)}
LENS = (6.4, 2.4)

BADGE = (381.7, 92.0, 15.6)  # x, z, side of the square recess
KNOB = (159.0, 78.0, 20.3, 18.0)  # y, z, radius, how far it stands out
LEVER = (20.6, 26.4, 112.0, 174.0)  # slot for the release lever: x, y
LEVER_PIVOT = (143.0, 35.0)

# rear, seen in the same frame: x still from the left as one stands in front
ZONE = (19.5, 330.0, 38.0)  # dark connector panel: x, height
PANEL_Y = 279.0
PLATE = (115.0, 250.5, 2.0, 35.6)
DB25 = (285.0, 20.0)
FUSE = (90.8, 23.5)
INLET = (47.5, 22.5)
VENT = (324.0, 46.6, 40, 47.5, 81.0)  # x of the first, of the last, count, z
SHORT_VENTS = (3, 12, 27, 36)

# mechanism
PLATEN = (159.0, 78.0, 15.0, 60.0, 336.0)  # y, z, radius, x from, to
LINE = (PLATEN[0] - PLATEN[2] - 0.4, PLATEN[1])  # the print line: y, z
BAIL = (139.3, 88.6)
SHAFT = (108.0, 58.0, 6.0)
ROD = (47.0, 58.0, 4.0)
TRACTOR = ((204.0, 82.0), (227.0, 76.0))  # round shaft, square shaft
FRAMES = (36.5, 344.5)
HEAD_X = 196.0
TORN = 18  # the open kit cuts the paper at this point of supply_path(), between platen and tractors
MOTOR = (66.0, 74.0)  # carrier motor: x, y

PAPER_X = 206.0  # middle of the paper
PAPER_W = 241.3
HOLES = 228.6  # between the middles of the two rows of holes, 9 in
PAGE = 279.4


def paper_path(step=4.0):
    """The printed sheet from the print line to its free end, as (y, z): up from the platen, over the fingers, back on to the rest."""
    y, z = LINE
    pts, a, s = [(y, z)], 90.0, 0.0
    while s < 252.0 - 1e-6:
        s += step
        if s <= 22:
            turn = 0.0
        elif y < 240 and a > -8.2:
            turn = -step / 25.0 * 57.2958
        elif y < 258:
            turn = 0.0
        else:
            turn = 1.6 if y < 278 else -1.3
        a = min(max(a + turn, -8.2 if y < 278 else -19.0), 90.0 if s < 100 else -0.6)
        y, z = y + step * math.cos(math.radians(a)), z + step * math.sin(math.radians(a))
        pts.append((y, z))
    return pts


def supply_path():
    """The unprinted paper, from the print line back round the platen, over the tractors and out at the rear, down behind the printer."""
    py, pz, r = *PLATEN[:2], PLATEN[2] + 0.4
    out = [(py - r * math.cos(math.radians(t)), pz - r * math.sin(math.radians(t))) for t in range(0, 136, 9)]
    out += [(183.0, 78.0), (190.0, 86.5), (198.0, 91.6), (206.0, 93.6), (216.0, 94.2), (228.0, 93.8), (242.0, 93.9), (253.0, 95.0), (261.0, 96.6), (270.0, 99.7)]
    out += [(277.0, 100.6), (286.0, 99.9), (302.0, 97.2), (322.0, 92.4), (345.0, 84.6), (368.0, 73.4), (390.0, 58.4), (408.0, 40.0), (424.0, 17.0), (435.0, -FEET + 0.2)]
    return out
