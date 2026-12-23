"""Printed matter for the inside of the Dell Dimension 8100, second half: sockets, the processor, pressed steel sheets,
labels and modules. `pictures()` goes into the atlas of dim8100_inart.py."""

import random

import art

from machines import dim8100_art as outer
from machines import dim8100_layout as lay
from machines.dim8100_inart import COLOURS, SILK, ZINC, mix, sans

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None


# --- tops of sockets ---------------------------------------------------------------------------


def slot(w, h, body, gap, n, pin, key=None):
    """Card connector from above, standing on end: two rows of contacts beside the slit; `key` = place of the bar across."""
    k = 8
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    W, H = im.size
    d.rectangle([W * 0.41, H * 0.025, W * 0.59, H * 0.975], fill=gap)
    for j in range(n):
        y = H * (0.03 + 0.94 * (j + 0.5) / n)
        for x in (0.26, 0.74):
            d.rectangle([W * x - 0.09 * W, y - 0.22 * H / n, W * x + 0.09 * W, y + 0.22 * H / n], fill=pin)
    if key:
        d.rectangle([W * 0.1, H * key - 0.9 * k, W * 0.9, H * key + 0.9 * k], fill=body)
    return im


def cpu_socket(w=58.5, k=9):
    """423-pin socket from above, the raised lever part at the right."""
    n = round(w * k)
    im = Image.new("RGB", (n, n), COLOURS["ivory"])
    d = ImageDraw.Draw(im)
    x0, y0, p = 6.0 * k, 5.2 * k, 1.27 * k
    for i in range(39):
        for j in range(39):
            if (i + j) % 2 or (10 < i < 29 and 10 < j < 29):
                continue
            x, y = x0 + i * p, y0 + j * p
            d.ellipse([x - 0.45 * k, y - 0.45 * k, x + 0.45 * k, y + 0.45 * k], fill=(104, 96, 78))
    a, b = x0 + 11 * p, x0 + 28 * p
    d.rectangle([a, y0 + 11 * p, b, y0 + 28 * p], fill=(16, 78, 54))
    r = random.Random(423)
    for _ in range(46):
        x, y = r.uniform(a + 8, b - 14), r.uniform(y0 + 11 * p + 8, y0 + 28 * p - 14)
        d.rectangle([x, y, x + 6, y + 12], fill=(188, 190, 184))
        d.rectangle([x + 1, y + 3, x + 5, y + 9], fill=(150, 116, 84))
    return im


def cpu_top(k=11):
    """Pentium 4: green carrier with its pads, heat spreader with the engraving."""
    n = 53 * k
    im = Image.new("RGB", (n, n), (26, 104, 66))
    d = ImageDraw.Draw(im)
    for i in range(39):
        for j in range(39):
            if (i + j) % 2:
                continue
            x, y = (2.4 + i * 1.27) * k, (2.4 + j * 1.27) * k
            gold = 5 < i < 33 and 5 < j < 33
            d.ellipse(
                [x - 0.3 * k, y - 0.3 * k, x + 0.3 * k, y + 0.3 * k], fill=(196, 170, 84) if gold else (152, 178, 160)
            )
    d.rectangle([11 * k, 11 * k, 42 * k, 42 * k], fill=(38, 28, 22))
    d.rounded_rectangle([12 * k, 12 * k, 41 * k, 41 * k], 2 * k, fill=(176, 178, 180))
    for y, s, mm in ((19, "INTEL (M)(C) '00", 2.3), (23.5, "PENTIUM (R) 4", 2.9), (28.5, "1.50GHZ/256/400/1.7V", 2.1)):
        d.text((26.5 * k, y * k), s, font=sans(mm * k), fill=(92, 94, 98), anchor="mm")
    return im


# --- pressed sheets, seen from the open side: right is the front, up is up --------------------


