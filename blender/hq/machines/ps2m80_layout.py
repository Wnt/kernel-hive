"""Numbers of the IBM PS/2 Model 80 that more than one module needs, and small helpers.

Everything is drawn in the machine's own frame and moved to the desk frame at the end: x from the left side
(as seen from the front) 0 to 165, y from the front face backwards 0 to 483, z from the underside of the case 0 to 585,
all in mm. The feet hang below that. Measured from photos with solved cameras: ps2m80.sources.md.
"""

import math

import geo

W, D, H = 165.0, 483.0, 585.0
FEET = 12.0  # how high the feet hold the case
AT = (-W / 2, -D / 2, FEET)

SEAM = 19.5  # x where the removable left cover meets the case
BEZEL = 22.0  # depth of the front panel
FLOOR = 12.1  # depth of the floor of the recess in the front panel
HOOD = 2.3  # depth of the lower edge of the sloping fronts
# units of the front from the top: (top, lower edge of the slope, bottom)
SWITCH = (552.0, 518.0, 493.0)
DRIVES = ((492.6, 456.0, 433.2), (433.0, 396.6, 372.6))
LEFT, RIGHT = 22.2, 140.3  # both edges of the units
SPLIT = (81.3, 83.4)  # between the switch and the plain front beside it
RECESS = (18.6, 145.8, 164.0, 567.7)  # at the front face: left, right, bottom, top
INNER = (21.4, 143.0, 202.4, 564.5)  # the same at its floor

SLOT_W, SLOT_PITCH = 3.4, 6.03
SIDE_ROWS = ((518.0, 550.0), (476.0, 508.0))
LOW_ROWS = ((72.5, 105.0), (30.0, 62.5))
SIDE_FROM = 66.0  # depth of the first of 64 slots
FRONT_ROWS = ((111.5, 144.5), (70.0, 102.5))

RIGHT_, UP = (1, 0, 0), (0, 0, 1)


def slope(t, top, hood):
    """Depth of a sloping front, t mm below its upper edge."""
    return FLOOR + (HOOD - FLOOR) * (t - 0.45) / (top - hood - 1.25)


def lean(top, hood):
    """The slope's angle from upright, degrees."""
    return math.degrees(math.atan2(FLOOR - HOOD, top - hood))


def block(name, x, y, z, mat, r=0.0, seg=1):
    """Box between two corners: x, y and z are (from, to)."""
    return geo.box(
        name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, r, seg
    )


def slotted(row, first, count, axis, a, b, pitch=SLOT_PITCH, w=SLOT_W):
    """Cutters of a row of upright slots with round ends."""
    z0, z1 = row
    out = []
    for i in range(count):
        c = first + pitch * i
        out.append(geo.prism("s", geo.rrect(w, z1 - z0, w * 0.49, 2, c, (z0 + z1) / 2), axis, a, b, None))
    return out
