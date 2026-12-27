"""Sizes of the CM-2 in millimetres: origin on the floor in the middle of the machine, front (the side with the control panel) -Y.

Eight cubes in four towers. The two halves mirror each other left to right and front to back. Sources: cm2.sources.md."""

W, D, H = 1473.0, 1448.0, 1575.0
FACE = D / 2  # front of the doors
SIDE = W / 2  # outside of the side covers
THICK = 19.0  # doors and side covers
GAP_X, GAP_Y = 54.0, 45.0  # half of the channel between the towers, seen from the front and from the side
DOOR = (GAP_X, 714.0)  # x of a door
COVER = (GAP_Y, 703.0)  # y of a side cover
CUBES = ((140.0, 803.0), (911.0, H))  # lower and upper
FRAME_X, FRAME_Y = SIDE - THICK - 5, FACE - THICK - 5  # the steel frame behind the covers
WALL_X, WALL_Y = GAP_X + 3, GAP_Y + 3  # sides of a tower in the channels
CHANNEL = 53.0  # half the width of what stands in the front and rear channel; it comes out between the doors
FIN_X, FIN_Y = 663.0, 650.0  # front edges of the fins, half way in
FIN_DEEP = 26.0
BASE = (3.0, 590.0, 640.0, 12.0, 133.0)  # x from, x to, y to, z from, z to
CAP = (1482.0, 1562.0)  # slotted cap at the top of the channel
PITCH = 13.0  # fins of the channel
SPINE = (165.0, 893.0, 1480.0)  # lower end, joint and upper end of the channel fins
CONTROL = (75.0, 145.0, 1204.0)  # plate: width, height, middle
STOP = (49.0, 71.0, 971.0)
LOCK_Y, LOCK_Z = 691.0, (762.0, 954.0)

# lamps: 16 boards of 32 behind each door
ROWS, COLS = 32, 16
SLOT, STEP = 20.32, 12.7
FIRST_X = 149.0  # board nearest to the middle of the machine
TOP = 145.0  # top row below the top of the door


def board_x(c):
    """Distance of board c (0 nearest to the middle) from the plane between left and right: two blocks of 8, four other slots between."""
    return FIRST_X + SLOT * (c if c < 8 else c + 4)


def lamp_z(cube, r):
    return CUBES[cube][1] - TOP - STEP * r


TOWERS = tuple((sx, sy) for sy in (-1, 1) for sx in (-1, 1))  # front left, front right, rear left, rear right
