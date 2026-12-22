"""Printed matter for the inside of the Ultra 20: circuit boards, chip tops and labels.

One opaque atlas serves every part, so a part costs one draw call for all its paint.
Text follows Sun's photo of the open machine; serial numbers are left out.
"""

import random

import art
import sun_mark
import ultra_ports_art as pa
from ultra_art import brand

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SH = 2800  # height of the atlas, pixels
BU, BV, BPX = 244.0, 305.0, 6  # motherboard, mm, and pixels a millimetre
COL = {
    "green": (24, 74, 48), "edge": (70, 96, 60), "black": (24, 24, 26), "char": (44, 44, 47), "grey": (120, 121, 124),
    "ivory": (222, 220, 208), "white": (226, 227, 226), "blue": (34, 58, 140), "sata": (40, 78, 190),
    "sgreen": (52, 122, 62), "red": (196, 26, 34), "yellow": (222, 184, 28), "copper": (150, 88, 44),
    "gold": (200, 160, 70), "purple": (98, 66, 160), "cyan": (92, 180, 210), "sky": (112, 160, 206),
    "orange": (196, 92, 36), "lime": (148, 200, 40), "latch": (86, 84, 100), "ribbon": (134, 135, 138),
    "alu": (190, 192, 195), "sheet": (176, 178, 181), "gasket": (110, 106, 92), "socket": (196, 190, 160),
    "teal": (28, 128, 124), "tan": (190, 170, 120),
}  # fmt: skip


def pcb(w, h, k, seed, base=(32, 88, 57), busy=1.0):
    """A plausible printed circuit board: trace bundles, vias, pads and small parts."""
    r = random.Random(seed)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    lo, hi = tuple(int(c * 0.8) for c in base), tuple(min(255, int(c * 1.32 + 5)) for c in base)
    area = w * h * busy
    for _ in range(int(area / 900)):  # copper pours
        x, y = r.uniform(0, w), r.uniform(0, h)
        a, b = r.uniform(8, 40), r.uniform(6, 26)
        d.rounded_rectangle([x * k, y * k, (x + a) * k, (y + b) * k], 2 * k, fill=r.choice((lo, base, hi)))
    for _ in range(int(area / 160)):  # bundles that run straight, turn 45 degrees and run on
        x, y, n = r.uniform(0, w), r.uniform(0, h), r.randint(2, 9)
        a, b, c = r.uniform(4, 34), r.uniform(2, 14), r.uniform(4, 30)
        sx, sy, flip = r.choice((-1, 1)), r.choice((-1, 1)), r.random() < 0.5
        for i in range(n):
            g = i * 0.62
            pts = [(0, g), (a - g * 0.41 * sx * sy, g), (a + b - g * 0.41 * sx * sy, g + b), (a + b + c, g + b)]
            pts = [(q, p) if flip else (p, q) for p, q in pts]
            pts = [((x + sx * p) * k, (y + sy * q) * k) for p, q in pts]
            d.line(pts, fill=hi if i % 2 else lo, width=max(1, round(0.24 * k)))
    for _ in range(int(area / 26)):  # vias
        x, y = r.uniform(1, w - 1) * k, r.uniform(1, h - 1) * k
        q = 0.28 * k
        d.ellipse([x - q, y - q, x + q, y + q], fill=(150, 160, 140))
    for _ in range(int(area / 30)):  # chip resistors and capacitors, in rows
        x, y, n, up = r.uniform(3, w - 6), r.uniform(3, h - 6), r.randint(1, 5), r.random() < 0.5
        body = r.choice(((26, 26, 28), (26, 26, 28), (150, 122, 84), (122, 104, 78)))
        for i in range(n):
            u, v = (x + i * 1.5, y) if up else (x, y + i * 1.5)
            a, b = (0.8, 1.7) if up else (1.7, 0.8)
            d.rectangle([u * k, v * k, (u + a) * k, (v + b) * k], fill=(196, 198, 196))
            e = 0.38
            box = [u, v + e, u + a, v + b - e] if up else [u + e, v, u + a - e, v + b]
            d.rectangle([q * k for q in box], fill=body)
        if r.random() < 0.5:
            f = art.font("Nimbus Sans:bold", 1.5 * k)
            d.text((x * k, (y - 1.8) * k), f"{r.choice('RCLUQ')}{r.randint(10, 999)}", font=f, fill=(196, 208, 196))
    return im


