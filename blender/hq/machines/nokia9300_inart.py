"""Artwork for the inside of the Nokia 9300: one atlas with both sides of the main board, the flexible boards, the shields and the
labels. All of it is drawn from nokia9300_inlay.py; no photo and no page is used. Small parts are drawn on the board sheets, and the
boxes that stand on the board take their tops from the same place, so a print is always on its own part."""

import math
import random

import art
from machines import nokia9300_inlay as inl
from machines import nokia9300_layout as lay
from machines.nokia9300_inlabels import amber, antenna_back, antenna_top, battery, flex_end, mmc, screen_back, sim
from machines.nokia9300_inpage import (
    BK,
    COLOURS,
    GOLD,
    GOLD_HI,
    INK,
    ImageChops,
    MASK,
    MASK2,
    PH,
    PK,
    PW,
    PX0,
    PY1,
    Page,
    TINNED,
    TRACK,
    TRACK2,
    grain,
    shade,
)


# --- main board -----------------------------------------------------------------------------------------------------


def passive(s, box, look):
    x0, y0, x1, y1 = box
    kind, flat = look[0], look[-1] == "h"
    s.box(x0 - 4, y0 - 4, x1 + 4, y1 + 4, (52, 92, 62))
    body = {"c": (178, 152, 120), "r": (30, 30, 32), "w": (216, 214, 206)}[kind]
    s.box(x0, y0, x1, y1, body)
    n = (x1 - x0 if flat else y1 - y0) * 0.27
    for a in (0, 1):
        if flat:
            q = (x0, y0, x0 + n, y1) if not a else (x1 - n, y0, x1, y1)
        else:
            q = (x0, y0, x1, y0 + n) if not a else (x0, y1 - n, x1, y1)
        s.box(*q, TINNED)


def chip(s, box, look, lines, turn, seed):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    top = {
        "chip": (45, 45, 49),
        "gloss": (17, 17, 20),
        "grey": (92, 94, 98),
        "metal": (186, 188, 188),
        "goldlid": (206, 180, 116),
        "white": (214, 212, 204),
        "tantal": (48, 48, 52),
    }[look]
    s.box(x0 - 6, y0 - 6, x1 + 6, y1 + 6, (24, 52, 34))
    s.box(x0, y0, x1, y1, top)
    if look == "gloss":  # potted: a rim of resin with the ends of the bond pads
        s.box(x0, y0, x1, y1, (12, 12, 14), 26)
        for i in range(60):
            t = (i + 0.5) / 60
            for q in (
                (x0 + 22 + t * (w - 44), y0 + 9),
                (x0 + 22 + t * (w - 44), y1 - 9),
                (x0 + 9, y0 + 22 + t * (h - 44)),
                (x1 - 9, y0 + 22 + t * (h - 44)),
            ):
                s.dot(*q, 1.7, (108, 104, 92))
        s.box(x0 + 14, y0 + 14, x1 - 14, y1 - 14, (40, 40, 45), 5, (150, 126, 74), 2.5)
    elif look == "metal":
        s.box(x0 + 7, y0 + 7, x1 - 7, y1 - 7, (198, 200, 199), 7, (140, 142, 142), 2.5)
    elif look == "white":
        n = 4
        for i in range(n):
            for y in (y0, y1 - 8):
                s.box(x0 + (i + 0.2) * w / n, y, x0 + (i + 0.8) * w / n, y + 8, (150, 150, 146))
        s.dot(cx + w * 0.2, cy, 4, (60, 60, 60))
    elif look == "tantal":
        s.box(x0, y1 - h * 0.26, x1, y1 - h * 0.2, (150, 150, 152))
    elif look == "chip" and w > 60:
        s.box(x0, y0, x1, y1, None, 0, (58, 58, 62), 2.5)
        s.dot(*((x0 + 16, y1 - 16) if turn == 90 else (x1 - 16, y0 + 16)), 6, (66, 66, 70))
    long, short = (h, w) if turn % 180 else (w, h)
    n = len(lines)
    for i, t in enumerate(lines):
        size = min(short * 0.62 / max(n, 1.35), 34)
        off = (i - (n - 1) / 2) * short * 0.8 / max(n, 1.3)
        a = math.radians(turn)
        s.word(
            cx - math.sin(a) * off,
            cy + math.cos(a) * off,
            t,
            size,
            INK.get(look, (120, 120, 120)),
            turn,
            "FiraSansCondensed-Regular",
            long * 0.8,
        )


