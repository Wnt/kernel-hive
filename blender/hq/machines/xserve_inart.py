"""Printed matter for the inside of the Xserve: boards, chip tops, labels. One opaque atlas, `xs_inside.png`, serves every inner part.
Everything is drawn from xserve_layout.py. Serial numbers, bar codes with content and addresses are left out."""

import math
import random

from machines import xserve_fibre_art as xserve_fibre
from machines import xserve_layout as lay
from machines.dc5800_labels import Image, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import COLOURS, PB, P, canvas, chip
from machines.ibm5160_open_art import mix, pack

NAVY, NAVY_B, LIGHT = (9, 30, 82), (11, 31, 76), (22, 58, 134)
INK = (222, 226, 232)
C = COLOURS | {
    "navy": (11, 31, 78), "copper": (196, 112, 70), "copperd": (150, 80, 48), "solderc": (224, 170, 140), "bronze": (128, 116, 88), "bronzel": (206, 198, 176), "plate": (196, 184, 156), "duct": (60, 73, 80), "ductd": (44, 54, 60),
    "cover": (196, 205, 206), "tant": (226, 172, 58), "purple": (84, 58, 150), "silver": (178, 179, 177), "case": (204, 200, 190), "cased": (168, 165, 156), "film": (24, 25, 27), "orange": (206, 112, 30), "brass": (190, 156, 84),
    "white": (232, 232, 228), "sock": (30, 31, 33), "nylon": (222, 220, 206), "zinc": (166, 168, 166), "frame": (188, 184, 172), "fanb": (26, 27, 29), "fcgreen": (12, 92, 68), "gilt": (206, 168, 92), "rampcb": (30, 92, 60),
}  # fmt: skip


def grid(s, area, rng, step=2.6):
    """Fields of small copper dots, as Apple's boards have them where nothing else is."""
    x0, y0, x1, y1 = area
    for i in range(int((x1 - x0) / step)):
        for j in range(int((y1 - y0) / step)):
            s.rect(x0 + i * step, y0 + j * step, 1.2, 1.2, mix(NAVY, LIGHT, 0.55))