class Sheet:
    def __init__(self, y0, y1, z0, z1, k=4.0, base=ZINC, seed=1):
        self.y1, self.z1, self.k = y1, z1, k
        w, h = round((y1 - y0) * k), round((z1 - z0) * k)
        self.im = Image.new("RGB", (w, h), base)
        self.d, r = ImageDraw.Draw(self.im), random.Random(seed)
        for _ in range(int(w * h / 800)):  # crystals of the zinc
            x, y, n = r.uniform(0, w), r.uniform(0, h), r.uniform(5, 22)
            v = r.randint(-7, 7)
            self.d.ellipse([x, y, x + n, y + n * r.uniform(0.4, 1)], fill=tuple(c + v for c in base))
        self.base, self.light, self.dark = base, mix(base, (255, 255, 255), 0.5), mix(base, (0, 0, 0), 0.32)

    def at(self, y, z):
        return (self.y1 - y) * self.k, (self.z1 - z) * self.k

    def slit(self, y0, y1, z0, z1, dark=(58, 62, 64), r=1.0):
        """Narrow opening or bead between two depths and heights, lit from above."""
        a, b = self.at(y1, z1), self.at(y0, z0)
        self.d.rounded_rectangle([a[0], a[1] + 2, b[0], b[1] + 2], r * self.k, fill=self.light)
        self.d.rounded_rectangle([*a, *b], r * self.k, fill=dark)

    def bead(self, y0, y1, z0, z1, r=1.6):
        a, b = self.at(y1, z1), self.at(y0, z0)
        self.d.rounded_rectangle([a[0] - 2, a[1] - 2, b[0] - 2, b[1] - 2], r * self.k, fill=self.light)
        self.d.rounded_rectangle([a[0] + 2, a[1] + 2, b[0] + 2, b[1] + 2], r * self.k, fill=self.dark)
        self.d.rounded_rectangle([*a, *b], r * self.k, fill=mix(self.base, (255, 255, 255), 0.12))

    def hole(self, y, z, r, ring=0.0):
        x, v = self.at(y, z)
        if ring:
            q = (r + ring) * self.k
            self.d.ellipse([x - q, v - q, x + q, v + q], fill=self.light, outline=self.dark, width=2)
        q = r * self.k
        self.d.ellipse([x - q, v - q, x + q, v + q], fill=(26, 28, 29))

    def word(self, y, z, s, mm, turn=0):
        """Pressed letters: a light and a dark edge."""
        for c, o in ((self.light, -2), (self.dark, 1)):
            t = art.text(s, "Helvetica Neue", mm * 1.35 * self.k, c, 3).rotate(turn, expand=True)
            x, v = self.at(y, z)
            self.im.paste(t, (round(x - t.width / 2 + o), round(v - t.height / 2 + o)), t)


def psu_plate():
    """Cover of the power supply, from the straight photo TORI-05 (its pixels at 1450 wide)."""
    s = Sheet(*lay.PSU_PLATE, 4.6)
    f = lambda x, y: (410 - (x - 105) * 0.1885, 438.4 - (y - 125) * 0.2018)  # noqa: E731
    paint = (196, 199, 190)
    for x, y in ((255, 220), (308, 390), (255, 610), (310, 808)):  # slanting windows on the painted box
        (y1, z1), (y0, z0) = f(x - 67, y - 67), f(x + 67, y + 72)
        a, b = s.at(y1, z1), s.at(y0, z0)
        for o, c in ((-3, s.dark), (3, s.light), (0, paint)):
            q = [(a[0] + o, a[1] + o), (b[0] - 26 + o, a[1] + o), (b[0] + o, b[1] + o), (a[0] + 26 + o, b[1] + o)]
            s.d.polygon(q, fill=c)
            s.d.line([*q, q[0]], fill=c, width=16, joint="curve")
    for x in (155, 1192):
        (y1, z1), (y0, z0) = f(x - 9, 215 if x < 200 else 190), f(x + 9, 850 if x < 200 else 830)
        s.bead(y0, y1, z0, z1)
    for y in (180, 710):  # two hooks pushed out of the sheet
        (y1, z1), (y0, z0) = f(790, y), f(850, y + 130)
        s.slit(y0, y1, z0, z1, (40, 43, 44), 2)
        a, b = s.at(y1 - 2.6, z1 - 0.6), s.at(y0, z0 + 0.6)
        s.d.rounded_rectangle([*a, *b], 9, fill=paint)
    # the spring tongue is cut free on three sides: two long slits that widen towards the front, joined by a cross slit
    cut = [
        (545, 388),
        (884, 388),
        (884, 366),
        (1018, 379),
        (1018, 661),
        (916, 668),
        (916, 654),
        (545, 654),
        (545, 632),
        (916, 632),
        (916, 614),
        (988, 614),
    ]
    cut += [(988, 413), (912, 413), (912, 410), (545, 410)]
    pts = [s.at(*f(x, y)) for x, y in cut]
    for o, c in ((-3, s.dark), (3, s.light), (0, paint)):
        s.d.polygon([(x + o, y + o) for x, y in pts], fill=c)
    for y0, y1 in ((413, 428), (600, 614)):  # its bent ends reach into the box
        s.d.rectangle([*s.at(*f(912, y0)), *s.at(*f(988, y1))], fill=(34, 36, 38))
    x, v = s.at(*f(1020, 512))
    s.d.pieslice([x - 13, v - 13, x + 13, v + 13], -90, 90, fill=paint, outline=s.dark, width=2)
    y, z = f(1083, 515)
    s.word(y, z, "NOT A HANDLE", 6.2, 90)
    y, z = f(330, 900)
    t = art.text("RELEASE", "Helvetica Neue", 7 * 4.6, s.dark, 3)
    x, v = s.at(y, z)
    s.im.paste(t, (round(x - t.width / 2), round(v - t.height / 2)), t)
    s.d.line([(x - 118, v - 14), (x - 118, v + 16)], fill=s.dark, width=3)
    s.d.line([(x - 127, v + 6), (x - 118, v + 16), (x - 109, v + 6)], fill=s.dark, width=3)
    return s.im


