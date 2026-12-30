"""Artwork of the SIMATIC IPC427C apart from its painted cover: rating plate, connector faces, boards, stickers.
Everything is drawn; the plate carries the sample numbers of Siemens' own manual ("XXXX"), not those of a unit."""

import math

import art
import bits

from machines.simatic import print as simatic_print

# colours that need no texture: all of them end up as patches of the print atlas
SWATCH = {
    "void": "#0b0b0c", "dark": "#17171a", "black": "#1d1d1f", "green": "#19723d", "greendark": "#0c3b22", "pcb": "#1d5034",
    "gold": "#c79a4e", "copper": "#a8623a", "wire_red": "#a5262c", "box_red": "#97152f", "disc_blue": "#2b56a8", "tantal": "#d98a2b",
    "tantal_end": "#e6a75a", "canbrown": "#4a2229", "cantop": "#c9c9cb", "tape": "#d9c878", "cream": "#ddd6c2", "teal": "#1c8c74",
    "chipgrey": "#37383b", "metal": "#b9bbba", "label": "#e6e7e6", "yellow": "#e0b020", "blue_lb": "#2f7fd0", "slate": "#6e767c",
    "pipe": "#77706a", "red_hdr": "#b3242c", "nylon": "#e3e0d6", "star": "#2c2f31", "contact": "#cfc6a4", "bare": "#c8cac8",
    "cangrey": "#7c7a76", "langrey": "#4d4a48", "pindull": "#43382a", "lamp": "#4b4d4e", "hddbody": "#3a3533", "slate_dk": "#2c2c2f", "insert": "#1d1a24",
}  # fmt: skip


def hexa(c):
    return tuple(int(c[i : i + 2], 16) for i in (1, 3, 5))


class Sheet:
    """A picture w x h mm drawn at twice its size; millimetres from the top left corner."""

    def __init__(self, w, h, k, bg):
        self.k = k * 2
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def px(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def rect(self, x, y, w, h, c, r=0):
        self.d.rounded_rectangle((x * self.k, y * self.k, (x + w) * self.k, (y + h) * self.k), r * self.k, fill=c)

    def poly(self, pts, c):
        self.d.polygon(self.px(pts), fill=c)

    def line(self, pts, w, c):
        self.d.line(self.px(pts), fill=c, width=max(1, round(w * self.k)), joint="curve")

    def disc(self, x, y, r, c):
        self.d.ellipse([(q) * self.k for q in (x - r, y - r, x + r, y + r)], fill=c)

    def arc(self, x, y, r, a, b, w, c):
        self.d.arc([(q) * self.k for q in (x - r, y - r, x + r, y + r)], a, b, fill=c, width=round(w * self.k))

    def text(self, s, x, y, cap, c, spec="Helvetica", wide=None, turn=0):
        """`cap` = height of the capitals, x and y the top left corner of the ink, `wide` its width."""
        px = cap * self.k / 0.72
        t = art.text(s, spec, px, c[:3], 0)
        if wide:
            t = t.resize((max(1, round(wide * self.k)), t.height), art.Image.LANCZOS)
        if turn:
            t = t.rotate(turn, expand=True)
        self.im.paste(t, (round(x * self.k), round(y * self.k)), t)

    def bars(self, x, y, w, h, c, seed=1, unit=0.25):
        s, q = seed * 7919 + 13, 0.0
        while q < w - unit * 3:
            s = (s * 1103515245 + 12345) & 0x7FFFFFFF
            b = unit * (1 + (s >> 16) % 3)
            self.rect(x + q, y, b, h, c)
            q += b + unit * (1 + (s >> 20) % 3)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)


INK = (24, 24, 26)