def soic(d, k, x, y, a, b, body=(28, 28, 31), pitch=1.27, sides="lr"):
    """Flat chip drawn on the board with its legs; millimetres."""
    leg = (188, 190, 190)
    n = int((b if "l" in sides else a) / pitch)
    for i in range(n):
        q = (i + 0.5) * (b / n)
        if "l" in sides:
            d.rectangle([(x - 1) * k, (y + q - 0.25) * k, (x + a + 1) * k, (y + q + 0.25) * k], fill=leg)
    if "t" in sides:
        for i in range(int(a / pitch)):
            q = (i + 0.5) * (a / int(a / pitch))
            d.rectangle([(x + q - 0.2) * k, (y - 1) * k, (x + q + 0.2) * k, (y + b + 1) * k], fill=leg)
    d.rectangle([x * k, y * k, (x + a) * k, (y + b) * k], fill=body)


def bars(w, h, seed=3, lines=(), bg=(236, 236, 234), upright=False):
    """Bar code label; the bars carry no number."""
    r = random.Random(seed)
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    x, y1 = 0.06 * w, h * (0.86 if not lines else 0.52)
    while x < 0.94 * w:
        a = r.choice((1, 1, 2, 3)) * w / 190
        d.rectangle([x, 0.12 * h, x + a, y1], fill=(20, 20, 22))
        x += a + r.choice((1, 2, 2, 3)) * w / 190
    for i, s in enumerate(lines):
        d.text((0.06 * w, h * (0.58 + 0.2 * i)), s, font=art.font("Nimbus Sans:bold", h * 0.17), fill=(20, 20, 22))
    return im.rotate(90, expand=True) if upright else im


def chip(w, h, lines, bg=(33, 33, 36), ink=(176, 178, 178), size=0.15, dot=True):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        px = h * size * (1.5 if i == 0 else 1)
        d.text((w / 2, h * (0.24 + 0.2 * i)), s, font=art.font("Nimbus Sans:bold", px), fill=ink, anchor="mm")
    if dot:
        q = min(w, h) * 0.05
        d.ellipse([q, h - 3 * q, 3 * q, h - q], outline=(84, 84, 88), width=2)
    return im


def roundel(px, bg, s, ink=(40, 36, 20)):
    im = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, px - 1, px - 1], fill=(*bg, 255))
    d.text((px / 2, px / 2), s, font=art.font("Nimbus Sans:bold", px * 0.4), fill=(*ink, 255), anchor="mm")
    return im