def tab_slot(s, y0, y1, z0, z1):
    """Slot with a guide bent inwards: its rear half shines, the front half is open."""
    s.slit(y0, y1, z0, z1, (40, 43, 46), 0.8)
    a, b = s.at(y1, z1), s.at(y0, z0)
    if b[0] - a[0] > b[1] - a[1]:
        s.d.ellipse([a[0] + 3, a[1] + 2, a[0] + 0.6 * (b[0] - a[0]), b[1] + 1], fill=mix(s.base, (255, 255, 255), 0.36))
        s.d.rectangle(
            [b[0] - 0.22 * (b[0] - a[0]), a[1] + 2, b[0] - 3, b[1] - 1], fill=mix(s.base, (255, 255, 255), 0.25)
        )
    else:
        s.d.ellipse([a[0] + 2, a[1] + 0.45 * (b[1] - a[1]), b[0] - 2, b[1] - 3], fill=s.light)
        s.d.rectangle([a[0] + 2, a[1] + 3, b[0] - 2, a[1] + 0.2 * (b[1] - a[1])], fill=s.light)


def cage():
    """Side of the drive cage, read off PW-S (seven times enlarged) between the cage's own edges."""
    s = Sheet(*lay.CAGE, 4.0, seed=2)
    f = lambda x, y: (138 - (x - 55) * 0.139, 436 - (y - 85) * 0.1414)  # noqa: E731
    for x, rows in ((287, (472, 603, 856, 983, 1235)), (623, (603, 983, 1362))):
        for v in rows:
            (y1, z1), (y0, z0) = f(x, v - 15), f(x + 210, v + 15)
            tab_slot(s, y0, y1, z0, z1)
    for v in (392, 775, 1157):
        (y1, z1), (y0, z0) = f(785, v - 89), f(822, v + 89)
        tab_slot(s, y0, y1, z0, z1)
    (y1, z1), (y0, z0) = f(128, 60), f(205, 332)
    s.bead(y0, y1, z0, z1, 4)
    (y1, z1), (y0, z0) = f(280, 95), f(968, 222)
    s.slit(y0, y1, z0, z1, (52, 58, 62), 1)
    (y1, z1), (y0, z0) = f(300, 130), f(660, 205)  # lug of the top sheet with its screw
    s.d.rectangle([*s.at(y1, z1), *s.at(y0, z0)], fill=s.dark)
    s.hole(*f(385, 172), 1.0)
    s.hole(*f(622, 170), 1.4, 1.8)
    (y1, _), (y0, z0) = f(280, 230), f(968, 246)
    s.d.rectangle([*s.at(y1, z0 + 2.4), *s.at(y0, z0)], fill=s.light)
    return s.im


