"""DEC PDP-1: all measures, in millimetres. Own frame: middle of the console end's face at the origin, floor z = 0, front -Y, the row of four
bays runs back along +Y; `SHIFT` centres the exhibit at the end. Where each number comes from: pdp1.sources.md."""

SHIFT = (-1141.0, -822.0, 0.0)
W = 343.0  # half width of the main frame
H = 1765.0
L = 2096.0
BOT = 52.0  # underside of the sheets; casters below
KICK = 207.0  # top of the grey foot plate
S1, S2, S3 = 1609.0, 1295.0, 1088.0  # seams of the console end: under the header, over and under the tape reader
LIP = 7.0  # front edge of the frame strip
SHELF = (304.0, 438.0, 39.0, 694.0)  # half width in front, depth, thickness, top
SHELF_WALL = 340.0  # half width at the wall: the shelf tapers

DOOR0, DOORW, DOORS = 40.0, 252.0, 8  # first door from the console end, pitch, doors a side
DOORZ = (72.0, 1733.0)
TOPSTRIP = 1737.0

# operator panel: three folds seen from the side (y, z) and half widths there
A, B, C = (-15.2, 1041.0), (-59.5, 803.0), (-89.2, 752.7)
WA, WB, WC = 231.5, 252.4, 232.0
PITCH = 12.6  # lamps and switches of a register
COL = [-202.2 + PITCH * i for i in range(18)]
ROWS = {"pc": 49.0, "ma": 74.0, "mb": 99.4, "ac": 124.8, "io": 150.1, "ad": 175.6, "tw": 201.3}  # down the slope from A
MID_X, MID_V = 49.5, [49.5 + 12.6 * i for i in range(13)]
RIGHT_X = [123.4 + 12.7 * i for i in range(6)]
LEDGE = [
    (-190.1, "START"),
    (-152.3, "STOP"),
    (-114.3, "CONTINUE"),
    (-76.5, "EXAMINE"),
    (-38.4, "DEPOSIT"),
    (-0.9, "READ IN"),
    (113.2, "READER"),
    (150.8, "TAPE FEED"),
]
LEDGE_V, LEDGE_TEXT = 22.3, 9.2  # down the ledge from B

HEAD = (-120.0, 120.0, 1616.0, 1735.0)  # the printed part of the header: x0 x1 z0 z1
HEADY = 13.0  # the header lies this far behind the frame's edge
SLOT = (193.0, 225.0)  # tape slot of the punch panel
RACK = (-296.0, -14.0, 1332.0, 1561.0)  # tape rack
TAPE = (236.0, 25.4)  # what is seen of a folded tape's front, and its width
TAPES = {0: "Spacewar!", 1: "Minskytron", 2: "Snowflake", 3: "Expensive Typewriter"}  # place in the rack -> what is written on the tape

TTABLE = {"at": (372.0, -465.0), "size": (762.0, 508.0), "top": 669.0, "t": 32.0}
DTABLE = {"at": (1357.0, -455.0), "size": (1270.0, 864.0), "top": 669.0, "t": 34.0}
TYPE = {"at": (1012.0, -170.0, 669.0), "rz": -4.0}
HOOD = {"at": (1837.0, -168.0, 998.0), "rz": -5.0, "tilt": 12.9}
# hood in its own frame, front edge at y = 0: half widths and half heights, front and rear
FRONT = (216.0, 273.0, 217.0)  # top edge, middle, height
REAR = (162.0, 206.0, 165.0)
DEEP_T, DEEP_B, GAP = 663.0, 631.0, 9.5
FACE = 41.0  # the blue face lies this far inside
TUBE = 178.0  # radius of the opening
