"""Where things sit inside the VT-340, in millimetres of the machine frame (vt340_case.py) or of a board (from its upper left corner, y down).

Seen in pictures: the pale steel frame with its lower front rails, the holed plates beside the panel, the dense wired backplane behind the left
two thirds of the lower front, three round capacitors behind the right third, the red resistors and twelve chips of the keyboard's logic board.
Everything else is an ESTIMATE in the technique of 1972: TTL boards in a cage, tube and deflection as in other 12 inch terminals."""

import random

# logic cage: boards lie flat, one above the other, and plug forward into the backplane
CAGE = (-176.0, 54.0)  # x of its side plates
BACKPLANE = (76.0, 27.0, 105.0)  # y, z from, z to
BOARD = (222.0, 300.0)
BOARD_X, BOARD_Y = -172.0, 87.0
LEVELS = (36.0, 60.0, 84.0)

# supply on its own plate at the right
SUPPLY = (60.0, 174.0, 76.0, 388.0)  # x, x, y, y
CANS = ((80.0, 97.0), (117.0, 97.0), (154.0, 97.0))

# video and deflection board, upright at the left behind the slots, parts towards the tube
VIDEO = (270.0, 178.0)
VIDEO_AT = (-180.0, 205.0, 128.0)  # x of its solder side, front edge, lower edge

# keyboard boards, both 17 x 7 keys big; chips, resistors and leads of the logic board as in the photo of it opened out
KEYS = (340.0, 146.0)
KEY_CHIPS = [(x, y, 14, 7.62) for x in (52, 108, 164) for y in (27, 61, 95, 129)]
KEY_RES = [(326 - 4.7 * i, 118) for i in range(25)] + [(202 - 4.4 * i, 122) for i in range(6)] + [(88 - 5 * i, 112) for i in range(5)] + [(88 - 5 * i, 138) for i in range(3)] + [(84, 12)]
KEY_LEADS = [(330 - 4.6 * i, 5.0) for i in range(28)]  # black leads to the switch board above, then a laced loom


def logic(which):
    """Chips of one of the three boards: ten rows of seven, with a block of larger parts that differs."""
    r = random.Random(7 + which)
    out = []
    for row in range(10):
        for col in range(7):
            x, y = 21 + col * 30, 34 + row * 27
            if which == 1 and row in (2, 3, 4) and col > 1:
                continue
            if which == 2 and row in (6, 7) and col in (0, 1):
                continue
            if r.random() < 0.06:
                continue
            out.append((x, y, r.choice((14, 14, 14, 16)), 7.62))
    if which == 1:  # refresh memory: a block of its own
        out += [(84 + 23 * i, 88 + 27 * j, 16, 7.62) for j in range(3) for i in range(6)]
    if which == 2:  # letter shapes
        out += [(24, 208, 24, 15.24), (52, 208, 24, 15.24)]
    return out


def discs(which):
    """Small capacitors between the rows."""
    return [(36 + 60 * (i % 3) + (30 if (i // 3) % 2 else 0), 20.5 + 27 * (i // 3)) for i in range(30)]
