"""Printed matter of the Spectravideo SVI-728, its aerial switch box and power supply (Pillow only; no photo is used).
Outlines were read off squared-up photos; sizes and sources: svi728.sources.md."""

import math

import art

U = 19.05
KEY_TOP = (6.9, 7.6)  # how much narrower a keytop is than its pitch
SIDE, GREY, CREAM = (144, 143, 133), (172, 170, 157), (205, 201, 186)  # skirts; tops of function keys; tops of character keys
INK, DARK, STEEL = (38, 38, 42), (17, 17, 20), (190, 193, 197)
KPPM, PPM = 15.0, 20.0
# plain small parts sample a flat patch of the decal atlas each: fewer draws
SWATCH = {"void": "#060607", "black": "#17171a", "soft": "#222225", "socket": "#1b1b1e", "rubber": "#1d1e20", "steel": "#b3b5b5", "nickel": "#cfcdc6", "tin": "#93948f",
          "gold": "#b99a55", "white": "#dcdbd5", "ledred": "#54262a", "keyside": "#908f85", "keyplate": "#a9a799", "creamy": "#d3cfc2", "lead": "#18181a", "shield": "#d6d6d2", "olive": "#a8a585", "shade": "#a09885"}  # fmt: skip


def ink(s, cap, color, k, width=None, font="Nimbus Sans", gap=0.0):
    """Text with capitals `cap` mm high at k pixels a mm, cropped to its ink; `width` mm squeezes it, `gap` spaces it (in cap heights).
    Returns the picture and how far its lower edge lies under the base line (mm)."""
    ss = 3
    f = art.font(font, 200)
    f = art.font(font, 200 * cap * k * ss / -f.getbbox("H", anchor="ls")[1])
    pad = 2 * cap * k * ss
    im = art.Image.new("L", (round(sum(f.getlength(c) + gap * cap * k * ss for c in s) + 2 * pad), round(1.5 * pad)), 0)
    d, x = art.ImageDraw.Draw(im), pad
    for c in s if gap else [s]:
        d.text((x, pad), c, font=f, fill=255, anchor="ls")
        x += f.getlength(c) + gap * cap * k * ss
    b = im.getbbox()
    im = im.crop(b)
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    return tinted(im, color), (b[3] - pad) / (k * ss)


def tinted(mask, color):
    out = art.Image.new("RGBA", mask.size, (*color, 0))
    out.putalpha(mask)
    return out


class Pen:
    """Mask of w x h units drawn with y down; `soft` rounds every corner."""

    def __init__(self, w, h, px):
        self.k = 4 * px / w
        self.im = art.Image.new("L", (round(w * self.k), round(h * self.k)), 0)
        self.d = art.ImageDraw.Draw(self.im)

    def poly(self, *p, on=255):
        self.d.polygon([(x * self.k, y * self.k) for x, y in p], fill=on)

    def bar(self, x0, y0, x1, y1, r=0, on=255, corners=None):
        """Rectangle; `corners`: which are round, clockwise from the upper left."""
        r, p = min(r, (x1 - x0) / 2, (y1 - y0) / 2), []
        for i, (cx, cy) in enumerate(((x0 + r, y0 + r), (x1 - r, y0 + r), (x1 - r, y1 - r), (x0 + r, y1 - r))):
            if r and (corners is None or corners[i]):
                p += [(cx - r * math.cos(a), cy - r * math.sin(a)) for a in (math.pi / 2 * (i + j / 12) for j in range(13))]
            else:
                p.append(((x0, y0), (x1, y0), (x1, y1), (x0, y1))[i])
        self.poly(*p, on=on)

    def line(self, *p, w, on=255):
        q = [(x * self.k, y * self.k) for x, y in p]
        self.d.line(q, fill=on, width=max(1, round(w * self.k)), joint="curve")

    def done(self, color, soft=0.0):
        im = self.im
        if soft:
            from PIL import ImageFilter

            m = round(4 * soft * self.k)
            wide = art.Image.new("L", (im.width + 2 * m, im.height + 2 * m), 0)
            wide.paste(im, (m, m))
            im = wide.filter(ImageFilter.GaussianBlur(soft * self.k)).point(lambda v: min(255, max(0, (v - 128) * 9 + 128)))
            im = im.crop((m, m, im.width - m, im.height - m))
        return tinted(im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS), color)


# --- marks: traced from the badge, the rating plate and the carton -----------------------------


