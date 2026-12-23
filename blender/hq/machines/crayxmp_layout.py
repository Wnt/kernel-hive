"""CRAY X-MP/48: all measures, in millimetres. Axis of the C at the origin, floor z = 0, front -Y. An angle `phi` runs from the front
(-Y) toward +X, so a part built round phi = 0 is simply turned by phi about z. Where each number comes from: crayxmp.sources.md."""

import math

STEP = 22.5  # one column
R = 762.0  # corners of the column ring, doors on
RIN = 275.0  # corners of the ring inside the C
R_END, R_END_IN, END = 739.0, 280.0, 146.25  # corners of the two end cabinets, and their angle
RB = 1397.0  # corners of the seats; the front covers lie 12 further in
RW = 1349.0  # corners of a bare power wedge
H = 1956.0
DOOR = (449.0, 1956.0)
SAG = 14.0  # the doors are hollow
RAIL, SIDE = 17.0, 18.0  # door frame
SEAT, CROWN, LIP, SKIRT = 446.0, 36.0, 408.0, 33.0  # seams of the seat, height of its crown over them, underside of the lid, black foot

COLS = "BYBYBOYBYBYB"  # doors from phi = -135: blue, yellow, open
OPEN = COLS.index("O")
WEDGE = -22.5  # middle of the bench wedge with the clear covers

MODULES, PITCH, STACK0 = 72, 1416.0 / 72, 483.0  # module stack of a column, from STACK0 up
PANEL = (36.0, 346.0, 1694.0, 1813.0)  # opening of the control panel and the name plate: from the outer corner, height
BLANK = (156.0, 340.0, 1048.0, 1368.0)  # cover where the bridge to the I/O Subsystem went in

CHORD = R * math.cos(math.radians(STEP / 2))  # from the axis to the middle of a door's chord
HALF = R * math.sin(math.radians(STEP / 2)) - 4.2  # half a door
CHORD_IN = RIN * math.cos(math.radians(STEP / 2))
HALF_IN = RIN * math.sin(math.radians(STEP / 2)) - 0.3


def polar(r, phi):
    a = math.radians(phi)
    return r * math.sin(a), -r * math.cos(a)


def phi(i):
    """Middle of column i."""
    return -135 + STEP * (i + 0.5)


def hollow(x):
    """Depth (y) of a door's face at x, in the door's own frame."""
    return -(CHORD - SAG * (1 - (x / HALF) ** 2))
