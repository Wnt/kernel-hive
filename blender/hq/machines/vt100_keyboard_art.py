"""The VT100 keyboard's circuit board: table of places, drawn picture and small atlas (art stage, no Blender).

Places are pixels of the square photo of the board (46 px = one key pitch of 19.05 mm); see vt100.sources.md.
"""

import art
from inside_art import PAD, SILK, Board, mix, pack
from machines.vt100_inside_art import EXTRA, pads, tracks

K = 46 / 19.05  # photo pixels to a millimetre
X0, Y0, X1, Y1 = 20, 30, 1060, 438  # board in the photo
W, H = (X1 - X0) / K, (Y1 - Y0) / K
DRAW = 4.6  # drawn pixels to a millimetre

STEMS = [
    *((x, 168) for x in (117, 616, 662, 707, 753, 889, 935, 981, 1027)),
    *((x, 213) for x in (107, 153, 199, 246, 292, 339, 385, 431, 477, 523, 569, 616, 662, 707, 755, 801, 889, 935, 981, 1027)),
    *((x, 259) for x in (117, 174, 220, 268, 315, 361, 407, 453, 499, 545, 592, 639, 685, 733, 777, 889, 935, 981, 1027)),
    *((x, 305) for x in (71, 117, 187, 233, 280, 326, 372, 418, 464, 511, 557, 604, 650, 714, 777, 889, 935, 981)),
    *((x, 351) for x in (71, 141, 211, 257, 304, 350, 396, 442, 488, 534, 581, 627, 695, 764, 911, 981)),
    (1027, 328),
    (407, 397),
]  # fmt: skip
CHIPS = ((280, 57, 14), (347, 57, 14), (415, 57, 16), (486, 57, 14), (280, 88, 14), (347, 88, 14), (280, 123, 14), (347, 123, 14),
         (64, 90, 14), (174, 115, 40), (114, 392, 14), (187, 392, 14), (629, 57, 8), (598, 90, 8))  # fmt: skip
# upright resistors: x, y, body colour
RES = [*((159 + 6.4 * i, 74, "band1") for i in range(8)), *((x, 120, "band1") for x in (37, 47, 56, 66, 72, 78, 84, 92)),
       *((418 + 9.1 * i, 120, "band0") for i in range(12)), *((x, 55, "resblue") for x in (583, 592, 602, 612)),
       *((x, 57, "band0") for x in (621, 629, 638, 672, 695)), (573, 63, "band2"), (245, 62, "band1"), (452, 62, "band1"),
       *((x, 118, "band1") for x in (570, 580, 590, 598, 608)), (635, 92, "band1"), (672, 90, "band1"), (708, 53, "band1"),
       (75, 396, "band1")]  # fmt: skip
LEDS = [279 + 37 * i for i in range(7)]
LINKS = [(817, 866, 44 + 5.35 * i) for i in range(10)]
# tin-plated ground areas, photo pixels
TIN = [(253, 58, 575, 74), (365, 108, 412, 160), (410, 130, 590, 165), (524, 96, 562, 165), (690, 76, 758, 142), (612, 108, 760, 142),
       (788, 38, 885, 42), (886, 36, 1055, 142), (853, 110, 940, 142), (853, 142, 862, 385), (825, 182, 862, 385), (820, 376, 1055, 394),
       (600, 376, 860, 394), (70, 412, 640, 430), (70, 380, 86, 430), (275, 382, 520, 410), (600, 394, 642, 432), (1048, 36, 1055, 394)]  # fmt: skip


def mm(x, y):
    """Photo pixel -> mm from the upper left corner, y down."""
    return (x - X0) / K, (y - Y0) / K


