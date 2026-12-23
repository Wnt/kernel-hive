"""Drawn boards of the LK40 keyboard (art stage, no Blender): places from the assembly drawing, see gt40.sources.md."""

import random

import art
from inside_art import mix, sheet
from machines import gt40_inside_art as gia
from machines import gt40_layout as lay

GREEN = (70, 104, 70)
BOARD = (311.2, 147.6)  # 12.25 x 5.81 in


def at(px, py):
    """Pixels of the assembly drawing -> mm from the middle of the board."""
    return (px - 573) * 0.2212 - BOARD[0] / 2, BOARD[1] / 2 - (py - 455) * 0.2155


def _d(px, py, pins, up=False):
    return ("d", *at(px, py), pins, up)


PARTS = [
    _d(685, 515, 14, True), _d(782, 527, 14), _d(897, 527, 14), _d(1018, 503, 14), _d(1697, 592, 14),
    *(("t", *at(x, y), 2.6, "small") for x, y in ((1908, 552), (1932, 545), (1912, 580), (1936, 588), (1914, 612), (1934, 622), (725, 650), (1295, 556))),
    *(("r", *at(x, y), 6.4, True, c) for x, y, c in ((598, 618, "res"), (612, 618, "res"), (626, 618, "res2"), (640, 618, "res"), (654, 618, "res"), (668, 618, "res"),
      (1262, 580, "res"), (1300, 600, "res"), (1668, 530, "res"), (1690, 530, "res"), (1712, 530, "res"), (1756, 566, "diode"), (1770, 566, "diode"),
      (840, 500, "res"), (850, 500, "res"), (925, 620, "res"), (940, 620, "res"), (955, 620, "res"))),
    *(("r", *at(x, y), 6.4, False, c) for x, y, c in ((1160, 472, "res"), (1160, 484, "diode"), (870, 560, "res"), (1870, 570, "res"), (1870, 588, "res"),
      (1870, 604, "res"), (1870, 622, "res"), (1870, 640, "res"), (1498, 620, "tantal"), (1110, 484, "tantal"))),
]  # fmt: skip
TRANSMIT = (126.0, 64.0)  # board M7011
M7011 = [("d", x, y, 14, False) for x in (-44, -22, 0, 22) for y in (-18, -6)]
M7011 += lay.scatter(3, 16, (34, -24, 58, 4), [], 1) + [("t", 44, 14, 4.4, "can"), ("t", 54, 14, 4.4, "can")]


def cone():
    """Speaker seen from its front: paper cone with its rings."""
    im, d = sheet(64, 64, 6, (32, 32, 34))
    for r, c in (
        (31, (150, 152, 150)),
        (28.5, (52, 50, 48)),
        (25, (40, 38, 37)),
        (17, (46, 44, 42)),
        (9.5, (30, 29, 29)),
        (8.5, (56, 54, 52)),
    ):
        d.ellipse(((32 - r) * 6, (32 - r) * 6, (32 + r) * 6, (32 + r) * 6), fill=c)
    return im


def rom():
    """White ceramic 40-pin read-only memory with its metal lid."""
    im = art.Image.new("RGB", (14 * 8, 52 * 8), (212, 208, 200))
    d = art.ImageDraw.Draw(im)
    d.rectangle((2.6 * 8, 19 * 8, 11.4 * 8, 32 * 8), fill=(70, 66, 58))
    return im


def open_art(a):
    r = random.Random(2)
    keys = gia.board(*BOARD, PARTS, 71, k=6, mask=GREEN)
    d = art.ImageDraw.Draw(keys)
    for y in range(4):  # wide coupling strips under the key rows
        for i in range(14):
            x0, y0 = (22 + i * 20 + r.uniform(-1, 1)) * 6, (49 + y * 19) * 6
            for s in (0, 7):
                d.rectangle((x0, y0 + s * 6, x0 + 16 * 6, y0 + (s + 4.6) * 6), fill=mix(GREEN, gia.TRACK, 0.8))
    small = gia.board(56, 118, [], 72, k=6, mask=GREEN, quiet=True)
    sender = gia.board(*TRANSMIT, M7011, 73, "M7011", k=6)
    pics = [
        *gia.chip_pics(gia.LAMINATE),
        ("keys", keys),
        ("cursor", small),
        ("m7011", sender),
        ("speaker", cone()),
        ("romtop", rom()),
    ]
    uv, rects = gia.pack(pics, a, (2048, 2048), "gt40k")
    return {"in_uv": uv, "in_rects": rects, "in_boards": gia.plain(uv, rects)}
