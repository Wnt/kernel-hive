"""Places of the Symbolics 3600, millimetres: origin on the floor under the middle, front -Y, x to the right as seen from the front.

Size 610 x 1676 x 864 from Symbolics' brochure of July 1983. The front is read off a square photo of a real machine through `fx` and `fz`,
the rear I/O panel off a square photo of the same machine through `rx` and `rz`. Sources: symbolics3600.sources.md.
"""

W, H, FRONT, BACK = 305.0, 1676.0, -432.0, 432.0
SKIN = 30.0  # thickness of the doors and side covers round the inner cabinet
BODY = 272.5  # half the width of the inner cabinet
Y0, Y1 = FRONT + SKIN + 2, BACK - SKIN - 2  # front and rear plane of the inner cabinet
CROWN, DOOR, SILL, PLINTH = (
    1468.0,
    1463.0,
    138.0,
    76.0,
)  # underside of the top, top and foot of the doors, underside of the plinth
WAIST = 453.0  # joint of the rear door and the I/O panel, level with the foot of the grille
HINGE = (-W + 2.2, FRONT + SKIN - 1.5)
REAR_HINGE = (W - 2.2, BACK - SKIN + 1.5)


def fx(px):
    """Column of the front photo."""
    return (px - 377.5) * 0.866


def fz(py):
    """Row of the front photo."""
    return (1895.0 - py) * 0.890


# the front panel, off its own close photo (9.23 px a mm)
def px(u):
    return 55.5 + (u - 612.0) / 9.23


def pz(v):
    return 1586.4 + (282.0 - v) / 9.23


RECESS = (-261.0, 263.0, 1518.0, 1629.0)  # opening of the front panel
RECESS_Y = FRONT + 17.0
TAPE = (-196.0, -34.0, 1572.5, 1597.0)
READOUT = (px(90), px(567), pz(310), pz(257))
KEYS = [px(v) for v in (727, 950, 1169, 1390, 1611)]
KEYS_Z = 1586.4
LOCK, RESET, POWER = (px(2078), pz(283)), (px(1893), pz(520)), (px(2272), pz(516))
LOGO = (81.0, 256.0, 1483.5, 1503.0)
LATCHES = (1152.5, 423.5)
GRILLE = (-257.0, 262.0, 459.0, 837.0)  # opening of the door for the louvred panel
LOUVRES = ((-224.7, -91.4), (-64.5, 68.8), (95.7, 229.1))
LOUVRES_Z = (491.0, 807.0)
SCREWS = [(x, z) for x in (-243.8, 248.1) for z in (494.0, 805.5)]


def rx(u):
    """Column of the photo of the I/O panel (5 px a mm, by the pitch of its 25-pin connectors)."""
    return (1190.0 - u) / 5.0


def rz(v):
    return WAIST - 3.0 - (v - 125.0) / 5.0


# inside, off the photo with the front door open
CAGE = (-213.0, 209.0, 886.0, 1438.0)
CARDS = {"mem1": -159.0, "mem2": -142.0, "io": 24.5, "fe": 58.0, "mc": 97.0, "sq": 133.6, "dp": 170.0}
CARD_Z = (914.0, 1386.0)
CARD_Y = (Y0 + 12.0, 48.0)
BACKPLANE = 62.0
DINS = (
    (944.0, 1037.0),
    (1048.0, 1140.0),
    (1177.0, 1263.0),
    (1277.0, 1361.0),
)  # the four connectors at the rear of every card
STIFF_Z = (961.0, 1333.0)
FAN = (-232.0, 234.0, 456.0, 845.0)
DISK = (-192.0, 214.0, 178.0, 415.0)
DISK_Y = (Y0 + 6.0, 300.0)
PANEL_FIELD = (px(612), px(2388), pz(470), pz(90))
