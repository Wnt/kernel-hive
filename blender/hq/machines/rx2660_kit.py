"""Measurements of the HP Integrity rx2660 shared by its modules (rx2660*.py), with the sheet-metal kit of the DL380 Gen9.

Millimetres; the server's own frame has its middle at x = 0, the face of the front bezel at y = F, the rear wall at y = B
and the underside at z = 0. Seen from behind, left is +x.
"""

from machines.dl380g9_kit import (
    BACK,
    UP,
    X,
    block,
    cord,
    disc,
    hexagon,
    ink,
    paint,
    pic,
    pill,
    rect,
    screw,
    sheet,
    turned,
)

D, H = 660.7, 86.2  # DL380 G5 user guide p. 96, the same chassis family; the rx2660's site guide gives 86 mm
F, B = -D / 2, D / 2
HALF, LOW, STEP = 222.7, 214.0, 36.0  # half widths of cover and upper sides, of the lower sides; height of the step
SEAM = F + 24.0  # joint between the fixed front strip and the top cover
EAR = 241.3
BEZEL = 220.6  # half width of the bezel between the ears
BAY0, BAYP = 74.9, 17.86  # middle of drive bay 1 and the pitch of the bays
DISKS = 2


def flip(obs):
    """Connectors are built to look at +y; swing them round the vertical axis through the origin."""
    import geo

    return [geo.move(o, rot=(0, 0, 180)) for o in obs]


__all__ = ["B", "BACK", "BAY0", "BAYP", "BEZEL", "D", "DISKS", "EAR", "F", "H", "HALF", "LOW", "SEAM", "STEP", "UP", "X", "block", "cord", "disc", "flip", "hexagon", "ink",
           "paint", "pic", "pill", "rect", "screw", "sheet", "turned"]  # fmt: skip
