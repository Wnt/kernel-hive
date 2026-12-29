"""Places and pictures of Apple's Dual-Channel 4Gb Fibre Channel PCI Express Card, made by LSI as the LSI7204EP.

Read from LSI's own photo of the card (product brief LSI7104EP/7204EP/7404EP; size 167.6 x 68.9 mm printed there): b = millimetres from
the bracket, a = millimetres from the edge opposite the contacts. The small print is left out; tracks are invented."""

import random

from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import PB, P, chip
from machines.ibm5160_open_art import mix

LONG, WIDE = 167.6, 68.9
D0 = 749.0  # d of the end at the bracket
GREEN, LIGHT, INK = (12, 92, 68), (34, 130, 98), (222, 232, 228)
OUTLINE = ((0, 0), (0, 63.5), (17, 63.5), (17, 54.2), (36.5, 54.2), (36.5, 64), (46.7, 64), (46.7, 58), (47.8, 58), (47.8, WIDE), (97.4, WIDE), (97.4, 54.2), (LONG, 54.2), (LONG, 0))  # fmt: skip
CAGES = (22.8, 39.1)  # a of the two SFP cages, 14.2 wide, 45 long
PIPES = (12.6, 50.0)  # a of the light pipes, one lamp for each port
SINK = (76.8, 32.5, 28.8)
CHIPS = (  # b, a, along b, along a, height, picture or colour
    (34.0, 5.0, 6.0, 4.4, 1.6, "chip"), (34.0, 11.3, 6.0, 4.4, 1.6, "chip"), (53.0, 41.6, 5.0, 5.0, 1.6, "chip"), (54.6, 26.9, 7.0, 5.0, 1.8, "brass"),
    (115.0, 38.0, 19.9, 13.8, 1.6, "fcram"), (140.0, 37.3, 12.0, 20.0, 1.2, "fcflash"), (101.9, 12.6, 7.6, 4.2, 2.8, "sock"), (101.9, 18.7, 7.6, 4.2, 2.8, "sock"),
    (147.0, 11.6, 7.6, 4.2, 2.8, "sock"), (147.0, 19.5, 7.6, 4.2, 2.8, "sock"), (137.7, 11.5, 7.0, 7.0, 3.4, "bronze"), (137.7, 19.5, 7.0, 7.0, 3.4, "bronze"),
    (119.7, 18.5, 5.3, 7.6, 1.4, "chip"), (119.0, 9.9, 5.0, 4.0, 1.6, "chip"), (128.7, 12.8, 5.6, 4.6, 1.6, "chip"), (128.7, 19.6, 5.6, 4.6, 1.6, "chip"),
)  # fmt: skip
HOLES = ((19.4, 5.5), (161.0, 5.5), (161.0, 50.2))
BOX = (0.0, D0 - LONG, WIDE, D0)


def at(b, a):
    """Place in the frame in which the card is built: parts up, contacts to -X, bracket to +Y."""
    return WIDE - a, D0 - b


def pictures():
    s, rng = Sheet(BOX, 7.0, GREEN), random.Random("fc card")
    s.tracks((14, BOX[1] + 3, WIDE - 2, D0 - 50), 70, LIGHT, rng)
    s.vias((13, BOX[1] + 3, WIDE - 2, D0 - 47), 330, rng, (96, 160, 130))
    for q in CHIPS:
        x, y = at(q[0], q[1])
        s.rect(x, y, q[3] + 2.4, q[2] + 1.2, (176, 180, 176))
        s.rect(x, y, q[3] + 1.0, q[2] + 1.6, GREEN)
    for b, a in HOLES:
        s.ring(*at(b, a), 4.4, (214, 206, 170))
    for i in range(10):  # test contacts along the upper edge
        s.rect(*at(48.5 + 2.5 * i, 2.0), 3.6, 1.3, (214, 184, 136))
    for i in range(48):  # contacts in the slot
        if not 11.0 < i < 13.5:
            s.rect(*at(48.6 + 1.0 * i, WIDE - 3.0), 5.2, 0.7, (214, 178, 92))
    x, y = at(89.0, 3.6)
    s.rect(x, y, 5.6, 32, None, (120, 176, 152), 1)
    for b, w in ((149.6, 6.4), (158.0, 6.4)):
        s.rect(*at(b, 36.0), 25, w, None, (120, 176, 152), 1)
    s.text(*at(130.0, 4.0), "LSI", 3.0, INK, PB, 90)
    s.text(*at(82.0, 56.0), "PCI EXPRESS", 1.8, INK, P, 90)
    taken = [(*at(q[0], q[1]), q[3] + 3, q[2] + 3) for q in CHIPS] + [(*at(SINK[0], SINK[1]), 32, 32)]
    small = []
    for b0, a0, b1, a1, n in (
        (48, 48, 96, 60, 44),
        (94, 8, 116, 28, 16),
        (108, 46, 132, 52, 8),
        (152, 8, 165, 20, 12),
        (62, 10, 90, 15, 10),
        (50, 44, 58, 52, 5),
    ):
        for _ in range(n):
            x, y = at(rng.uniform(b0, b1), rng.uniform(a0, a1))
            if all(abs(x - p[0]) > p[2] / 2 + 1 or abs(y - p[1]) > p[3] / 2 + 1 for p in taken):
                small.append((x, y, *rng.choice(((1.0, 1.9), (1.9, 1.0))), rng.choice(("tan", "sblack"))))
                taken.append((x, y, 2, 2))
    s.parts(tuple(small), rng, 0.1, GREEN)
    b = Sheet(BOX, 4.0, mix(GREEN, (0, 0, 0), 0.08))
    b.tracks((14, BOX[1] + 3, WIDE - 2, D0 - 3), 60, LIGHT, rng)
    b.vias((13, BOX[1] + 3, WIDE - 2, D0 - 3), 460, rng, (104, 168, 138))
    for i in range(48):
        b.rect(WIDE - 3.0, D0 - 48.6 - 1.0 * i, 5.2, 0.7, (214, 178, 92))
    b.rect(26, D0 - 120, 16, 34, (236, 236, 232))
    return {"fc4": s.im, "fc4_b": b.im, "fcram": chip(13.8, 19.9, ((0.5, 0.5, "SRAM", 2.2, P),)), "fcflash": chip(20, 12, ((0.5, 0.5, "FLASH", 2.0, P),))}  # fmt: skip
