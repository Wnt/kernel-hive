"""Colours, labels and small prints for the inside of the Sun Ultra 45, all drawn; the board is in ultra45_inart.py."""

import math

import sun_mark

from machines.dc5800_labels import COLOURS as COMMON
from machines.dc5800_labels import Image, ImageDraw, bars, put

GREEN, DEEP, SILK = (30, 78, 52), (22, 58, 40), (206, 216, 206)
COLOURS = COMMON | {
    "chip": (44, 45, 48), "white": (234, 233, 226), "ivory": (226, 220, 200), "slotblue": (44, 78, 150), "slotblack": (34, 34, 37), "slotgreen": (56, 128, 92), "sinkblack": (36, 37, 40), "sinklight": (176, 180, 184),
    "cap": (206, 209, 212), "plate": (224, 226, 228), "gold": (206, 150, 62), "green": (118, 146, 112), "lace": (196, 118, 62), "pcb": GREEN, "pcbg": (58, 96, 64), "tray": (184, 188, 187), "pale": (196, 199, 199),
    "plastic": (188, 191, 190), "plasticd": (150, 153, 153), "sled": (164, 167, 169), "sledd": (134, 137, 140), "steel": (178, 181, 183), "cage": (158, 162, 163), "ink": (30, 30, 32), "blade": (38, 38, 41), "clear": (120, 124, 124),
    "serial": (58, 128, 164), "release": (34, 128, 62), "lime": (104, 196, 52), "foam": (40, 40, 42), "spring": (172, 142, 112), "ribbon": (168, 168, 166), "sleeve": (30, 30, 33), "sleeveb": (52, 50, 42), "zip": (40, 128, 70), "orange": (226, 96, 40), "leadgreen": (30, 130, 90),
    "crystal": (188, 190, 190), "solder": (205, 207, 204), "fan": (33, 33, 35), "edge": (92, 112, 70), "gilt": (206, 170, 88), "copper": (186, 104, 58), "black": (24, 24, 26), "steeld": (120, 123, 125), "boardgreen": (26, 92, 62), "glass": (90, 60, 110),
}  # fmt: skip
P, PB = "Nimbus Sans", "Nimbus Sans:bold"


def canvas(w, h, k, bg):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def diamond(im, x, y, px, ink):
    p = sun_mark.brand(px, ink, part="diamond")
    im.paste(p, (round(x - p.width / 2), round(y - p.height / 2)), p)


def fan_label(k=8):
    """Motor label of the Delta fans, as read on the photo: AFC1212DE, 12 V, 1.60 A."""
    im, d = canvas(40, 40, k, (24, 24, 26))
    d.ellipse((0.6 * k, 0.6 * k, 39.4 * k, 39.4 * k), fill=(206, 208, 206))
    ink = (40, 42, 46)
    for y, t, mm, spec in (
        (7, "DELTA", 4.0, PB),
        (13, "BRUSHLESS", 4.0, PB),
        (18.4, "AFC1212DE", 5.0, PB),
        (23.6, "DC12V   1.60A", 3.6, P),
        (30, "CE   UL   TUV", 3.6, PB),
    ):
        put(im, 20 * k, y * k, t, mm * k, ink, spec)
    return im