def main():
    s = Sheet(lay.MAIN, 4.5, NAVY)
    rng = random.Random("xserve main")
    x0, y0, x1, y1 = lay.MAIN
    ways = (
        ((-20, 480), (30, 505), 40),
        ((60, 480), (105, 440), 60),
        ((40, 545), (60, 590), 26),
        ((0, 595), (10, 545), 40),
        ((120, 590), (100, 512), 34),
        ((-20, 640), (-30, 700), 24),
        ((70, 660), (24, 640), 26),
        ((100, 560), (150, 640), 18),
    )
    s.tracks((x0 + 4, y0 + 4, x1 - 4, y1 - 4), 620, LIGHT, rng, ways)
    s.vias((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 1300, rng, (70, 104, 170))
    # brighter copper round the regulators and the processors
    for a in ((-74, 324, 104, 402), (106, 324, 212, 364), (112, 516, 186, 546)):
        s.rect((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, a[2] - a[0], a[3] - a[1], mix(NAVY, LIGHT, 0.42))
    for x, d in lay.CPUS:
        s.rect(x, d, 76, 86, mix(NAVY, LIGHT, 0.36))
        s.rect(x, d, 50, 62, None, INK, 2)
        for i in (-1, 1):
            for j in (-1, 1):
                s.ring(x + i * lay.HOLES[0], d + j * lay.HOLES[1], 5.0, (188, 190, 186))
                s.ring(x + i * lay.HOLES[0], d + j * lay.HOLES[1], 2.6, (22, 24, 30))
    for a in ((30, 645, 56, 665), (178, 690, 192, 720), (90, 640, 108, 700)):
        grid(s, a, rng)
    s.parts(lay.small(lay.DENSE, tuple(lay.large()), "main"), rng, 0.1, NAVY)
    for x, y, a, b, *_ in (*lay.CHIPS, *lay.COILS, *lay.CHOKES, *lay.SQUARE, *lay.TANTALS, *lay.WHITE, *lay.HEADERS):
        s.rect(x, y, a + 1.8, b + 1.8, None, mix(NAVY, INK, 0.7), 1)
    for i, x in enumerate(lay.DIMMS):
        s.rect(x, 437, 10.4, 139, mix(NAVY, LIGHT, 0.12))
        s.text(x, 511.5, f"DIMM {(1, 5, 2, 6, 3, 7, 4, 8)[i]}", 1.7, INK, P, 90)
    for x, y in lay.SCREWS:
        s.ring(x, y, 5.6, (176, 178, 172))
    for x, y, t, mm, turn in ((98, 494, "CPUA", 4.2, 0), (-68, 480, "CPUB", 4.2, 90), (180, 646, "SLOT 2", 2.6, 90), (1, 551, "NCH XDP", 1.6, 90), (36, 556, "NCH Sensor", 1.6, 90), (88, 624, "LINDA", 1.4, 90), (96, 502, "APPLE", 1.5, 90),
                              (89, 520, "P1V25 Margin", 1.5, 90), (200, 580, "DIMM FAN", 1.6, 90), (169, 657, "Serial Sel", 1.6, 90), (-68, 680, "SMC FORCE UPDATE", 1.4, 90), (127, 579, "PWR  SMC RESET", 1.3, 90)):  # fmt: skip
        s.text(x, y, t, mm, INK, P, turn)
    s.rect(91.5, 512, 4.6, 36, (236, 236, 232))  # paper label; its print is a code and stays off
    s.rect(43, 606, 10.0, 40, (236, 236, 232))
    for q, t in ((40.5, "Ethernet 2 ID"), (45.5, "Ethernet 1 ID")):
        s.text(q, 606, t, 1.8, (50, 50, 54), P, 90)
    return s.im


def lines(s, ink=None):
    """Edge of a board, a little lighter where the copper stops."""
    s.d.rectangle((1, 1, s.im.width - 2, s.im.height - 2), outline=ink or mix(NAVY, LIGHT, 0.5), width=2)
    return s.im


def under(box, seed, k=1.8, pins=()):
    """Solder side (ESTIMATE): seen from below, so x runs the other way round."""
    s = Sheet(box, k, NAVY_B)
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    s.tracks((x0 + 3, y0 + 3, x1 - 3, y1 - 3), int((x1 - x0) * (y1 - y0) / 260), LIGHT, rng)
    s.vias((x0 + 2, y0 + 2, x1 - 2, y1 - 2), int((x1 - x0) * (y1 - y0) / 110), rng, (96, 122, 178))
    for x, y, r in pins:
        s.ring(x0 + x1 - x, y, r, (196, 200, 200))
    s.parts(lay.small(((x0 + 6, y0 + 6, x1 - 6, y1 - 6, 0.5),), (), seed), rng, 0, NAVY_B)
    return lines(s)


def through():
    out = [(x + q, d, 0.45) for x in lay.DIMMS for q in (-1.4, 1.4) for d in range(374, 501, 2)]
    out += [(x + q, a + 2 * i, 0.45) for x, _, d1, a in lay.RISERS for q in (-2, 2) for i in range(int((d1 - a) / 2))]
    out += [(x + i * lay.HOLES[0], d + j * lay.HOLES[1], 3.4) for x, d in lay.CPUS for i in (-1, 1) for j in (-1, 1)]
    for x, d in lay.CPUS:
        out += [
            (x + (i - 13) * 1.25, d + (j - 13) * 1.25, 0.32)
            for i in range(27)
            for j in range(27)
            if max(abs(i - 13), abs(j - 13)) > 5
        ]
    return out + [(x, d, 3.8) for x, d in lay.SCREWS]


def back():
    s = Sheet(lay.BACK_BOX, 4.4, NAVY)
    rng = random.Random("xserve back")
    s.tracks((-208, 232, -114, 362), 110, LIGHT, rng, (((-160, 300), (-130, 280), 26), ((-190, 300), (-165, 325), 18)))
    s.tracks((-108, 232, 208, 246), 70, LIGHT, rng)
    s.vias((-208, 232, -114, 362), 260, rng, (70, 104, 170))
    for a in ((-190, 270, -160, 284), (-150, 338, -114, 360), (-208, 230, -188, 250)):
        grid(s, a, rng, 2.4)
    a = lay.BACK_SINK
    big = [
        ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, 36, 36),
        lay.BACK_FLASH[:4],
        (*lay.BACK_KNOB, 14, 14),
        (-196, 326.5, 26, 22),
        *((x, d, 10, 14) for x, d in lay.BACK_SLOTS),
        (-202, 260, 8, 28),
    ]
    s.parts(lay.small(lay.BACK_DENSE, tuple(big), "back"), rng, 0.1, NAVY)
    for x, d in lay.BACK_SLOTS:
        s.rect(x, d, 7, 12.4, (206, 184, 142))
        s.rect(x, d, 3.4, 8.8, (26, 27, 30))
    for i in range(10):
        for j in range(2):
            s.ring(-204 + 2.4 * j, 249 + 2.6 * i, 0.9, (206, 170, 96))
    s.rect(10, 239.5, 34, 5, (236, 236, 232))
    return lines(s)


def power():
    """Upper side of the power board: black foam sheet with cut-outs."""
    s = Sheet(lay.POWER_BOX, 3.6, (36, 37, 40))
    rng = random.Random("foam")
    for _ in range(5000):
        x, y = rng.uniform(-211, -86), rng.uniform(275, 404)
        s.rect(x, y, 0.35, 0.35, rng.choice(((44, 45, 48), (30, 31, 33), (50, 51, 55))))
    s.rect(-148.5, 393.0, 125, 1.0, (18, 18, 20))
    s.rect(-148.5, 388.6, 125, 0.7, (52, 53, 57))
    for x, d, a, b in ((*lay.POWER_KNOB, 17, 17), (-195, 362, 26, 11), (-108, 285, 40, 14)):
        s.rect(x, d, a, b, NAVY)
    for x, d in ((-170, 362), (-117, 362), (-94, 292)):
        s.rect(x, d, 7, 13, (200, 200, 196))
        s.rect(x, d, 3.4, 9, (16, 16, 18))
    s.d.rectangle((0, 0, s.im.width - 1, s.im.height - 1), outline=NAVY, width=4)
    return s.im


def panel():
    s = Sheet(lay.PANEL_BOX, 6.4, NAVY)
    rng = random.Random("panel")
    s.tracks((-205, 26, -72, 67), 120, LIGHT, rng, (((-180, 40), (-120, 55), 20),))
    s.vias((-205, 24, -72, 68), 160, rng, (70, 104, 170))
    grid(s, (-150, 60, -122, 69), rng, 2.0)
    s.parts(
        lay.small(
            lay.PANEL_DENSE, ((-163, 45, 13, 13), (-99, 66, 42, 11), (-128, 47, 7, 14), (-188, 40, 8, 70)), "panel"
        ),
        rng,
        0.12,
        NAVY,
    )
    s.rect(-176.5, 46, 4.4, 34, (236, 236, 232))
    return lines(s)


def riser(side):
    """Riser: d along the picture, z upwards."""
    s = Sheet((572.6, lay.RISER_Z[0], 737.0, lay.RISER_Z[1]), 4.2, NAVY)
    rng = random.Random(f"riser{side}")
    s.tracks((576, 14, 733, 39), 60, LIGHT, rng, (((610, 24), (640, 34), 10), ((690, 24), (660, 34), 10)))
    for i in range(44):
        for z in (28, 32):
            s.ring(612 + 2 * i, z, 0.5, (200, 176, 110))
    for i in range(70):
        s.rect(592 + 2 * i, 14.2, 1.3, 4, (212, 176, 90))
    s.parts(lay.small(((578, 19, 605, 38, 3), (703, 19, 733, 38, 3)), (), side), rng, 0, NAVY)
    return lines(s)


def video():
    s = Sheet(lay.VIDEO, 6.0, NAVY)
    rng = random.Random("video")
    s.tracks((73, 640, 158, 735), 90, LIGHT, rng)
    holes = tuple((x, d, 9, 9) for x, d in lay.VIDEO_SCREWS)
    areas = ((95, 653, 135, 675, 11), (95, 678, 138, 722, 12), (71, 682, 92, 718, 10), (138, 655, 158, 730, 2.4))
    s.parts(lay.small(areas, holes, "video"), rng, 0.05, NAVY)
    s.rect(100, 640, 40, 4.6, None, INK)
    s.rect(100, 640, 38, 3.8, (236, 236, 232))
    for x, d in lay.VIDEO_SCREWS:
        s.ring(x, d, 4.4, (196, 196, 190))
    s.text(142, 664, "94V0", 2.2, INK, P, 90)
    return lines(s)


def lga():
    """Contacts of the processor's socket round its opening."""
    im, d = canvas(39, 39, 9, (150, 120, 62))
    for i in range(33):
        for j in range(33):
            if max(abs(i - 16), abs(j - 16)) > 6:
                x, y = (3.5 + i) * 9, (3.5 + j) * 9
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(232, 204, 128))
    d.rectangle((13 * 9, 13 * 9, 26 * 9, 26 * 9), fill=(16, 34, 84))
    rng = random.Random("lga")
    for _ in range(26):
        x, y = rng.uniform(14, 24) * 9, rng.uniform(14, 24) * 9
        d.rectangle((x, y, x + 12, y + 7), fill=(176, 156, 124))
    return im


