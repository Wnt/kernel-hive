"""Where everything sits inside the SGI Fuel (2002).

The plan is the maker's own: figure 3-9 of the hardware user's guide shows the open machine straight from the side, in
proportion. Its pixels are read here with `on`: 1.225 mm across, 1.19 mm up, from the case's 441 x 473 mm. Good to about
2 mm. What the parts look like comes from photos of two machines (archive.irixnet.org, sgidepot.co.uk). Distances from the
wall towards the viewer are ESTIMATED from standard sizes (ATX supply, 5.25 and 3.5 inch drives, PCI) and the rear view.

Everything is built in the plane of that figure: x from the rear of the case to the front, y up from the desk, z from the
wall that carries the board towards the open side. `fuel_inside` turns it into the machine's frame.
"""

import random
import struct
from base64 import b64encode

from machines.indy.layout import Board

SX, SY = 1.225, 1.19


def on(px, py):
    return (px - 148) * SX, (408 - py) * SY + 6


def rect(a, b, c, d):
    """Pixels left, right, top, bottom -> middle x, foot y, width, height."""
    (x0, y1), (x1, y0) = on(a, c), on(b, d)
    return (x0 + x1) / 2, y0, x1 - x0, y1 - y0


DEEP = 196.0  # wall to open side
MAIN_ORG, PIMM_ORG = (160, 93), (361, 148)
MAIN = Board((276.0, 358.0), (*on(*MAIN_ORG), 9.6))
PIMM = Board((153.0, 169.0), (*on(*PIMM_ORG), 9.6))
NOTCH = (246.0, 104.0, 235.0)  # the main board gives way to the processor board: x, y, y
PIMM_NOTCH = (33.0, 38.0)  # its free corner: x, y

ISP = ("QLogic", "ISP12160A", "2405202", "MKH560 /0316", "USPAT#5,276,807")


def _p(px, py, w, h, tall, kind, rot, *lines, org=MAIN_ORG):
    return ((px - org[0]) * SX, (py - org[1]) * SY, w, h, tall, kind, rot, lines)


PARTS = [
    _p(312, 296, 31, 31, 2.4, "box:chip", 180, *ISP), _p(180, 111, 14, 9.6, 2.6, "so:v", 0, "?"), _p(171, 115, 6, 6, 2, "box:black", 0),
    _p(183, 167, 18, 20, 2.8, "qfp", 0, "?"), _p(181, 152, 9, 9, 2, "qfp", 0, "?"), _p(192, 153, 8, 10, 2, "qfp", 0),
    _p(172, 138, 5, 12, 3, "box:black", 90), _p(178, 132, 16, 25, 9, "box:relayyellow", 90, "ST", "M4T28"),
    _p(339, 261, 32, 10, 5, "box:header", 0), _p(233, 260, 14, 7, 1.6, "ssop:v", 0, "?"), _p(252, 254, 8, 5, 1.6, "ssop:v", 0), _p(265, 260, 7, 6, 1.6, "ssop:v", 0), _p(310, 260, 8, 10, 2, "so:h", 0),
    *[_p(339, y, 14, 7, 1.6, "ssop:v", 0, "?") for y in (281, 296, 310)], *[_p(x, 322, 14.5, 9, 1.6, "ssop:v", 0, "?") for x in (299, 313.5, 328)],
    _p(354, 302, 7, 7, 1.8, "qfp", 0), _p(360, 305, 6, 6, 1.6, "ssop:v", 0), _p(354, 312, 6, 6, 1.6, "ssop:v", 0), _p(347, 320, 6, 6, 1.6, "ssop:v", 0), _p(347, 331, 6, 6, 1.6, "ssop:v", 0), _p(316, 331, 6, 5, 1.6, "ssop:v", 0),
    _p(180.5, 345, 20, 17, 2.8, "qfp", 0, "?"), _p(200, 342, 7, 9, 1.8, "so:v", 0), _p(231, 344, 19, 11, 2.2, "ssop:v", 0, "?"), _p(251.5, 346, 15, 15, 2.8, "qfp", 90, "XILINX", "XC95144XL", "?"),
    _p(265, 341, 6, 6, 1.6, "ssop:v", 0), _p(284, 345, 11, 15, 2.4, "box:chip", 0), _p(170, 338, 5, 7, 1.8, "so:v", 0),
    _p(233, 273, 8, 5, 1.6, "ssop:v", 0), _p(242.5, 273, 7, 5, 1.6, "ssop:v", 0), _p(255, 105, 7, 5, 1.6, "ssop:v", 0), _p(229, 112, 9, 6, 1.6, "ssop:v", 0, "?"), _p(240, 101, 6, 6, 1.6, "box:black", 0),
    _p(292, 99, 5, 6, 1.6, "box:black", 0), _p(294, 113, 6, 6, 1.6, "box:black", 0), _p(250.6, 114, 5, 8, 2, "box:black", 0), _p(240, 114, 5, 5, 2, "box:black", 0), _p(213, 100, 6, 7, 2, "box:black", 0),
    _p(365, 129, 6, 6, 1.6, "so:v", 0), _p(365, 136, 6, 8, 1.6, "ssop:v", 0, "?"), _p(292, 192, 6, 7, 1.8, "ssop:v", 0), _p(253, 254, 8, 5, 1.8, "ssop:v", 0),
    *[_p(x, y, 9.6, 2.6, 0.5, "box:amber", 0) for x in (272.5,) for y in (190, 193.5, 197, 216, 219.5, 241, 244.5)],
    *[_p(x, y, 4.4, 8, 2.4, "box:pale", 0) for x, y in ((196, 101), (207, 106), (266, 106), (281, 99))],
]  # fmt: skip
CHOKES = [(182, 112), (214, 110), (250, 103), (281, 111)]  # square iron cores, 12 mm
CAPS = [(200, 99.5, 4), (196, 111.5, 4), (269, 99.5, 4), (264, 111.5, 4), (212, 184, 3), (222.5, 184, 3), (234, 184, 3), (258.5, 184, 3), (180, 132, 0), (195, 217, 0),
        (192, 123, 5), (192, 138, 5), (205, 119, 4.2), (320.5, 101, 5), (333, 102.5, 5), (346, 102.5, 5), (367, 153, 4), (345, 183, 3), (228, 254, 3), (199, 342, 4), (212, 341, 3.4)]  # fmt: skip
