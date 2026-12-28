"""Places of the IBM 3350 string, a Model A2 with a Model B2 at its right. Millimetres, floor at 0, front -Y.

Overall sizes: IBM GC22-7064. Heights and depths of the front were solved from a photo's own camera (dasd_ibm3350.sources.md).
"""

W, F, D, H = 1143.0, -425.0, 425.0, 1181.0
PITCH = 533.5
MODULE = 1067.0
LEFT = tuple(-MODULE + PITCH * n for n in range(4))  # left edge of each drive
DOOR = -416.0  # front of the blue doors
DOOR_Z = (100, 870)
REAR_Z = (100, 895)
LID = ((-425, 888), (-425, 1097), (-359, 1125), (-11, 1152), (84, 1172), (84, 1142), (-11, 1122), (-359, 1095), (-383, 1084), (-383, 888))  # fmt: skip
HINGE = (88, 1176)  # y, z of the lids' hinge
GLASS = (35, 497, 917, 1094)  # x from the drive's left edge, then z
RECESS = (24, 508, 900, 1118)
PANEL = (347, -346, 1126, 36, 175, 80)  # operator panel: x, y, z of its lower left corner, tilt, width, height
BADGE = (382, 491, 812, 833)
POWER = (382, 490, 730, 800)
HDA = (-160, 925)  # y of the spindle and z of the foot of the head disk assembly
SPLIT = 90  # the rear cover begins here
ADDRESS = ("150", "151", "152", "153")


def middle(n):
    return LEFT[n] + PITCH / 2