def board(uv1, uv2):
    """The Tyan-made motherboard, looking at the component side with the rear edge at the left."""
    k = BPX
    im = pcb(BU, BV, k, 20, busy=1.0)
    d = ImageDraw.Draw(im)
    silk = (206, 216, 206)

    def out(u, v, w, h):
        d.rectangle([(u - w / 2) * k, (v - h / 2) * k, (u + w / 2) * k, (v + h / 2) * k], outline=silk, width=2)

    for x, y in ((315, 183), (445, 235), (670, 490), (635, 575), (660, 627), (640, 680), (640, 745), (690, 770),
                 (640, 830), (690, 870), (565, 500), (590, 715)):  # fmt: skip
        u, v = uv1(x, y)
        d.rectangle([(u - 3.4) * k, (v - 4.6) * k, (u + 3.4) * k, (v + 4.6) * k], fill=(170, 172, 170))
        d.rectangle([(u - 3.2) * k, (v - 3.4) * k, (u + 3.2) * k, (v + 2.6) * k], fill=(26, 26, 29))
    for x, y, a, b in ((370, 665, 9, 8), (345, 882, 9, 9), (520, 850, 10, 5), (615, 400, 10, 5), (525, 752, 5, 5)):
        u, v = uv1(x, y)
        soic(d, k, u - a / 2, v - b / 2, a, b, pitch=0.8, sides="lt")
    for x, y, a, b in ((350, 272, 5, 5), (235, 418, 6, 5), (970, 525, 9, 5), (1037, 752, 8, 6), (565, 828, 6, 5),
                       (1330, 725, 6, 5), (988, 640, 4, 5), (1187, 492, 6, 5), (318, 402, 5, 4)):  # fmt: skip
        u, v = uv2(x, y)
        soic(d, k, u - a / 2, v - b / 2, a, b, sides="lr")
    for y in (207, 341, 478, 613):
        u, v = uv2(623, y)
        out(u, v, 88, 10.5)
    f = art.font("Nimbus Sans:bold", 3.0 * k)
    for x, y, s in ((760, 145, "TYAN"), (560, 1030, "TOMCAT K8E"), (560, 1075, "S2865")):
        u, v = uv1(x, y)
        d.text((u * k, v * k), s, font=f, fill=silk, anchor="mm")
    for (x, y), pic in (((823, 530), roundel(46, (214, 178, 26), "ADI")),):
        u, v = uv1(x, y)
        im.paste(pic, (int(u * k) - 23, int(v * k) - 23), pic)
    for x, y, bg, s in ((956, 165, (214, 178, 26), "ATE"), (977, 365, (214, 178, 26), "FIT"),
                        (1153, 202, (214, 214, 210), "QA")):  # fmt: skip
        u, v = uv2(x, y)
        pic = roundel(56, bg, s)
        im.paste(pic, (int(u * k) - 28, int(v * k) - 28), pic)
    for f_, x, y, pic in ((uv1, 703, 998, bars(150, 36, 5)), (uv2, 313, 910, bars(190, 66, 8, upright=True)),
                          (uv2, 770, 253, None), (uv2, 550, 990, None)):  # fmt: skip
        u, v = f_(x, y)
        if pic is None:
            pic = Image.new("RGB", (150, 36), (226, 227, 224))
            s = "APCB" if y < 500 else "DC 2205"
            ImageDraw.Draw(pic).text((75, 18), s, font=art.font("Nimbus Sans:bold", 24), fill=(40, 40, 44), anchor="mm")
        im.paste(pic, (int(u * k - pic.width / 2), int(v * k - pic.height / 2)))
    return im


def psu_label():
    w, h = 620, 640
    im = Image.new("RGB", (w, h), (232, 233, 233))
    d = ImageDraw.Draw(im)
    ink = (34, 34, 38)

    def t(x, y, s, px, spec="Nimbus Sans", anchor="lm"):
        d.text((x, y), s, font=art.font(spec, px), fill=ink, anchor=anchor)

    d.rectangle([14, 12, 130, 66], fill=ink)
    d.rectangle([17, 15, 72, 63], fill=(232, 233, 233))
    t(22, 40, "Ac", 40, "Nimbus Sans:bold")
    d.text((76, 40), "Bel", font=art.font("Nimbus Sans:bold", 36), fill=(232, 233, 233), anchor="lm")
    d.rectangle([140, 12, 270, 66], outline=ink, width=2)
    d.polygon([(152, 56), (166, 28), (180, 56)], outline=ink)
    for i in range(4):
        d.line([190, 24 + i * 9, 262, 24 + i * 9], fill=(120, 120, 124), width=2)
    t(300, 40, "RU", 48, "Nimbus Sans:bold")
    d.ellipse([408, 10, 466, 68], outline=ink, width=4)
    t(437, 40, "N", 34, "Nimbus Sans:bold", "mm")
    t(500, 40, "CE", 58, "Nimbus Sans:bold")
    d.ellipse([420, 78, 500, 140], fill=(52, 62, 140))
    d.ellipse([524, 80, 580, 136], outline=ink, width=4)
    d.line([536, 108, 568, 108], fill=ink, width=4)
    for i, s in enumerate(("MODEL : API4PC01", "CUSTOMER ID : 470", "SUN P/N : 300-1794-01", "AC INPUT",
                           "100-240V~ 8A-4A, 50-60Hz", "DC OUTPUT")):  # fmt: skip
        t(16, 104 + i * 32, s, 25)
    for i, (a, b) in enumerate((("+5V", "30A"), ("+3.3V", "30A"), ("+12V1", "18A"), ("+12V2", "16A"), ("-12V", "1.0A"),
                                ("+5Vsb", "2.0A"))):  # fmt: skip
        y = 314 + i * 36
        t(98, y, a, 25)
        d.line([200, y - 4, 262, y - 4], fill=ink, width=2)
        d.line([200, y + 5, 262, y + 5], fill=ink, width=1)
        t(280, y, b, 25)
    for y, s in ((330, "150W MAX"), (400, "336W MAX")):
        t(372, y, s, 22, "Nimbus Sans:bold")
    d.line([496, 330, 512, 330, 512, 400, 496, 400], fill=ink, width=2)
    t(520, 365, "370W", 24, "Nimbus Sans:bold")
    t(60, 554, "TOTAL 400W MAX", 28)
    t(130, 594, "MADE IN CHINA", 26)
    return im