CAPS = [q for q in CAPS if q[2]]
BOLTS = [(184, 102.6), (364, 120), (250, 181), (292, 250), (200, 307), (253, 307)]
DIMMS = [135, 147, 158, 170]  # py of the four sockets
DIMM_X = (197.5, 360.5)
DIMM = (176.0, 42.0)
PCI = [282, 299, 316, 333]
PCI_X = (184, 291)
POWER = (377, 153, 10, 53)  # main power socket
CELL = (205.5, 257)
SINKS = [(231.5, 219, 80, 73, 12, 12), (329.5, 217.5, 76, 74, 12, 12)]
MEZZ = [(281, 271, 53, 5.6), (314, 341, 45, 7)]  # flat connectors
SILK_BOX = (333, 271, 55, 7)
GFX_SOCKETS = [(321.5, 385, 94), (234.5, 385, 30)]  # through the shield under the graphics module
SHIELD = (160, 385, 352, 396)

PIMM_PARTS = [
    _p(404, 158, 9, 10, 2, "box:chip", 0, org=PIMM_ORG), *[_p(x, y, 18, 20, 1.6, "box:chip", 90, "?", org=PIMM_ORG) for x, y in ((377, 190), (377, 215), (377, 240), (377, 265))],
    _p(405, 256, 9, 9, 2.6, "box:tin", 0, org=PIMM_ORG), _p(421, 256, 9, 8, 2.6, "box:tin", 0, org=PIMM_ORG), _p(437, 257, 10, 9, 2.6, "box:tin", 0, org=PIMM_ORG), _p(452, 261, 12, 10, 2.4, "qfp", 0, "?", org=PIMM_ORG),
    _p(441, 273, 7, 5, 1.6, "ssop:v", 0, org=PIMM_ORG), _p(478, 193, 9, 12, 3, "box:pale", 0, org=PIMM_ORG), _p(466, 172, 14, 9, 1.8, "ssop:v", 0, "?", org=PIMM_ORG), _p(430, 160, 14, 9, 1.8, "ssop:v", 0, "?", org=PIMM_ORG),
]  # fmt: skip
PIMM_CAPS = [(419, 278, 4), (404, 281, 4), (450, 158, 4), (474, 232, 4), (474, 246, 4)]
PIMM_SINK = (430, 212, 72, 72, 11, 11)
PIMM_BOLTS = [(393, 154), (480, 154), (480, 270), (368, 280)]

