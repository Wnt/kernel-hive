"""GRAPHIC-2 console: all measures in millimetres. x = 0 in the middle, front -Y, floor z = 0; y = 0 is the plane in which the outer bays
of the PDP-7 have their front, as in pdp7_layout.py. Where each number comes from: graphic2.sources.md."""

import math

H, D = 1756.0, 687.4
BAY = 504.8
END = 27.0  # end panel
HX = BAY / 2
W = BAY + 2 * END
MID = -157.9  # front edge of the bay
IN = 482.6  # panels of 19 inches
FACE = -147.0  # front of the panels
SIDE = 11.0  # plates at the sides
SKIRT, DOOR0 = 56.0, 78.0

# heights on the front
KICK0, KICK1 = 54.0, 200.0
LOW1 = 628.0  # top of the dark panel under the table
TABLE, THICK = 698.5, 48.0  # 27 1/2 in
TW, TD = 495.3, 489.0  # 19 1/2 x 19 1/4 in
RECESS1 = 1200.0  # top of the dark opening over the tube plate
STRIP1 = 1238.0
UP1 = H - 9.0

# tube plate: 30 degrees from upright, the lower edge in front
TILT = 30.0
PLATE = (480.0, 465.0, 6.0)
PC = (0.0, -134.75, 911.0)  # its middle
TUBE = 178.0  # radius of the opening for the 16ADP7A
RADIUS = 1016.0  # of the glass, 40 in
APEX = 6.0  # the glass lies this far behind the face of the plate
RASTER = (238.0, 238.0)  # the picture inside the round glass
KNOB = (-214.0, -183.0)
SCREWS = (159.0, 217.0)  # beside the middle and above it: the two screws of the plate
# dark sheet between the name strip and the tube plate, with the oval hole through which the light pen's cord comes out
BROW = {"y": -12.0, "z0": 1092.0, "hole": (182.0, 1146.0, 20.0, 33.0)}
RIB = 3.3  # pitch of the ribs of the upper panel

# on the table
T0 = MID - TD - 1.0  # front edge
KEYS = {"x": -48.0, "y": T0 + 14.0, "w": 330.0, "d": 158.0, "front": 20.0, "rear": 50.0}
BOX = {"x": -80.0, "y": T0 + 196.0, "w": 296.0, "d": 82.0, "front": 22.0, "rear": 38.0}
BUTTON, PITCH = 23.0, 32.5
PEN = {"x": 192.0, "y": T0 + 52.0, "d": 170.0}


def slope(b):
    """Angle in degrees of the top of KEYS or BOX."""
    return math.degrees(math.atan2(b["rear"] - b["front"], b["d"]))


U = 19.05


def keyrows():
    """(legends (lower, upper), x, y, width) of each key in mm from the upper left corner; y runs to the typist. An ASCII keyboard in
    the order of the Teletype Model 33: ESTIMATE."""
    r1 = [*zip("1234567890", "!\"#$%&'() ", strict=True), (":", "*"), ("-", "="), ("RUB\nOUT", "")]
    r2 = [("ESC", ""), *((c, "") for c in "QWERTYUIO"), ("P", "@"), ("LINE\nFEED", ""), ("RETURN", "", 1.5)]
    r3 = [("CTRL", ""), *((c, "") for c in "ASDFGHJ"), ("K", "["), ("L", "\\"), (";", "+"), ("REPT", "")]
    r4 = [
        ("SHIFT", "", 1.5),
        *((c, "") for c in "ZXCVB"),
        ("N", "^"),
        ("M", "]"),
        (",", "<"),
        (".", ">"),
        ("/", "?"),
        ("SHIFT", "", 1.5),
    ]
    out = []
    for n, (row, x) in enumerate(((r1, 0.0), (r2, 0.25), (r3, 0.5), (r4, 0.25))):
        for low, up, *w in row:
            out.append(((low, up.strip()), x * U, n * U, (w or [1])[0] * U))
            x += (w or [1])[0]
    return [*out, (("", ""), 2.75 * U, 4 * U, 8 * U)]


KW, KH = 13.75 * U, 5 * U