def warning():
    im = Image.new("RGB", (140, 290), (232, 204, 20))
    d = ImageDraw.Draw(im)
    k = (30, 30, 30)
    d.polygon([(22, 16), (22, 136), (128, 76)], fill=k)
    d.line([(40, 86), (62, 64), (62, 84), (90, 70)], fill=(232, 204, 20), width=8)
    d.ellipse([20, 166, 122, 268], outline=k, width=9)
    d.line([(36, 184), (106, 252)], fill=k, width=9)
    d.line([(86, 196), (52, 240)], fill=k, width=14)
    return im


def spud():
    """Drive bracket front: plate with embossed number between the logo end and the latch."""
    im = Image.new("RGB", (900, 220), (178, 180, 182))
    d = ImageDraw.Draw(im)
    d.text((170, 118), "340 3661 01 REV 50", font=art.font("Nimbus Sans", 38), fill=(136, 138, 142), anchor="lm")
    d.ellipse([112, 92, 152, 132], outline=(110, 112, 116), width=6)
    return im


def disk_label():
    im = Image.new("RGB", (600, 420), (236, 236, 233))
    d = ImageDraw.Draw(im)
    k = (30, 32, 36)
    d.rectangle([0, 0, 600, 84], fill=(36, 92, 74))
    d.text((24, 44), "Seagate", font=art.font("Lato:bold", 56), fill=(238, 240, 238), anchor="lm")
    d.text((24, 122), "Barracuda 7200.8", font=art.font("Nimbus Sans:bold", 42), fill=k, anchor="lm")
    for i, s in enumerate(("ST3250823AS", "250 Gbytes   SATA", "+5V 0.72A   +12V 0.35A")):
        d.text((24, 178 + i * 40), s, font=art.font("Nimbus Sans", 32), fill=k, anchor="lm")
    im.paste(bars(552, 84, 11), (24, 316))
    return im


def fan_hub():
    im = Image.new("RGB", (240, 240), (196, 199, 202))
    d = ImageDraw.Draw(im)
    d.ellipse([14, 14, 226, 226], outline=(120, 124, 130), width=5)
    d.text((120, 120), "AVC", font=art.font("Nimbus Sans:bold:italic", 88), fill=(46, 96, 158), anchor="mm")
    return im


def opteron_lid():
    im = Image.new("RGB", (400, 400), (186, 188, 190))
    d = ImageDraw.Draw(im)
    k = (84, 86, 90)
    d.text((200, 120), "AMD Opteron", font=art.font("Lato:bold:italic", 52), fill=k, anchor="mm")
    for i, s in enumerate(("OSA144DAA5BN", "CABNE", "ASSEMBLED IN MALAYSIA")):
        d.text((200, 190 + 44 * i), s, font=art.font("Nimbus Sans", 28), fill=k, anchor="mm")
    return im


