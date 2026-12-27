"""IBM Deep Blue: measures shared by the drawings and the model. Millimetres.

In a frame x runs from its middle to the right as one looks at it (front or rear), the depth from the plane of the frame inwards (what
stands in front of it is negative) and z from the floor. Sources: deepblue.sources.md.
"""

PITCH, DEEP, H = 1118.0, 915.0, 2007.0
FRAMES = {"left": -PITCH / 2, "right": PITCH / 2}
Y0 = -454.0  # plane of the frames' front
Y1 = Y0 + DEEP
HALF = 356.0  # half the frame without covers

# front door: plan of its right half from the groove outwards (x, depth), and its height
DOOR = [(0, -34), (3, -34), (22, -62), (343, -62), (367, -38)]
DOOR_Z = (405.0, 2007.0)
SIDE = [(369, -36), (392, -8), (392, 915)]  # side cover
SEAM = 452.0  # upright groove halfway along the side cover
BAND = (343.0, 405.0, -22.0)  # the printed strip between door and skirt: z, z, depth
SKIRT = (457.5, 25.0, 343.0, -105.0, -1.0)  # half width, z, z, depth of its front and of its joint with the side skirts
REAR = [(0, -103), (300, -42), (367, -30), (367, -4)]  # rear door from its middle outwards, depth from the rear plane
REAR_Z = (40.0, 2007.0)

HOLE = (8.248, 4.762)  # pitch of the perforation: two columns, one row
IBM = (-300.0, 1907.0, 35.5)  # left end, foot, height
NAME = (172.0, 298.0, 1905.0, 1932.0)  # RS/6000 SP: from, to, foot, top of the capitals
OVAL = (252.0, 1603.0, 78.0, 56.0)  # middle and size of the plate on the door
OVAL_SKIRT = (366.0, 283.0)
LATCH = ((-293, 1850), (-293, 529))  # plates of the lock behind the mesh
HINGE = (1690, 558)
RAIL = 292.0  # bright edge of the mounting rails

# --- what stands in the frame ------------------------------------------------------------------------------------------------------
U = 44.45
ROWS = [1931.0 - 4 * U * (i + 1) for i in range(8)]  # foot of each drawer, from the top
PANEL = (605.0, 175.0)  # face of a drawer
THIN = (302.0, 175.0)  # face of a thin node
BODY = (285.0, 158.0, 684.0)
WIDE_BODY = (572.0, 170.0, 670.0)
SWITCH_Z = 419.0
SWITCH = (605.0, 87.0)
POWER_Z = 152.0
POWER = (590.0, 266.0)
FACE = 8.0  # how far the faces stand behind the plane of the frame
BACK = 239.0  # and the backs of the nodes before its rear plane
WIDE = {"left": (), "right": (6, 7)}  # drawers with one wide node in place of two thin ones, counted from the top

# marks on the faces, x and z from the middle of the face and from its foot
HANDLE = (0.0, 41.0, 134.0)
GREEN, YELLOW = (21.0, 143.0), (21.0, 131.0)
WIDE_HANDLES = (-155.0, 120.0)
WIDE_GREEN, WIDE_YELLOW = (-236.0, 66.0), (-222.0, 66.0)
SWITCH_GREEN, SWITCH_YELLOW = (-262.0, 58.0), (-262.0, 44.0)
MAINS = (-473.0, -343.0, 345.0, 389.0, -125.0)  # box of the main switch: x, x, z, z, depth of its front
MAINS_LAMP = (-425.0, -20.0)
SUPPLY_LAMPS = [(-196.0, 232.0 - 9 * i) for i in range(10)]  # frame supervisor card, seen from behind


def world(frame, x, d, z, rear=False):
    x0 = FRAMES[frame]
    return (x0 - x, Y1 - d, z) if rear else (x0 + x, Y0 + d, z)


def nodes(frame):
    """(name, kind, middle of the face, foot) of every node, counted as IBM does, from the lower left."""
    out = []
    for i, z in enumerate(ROWS):
        slot = 2 * (7 - i) + 1
        if i in WIDE[frame]:
            out.append((slot, "wide", 0.0, z))
        else:
            out += [(slot, "thin", -THIN[0] / 2 - 0.4, z), (slot + 1, "thin", THIN[0] / 2 + 0.4, z)]
    return out