def supply_label(k=4, numbers=("API PN: 4FS35-471G", "Sun Fru PN: 300-2127-01", "API4FS35")):
    """The two labels on the supply's lid, side by side as on the spare part's photo; serial numbers and dates left out."""
    im, d = canvas(165, 92, k, COLOURS["steeld"])
    ink = (40, 42, 48)
    for x0, y0, x1, y1 in ((0, 20, 56, 90), (57, 0, 165, 92)):
        d.rectangle((x0 * k, y0 * k, x1 * k - 1, y1 * k - 1), fill=(238, 239, 238), outline=(200, 202, 202), width=2)

    def text(x, y, t, mm, spec=P):
        put(im, x * k, y * k, t, mm * k, ink, spec, 0, "lm")

    bars(d, 6 * k, 25 * k, 30 * k, 4 * k, "u45api")
    text(6, 32, numbers[0], 3.2)
    d.rectangle((27 * k, 38 * k, 54 * k, 51 * k), fill=(236, 212, 40))
    d.polygon([(28.5 * k, 49.6 * k), (39 * k, 49.6 * k), (33.8 * k, 39.6 * k)], fill=ink)
    d.ellipse((41.4 * k, 39 * k, 52.4 * k, 50 * k), outline=ink, width=4)
    d.line((43.4 * k, 41 * k, 50.6 * k, 48 * k), fill=ink, width=4)
    d.line((0, 56 * k, 56 * k, 56 * k), fill=ink, width=2)
    bars(d, 4 * k, 68 * k, 34 * k, 4 * k, "u45fru")
    text(4, 76, numbers[1], 3.4)
    text(4, 83, "ASSEMBLED IN CHINA", 3.2)
    d.rectangle((61 * k, 4 * k, 87 * k, 15 * k), fill=(238, 239, 238), outline=ink, width=3)
    d.rectangle((74 * k, 4 * k, 87 * k, 15 * k), fill=ink)
    put(im, 67.4 * k, 9 * k, "Ac", 9 * k, ink, PB)
    put(im, 80.6 * k, 10 * k, "Bel", 8 * k, (238, 239, 238), PB)
    text(76, 21, numbers[2], 3.6)
    for i, t in enumerate(
        (
            "AC INPUT: 100V~, 13.0A, 50-60Hz",
            "AC INPUT: 110-127V~, 12.0A, 50-60Hz",
            "AC INPUT: 200-240V~, 7A, 50-60Hz",
            "DC OUTPUT:",
        )
    ):
        text(76, 28 + 4.6 * i, t, 3.4)
    for i, (v, c) in enumerate(
        (
            ("+5.0V", "33A"),
            ("+3.3V", "30A"),
            ("+12.0Va", "17A"),
            ("+12.0Vb", "17A"),
            ("+12.0Vc", "17A"),
            ("+12.0Vd", "17A"),
            ("-12.0V", "0.5A"),
            ("+5.0Vsb", "3A"),
        )
    ):
        y = 47.4 + 4.3 * i
        text(76, y, v, 3.2)
        d.line((96 * k, y * k, 107 * k, y * k), fill=ink, width=1)
        text(118, y, c, 3.2)
    text(132, 49.6, "TOTAL 240W MAX", 3.2)
    text(132, 62, "TOTAL 768W MAX", 3.2)
    text(76, 83, "TOTAL 1000W MAX.", 3.6)
    text(76, 88, "MADE IN CHINA", 3.2)
    text(62, 58, "CE", 7, PB)
    d.ellipse((61 * k, 66 * k, 71 * k, 76 * k), outline=ink, width=2)
    put(im, 66 * k, 71 * k, "HIPOT", 2.6 * k, ink)
    return im


def screw_label(k=6):
    """The label on the lower rail, 145 x 53 mm: its words, the round field of the captive screw, and the drawing."""
    im, d = canvas(145, 53, k, (150, 153, 154))
    ink = (44, 46, 50)
    put(im, 12 * k, 17 * k, "Power supply", 7.0 * k, ink, P, 0, "lm")
    put(im, 12 * k, 26.4 * k, "retention screw", 7.0 * k, ink, P, 0, "lm")
    d.ellipse((60 * k, 2.4 * k, 78.6 * k, 21 * k), outline=(40, 42, 44), width=4)
    x0, y0, x1, y1 = 88, 8.5, 137, 44
    d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=(232, 233, 231), outline=ink, width=2)

    def line(pts, w=3, c=ink):
        d.line([(x * k, y * k) for x, y in pts], fill=c, width=w, joint="curve")

    # the lower end of the case with the supply half drawn out, and a hand on it
    line([(92, 27), (92, 14), (118, 10.6), (132, 15), (132, 31)])
    line([(92, 27), (106, 31), (132, 26)])
    line([(92, 33), (106, 37.6), (132, 32), (132, 26), (106, 31), (106, 37.6)])
    line([(92, 27), (92, 33)])
    line([(98, 30.6), (98, 34), (102, 35.2)], 4)
    d.polygon(
        [(q[0] * k, q[1] * k) for q in ((91, 42), (94, 36.6), (99, 34.6), (103.6, 36), (100, 37.4), (98, 42.6))],
        fill=(206, 208, 206),
        outline=ink,
    )
    line([(122, 40), (112, 41.6)], 5, (34, 128, 62))
    d.polygon([(q[0] * k, q[1] * k) for q in ((108, 42.2), (113, 39.6), (113.4, 43.4))], fill=(34, 128, 62))
    return im


