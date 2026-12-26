"""Sizes of the CM-5 in millimetres: see cm5.sources.md, "Sizes". A cabinet has a frame of its own: x from its left end (0) to its
right (1753), y from the smooth front (0) to the end plate at the rear (813), z from the floor. Cabinet 0 is the leftmost and foremost."""

W, D, H = 1753, 813, 2184
PROUD = 843  # rear face of the louvred door, outside the outline of the plans
STEP = (1664, 533)  # from one cabinet to the next
COUNT = 3
ORIGIN = (-(W + STEP[0] * 2) / 2, -(D + STEP[1] * 2) / 2)

KICK = (62, 390)  # front skirt; the covers begin 6 mm above it
COVER = (396, 1990)
CAP = (1996, H)
SPLIT = 546  # left edge of the sliding cover
RETURN = 256  # how far it goes round the corner
LEFT_RETURN = 290  # the same for the narrow panel of the first cabinet
SHEET = 28
LEFT = 14  # left end of the smooth panels

WINDOW = (256, 516, 423, 1978)  # y0, y1, z0, z1
WINDOW_X = 1731
ROOF = 2122  # also the top of the strip above the window

REAR = 806  # tips of the louvres
REAR_BACK = 792
REAR_KICK = 440
LOUVRE = 16  # from slat to slat, both ways
FIN = 5
CORNER = (40, 158, 294, 778)  # plain corner above the louvred door: x0, x1, y0, y1
DOOR = (530, 298, 62, 2022)  # rear leg to x, end leg to y, z0, z1
TOWER = (526, D, 1643)  # end plate of the last cabinet: y0, y1, and how far its return comes in x

BAY = (50, 536, 320, 718)  # room behind the door, the power supplies: x0, x1, y0, face of the supplies in y

# lamps: four boards of 32 rows of 16, rows in two groups of eight
BOARD_X = 1686
BOARDS, ROWS, COLS = 4, 32, 16
BOARD_H = 322.0
GRID_Y, GRID_Z = 307.0, 530.0  # corner of the grid of lamps
PITCH_Y, PITCH_Z = 9.3, 9.95
MIDDLE = 4.2  # extra room between the two groups
LENS = (7.4, 4.6)
BOARD_Y = (277, 492)  # the board with its frame


def origin(i):
    return (ORIGIN[0] + STEP[0] * i, ORIGIN[1] + STEP[1] * i, 0)


def right(i):
    """The rear reaches the end plate on the last cabinet, the next cabinet on the others."""
    return TOWER[2] if i == COUNT - 1 else STEP[0] - 4


def lamp_at(board, row, col):
    """Centre of a lamp (y, z); row 0 is the lowest of a board, column 0 the foremost."""
    y = GRID_Y + PITCH_Y * (col + 0.5) + (MIDDLE if col >= COLS // 2 else 0)
    return y, GRID_Z + BOARD_H * board + 1.8 + PITCH_Z * (row + 0.5)