def tracks(s, cell, colour, seed, dark):
    """Fine lines and via holes under the solder mask, clear of nothing: the parts are drawn over them."""
    r = random.Random(seed)
    x0, x1 = min(p[0] for p in cell), max(p[0] for p in cell)
    y0, y1 = min(p[1] for p in cell), max(p[1] for p in cell)
    mask = art.Image.new("L", s.im.size, 0)
    art.ImageDraw.Draw(mask).polygon(s.q(cell), fill=255)
    lines = art.Image.new("L", s.im.size, 0)
    d = art.ImageDraw.Draw(lines)
    for _ in range(int((x1 - x0) * (y1 - y0) / 5200)):
        x, y, n = r.uniform(x0, x1), r.uniform(y0, y1), r.randint(2, 6)
        dx, dy = r.choice(((1, 0), (0, 1), (-1, 0), (0, -1)))
        a, b = r.uniform(30, 130), r.uniform(20, 90)
        for i in range(n):
            ox, oy = dy * i * 7.5, dx * i * 7.5
            p = [(x + ox, y + oy), (x + ox + dx * a, y + oy + dy * a)]
            p.append((p[1][0] + (dx + dy) * b * 0.5, p[1][1] + (dy + dx) * b * 0.5))
            d.line(s.q(p), fill=255, width=max(1, round(2.6 * s.k)))
    s.im.paste(colour, (0, 0), ImageChops.multiply(mask, lines))
    for _ in range(int((x1 - x0) * (y1 - y0) / 6500)):
        x, y = r.uniform(x0 + 10, x1 - 10), r.uniform(y0 + 10, y1 - 10)
        if mask.getpixel(tuple(int(q) for q in s.q([(x, y)])[0])):
            s.dot(x, y, 4.2, shade(colour, 14))
            s.dot(x, y, 1.7, dark)


def shield_side():
    s = Page(inl.BW, inl.BH, BK, GOLD)
    r = random.Random(3)
    for i in range(1700):  # brushed look of the plated strips
        x, y = r.uniform(30, 1395), r.uniform(110, 1930)
        s.line([(x, y), (x + r.uniform(8, 30), y)], shade(GOLD, r.randint(-7, 9)), 2)
    for i, c in enumerate(inl.CELLS):
        s.poly(c, (54, 76, 68) if i == 2 else MASK)  # the radio field has a grey coat
        tracks(s, c, TRACK, i, (20, 44, 28))
    for path in inl.RIBS:  # stitching of the ground strips
        for a, b in zip(path, path[1:], strict=False):
            n = int(math.dist(a, b) / 24)
            for i in range(n):
                t = (i + 0.5) / n
                s.dot(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2.6, (112, 100, 66))
    for x, y in ((1352, 238), (128, 1650)):
        s.dot(x, y, 36, (26, 44, 32))
        s.dot(x, y, 14, GOLD_HI)
    for x, y, q in inl.HOLES:
        s.dot(x, y, q + 7, GOLD_HI)
        s.dot(x, y, q, (30, 34, 30))
    for i, q in enumerate(inl.S_CHIPS):
        chip(s, q[0], q[2], q[3], q[4], i)
    for b, _, look in inl.S_SMALL:
        passive(s, b, look)
    for y in range(758, 1218, 24):  # row of vias along the infrared side
        s.dot(1352, y, 6, GOLD_HI)
    for x in (505, *(630 + 30 * i for i in range(13))):
        s.box(x - 11, 1788, x + 11, 1850, TINNED, 5)
    s.word(268, 1070, "3", 22, (196, 206, 190), 180)
    return s.done()


