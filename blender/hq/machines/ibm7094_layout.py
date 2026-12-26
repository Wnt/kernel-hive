"""Measures of the IBM 7151 Console Control Unit, Model 2, in millimetres: origin on the floor under the middle, front -Y.

x of the panels counts from the middle of the first lamp column of the storage register: X = x - C. v runs up the sloping face
from its lower edge. Outer sizes: IBM GC22-6706-2; the rest is solved from photos, see ibm7094.sources.md.
"""

import math

C = 640
W, SLAB = 740, 22  # half width between the end panels, thickness of these
FRONT, REAR = -520.5, 520.5
JOINT = (-150, 737)  # table meets desk panel
FOOT = (140, 781)  # desk panel meets the upright face
TILT = math.radians(17)
RISE = 351  # length of the upright face
TOP = 1117
RECESS = 16  # how far the face lies behind the front edge of the hood at its top
LID = 945 - C  # seam between the two desk panels
DESK = math.hypot(FOOT[0] - JOINT[0], FOOT[1] - JOINT[1])
UP = (0, math.sin(TILT), math.cos(TILT))
BACK = (0, (FOOT[0] - JOINT[0]) / DESK, (FOOT[1] - JOINT[1]) / DESK)

P = 19.05  # lamp pitch, 3/4 inch
ROW = 36.0
PLATE = 6  # thickness of the panel plates


def vy(yp):
    """Distance up the face from a panel's y, which is measured down from the storage row."""
    return 118 - yp


UPPER = (-18.5, 728, -185.5, -55)
LOWER = (-18.5, 728, -35, 95.5)
RIGHT = (746.5, 1012, -185.5, 98)
CE = (1030, 1276, -185.5, 98)

BOX = {"x": (-18.5, 728), "y": 224, "z": 1129, "h": 107, "d": 172, "rows": (26, 48, 70, 92)}
CAPS = (286, 357, -160, -85)  # four lit caps
STRIP = (955, 992, -151, 61)  # power strip of six cells

# desk panel: x, and s down from the upright face
ROCK = (-38, 714, 151, 215)
KEYS = (247, 484, 47, 116)
CLEAR = (92, 165, 64, 97)
SENSE = (585, 703, 50, 111)
RESET = (737, 758, 177, 217)
AUTO = (-9, 11, 49, 108)

INDEX = [i * P for i in range(15)]
WORD = [i * P for i in range(38)]
STATUS = (380.4, 418.8, 457.0, 494.8, 532.8, 571.0)
FLAGS = (629, 648, 667, 686)
CHANNEL = [772 + i * 19.4 for i in range(8)]
CHANNEL_ROWS = (-33.5, 3, 39.5, 76)

# rear: eight gate doors, 6 7/8 in wide, 25 in long, hinged at the top
GATES = 8
GATE_W = 174.6
GATE_Z = (128, 763)
BOTTOM = 96  # lower edge of the frame


def cols(first, n):
    return [WORD[first + i] for i in range(n)]