def svi(width, color, k, soft=6.0):
    """The three letters; frame 640 x 315 units as on the rating plate."""
    p = Pen(640, 315, width * k)
    # S: two half rings joined by their common bar
    p.bar(0, 0, 220, 190, 95, corners=(True, False, False, True))
    p.bar(50, 115, 270, 303, 94, corners=(False, True, True, False))
    p.bar(78, 77, 300, 115, 19, 0, corners=(True, False, False, True))
    p.bar(-20, 190, 193, 225, 17, 0, corners=(False, True, True, False))
    p.bar(-20, 190, 14, 330, 0, 0)
    p.bar(14, 225, 170, 303)
    p.poly((190, -5), (330, -5), (330, 125), (243, 125), on=0)  # the end of its top bar runs along the V
    # clear what the last cut took from the lower half ring
    p.poly((174, 115), (236, 150), (215, 116))
    p.poly((216, 0), (310, 0), (376, 138), (448, 0), (532, 0), (381, 315))
    p.bar(550, 3, 640, 306)
    return p.done(color, soft)


def number(width, color, k):
    """728 as on the badge; frame 778 x 283 units."""
    p = Pen(778, 283, width * k)
    p.poly((0, 0), (220, 0), (220, 72), (120, 281), (38, 281), (134, 72), (0, 72))
    p.bar(246, 0, 488, 173, 86, corners=(False, True, True, False))
    p.bar(246, 72, 412, 104, 16, 0, corners=(False, True, True, False))
    p.bar(243, 104, 400, 281, 80, corners=(True, False, False, False))
    p.bar(311, 173, 520, 209, 16, 0, corners=(True, False, False, False))
    p.bar(330, 104, 400, 173)
    p.bar(243, 209, 493, 281)
    p.bar(526, 0, 768, 145, 68)
    p.bar(520, 128, 778, 283, 72)
    p.bar(595, 72, 698, 105, 16, 0)
    p.bar(598, 174, 703, 211, 17, 0)
    return p.done(color, 2.0)


def handel(words, cap, width, color, k):
    """HOME COMPUTER in the badge's round-shouldered letters, drawn with a pen; a letter is 100 high."""
    t, wide = 18, {"H": 86, "O": 98, "M": 104, "E": 78, "C": 88, "P": 82, "U": 88, "T": 78, "R": 86, " ": 60}
    total = sum(wide[c] + 9 for c in words) - 9
    p = Pen(total, 100, width * k)
    x = 0
    for c in words:
        w = wide[c]
        if c == "H":
            p.bar(x, 0, x + t, 100)
            p.bar(x + w - t, 0, x + w, 100)
            p.bar(x, 40, x + w, 40 + t)
        elif c in "OCEU":
            p.bar(x, 0 if c != "U" else -60, x + w + (40 if c in "CE" else 0), 100, 44)
            p.bar(x + t, t if c != "U" else -60, x + w - (t if c in "OU" else -60), 100 - t, 24, 0)
            if c in "CE":
                p.bar(x + w, -5, x + w + 60, 105, 0, 0)
            if c == "E":
                p.bar(x + t - 4, 40, x + w - 6, 40 + t - 2)
        elif c == "M":
            p.poly((x, 100), (x, 0), (x + 27, 0), (x + w / 2, 66), (x + w - 27, 0), (x + w, 0), (x + w, 100), (x + w - t, 100), (x + w - t, 34), (x + w / 2 + 9, 98),
                   (x + w / 2 - 9, 98), (x + t, 34), (x + t, 100))  # fmt: skip
        elif c == "T":
            p.bar(x, 0, x + w, t)
            p.bar(x + (w - t) / 2, 0, x + (w + t) / 2, 100)
        elif c in "PR":
            p.bar(x, 0, x + w, 66, 32, corners=(False, True, True, False))
            p.bar(x + t, t, x + w - t, 66 - t, 12, 0, corners=(False, True, True, False))
            p.bar(x, 0, x + t, 100)
            if c == "R":
                p.poly((x + 40, 60), (x + 64, 60), (x + w + 2, 100), (x + w - 24, 100))
        x += w + 9
    im = p.done(color, 1.6)
    return im.resize((round(width * k), round(cap * k)), art.Image.LANCZOS)


def sheet(w, h, color, k=PPM, r=0.0):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*color, 0 if r else 255))
    if r:
        art.ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r * k, fill=(*color, 255))
    return im