def dimm():
    k = 6
    im = pcb(133.35, 30.5, k, 5, (24, 84, 52), 0.5)
    d = ImageDraw.Draw(im)
    for i in range(92):
        x = 3.6 + i * 1.27 + (3.4 if i >= 52 else 0)
        d.rectangle([x * k, 27.4 * k, (x + 0.95) * k, 30.5 * k], fill=(206, 168, 76))
    lab = bars(250, 78, 14, ("512MB DDR400 ECC",))
    im.paste(lab, (270, 6))
    return im


def gpu_back():
    im = pcb(204, 98, 4, 9, (20, 66, 42), 0.9)
    d = ImageDraw.Draw(im)
    d.text((560, 60), "nVIDIA", font=art.font("Lato:bold", 44), fill=(206, 216, 206), anchor="mm")
    d.text((560, 100), "QUADRO FX 1400", font=art.font("Nimbus Sans:bold", 22), fill=(206, 216, 206), anchor="mm")
    im.paste(bars(180, 60, 21, ("370-7946",)), (90, 300))
    return im


def gpu_front():
    """Component side, bracket at the left; only what a photograph of the card shows for certain."""
    im = pcb(204, 98, 4, 23, (22, 104, 70), 1.0)
    d, r = ImageDraw.Draw(im), random.Random(5)
    for u0, u1, v0, v1, n in ((8, 24, 20, 74, 190), (20, 34, 8, 20, 60), (8, 40, 82, 94, 90), (120, 128, 4, 18, 20),
                              (150, 200, 82, 97, 60)):  # fmt: skip
        for _ in range(n):
            x, y = r.uniform(u0, u1) * 4, r.uniform(v0, v1) * 3.9
            w, h = r.choice(((6, 3), (3, 6), (8, 4)))
            d.rectangle((x - w - 1, y - h - 1, x + w + 1, y + h + 1), fill=(188, 190, 180))
            d.rectangle(
                (x - w + 1, y - h + 1, x + w - 1, y + h - 1),
                fill=r.choice(((40, 38, 36), (120, 100, 74), (60, 58, 56))),
            )
    d.rectangle((282, 14, 424, 44), outline=(214, 224, 214), width=2)
    d.rounded_rectangle((316, 17, 390, 41), 8, fill=(236, 236, 232))
    for x, t in ((299, "FC"), (407, "CE")):
        d.text((x, 29), t, font=art.font("Lato:black", 20), fill=(214, 224, 214), anchor="mm")
    for x, y in ((456, 38), (752, 48)):  # bare pads
        for i in range(9):
            d.rectangle(
                (x + i % 3 * 13, y + i // 3 * 13, x + i % 3 * 13 + 11, y + i // 3 * 13 + 11), fill=(204, 204, 188)
            )
    return im


def segments():
    im = Image.new("RGB", (120, 120), (84, 86, 90))
    d = ImageDraw.Draw(im)
    for x in (18, 66):
        for q in ((x, 16, x + 34, 22), (x, 57, x + 34, 63), (x, 98, x + 34, 104), (x, 18, x + 6, 58), (x + 28, 18, x + 34, 58),
                  (x, 62, x + 6, 102), (x + 28, 62, x + 34, 102)):  # fmt: skip
            d.rectangle(q, fill=(150, 152, 152))
    return im


def pins(cols, rows, bg=(26, 26, 28), pin=(196, 170, 90), k=8):
    im = Image.new("RGB", (cols * k, rows * k), bg)
    d = ImageDraw.Draw(im)
    for c in range(cols):
        for r in range(rows):
            d.rectangle([c * k + k * 0.3, r * k + k * 0.3, c * k + k * 0.7, r * k + k * 0.7], fill=pin)
    return im


def pci_top():
    im = Image.new("RGB", (680, 60), (216, 214, 202))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 25, 668, 35], fill=(150, 148, 138))
    for y in (13, 41):
        for i in range(62):
            if 49 <= i <= 50:
                continue
            d.rectangle([14 + i * 10.5, y, 19 + i * 10.5, y + 6], fill=(46, 46, 46))
    d.rectangle([524, 6, 536, 54], fill=(216, 214, 202))
    return im


