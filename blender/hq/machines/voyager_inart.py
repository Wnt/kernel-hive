"""Printed matter for the inside of the SPARCstation Voyager: its boards, chip tops and labels in one opaque atlas, `voyager_inside.png`.
All of it is drawn, from voyager_inlayout.py and beside photos of an open machine. Serial numbers, bar codes and dates are left out.
The chips and labels are in voyager_inprints.py. Sources: voyager.sources.md, "Inside".
"""

import math
import random

from machines import voyager_inlayout as lay
from machines import voyager_inprints as prints
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import SILK, P, PB
from machines.ibm5160_open_art import mix, pack
from machines.voyager_inprints import COLOURS, GREEN, LIGHT, OLIVE, OLIVEL, Image

PAD, HOLE = (188, 190, 184), (176, 170, 158)


def board(outline, box, k, bg, bare):
    """Sheet with the solder mask inside the outline and bare yellow board along its edge."""
    s = Sheet(box, k, bare)
    s.d.polygon([s.p(*q) for q in outline], fill=bg)
    s.d.line([s.p(*q) for q in (*outline, outline[0])], fill=bare, width=round(1.2 * k), joint="curve")
    return s


def legs(s, x, y, w, h, side, n, ink=PAD):
    """Feet of a chip on their pads; they reach 1.9 mm out of the body."""
    e = 1.9
    for i in range(n):
        q = (i - (n - 1) / 2) / n
        if side in "qh":
            for t in (-1, 1):
                s.rect(x + q * (w - 1.2), y + t * (h / 2 + e / 2 - 0.2), min(0.55 * w / n, 0.9), e, ink)
        if side in "qv":
            for t in (-1, 1):
                s.rect(x + t * (w / 2 + e / 2 - 0.2), y + q * (h - 1.2), e, min(0.55 * h / n, 0.9), ink)


def keyhole(s, x, y, up=1):
    s.ring(x, y, 5.6, mix(s.im.getpixel((2, 2)), LIGHT, 0.5))
    s.ring(x, y - 1.6 * up, 3.5, HOLE)
    s.rect(x, y + 1.6 * up, 3.6, 5, HOLE)
    s.ring(x, y + 2.6 * up, 2.4, (206, 208, 208), (120, 122, 122), 2)


def chips(s, put, table, silk):
    for _, x0, y0, x1, y1, side, n, _ in table:
        x, y, w, h = lay.field(put, x0, y0, x1, y1)
        s.rect(x, y, w + 5.4, h + 5.4, None, silk, 2)
        legs(s, x, y, w, h, side, n)


def pads(s, put, boxes):
    for x0, y0, x1, y1 in boxes:
        x, y, w, h = lay.field(put, x0, y0, x1, y1)
        a, b = (1.8, 0.8) if w > h else (0.8, 1.8)
        s.rect(x, y, w + a + 1.2, h + b + 1.2, None, SILK, 2)
        s.rect(x, y, w + a, h + b, PAD)


def names(s, put, rows, mm=1.7):
    for t, px, py, turn in rows:
        s.text(*put(px, py), t, mm, SILK, P, turn)


