"""Places inside the opened CRAY X-MP: which columns and bench wedges open, the module with its two boards in millimetres, the shelves.
Module frame: x across, middle 0; y from the front edge of the copper tab (0) to the rear; z up from the middle of a copper plate.
Chips were read in the pixels of two photos of one module (`xmp-XMPboard-1.jpg`, `-2.jpg`, corners of the board known, 6 x 8 in)."""

from machines import crayxmp_layout as lay

DOORS = (4, 5, 6)  # columns whose outer door comes off, counted from 0: blue, clear, yellow
INNER = (4, 5, 6, 7)  # bays whose cover inside the C comes off
SEAT = 22.5  # the bench wedge that opens; the clear one stands at -22.5

EDGE = lay.PITCH / 2  # copper plates of a column: two a module
EDGES = 2 * lay.MODULES
SHELF = 4  # plates between two shelves
EMPTY = {4: 0, 6: 8}  # empty shelves at the foot of a column
CELL = (-104.0, 75.0)  # between the cold bars, column frame
MID = -14.5
FRONT = -719.0  # front edge of the tabs, column frame
BACK = -479.0  # where the connectors of the chassis stand
APART, WHOLE = 98, 66  # lower plate of the module that is taken apart, and of the one that is only drawn out

BOARD = (152.4, 203.2)
B0 = 19.0  # front edge of the boards
PLATE = (173.4, B0, 229.0)  # width, from, to
TAB = 110.0
THICK, LAM = 3.2, 1.1
ARM = (61.0, 98.0)

A_CORNERS = ((174, 262), (1050, 285), (1052, 1432), (168, 1415))  # tl tr br bl
A_ROWS = (
    (338, (290, 360, 424, 510, 640, 795, 927)), (425, (292, 359, 425, 510, 577, 643, 707, 795, 862)),
    (510, (230, 294, 360, 424, 510, 575, 641, 705, 795, 862)), (612, (424, 509, 575, 640, 705, 795, 994)),
    (698, (227, 292, 358, 424, 508, 574, 640, 705, 795, 862)), (785, (795, 927)), (887, (225, 291, 355, 420, 572, 795, 862)),
    (975, (225, 288, 506, 572, 636, 701)), (1062, (220, 287, 417, 505, 570, 636, 701, 860)), (1168, (285, 415, 505, 571, 636, 701)),
    (1254, (218, 283, 349, 502, 569, 792, 926)), (1342, (283,)),
)  # fmt: skip
D_CORNERS = ((157, 245), (1052, 250), (1052, 1435), (160, 1415))
D_ROWS = (
    (318, (208, 275, 340, 790, 855)), (410, (208, 275, 341, 406, 498, 564, 630, 697, 790, 857, 925, 995)),
    (498, (208, 275, 341, 406, 498, 564, 630, 697, 790, 857, 925)), (600, (208, 275, 341, 498, 564, 630, 697, 790, 925)),
    (690, (410, 498, 564, 630, 697, 790, 857, 925, 993)), (780, (343, 409, 498, 564, 630, 697)),
    (886, (209, 277, 343, 409, 498, 564, 630, 697, 790, 857, 925, 996)), (972, (277, 409, 498, 564, 630, 697, 790, 857)),
    (1064, (409, 498, 564, 630, 697, 790, 857, 925)), (1168, (498, 564, 630, 697, 790, 857, 1000)), (1260, (342, 498, 564, 630, 697, 860, 1000)),
)  # fmt: skip
NUTS = [
    (x, y) for y in (5.0, 53.0, 101.0, 149.0, 198.0) for x in (4.0, 51.0, 99.0, 148.0)
]  # from the upper left corner
CHIP = (9.7, 7.3, 2.0)


def chips(which):
    """Middles of the chips in mm from the upper left corner of the board, as one looks at its face, connector pins up."""
    tl, tr, br, bl = A_CORNERS if which == "a" else D_CORNERS
    out = []
    for y, xs in A_ROWS if which == "a" else D_ROWS:
        for x in xs:
            u, v = 0.5, 0.5
            for _ in range(8):  # invert the bilinear map
                left, right = tl[0] + (bl[0] - tl[0]) * v, tr[0] + (br[0] - tr[0]) * v
                u = (x - left) / (right - left)
                top, low = tl[1] + (tr[1] - tl[1]) * u, bl[1] + (br[1] - bl[1]) * u
                v = (y - top) / (low - top)
            out.append((u * BOARD[0], v * BOARD[1]))
    return out


def edge_z(e):
    """Height of the middle of copper plate e in a column."""
    return lay.STACK0 + (e + 0.5) * EDGE
