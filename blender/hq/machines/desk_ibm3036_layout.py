"""Sizes and places of the IBM 3036, millimetres, and the turn from the plan to the model.

Plan frame: x along frame 11, y the other way than along frames 10 and 12, origin on the floor under the rear corner of the L
(IBM's plan in GC22-7004, seen from above, north up). The operator sits in the inner corner. The model is turned by TURN about
that corner, so that the operator's side of both arms faces the visitor. Heights and the places on the desk come from two photos
whose cameras were solved together with the plan: see desk_ibm3036.sources.md.
"""

import math

IN = 25.4
TURN = -45.0
SHIFT = (110.0, 1075.0, 0.0)
_C, _S = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))

LEN10, LEN12 = 60 * IN, 30 * IN  # along -y
DEPTH = 29.75 * IN  # of frames 10 and 12, along x
END11, DEPTH11 = 77.75 * IN, 29.5 * IN
SOUTH = LEN10 + LEN12  # 2286
TOP, SLAB = 747.0, 28.0
UNDER = TOP - SLAB - 3  # the frames end here
FOOT = 72.0  # lower edge of the end panels
CAP = 34.0  # thickness of an end panel, 1 1/4 in with its edge
COVER = 20.0  # doors and covers
KNEE12, KNEE11 = 370.0, -430.0  # kneehole panels: x under frame 12, y under frame 11
SEAMS = (-29.5 * IN, -LEN10)  # joints of the top across frames 10 and 12

# display unit, own frame: front -y, rear 0, middle x = 0
DISPLAY_A = ((1393.0, 0.0, 0.0), 0.0)  # place, turn
DISPLAY_B = ((0.0, -1900.0, 0.0), 90.0)
# control panel, own frame: face at y = 0, front -y
PANEL = ((346.0, -433.0, 0.0), 45.0)
CHAIR = (1238.0, -947.0, 0.0)


def out(p):
    """Plan point to model point."""
    x, y, z = p
    return (x * _C - y * _S + SHIFT[0], x * _S + y * _C + SHIFT[1], z + SHIFT[2])


def way(v):
    """Plan direction to model direction."""
    x, y, z = v
    return (x * _C - y * _S, x * _S + y * _C, z)


def local(place, p):
    """Point of a unit's own frame to the plan."""
    (x0, y0, z0), deg = place
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (p[0] * c - p[1] * s + x0, p[0] * s + p[1] * c + y0, p[2] + z0)


def aim(place, v):
    """Direction of a unit's own frame to the plan."""
    return local(((0, 0, 0), place[1]), v)
