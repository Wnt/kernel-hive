"""What the shut frame does not show: the plug-in cards of one row."""

import random

from machines import cpu_ibm7094_case as case
from machines.ibm7094_kit import K

CARD_X = 57  # card side of a gate, from its middle


def card(k, y, z, rnd, comps=True):
    """One SMS card, 2 1/2 x 4 1/2 in, on its edge: y is its place in the row, z its middle; the contacts point into the gate."""
    x0, x1 = CARD_X - 112, CARD_X - 2
    k.slab(x0, x1, y - 0.7, y + 0.7, z - 28, z + 28, "card")
    k.slab(x1 - 4, x1, y - 1.2, y + 3.2, z - 27, z + 27, "cardtop")
    k.slab(x0 - 4, x0, y - 0.9, y + 0.9, z - 26, z + 26, "gold")
    if not comps:
        return
    for c in range(4):
        for r in range(3):
            x, zz = x0 + 16 + 24 * c, z - 18 + 18 * r
            what = rnd.random()
            if what < 0.4:
                k.slab(x - 4, x + 4, y + 0.7, y + 8, zz - 4, zz + 4, "transistor", 1.5)
            elif what < 0.85:
                k.slab(x - 7, x + 7, y + 0.7, y + 4.6, zz - 2, zz + 2, rnd.choice(("resistor", "resistor", "card")))
            else:
                k.slab(x - 8, x + 8, y + 0.7, y + 7.5, zz - 4, zz + 4, rnd.choice(("can", "coil")))


def cards(m, arts, mat, cx):
    """Seven cards of one row and one that comes out alone, from the upper front panel of the first gate."""
    x, z = cx + case.gate_x(0), case.ROW
    rnd = random.Random(7110)
    row, one = K(arts, mat), K(arts, mat)
    for k in (row, one):
        k.at(x, 0, 0)
    y = -case.D + 16 + 60
    for j in range(8):
        k = one if j == 3 else row
        card(k, y + 38 * j, z, rnd)
        k.at(x, 0, 0)
    row.at()
    one.at()
    return [row.out("cardrow")], [one.out("cardone")]
