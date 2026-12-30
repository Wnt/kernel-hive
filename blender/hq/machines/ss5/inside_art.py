"""Drawn boards, chip prints and labels inside the SPARCstation 5 (art stage, no Blender).

Everything is drawn from the tables of layout.py; photos were only looked at.  Two pictures:
`ss5_boards.png` (main board, two SBus cards, memory module, drive backplane, inside of the lid)
and `ss5_inside.png` (chip tops, labels and flat colours for bits.Kit).  Serial numbers are left out.
"""

import random

import art
from machines.ss5 import layout as lay
import sun_mark
from inside_art import (
    CHIP,
    EXTRA,
    PAD,
    SILK,
    Board,
    K,
    approvals,
    bars,
    contacts,
    grey_text,
    lines,
    mix,
    pack,
    sheet,
    tight,
    top,
    zinc,
)

BW, BH = 4096, 2048


def mainboard():
    w, h = lay.BX1 - lay.BX0, lay.BY1 - lay.BY0
    b = Board(w, h, (32, 42, 28), lambda x, y: ((lay.BX1 - x) * K, (y - lay.BY0) * K), 5, (122, 122, 70))
    b.fabric(210, dots=0.42)
    d, tr = b.d, (82, 88, 48)
    # copper pour of the sound section
    poly = [b.px(*lay.P(*p)) for p in lay.AUDIO]
    d.polygon(poly, fill=(80, 84, 40))
    r = random.Random(3)
    for _ in range(340):
        x, y = r.uniform(-186, -112), r.uniform(100, 198)
        b.dot(x, y, 0.3, (150, 146, 96))
    # fans of tracks from the three big chips to the SBus sockets
    for cx, x0, n in ((-101.4, -141.7, 34), (-26.8, -54.35, 34), (31.5, 32.75, 34)):
        for i in range(n):
            t = i / (n - 1) - 0.5
            a, c = b.px(cx - t * 25, 92.5), b.px(x0 - t * 58, 66)
            m1, m2 = (a[0], a[1] - 18 - abs(t) * 50), (c[0], c[1] + 14 + abs(t) * 30)
            d.line([a, m1, m2, c], fill=tr, width=2)
    for y0, n in ((70.5, 12), (45.6, 14)):  # address lines running the length of the board
        for i in range(n):
            yy = b.px(0, y0 + i * 0.62)[1]
            d.line((b.px(76, 0)[0], yy, b.px(-172 + i, 0)[0], yy), fill=mix(b.mask, tr, 0.75), width=2)
    for x in range(8):  # memory bus between the sockets
        for i in range(60):
            if i % 7:
                a = b.px(-40 - i * 2.2, lay.DIMM_Y[0])
                c = b.px(-40 - i * 2.2, lay.DIMM_Y[7])
                d.line((*a, *c), fill=mix(b.mask, tr, 0.5), width=1)
        break
    for q in lay.HOLES:
        b.dot(*q, 1.6, (12, 12, 12))
    for x0, x1 in lay.FINGERS:
        n = round((x1 - x0) / 1.27)
        for i in range(n):
            b.rect(x0 + (i + 0.5) * 1.27, lay.BY0 + 3.2, 0.8, 5.4, fill=(206, 172, 100))
    for ref, q in lay.CHIPS.items():
        b.chip(ref, q)
    for i, (x, y, tw, th) in enumerate(lay.TANT):
        b.two(x, y, tw, th, tw > th)
        b.word(x, y + th / 2 + 1.9, f"C{(301 + i * 37) % 1500:04d}", 1.2)
    for x, y in lay.CANS:
        b.rect(x, y, 5.0, 2.2, fill=PAD)
        b.dot(x, y, 2.5, mix(b.mask, SILK, 0.6))
    for px, py, along in lay.SMD:
        b.two(*lay.P(px, py), 3 if along else 1.7, 1.7 if along else 3, along)
    for x, y, along in lay.CRYSTALS:
        b.rect(x, y, 13.4 if along else 5, 5 if along else 13.4, outline=SILK, width=2)
    for (x, y, tw, th), side in lay.POWER:
        b.rect(x, y, tw + 2.4, th + 2.4, outline=SILK, width=2)
        b.rect(x, y, tw * 0.95, th * 0.95, fill=PAD)
    for x, y in ((lay.CPU[0], lay.CPU[1]),):
        for i in range(19):
            for j in range(19):
                b.dot(x + (i - 9) * 2.54, y + (j - 9) * 2.54, 0.7, PAD)
    for x, y, tw, th in (lay.POWER_PLUG, lay.FRONT_PLUG, lay.BOOT, lay.NVRAM):
        b.rect(x, y, tw + 1.6, th + 1.6, outline=SILK, width=2)
    for i, s in enumerate(("SBUS 1", "SBUS 2", "SBUS 3")):
        b.word(lay.SLOT_X[i], lay.SLOT_Y + 9.6, s)
        b.word(lay.SLOT_X[i] + 29, lay.SLOT_Y + 9.6, f"J0{802 - i}")
        for j in range(96):
            b.dot(lay.SLOT_X[i] + (j % 48 - 23.5) * 1.27, lay.SLOT_Y + (6.0 if j < 48 else -6.4), 0.42, PAD)
    for i in range(14):  # unused test connector beside the CPU
        b.dot(74.6 - i % 2 * 2.54, 37 + i // 2 * 2.54, 0.75, PAD, (20, 20, 18))
    b.rect(73.4, 44.6, 8, 21, outline=SILK, width=2)
    b.word(-70, 134.6, "NOTE: FOR RS423 LEVELS INSTALL J1602 AND J1603", 1.35)
    b.word(-80, 138.6, "UNDER BETWEEN PINS 1 & 2 OF BOTH", 1.35)
    b.word(22, 48.6, "SPEED SELECT", 1.4)
    b.word(-23, 175, "OUT=NORMAL  IN=EXTENDED", 1.3)
    b.word(60, 183, "SUN MICROSYSTEMS", 1.9, 0)
    for s, y in (("H", 20), ("G", 46), ("F", 66), ("D", 118), ("C", 142), ("B", 168)):
        b.word(86.6, y, s, 1.7)
        b.word(-186, y, s, 1.7)
    # paper labels down the left edge; bars only, no serial number
    for i, (x, y, tw, th) in enumerate(((84.0, 58, 6.4, 33), (85.4, 99.5, 4.6, 15), (85.2, 132, 6.4, 46))):
        b.rect(x, y, tw, th, fill=(214, 212, 200))
        if i != 1:
            t = bars(th * K * 0.9, tw * K * 0.55, i).rotate(90, expand=True)
            a, c = b.px(x + tw * 0.12, y)
            b.im.paste(t, (round(a - t.width / 2), round(c - t.height / 2)), t)
    b.word(85.4, 99.5, "REV.50", 1.9, -90, (50, 50, 52))
    b.rect(80.0, 121, 3.2, 24, fill=(150, 196, 200))
    b.word(80.0, 121, "ASSEMBLED IN UK", 1.3, -90, (40, 110, 130))
    return b.im


def card_pads(b, y0):
    for i in range(96):
        b.dot(11.5 + (i // 2) * 1.27 + (i % 2) * 0.6, y0 + (i % 4) * 2.3, 0.72, (176, 178, 170), (60, 62, 58))


def turbogx():
    t, b = lay.GX, Board(lay.CW, lay.CD, (24, 74, 58), lambda u, v: (u * K, v * K), 11, (92, 146, 108))
    b.fabric(60, dots=0.12)
    line = mix(b.mask, SILK, 0.7)
    for v in (24.2, 48.5, 74, 101, 118):
        b.d.line((0, v * K, lay.CW * K, v * K), fill=line, width=2)
    for u in (8, 57.6):
        b.d.line((u * K, 0, u * K, lay.CD * K), fill=line, width=2)
    for i, s in enumerate("ABCDEF"):
        b.word(81.4, 12 + i * 24.2, s, 2.4)
    for n, q in t["chips"].items():
        b.chip(n, q, False)
    for x, y, w, h in t["tant"]:
        b.two(x, y, w, h, w > h)
    for x, y, along in t["smd"]:
        b.two(x, y, 3.4 if along else 2.0, 2.0 if along else 3.4, along)
    for x, y in t["coils"]:
        b.rect(x, y, 4, 4.4, fill=PAD)
    x, y, w, h = t["sink"]
    b.rect(x, y, w + 1.4, h + 1.4, outline=SILK, width=2)
    for i in range(16):
        for j in range(16):
            b.dot(x + (i - 7.5) * 2.6, y + (j - 7.5) * 2.5, 0.7, PAD)
    b.d.rounded_rectangle((7 * K, 118 * K, 27 * K, 130.6 * K), 14, outline=SILK, width=2)
    b.word(16.4, 124.4, "OSC", 3.0, 180)
    b.d.rectangle((71.4 * K, 43 * K, 76.6 * K, 69.6 * K), outline=SILK, width=3)
    b.word(74, 56.4, "SPARE-1", 2.5, -90)
    for i in range(20):
        b.dot(69.2 if i < 10 else 78.6, 45 + i % 10 * 2.54, 0.8, PAD, (18, 40, 32))
    for u, v in t["jumpers"]:
        b.rect(u, v, 2.6, 5, outline=SILK, width=2)
        b.rect(u, v - 1.2, 1.5, 1.5, fill=PAD)
        b.rect(u, v + 1.2, 1.5, 1.5, fill=PAD)
    b.rect(4.2, 35.6, 5, 16, fill=(222, 218, 204))
    card_pads(b, 137.4)
    b.dot(4.4, 5, 2.4, PAD, (30, 32, 30))
    return b.im


def scsi():
    t, b = lay.DMA, Board(lay.CW, lay.CD, (20, 34, 27), lambda u, v: (u * K, v * K), 23, (70, 122, 70))
    b.fabric(95, dots=0.2)
    for v0, v1, u0, u1 in ((87, 94, 8, 78), (68, 73, 6, 74), (32, 35, 2, 70)):
        for i in range(9):
            v = v0 + (v1 - v0) * i / 9
            b.d.line(
                [(u0 * K + i * 6, v * K), (u1 * K - i * 9, v * K), (u1 * K - i * 9 + 40, v * K + 40)],
                fill=(70, 118, 66),
                width=2,
            )
    for n, q in t["chips"].items():
        b.chip(n, q, False)
    for i, (n, q) in enumerate(t["chips"].items()):
        b.word(q[0][0] + q[0][2] / 2 + 3.0, q[0][1], f"U{i + 1}", 1.7, 90, (222, 224, 216))
    for x, y in t["nets"]:
        for i in range(8):
            for s in (-1, 1):
                b.rect(x + s * 4.2, y + (i - 3.5) * 1.27, 1.6, 0.7, fill=PAD)
    for x, y, w, h in t["tant"]:
        b.two(x, y, w, h, w > h)
    for x, y, along in t["smd"]:
        b.two(x, y, 3.6, 2.0, 1, False)
    b.rect(23, 24.8, 33.4, 7, fill=(226, 226, 220))
    b.rect(23, 24.8, 26, 5.4, fill=(240, 240, 236))
    bc = bars(17 * K, 3.6 * K, 9)
    b.im.paste(bc, (round(14.6 * K), round(24 * K)), bc)
    b.rect(8.4, 24.8, 2, 5, fill=(24, 24, 26))
    b.rect(37.6, 24.8, 2, 5, fill=(24, 24, 26))
    b.rect(54.6, 27.6, 20.6, 12.6, fill=(206, 206, 200))
    b.rect(54, 24.6, 13, 5.6, outline=(196, 84, 96), width=3)
    b.word(73, 23.6, "ORDER", 3.0, 180, (230, 230, 226))
    b.rect(78, 40.4, 6.0, 24, outline=(230, 230, 226), width=5)
    b.word(78, 40.4, "BRD-DPS2", 3.2, 90, (230, 230, 226))
    b.word(77.4, 61.4, "0396", 2.8, 90, (230, 230, 226))
    b.word(73.4, 61.4, "PVC-3", 2.6, 90, (230, 230, 226))
    b.rect(38, 139, 76, 10, outline=(230, 230, 226), width=2)
    card_pads(b, 135.4)
    for u, v in ((4.4, 119.6), (81.4, 119.6), (81.4, 140.6), (2.6, 140.6)):
        b.dot(u, v, 1.7, (170, 160, 110), (14, 14, 14))
    return b.im


def memory():
    """The side with the chips, contacts at the bottom."""
    b = Board(133.4, 31, (18, 92, 52), lambda u, v: (u * K, v * K), 31, (70, 140, 84))
    b.fabric(26, dots=0.1)
    for i in range(84):
        u = 9 + i * 1.27 + (4.2 if i > 9 else 0) + (4.2 if i > 39 else 0)
        b.rect(u, 29.0, 0.9, 3.4, fill=(210, 176, 104))
    b.rect(38, 3.2, 47, 4.4, fill=(224, 222, 212))
    t = bars(30 * K, 2 * K, 4)
    b.im.paste(t, (20 * K, round(1.5 * K)), t)
    for u in (20, 38, 76, 96, 115):
        for v in (11.4, 20.4):
            for i in range(13):
                for s in (-1, 1):
                    b.rect(u + (i - 6) * 1.27, v + s * 3.9, 0.7, 1.1, fill=PAD)
    b.word(110, 26, "Made in USA", 1.7, 0, (206, 214, 196))
    return b.im


def backplane():
    b = Board(116, 46, (24, 84, 54), lambda u, v: (u * K, v * K), 41, (90, 150, 96))
    b.fabric(40, dots=0.16)
    b.word(20, 40, "SCSI BACKPLANE", 2)
    for i in range(12):
        b.two(66 + i * 3.6, 40, 1.8, 3.2, 0)
    return b.im


def liner(size=(870, 854), mm=(414.0, 406.0)):
    """Plated sheet inside the lid, seen from below with the front edge at the bottom."""
    s = 2
    w, h = size[0] * s, size[1] * s
    k = w / mm[0]
    r = random.Random(8)
    base = art.Image.new("L", (24, 24))  # long soft reflections, hardly any mottle
    base.putdata(
        [round(166 + 9 * ((x * 0.7 + y) % 24 - 12) / 12 + r.uniform(-2.5, 2.5)) for y in range(24) for x in range(24)]
    )
    g = base.resize((w, h), art.Image.BICUBIC)
    im = art.Image.merge("RGB", [g.point(lambda v, a=a: v + a) for a in (0, 3, 4)])
    d = art.ImageDraw.Draw(im)
    shade, lite, cream = (92, 98, 104), (200, 206, 210), (201, 195, 181)
    d.rectangle((0, 0, w - 1, h - 1), outline=(150, 154, 160), width=round(6 * k))

    def tongue(x, y, tw, th, sx, sy):
        """U-shaped cut with the tongue left standing; open towards (sx, sy)."""
        q = [(x - tw / 2) * k, (y - th / 2) * k, (x + tw / 2) * k, (y + th / 2) * k]
        d.rounded_rectangle(q, 2.4 * k, fill=(150, 155, 160), outline=shade, width=round(0.9 * k))
        e = 2.0
        for a in (-1, 1):  # round relief at the root
            c = (x + (tw / 2 * a if sy else sx * tw / 2), y + (th / 2 * a if sx else sy * th / 2))
            d.ellipse(((c[0] - e) * k, (c[1] - e) * k, (c[0] + e) * k, (c[1] + e) * k), fill=cream)

    n = 26
    for i in range(n):
        y = 26 + (mm[1] - 52) * i / (n - 1)
        for sx in (-1, 1):
            if (sx > 0) or i not in (8, 13):
                tongue(mm[0] / 2 + sx * (mm[0] / 2 - 14), y, 15, 9, sx, 0)
    for i in range(24):
        x = 34 + (mm[0] - 68) * i / 23
        tongue(x, mm[1] - 13, 9, 15, 0, 1)
    for i in range(20):
        tongue(40 + 17.6 * i, 13, 9, 15, 0, -1)
    for i in range(10):  # row of square tabs across the middle
        x, y = 40 + i * 36.6, mm[1] * 0.56
        d.rounded_rectangle(((x - 9) * k, (y - 8) * k, (x + 9) * k, (y + 8) * k), 2 * k, fill=lite)
        d.rectangle(((x - 6.4) * k, (y - 8) * k, (x + 6.4) * k, (y + 4.6) * k), fill=(122, 128, 132))
        d.ellipse(((x - 1.4) * k, (y - 4) * k, (x + 1.4) * k, (y - 1.2) * k), fill=(82, 88, 92))
    for x, y in (
        (40, 48),
        (207, 48),
        (374, 48),
        (40, 170),
        (374, 170),
        (120, 250),
        (300, 262),
        (40, 356),
        (207, 350),
        (374, 356),
    ):
        for q, c in ((5.4, (206, 206, 200)), (3.4, (150, 152, 150)), (1.5, (60, 62, 64))):
            d.ellipse(((x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k), fill=c)
    lab = art.Image.new("RGB", (round(58 * k), round(26 * k)), (226, 226, 224))
    for i, q in enumerate((3, 15)):
        t = bars(46 * k, 6 * k, i + 60)
        lab.paste(t, (round(6 * k), round(q * k)), t)
    t = tight("540-2434", 5 * k, (30, 30, 32))
    lab.paste(t, (round(18 * k), round(9.5 * k)), t)
    im.paste(lab, (round(300 * k), round(28 * k)))
    t = tight("TOP COVER ASSY", 5 * k, (120, 126, 130), "Helvetica")
    im.paste(t, (round(170 * k), round(292 * k)), t)
    return im.resize(size, art.Image.LANCZOS)


def boards(a):
    im = art.Image.new("RGB", (BW, BH), (30, 60, 40))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / BW, 1 - (y + pic.height) / BH, (x + pic.width) / BW, 1 - y / BH)

    put("main", mainboard(), 0, 0)
    put("dimm", memory(), 0, 1796)
    put("gx", turbogx(), 2212, 0)
    put("dma", scsi(), 2888, 0)
    put("liner", liner(), 2212, 1184)
    put("backplane", backplane().rotate(90, expand=True), 3570, 0)
    d = art.ImageDraw.Draw(im)
    d.rectangle((3570, 1000, 3600, 1030), fill=(118, 122, 84))  # sawn edge of a board
    d.rectangle((3610, 1000, 3640, 1030), fill=(40, 44, 34))  # its underside
    im.save(f"{a}/ss5_boards.png")
    return out | {"edge": (3585 / BW, 1 - 1015 / BH), "under": (3625 / BW, 1 - 1015 / BH)}


# --- chip tops and labels --------------------------------------------------


def disc(d_mm=37.6, k=14):
    """Black anodised heat spreader of the processor: turned face with a fan of light and its print."""
    n = round(d_mm * k)
    im = art.Image.new("RGB", (n, n), (24, 24, 27))
    d = art.ImageDraw.Draw(im)
    import math

    for i in range(360):
        g = 24 + round(26 * max(0, math.cos(math.radians(2 * (i - 30)))) ** 6)
        d.pieslice((0, 0, n, n), i, i + 1.5, fill=(g, g, g + 4))
    for r in range(8, n // 2, 9):
        d.ellipse((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), outline=(34, 34, 38))
    ink = (192, 194, 198)

    def line(s, px, y, spec="Helvetica"):
        t = art.text(s, spec, px, ink, 1)
        im.paste(t, (round((n - t.width) / 2), round(y * n)), t)

    a, b = (
        art.text("micro", "Helvetica:italic", n * 0.085, ink, 1),
        art.text("SPARC II", "Helvetica:bold", n * 0.085, ink, 1),
    )
    x = (n - a.width - b.width) / 2
    im.paste(a, (round(x), round(0.17 * n)), a)
    im.paste(b, (round(x + a.width), round(0.17 * n)), b)
    for s, y in (("STP1012PGA", 0.29), ("MB86904", 0.36), ("JAPAN-110", 0.45), ("9543 Y77K", 0.53)):
        line(s, n * 0.062, y)
    g = sun_mark.brand(round(n * 0.13), ink, sub=False)
    im.paste(g, (round((n - g.width) / 2), round(0.63 * n)), g)
    line("© 1995, SMI", n * 0.055, 0.81)
    return im


CAUTION = (  # English as on the label (wRVXdr3ESqc 09m05s); the other two are half hidden there, wording estimated
    ("To reduce the risk of electric", "shock, do not remove power", "supply covers. Refer servicing", "to qualified service personnel.", "C5 stores a hazardous charge", "for 5 minutes."),
    ("Afin d'éviter tout risque", "d'électrocution, ne pas ouvrir", "la source d'alimentation.", "Opérations d'entretien", "effectuées par un personnel", "qualifié."),
    ("Gefahr durch Stromschlag.", "Abdeckung des Netzteils", "nicht entfernen. Wartung", "nur durch qualifiziertes", "Fachpersonal."),
)  # fmt: skip


def psu_labels(put):
    ink = (36, 34, 62)
    im, d = sheet(83, 37)
    g = sun_mark.brand(70, ink, sub=False)
    im.paste(g, (20, 20), g)
    lines(
        im,
        20,
        118,
        [
            "P/N : 300-1279-01   REV. B",
            "INPUT : 100-240V~",
            "           6.6A  47-63Hz",
            "OUTPUT : +5V  25A",
            "              +12V  2.3A (MAX 4A)",
            "              -12V  0.25A",
            "OUTLET : 100-240V~  4A 47-63Hz",
        ],
        22,
        ink,
    )
    lines(im, 20, 330, ["TOTAL MAX OUTPUT : 150.2W"], 22, ink)
    lines(
        im,
        420,
        118,
        [
            "POWER SUPPLY",
            "MODEL : PEX668-31   REV. BB",
            "NO : SEE BARCODE",
            "DATE : SEE BARCODE",
            "FACTORY ID : C",
            "MANUFACTURED IN TAIWAN",
        ],
        21,
        ink,
    )
    lines(im, 420, 316, ["FDK"], 40, ink, spec="Times New Roman:bold")
    lines(im, 525, 326, ["FDK CORPORATION"], 22, ink)
    approvals(im, 420, 30, 62, ink)
    put("psu_rating", im)
    im, d = sheet(98, 23)
    for i, s in enumerate(("CAUTION", "ATTENTION", "VORSICHT")):
        lines(im, 20 + i * 320, 16, [s], 38, ink)
        lines(im, 22 + i * 320, 64, CAUTION[i], 19, ink, None, 1.34)
    put("psu_caution", im)
    im, d = sheet(48, 20)
    for i, (y, w) in enumerate(((20, 400), (108, 250))):
        t = bars(w, 44, i + 20)
        im.paste(t, (40, y), t)
    lines(im, 60, 160, ["300-1279-01"], 28, (30, 30, 34))
    put("psu_bars", im)


def cd_labels(put):
    ink, bg = (44, 42, 78), (156, 158, 168)
    im, d = sheet(41, 65, bg=bg)
    d.rounded_rectangle((8, 8, 402, 642), 14, outline=ink, width=4)
    d.rectangle((26, 22, 86, 72), fill=ink)
    lines(im, 104, 18, ["CD-ROM DRIVE", "MODEL NO. XM-4101B"], 27, ink, 270)
    d.line((8, 90, 402, 90), fill=ink, width=4)
    lines(im, 24, 104, ["5V"], 26, ink)
    approvals(im, 110, 112, 62, ink)
    d.line((8, 214, 402, 214), fill=ink, width=3)
    grey_text(d, 24, 234, 360, 8, 13, (70, 68, 100), 5)
    d.line((8, 404, 402, 404), fill=ink, width=3)
    grey_text(d, 24, 424, 360, 5, 13, (70, 68, 100), 6)
    d.rounded_rectangle((22, 522, 388, 566), 10, outline=ink, width=4)
    lines(im, 50, 530, ["FEBRUARY 1996"], 26, ink)
    lines(im, 60, 582, ["TOSHIBA CORPORATION"], 24, ink, 300, spec="Helvetica:bold")
    put("cd_type", im)
    im, d = sheet(41, 20, bg=(26, 26, 28))
    d.rectangle((0, 0, 409, 199), outline=(222, 190, 40), width=7)
    d.rectangle((36, 36, 374, 164), fill=(226, 196, 44))
    lines(
        im, 52, 46, ["CLASS 1 LASER PRODUCT", "LASERSCHUTZKLASSE 1 PRODUKT", "TO EN60825"], 24, (30, 30, 30), 306, 1.5
    )
    put("cd_laser", im)
    im, d = sheet(41, 44, bg=bg)
    for y in (6, 150):
        d.rectangle((14, y, 396, y + 76 if y < 9 else y + 60), outline=ink, width=2)
        grey_text(d, 24, y + 16, 350, 3, 13, (70, 68, 100), y)
    d.rectangle((14, 236, 396, 350), fill=(226, 226, 226))
    t = bars(350, 84, 77)
    im.paste(t, (30, 250), t)
    lines(im, 20, 372, ["ROM Ver.  203 B"], 26, ink)
    put("cd_serial", im)
    im, d = sheet(60, 21, bg=(220, 222, 206))
    for y, w, x in ((22, 550, 22), (108, 330, 130)):
        t = bars(w, 44, y)
        im.paste(t, (x, y), t)
    lines(im, 210, 160, ["540-2500", ""], 32, (28, 28, 30))
    put("cd_bars", im)
    im, d = sheet(8, 12, bg=(228, 230, 232))
    t = art.text("CE", "Helvetica:bold", 56, (24, 24, 26), 0).rotate(-90, expand=True)
    im.paste(t, (round((80 - t.width) / 2), round((120 - t.height) / 2)), t)
    put("cd_ce", im)


def hdd_labels(put):
    ink = (34, 34, 38)
    im, d = sheet(75, 54, bg=(230, 230, 226))
    lines(im, 210, 24, ["Seagate"], 46, ink, spec="Helvetica:bold:italic")
    lines(im, 40, 150, ["ST31200WC"], 60, ink)
    approvals(im, 470, 40, 50, ink)
    r = 0
    for y, x, w in ((232, 40, 330), (232, 420, 290), (310, 40, 560), (384, 40, 260), (384, 360, 200)):
        t = bars(w, 40, r + 90)
        r += 1
        im.paste(t, (x, y), t)
    d.rectangle((40, 440, 320, 458), fill=ink)
    grey_text(d, 40, 482, 660, 3, 13, (90, 90, 96), 12)
    d.ellipse((40, 30, 140, 130), outline=ink, width=5)
    d.line((50, 110, 90, 60, 100, 100, 134, 40), fill=ink, width=10)
    put("hdd_type", im)
    im, d = sheet(68, 5, bg=EXTRA["hdd"])
    t = tight("WARRANTY VOID IF SEAL IS BROKEN", 38, (206, 208, 206), "Helvetica:bold", 670)
    im.paste(t, (4, 8), t)
    put("hdd_seal", im)
    im, d = sheet(11, 11, bg=EXTRA["hdd"])
    d.ellipse((2, 2, 107, 107), fill=(220, 220, 216))
    lines(im, 26, 34, ["DO NOT", "COVER"], 16, (60, 60, 62), spec="Helvetica:bold")
    put("hdd_dot", im)


def fan(k=11):
    """Grid punched in the power supply's side, a fan behind it (167728737862/02)."""
    n, m, p = 7, 6, 6.4
    im, d = sheet(n * p, m * p, k, (20, 21, 22))
    c, r = (n * p / 2 * k, m * p / 2 * k), 18.6 * k
    for i in range(7):  # blades
        a = 360 / 7 * i
        d.pieslice((c[0] - r, c[1] - r, c[0] + r, c[1] + r), a, a + 32, fill=(44, 45, 47))
    d.ellipse((c[0] - r * 0.52, c[1] - r * 0.52, c[0] + r * 0.52, c[1] + r * 0.52), fill=(38, 138, 72))
    d.ellipse((c[0] - r * 0.4, c[1] - r * 0.4, c[0] + r * 0.4, c[1] + r * 0.4), fill=(150, 152, 156))
    bar = (142, 148, 140)
    for i in range(n + 1):
        d.rectangle(((i * p - 0.6) * k, 0, (i * p + 0.6) * k, im.height), fill=bar)
    for j in range(m + 1):
        d.rectangle((0, (j * p - 0.6) * k, im.width, (j * p + 0.6) * k), fill=bar)
    d.rectangle(((n / 2 - 1) * p * k, (m / 2 - 1) * p * k, (n / 2 + 1) * p * k, (m / 2 + 1) * p * k), fill=bar)
    for i in (0, n - 1):
        for j in (0, m - 1):
            d.rectangle((i * p * k, j * p * k, (i + 1) * p * k, (j + 1) * p * k), fill=bar)
            d.ellipse(
                ((i + 0.32) * p * k, (j + 0.32) * p * k, (i + 0.68) * p * k, (j + 0.68) * p * k), fill=(60, 62, 60)
            )
    return im


def bracket_label(k=10):
    im, d = sheet(44, 14, k, (236, 236, 232))
    t = bars(36 * k, 6 * k, 71)
    im.paste(t, (4 * k, 2 * k), t)
    d.rectangle((7 * k, 9 * k, 28 * k, 12.6 * k), fill=(24, 24, 26))
    t = tight("540-2560", 2.6 * k, (236, 236, 232))
    im.paste(t, (round(9 * k), round(9.6 * k)), t)
    return im


def floppy_label(k=10):
    im, d = sheet(26, 27, k, (232, 232, 226))
    for i, s in enumerate(("9512", "7/A10")):
        t = tight(s, 3.2 * k, (30, 30, 32))
        im.paste(t, (2 * k, round((2 + i * 4.4) * k)), t)
    grey_text(d, 2 * k, 13 * k, 21 * k, 6, 1.3 * k, (70, 70, 72), 5)
    return im


def artwork(a):
    zinc(f"{a}/ss5_zinc.png")
    pics = []
    for t in (lay.CHIPS, lay.GX["chips"], lay.DMA["chips"]):
        for ref, (q, kind, _, _, rows, turn) in t.items():
            if rows is None:  # yellow programme sticker
                im = top(q[2], q[3], [], 0, kind)
                d = art.ImageDraw.Draw(im)
                d.rounded_rectangle(
                    (im.width * 0.14, im.height * 0.14, im.width * 0.86, im.height * 0.86), 14, fill=(226, 220, 150)
                )
                lines(
                    im,
                    im.width * 0.26,
                    im.height * 0.24,
                    [ref.replace("P", "U"), "997", "606"],
                    im.height * 0.16,
                    (70, 68, 50),
                )
            else:
                im = top(q[2], q[3], rows, turn, kind)
            pics.append((ref, im))
    pics.append(("cpu", disc()))
    im, d = sheet(27.4, 9.2, 14, (232, 156, 34))
    t = bars(230, 74, 3, (40, 28, 14))
    im.paste(t, (76, 34), t)
    pics.append(("nvram", im))
    im, d = sheet(10.4, 9.6, 14, (226, 226, 214))
    lines(im, 30, 14, ["525", "1419", "01"], 32, (40, 40, 44), spec="Helvetica:bold")
    pics.append(("boot", im))
    im, d = sheet(19, 6.2, 14, CHIP)
    lines(im, 40, 12, ["LM1877N-9"], 34, (180, 180, 176))
    pics.append(("amp", im))
    im, d = sheet(18, 8, 14, CHIP)
    lines(im, 24, 20, ["HYUNDAI", "HY5117400"], 26, (150, 150, 148))
    pics.append(("dram", im))
    pics.append(("fan", fan()))
    pics.append(("br_label", bracket_label()))
    pics.append(("fd_label", floppy_label()))
    pics.append(("slot", contacts(139, 6.4, 84, 1.27, (206, 200, 178), 4.4)))
    pics.append(("sbus", contacts(66, 7.2, 48, 1.27, (30, 30, 32), 2.8, (150, 124, 80))))
    pics.append(("afx", contacts(66, 8.4, 48, 1.27, (28, 28, 30), 2.4, (150, 108, 52))))
    im, d = sheet(26, 12, 10, (222, 222, 216))
    lines(im, 90, 30, ["P2"], 60, (60, 60, 64), spec="Times New Roman:italic")
    pics.append(("tag", im))
    for f in (psu_labels, cd_labels, hdd_labels):
        f(lambda n, q: pics.append((n, q)))
    uv, rects = pack(pics, f"{a}/ss5_inside.png")
    clear = art.Image.new("RGBA", (64, 64), (214, 224, 226, 58))
    clear.save(f"{a}/ss5_clear.png")
    return {"in_uv": uv, "in": rects, "boards": boards(a)}
