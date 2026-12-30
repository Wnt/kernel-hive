"""What slides out of the system rack of the RS/6000 S80: cards in their books, power regulators, blowers, supplies and the AC box, after the
exploded drawings of the service guide. IBM shows the cards only shut in their covers, and so are they here."""

import math

from machines.rs6000s80 import inlay as plan


def latch(s, x, y, z, k):
    """Black lever at the upper (k = 1) or lower (k = -1) end of a card's edge."""
    s.block(x - 5, x + 5, y - 9, y, min(z, z - k * 24), max(z, z - k * 24), "latch")
    a = z - k * 4
    s.wire([(x, y - 6, a), (x, y - 14, a - k * 4), (x, y - 18, a - k * 16), (x, y - 17, a - k * 34)], 4.2, "latch", 6)


def plugs(s, c, r, back):
    z0, z1 = plan.CARD_Z
    h = (z1 - z0 - 24) / 3
    for q in range(3):
        s.block(c - r, c + r, back - 12, back, z0 + 30 + q * h, z0 + 6 + (q + 1) * h, "slotb")


def memory(s, x0, x1, y):
    z0, z1 = plan.CARD_Z
    c, back = (x0 + x1) / 2, y + plan.CARD_D - 2
    s.block(c - 11, c + 11, y + 14, back - 12, z0 + 6, z1 - 6, "steel")
    s.block(c - 12, c + 5, y, y + 3, z0 + 34, z1 - 34, "steel")
    for a, b in ((z0 + 6, z0 + 36), (z1 - 36, z1 - 6)):
        s.block(c - 12, c + 5, y + 8, y + 14, a, b, "steel2b")
    s.block(c - 12, c - 9, y + 3, y + 14, z0 + 34, z1 - 34, "steel2b")
    plugs(s, c, 6, back)
    for i in range(4):  # air holes in the upper edge
        s.block(c - 6, c + 6, y + 40 + i * 72, y + 92 + i * 72, z1 - 6.2, z1 - 5.6, "void")
    latch(s, c - 3, y + 8, z1 - 8, 1)
    latch(s, c - 3, y + 8, z0 + 8, -1)


def book(s, x0, x1, y, kind):
    """A wide card in its case, whose lid stands a little back."""
    z0, z1 = plan.CARD_Z
    a, b, back = x0 + 2, x1 - 2, y + plan.CARD_D - 2
    s.block(a, b - 9, y, back - 12, z0 + 5, z1 - 5, "steel")
    s.block(b - 9, b, y + 10, back - 12, z0 + 9, z1 - 9, "steel")
    s.block(b - 0.6, b + 0.5, y + 24, back - 26, z0 + 24, z1 - 24, "steel2b")
    for x in (a + 6, (a + b) / 2):  # folds along the upper edge
        s.block(x - 1, x + 1, y + 2, back - 16, z1 - 5.2, z1 - 3, "shade")
    plugs(s, (a + b) / 2, 8, back)
    m = (a + b - 9) / 2
    latch(s, m, y, z1 - 12, 1)
    latch(s, m, y, z0 + 12, -1)
    if kind == "hub":  # two columns of sockets for the remote I/O cables
        for i in range(4):
            for k in (0, 1):
                x, z = m - 7 + 12 * k, z0 + 90 + i * 60 - 4 * k
                s.block(x - 3.6, x + 3.6, y - 2, y + 1, z, z + 42, "zinc2")
                s.block(x - 2, x + 2, y - 2.6, y - 1.9, z + 3, z + 39, "void")
    if kind == "clock":
        for p, q in ((z1 - 176, z1 - 136), (z0 + 126, z0 + 250)):
            s.block(m - 4, m + 4, y - 1.6, y + 1, p, q, "zinc2")
            s.block(m - 2, m + 2, y - 2.2, y - 1.4, p + 4, q - 4, "void")


def card(s, slot, y):
    _, x0, x1, kind = slot
    if kind == "memory":
        memory(s, x0, x1, y)
    else:
        book(s, x0, x1, y, kind)


def regulator(s, x0, x1):
    """Programmable regulator: a finned heat sink at the front, a board in a cover behind it."""
    z0, z1 = plan.REG_Z
    y, c = plan.CARD_Y + 34, (x0 + x1) / 2
    s.block(c - 2, c + 2, y + 62, y + plan.REG_D, z0 + 14, z1 - 16, "steel")
    s.block(c + 2, c + 12, y + 72, y + plan.REG_D - 40, z0 + 26, z1 - 30, "steel2b")
    for z in (z0 + 60, z0 + 140):
        s.block(c + 11.8, c + 12.5, y + 150, y + 168, z, z + 16, "void")
    s.block(c - 6, c + 6, y + plan.REG_D - 2, y + plan.REG_D + 6, z0 + 60, z1 - 70, "slotb")
    s.block(x0 + 3, x0 + 8, y, y + 74, z0 + 12, z1 - 16, "fin")
    for i in range(9):
        f = y + 4 + i * 7.8
        s.block(x0 + 8, x1 - 3, f, f + 2, z0 + 14, z1 - 18, "fin")
    latch(s, c, y, z1 - 8, 1)
    latch(s, c, y, z0 + 8, -1)