def card_side():
    s = Page(inl.BW, inl.BH, BK, MASK2)
    cell = [(1450 - x, y + 13) for x, y in inl.OUTLINE]
    tracks(s, cell, TRACK2, 41, (16, 60, 34))
    for q in (
        [(55, 126), (212, 126), (212, 190), (175, 240), (55, 240)],
        [(1236, 150), (1360, 150), (1360, 248), (1290, 248), (1250, 226)],
        [(1196, 1690), (1335, 1690), (1360, 1840), (1300, 1840), (1300, 1925), (1196, 1925)],
        [(215, 1718), (290, 1718), (290, 1850), (170, 1850), (150, 1790)],
    ):
        s.poly(q, GOLD)
    for x, y, r in inl.HOLES:
        s.dot(1448 - x, y + 13, r + 6, GOLD_HI)
        s.dot(1448 - x, y + 13, r, (26, 34, 28))
    for x, y in ((1308, 274), (190, 1724)):
        s.dot(x, y, 33, (16, 36, 24))
        s.dot(x, y, 14, GOLD_HI)
    for x, y, r in inl.PADS:
        s.dot(x, y, r, GOLD_HI, (170, 150, 90), 2)
    for x, y, a, b in inl.RINGS:
        s.dot(x, y, a, GOLD_HI)
        s.dot(x, y, b + 8, MASK2)
        s.dot(x, y, b, (190, 192, 190))
    for q in ((118, 526, 19), (138, 586, 20), (616, 662, 21)):
        s.dot(*q, GOLD_HI)
    for y in (690, 903, 1115, 1259, 1406):
        s.box(92, y - 23, 146, y + 23, GOLD_HI, 6)
    s.box(626, 1738, 674, 1784, GOLD_HI, 5)
    for y in (1754, 1830):
        s.box(786, y, 910, y + 64, GOLD_HI, 3)
    for i, q in enumerate(inl.C_CHIPS):
        chip(s, q[0], q[2], q[3], q[4], 50 + i)
    for b, _, look in inl.C_SMALL:
        passive(s, b, look)
    # connectors: feet beside the body
    for (x0, y0, x1, y1), n in ((inl.FLEX_LID, 30), (inl.FLEX_KEYS, 17)):
        for i in range(n):
            y = y0 + 22 + (y1 - y0 - 44) * i / (n - 1)
            s.box(x0 - 12, y - 4, x0 + 4, y + 4, TINNED)
            s.box(x1 - 4, y - 4, x1 + 10, y + 4, TINNED)
    for a, b in (
        ((1264, 306), (1264, 345)),
        ((1264, 306), (1300, 306)),
        ((1264, 920), (1264, 880)),
        ((1264, 920), (1346, 920)),
    ):
        s.line([a, b], GOLD_HI, 4)
    s.word(1300, 610, "94V-0  3/3", 28, GOLD_HI, 270)
    s.word(1100, 1694, "1BC_10", 27, GOLD_HI, 180)
    s.word(190, 1640, "8\\8", 30, GOLD_HI, 270)
    x0, y0, x1, y1 = inl.MMC_BLOCK
    s.box(x0, y0, x1, y1, (58, 58, 60))
    s.word(x1 - 22, 1330, "MMC", 22, (24, 24, 26), 90)
    x0, y0, x1, y1 = inl.BATTERY_BLOCK
    s.box(x0, y0, x1, y1, (38, 38, 40))
    s.word(980, 178, "MCH", 28, (22, 22, 24), 180)
    x0, y0, x1, y1 = inl.SIM_BLOCK
    s.box(x0, y0, x1, y1, (46, 46, 48))
    return s.done()


CAN_LID = (186, 162, 110)


def can_lid():
    s = Page(960, 456, BK, CAN_LID, lambda x, y: (x - 350, y - 610))
    r = random.Random(9)
    for _ in range(900):
        x, y = r.uniform(350, 1310), r.uniform(610, 1066)
        s.line([(x, y), (x, y + r.uniform(10, 40))], shade(CAN_LID, r.randint(-9, 9)), 1.6)

    def hole(x, y, q):
        s.dot(x, y, q + 2, (214, 192, 140))
        s.dot(x, y, q, (22, 23, 24))

    for i, y in enumerate((692, 728, 764, 800, 837, 873, 909, 945, 981)):
        for x in range(1232 - 36 * (i % 2 == 0), 400, -73):
            clear = x > 860 or (y > 740 and x < 760) or y > 930 or (y > 890 and x > 740)
            valley = 760 < x < 900 and y < 940 or (y > 960 and not 420 < x < 1210)
            if clear and not valley and all(math.dist((x, y), q[:2]) > q[2] + 16 for q in inl.CAN_HOLES):
                hole(x, y, 12.5)
    for q in inl.CAN_HOLES:
        hole(*q)
    return s.done()


