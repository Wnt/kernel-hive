"""Measured places of the АЦПУ-128. Millimetres; origin on the floor under the middle of the cabinet, front -Y, +Z up.

Scale: the paper is 420 mm wide (ESTIMATE, the usual width for 128 characters at ten to the inch with two hole strips). One photo; see acpu128.sources.md."""

W, D = 1080, 700
DECK = 735  # top of the lower cabinet
TOP = 1130
FRONT = -335  # face of the lower door
SLOPE = ((-350, 748), (-225, TOP))  # front of the upper part, foot and top
LEFT = (-540, -441)
RIGHT = (271, 540)
LID = (-438, 268)
LID_REAR = 90
PLATE = (406, 162, 98)  # middle x, width, height
PLATE_UP = 270  # distance of its middle up the slope
PAPER = 420
MID = -73  # middle of the paper
UNIT = (-352, 206)  # outer faces of the two side plates
PRINT = (-233, 846)  # y, z of the line being printed
SLOT = (-351, 741)
BAR = (-262, 850, 17)
STACK = ((-352, 352), (-634, 252))  # top of the pile in the basket, rear and front


def face(up, out=0.0):
    """Point (y, z) on the sloping front, `up` mm from its foot."""
    import math

    (a, b), (c, d) = SLOPE
    n = math.hypot(c - a, d - b)
    uy, uz = (c - a) / n, (d - b) / n
    return a + uy * up - uz * out, b + uz * up + uy * out


def lean():
    """Degrees the front leans back from the vertical."""
    import math

    (a, b), (c, d) = SLOPE
    return math.degrees(math.atan2(c - a, d - b))
