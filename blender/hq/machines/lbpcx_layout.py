"""Measures of the Canon LBP-CX, millimetres. Origin at the height of the feet under the middle of the case, front -Y, right +X.

The case is 475 wide, 415 deep and 290 high (Canon's service manual, page 1-2). Heights and depths come from the cross-section, figure 1-6,
scaled by those numbers (0.392 and 0.3935 mm a pixel of a 300 dpi scan). Places across come from the photos, figures 1-3, 1-4, 4-1 and 4-5:
their cameras were solved together, points of the case agree to about 5 mm. Rows and references: lbpcx.sources.md.
"""

import math

HX = 237.5  # half the width
F, B = -208.5, 208.0  # front panel, rear panel
TOP, LEDGE, SEAM = 290.0, 255.0, 215.0  # lid, step at its front, lower edge of the top cover
LIP, SIDE, REAR = 121.0, 116.0, 134.0  # lower edges of the front, side and rear panels
SLOPE = math.degrees(math.atan2(12.5, 31.5))  # lean of the band with the lamps
BAND = (-135.2, 270.7)  # its middle (y, z)
WRAP = -190.0  # where the front panel ends on the sides
CUT = 162.0  # above this the rear is upright, below it slopes in
REARLOW = 177.0

STRIP = (-214.0, 194.0, 14.5, 3.0)  # lamp strip: left end, width, height, place up the slope
BADGE = (173.0, 70.0, 20.0, 3.6)  # blank plate: middle, width, height, place up the slope
VENTS = ((-94, -42, 10, 62), 44.0, -176.0, 4.2, 7)  # slots in the step: x of the groups, width, first y, pitch, rows
# strip of figure 1-7, millimetres from its left end and from its middle line: lamp, x, up, kind, lit colour
LAMPS = (("lamp_ready", 19.8, 4.43, "bar", "#4be04a"), ("lamp_paper", 53.1, 4.43, "bar", "#ffc02c"), ("lamp_jam", 85.8, 4.43, "bar", "#ffc02c"),
         ("lamp_service_a", 141.6, 2.85, "dot", "#ffc02c"), ("lamp_service_b", 173.2, 2.85, "dot", "#ffc02c"))  # fmt: skip

DOOR = (-110.0, 138.0, 118.0, 213.8)  # right door y0 y1 z0 z1
LATCH = (28.0, 166.0, 36.0, 19.0)  # y z width height
RELEASE = (-145.0, 181.0, 42.0, 55.0)  # upper unit release
BAY = (-112.0, 231.0, -106.0, 134.0, 119.0, 211.0)  # room of the cartridge

# lower case
PX, PF, PB, PT = 227.0, -182.0, 172.0, 116.0
MOUTH = (-96.0, 169.0, 20.0)  # cassette opening x0 x1 z0
STEP = (216.0, 79.0)  # the opening is wider above z = 79
SWITCH = (-197.0, 92.0, 25.0, 23.0)
BAR = (-93.0, 214.0, -180.0, -152.0, 78.5, 91.5)  # dark front of the lower body
IO = (11.0, 117.6, 79.0, 114.0)  # recess of the interface connector on the left
DSUB = (49.0, 94.0)
SLATS = (-57.7, 5.6, (92.0, 78.0), 4.0)
CORD = (-112.5, 106.0)
RIBS = (-126.0, 4, 60.0, 68.0, 12, 5.0, 38.0, 74.0)  # right side: y, groups, width, pitch, slots, pitch, z0 z1

DIAL = (8.3, 174.6, 10.8)
TEST = (184.6, 175.0, 6.5)
SCREWS = ((160.0, 174.5), (-143.9, 175.0))
LIDSCREWS = ((150.0, 236.0), (-165.0, 236.0))  # of the top cover, in its skirt on the left
REARSCREWS = ((-212.0, 270.0), (212.0, 270.0), (-186.0, 196.0), (186.0, 196.0))  # of the rear panel: x z
GRILLE = (33.0, 143.0, 153.6, 195.0, 3, 8)  # left panel

# trays and paper
MID = 37.0  # middle of the paper path across
LEAN = math.degrees(math.atan(0.2345))  # slope of the print tray
ROOT = (-186.0, 97.0)
TRAY = 218.8  # its length
LETTER = (215.9, 279.4)
TAIL = -10.0  # the sheet's rear edge, along the tray from ROOT
CASS = (-92.0, 165.0, -217.0, 115.0, 27.0, 35.0)  # x0 x1 y0 y1, underside at the front, height
CLEAN = 3.2  # cassette's lean
PULL = 240.0
MANUAL = (-95.0, 167.0, 178.0, 314.0, 112.0)
PIVOT = (165.0, 146.0)  # hinge of the upper body, y z
RAISE = 32.0


def sheet_at(s):
    """(y, z) of the printed sheet at `s` mm from ROOT along the tray; beyond the tray's end it bends down a little."""
    c, n = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    up = 3.4 - max(0.0, s - TRAY + 6) ** 2 / 330
    return ROOT[0] - s * c + up * n, ROOT[1] + s * n + up * c


# EP cartridge in section, from figures 1-6 and 4-65 (y, z), clockwise seen from the right
EP = [(-83, 126), (-83, 140), (-11, 181), (-1, 181), (7, 170), (19, 170), (30, 187), (47, 190), (98, 190), (98, 138), (79, 137), (58, 120), (38, 116),
      (30, 112), (-14, 114), (-30, 119), (-44, 122), (-64, 125)]  # fmt: skip
DRUM = (11.0, 136.0, 29.7)
EPX = (-104.0, 214.0)