def heat_spreader():
    im, d = canvas(31, 31, 9, (190, 191, 190))
    ink = (116, 117, 120)
    for y, t, mm, spec in ((9, "INTEL", 3.6, PB), (13.6, "XEON", 3.4, P), (20.5, "2.8 GHz", 2.2, P)):
        put(im, 15.5 * 9, y * 9, t, mm * 9, ink, spec)
    d.rectangle((4, 4, im.width - 5, im.height - 5), outline=(170, 171, 171), width=2)
    return im


def lands():
    im, d = canvas(37.5, 37.5, 9, (48, 92, 62))
    for i in range(30):
        for j in range(30):
            if max(abs(i - 14.5), abs(j - 14.5)) > 6:
                x, y = (2.0 + 1.155 * i) * 9, (2.0 + 1.155 * j) * 9
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(214, 186, 112))
    rng = random.Random("lands")
    for _ in range(30):
        x, y = rng.uniform(13, 23) * 9, rng.uniform(13, 23) * 9
        d.rectangle((x, y, x + 13, y + 7), fill=(172, 152, 122))
    return im


def yellow():
    """Label of the SuperDrive: the safety texts are lines, for the photo is too coarse to read them."""
    k = 9
    im, d = canvas(84, 90, k, (240, 222, 38))
    ink = (44, 40, 20)
    d.rectangle((0, 0, 3.4 * k, 90 * k), fill=ink)
    put(im, 1.7 * k, 40 * k, "Manufactured to Apple Specifications", 2.2 * k, (240, 222, 38), P, 90)
    d.line((30 * k, 4 * k, 30 * k, 86 * k), fill=ink, width=3)
    put(im, 9 * k, 60 * k, "DVD±RW", 3.6 * k, ink, PB, 90)
    put(im, 15 * k, 60 * k, "DVD/CD REWRITABLE DRIVE", 2.0 * k, ink, P, 90)
    put(im, 24 * k, 18 * k, "CE", 6 * k, ink, PB, 90)
    d.ellipse((20 * k, 34 * k, 27 * k, 41 * k), outline=ink, width=4)
    d.polygon([(27 * k, 48 * k), (27 * k, 56 * k), (20 * k, 52 * k)], outline=ink)
    rng = random.Random("yellow")
    for x in range(33, 82, 2):
        if x in (47, 63):
            d.line((x * k, 4 * k, x * k, 86 * k), fill=ink, width=3)
            continue
        y = 6.0
        while y < 82:
            n = rng.uniform(2, 7)
            d.line((x * k, y * k, x * k, min(84, y + n) * k), fill=mix((240, 222, 38), ink, 0.6), width=4)
            y += n + 1.4
    return im


