"""Frames and measured places of the BESM-6. Millimetres; a cabinet's own frame has x along its front, y = 0 at the front of its posts, the desk
toward -y, z from the floor. A desk panel is measured by (x, w): w runs down the slope from its upper edge. Sources: besm6.sources.md."""

import math

# x, y of the middle of the front and the turn of each cabinet: BRUS, UU, AU, UVU from the left
PLACES = ((-1461, -482, 68.2), (-604, 380, 22.0), (604, 380, -22.0), (1461, -482, -68.2))
W, H, D = 1260, 1890, 474
HW = W / 2
PLINTH, POST, TOP = 52, 47, 25
OPEN = 583  # half the width of the window and of the lower opening
SILL, SILL_TOP, LOW = 920, 952, 84
STRIPS = ((1801, 1838), (1577, 1631), (1350, 1402), (1124, 1176), (953, 968))
STRIP_Y, CARD_Y, CARD_BACK = 60, 72, 262
CARD_FOOT = (1638, 1412, 1186, 969)
CARD_H, PITCH, CARD_W, SLOTS = 153, 15.0, 13.0, 75
# lamps on the end of a card: depths below its top edge, radius
LENSES = {"U": (tuple(22.3 + 31 * i for i in range(4)), 2.2), "P": ((28.7, 41.7, 54.7, 67.7, 83.0, 96.3, 109.7, 122.7), 2.0)}
# the desk: depth, height of the front edge, its lower corners
YP, ZP = 324.5, 800
A = math.atan2(SILL - ZP, YP)
SLOPE = math.hypot(SILL - ZP, YP)
PROFILE = ((0, 920), (-324.5, 800), (-334, 795), (-339, 786), (-340, 776), (-340, 642), (-337, 636), (-300, 617), (0, 617))
ENDS = ((495, 530), (508, 513), (513, 508), (530, 495))  # half widths at the front edge, left and right
BOARD_Z = (741, 765)
BOARDS = (((-505, -340), (-472, -668), (322, -655), (546, -340)), ((-496, -340), (-385, -650), (374, -660), (507, -340)),
          ((-507, -340), (-388, -660), (385, -650), (480, -340)), ((-546, -340), (-366, -640), (452, -662), (507, -340)))  # fmt: skip
BRACKETS = ((-393, 336), (-376, 369), (-373, 369), (-353, 394))
TRIOS = ((-358, 10, 380), (-370, 5, 383), (-389, -10, 370), (-421, -30, 360))


def on(x, w, h=0.0):
    """Point of the desk panel, h above it."""
    c, s = math.cos(A), math.sin(A)
    return (x, -w * c - h * s, SILL - w * s + h * c)


def half(i, side, y):
    """x of the slanting end of desk i at depth y; side 0 left, 1 right."""
    x = HW + (HW - ENDS[i][side]) * y / 340
    return x if side else -x


def runs(text):
    """'U12 .3 P40' -> list of 75 letters."""
    out = "".join(t[0] * int(t[1:]) for t in text.split())
    assert len(out) == SLOTS, len(out)
    return out


# Cards from the left: U with four sockets, P with eight lamps, . an empty slot. Counted on the rectified overview;
# BRUS again with the Moscow machine beside it: its lower P rows are two half words with an empty place between them, and two more places.
CARDS = (
    (".16 P33 U16 .8 U2", "P24 .1 P26 U16 .6 U2", "P24 .1 P26 U21 .2 U1", "U68 .5 U2"),
    ("P1 .1 P1 .1 P1 .1 P14 .1 U9 .1 P12 .1 P13 U10 .1 U3 .2 U2", "P1 .1 P15 U20 .1 U1 .1 U13 .2 U15 .2 U1 .2", "P1 .1 P1 .1 U68 .1 U2", "U24 P15 .1 P7 U28"),
    ("P9 U21 .2 U5 .36 P2", "U21 .1 U1 .1 U51", "U75", "U75"),
    ("U20 .1 P25 U29", "U63 .1 U1 .1 U9", "U32 P16 U16 .1 U3 .3 U4", "U1 .1 P14 U28 P2 .2 P9 .1 U9 .1 P7"),
)
KEY_GROUPS = "gbbbyyoooyyygggcccgggccc"  # 24 .. 1, the colours of one half word
