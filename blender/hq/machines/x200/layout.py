"""Where everything on the ThinkPad X200 system board sits: "Mocha-1 MB 07226-2", 48.47Q01.021, with a Core 2 Duo P8400.

Machine frame as in case.py: X from the middle to the machine's right, Y to the rear, z 0 at the rim. Read from two photos
that look straight at the bare board, squared and scaled on the packages of the three large chips (13 px per mm).
Sources: sources.md, "Inside". ESTIMATE: all heights. The front edge is cut 4.7 mm short: the closed case is thinner there.
"""

import math

from machines.x200 import smd as x200_smd

TOP, LOW = -9.2, -10.2  # the two faces of the board
FRONT = -94.8
AREA = (-144.0, -96.0, 38.0, 60.0)  # X0, Y0, X1, Y1 of the two pictures of the board

OUTLINE = [
    (-142.3, FRONT), (26.7, FRONT), (26.7, -88.7), (35.0, -88.7), (35.0, -1.0), (37.0, 0.0), (37.0, 49.0), (35.0, 49.6),
    (35.0, 57.0), (28.5, 57.6), (28.5, 59.0), (-17.0, 59.0), (-18.0, 56.5), (-75.5, 56.5), (-76.6, 51.0), (-78.6, 46.4), (-81.6, 41.6),
    (-85.6, 37.4), (-92.0, 33.8), (-96.0, 33.5), (-142.3, 33.5),
]  # fmt: skip
WINDOW = [(-12.5, 24.0), (19.0, 24.0), (19.0, 50.0), (16.0, 52.7), (-9.6, 52.7), (-12.5, 50.0)]
# X, Y, radius of the hole, half width of the copper round it
HOLES = [
    (-73.2, 46.0, 1.4, 3.7), (-78.7, 41.0, 1.6, 0), (-96.6, 28.5, 1.4, 3.3), (-80.0, 11.9, 1.9, 3.6), (-125.6, -2.5, 1.9, 3.5),
    (-130.3, -13.7, 1.2, 3.1), (-79.9, -16.9, 1.9, 3.6), (-45.5, 46.0, 1.4, 3.7), (-14.7, 53.8, 1.4, 3.5), (32.5, 55.2, 1.3, 3.0),
    (23.5, 1.2, 1.6, 3.4), (-116.9, -30.0, 1.4, 3.2), (-119.6, -52.5, 1.4, 4.4), (-123.3, -85.0, 1.6, 4.4), (-62.1, -86.5, 1.5, 3.6),
    (30.2, -86.5, 1.3, 3.0), (-140.0, -63.7, 1.6, 0), (-65.0, -42.6, 1.4, 3.0), (-68.6, -73.5, 1.5, 4.2),
]  # fmt: skip
SLOTS = [(-116.0, -36.7, 7.6, 4.2), (-52.4, -83.4, 7.6, 3.8)]  # square holes with copper round them