def holes(s, pts, r=3.4, below=(120, 117, 110)):
    for x, y in pts:
        s.ring(x, y, r + 0.5, (150, 147, 139))
        s.ring(x, y, r, below)
        s.ring(x + 0.5, y - 0.6, r - 0.7, (62, 61, 58))


def cage():
    """Plate over the drives: two flat levels, the round holes of the photo, three latch windows."""
    base = (196, 192, 182)
    s = Sheet((-219.0, 9.0, 219.0, 232.8), 3.7, base)
    d = s.d
    low = (184, 180, 170)
    # the low field under the panel board, its rim, and the middle island with its waist
    s.rect(-139, 97, 156, 176, low, (150, 147, 139), 3)
    d.polygon(
        [
            s.p(*q)
            for q in (
                (-62, 170),
                (-62, 60),
                (-30, 24),
                (30, 24),
                (62, 60),
                (62, 132),
                (92, 158),
                (150, 158),
                (150, 9),
                (-62, 9),
            )
        ],
        fill=low,
    )
    d.polygon(
        [s.p(*q) for q in ((-56, 175), (-56, 66), (-20, 26), (14, 26), (56, 62), (56, 160), (56, 175))],
        fill=base,
        outline=(228, 225, 216),
    )
    holes(s, [(-168 + 15.4 * i, 78 + 12.5 * j) for i in range(7) for j in range(8)], 2.5)
    holes(s, [(-45 + 15 * i, 62 + 15.2 * j) for i in range(7) for j in range(7) if not (j == 0 and i in (0, 6))])
    holes(s, [(x, 183 + 15.2 * j) for x in (-135, -119, *(-73 + 15.2 * i for i in range(19))) for j in range(3)])
    for x in (-186, 0, 156):
        s.rect(x, 205, 26, 12, (214, 211, 203), (140, 137, 130), 3)
        s.rect(x + 3, 203, 15, 5, (70, 69, 66))
    for x, y in (
        (-206, 180),
        (-206, 20),
        (80, 20),
        (80, 180),
        (210, 180),
        (-64, 180),
        (-52, 18),
        (52, 18),
        (-90, 222),
        (120, 222),
        (30, 222),
    ):
        s.ring(x, y, 1.7, (120, 118, 112), (226, 223, 214), 2)
    s.rect(196, 190, 11, 36, (232, 232, 228))
    s.text(196, 190, "PART NUMBER", 2.4, (60, 60, 62), P, 90)
    return s.im


