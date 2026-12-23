"""Small pictures for the inside of the Nokia 9300: battery, cards, backs of the displays, loudspeaker, flat leads. Own words and
drawings; no serial numbers."""

import math

from machines.nokia9300_art import nokia
from machines.nokia9300_inpage import COLOURS, GOLD_HI, TINNED, Page


# --- pictures ----------------------------------------------------------------------------------------------------------------


def battery(front):
    """BP-6M, 40.6 mm across and 37 mm along the phone; its own words, no numbers of a real one."""
    s = Page(40.6, 37.0, 14, COLOURS["battery"])
    w, ink = COLOURS["battery"], (212, 214, 214)
    if not front:
        s.stamp(nokia(1.9, s.k), 14.5, 12.0, (74, 82, 88))
        s.word(16.5, 15.4, "BP-6M", 1.6, (74, 82, 88))
        for x, t in ((12.0, "+"), (17.0, "-")):
            s.dot(x, 7.6, 1.7, w, (74, 82, 88), 0.25)
            s.word(x, 7.6, t, 1.6, (74, 82, 88))
        s.box(14, 21, 34, 34, (96, 100, 60), 1.2, (30, 34, 36), 0.5)
        for i in range(22):
            s.line([(14.8 + i * 0.86, 21.8), (14.8 + i * 0.86, 33.2)], (92 + i * 4, 112 - i * 2, 52 + i), 0.86)
        s.dot(23, 27, 3.4, (190, 150, 50))
        return s.done()
    s.line([(1.5, 3.0), (39.1, 3.0)], ink, 0.3)
    s.stamp(nokia(2.0, s.k), 20.3, 6.4, ink)
    s.word(20.3, 9.6, "BP-6M  3.7 V", 1.35, ink, font="FiraSansCondensed-Bold")
    for i, t in enumerate(
        (
            "RECHARGEABLE LITHIUM-POLYMER BATTERY",
            "FOR THE NOKIA 9300",
            "KEEP AWAY FROM FIRE AND WATER",
            "DO NOT OPEN OR SHORT-CIRCUIT",
        )
    ):
        s.word(20.3, 13.6 + i * 2.5, t, 1.15, ink)
    s.box(5, 26, 10, 32, None, 0.3, ink, 0.25)  # crossed-out bin
    s.line([(4, 25.4), (11, 32.8)], ink, 0.3)
    s.line([(11, 25.4), (4, 32.8)], ink, 0.3)
    s.word(24, 29, "Li-Po", 2.2, ink)
    return s.done()


def sim(front):
    s = Page(25, 15, 16, (232, 233, 230))
    if front:
        s.box(0, 0, 25, 15, (58, 92, 148))
        s.word(9, 7.5, "SIM", 4.0, (236, 238, 240), font="FiraSansCondensed-Bold")
        return s.done()
    s.box(2.6, 2.6, 13.4, 12.4, (206, 176, 100), 1.2)
    for y in (5.8, 9.2):
        s.line([(2.6, y), (13.4, y)], (120, 100, 58), 0.25)
    s.line([(8, 2.6), (8, 12.4)], (120, 100, 58), 0.25)
    s.box(6.2, 5.8, 9.8, 9.2, (206, 176, 100), 0.6, (120, 100, 58), 0.25)
    return s.done()


def mmc(front):
    s = Page(24, 32, 16, (38, 44, 58))
    if front:
        s.box(1.6, 3.6, 22.4, 26, (222, 224, 226), 0.8)
        s.box(1.6, 3.6, 22.4, 10.6, (36, 84, 150), 0.8)
        s.word(12, 7.1, "MultiMediaCard", 1.7, (240, 242, 244), font="FiraSansCondensed-Bold")
        s.word(12, 17, "128 MB", 3.4, (40, 44, 52), font="FiraSansCondensed-Bold")
        return s.done()
    for i in range(7):
        s.box(2.0 + i * 2.95, 1.0, 4.3 + i * 2.95, 5.4, (206, 176, 100), 0.4)
    return s.done()