def rating():
    """112 x 21.5 mm; places from the manual's picture of the plate, page 26."""
    s = Sheet(112, 21.5, 15.8, (206, 208, 212))
    u = 112 / 1457

    def t(txt, x, y, cap, w=None, spec="Helvetica"):
        s.text(txt, (x - 96) * u, (y - 48) * u, cap, INK, spec, w and w * u)

    t("SIMATIC IPC427C", 162, 64, 2.35, 373)
    s.bars((160 - 96) * u, (115 - 48) * u, 608 * u, 44 * u, INK, 3, 0.26)
    t("6ES7647-7BXXX-XXXX", 160, 168, 1.8, 388)
    s.bars((160 - 96) * u, (212 - 48) * u, 392 * u, 44 * u, INK, 5, 0.26)
    t("S VPXYZ00000", 162, 266, 1.8, 250)
    k = art.Image.new("RGBA", (round(18.5 * s.k), round(4.6 * s.k)), (0, 0, 0, 0))
    simatic_print.siemens(art.ImageDraw.Draw(k), (-1.9 * s.k * 0.7, -1.55 * s.k * 0.7), s.k * 0.7, (*INK, 255))
    k = k.crop(k.getbbox()).resize((round(195 * u * s.k), round(32 * u * s.k)), art.Image.LANCZOS).rotate(90, expand=True)
    s.im.paste(k, (round(8 * u * s.k), round(34 * u * s.k)), k)
    # CE
    for cx, bar in ((838, 0), (900, 1)):
        x, y = (cx - 96) * u, (132 - 48) * u
        s.arc(x, y, 34 * u, 92, 268, 0.75, INK)
        if bar:
            s.rect(x - 34 * u, y - 0.33, 28 * u, 0.7, INK)
    # table
    xs, ys = (596, 651, 715, 781, 831, 898), (178, 228, 264, 296)
    for x in xs:
        s.line([((x - 96) * u, (178 - 48) * u), ((x - 96) * u, (296 - 48) * u)], 0.22, INK)
    for y in ys:
        s.line([((596 - 96) * u, (y - 48) * u), ((898 - 96) * u, (y - 48) * u)], 0.22, INK)
    for row, y in ((("MOD", "MECH", "GRBG", "SV", "PVs"), 197), (("VERS", "01", "01", "C1", "D1"), 239), (("ABEND",), 275)):
        for txt, a, b in zip(row, xs, xs[1:], strict=False):
            w = min(len(txt) * 13, b - a - 10)
            t(txt, (a + b - w) / 2, y, 1.1, w)
    t("Service & Support:", 916, 62, 0.95, 178, "Helvetica:bold")
    t("www.siemens.com/asis", 916, 90, 0.95, 216, "Helvetica:bold")
    # C-tick, warning triangle, UL
    x, y = (1040 - 96) * u, (138 - 48) * u
    s.disc(x, y, 1.75, INK)
    s.arc(x, y, 1.05, 40, 320, 0.4, (206, 208, 212))
    s.line([(x - 0.5, y - 0.1), (x + 0.1, y + 0.6), (x + 1.5, y - 1.1)], 0.42, (206, 208, 212))
    t("N117", 1018, 163, 0.85, 48)
    x = (1097 - 96) * u
    s.line([(x - 1.6, y + 1.7), (x, y - 1.3), (x + 1.6, y + 1.7), (x - 1.6, y + 1.7)], 0.16, INK)
    s.line([(x, y - 0.3), (x, y + 0.75)], 0.2, INK)
    s.disc(x, y + 1.2, 0.14, INK)
    x, y = (966 - 96) * u, (192 - 48) * u
    s.arc(x, y, 2.35, 0, 360, 0.36, INK)
    s.text("U", x - 1.45, y - 1.35, 1.7, INK, "Helvetica:bold")
    s.text("L", x + 0.25, y - 0.4, 1.7, INK, "Helvetica:bold")
    t("c", 917, 194, 1.6, 15, "Helvetica:bold")
    t("US LISTED", 1006, 191, 1.45, 110, "Helvetica:bold")
    for i, txt in enumerate(("I.T.E. 60E9", "IND.CONT.EQ.", "69B1")):
        t(txt, 1007, 218 + 19 * i, 0.85, (80, 112, 36)[i])
    t("Made in Germany", 920, 278, 1.3, 200)
    fcc = ("This device complies with Part 15 of the FCC", "Rules. Operation is subject to the following", "two conditions: (1) this device may not cause",
           "harmful interference, and (2) this device must", "accept any interference received, including", "interference that may cause undesired", "operation.", "",
           "This Class B digital apparatus complies with", "Canadian ICES-003. Cet appareil", "numérique de la classe B est conforme à la", "norme NMB-003 du Canada.")  # fmt: skip
    for i, (txt, w) in enumerate(zip(fcc, (362, 350, 370, 370, 346, 312, 78, 0, 360, 262, 344, 222), strict=True)):
        if txt:
            t(txt, 1147, 62 + 20.2 * i - (6 if i > 7 else 0), 0.82, w, "Helvetica:bold")
    return s.done()


