"""Boards inside the opened Symbolics 3600, millimetres from the lower left corner: (kind, u, v, width, height, more).

`iface` is Fujitsu's interface board DQEMU of the M2351 disk drive, read chip by chip off its drawing (field maintenance manual, PDF page 302).
`amp` follows the photo of the drive's front. The others are ESTIMATES: rows of chips in the manner of their pictures."""

import random

PX = 0.1364  # mm to a pixel of the drawing, by its 14-pin chips


def _q(kind, x0, y0, x1, y1, *more):
    """Part of the drawing by its corners in pixels, y down."""
    u, v = (x0 + x1) / 2 - 163, 1400 - (y0 + y1) / 2
    return (kind, u * PX, v * PX, (x1 - x0) * PX, (y1 - y0) * PX, *more)


IFACE = [
    _q("mate", 549, 146, 764, 206), _q("hdr", 978, 150, 1053, 900, "dark", 9), _q("hdr", 1070, 150, 1150, 900, "dark", 9), _q("hdr", 183, 321, 256, 963, "dark", 9), _q("hdr", 183, 997, 256, 1334, "dark", 9), _q("hdr", 1062, 935, 1140, 1333, "dark", 9),
    *[_q("dip", 459, y, 603, y + 42) for y in (259, 340, 424, 506, 588, 671, 754, 919, 1002)], *[_q("dip", 622, y, 767, y + 42) for y in (259, 340, 424, 506, 588, 671, 754, 1002, 1166)],
    *[_q("dip", 784, y, 932, y + 42) for y in (587, 795, 960, 1043, 1125, 1207)], _q("dip", 726, 877, 869, 919), _q("dip", 299, 568, 441, 611), _q("dip", 277, 919, 442, 962), _q("dip", 461, 1085, 543, 1127), _q("dip", 379, 361, 420, 527, "tan"),
    _q("dip", 277, 672, 441, 715, "tan"), _q("dip", 605, 1085, 768, 1127, "tan"), _q("dip", 362, 1003, 403, 1086, "sred"), _q("dip", 955, 1268, 1029, 1356, "sred"),
    *[_q("sip", 784, y, 950, y + 21) for y in (237, 278, 319, 361, 402, 444, 485, 547, 671, 713, 754)], _q("sip", 951, 1125, 1056, 1146), _q("sip", 951, 1227, 1056, 1249), _q("sip", 992, 960, 1014, 1118), _q("sip", 971, 1021, 992, 1125), _q("sip", 1014, 1000, 1035, 1106),
    *[_q("tant", *b) for b in ((476, 176, 506, 238), (822, 156, 851, 217), (784, 259, 846, 278), (784, 341, 846, 361), (784, 424, 846, 444), (784, 651, 846, 671), (380, 322, 439, 342), (380, 735, 441, 755), (584, 817, 644, 838), (706, 817, 767, 838), (482, 817, 523, 838), (584, 878, 625, 899), (951, 1063, 971, 1125), (563, 1085, 584, 1144))],
    *[_q("res", *b) for b in ((362, 261, 416, 280), (362, 632, 417, 652), (385, 879, 439, 900), (507, 838, 560, 859), (508, 879, 560, 900), (690, 961, 741, 982), (872, 424, 924, 444), (832, 506, 883, 526), (278, 1006, 299, 1061), (299, 1006, 320, 1061), (320, 1006, 341, 1061))],
    _q("term", 706, 1248, 766, 1331), *[("post", u, v, 7, 7) for u, v in ((5, 172), (132, 172), (5, 5), (132, 5))],
]  # fmt: skip


def rows(w, h, seed, x0=14, pu=27, pv=13.4, top=12, gaps=0.06, free=()):
    """Rows of lying chips with a small capacitor at some; `free` are boxes kept clear."""
    r, out = random.Random(seed), []
    v = h - top
    while v > 9:
        u = x0 + 10
        while u < w - 12:
            big = r.random() < 0.13
            a = 24.4 if big else 19.4
            if r.random() > gaps and not any(q[0] - 12 < u < q[2] + 12 and q[1] - 5 < v < q[3] + 5 for q in free):
                out.append(("dip", u, v, a, 6.8, r.choice(("chip", "chip", "chip", "chip", "chip2"))))
                if r.random() < 0.55:
                    out.append(("tant", u + pu / 2 + 0.3, v, 3.0, 5.6))
            u += pu
        v -= pv
    return out