def put(im, pic, x, y, k=PPM, mid=False):
    """Upper left corner (or upper middle) in mm."""
    im.alpha_composite(pic, (max(0, round(x * k) - (pic.width // 2 if mid else 0)), max(0, round(y * k))))


def badge():
    """90 x 17 mm plate: black, with a grey field."""
    k = 22.0
    im = sheet(90, 17, DARK, k)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((32.9 * k, 1.5 * k, 87.6 * k, 15.5 * k), 0.5 * k, fill=(116, 119, 126, 255))
    put(im, svi(22.4, (206, 206, 210), k, 11.0), 2.3, 1.35, k)
    pic, _ = ink("SPECTRAVIDEO", 1.95, (222, 224, 230), k, 21.8, "Nimbus Sans:bold")
    put(im, pic, 2.5, 13.25, k)
    put(im, number(20.4, (28, 28, 32), k), 36.1, 4.75, k)
    put(im, handel("HOME", 3.2, 12.7, (28, 28, 32), k), 59.0, 5.25, k)
    put(im, handel("COMPUTER", 3.2, 25.6, (28, 28, 32), k), 58.8, 9.35, k)
    return im


def msx():
    """15.8 x 6.6 mm, white on blue; the letters are one ribbon from the M to the X."""
    k = 40.0
    p = Pen(1422, 594, 15.8 * k)
    p.poly((133, 492), (222, 94), (320, 94), (380, 250), (424, 94), (512, 94), (590, 388), (590, 492), (530, 492), (458, 335), (417, 492), (325, 492), (272, 330), (236, 492))
    p.bar(588, 94, 790, 345, 122, corners=(True, False, False, True))
    p.bar(684, 188, 1000, 245, 26, 0, corners=(True, False, False, True))
    p.bar(700, 245, 915, 492, 122, corners=(False, True, True, False))
    p.bar(588, 345, 812, 388, 20, 0, corners=(False, True, True, False))
    p.poly((588, 345), (588, 250), (650, 345), on=0)
    p.bar(588, 94, 790, 345, 122, corners=(True, False, False, True))
    p.bar(684, 188, 880, 245, 26, 0, corners=(True, False, False, True))
    p.bar(560, 388, 800, 492)
    p.bar(780, 94, 990, 188)
    p.poly((958, 188), (975, 94), (1005, 94), (1092, 208), (1295, 492), (1185, 492))
    p.poly((1158, 100), (1275, 100), (1035, 492), (925, 492))
    im = sheet(15.8, 6.6, (24, 116, 176), k)
    put(im, p.done((236, 236, 232)), 0, 0, k)
    return im


def rating():
    """50.5 x 40 mm plate under the case, without the serial number."""
    k = PPM
    im = sheet(50.5, 40, (176, 178, 180), k, 0.8)
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.2 * k, 1.5 * k, 48.6 * k, 39.0 * k), outline=(20, 20, 22, 255), width=round(0.35 * k))
    d.rectangle((1.2 * k, 1.5 * k, 48.6 * k, 14.9 * k), fill=(20, 20, 22, 255))
    put(im, svi(21.3, (184, 186, 188), k, 2.0), 14.6, 3.15, k)
    for s, cap, w, y in (("MODEL NO SVI·728", 2.55, 34.8, 15.75), ("PROGRAM & DATA CONTENTS", 1.6, 34.0, 19.7), ("1983 COPYRIGHT BY", 1.6, 23.4, 22.6),
                         ("SPECTRAVIDEO INTERNATIONAL LTD", 1.7, 42.0, 25.35), ("PATENT PENDING", 1.65, 20.0, 28.2), ("MADE IN HONG KONG", 1.6, 23.6, 36.1)):  # fmt: skip
        pic, _ = ink(s, cap, (22, 22, 24), k, w, gap=0.12)
        put(im, pic, 26.9 if s[0] == "1" else 24.9, y, k, True)
    pic, _ = ink("©", 1.7, (22, 22, 24), k)
    put(im, pic, 11.4, 22.0, k)
    return im


def fcc():
    """101.5 x 40.5 mm silver plate."""
    k = 16.0
    im = sheet(101.5, 40.5, (170, 176, 184), k, 1.0)
    d = art.ImageDraw.Draw(im)
    d.rectangle((4.9 * k, 5.0 * k, 96.6 * k, 21.0 * k), outline=(24, 26, 30, 255), width=round(0.25 * k))
    rows = (("FCC ID:", 2.6, 13.3, 7.0, 8.8), ("SPECTRAVIDEO INTERNATIONAL LTD.", 2.6, 70.0, 7.0, 13.0), ("MADE IN HONG KONG", 2.0, 29.8, 7.0, 16.9),
            ("CERTIFIED TO COMPLY WITH THE LIMITS FOR A CLASS B", 2.2, 88.0, 5.1, 24.8), ("COMPUTING DEVICE PURSUANT TO SUBPART J OF PART 15", 2.2, 91.6, 5.1, 28.3),
            ("OF FCC RULES SEE INSTRUCTIONS IF INTERFERENCE TO", 2.2, 88.4, 5.1, 31.9), ("RADIO RECEPTION IS SUSPECTED.", 2.2, 53.0, 5.1, 35.4))  # fmt: skip
    for s, cap, w, x, y in rows:
        pic, _ = ink(s, cap, (84, 88, 96) if s.startswith("MADE") else (30, 32, 38), k, w, gap=0.12)
        put(im, pic, x, y, k)
    return im


def passed():
    """Oval inspection sticker, 13.6 x 9 mm."""
    k = PPM
    im = art.Image.new("RGBA", (round(13.6 * k), round(9 * k)), (206, 206, 150, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((0, 0, im.width - 1, im.height - 1), fill=(206, 206, 150, 255))
    d.ellipse((0.5 * k, 0.5 * k, im.width - 0.5 * k, im.height - 0.5 * k), outline=(50, 52, 30, 255), width=round(0.22 * k))
    for s, w, y in (("Q.C.", 3.6, 1.9), ("PASSED", 9.4, 4.5)):
        put(im, ink(s, 1.8, (40, 42, 26), k, w)[0], 6.8, y, k, True)
    return im


def tested():
    """Oval inspection sticker of the factory, 28.5 x 20.5 mm: red over white."""
    k = PPM
    im = art.Image.new("RGBA", (round(28.5 * k), round(20.5 * k)), (228, 226, 220, 0))
    d = art.ImageDraw.Draw(im)
    box = (0, 0, im.width - 1, im.height - 1)
    d.ellipse(box, fill=(228, 226, 220, 255))
    red = art.Image.new("RGBA", im.size, (206, 44, 30, 255))
    red.putalpha(im.getchannel("A").copy())
    im.paste(red.crop((0, 0, im.width, round(12.4 * k))), (0, 0))
    put(im, ink("P", 7.0, (24, 20, 20), k, 7.4, "Nimbus Sans:bold:italic")[0], 14.6, 3.2, k, True)
    return im


def supply():
    """Type label of the SVI-201 power supply, 50.5 x 51 mm."""
    k, dark, silver = 15.0, (26, 26, 28), (196, 194, 184)
    im = sheet(50.5, 51, silver, k)
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.75 * k, 25 * k, 48.75 * k, 49.5 * k), fill=(*dark, 255))
    put(im, svi(12.2, dark, k), 25.2, 1.8, k, True)
    put(im, ink("TM", 1.1, dark, k)[0], 32.2, 2.0, k)
    put(im, ink("SPECTRAVIDEO", 0.95, dark, k, 12.0)[0], 25.2, 8.6, k, True)
    for s, w, y in (("MODEL NO.: SVI-201 POWER", 40.0, 11.8), ("SUPPLY FOR SVI-300 SERIES", 41.0, 15.0), ("AND SVI-700 SERIES", 32.0, 18.4), ("COMPUTER SYSTEM", 28.6, 21.6)):
        put(im, ink(s, 2.05, dark, k, w, gap=0.1)[0], 25.2, y - 1.05, k, True)
    rows = (("INPUT", 7.6, "AC 220 50Hz 36W", 20.6), ("OUTPUT", 9.6, "AC 16V 0.8A", 13.7), ("", 0, "AC 9V 1.5A", 13.7), ("CAUTION", 11.6, "INDOOR USE ONLY", 20.0),
            ("WARNING", 12.0, "SHOCK HAZARD", 17.2), ("", 0, "DO NOT OPEN", 22.0))  # fmt: skip
    for (a, wa, b, wb), y in zip(rows, (28.2, 31.9, 35.5, 39.5, 43.1, 47.0), strict=True):
        if a:
            put(im, ink(a, 1.85, silver, k, wa, "Nimbus Sans:bold")[0], 6.2, y - 0.92, k)
        for dy in (-0.75, 0.55):
            d.ellipse((19.4 * k, (y + dy) * k, 19.8 * k, (y + dy + 0.4) * k), fill=(*silver, 255))
        put(im, ink(b, 1.85, silver, k, wb, "Nimbus Sans:bold" if b[0] == "D" else "Nimbus Sans")[0], 21.0, y - 0.92, k)
    return im


def moulded(s, cap, width, k=16.0, font="Nimbus Sans:bold", gap=0.0):
    """Raised lettering in the cream plastic: each letter as a lit upper and a shaded lower edge."""
    from PIL import ImageChops, ImageFilter

    pic, _ = ink(s, cap, (0, 0, 0), k, width, font, gap)
    m = art.Image.new("L", (pic.width + 10, pic.height + 10), 0)
    m.paste(pic.getchannel("A"), (5, 5))
    d = max(1, round(0.11 * k))
    soft = m.filter(ImageFilter.GaussianBlur(0.05 * k))
    lit = ImageChops.subtract(soft, ImageChops.offset(soft, d, d))
    dark = ImageChops.subtract(ImageChops.offset(soft, d, d), soft)
    a = tinted(dark.point(lambda v: round(v * 0.62)), (74, 70, 60))
    return art.Image.alpha_composite(a, tinted(lit.point(lambda v: round(v * 0.8)), (246, 243, 234))), pic.width / k


def switchbox():
    """Printed top of the aerial switch box, 76 x 31 mm: white line drawings on black."""
    k = 16.0
    w, h, ivory = 74.0, 29.0, (222, 218, 200)
    im = sheet(w, h, (19, 19, 21), k)
    p = Pen(w, h, w * k)
    for i in range(6):  # aerial
        p.line((5.2 + i * 1.6, 6.0), (7.4 + i * 1.6, 2.9), w=0.22)
    p.line((4.6, 5.0), (15.6, 4.2), w=0.25)
    p.line((9.2, 4.6), (9.7, 8.0), w=0.3)
    p.poly((40.6, 4.0), (43.2, 4.0), (41.9, 1.6))  # to TV
    p.bar(33.2, 5.0, 41.6, 9.8, 0.3)
    p.bar(34.0, 5.7, 39.0, 9.1, 0.4, 0)
    for i in range(4):
        p.bar(39.8, 5.8 + i * 0.95, 41.0, 6.2 + i * 0.95, 0, 0)
    p.poly((19.0, 11.9), (19.0, 14.7), (16.4, 13.3))
    p.poly((53.2, 12.3), (53.2, 15.1), (55.8, 13.7))
    # the computer, seen from the front corner
    p.poly((50.6, 6.6), (53.0, 3.4), (69.4, 4.4), (71.0, 7.6), (71.0, 9.6), (50.4, 8.8))
    p.line((50.6, 6.6), (71.0, 7.7), w=0.2, on=0)
    p.line((53.4, 7.9), (70.0, 8.7), w=0.35, on=0)
    p.bar(63.8, 8.1, 68.6, 9.7, 0.2, 0)
    p.bar(64.1, 8.4, 68.3, 9.4, 0.2)
    p.line((61.4, 4.0), (60.2, 7.0), w=0.2, on=0)
    p.line((63.0, 5.4), (68.6, 5.8), w=0.45, on=0)
    for i in range(8):
        p.line((52.2 + i * 0.95, 5.9), (52.0 + i * 0.95, 6.5), w=0.3, on=0)
    p.bar(53.4, 2.7, 55.2, 4.6, 0.8)
    p.line((53.4, 4.1), (55.4, 4.2), w=0.2, on=0)
    im.alpha_composite(p.done(ivory))
    put(im, ink("ANTENNA", 2.3, ivory, k, 13.0, "Nimbus Sans:bold")[0], 2.6, 12.2, k)
    put(im, ink("TO TV", 2.3, ivory, k, 7.9, "Nimbus Sans:bold")[0], 31.5, 1.6, k)
    put(im, ink("GAME", 2.3, ivory, k, 8.2, "Nimbus Sans:bold")[0], 57.6, 12.7, k)
    return im


# --- keys --------------------------------------------------------------------------------------

X0 = -158.8  # left edge of the key 1; every place along a row is counted from it in key widths
ROWS = {2: (0, "!@#$%^&*()", "1234567890"), 3: (0.5, "QWERTYUIOP", None), 4: (0.75, "ASDFGHJKL", None), 5: (1.25, "ZXCVBNM", None)}
PAD = (("7", "8", "9", "*"), ("4", "5", "6", "+"), ("1", "2", "3", "-"), ("0", ",", ".", "ENT"))


def keys():
    """(name, row 1 to 6 from the rear, left edge and width in key widths, cream top) of all 90 keys."""
    out = [(f"F{i + 1}", 1, -1.16 if not i else 0.5 + 1.75 * (i - 1), 1.66 if not i else 1.75, False) for i in range(5)]
    out += [("STOP", 1, 8.25, 1, False), ("BAR", 1, 10, 1, True), ("DEAD", 1, 11, 1, True), ("DEL", 1, 12, 1, False)]
    out += [("ESC", 2, -1, 1, False)]
    for r, (x, a, b) in ROWS.items():
        out += [(c + (b[i] if b else ""), r, x + i, 1, True) for i, c in enumerate(a)]
    out += [("_-", 2, 10, 1, True), ("+=", 2, 11, 1, True), ("BS", 2, 12, 1.5, False), ("TAB", 3, -1.2, 1.7, False)]
    out += [("{[", 3, 10.5, 1, True), ("}]", 3, 11.5, 1, True), ("~`", 3, 12.5, 1, True)]
    out += [("CTRL", 4, -0.25, 1, False), (":;", 4, 9.75, 1, True), ("\"'", 4, 10.75, 1, True), ("ENTER", 4, 11.75, 1.75, False)]
    out += [("SHIFT", 5, -0.25, 1.5, False), ("<,", 5, 8.25, 1, True), (">.", 5, 9.25, 1, True), ("?/", 5, 10.25, 1, True), ("SHIFT", 5, 11.25, 1.5, False)]
    out += [("CAPS", 4.5, -1.22, 0.97, False), ("GRAPH", 6, 1.25, 1, False), ("CODE", 6, 2.25, 1, False), ("SPACE", 6, 3.25, 8, True)]
    for r, row in enumerate((("CLS", "up", "INS", "SELECT"), ("left", "down", "right", "/"), *PAD), 1):
        out += [(n, r, 13.875 + i, 1, n.isdigit() or n in ",.") for i, n in enumerate(row)]
    return out


def mark_of(name, w, h):
    """[(picture, x, y of its upper left corner in mm)] on a keytop of w x h mm."""
    k = KPPM
    out = []

    def word(s, cap, width, cy, cx=None, font="Nimbus Sans", gap=0.0):
        pic, _ = ink(s, cap, INK, k, width, font, gap)
        out.append((pic, (w / 2 if cx is None else cx) - pic.width / k / 2, cy - pic.height / k / 2))

    def drawn(fn, dw, dh, cy, cx=None, soft=0.0):
        p = Pen(dw, dh, dw * k)
        fn(p)
        out.append((p.done(INK, soft), (w / 2 if cx is None else cx) - dw / 2, cy - dh / 2))

    m = h / 2
    small = {"STOP": 10.0, "GRAPH": 9.2, "CODE": 9.6, "SELECT": 10.0, "ENTER": 12.4, "ENT": 8.8}
    if name[0] == "F" and name[1:].isdigit():
        i = int(name[1:])
        for a, cy in ((i + 5, 3.35), (i, 8.0)):
            word("F", 3.3, 2.1, cy, 9.0)
            if a == 10:
                word("1", 3.3, None, cy, 15.0)
            word(str(a % 10), 3.3, 1.0 if a == 1 else 2.2, cy, 17.4)
    elif name in small:
        word("ENTER" if name == "ENT" else name, 3.0, small[name], m)
    elif name in ("ESC", "CTRL", "SHIFT"):
        word(name, {"ESC": 3.6}.get(name, 2.9), {"ESC": 8.8, "CTRL": 8.6, "SHIFT": 11.6}[name], m, font="Nimbus Sans Narrow:bold", gap=0.28)
    elif name == "CAPS":
        word("CAPS", 3.0, 9.2, m - 2.35)
        word("LOCK", 3.0, 9.4, m + 2.35)
    elif name in ("CLS", "INS", "DEL"):
        a, b, wa, wb = {"CLS": ("CLS/HM", "COPY", 10.2, 7.2), "INS": ("INS", "PASTE", 4.8, 8.6), "DEL": ("DEL", "CUT", 6.8, 7.2)}[name]
        word(a, 2.9, wa, m - 2.6)
        word(b, 2.9, wb, m + 2.6)
        drawn(lambda p: p.bar(0, 0, 10, 0.32), 10, 0.32, m)
    elif name in ("TAB", "BS"):
        pts = [(0.3, 1.35), (6.2, 1.35), (6.2, 0.35), (9.2, 2.2), (6.2, 4.05), (6.2, 3.05), (0.3, 3.05)]
        pts = pts if name == "TAB" else [(9.5 - x, y) for x, y in pts]
        drawn(lambda p: p.line(*pts, pts[0], pts[1], w=0.36), 9.5, 4.4, m, w / 2 - (0.8 if name == "TAB" else -0.3))
    elif name in ("up", "down", "left", "right"):
        def arrow(p):
            q = [[(0, 0.85), (4.2, 0.85), (4.2, 1.35), (0, 1.35)], [(4.0, 0.2), (6.2, 1.1), (4.0, 2.0)]]
            for s in q:
                if name in ("left", "up"):
                    s = [(6.2 - x, y) for x, y in s]
                p.poly(*(s if name in ("left", "right") else [(y, x) for x, y in s]))

        drawn(arrow, *((6.2, 2.2) if name in ("left", "right") else (2.2, 6.2)), m)
    elif len(name) == 1 and name.isalpha():
        word(name, 5.5, None, m)
    elif name.isdigit():
        word(name, 5.9, 2.0 if name == "1" else 3.5, m, font="Nimbus Sans Narrow:bold" if name == "1" else "Nimbus Sans:bold")
    elif len(name) == 2 and name[1].isdigit():
        wide = {"!": 0.6, "@": 2.9, "#": 2.7, "$": 2.0, "%": 3.0, "^": 2.3, "&": 2.5, "*": 2.3, "(": 0.9, ")": 0.9}
        word(name[0], 2.7, wide[name[0]], 2.7)
        if name[0] == "*":
            out[-1] = (out[-1][0].resize((round(2.3 * k), round(2.3 * k)), art.Image.LANCZOS), w / 2 - 1.15, 1.6)
        word(name[1], 4.6, 1.6 if name[1] == "1" else 2.7, 7.6, font="Nimbus Sans:bold")
    elif name == "BAR":
        drawn(lambda p: (p.bar(0.6, 0, 1.0, 1.1), p.bar(0.6, 1.7, 1.0, 2.8), p.line((0.2, 4.6), (1.9, 8.2), w=0.42)), 2.2, 8.2, m, w / 2 - 0.2)
    elif name == "DEAD":
        def dead(p):
            p.line((1.5, 0.2), (0.7, 1.9), w=0.5)
            p.bar(3.9, 0.7, 4.6, 1.4, 0.35)
            p.bar(5.4, 0.7, 6.1, 1.4, 0.35)
            p.line((0.6, 5.0), (1.5, 6.5), w=0.5)
            p.line((4.0, 6.8), (4.9, 5.0), (5.8, 6.8), w=0.4)

        drawn(dead, 6.4, 7.0, m)
    elif name == "_-":
        drawn(lambda p: (p.bar(0, 0, 4.2, 0.4), p.bar(0.9, 3.8, 3.3, 4.2)), 4.2, 4.2, m)
    elif name in ("{[", "}]"):  # their corners are cut, not round
        def braces(p):
            q = [[(2.3, 0.3), (1.6, 0.3), (1.6, 1.4), (1.0, 1.7), (1.6, 2.0), (1.6, 3.1), (2.3, 3.1)], [(2.6, 4.6), (1.2, 5.3), (1.2, 7.3), (2.6, 8.0)]]
            for s in q:
                p.line(*(s if name == "{[" else [(3.4 - x, y) for x, y in s]), w=0.5)

        drawn(braces, 3.4, 8.3, m)
    elif name in ("*", "+", "-", "/", "+="):
        def sign(p):
            c = 2.3
            if name in "+=-":
                p.bar(0.2, c - 0.24, 4.4, c + 0.24)
            if name[0] == "+":
                p.bar(c - 0.24, 0.2, c + 0.24, 4.4)
            if name == "/":
                p.line((1.3, 4.4), (3.3, 0.2), w=0.45)
            if name == "*":
                for dx, dy in ((2.2, 0), (1.1, 1.9), (1.1, -1.9)):
                    p.line((c - dx, c - dy), (c + dx, c + dy), w=0.42)

        drawn(sign, 4.6, 4.6, m if name != "+=" else 3.1)
        if name == "+=":
            drawn(lambda p: (p.bar(0, 0, 3.6, 0.42), p.bar(0, 1.3, 3.6, 1.72)), 3.6, 1.72, 8.3)
    elif name == ",":
        drawn(lambda p: (p.bar(0.2, 0, 1.6, 1.4, 0.7), p.poly((0.9, 0.7), (1.6, 0.7), (1.1, 2.4), (0.6, 2.4))), 1.8, 2.4, m)
    elif name == ".":
        drawn(lambda p: p.bar(0, 0, 1.5, 1.5, 0.75), 1.5, 1.5, m)
    else:  # two signs one above the other
        a, b = name
        size = {"~": (3.2, 0.9), "`": (1.0, 1.0), ":": (0.7, 2.4), ";": (0.8, 2.9), '"': (1.7, 1.2), "'": (0.6, 1.2), "<": (2.5, 2.3), ">": (2.5, 2.3), ",": (0.8, 1.3), ".": (0.7, 0.7),
                "?": (2.1, 3.0), "/": (2.0, 3.6)}  # fmt: skip
        for c, cy in ((a, 3.1), (b, 8.2)):
            pic, _ = ink(c, 3.3, INK, k, size[c][0], "Nimbus Sans:bold")
            pic = pic.resize((pic.width, round(size[c][1] * k)), art.Image.LANCZOS)
            out.append((pic, w / 2 - pic.width / k / 2, cy - size[c][1] / 2))
    return out


def keycaps(path):
    """Every keytop into one atlas; {"side": texel, "rects": in the order of keys()}."""
    at = art.Atlas(2048, 2048, bg=(*SIDE, 255), pad=5)
    flat = {}
    for c in (SIDE, GREY, CREAM):
        u0, v0, u1, v1 = at.add(art.Image.new("RGB", (20, 20), c))
        flat[c] = ((u0 + u1) / 2, (v0 + v1) / 2) * 2
    rects, k = [], KPPM
    for name, _, _, wide, cream in keys():
        tone = CREAM if cream else GREY
        if name == "SPACE":
            rects.append(flat[CREAM])
            continue
        w, h = wide * U - KEY_TOP[0], U - KEY_TOP[1]
        im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*tone, 255))
        for pic, x, y in mark_of(name, w, h):
            im.alpha_composite(pic, (round(x * k), round(y * k)))
        rects.append(at.add(im))
    at.im.convert("RGB").save(path)
    return {"side": flat[SIDE], "rects": rects}


