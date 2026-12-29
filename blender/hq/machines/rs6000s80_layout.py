"""IBM RS/6000 Enterprise Server S80: measures shared by the drawings and the model. Millimetres.

In a cabinet x runs from its middle to the right as one looks at it (front or rear), the depth from the plane of its front or rear cover inwards
and z from the floor. Sources: rs6000s80.sources.md.
"""

UNITS = {"io2": -708.5, "io1": 41.5, "cec": 750.0}
Y0 = -520.5
W = {"io2": 650.0, "io1": 650.0, "cec": 567.0}
DEEP = {"io2": 1019.0, "io1": 1019.0, "cec": 1041.0}
H = 1577.0
FOOT = 48.0  # lower edge of the front covers
RACKS = ("io1", "io2")

# --- the system rack ---------------------------------------------------------------------------------------------------------------
CEC = 283.5
SEAM = 75.4
SPLIT = 863.0
COVER = 44.0  # depth of the covers
TOP = 1368.0  # joint of the frame and the top cover
SIDE_Z = 62.0
SLOTS_UP = ((1479, 1516), (1432, 1471), (1387, 1427))
SLOTS_LOW = ((760, 799), (715, 754), (670, 710))
SLOT_X = (-275.0, 74.5)
MESH_UP = (88.0, 248.0, 1386.0, 1515.0)
MESH_LOW = (
    (-271.0, 73.0, 71.0, 452.0),
    (88.0, 248.0, 520.0, 855.0),
    (88.0, 248.0, 467.0, 508.0),
    (88.0, 248.0, 71.0, 454.0),
)
IBM = (201.0, 1526.0, 21.0)  # left end, foot, height
NAME = (86.0, 143.0, 1212.0, 14.0)
DOOR = (76.6, 248.0, 914.0, 1202.0)
BAND = (96.0, 231.0, 1039.0, 1066.0)
PULL = ((95.0, 877.0), (248.0, 877.0), (217.0, 912.0), (95.0, 912.0))
PANEL = (83.0, 235.0, 943.0, 1190.0)  # operator panel behind the door

# --- an I/O rack -------------------------------------------------------------------------------------------------------------------
IO = 325.0
DOOR_D = 98.0
REAR_D = 34.0
RMESH = (-325.0, 112.8, 73.0, 1518.0)
RSLOTS = ((1477, 1516), (1429, 1471), (1383, 1424))
RSLOT_X = 121.6
RIBM = (241.0, 1529.0, 22.0)
RNAME = (129.0, 185.0, 1207.0, 15.0)
BLADE = (120.0, 287.0, 78.0, 1201.0)  # the long slanting panel
GROOVE = 10.0
RBODY_Z = 100.0
U = 44.45
EIA = 1556.0  # top of the 32 units
MID = -60.0  # middle of the 19-inch opening
PANEL_W = 482.6
DRAWERS = (EIA, EIA - 10 * U)  # their upper edges
FILL = ((EIA - 20 * U, 4), (EIA - 24 * U, 5), (EIA - 29 * U, 3))
FACE = 124.0  # depth of the mounting plane
DRAWER_D = 843.0
PDU = (-247.0, -200.0, 137.0, 582.0)  # seen from the rear
PDU_BOX = (-303.0, -192.0, 134.0, 940.0)

# service drawings of the drawer: millimetres a pixel, and the pixel of its lower left corner
FPX = (0.5745, 0.585, 150.0, 975.0)
RPX = (0.5572, 0.5627, 1143.0, 735.0)


def fx(x):
    return (x - FPX[2]) * FPX[0]


def fz(z):
    return (FPX[3] - z) * FPX[1]


def rx(x):
    return (x - RPX[2]) * RPX[0]


def rz(z):
    return (RPX[3] - z) * RPX[1]


def world(unit, x, d, z, rear=False):
    """A point of a cabinet in the space of the row."""
    x0 = UNITS[unit]
    return (x0 - x, Y0 + DEEP[unit] - d, z) if rear else (x0 + x, Y0 + d, z)


PRIMARY = ("io1", 0)  # the drawer with the service processor, the diskette and CD-ROM drives


def drawers():
    """(rack, number from the top, upper edge) of the four drawers."""
    return [(r, i, z) for r in RACKS for i, z in enumerate(DRAWERS)]