def hot():
    """Hot-surface triangle, point up."""
    s = Sheet(9, 8, 20, (0, 0, 0, 0))
    s.poly([(4.5, 0.1), (8.9, 7.8), (0.1, 7.8)], INK)
    s.poly([(4.5, 1.1), (8.05, 7.3), (0.95, 7.3)], (247, 205, 30))
    s.line([(2.4, 6.5), (6.6, 6.5)], 0.42, INK)
    for x in (3.1, 4.5, 5.9):
        s.line([(x + 0.35 * math.sin(i * 0.8), 5.8 - i * 0.22) for i in range(11 if x == 4.5 else 8)], 0.4, INK)
    return s.done()


def earth():
    s = Sheet(10, 10, 24, (0, 0, 0, 0))
    c = (58, 64, 66, 235)
    s.arc(5, 5, 4.6, 0, 360, 0.3, c)
    for w, y in ((5.4, 5.6), (3.4, 6.8), (1.4, 8.0)):
        s.line([(5 - w / 2, y), (5 + w / 2, y)], 0.28, c)
    s.line([(5, 1.7), (5, 5.6)], 0.28, c)
    return s.done()


def switch():
    s = Sheet(7.6, 15, 20, (27, 27, 30))
    w = (222, 224, 226)
    s.arc(4.3, 4.3, 1.75, 42, 318, 0.42, w)
    s.line([(4.3, 4.3), (6.1, 4.3)], 0.42, w)
    s.line([(2.3, 9.4), (6.0, 9.4)], 0.5, w)
    return s.done()


def dvi():
    """Contact face 24.2 x 8: cream block with 3 x 8 square holes and the analogue cross."""
    s = Sheet(24.2, 8, 24, (207, 198, 164))
    for j in range(3):
        for i in range(8):
            x, y = 2.55 + i * 1.905, 2.1 + j * 1.905
            s.rect(x - 0.78, y - 0.78, 1.56, 1.56, (228, 220, 190))
            s.rect(x - 0.68, y - 0.68, 1.36, 1.36, (24, 19, 16))
            s.rect(x - 0.05, y - 0.05, 0.4, 0.4, (84, 58, 38))
    x, y = 20.1, 4.0
    s.rect(x - 2.25, y - 0.18, 4.4, 0.36, (34, 25, 22))
    s.rect(x - 0.18, y - 2.3, 0.36, 4.6, (34, 25, 22))
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.rect(x + sx * 1.25 - 0.45, y + sy * 1.15 - 0.45, 0.9, 0.9, (36, 26, 23))
    return s.done()


def sodimm():
    """Memory module 67.6 x 30 with a plain label: no maker's mark."""
    s = Sheet(67.6, 30, 10, (30, 122, 74))
    for y in (2.2, 21.6):
        for i in range(26):
            s.rect(4 + i * 2.35, y, 1.1, 0.7, (150, 120, 88))
    s.rect(7, 6, 54, 14.5, (28, 30, 32))
    s.rect(9, 6.6, 50, 12.6, (228, 230, 230), 1)
    for i, w in enumerate((36, 32, 27, 21)):
        s.text(("1GB DDR3 SDRAM SO-DIMM", "MEMORY MODULE 204 PIN", "1GB 1RX8 PC3-8500S", "UNBUFFERED")[i], 19, 7.6 + 1.9 * i, 1.0, (40, 42, 44), wide=w)
    s.bars(12, 15.6, 44, 2.9, (30, 30, 32), 9, 0.2)
    for i in range(50):
        s.rect(1.5 + i * 1.3, 27.4, 0.8, 2.6, (205, 164, 84))
    return s.done()


def psu():
    """Label of the power supply, 80 x 18, without its order and serial numbers."""
    s = Sheet(80, 18, 9, (216, 217, 221))
    k = art.Image.new("RGBA", (round(18 * s.k), round(4 * s.k)), (0, 0, 0, 0))
    simatic_print.siemens(art.ImageDraw.Draw(k), (-1.9 * s.k * 0.7, -1.55 * s.k * 0.7), s.k * 0.7, (*INK, 255))
    s.im.paste(k, (round(2 * s.k), round(1.4 * s.k)), k)
    for i, txt in enumerate(("Modular Power Supply", "Modulbau-Stromversorgung", "P/N: XXXXXXXXXXXX")):
        s.text(txt, 2, 6.4 + 3 * i, 1.4, INK, "Helvetica:bold" if i == 0 else "Helvetica")
    s.arc(40, 8, 2.2, 92, 268, 0.6, INK)
    s.arc(44, 8, 2.2, 92, 268, 0.6, INK)
    s.rect(42, 7.7, 1.7, 0.6, INK)
    s.line([(50, 2), (50, 16.5)], 0.16, INK)
    s.text("INPUT(S):", 51.5, 2.2, 1.2, INK)
    s.text("DC 24V", 51.5, 5, 1.2, INK)
    s.line([(65, 2), (65, 16.5)], 0.16, INK)
    s.text("OUTPUT(S):", 66.5, 2.2, 1.2, INK)
    for i, txt in enumerate(("+3V3", "+5V", "+12V", "-12V")):
        s.text(txt, 66.5, 4.8 + 2.5 * i, 1.2, INK)
    return s.done()