def fan_text(k=6):
    """Label of the fan tray, 23.4 x 103 mm: a heading and four numbered drawings, simplified."""
    im, d = canvas(23.4, 103, k, (236, 237, 235))
    ink = (54, 56, 60)
    d.rounded_rectangle((0, 0, 23.4 * k - 1, 103 * k - 1), 2 * k, outline=(120, 124, 126), width=2)
    put(im, 11.7 * k, 3 * k, "Fan module replacement", 1.9 * k, ink, PB)
    for i, t in enumerate(("Removing fan module", "", "Inserting fan module", "")):
        y = 6 + 24 * i
        d.rounded_rectangle((1.2 * k, y * k, 22.2 * k, (y + 22.6) * k), 1.4 * k, outline=(150, 153, 155), width=2)
        d.ellipse((2.2 * k, (y + 1) * k, 5.4 * k, (y + 4.2) * k), fill=ink)
        put(im, 3.8 * k, (y + 2.6) * k, str(i + 1), 2.4 * k, (240, 240, 238), PB)
        put(im, 6.2 * k, (y + 2.6) * k, t, 1.5 * k, ink, P, 0, "lm")
        a = 8 if i % 2 else 5
        d.polygon(
            [
                (q[0] * k, (y + q[1]) * k)
                for q in ((a, 9), (a + 9, 6.6), (a + 12, 8), (a + 12, 19), (a + 3, 21), (a, 19.6))
            ],
            fill=(206, 209, 210),
            outline=ink,
        )
        d.line([(a * k, (y + 9) * k), ((a + 3) * k, (y + 10.4) * k), ((a + 3) * k, (y + 21) * k)], fill=ink, width=2)
        d.line([((a + 3) * k, (y + 10.4) * k), ((a + 12) * k, (y + 8) * k)], fill=ink, width=2)
        for q in range(3):
            d.ellipse(
                ((a + 5.6) * k, (y + 11 + 3.0 * q) * k, (a + 8.6) * k, (y + 13.8 + 3.0 * q) * k), outline=ink, width=2
            )
    return im


def pull(k=7):
    im, d = canvas(86.5, 9.4, k, COLOURS["plastic"])
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 4.6 * k, fill=(84, 160, 62))
    put(im, im.width / 2, im.height / 2, "PULL TO REMOVE FAN TRAY", 4.0 * k, (238, 244, 236), PB)
    return im.rotate(90, expand=True)


def hdd(n, k=7):
    im, d = canvas(15, 28, k, COLOURS["plastic"])
    d.rounded_rectangle((0.5 * k, 0.5 * k, 14.5 * k, 27.5 * k), 2 * k, outline=(84, 88, 90), width=4)
    put(im, 7.5 * k, 9.4 * k, "HDD", 5.4 * k, (84, 88, 90), PB)
    put(im, 7.5 * k, 19 * k, str(n), 8.0 * k, (84, 88, 90), PB)
    return im


def latch_text(k=6):
    """Print on the tray beside the latch: a hand and four short lines."""
    im, d = canvas(24, 34, k, (158, 161, 160))
    ink = (74, 77, 80)
    d.ellipse((7 * k, 0.6 * k, 17 * k, 10.6 * k), outline=ink, width=3)
    for i in range(4):
        d.line(((9.6 + i * 1.5) * k, (3.4 + abs(i - 1.5) * 0.5) * k, (9.8 + i * 1.4) * k, 7.4 * k), fill=ink, width=5)
    d.ellipse((9.4 * k, 5.8 * k, 14.6 * k, 9.4 * k), fill=ink)
    for i, t in enumerate(("DISCONNECT", "ALL CABLES", "BEFORE", "RELEASING", "LATCH")):
        put(im, 12 * k, (13.6 + 4.2 * i) * k, t, 3.3 * k, ink, PB)
    return im


def mark(px, w, bg, ink, k=7):
    im, d = canvas(w, w, k, bg)
    diamond(im, w * k / 2, w * k / 2, px * k, ink)
    return im