GFX = Board((300.0, 172.0), (0, 0, 0))  # x from the rear, y from the edge that plugs in


def scatter(size, busy, small, via, seed):
    """Solder points and parts of a millimetre: what the photos show is their density, not each one. ESTIMATED."""
    r = random.Random(seed)
    w, h = size

    def free(x, y, e):
        return 2 < x < w - 2 and 2 < y < h - 2 and not any(abs(x - q[0]) < q[2] / 2 + e and abs(y - q[1]) < q[3] / 2 + e for q in busy)  # fmt: skip

    out, holes = [], []
    while len(out) < small:  # rows of equal parts, mostly close to a chip
        q = r.choice(busy)
        x, y = (q[0] + r.gauss(0, q[2] * 0.6 + 6), q[1] + r.gauss(0, q[3] * 0.6 + 6)) if r.random() < 0.75 else (r.uniform(3, w), r.uniform(3, h))  # fmt: skip
        tall, n, across = r.random() < 0.5, r.choice((1, 1, 2, 3, 4, 6)), r.random() < 0.5
        a, b = r.choice(((1.6, 0.8), (1.6, 0.8), (2.0, 1.25)))
        for i in range(n):
            u, v = (x + i * 2.2, y) if across else (x, y + i * 2.2)
            if free(u, v, 1.6):
                s = (b, a) if tall else (a, b)
                out.append(struct.pack("<HHBBB", round(u * 10), round(v * 10), round(s[0] * 10), round(s[1] * 10), (r.random() < 0.35) | (2 if tall else 0)))  # fmt: skip
    while len(holes) < via:
        x, y, n, across = r.uniform(3, w), r.uniform(3, h), r.choice((1, 2, 4, 8, 12)), r.random() < 0.6
        for i in range(n):
            u, v = (x + i * 1.27, y) if across else (x, y + i * 1.27)
            if free(u, v, 0.3):
                holes.append(struct.pack("<HHB", round(u * 10), round(v * 10), r.choice((3, 5, 7))))
    return {"via": b64encode(b"".join(holes)).decode(), "small": b64encode(b"".join(out)).decode(), "cap": [], "text": []}  # fmt: skip


def page(px, py, org=MAIN_ORG):
    return (px - org[0]) * SX, (py - org[1]) * SY


def _busy(parts, more):
    return [q[:4] for q in parts] + more


def points():
    main = [(*page(x, y), 2 * r + 1, 2 * r + 1) for x, y, r in CAPS] + [(*page(x, y), 13, 13) for x, y in CHOKES]
    main += [(*page(*q[:2]), q[2] + 3, q[3] + 3) for q in SINKS] + [(*page(279, y), 204, 11) for y in DIMMS]
    main += [(*page(237.5, y), 134, 9) for y in PCI] + [(*page(*q[:2]), q[2] + 3, q[3] + 3) for q in (POWER, *MEZZ)]
    main += [(*page(*q), 10, 10) for q in BOLTS] + [(*page(*CELL), 28, 17), (138, 334, 280, 48), (262, 170, 32, 136)]
    pimm = [(*page(x, y, PIMM_ORG), 2 * r + 1, 2 * r + 1) for x, y, r in PIMM_CAPS] + [(*page(*PIMM_SINK[:2], PIMM_ORG), 76, 76), (16, 19, 36, 40)]  # fmt: skip
    pimm += [(*page(*q, PIMM_ORG), 10, 10) for q in PIMM_BOLTS]
    gfx = [(150, 82, 170, 100), (60, 4, 60, 10), (190, 4, 120, 10)]
    return {"fuel_main": scatter(MAIN.size, _busy(PARTS, main), 900, 2600, 1), "fuel_pimm": scatter(PIMM.size, _busy(PIMM_PARTS, pimm), 260, 700, 2),
            "fuel_gfx": scatter(GFX.size, gfx, 420, 1100, 3)}  # fmt: skip