def roof():
    """Tin roof of the power supplies' cage with its pressed slots."""
    s = Sheet((-218.0, 417.0, -76.0, 761.0), 2.6, C["case"])
    s.rect(-147, 451, 142, 66, (190, 187, 178), (150, 147, 139), 2)
    s.rect(-112, 450, 66, 44, (166, 168, 166), (120, 119, 114), 2)
    s.rect(-112, 450, 44, 26, (150, 152, 152))
    for x, d in ((-184, 690), (-112, 690)):
        for q in (-3, 3):
            s.rect(x + q, d, 1.6, 14, (90, 88, 84))
    for d in (555, 616, 680, 742):
        s.rect(-147, d, 1.8, 11, (120, 118, 112), (226, 223, 214), 1)
    return s.im


def disk_board():
    """Controller on the underside of a hard disk (ESTIMATE)."""
    s = Sheet((0, 0, 101.6, 147), 3.0, (150, 152, 150))
    s.rect(50.8, 40, 96, 70, (22, 78, 58))
    rng = random.Random("disk")
    s.parts(lay.small(((6, 8, 96, 72, 2.4),), ((40, 40, 20, 20), (70, 30, 16, 12)), "disk"), rng, 0, (22, 78, 58))
    s.rect(40, 40, 18, 18, (34, 35, 38))
    s.rect(70, 30, 15, 10, (34, 35, 38))
    s.ring(50.8, 100, 15, (170, 172, 170), (110, 112, 110), 2)
    s.ring(50.8, 100, 4, (90, 92, 92))
    for x in (5, 96.6):
        for y in (12, 76, 138):
            s.ring(x, y, 2.2, (70, 72, 72))
    return s.im