def cpu(back=False):
    k = 2.2 if back else 6.0
    s = board(lay.CPU, lay.CPU_BOX, k, GREEN, (168, 172, 104))
    rng = random.Random("voyager" + str(back))
    area = (-160, 43, 148, 144)
    if not back:
        for x, y, w, h in (
            (36, 191, 22, 16),
            (104, 142, 88, 6),
            (143, 96, 12, 84),
            (-50, 170, 14, 40),
        ):  # copper seen through the mask
            s.rect(x, y, w, h, mix(GREEN, LIGHT, 0.6))
    s.tracks(
        area,
        520,
        (88, 96, 48),
        rng,
        (
            ((-10, 150), (20, 132), 26),
            ((-60, 130), (-26, 134), 30),
            ((-70, 60), (-40, 90), 30),
            ((0, 128), (30, 104), 24),
            ((30, 80), (70, 70), 16),
            ((60, 118), (80, 100), 18),
        ),
    )
    s.tracks((-60, 146, 32, 194), 130, (78, 90, 46), rng)
    s.vias(area, 1300, rng, (150, 158, 130))
    s.vias((-60, 146, 60, 184), 420, rng, (150, 158, 130))
    x, y = lay.rear(*lay.PGA[4:6])
    for i in range(18):
        for j in range(18):
            if max(abs(i - 8.5), abs(j - 8.5)) > 4:
                s.ring(x + (i - 8.5) * 2.3, y + (j - 8.5) * 2.3, 0.6, PAD)
    for i in range(16):
        s.ring(*lay.rear(1290, 684 + 12 * i), 0.8, PAD)
        s.ring(*lay.rear(1350, 684 + 12 * i), 0.8, PAD)
    if back:
        s.parts(lay.small(lay.rear, (640, 215, 1525, 900), [], 160, "under"), rng, 0, GREEN)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    chips(s, lay.rear, lay.CHIPS, SILK)
    pads(s, lay.rear, lay.TANTS)
    for _, x0, y0, x1, y1, _ in lay.BLOCKS:
        x, y, w, h = lay.field(lay.rear, x0, y0, x1, y1)
        s.rect(x, y, w + 2.0, h + 2.0, None, SILK, 1)
    s.parts(lay.cpu_small(), rng, 0.45, GREEN)
    for px, py in lay.PINS[:2]:
        keyhole(s, *lay.rear(px, py + 14), 1 if py < 400 else 1)
    keyhole(s, *lay.rear(1562, 858))
    s.ring(*lay.rear(1011, 245), 2.3, HOLE, (206, 210, 120), 3)
    rows = [("U0401", 662, 505, 0), ("U1704", 822, 650, 0), ("U1302", 965, 672, 0), ("U1507", 1296, 664, 0), ("U1301", 1428, 547, 0), ("U1600", 730, 667, 0), ("U1101", 886, 765, 0), ("U1201", 600, 685, 0), ("U1702", 852, 700, 90), ("J0861", 812, 909, 0), ("J1200", 1358, 870, 0),
            ("K1400", 899, 706, 90), ("T1400", 1022, 738, 0), ("T1401", 1130, 738, 0), ("U0200", 686, 250, 90), ("U0300", 650, 462, 0), ("U0301", 700, 462, 0), ("X0100", 726, 281, 0), ("J1804", 582, 818, 0), ("U1105", 560, 780, 90), ("X1104", 828, 852, 0), ("X1300", 1440, 645, 0), ("X1301", 1378, 694, 0), ("U1103", 790, 899, 0)]  # fmt: skip
    names(s, lay.rear, rows, 2.0)
    s.text(*lay.rear(1047, 316), "J0900", 3.2, SILK, P, 90)
    for q, x0, y0, x1, y1 in lay.STICKERS:
        x, y, w, h = lay.field(lay.rear, x0, y0, x1, y1)
        prints.sticker(s, q, x, y, w, h)
    s.text(6, 35, "", 2)
    return s.im