# --- everything --------------------------------------------------------------------------------


def artwork(a, tv, tvswatch):
    """All artwork; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    out = {"keys": keycaps(f"{a}/svi728_keys.png")}
    pics = dict(tv)
    for n, pic, h in (("badge", badge(), 17), ("msx", msx(), 6.6), ("rating", rating(), 40), ("fcc", fcc(), 40.5), ("passed", passed(), 9), ("tested", tested(), 20.5), ("supply", supply(), 51), ("switchbox", switchbox(), 29)):
        pics[n] = (pic, h)
    pics["power_on"] = (ink("POWER ON", 3.0, INK, PPM, 19.6)[0], 3.0)
    pics["serial"] = (sheet(43.5, 5.2, (178, 180, 184)), 5.2)
    put(pics["serial"][0], ink("SERIAL NO:", 2.0, (34, 34, 40), PPM, 12.6)[0], 1.0, 1.6)
    for n, s, cap, w in (("TV", "TV", 2.6, 4.6), ("AUDIO", "AUDIO", 2.6, 10.8), ("VIDEO", "VIDEO", 2.6, 10.4), ("GND", "GND", 2.6, 7.4), ("POWER", "POWER", 2.7, 12.3), ("ON", "ON", 2.5, 4.9),
                         ("OFF", "OFF", 2.5, 6.6), ("JOYSTICK", "JOYSTICK", 2.6, 16.6), ("J1", "1", 2.6, 1.1), ("J2", "2", 2.6, 2.0), ("EXPANSION", "EXPANSION MODULE INTERFACE", 2.9, 56.0),
                         ("PRINTER", "PRINTER", 2.9, 14.8), ("CASSETTE", "CASSETTE", 2.9, 18.2), ("CH34", "3 — 4", 2.2, 9.0), ("CHANNEL", "CHANNEL", 1.9, 13.0)):  # fmt: skip
        pic, _ = moulded(s, cap, w)
        pics[n] = (pic, pic.height / 16.0)
    at = art.Atlas(4096, 2048)
    out["swatch"] = {}
    for n, c in {**SWATCH, **tvswatch}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/svi728_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    return out