# name, X, Y, size in X, size in Y, height, legs ("x" on the left and right, "y" on the other two, "q" all round, "" none), legs a side, picture
TOP_CHIPS = [
    ("lqfp", 10.5, -45.5, 14.0, 14.0, 1.4, "q", 32, "ic:qfp"), ("bios", -23.0, -90.4, 7.5, 7.6, 2.0, "x", 8, "ic:bios"),
    ("kbc", 13.8, -20.2, 13.0, 13.0, 1.2, "", 0, "ic:kbc"),
    ("so8", -77.6, 30.5, 4.0, 5.0, 1.5, "x", 4, "ic:so"), ("so8", -71.0, 27.0, 5.0, 4.0, 1.5, "y", 4, "ic:so"), ("so8", -63.0, 29.3, 4.0, 5.0, 1.5, "x", 4, "ic:so"),
    ("fet", -65.0, 10.5, 6.0, 5.0, 1.0, "x", 4, "ic:so"), ("fet", -64.6, 3.2, 6.0, 5.0, 1.0, "x", 4, "ic:so"),
    ("so8", -65.0, -6.0, 4.0, 5.0, 1.5, "x", 4, "ic:so"), ("so8", -63.9, -12.8, 4.0, 5.0, 1.5, "x", 4, "ic:so"), ("so8", -43.0, 38.0, 4.0, 5.0, 1.5, "x", 4, "ic:so"),
    ("so8", 22.5, 32.5, 5.0, 4.0, 1.5, "y", 4, "ic:so"), ("so8", 28.1, 32.5, 5.0, 4.0, 1.5, "y", 4, "ic:so"), ("so8", 26.3, -56.8, 5.0, 4.0, 1.5, "y", 4, "ic:so"),
    ("so8", -39.9, -83.2, 5.0, 4.0, 1.5, "y", 4, "ic:so"),
    ("qfn", -77.5, -3.0, 5.0, 5.0, 0.9, "q", 8, "ic:qfn"), ("qfn", -124.0, -12.8, 3.0, 3.0, 0.8, "q", 4, "ic:qfn"), ("qfn", 26.0, 49.5, 4.0, 4.0, 0.9, "q", 6, "ic:qfn"),
    ("qfn", 8.4, -5.3, 4.0, 4.0, 0.9, "", 0, "ic:qfn"), ("qfn", -96.7, -72.5, 5.0, 5.0, 0.9, "q", 7, "ic:qfn"), ("qfn", -23.7, -73.8, 3.0, 3.0, 0.8, "", 0, "ic:qfn"),
]  # fmt: skip
LOW_CHIPS = [
    ("lqfp", -58.2, -71.8, 7.5, 8.0, 1.4, "q", 16, "ic:qfp"), ("lqfp", -102.0, -83.8, 10.0, 10.0, 1.4, "q", 20, "ic:qfp"), ("lqfp", -132.4, -85.5, 8.5, 8.0, 1.4, "q", 12, "ic:qfp"),
    ("tsop", -125.9, -65.5, 11.5, 5.5, 1.0, "y", 24, "ic:qfp"),
    ("qfn", -124.2, 20.0, 5.0, 5.0, 0.9, "q", 8, "ic:qfn"), ("qfn", -79.0, -81.3, 4.0, 4.0, 0.9, "q", 6, "ic:qfn"), ("qfn", -41.5, -65.0, 4.0, 4.0, 0.9, "q", 6, "ic:qfn"),
    ("fet", -22.8, -72.2, 3.3, 3.3, 0.9, "", 0, "c:fetgrey"), ("fet", -32.6, -72.2, 3.3, 3.3, 0.9, "", 0, "c:fetgrey"), ("fet", -41.5, -72.2, 3.3, 3.3, 0.9, "", 0, "c:fetgrey"),
]  # fmt: skip
# X, Y, size in X, size in Y, height, colour of the block, metal ends along "x" or "y"
TOP_BLOCKS = [
    (-53.0, 8.0, 6.6, 6.5, 2.2, "coil", "x"), (-53.5, 1.8, 7.3, 4.3, 1.9, "tant", "x"), (-127.3, 30.0, 7.3, 4.0, 1.9, "tant", "x"), (-16.8, -71.8, 3.2, 6.0, 1.6, "tant", "y"),
    (-56.2, -76.0, 2.4, 5.4, 1.4, "crystal", "y"), (23.0, 41.4, 4.4, 2.6, 0.7, "shunt", "x"), (-84.2, 33.4, 3.0, 1.8, 0.7, "shunt", "x"),
]  # fmt: skip
LOW_BLOCKS = [
    (-66.0, 19.0, 7.3, 4.3, 1.9, "tant", "x"), (-66.0, 14.2, 7.3, 4.3, 1.9, "tant", "x"), (-76.2, 19.5, 7.3, 4.3, 1.9, "tant", "x"), (-69.0, -13.0, 7.3, 4.3, 1.9, "tantyellow", "x"),
    (-65.5, -29.0, 6.2, 3.4, 1.8, "tantyellow", "x"), (-127.0, -45.0, 7.3, 4.3, 1.9, "tant", "x"), (-67.0, 6.2, 11.0, 10.5, 3.6, "coil", "y"), (-66.8, -4.8, 11.0, 10.0, 3.6, "coil", "y"),
    (-23.2, -81.0, 7.0, 7.0, 3.0, "coil", "y"), (-33.1, -81.0, 7.0, 7.0, 3.0, "coil", "y"), (-41.3, -81.0, 7.0, 7.0, 3.0, "coil", "y"), (-29.7, 40.7, 3.0, 6.5, 1.4, "white", "y"),
    (3.8, -92.6, 8.0, 1.8, 1.6, "chip", "x"), (-103.6, 30.8, 5.4, 3.6, 1.6, "capgrey", "x"), (-114.4, 30.8, 5.4, 3.6, 1.6, "capgrey", "x"),
    (-81.6, -66.6, 2.6, 4.6, 1.6, "tant", "y"), (-101.8, -69.8, 2.6, 4.6, 1.6, "tant", "y"), (-106.0, -69.8, 2.6, 4.6, 1.6, "tant", "y"),
]  # fmt: skip
CPU = (-100.3, -1.4, 35.0)
CPU_DIE = (-100.6, -0.8, 10.0, 10.5)
GMCH = (-88.5, -44.1, 34.0)
GMCH_DIE = (-88.4, -44.0, 11.5, 13.0)
ICH = (2.9, -78.9, 31.0, 26.0)  # middle, package, mould
CELL = (-47.0, -25.0, 10.0)
COOLER_HOLES = [(-80.0, 11.9), (-79.9, -16.9), (-125.6, -2.5)]
COOLER_LOW = [(-65.0, -42.6), (-116.9, -30.0), (-119.6, -52.5)]
MEMORY = [(-12.0, 1), (-24.0, -1)]  # X of a socket's middle and the way its module lies; both from Y -59.5 to 11.5
MEMORY_Y = (-59.5, 11.5)
DOCK = (-39.1, 28.6, 50.0, 13.0)