def hanger():
    """Bracket of the hard drives, read off PW-S (eight times enlarged) between its own edges."""
    s = Sheet(*lay.HANGER, 4.0, seed=3)
    f = lambda x, y: (145 - (x - 95) * 0.114, 247 - (y - 125) * 0.1155)  # noqa: E731
    y, z = f(270, 520)
    s.hole(y, z, 0.1, 8.5)
    s.hole(y, z, 1.7, 3.2)
    x0, v0 = s.at(*f(995, 150))
    s.d.rounded_rectangle(
        [x0, v0, s.im.width + 30, s.im.height + 30],
        18,
        fill=mix(s.base, (255, 255, 255), 0.14),
        outline=s.dark,
        width=2,
    )
    for x, v in ((130, 905), (412, 832), (762, 832), (1052, 203), (1055, 492), (1055, 745), (1055, 873)):
        s.hole(*f(x, v), 2.3, 0.9)
    q = [
        s.at(*f(x, v))
        for x, v in (
            (402, 565),
            (418, 565),
            (418, 590),
            (490, 590),
            (505, 565),
            (990, 565),
            (990, 690),
            (430, 690),
            (402, 665),
        )
    ]
    s.d.polygon([(x + 2, v + 3) for x, v in q], fill=s.light)
    s.d.polygon(q, fill=(30, 32, 35))
    s.d.rectangle([*s.at(*f(420, 670)), *s.at(*f(985, 682))], fill=s.light)
    s.d.rectangle([*s.at(*f(285, 905)), *s.at(*f(870, 948))], fill=(30, 32, 35))
    return s.im


def floor():
    """Bottom of the case from above: right is the front, up the right-hand wall. Two fields of holes."""
    s = Sheet(8, 412, -94, 96, 3.0, base=(98, 104, 108), seed=4)
    for y0 in (161, 101):
        for i in range(4):
            for j in range(8):
                s.hole(y0 + i * 6.2, -36 + j * 7.4 + (i % 2) * 3.7, 2.4)
    s.bead(376, 379, -80, 60)
    for y, z in ((370, -70), (300, 60), (60, 70)):
        s.hole(y, z, 1.8)
    return s.im


def drive_label(w, h, k, head, rows, colour=(230, 230, 224), bars=True):
    im = Image.new("RGB", (round(w * k), round(h * k)), colour)
    d, r = ImageDraw.Draw(im), random.Random(head)
    d.text(
        (0.05 * im.width, 0.08 * im.height),
        head,
        font=sans(min(0.12 * im.height, 0.1 * im.width), True),
        fill=(30, 30, 34),
    )
    for j, s in enumerate(rows):
        d.text(
            (0.05 * im.width, (0.3 + 0.62 * j / len(rows)) * im.height),
            s,
            font=sans(min(0.5 * im.height / max(5, len(rows)), 0.058 * im.width)),
            fill=(40, 40, 44),
        )
    x = 0.62 * im.width if bars else im.width
    while x < 0.94 * im.width:
        n = r.choice((1, 2, 3))
        d.rectangle([x, 0.1 * im.height, x + n, 0.24 * im.height], fill=(30, 30, 32))
        x += n + r.choice((2, 3))
    return im


def laser(k=5):
    """The yellow laser warning on the drives."""
    im = Image.new("RGB", (62 * k, 38 * k), (236, 206, 40))
    d = ImageDraw.Draw(im)
    rows = (
        "CAUTION",
        "INVISIBLE LASER RADIATION WHEN OPEN",
        "AVOID EXPOSURE TO BEAM",
        "VORSICHT",
        "UNSICHTBARE LASERSTRAHLUNG, WENN GEOFFNET",
        "NICHT DEM STRAHL AUSSETZEN",
        "ADVARSEL",
        "USYNLIG LASERSTRALING VED ABNING",
    )
    for j, s in enumerate(rows):
        d.text((3 * k, (2.5 + 4.2 * j) * k), s, font=sans(2.1 * k, " " not in s), fill=(40, 34, 14))
    d.rectangle([2, 2, im.width - 3, im.height - 3], outline=(60, 50, 16), width=2)
    return im