# --- plan sheets: seen from the outside of the lid, hinge edge up ------------------------------------------------------------


def plan(bg):
    return Page(PW, PH, PK, bg, lambda x, y: (x - PX0, PY1 - y))


def runs(s, pts, n, pitch, colour, w):
    """n parallel tracks along a path."""
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        out = []
        for k, p in enumerate(pts):
            a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
            q = math.dist(a, b)
            out.append((p[0] - (b[1] - a[1]) / q * o, p[1] + (b[0] - a[0]) / q * o))
        s.line(out, colour, w)


FLEX, FLEX_LO, FLEX_HI = (204, 118, 24), (150, 78, 20), (226, 146, 48)


def keypad_board():
    """The keypad board on the frame of the lid, with the white sheet that holds its domes."""
    s = plan(COLOURS["magnesium"])
    flex = [
        (63.4, -9.0),
        (63.4, -42.0),
        (57.0, -47.2),
        (30, -48.4),
        (-39.6, -48.4),
        (-41.4, -46.6),
        (-41.4, -4.0),
        (30, -3.6),
        (57.4, -4.6),
        (60.2, -9.0),
    ]
    s.poly(flex, FLEX)
    x0, y0, x1, y1 = inl.WINDOW
    runs(s, [(56.0, -40), (52.0, -45.6), (30, -46.4), (-20, -46.2)], 6, 0.55, FLEX_LO, 0.22)
    runs(s, [(60, -12), (54, -5.8), (30, -5.4), (6, -5.4)], 5, 0.5, FLEX_LO, 0.2)
    s.box(-41.6, -48.6, -22.0, -44.0, (34, 88, 52))  # stiffer green part with the lamp driver
    for q, _ in inl.LID_PARTS:
        s.box(*q, (40, 40, 43))
    for x in (-44.6, -30.4, -21.0, -19.6):
        s.box(x, -46.4, x + 0.6, -45.4, (180, 150, 116))
    s.dot(-41.5, -45.4, 1.5, (60, 60, 64), (120, 100, 70), 0.3)
    s.box(x0, y0, x1, y1, (138, 141, 144))  # back of the wide screen in the opening
    s.box(x0, y0, x1, y1, None, 0, (70, 72, 76), 0.6)
    s.box(15, -28.6, 47, -23.4, (232, 233, 230), 0.2)
    s.word(31, -26.0, "640 x 200 LCD", 1.5, (60, 60, 62))
    # white sheet over the domes
    s.poly([(8.8, -5.6), (8.8, -44.8), (-41.8, -42.0), (-41.8, -5.6)], (206, 208, 208))
    for x, y in inl.DOMES:
        s.dot(x, y, 2.6, (218, 220, 220), (158, 161, 163), 0.2)
    for x, y in inl.NAV_DOMES:
        s.dot(x, y, 2.3, (218, 220, 220), (158, 161, 163), 0.2)
    for x, y in inl.LAMPS:
        s.box(x - 1.3, y - 0.9, x + 1.3, y + 0.9, (208, 190, 130), 0.4)
        s.box(x - 0.8, y - 0.5, x + 0.8, y + 0.5, (246, 240, 196), 0.2)
    s.word(-13, -16.3, "DMC07172", 1.7, (96, 98, 102), 0, "FiraSansCondensed-Regular")
    s.word(-13, -33.4, "V2 1", 1.5, (96, 98, 102))
    # end at the earpiece: gold pads, dome of the power key, socket of the outer display
    x, y = lay.POWER
    s.dot(x, y, 2.4, (190, 192, 190), (228, 200, 120), 0.5)
    for d in (-3.4, 3.4):
        s.dot(59.6, -25.1 + d, 1.0, GOLD_HI)
    s.box(55.0, -20.6, 60.6, -14.6, (34, 34, 36), 0.3)
    for i in range(10):
        for a in (55.4, 60.0):
            s.box(a, -20.2 + i * 0.56, a + 0.4, -19.9 + i * 0.56, GOLD_HI)
    for i in range(5):
        s.box(56.0 + i * 1.1, -13.4, 56.6 + i * 1.1, -12.4, (180, 150, 116))
    for a in (56.0, 58.6):
        s.box(a, -11.4, a + 1.9, -9.9, (40, 40, 43))
    # branch to the wide screen
    s.poly(
        [
            (-43.4, -6.0),
            (-52.4, -6.0),
            (-52.4, -10.4),
            (-59.0, -10.4),
            (-59.0, -13.6),
            (-52.4, -13.6),
            (-52.4, -27.4),
            (-59.0, -27.4),
            (-59.0, -30.6),
            (-52.4, -30.6),
            (-52.4, -34.6),
            (-43.4, -34.6),
        ],
        FLEX,
    )
    s.box(-51.2, -20.4, -44.6, -7.2, FLEX_HI)
    for i in range(24):
        s.line([(-51.0, -7.8 - i * 0.53), (-44.8, -7.8 - i * 0.53)], FLEX_LO, 0.18)
    return s.done()