def tested():
    """Yellow test sticker on the can of the first network socket."""
    s = Sheet(17.2, 5.6, 14, (231, 181, 30))
    s.text("SIEMENS/TESTED", 0.8, 2.2, 2.4, INK, "Helvetica:bold", 15.6)
    return s.done()


def bluetag():
    """Blue test sticker on the can of the second network socket."""
    s = Sheet(13, 6.6, 14, (47, 127, 208))
    s.text("SIEMENS", 1.2, 3.6, 2.0, (236, 242, 248), "Helvetica:bold", 10.6)
    return s.done()


def usbcan():
    """Top of the USB sockets' can: dark grey with a date code."""
    s = Sheet(35.2, 14.2, 14, (66, 64, 62))
    s.text("A84", 24.0, 3.9, 1.5, (28, 27, 27), "Helvetica", 3.0)
    return s.done()


def cell():
    """Wrap of the backup battery, 16.8 round the cell x 16.6 along it."""
    s = Sheet(16.8, 16.6, 18, hexa(SWATCH["teal"]))
    w = (226, 240, 234)
    for i, (txt, wide) in enumerate((("Warning", 6.4), ("Risk of fire,", 8.6), ("explosion or burn.", 13.2), ("Do not recharge,", 12.2), ("disassemble,", 9.4),
                                     ("heat above 100°C", 13.4), ("or incinerate.", 9.8))):  # fmt: skip
        s.text(txt, 1.4, 1.2 + 2.1 * i, 1.3, w, "Helvetica:bold" if i == 0 else "Helvetica", wide)
    return s.done()


def hdd():
    """Label of the 2.5 inch disk, 76 x 56: neutral, without a maker, a model or a serial number."""
    s = Sheet(76, 56, 10, (150, 152, 152))
    s.rect(0, 0, 76, 56, (222, 224, 226), 2.5)
    s.text("HARD DISK DRIVE", 3, 3.5, 3.0, INK, "Helvetica:bold", 30)
    for i, (txt, w) in enumerate((("2.5 INCH  SERIAL ATA", 24), ("CAPACITY  80 GB", 19), ("5V DC  0.6A", 14), ("P/N  XXXXXXXXXX", 20))):
        s.text(txt, 3, 9 + 2.4 * i, 1.3, INK, "Helvetica", w)
    s.bars(3, 20, 32, 6, INK, 11, 0.22)
    s.bars(3, 28, 24, 4, INK, 17, 0.22)
    s.arc(41, 7, 2.4, 92, 268, 0.6, INK)
    s.arc(46, 7, 2.4, 92, 268, 0.6, INK)
    s.rect(44, 6.7, 1.7, 0.6, INK)
    s.disc(53, 7, 2.2, INK)
    s.disc(53, 7, 1.4, (222, 224, 226))
    s.rect(58, 4.6, 7, 5, INK, 0.6)
    s.text("SATA", 59, 6.2, 1.6, (222, 224, 226), "Helvetica:bold", 5)
    for i in range(9):
        s.rect(40, 13 + 1.5 * i, (30, 28, 31, 27, 30, 29, 31, 26, 17)[i], 0.45, (120, 122, 124))
    s.line([(41, 34), (44, 28.6), (47, 34), (41, 34)], 0.35, INK)
    s.line([(44, 30.6), (44, 32.4)], 0.4, INK)
    s.line([(51, 29), (56, 34)], 0.4, INK)
    s.line([(56, 29), (51, 34)], 0.4, INK)
    s.rect(52, 30, 3, 3.4, INK)
    s.text("DO NOT COVER THE BREATHER HOLE", 3, 50, 1.2, INK, "Helvetica", 34)
    return s.done()