def screen_back():
    """Steel back of the wide screen with a plain label."""
    s = Page(108, 37, 10, (150, 153, 156))
    s.box(0.5, 0.5, 107.5, 36.5, None, 0.6, (118, 121, 124), 0.5)
    s.box(76, 20.4, 103, 24.6, (234, 235, 232), 0.2)
    s.word(89.5, 22.5, "640 x 200 LCD", 1.6, (52, 52, 54))
    # green board at the end of the connectors: x from the connector end, y from the hinge
    s.box(0, 0, 12.4, 37, (52, 76, 34))
    s.box(0, 0, 12.4, 37, None, 0, (150, 130, 70), 0.3)
    for i in range(16):
        s.line([(1.0, 19.6 + i * 1.05), (6 + i * 7 % 5, 19.6 + i * 1.05)], (66, 94, 44), 0.2)
    for x, y in (
        (2.0, 21),
        (3.6, 21),
        (2.0, 24.6),
        (9.6, 20.4),
        (10.8, 20.4),
        (9.6, 22.6),
        (10.8, 22.6),
        (3.0, 29),
        (4.6, 29),
        (10.8, 28),
        (10.8, 30.2),
        (2.2, 34),
        (4.0, 34),
    ):
        s.box(x - 0.35, y - 0.7, x + 0.35, y + 0.7, (178, 152, 120))
        for e in (-0.55, 0.55):
            s.box(x - 0.35, y + e - 0.2, x + 0.35, y + e + 0.2, TINNED)
    for q in ((5.2, 22.6, 8.0, 25.4), (5.6, 28.6, 10.0, 34.2)):
        s.box(q[0] - 0.3, q[1] - 0.3, q[2] + 0.3, q[3] + 0.3, (170, 150, 92))
        s.box(*q, (34, 35, 42))
    return s.done()


def antenna_top():
    """Loudspeaker and its chamber, as they look at the keyboard."""
    s = Page(16.4, 33.5, 10, (27, 27, 29))
    s.dot(7.8, 21.4, 6.9, (44, 44, 47), (92, 92, 94), 0.4)
    s.dot(7.8, 21.4, 4.4, (30, 30, 33), (72, 72, 74), 0.3)
    s.dot(7.8, 21.4, 1.6, (52, 52, 55))
    for a in (30, 150):
        s.box(
            7.8 + 5.4 * math.cos(math.radians(a)) - 1,
            21.4 + 5.4 * math.sin(math.radians(a)) - 0.7,
            7.8 + 5.4 * math.cos(math.radians(a)) + 1,
            21.4 + 5.4 * math.sin(math.radians(a)) + 0.7,
            GOLD_HI,
            0.3,
        )
    s.dot(7.8, 8.4, 4.4, (20, 20, 22), (60, 60, 62), 0.4)
    seal = [(5.4, 1.6), (11.6, 1.6), (11.6, 4.2), (14.8, 4.2), (14.8, 12.4), (13.2, 13.4), (13.2, 15.6), (15.0, 17.0), (15.0, 26.6), (12.6, 28.2), (12.6, 31.8),
            (5.0, 31.8), (5.0, 28.4), (1.3, 27.2), (1.3, 15.6), (4.4, 14.2), (4.4, 10.2), (1.5, 9.2), (1.5, 5.0), (5.4, 4.2), (5.4, 1.6)]  # fmt: skip
    s.line(seal, (186, 190, 194), 0.6)
    return s.done()


def antenna_back():
    s = Page(16.4, 33.5, 10, (26, 72, 44))
    for q in ([(2, 3), (13.6, 3), (13.6, 15), (7, 15), (7, 22), (13.6, 22), (13.6, 31), (2, 31)],):
        s.line([*q, q[0]], (20, 58, 31), 0.4)
    s.box(5, 8, 9.6, 11, (38, 92, 58), 0.4)
    for y in (4.4, 29.4):
        s.box(1.2, y - 1, 3.4, y + 1, GOLD_HI, 0.2)
    return s.done()


def flex_end():
    """The flat lead through the hinge: 60 lines and a dark red stiffener."""
    s = Page(21, 10, 20, (150, 146, 138))
    for i in range(60):
        s.line([(0.9 + i * 0.325, 0), (0.9 + i * 0.325, 10)], (108, 104, 96), 0.13)
    s.box(0, 7.4, 21, 10, (112, 34, 22))
    return s.done()


def amber():
    """Short amber lead with its woven ground."""
    s = Page(13, 7, 25, (214, 130, 28))
    for i in range(26):
        s.line([(i * 0.5 + 0.25, 0), (i * 0.5 + 0.25, 7)], (158, 88, 20), 0.14)
    for i in range(14):
        s.line([(0, i * 0.5 + 0.25), (13, i * 0.5 + 0.25)], (158, 88, 20), 0.14)
    return s.done()