def keyboard_board():
    """The white sheet over the 67 key switches, the joystick's orange flex beside it."""
    s = plan(COLOURS["magnesium"])
    for q in (
        [
            (-63.4, -7.2),
            (-55.0, -7.2),
            (-55.0, -16.0),
            (-57.0, -20),
            (-57.0, -44),
            (-61.0, -40),
            (-61.0, -16.0),
            (-63.4, -16.0),
        ],
        [(45.4, -31.6), (61.4, -31.6), (61.4, -45.4), (45.4, -45.4)],
        [(57, -8), (64, -13), (64, -20), (57, -20)],
    ):
        s.poly(q, FLEX)
    runs(s, [(-60.4, -15), (-59.0, -20), (-59.0, -40)], 4, 0.6, FLEX_LO, 0.22)
    runs(s, [(46, -32.6), (61, -32.6), (60.6, -45)], 3, 0.5, FLEX_LO, 0.2)
    s.box(-61.6, -14.8, -60.0, -11.8, (38, 38, 40))
    for i in range(4):
        for a in (-62.2, -59.9):
            s.box(a, -14.5 + i * 0.75, a + 0.5, -14.1 + i * 0.75, TINNED)
    for i in range(3):
        s.box(-62.2, -9.0 - i * 1.0, -60.6, -8.4 - i * 1.0, (180, 150, 116) if i else (30, 30, 32))
    s.poly(
        [
            (-57.0, -5.2),
            (-56.6, -44.4),
            (-54.6, -46.2),
            (-30, -48.2),
            (0, -48.6),
            (30, -48.2),
            (44.4, -47.0),
            (44.4, -30.8),
            (59.6, -30.8),
            (60.4, -29.4),
            (60.4, -9.4),
            (56, -5.0),
            (30, -4.0),
            (0, -3.8),
            (-30, -4.0),
        ],
        (206, 208, 208),
    )
    for i, (x, y) in enumerate(inl.KEY_DOMES):
        if i < 8:
            s.dot(x, y, 2.5, (218, 220, 220), (164, 167, 169), 0.18)
        else:
            s.box(x - 3.4, y - 2.5, x + 3.4, y + 2.5, (218, 220, 220), 2.4, (164, 167, 169), 0.18)
    for x, y in ((-7, -13.6), (10, -14.0), (-1.6, -36.6), (12.4, -36.0)):
        s.dot(x, y, 0.55, (206, 104, 50))
    for x, y in ((-44, -14.8), (35.6, -14.6), (-16.4, -22.6)):
        s.dot(x, y, 0.55, (84, 86, 82))
    s.word(-14.6, -25.0, "DMC07248 V2.1", 1.3, (92, 94, 98))
    s.word(18.6, -20.6, "1CP", 1.6, (92, 94, 98), 270)
    return s.done()


def display_shield():
    """Pressed steel with the holes for the domes; its end round the outer display is black plastic."""
    s = plan((184, 182, 174))
    s.box(9.4, -52, 67, 1, (27, 27, 29))
    edge = [
        (8.6, -5.2),
        (-30.0, -5.6),
        (-41.6, -8.8),
        (-46.0, -15.5),
        (-47.0, -25.1),
        (-46.0, -34.5),
        (-41.6, -41.4),
        (-30.0, -44.6),
        (8.6, -45.0),
    ]
    curve = lay.smooth(edge, 6)
    s.line(curve, (138, 136, 130), 0.55)
    s.line([(x + 0.5, y - 0.35) for x, y in curve], (214, 212, 204), 0.3)
    s.line([(8.6, -3.8), (-61.6, -4.6), (-63.0, -9), (-63.0, -41), (-60, -45.2), (8.6, -47.2)], (146, 144, 137), 0.3)
    s.dot(5.6, -14.4, 0.7, (26, 26, 26))
    s.dot(7.6, -46.2, 0.8, (26, 26, 26))
    s.dot(-44.0, -20.0, 0.7, (26, 26, 26))
    return s.done()