def chip(w, h, lines=(), mark=True):
    s = Sheet(w, h, 14, (47, 47, 50))
    if mark:
        s.disc(w * 0.12, h * 0.12, w * 0.035, (30, 30, 32))
    for i, txt in enumerate(lines):
        s.text(txt, w * 0.16, h * (0.3 + 0.17 * i), h * 0.09, (140, 140, 142))
    return s.done()


def board(w, h, seed, busy, mask=(27, 66, 44)):
    """Solder mask with tracks, vias and the small chip parts that need no geometry."""
    import random

    r = random.Random(seed)
    s = Sheet(w, h, 8, mask)
    for _ in range(int(w * h / 26)):
        x, y = r.uniform(0, w), r.uniform(0, h)
        c = r.choice(((35, 82, 54), (22, 56, 37), (33, 77, 50)))
        a = r.choice((0, 1, 1, 2))
        n, ln = r.randint(1, 6), r.uniform(3, 14)
        for i in range(n):
            o = i * 0.55
            q = {0: [(x, y + o), (x + ln, y + o)], 1: [(x + o, y), (x + o, y + ln)], 2: [(x + o, y), (x + o + 2, y + 2), (x + o + 2, y + ln)]}[a]
            s.line(q, 0.2, c)
    for _ in range(int(w * h / 9)):
        x, y = r.uniform(1, w - 1), r.uniform(1, h - 1)
        s.disc(x, y, 0.28, (92, 128, 92))
    for _ in range(int(w * h / 60 * busy)):
        x, y = r.uniform(2, w - 2), r.uniform(2, h - 2)
        for i in range(r.randint(1, 5)):
            up = r.random() < 0.5
            a, b = (0.5, 1.0) if up else (1.0, 0.5)
            q = x + i * 1.1, y
            s.rect(*q, a, b, (188, 188, 180))
            body = r.choice(((38, 36, 36), (150, 118, 84), (118, 92, 70)))
            s.rect(q[0] + (0 if up else 0.25), q[1] + (0.25 if up else 0), a if up else 0.5, 0.5 if up else b, body)
    return s.done()


def zinc(path, size=1024, seed=12):
    """Tile of bright zinc-plated steel: a fine even sparkle, faint rolling lines."""
    import numpy as np

    rng = np.random.default_rng(seed)

    def noise(lo, hi, power, stretch=1.0):
        f = np.fft.fft2(rng.standard_normal((size, size)))
        kx, ky = np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size)
        k = np.hypot(kx * stretch, ky)
        f *= ((k >= lo) & (k <= hi)) / np.maximum(k, 1) ** power
        n = np.fft.ifft2(f).real
        return n / n.std()

    v = 0.9 + 0.022 * noise(4, 40, 1.0) + 0.03 * noise(90, 330, 0.2) + 0.008 * noise(40, 300, 0.3, 12)
    g = np.clip(v, 0.7, 1)
    art.Image.fromarray((np.dstack([g * 0.992, g, g * 1.0]) * 255).astype("uint8")).save(path)


def artwork(a):
    simatic_print.cover(f"{a}/si_cover.png")
    zinc(f"{a}/si_zinc.png")
    out = {}
    at = art.Atlas(4096, 1792, (40, 42, 44, 255), 6)
    pics = {
        "main": board(171, 124, 5, 1.0), "psub": board(73, 122, 8, 0.4, (19, 46, 32)), "rating": rating(), "sodimm": sodimm(), "psu": psu(),
        "dvi": dvi(), "tested": tested(), "switch": switch(), "bridge": chip(28, 28), "chip_a": chip(10, 9), "chip_b": chip(8, 8),
        "bluetag": bluetag(), "usbcan": usbcan(), "cell": cell(), "hdd": hdd(),
    }  # fmt: skip
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = [at.add(im.convert("RGBA")), 0, 0]
    out["swatch"] = {}
    for n, c in ({k: hexa(v) for k, v in SWATCH.items()} | {k: v for k, v in bits.PATCHES.items() if k not in SWATCH}).items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), (*c, 255)))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    at.im.convert("RGB").save(f"{a}/si_print.png")
    dt = art.Atlas(1024, 512)
    batt = Sheet(9, 2.2, 24, (0, 0, 0, 0))
    batt.text("BATT.", 0.3, 0.3, 1.5, (70, 78, 86), "Helvetica", 8.2)
    b = batt.done()
    b.putalpha(b.getchannel("A").point(lambda v: v * 5 // 10))
    for n, im in {"hot": hot(), "earth": earth(), "batt": b}.items():
        out[n] = [dt.add(im), 0, 0]
    dt.im.save(f"{a}/si_decals.png")
    return out