def cd_rear(k=5):
    """Rear of an optical drive: sound, jumpers, data and power from left to right."""
    im = Image.new("RGB", (146 * k, 41 * k), (176, 180, 180))
    d = ImageDraw.Draw(im)
    for x0, x1, y0, y1, n, m in ((14, 26, 27, 34, 4, 1), (31, 39, 26, 34, 3, 2), (46, 100, 25, 35, 20, 2)):
        d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=(20, 20, 22))
        for i in range(n):
            for j in range(m):
                x, y = x0 + (i + 1) * (x1 - x0) / (n + 1), y0 + (j + 1) * (y1 - y0) / (m + 1)
                d.rectangle([x * k - 2, y * k - 2, x * k + 2, y * k + 2], fill=(206, 176, 96))
    d.rectangle([112 * k, 24 * k, 134 * k, 35 * k], fill=(222, 220, 208))
    for i in range(4):
        x = (115.4 + 5.08 * i) * k
        d.ellipse([x - 1.6 * k, 27.8 * k, x + 1.6 * k, 31 * k], fill=(150, 146, 130))
    for i in range(18):
        d.rectangle([(10 + 7 * i) * k, 8 * k, (14 + 7 * i) * k, 9.4 * k], fill=(70, 74, 74))
    return im


def psu_label(k=7):
    """After VF/logos/virtalahteen-kilpi; codes and dates left out."""
    im = Image.new("RGB", (80 * k, 46 * k), (226, 226, 220))
    d, ink = ImageDraw.Draw(im), (28, 28, 32)
    t = outer.dell(6 * k, ink)
    im.paste(t, (3 * k, 3 * k), t)
    d.ellipse([28 * k, 2.5 * k, 34.5 * k, 9 * k], outline=ink, width=4)
    d.ellipse([37 * k, 3.4 * k, 42 * k, 8.4 * k], outline=ink, width=2)
    d.text((39.5 * k, 5.9 * k), "N", font=sans(3 * k, True), fill=ink, anchor="mm")
    d.text((50 * k, 5.8 * k), "RU", font=sans(5.6 * k, True), fill=ink, anchor="mm")
    d.rectangle([60 * k, 2.6 * k, 76 * k, 11 * k], outline=ink, width=2)
    d.polygon([(64 * k, 9 * k), (67 * k, 4 * k), (70 * k, 9 * k)], outline=ink)
    rows = (
        "MODEL: NPS-330CB B",
        "INPUT: 100 - 120V~ / 200 - 240V~   50 - 60Hz",
        "OUTPUT: +5V   +12V   +5VSB   -12V   +3.3V",
        "330W MAX.",
    )
    for j, s in enumerate(rows):
        d.text((3 * k, (14 + 6.6 * j) * k), s, font=sans(3.1 * k), fill=ink)
    return im


def ram(k=8):
    """Blue heat spreader of a Rambus module with its label."""
    im = Image.new("RGB", (round(122 * k), 25 * k), COLOURS["blue"])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([3 * k, 2.4 * k, 119 * k, 18 * k], 3 * k, outline=(20, 40, 120), width=5)
    d.rounded_rectangle([3.6 * k, 3 * k, 118.4 * k, 17.4 * k], 3 * k, outline=(74, 110, 206), width=2)
    d.rectangle([16 * k, 5.4 * k, 62 * k, 14.6 * k], fill=(222, 224, 222))
    d.text((18 * k, 6 * k), "SAMSUNG", font=sans(2.6 * k, True), fill=(30, 40, 90))
    d.text((18 * k, 9.4 * k), "RAMBUS  800-45   128MB", font=sans(2.2 * k), fill=(30, 30, 34))
    d.rectangle([64 * k, 5.4 * k, 74 * k, 14.6 * k], fill=(222, 224, 222))
    d.rectangle([75 * k, 5.4 * k, 85 * k, 14.6 * k], fill=(238, 206, 40))
    d.polygon([(77 * k, 13 * k), (80 * k, 7 * k), (83 * k, 13 * k)], outline=(30, 30, 30), width=3)
    for x in (4, 53, 74, 118):
        d.ellipse([(x - 1.6) * k, 20 * k, (x + 1.6) * k, 23.2 * k], fill=(196, 198, 200))
        d.ellipse([(x - 0.7) * k, 20.9 * k, (x + 0.7) * k, 22.3 * k], fill=(30, 30, 40))
    return im


