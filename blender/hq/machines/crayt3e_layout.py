"""Sizes of the Cray T3E in millimetres: see crayt3e.sources.md, "Sizes". A cabinet has a frame of its own: x to the right as seen from the
control end, y from the control end (0) to the module end (2093), z from the floor. Numbers in capitals below are read from the maker's outline
drawing; X() and Y() take them to the sizes that the maker gives in words."""


def X(v):
    return v * 0.9941


def Y(v):
    return (v - 3) * 0.9938


W, D, H = 1016, 2093, 1981
LEVELS = (507, 992, 1496)  # where the steps of the control end and right side begin
LOW = (493, 989, 1485)  # the same on the left side and module end
FOOT = 6
KICK = 76  # seam near the floor on both end doors

SEAMS = (Y(108), Y(936), Y(1238), Y(1704), Y(2001))  # joints between the covers of a side
GAP = 2.2  # half a joint
FRONT_BACK = Y(98)  # inner face of the door at the control end: photos show a wider dark joint here than the drawing
REAR_BACK = Y(2005)  # inner face of the door at the module end
INNER = (X(104), X(921))  # inner faces of the side covers
PANEL = 38  # least thickness of a side cover
ROOF = 1981
SLOTS = ((X(265), X(365)), (X(678), X(777)))  # openings in the roof, x
SLOT_Y = (Y(475), Y(915))

# red strips of the control end: x from the left, z from the top, depth of each of the four steps
STRIP_X = ((278, 330), (332, 384), (387, 439), (442, 493))
STRIP_Z = ((1444, 1496), (1393, 1442), (1338, 1387), (1284, 1333))
STRIP_Y = (3, 5, 8, 11)
PLATE = (493, 1003, 992, 1284, 15)  # name plate: x0, x1, z0, z1, depth

# lettering on the name plate: x0, x1, foot, height
WORDS = {"CRAY": (580, 747, 1224, 22), "T3E": (792, 921, 1224, 22), "900": (792, 921, 1168, 28.5)}

# the two cabinets: the maker's plan of a two-cabinet system
APART, STAGGER = 254, 828
WIDE, LONG = 2 * W + APART, D + STAGGER
COUNT = 2


def world(i):
    """(offset, turn) of cabinet i: the second one stands the other way round."""
    if i == 0:
        return (-WIDE / 2, -LONG / 2, 0), 0
    return (WIDE / 2, LONG / 2, 0), 180


def to_world(i, p):
    (ox, oy, _), rz = world(i)
    s = -1 if rz else 1
    return (ox + s * p[0], oy + s * p[1], p[2])


LINK = (-APART / 2 - 1, APART / 2 + 1, (SEAMS[2] - LONG / 2 + 4, SEAMS[3] - LONG / 2 - 4))

# behind the door of the control end
BOX_Y = 146  # face of the plates
WACS = (1382, 1938)
STRIP = (1152, 1378)
ACCESS = (44, 1148)
SWITCHES = (516, 886, 1412, 1858)  # printed plate with the display: x0, x1, z0, z1

# behind the door of the module end
SLOTS_N, PITCH, FIRST = 35, 50.0, 96.0
MOD_X = (343, 673)
MOD_Y = 1846
CLOCK = 18  # slot of the clock module, counted from 1 at the floor


def right(y, z):
    """Outer face of the right side at (y, z), drawing numbers: x."""
    n = sum(z < lv for lv in LEVELS)
    for k, end in ((3, 570), (2, 1066), (1, 1564)):
        if n >= k and y < end:
            return 1022 - 19 * k
    return 1022


def left(y, z):
    """Outer face of the left side: x."""
    n = sum(z < lv for lv in LOW)
    for k, begin in ((3, 1581), (2, 1055), (1, 526)):
        if n >= k and y > begin:
            return 57 - 19 * k
    return 57