def keyboard_under():
    """Back of the keyboard: a steel plate with the black rubber of every key pressed through it."""
    s = plan((128, 126, 120))
    s.poly(
        [(-58.6, -3.2), (62, -3.2), (62, -44), (50, -47.8), (0, -49.2), (-54, -47.4), (-58.6, -43)],
        (140, 138, 131),
    )
    for i, (x, y) in enumerate(inl.KEY_DOMES):
        a, b = (q / 2 + 0.15 for q in inl.pad_size(i))
        s.box(x - a, y - b, x + a, y + b, (24, 24, 26), 2.5, (92, 90, 86), 0.2)
    for x, y in ((-57, -5), (-57, -30), (-20, -4.2), (22, -4.2), (60, -10), (60, -28), (-30, -47.6), (18, -48.0)):
        s.dot(x, y, 0.9, (186, 186, 182), (96, 96, 94), 0.2)
    return s.done()


def shield_under():
    s = plan(shade(COLOURS["magnesium"], 10))
    for path in inl.RIBS:
        s.line([inl.shield_mm(*p) for p in path], shade(COLOURS["magnesium"], -16), 1.1)
    s.poly([(47.4, -17), (58, -17), (58, -13), (62, -13), (62, -29), (52, -31), (47.4, -31)], FLEX)
    for x, y in ((51, -21), (51, -26)):
        s.dot(x, y, 1.6, GOLD_HI)
    runs(s, [(53, -19), (60, -19), (60.6, -28)], 2, 0.7, FLEX_LO, 0.3)
    s.box(4.6, -43.0, 41.6, -3.4, (172, 174, 172), 0.6)
    return s.done()


SMALLER = {
    "nokia9300_skin.jpg": 0.66,
    "nokia9300_bits.png": 0.75,
}  # the closed machine's sheets, for a lighter open file


def artwork(a):
    for name, k in SMALLER.items():
        im = art.Image.open(f"{a}/{name}")
        im = im.resize((round(im.width * k), round(im.height * k)), art.Image.LANCZOS)
        im.save(f"{a}/open_{name}", quality=93)
    big = art.Atlas(4096, 4096, bg=(60, 60, 60, 255), pad=8)
    boards = {"S": shield_side(), "C": card_side()}
    side = art.Atlas(1740, 1890, bg=(60, 60, 60, 255), pad=8)
    pics = {"screen_back": screen_back(), "bat_front": battery(True), "bat_back": battery(False), "can": can_lid(), "mmc_front": mmc(True), "mmc_back": mmc(False), "sim_front": sim(True),
            "sim_back": sim(False), "ant_top": antenna_top(), "ant_back": antenna_back(), "flex_end": flex_end(), "amber": amber()}  # fmt: skip
    inner = {n: side.add(p.convert("RGBA")) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    uv = {}
    for n, c in COLOURS.items():
        u0, v0, u1, v1 = side.add(art.Image.new("RGBA", (16, 16), (*c, 255)))
        uv[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    out = {n: big.add(p.convert("RGBA")) for n, p in boards.items()}
    x0, y0, x1, y1 = big.add(side.im)

    def nest(u, v):
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * v

    out |= {n: (*nest(*r[:2]), *nest(*r[2:])) for n, r in inner.items()}
    uv = {n: nest(*q) for n, q in uv.items()}
    plans = {
        "ui": keypad_board(),
        "keys": keyboard_board(),
        "uishield": grain(display_shield(), 2.2, 5),
        "kbunder": grain(keyboard_under(), 2.0, 6),
        "shunder": grain(shield_under(), 3.0, 7),
    }
    out |= {n: big.add(p.convert("RGBA")) for n, p in plans.items()}
    big.im.convert("RGB").save(f"{a}/nokia9300_inside.png")
    art.Image.new("RGBA", (16, 16), (150, 158, 166, 38)).save(f"{a}/nokia9300_pane.png")
    return {"in": {n: (r, 1) for n, r in out.items()}, "in_uv": uv}