def module(blank, k=6):
    """The module's own board: contacts in two halves; the blank one only carries tracks and Dell's name."""
    w, h = 133.35, 34.9
    im = Image.new("RGB", (round(w * k), round(h * k)), (18, 74, 56))
    d = ImageDraw.Draw(im)
    if blank:
        for j in range(46):
            x = (8 + 2.5 * j) * k
            d.line([(x, 6 * k), (x + 3 * k, 9 * k), (x + 3 * k, 30 * k)], fill=(36, 104, 80), width=2)
        t = outer.dell(6 * k, (216, 222, 214))
        im.paste(t, (22 * k, 11 * k), t)
        d.text((78 * k, 12 * k), "MADE IN USA", font=sans(2 * k), fill=SILK)
    for x0, x1 in ((6, 53), (80, 127)):
        for j in range(int(x1 - x0)):
            d.rectangle([(x0 + j + 0.2) * k, 31.2 * k, (x0 + j + 0.8) * k, h * k], fill=(204, 164, 84))
    return im


def vrm_side(k=6):
    """Voltage regulator, heat-sink side: yellow capacitors above the contacts."""
    im = Image.new("RGB", (100 * k, 62 * k), (22, 60, 46))
    d, r = ImageDraw.Draw(im), random.Random(9)
    for _ in range(170):
        x, y = r.uniform(3, 96) * k, r.uniform(38, 52) * k
        d.rectangle([x, y, x + 9, y + 5], fill=(180, 184, 176))
        d.rectangle([x + 2, y, x + 7, y + 5], fill=r.choice(((160, 126, 92), (24, 24, 26))))
    d.text((78 * k, 3.4 * k), "ARTESYN", font=art.font("Michroma", 3 * k), fill=(226, 196, 60), anchor="mm")
    for j in range(25):
        d.rectangle([(3 + 3.8 * j) * k, 53.5 * k, (5.6 + 3.8 * j) * k, 62 * k], fill=(206, 160, 78))
    return im


def fan_label(k=9):
    im = Image.new("RGB", (36 * k, 36 * k), (232, 233, 232))
    d, blue = ImageDraw.Draw(im), (44, 104, 184)
    d.ellipse([10 * k, 10 * k, 26 * k, 26 * k], fill=blue)
    d.arc([5 * k, 5 * k, 31 * k, 31 * k], 200, 340, fill=blue, width=5)
    d.text((18 * k, 18 * k), "NMB", font=sans(5.6 * k, True), fill=(240, 240, 240), anchor="mm")
    d.text((18 * k, 29.5 * k), "DC 12V", font=sans(2.6 * k), fill=blue, anchor="mm")
    return im


def ribbon(n=40, red=False):
    im = Image.new("RGB", (16, n * 7), (176, 176, 173))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 7, 16, i * 7), fill=(134, 134, 132), width=2)
        d.line((0, i * 7 + 4, 16, i * 7 + 4), fill=(200, 200, 197), width=1)
    if red:
        d.rectangle((0, 0, 16, 8), fill=(186, 62, 122) if n > 36 else (196, 60, 66))
    return im


def pictures():
    return {
        "pci": slot(8.4, 84.8, (228, 222, 200), (110, 70, 56), 60, (120, 104, 84), 0.822), "agp": slot(8.4, 75.8, COLOURS["agp"], (16, 12, 11), 66, (92, 70, 48), 0.35),
        "vrmslot": slot(9.6, 100, (26, 26, 28), (8, 8, 9), 25, (156, 128, 84)), "rimm": slot(7.4, 134, (24, 24, 27), (92, 74, 48), 2, (30, 30, 33)),
        "socket": cpu_socket(), "cpu": cpu_top(), "psu_plate": psu_plate(), "cage": cage(), "hanger": hanger(), "floor": floor(), "cd_rear": cd_rear(), "laser": laser(),
        "psu_label": psu_label(), "ram": ram(), "module": module(False), "module_blank": module(True), "vrm": vrm_side(), "fan_label": fan_label(), "ribbon": ribbon(), "ribbon_red": ribbon(40, True), "ribbon_fd": ribbon(34, True),
        "cd_label": drive_label(112, 62, 4, "CD-RW DRIVE", ("DC 5V  12V", "CLASS 1 LASER PRODUCT", "Complies with 21 CFR 1040.10")), "dvd_label": drive_label(112, 62, 4, "DVD-ROM DRIVE", ("DC 5V  12V", "CLASS 1 LASER PRODUCT", "Complies with 21 CFR 1040.10")),
        "disk_label": drive_label(70, 90, 4, "HARD DISK DRIVE", ("ULTRA ATA", "+5V   +12V", "Warranty void if seal is broken", "Do not cover the breather hole"), bars=False),
    }  # fmt: skip
