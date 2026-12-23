"""Places inside the cabinet of the ELEA 9003, for the drawing and for the modelling. Sources: elea9003.sources.md, "Inside".

Each of the three bodies (left wing, core, right wing) holds the same module. Module frame, millimetres: looking at the side where the
cards go in, u runs to the right, w into the depth (0 is the face of the coloured frames), z up from the floor. The green frames are
always at the left and the yellow ones at the right; the hinge bay is at the left in the core and in the right wing, at the right in the
left wing."""

ROWS, SLOTS = 7, 23
TOP, ROW = 1500.0, 163.0  # upper edge of the first row, pitch of the rows
OPEN = (20.0, 122.0)  # an opening starts this far under the edge of its row; its height
PITCH, WIDE = 17.6, 407.0  # cards and the opening they stand in
PLATE = 465.0  # width of a coloured frame
NEAR, FAR = 14.0, 44.0  # its margins: away from the rail in the middle, and beside it
RAIL = 37.0
RECESS = 42.0  # from the edge of the body back to the frames
CARD = (121.0, 175.0)  # height, depth
NOTCH = (14.0, 11.0)  # cut out of the two front corners: depth, height
BACK = 184.0  # plane behind the cards
DEEP = 232.0  # the wiring ends here
LONG = 1310.0


class Module:
    """Where the columns stand. hinge "l" or "r": the side of the hinge bay in the view of the cards."""

    def __init__(self, hinge):
        self.hinge = hinge
        a = 305.0 if hinge == "l" else 40.0
        self.green, self.yellow = a, a + PLATE + RAIL
        self.rail = (a + PLATE, a + PLATE + RAIL)
        if hinge == "l":
            self.bay, self.bar, self.strip, self.free = (20.0, 198.0), (198.0, 224.0), (226.0, 302.0), (1274.0, 1304.0)
        else:
            self.bay, self.bar, self.strip, self.free = (
                (1112.0, 1290.0),
                (1086.0, 1112.0),
                (1009.0, 1084.0),
                (6.0, 36.0),
            )

    def column(self, c):
        """(left edge of the frame, left edge of its opening)"""
        return (self.green, self.green + NEAR) if c == "g" else (self.yellow, self.yellow + FAR)


def opening(r):
    """(bottom, top) of the opening of row r, counted from above."""
    z = TOP - ROW * r - OPEN[0]
    return z - OPEN[1], z


def slot(x0, n):
    """Middle of card n in an opening that starts at x0."""
    return x0 + 7.5 + PITCH * n


GAP = {("y", 5)}  # the core at Bibbiena has no frame here
BLOCK = ("g", 0)  # and a grey block with red leads instead of cards here
# cards that come out of the core: id -> (column, row, slot, way out in mm)
PULLED = {"card_shown": ("y", 1, 5, 430.0), "card_two": ("y", 3, 4, 135.0), "card_three": ("y", 3, 9, 95.0)}

# --- the card in the magazine picture: millimetres along its front edge (a, from the left) and away from it (b) --------------------
S = CARD[0] / 1415  # one pixel of the enlarged picture


def spot(x, y):
    return (x - 70) * S, (y - 30) * S


LEFT = (248, 293, 620, 668)  # the four tracks of the left half; the right half mirrors them about x = 775
CONTACT = (400, 455, 508, 563)
COLUMNS = (290, 613, 940, 1265)
TRANSISTORS = (380, 533, 1030, 1165)
# rows seen in the picture (pixels), then the same rows repeated for the part it cuts off: ESTIMATE
PARTS = [
    ("transistor", 438),
    ("tube", 565),
    ("block", 697),
    ("block", 808),
    ("band1", 912),
    ("band2", 1000),
    ("diode", 1075),
    ("band1", 1155),
    ("diode", 1262),
]
PARTS += [("tube", 1390), ("block", 1500), ("band2", 1590), ("band1", 1680), ("diode", 1760)]