# a card of the drive: R/W, logic and servo have the same form in the manual's drawing
RW_FREE = [(120, 60, 190, 104), (250, 0, 320, 40)]
RW = [
    *rows(320, 160, 5, 12, 27, 13.6, 20, 0.05, RW_FREE), ("cdip", 155, 90, 51, 14.6), ("cdip", 155, 71, 51, 14.6), *[("can", 262 + 13 * i, 14, 10, 14) for i in range(4)], *[("res", 262 + 9 * i, 30, 3.2, 9) for i in range(6)],
    *[("hdr", 48 + 74 * i, 154, 52, 8, "dark", 8) for i in range(4)],
]  # fmt: skip
AMP = [  # places as in the closed model, off the photo of the drive's front
    *[("dip", 124.5 + i * 14 + (j % 2) * 3, z - 277, 7, 16) for j, (z, n) in enumerate(((391, 9), (370, 10), (349, 10), (321, 8), (303, 7))) for i in range(n)], *[("sip", 47.5 + 9 * i, 50 + 24 * k, 7, 20) for i in range(3) for k in range(3)],
    *[("can", 24, 30 + 26 * k, 14, 20) for k in range(4)], *[("dip", 83.5 + 11 * i, z - 261, 7, 30, c) for i in range(2) for z, c in ((320, "tan"), (362, "chip"))],
    ("hdr", 143, 14, 34, 10, "cream", 7), ("hdr", 189, 14, 34, 10, "cream", 7), *[("res", 96 + 6 * i, 14, 2.6, 8) for i in range(5)],
]  # fmt: skip
TAPE_FREE = [(84, 74, 150, 128), (150, 0, 205, 40), (0, 0, 70, 30)]
TAPE = [
    *rows(205, 212, 11, 6, 26, 13.4, 24, 0.05, TAPE_FREE), ("cdip", 117, 115, 51, 14.6), ("cdip", 117, 95, 51, 14.6), ("dip", 117, 78, 36, 14.4), ("osc", 91, 60, 14, 5), ("hdr", 40, 206, 56, 8, "cream", 9), ("cells", 170, 14, 24, 9, "white", 11), ("can", 194, 30, 11, 17),
    ("can", 180, 32, 9, 15), *[("choke", 14 + 16 * i, 14, 13, 13) for i in range(3)], *[("res", 146 + 5 * i, 34, 2.6, 8) for i in range(4)], ("trans", 62, 16, 10, 5), *[("post", u, v, 7, 7) for u, v in ((5, 207), (200, 207), (5, 5), (200, 5))],
]  # fmt: skip
FORM = [
    *rows(205, 112, 23, 6, 26, 13.4, 14, 0.04, [(140, 40, 205, 80)]), ("cdip", 168, 66, 51, 14.6), ("cdip", 168, 47, 36, 14.4), ("hdr", 100, 6, 68, 8, "dark", 9), *[("post", u, v, 7, 7) for u, v in ((5, 107), (200, 107), (5, 5), (200, 5))],
]  # fmt: skip
SUPPLY = [  # base board of a supply, seen from above, its front edge the one with the capacitors
    *[("dip", 30 + 24 * i, 96, 19, 6.8) for i in range(3)], *[("res", 20 + 6.2 * i, 82, 2.8, 9) for i in range(13)], *[("tant", 22 + 11 * i, 71, 6, 4) for i in range(6)], ("choke", 126, 92, 24, 24), ("choke", 126, 64, 20, 20), ("fuse", 40, 186, 34, 7),
    ("trans", 100, 116, 10, 5), ("trans", 114, 116, 10, 5), ("term", 150, 184, 34, 12), *[("post", u, v, 7, 7) for u, v in ((5, 195), (175, 195), (5, 5), (175, 5))],
]  # fmt: skip
NANO = [  # board of the NanoFEP seen from behind: the 8749 with its window, logic, plugs. ESTIMATE
    ("cdip", 62, 40, 51, 14.6), *[("dip", 20 + 27 * i, 72, 19.4, 6.8) for i in range(7)], *[("dip", 20 + 27 * i, 58, 19.4, 6.8) for i in range(7)], *[("dip", 116 + 27 * i, 40, 19.4, 6.8) for i in range(3)], ("osc", 100, 24, 12, 5), ("hdr", 168, 12, 44, 9, "dark", 9),
    ("cells", 24, 12, 26, 9, "white", 11), *[("tant", 60 + 9 * i, 14, 5, 4) for i in range(4)], *[("res", 100 + 5 * i, 12, 2.6, 8) for i in range(8)], ("can", 194, 34, 10, 14), *[("post", u, v, 7, 7) for u, v in ((6, 5), (200, 5), (6, 81), (200, 81))],
]  # fmt: skip

BOARDS = {
    "nano": (206.0, 86.0, NANO, 8, 3.6),
    "iface": (137.0, 177.0, IFACE, 2, 5.0), "rw": (320.0, 160.0, RW, 3, 3.6), "amp": (274.0, 136.0, AMP, 4, 3.6),
    "tape": (205.0, 212.0, TAPE, 5, 3.7), "form": (205.0, 112.0, FORM, 6, 3.7), "supply": (180.0, 200.0, SUPPLY, 7, 3.0),
}  # fmt: skip