def disk_front(k=3):
    """Plate on a disk's short side, bare as on Sun's own photo."""
    im, d = canvas(62, 25, k, (212, 214, 216))
    d.rectangle((0, 0, 62 * k - 1, 25 * k - 1), outline=(168, 170, 172), width=3)
    d.rectangle((2.4 * k, 1.8 * k, 59.6 * k, 23.2 * k), fill=(222, 224, 225))
    return im


def disk_top(k=4):
    im, d = canvas(100, 145, k, (34, 35, 38))
    d.ellipse((6 * k, 6 * k, 94 * k, 94 * k), outline=(80, 82, 86), width=8)
    d.rounded_rectangle((16 * k, 62 * k, 84 * k, 128 * k), 2 * k, fill=(236, 237, 236))
    ink = (52, 54, 60)
    for y, t, mm in (
        (70, "HARD DISK DRIVE", 5.4),
        (80, "3.5 in   250 GB   SATA", 4.0),
        (88, "+5V   +12V", 4.0),
        (112, "DO NOT COVER THE BREATHER HOLE", 2.9),
        (120, "HANDLE WITH CARE", 2.9),
    ):
        put(im, 50 * k, y * k, t, mm * k, ink, PB if mm > 5 else P)
    bars(d, 24 * k, 94 * k, 52 * k, 10 * k, "u45disk")
    return im


def lands(k=4):
    """Pin side of the processor module: a plain field of pads, an estimate."""
    im, d = canvas(48, 48, k, (74, 88, 62))
    for i in range(35):
        for j in range(35):
            if max(abs(i - 17), abs(j - 17)) > 5:
                x, y = (24 + (i - 17) * 1.27) * k, (24 + (j - 17) * 1.27) * k
                d.ellipse((x - 2.4, y - 2.4, x + 2.4, y + 2.4), fill=(206, 200, 172))
    return im


def lid(k=5):
    """Bare gold-coloured lid with short cuts along its edges."""
    im, d = canvas(49, 49, k, (214, 198, 158))
    d.rectangle((k, k, 48 * k, 48 * k), outline=(188, 170, 128), width=3)
    for q in (12, 37):
        for a in (2.4, 46.6):
            d.line(((q - 1.6) * k, a * k, (q + 1.6) * k, a * k), fill=(92, 84, 66), width=4)
            d.line((a * k, (q - 1.6) * k, a * k, (q + 1.6) * k), fill=(92, 84, 66), width=4)
    return im


def socket(k=4.4):
    """Contact field of a processor socket: a grid round a bare middle."""
    im, d = canvas(52, 52, k, (52, 66, 60))
    for i in range(37):
        for j in range(37):
            if max(abs(i - 18), abs(j - 18)) > 4:
                x, y = (26 + (i - 18) * 1.27) * k, (26 + (j - 18) * 1.27) * k
                d.ellipse((x - 2.3, y - 2.3, x + 2.3, y + 2.3), fill=(150, 160, 148))
    d.rectangle((20.6 * k, 20.6 * k, 31.4 * k, 31.4 * k), fill=(30, 34, 34))
    return im


def honeycomb(k=3):
    """Six-sided holes of the sheet over the fans, a third of its length; the fan shows dark behind."""
    im, d = canvas(133, 117, k, (118, 122, 124))
    r, dx, dy = 3.5, 6.9, 6.0
    for j in range(19):
        for i in range(20):
            x, y = 1.6 + (i + (j % 2) / 2) * dx, 4.5 + j * dy
            if 3.4 < x < 129.6:
                pts = [
                    ((x + r * math.sin(math.tau * q / 6)) * k, (y + r * math.cos(math.tau * q / 6)) * k)
                    for q in range(6)
                ]
                d.polygon(pts, fill=(27, 28, 31) if math.hypot(x - 66.5, y - 58.5) < 57 else (62, 65, 67))
    return im


def hub(k=5):
    im, d = canvas(38, 38, k, (232, 234, 234))
    d.ellipse((3 * k, 3 * k, 35 * k, 35 * k), fill=(38, 84, 160))
    for s in (-1, 1):
        d.polygon(
            [((19 + s * a) * k, b * k) for a, b in ((0.7, 11), (8, 9.6), (8, 25.4), (0.7, 27))], fill=(232, 234, 234)
        )
    put(im, 19 * k, 31 * k, "DC 12V", 3 * k, (232, 234, 234), PB)
    return im