def video(back=False):
    k = 2.2 if back else 6.4
    s = board(lay.VIDEO, lay.VIDEO_BOX, k, OLIVE, OLIVEL)
    rng = random.Random("video" + str(back))
    s.tracks(
        (-150, 98, 42, 144),
        220,
        (104, 104, 46),
        rng,
        (((-80, 126), (-60, 108), 16), ((-68, 90), (-34, 100), 26), ((-36, 118), (0, 110), 22)),
    )
    s.tracks((-100, 60, 42, 98), 160, (104, 104, 46), rng)
    s.vias((-156, 98, 42, 144), 620, rng, (158, 160, 128))
    s.vias((-104, 60, 42, 98), 380, rng, (158, 160, 128))
    x, y, w, h = lay.field(lay.front, *lay.VPGA)
    for i in range(18):
        for j in range(18):
            if max(abs(i - 8.5), abs(j - 8.5)) > 4:
                s.ring(x + (i - 8.5) * w / 18, y + (j - 8.5) * h / 18, 0.55, PAD)
    if back:
        s.parts(lay.small(lay.front, (100, 60, 1200, 540), [], 90, "under video"), rng, 0, OLIVE)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.rect(x, y, w + 2.6, h + 2.6, None, SILK, 2)
    chips(s, lay.front, lay.VCHIPS, SILK)
    pads(s, lay.front, lay.VTANTS)
    s.parts(lay.video_small(), rng, 0.4, OLIVE)
    keyhole(s, *lay.front(84, 292), -1)
    keyhole(s, *lay.front(374, 530), -1)
    s.ring(*lay.front(46, 50), 3.4, PAD)
    rows = [
        ("U0701", 545, 196, 180),
        ("U0302", 262, 112, -90),
        ("U0301", 446, 112, -90),
        ("U0304", 280, 232, -90),
        ("U0303", 458, 246, -90),
        ("U0601", 420, 314, 180),
        ("J0901", 910, 104, 180),
        ("U0101", 758, 324, 90),
        ("J0903", 1072, 400, -90),
        ("L0601", 830, 563, 180),
        ("C0801", 1226, 190, -90),
        ("U0103", 686, 184, 180),
        ("U0202", 715, 258, 180),
        ("C0609", 520, 566, 180),
    ]
    names(s, lay.front, rows, 2.0)
    for i, c in enumerate("VUTRPNMLKJHGFEDCBA"):
        s.text(x - w / 2 + (i + 0.5) * w / 18, y + h / 2 + 2.6, c, 1.5, SILK, P, 180)
    s.text(-41, 142.6, "SUN MICROSYSTEMS", 2.3, SILK, P, 180)
    prints.sticker(s, "uk", *lay.front(570, 40), 19.6, 3.2, 180)
    return s.im


def flat(outline, box, k, seed, n, bg=GREEN, bare=(150, 160, 96), text=()):
    """Plain green board with invented tracks and small parts: the IR board and the I/O board, whose upper faces the photos show in part."""
    s = board(outline, box, k, bg, bare)
    rng = random.Random(seed)
    area = (box[0] + 3, box[1] + 3, box[2] - 3, box[3] - 3)
    s.tracks(area, n, mix(bg, (120, 150, 70), 0.6), rng)
    s.vias(area, n * 2, rng, (150, 160, 130))
    for x, y, t, mm, turn in text:
        s.text(x, y, t, mm, SILK, P, turn)
    return s


def io(back=False):
    s = flat(lay.IO, lay.IO_BOX, 2.0 if back else 4.6, "io", 260)
    if back:
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    x0, x1, y0, y1, _ = lay.SOCKET_IO
    for i in range(80):
        for y in (y0 + 1.2, y1 - 1.2):
            s.ring(x0 + 1 + i * 1.27, y, 0.45, PAD)
    s.parts(prints.io_small(), random.Random("io parts"), 0.4, GREEN)
    s.rect(18, 40, 26, 4.2, (232, 232, 226))
    return s.im


def ir(back=False):
    s = flat(lay.IR, lay.IR_BOX, 2.4 if back else 6.0, "ir", 90, text=((110, -59.9, "SUN MICROSYSTEMS", 1.5, 0),))
    if back:
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts(prints.IR_SMALL, random.Random("ir parts"), 0.5, GREEN)
    return s.im


def artwork(a):
    pics = prints.pictures() | {
        "cpu": cpu(),
        "cpu_b": cpu(True),
        "video": video(),
        "video_b": video(True),
        "io": io(),
        "io_b": io(True),
        "ir": ir(),
        "ir_b": ir(True),
    }
    pics["converter_b"] = Image.new("RGB", (90, 46), prints.DCDC)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 3072
    at, used = pack(pics, w, 5000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/voyager_inside.png")
    print("[hq] voyager_inside", w, h)
    return {"rects": rects, "patch": patch}


__all__ = ["PB", "artwork"]