def picture():
    green, light = (66, 118, 74), (196, 200, 190)
    b = Board(W, H, green, lambda u, v: (u * DRAW, v * DRAW), 23, (150, 176, 144), DRAW)
    b.fabric(60, dots=0.0)
    for x0, y0, x1, y1 in (
        (36, 50, 206, 62),
        (640, 396, 870, 428),
        (960, 36, 1012, 44),
    ):  # bare laminate, no copper below
        b.d.rectangle((*b.px(*mm(x0, y0)), *b.px(*mm(x1, y1))), fill=(126, 124, 90))
    for x0, y0, x1, y1 in TIN:
        b.d.rectangle((*b.px(*mm(x0, y0)), *b.px(*mm(x1, y1))), fill=light)
    for x, y in ((926, 57), (972, 69), (929, 81), (976, 93), (1020, 57), (1020, 81), (1020, 105), (1020, 129), (979, 117), (871, 120),
                 (896, 129), (982, 129), (700, 135), (620, 383), (672, 380), (720, 380), (766, 380), (812, 377)):  # fmt: skip
        b.d.rectangle(
            (*b.px(*mm(x - 7, y - 1.5)), *b.px(*mm(x + 7, y + 1.5))), fill=mix(green, (0, 0, 0), 0.6)
        )  # slits in the tin
    b.d.rectangle((*b.px(*mm(810, 40)), *b.px(*mm(872, 97))), fill=green)
    places = [(*mm(x, y), p, 15.24 if p == 40 else 7.62) for x, y, p in CHIPS]
    tracks(b, places, 190, (204, 210, 196), 12)
    for i in range(5):  # diagonal runs to the pad
        pts = [mm(868, 44 + i * 9), mm(884 + i * 2, 44 + i * 9), mm(974 - i * 7, 142)]
        b.d.line([b.px(*p) for p in pts], fill=(204, 210, 196), width=6)
        pts = [mm(817, 62 + i * 8), mm(800 - i * 4, 62 + i * 8), mm(800 - i * 4, 142)]
        b.d.line([b.px(*p) for p in pts], fill=(204, 210, 196), width=5)
    for x, y, p, w in places:
        pads(b, x, y, p, w, 0.8)
    for x, y, _ in RES:
        for s in (-1, 1):
            b.dot(mm(x, y)[0], mm(x, y)[1] + s * 5, 0.8, PAD)
    for x0, x1, y in LINKS:
        for x in (x0, x1):
            b.dot(*mm(x, y), 0.9, PAD)
    for x, y in ((841, 128), (841, 212)):
        b.dot(*mm(x, y), 2.9, (96, 128, 88))
    b.word(*mm(735, 409), "CS*ABCDEFHJKLM", 5.0)
    b.word(*mm(674, 427), "SIDE1", 5.0)
    for s, x, y in (("E14", 52, 70), ("E10", 266, 40), ("E7", 318, 60), ("E3", 508, 40), ("E9", 249, 80), ("E8", 251, 118), ("E2", 572, 97),
                    ("E1", 748, 56), ("J1", 816, 112), ("E13", 93, 410), ("E11", 160, 392)):  # fmt: skip
        b.word(*mm(x, y), s, 2.8)
    return b.im


def below():
    k = DRAW / 2
    b = Board(W, H, (84, 128, 82), lambda u, v: (u * k, v * k), 3, (150, 176, 140), k)
    places = [(*mm(x, y), p, 15.24 if p == 40 else 7.62) for x, y, p in CHIPS]
    tracks(b, places + [(*mm(x, y), 4, 5.08) for x, y in STEMS], 330, (176, 192, 164), 4)
    for x, y, p, w in places:
        pads(b, x, y, p, w, 0.9)
    for x, y in STEMS:
        for s in (-1, 1):
            b.dot(mm(x, y)[0] + s * 2, mm(x, y)[1], 1.0, (206, 208, 200))
    return b.im


def open_art(a):
    top, low = picture(), below()
    w, h = top.width, top.height + low.height + 24
    im = art.Image.new("RGB", (w, h), (168, 172, 116))
    im.paste(top, (0, 0))
    im.paste(low, (0, top.height + 24))
    im.save(f"{a}/vt100_keyboard_board.png")
    out = {
        "keys": (0, 1 - top.height / h, 1, 1),
        "under_keys": (0, 0, low.width / w, low.height / h),
        "edge": (0.75, 0.1),
    }
    grille = art.Image.new("RGB", (64, 64), (60, 58, 54))
    uv, rects = pack([("plain", grille)], f"{a}/vt100_keyboard_bits.png", (512, 512),
                     EXTRA | {"resblue": (120, 176, 186), "steelgold": (150, 140, 112), "silk": SILK, "faston": (206, 40, 70)})  # fmt: skip
    return {"kin_board": out, "kin_uv": uv, "kin_rects": rects}