# silkscreen that can be read: side, X, Y, text, height, turn (0 along X, 90 upwards)
WORDS = [
    ("top", -57.9, -20.0, "HannStar J", 2.0, 90), ("top", -56.2, -38.0, "E89382", 2.0, 90), ("top", -58.6, -58.0, "MADE IN CHINA", 1.7, 90), ("top", -37.4, -4.0, "07226-2", 2.4, 90),
    ("top", -34.0, -4.0, "Mocha-1 MB", 2.4, 90), ("top", -30.8, -4.0, "48.47Q01.021", 2.4, 90), ("top", -44.0, -2.0, "MV-4 94V-0", 1.9, 90),
    ("low", -2.0, -45.0, "SLOT 0", 4.2, 90), ("low", -41.0, -52.0, "X4: 25MHZ", 1.7, 0), ("low", -41.0, -54.6, "X3: 25MHZ", 1.7, 0), ("low", -41.0, -57.2, "X5: 32.768KHZ", 1.7, 0),
]  # fmt: skip
# white frames of the silkscreen: side, X0, Y0, X1, Y1
FRAMES = [
    ("top", -39.4, -18.6, -29.2, 8.6), ("top", -53.0, -40.0, -40.0, -10.0), ("top", -114.0, -46.0, -98.0, -40.4), ("top", -76.0, -36.6, -60.0, -29.0), ("top", -47.0, -52.0, -18.0, -42.0),
    ("top", -96.0, -92.0, -68.0, -80.0), ("top", -124.0, -58.0, -106.0, -40.0), ("low", -33.0, -40.0, -30.0, 5.0), ("low", -56.0, -56.0, -34.0, 5.0), ("low", -48.0, -94.0, -8.0, -60.0),
    ("low", 14.0, -60.0, 24.0, 4.0), ("low", -10.0, -94.0, 26.0, -64.0), ("low", -128.0, -94.0, -80.0, -62.0),
]  # fmt: skip
# trunks of parallel tracks: side, from, to, how many, share of the way before the slanting part
TRUNKS = [
    ("top", (-80, -44), (-34, -20), 40, 0.4), ("top", (-72, -52), (-34, -50), 34, 0.5), ("top", (-34, 0), (-28, -60), 26, 0.4), ("top", (-24, 6), (-20, -60), 22, 0.6), ("top", (-20, -72), (-60, -50), 24, 0.4),
    ("top", (-12, -80), (-50, -62), 20, 0.5), ("top", (8, -64), (12, -52), 24, 0.4), ("top", (20, -76), (30, -30), 20, 0.4), ("top", (5, 0), (10, -14), 24, 0.4), ("top", (-100, -20), (-90, -30), 40, 0.4),
    ("low", (-70, -44), (-30, -20), 44, 0.4), ("low", (-70, -52), (-30, -46), 34, 0.5), ("low", (-88, -27), (-98, -19), 44, 0.4), ("low", (8, -50), (24, -40), 26, 0.4), ("low", (2, -64), (26, -70), 24, 0.4),
]  # fmt: skip
GREEN = {
    "top": ((42, 94, 70), (74, 124, 96)),
    "low": ((44, 98, 74), (76, 128, 100)),
}  # mask over laminate, over copper


def small(side):
    """Capacitors, resistors and transistors that no table above names."""
    big = [lay_box(c[1:5]) for c in (TOP_CHIPS if side == "top" else LOW_CHIPS)]
    big += [lay_box(c[:4]) for c in (TOP_BLOCKS if side == "top" else LOW_BLOCKS)]
    big += [(x - a / 2 - 1.4, x + a / 2 + 1.4, y - b / 2 - 1.4, y + b / 2 + 1.4) for x, y, a, b in SLOTS]
    big.append((-80.4, -66.6, FRONT, FRONT + 4.4))  # the gold tongue
    out = []
    for p in x200_smd.parts(side):
        x, y = p[:2]
        if any(math.hypot(x - a, y - b) < max(r, c) + 0.8 for a, b, r, c in HOLES):
            continue
        if not any(a < x < b and c < y < d for a, b, c, d in big):
            out.append(p)
    return out


def lay_box(c):
    x, y, a, b = c
    return x - a / 2 - 0.9, x + a / 2 + 0.9, y - b / 2 - 0.9, y + b / 2 + 0.9