def blower(s, x0, x1):
    """Hot-swap blower: a box with a round guard in its roof and a handle cut into its front."""
    z0, z1 = plan.BLOW_Z
    y, back = plan.LOW_Y, plan.LOW_Y + plan.BLOW_D
    a, b, c, h = x0 + 2, x1 - 2, (x0 + x1) / 2, 44
    for p, q, r, t in (
        (a, b, z0 + 34, z1),
        (a, c - h, z0, z0 + 34),
        (c + h, b, z0, z0 + 34),
        (c - h, c + h, z0, z0 + 8),
    ):
        s.front(p, q, r, t, y, "steel")
    s.well(c - h, c + h, z0 + 8, z0 + 34, y, y + 26, "shade", "void")
    s.sides(a, b, y, back, z0, z1 - 14, "steel")
    s.front(a, b, z1 - 14, z1, y + 1.2, "steel2b")
    m, top = (y + back) / 2 + 4, z1 - 13.8
    s.rod(c, m, 0, 94, top - 0.4, top + 0.6, "shade", "z", 32)
    s.rod(c, m, 0, 86, top - 0.2, top + 0.9, "void", "z", 32)
    s.rod(c, m, 0, 34, top, top + 2.2, "fan", "z", 20)
    at = lambda r, t, u: (c + r * math.cos(t), m + r * math.sin(t), top + u)  # noqa: E731
    for i in range(12):
        t = 2 * math.pi * i / 12
        s.turned(
            [at(34, t, 1.6), at(84, t + 0.34, 1.6), at(84, t + 0.54, 1.1), at(34, t + 0.32, 1.1)], (0, 0, 1), "slotb"
        )
    for r in (18, 34, 50, 66, 82):
        s.circle(c, m, top + 7, r, 1.0)
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        s.wire([at(14, t, 8.4), at(92, t, 8.4), at(95, t, 0)], 1.3, "guard", 4)
    for x in (a + 16, b - 16):
        s.bolt(x, z1 - 24, y, 5, 3, "zinc")
    s.block(c + 60, c + 78, back, back + 10, 422, 448, "slotb")


def bulk(s, x0, x1, blank=False):
    """Bulk power supply, or the plate over the sixth place."""
    z0, z1 = plan.BULK_Z
    y, back = plan.LOW_Y, plan.LOW_Y + plan.BULK_D
    if blank:
        s.slab(x0, x1, y, y + 8, z0, z1, "steel", "steel")
        for z in (z0 + 11, z1 - 11):
            s.bolt((x0 + x1) / 2, z, y, 4, 2.2, "zinc")
        return
    s.slab(x0, x1, y, back, z0, z1, "bulk", "steel")
    s.block(x0 + 24, x1 - 24, back, back + 14, 194, 258, "slotb")
    s.wire(
        [(x0 + 22, y, z0 + 20), (x0 + 22, y - 9, z0 + 20), (x1 - 22, y - 9, z0 + 20), (x1 - 22, y, z0 + 20)],
        2.4,
        "guard",
        6,
    )


def ac_box(s):
    """The box where the mains lead comes in, seen from the rear."""
    (x0, x1), (z0, z1) = plan.AC_BOX, plan.BULK_Z
    y, c = plan.LOW_Y, (x0 + x1) / 2
    s.slab(x0, x1, y, y + 270, z0, z1, "steel", "steel")
    for x, z in ((x0 + 10, z0 + 12), (x1 - 10, z0 + 12), (x0 + 10, z1 - 12), (x1 - 10, z1 - 12), (c, z0 + 12)):
        s.bolt(x, z, y, 4, 2.2, "zinc")
    for x in (c - 48, c + 48):  # its two round openings
        s.rod(x, 0, z0 + 92, 17, y + 0.5, y - 3, "case2", n=20)
        s.rod(x, 0, z0 + 92, 12, y + 0.4, y - 3.6, "void", n=20)
    s.block(c - 40, c + 40, y + 270, y + 282, 210, 246, "slotb")


def spare_box(s):
    """The empty box beside it and the wall between."""
    (z0, z1), y = plan.BULK_Z, plan.LOW_Y
    s.well(-250, -4, z0, z1, y, y + 260, "steel", "shade")
    s.block(-116, -113, y, y + 259, z0, z1, "steel")


def spcn(s):
    (x0, x1), y = plan.SPCN, plan.REAR_CARD_Y
    s.block(x0, x1, y, y + 220, 578, 790, "steel")
    m = (x0 + x1) / 2
    for z in (700, 652):
        s.block(m - 5, m + 5, y - 2, y + 1, z - 18, z + 18, "zinc2")
    latch(s, m, y, 784, 1)
    latch(s, m, y, 584, -1)