def battery():
    im = Image.new("RGB", (240, 240), (176, 178, 180))
    d = ImageDraw.Draw(im)
    k = (60, 62, 66)
    d.text((120, 72), "CR2032", font=art.font("Nimbus Sans:bold", 34), fill=k, anchor="mm")
    d.text((120, 122), "LITHIUM 3V", font=art.font("Nimbus Sans:bold", 26), fill=k, anchor="mm")
    d.text((120, 176), "+", font=art.font("Nimbus Sans:bold", 70), fill=k, anchor="mm")
    return im


def logo_end():
    im = Image.new("RGB", (160, 220), (92, 92, 98))
    logo = sun_mark.brand(110, (70, 70, 76), part="diamond")
    im.paste(logo, (25, 55), logo)
    return im


def artwork(a, uv1, uv2):
    """Write u20_in.png; returns the atlas rectangles, all prefixed `in_`."""
    left = board(uv1, uv2)
    side = art.Atlas(1096, SH, (90, 92, 94, 255))
    out = {}

    def put(name, pic):
        out[name] = (side.add(pic.convert("RGB")), pic.width / pic.height)

    pics = (
        ("dimm", dimm().resize((667, 153), Image.LANCZOS)), ("gpu", gpu_back().resize((680, 327), Image.LANCZOS)), ("gpuf", gpu_front().resize((680, 327), Image.LANCZOS)), ("spud", spud().resize((630, 154), Image.LANCZOS)), ("psu", psu_label().resize((465, 480), Image.LANCZOS)),
        ("bkpln", pcb(100, 109, 4, 31)), ("warn", warning()), ("io", pcb(140, 62, 4, 41)),
        ("disk", disk_label().resize((400, 280), Image.LANCZOS)), ("lid", opteron_lid().resize((260, 260), Image.LANCZOS)),
        ("pci", pci_top()), ("diskpcb", pcb(101, 60, 4, 51, (30, 64, 40))), ("hub", fan_hub()), ("battery", battery()),
        ("ati", chip(200, 200, ("ATI", "RAGE XL", "215R3LASB41"), size=0.12)),
        ("via", chip(140, 210, ("VIA", "VT6307", "0522CD"), size=0.09)),
        ("smsc", chip(200, 150, ("SMSC", "DME1737", "0520"), (92, 93, 96), (206, 208, 208), 0.14)),
        ("bios", chip(130, 130, ("BIOS", "V2.1.4", "S2865"), (226, 226, 222), (40, 40, 44), 0.13)),
        ("ram", chip(220, 90, ("8MB SDRAM", "143MHz"), size=0.18)), ("seg", segments()), ("logo", logo_end()),
        ("ide", pins(20, 2)), ("fdd", pins(17, 2)), ("atx", pins(12, 2, (214, 212, 198), (70, 62, 40))),
        ("eps", pins(4, 2, (214, 212, 198), (70, 62, 40))), ("fanhdr", pins(4, 1, (226, 226, 222), (120, 112, 90))),
        ("bar", bars(330, 60, 17, upright=True)), ("nvhub", pa.nv_hub()), ("nvbadge", pa.nv_badge()),
        ("fanlbl", pa.fan_label()), ("sun", _on(brand(90, (62, 94, 128)), (178, 180, 182))),
    )  # fmt: skip
    for name, pic in sorted(pics, key=lambda q: -q[1].height):
        put(name, pic)
    for name, c in COL.items():
        put("c_" + name, Image.new("RGB", (14, 14), c))
    W = left.width + side.im.width
    sheet = Image.new("RGB", (W, SH), (90, 92, 94))
    sheet.paste(left, (0, 0))
    sheet.paste(side.im.convert("RGB"), (left.width, 0))
    sheet.save(f"{a}/u20_in.png")
    f, g = side.im.width / W, left.width / W
    done = {f"in_{n}": ((r[0] * f + g, r[1], r[2] * f + g, r[3]), asp) for n, (r, asp) in out.items()}
    done["in_board"] = ((0, 1 - left.height / SH, g, 1), BU / BV)
    return done


def _on(pic, bg):
    im = Image.new("RGB", pic.size, bg)
    im.paste(pic, (0, 0), pic)
    return im
