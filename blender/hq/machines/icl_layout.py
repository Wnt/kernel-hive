"""Measures of the ICL TeamServer Hi shared by its files. Millimetres; x 0 the middle, y 0 the face of the lower front (rear +y), z 20 the top of the floor plate.
Cameras fitted to two brochure photos of the cabinet, scale and inside from ICL's own drawing of it in obServer: icl.sources.md.
"""

import bisect

AT = (
    0.0,
    -308.0,
    8.0,
)  # where that frame stands on the floor of the set; the plate rides on castors, so z 0 lies 8 mm up
W, D = 290.0, 668.0
Z1, Z2 = 115.0, 716.0  # lower edge of the body; top of the left side panel
STRIP = 11.0  # depth of the front mouldings along the sides
SEAM = 563.0  # joint between the lower front and the drive panel; obServer draws the same line
RX, RY = 139.0, 12.0  # recess of the door: half width, depth
UNIT = 2.317  # one unit of obServer's drawing: 300 from the floor plate to the top

# top edge of the door from the straightened photo: it climbs from the left corner and is nearly level at the right
TOP = [
    (-134, 730.5),
    (-101, 740.6),
    (-76, 747.0),
    (-50, 752.0),
    (-20, 756.1),
    (10, 758.9),
    (40, 761.0),
    (77, 762.1),
    (111, 760.6),
    (134, 758.6),
]
DOOR = {"x": 134.0, "z0": 445.8, "y0": -3.0, "y1": -14.0, "bow": 4.0, "strip": (505.6, 516.6)}
DROP = -300.0  # how far the door slides down
BADGE = (106.0, 696.0, 41.0, 44.0)

# the lower front's square holes, row by row from the top: read off the straightened photo, one sign a cell
HOLES = [
    ".#.###.###.###.###.###.###.###.###.###.#.",
    "#.##.###.###.###.###.###.###.###.###.##.#",
    ".#.###.###.###.###.###.###.###.###.###.#.",
    "#.##.###.###.###.###.###.###.###.###.##.#",
    ".##.##.###.###.###.###.###.###.###.##.##.",
    "#.##.##.#.#.#.##.##.#.##.##.#.#.#.##.##.#",
    ".#.##.##.#.#.##.##.#.#.##.##.#.#.##.##.#.",
    "#.##.#.##.#.##.##.#.#.#.##.##.#.##.#.##.#",
    ".#..#.##.#.#.##.##.#.#.##.##.#.#.##.#..#.",
    "#.#..#..#.#.#..#..#.#.#..#..#.#.#..#..#.#",
    "...#...#.#.#..#..#.#.#.#..#..#.#.#...#...",
    ".#...#..#...#...#...#...#...#...#..#...#.",
    "#..#......#...#...#...#...#...#......#..#",
]
HOLE, PX, PZ, HZ0 = 3.7, 6.8, 6.6, 430.0  # side of a hole, pitches, height of the first row

# plinth and floor plate
PW, PY0, PY1 = 138.5, 15.0, 678.0
BASE = 20.0
RISE = [
    (0, 20.0),
    (538, 20.0),
    (549, 25.0),
    (560, 35.0),
    (572, 45.0),
    (586, 52.0),
    (603, 57.5),
    (640, 63.0),
    (680, 66.0),
    (720, 67.0),
]
WHEEL = (219.0, 628.0, 24.8)  # x, y, radius
SLOTS = [(195, 494), (195, 329), (195, 164), (21.5, 605), (21.5, 416), (21.5, 232)]  # fasteners of the left side panel
COVER = (-1.0, 638.0)  # front and rear edge of the top cover
JOINTS = (26.0, 191.0)  # its two joints

# drive panel (ESTIMATE but for the order and the places, which are obServer's)
BX, BW, BH = -8.0, 149.0, 41.6  # middle and width of the bays, height of one
BAYS = (666.4, 624.8, 583.2)  # lower edges: exchangeable media 1 to 3
KEY = (104.0, 650.0)
BUTTON1, BUTTON2 = (29.0, 573.0), (96.0, 697.0)

# rear, ESTIMATE
REAR = 637.0  # face of the rear plate, 31 mm inside the edges of the side panels
EXHAUST = (-120.0, 120.0, 606.0, 700.0)
CABLES = (-20.0, 120.0, 538.0, 588.0)
INLET = (-78.0, 91.0)


def line(pts, x):
    xs = [p[0] for p in pts]
    if x <= xs[0]:
        return pts[0][1]
    if x >= xs[-1]:
        return pts[-1][1]
    i = bisect.bisect_right(xs, x)
    (a, u), (b, v) = pts[i - 1], pts[i]
    return u + (v - u) * (x - a) / (b - a)


def crest(x):
    """Height of the door's top edge."""
    return line(TOP, x)


def lid(x):
    """Upper face of the top cover: the door's line, carried on to the sides."""
    if x < -134:
        return 727.0 - (-134 - x) * 0.36
    return crest(x) - 2.0 - max(0.0, x - 134) * 0.12


def ground(y):
    """Top of the floor plate, which sweeps up over the wheels at the rear."""
    return line(RISE, y)


def cells():
    """Middles of the holes of the lower front."""
    return [((i - 20) * PX, HZ0 - r * PZ) for r, s in enumerate(HOLES) for i, c in enumerate(s) if c == "#"]


# --- inside, from obServer's drawing and TH99's line drawings of the three boards; what neither shows is ESTIMATE

WALL = 216.0  # front face of the wall between drives and boards
SHELF = 594.0  # shelf under the exhaust space
HATCH = 150.0  # floor of the board space, over the power supply
COLS, ROWS = (-82.5, -27.5, 27.5, 82.5), (460.0, 335.0, 210.0)  # middles of the twelve disk places
DISK = (25.4, 147.0, 101.6)  # a 3.5-inch disk on edge
CAGE = (113.0, 26.0, 174.0, 131.0, 529.0)  # half width, front, rear, lower, upper edge
PLANE = 180.0  # face of the disk backplane
CCS = (116.0, 35.0, 167.0, 409.0, 525.0)  # face in x, then y and z from to
BOARD = (355.0, 305.0)  # main board: along z, along y
BOARD_AT = (-10.0, 250.0, 165.0)  # its solder side in x, front edge in y, lower edge in z
BPX, BPY = 355.0 / 840, 305.0 / 652  # millimetres a pixel of TH99's drawing
EISA = (42, 87, 130, 174, 218, 261, 305, 349)  # its slots, rows in that drawing
CARD_PX = 0.4226  # millimetres a pixel of TH99's card drawings: a SIMM socket gives it
SUPPLY = (-100.0, 100.0, 255.0, 535.0, 28.0, 112.0)
FANS = ((0.0, 216.0, 662.0), (0.0, 388.0, 596.0))  # upright one at the wall, lying one on the shelf
VGA = (45.0, 413.0, 523.0)  # socket of the graphics card, looking up
KEYS_IN, MOUSE_IN = (-1.0, 531.6, 521.0), (13.0, 531.6, 521.0)


def board(px, py):
    """A point of TH99's main board drawing in millimetres of the board: along it (up in the cabinet) and across (forward)."""
    return (px - 13) * BPX, (667 - py) * BPY