def psu_label():
    k = 6
    im, d = canvas(60, 110, k, (232, 232, 228))
    ink = (40, 40, 44)
    for y, t, mm, spec in (
        (10, "POWER SUPPLY", 4.4, PB),
        (17, "750 W", 4.4, PB),
        (27, "100-240 V~  50-60 Hz", 3.0, P),
        (94, "Caution: no parts inside", 2.6, P),
        (99, "can be repaired by the user.", 2.6, P),
    ):
        put(im, 30 * k, y * k, t, mm * k, ink, spec)
    for y in range(36, 86, 6):
        d.line((6 * k, y * k, 54 * k, y * k), fill=(150, 150, 152), width=2)
    return im


def stripes(w, h, bg, ink, step, k=6):
    im, d = canvas(w, h, k, bg)
    x = step / 2
    while x < w:
        d.line((x * k, 0, x * k, h * k), fill=ink, width=2)
        x += step
    return im


def flex():
    im, d = canvas(14, 60, 7, (204, 112, 34))
    for i in range(16):
        d.line(((1.2 + 0.78 * i) * 7, 0, (1.2 + 0.78 * i) * 7, 420), fill=(168, 84, 24), width=2)
    return im


def flip(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def artwork(a):
    pics = {
        "main": main(), "main_b": under(lay.MAIN, "main_b", 1.9, through()), "back": back(), "back_b": under(lay.BACK_BOX, "back_b"), "power": power(), "power_b": under(lay.POWER_BOX, "power_b"),
        "panel": panel(), "panel_b": under(lay.PANEL_BOX, "panel_b", 2.4), "riser1": riser(1), "riser0": flip(riser(0)), "video": video(), "video_b": under(lay.VIDEO, "video_b", 2.4), "lga": lga(), "ihs": heat_spreader(), "lands": lands(),
        "yellow": yellow(), "cage": cage(), "roof": roof(), "disk_b": disk_board(), "psulabel": psu_label(), "ribbon": stripes(30, 40, (34, 35, 37), (62, 63, 66), 1.27), "flex": flex(),
        "smc": chip(13, 13, ((0.5, 0.4, "SMC", 2.4, PB),)), "enet": chip(12, 12, ((0.5, 0.45, "ETHERNET", 1.5, P),)), "ics": chip(10.5, 15, ((0.5, 0.5, "ICS", 2.6, PB),)), "flash": chip(21.7, 11.2, ((0.5, 0.5, "FLASH", 2.0, P),)),
        "flash2": chip(9.7, 20.8, ((0.5, 0.5, "FLASH", 1.8, P),)), "r36": chip(11, 10.8, ((0.5, 0.5, "R36", 3.0, P),), bg=(98, 96, 90)),
    }  # fmt: skip
    pics |= xserve_fibre.pictures()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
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
    im.resize((2560, round(h * 2560 / w)), Image.LANCZOS).save(f"{a}/xs_inside.png")
    print("[hq] xs_inside", w, h)
    return {"rects": rects, "patch": patch}
