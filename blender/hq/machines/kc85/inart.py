"""Printed matter for the inside of the KC 85/4: both faces of the main, the upper and the supply board, chip tops, labels.

Everything is drawn from layout.py and the four kc85_tracks_*.py; the photos named in sources.md are only looked at.
Serial numbers, inspection stamps and handwriting are left out."""

import random

import art
import bits
from machines.c64.art import face
from machines.c64.inside_art import strip
from machines.kc85 import layout as lay
from machines.kc85 import (
    tracks_lower as kc85_tracks_lower, tracks_top as kc85_tracks_top, tracks_under as kc85_tracks_under,
    tracks_upper as kc85_tracks_upper
)

MASK, TRACK, DEEP = (32, 82, 50), (112, 158, 86), (24, 68, 40)
TIN, HOLE, SILK, GREY = (198, 202, 194), (90, 96, 84), (214, 214, 204), (156, 158, 154)
K, UNDER = 0.7, 0.62  # pixels a tenth of a millimetre; the second face is drawn this much smaller
PATCHES = bits.PATCHES | {
    "chip": (43, 43, 46), "socket": (24, 24, 26), "white": (226, 224, 214), "cream": (212, 202, 164), "bodyb": (168, 146, 120), "bodyg": (176, 196, 172), "redcap": (196, 44, 36), "bluecap": (36, 122, 204),
    "orange": (206, 128, 44), "yellow": (214, 152, 48), "filmgrey": (168, 178, 184), "ring": (62, 64, 68), "copper": (190, 84, 36), "wred": (184, 48, 42), "wblue": (32, 92, 176), "wwhite": (222, 222, 214),
    "wblack": (26, 26, 28), "wgreen": (30, 130, 92), "wbrown": (112, 70, 44), "wyellow": (222, 190, 44), "wgrey": (168, 168, 164), "wamber": (150, 82, 44), "canblue": (42, 146, 196), "canteal": (30, 150, 140),
    "alu": (182, 184, 182), "can": (176, 180, 182), "tin": (196, 198, 194), "brass": (196, 164, 88), "piezo": (142, 108, 88), "lacquer": (178, 40, 30), "tan": (196, 152, 112), "choke": (58, 134, 196),
    "chokedark": (38, 100, 164), "chokelight": (120, 178, 218), "coil": (178, 106, 42), "coiltape": (206, 140, 66), "core": (92, 72, 44), "bobbin": (96, 92, 74), "clamp": (172, 166, 148), "greyplastic": (62, 68, 78),
    "greydirect": (168, 170, 170), "filmyellow": (204, 192, 104), "ledgreen": (96, 190, 150), "ledred": (190, 36, 34), "glassfuse": (196, 206, 200), "pcbedge": (92, 118, 66), "phenedge": (118, 72, 52), "purple": (92, 82, 128),
    "cloth": (222, 204, 170), "galv": (168, 172, 172), "spring": (120, 116, 106), "clothdark": (120, 104, 84), "ribbon": (206, 206, 200), "ribbonedge": (40, 150, 120), "brown": (110, 74, 50),
}  # fmt: skip


def word(im, x, y, s, px, ink, turn=0, name="BarlowSemi-Medium.ttf"):
    f = face(name, px)
    t = art.Image.new("L", (round(f.getlength(s)) + 8, round(px * 1.5)), 0)
    art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
    t = t.rotate(turn, expand=True, resample=art.Image.BICUBIC)
    im.paste(ink, (round(x - t.width / 2), round(y - t.height / 2)), t)


class Sheet:
    """A picture in tenths of a millimetre."""

    def __init__(self, w, h, k, bg):
        self.k = k
        self.im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, c):
        k = self.k
        self.d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=c)

    def line(self, pts, w, c):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=c, width=max(1, round(w * self.k)), joint="curve")

    def dot(self, x, y, r, c):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)

    def pad(self, x, y, r=8.0, square=True):
        if square:
            self.rect(x - r, y - r, x + r, y + r, TIN)
        else:
            self.dot(x, y, r, TIN)
        self.dot(x + 1, y + 1, r * 0.45, HOLE)

    def word(self, x, y, s, size, ink, turn=0):
        word(self.im, x * self.k, y * self.k, s, size * self.k * 1.4, ink, turn)

    def tracks(self, face, w=5.0, c=TRACK, wide=13.0, dy=0):
        """All the copper of one face: kc85_tracks_*.py."""
        for table, width in ((face.WIDE, wide), (face.RUNS, w)):
            for run in lay.lines(table):
                self.line([(x, y + dy) for x, y in run], width, c)
        for x, y in lay.rows(face.VIAS):
            self.dot(x, y + dy, 6.6, c)
            self.dot(x, y + dy, 3.2, (40, 52, 36))
        for x, y in lay.rows(face.PADS):
            self.pad(x, y + dy, 7.5, False)


def pins(chips):
    """Every pin of a table of chips: (x, y)."""
    out = []
    for *_, x, y, n, way in chips:
        half = 76 if n >= 24 else 38
        for i in range(n // 2):
            q = (i - (n / 2 - 1) / 2) * 25
            out += [(x + q, y + s * half) if way == "h" else (x + s * half, y + q) for s in (-1, 1)]
    return out


def main_pads():
    out = pins(lay.CHIPS)
    for x0, y0, x1, y1, _, z in lay.rows(lay.RESISTORS):
        out += [(x0, y0), (x1, y1)] if not z else []
    for x, y in lay.rows(lay.RED):
        out += [(x + 14, y - 26), (x + 14, y + 26)]
    out += [(x, y + s * 38) for x, y in lay.rows(lay.BLUE) for s in (-1, 1)]
    out += [(x + s * 38, y) for x, y in lay.rows(lay.BLUE_FLAT) for s in (-1, 1)]
    out += [(x, y + s * 25) for t in (lay.DROPS, lay.TO92) for x, y in lay.rows(t) for s in (-1, 1)]
    for x, y, ln, along in lay.NETWORKS:
        n = int(ln // 25)
        q = [(i - (n - 1) / 2) * 25 for i in range(n)]
        out += [(x, y + c) if along else (x + c, y) for c in q]
    for x, y in lay.RIBBONS:
        out += [(x + (i - 6) * 25 + s * 6, y + s * 12) for i in range(13) for s in (-1, 1)]
    for x, y in lay.CHOKES:
        out += [(x + (i - 2) * 48, y + s * 124) for i in range(5) for s in (-1, 1)]
    return out + [(lay.SUPPLY_X, y) for y in lay.POSTS]


def upper_pads():
    out = pins([(*c, "v") for c in lay.UP_CHIPS])
    for x0, y0, x1, y1, *_ in lay.rows(lay.UP_RESISTORS):
        out += [(x0, y0), (x1, y1)]
    for t, d in ((lay.UP_RED, 26), (lay.UP_BLUE, 26), (lay.UP_TO92, 22), (lay.UP_CUBES, 12)):
        out += [(x, y + s * d) for x, y in lay.rows(t) for s in (-1, 1)]
    for x in lay.SLOT_PLUGS:
        out += [(x + (i - 14) * 25 - (15 if x < 1000 else 0), y) for i in range(29) for y in (1032, 1084)]
    for x, y in lay.UP_RIBBONS:
        out += [(x + (i - 6) * 25 + s * 6, y + s * 12) for i in range(13) for s in (-1, 1)]
    out += [(700 + i * 50, 150) for i in range(8)] + [(700 + i * 50, 224) for i in range(6)]  # the wired TV-RGB pins
    for i in range(12):  # inside the two tin cans, seen on the solder side only
        out += [(120 + i * 44, 420 + (i * 7 % 5) * 90) for _ in (0,)] + [(1650 + i * 45, 260 + (i * 5 % 7) * 70)]
    return out


def two_faces(top, low):
    im = art.Image.new("RGB", (top.im.width, top.im.height + low.im.height), DEEP)
    im.paste(top.im, (0, 0))
    im.paste(low.im, (0, top.im.height))
    # bare laminate for the cut edges: beside a narrower second face, or else in the outermost corner
    d = art.ImageDraw.Draw(im)
    d.rectangle(
        (low.im.width + 20, top.im.height + 20, im.width, im.height) if low.im.width < top.im.width else (0, 0, 5, 5),
        fill=(140, 148, 106),
    )
    return im


def main_board():
    a = Sheet(lay.BW, lay.BH, K, MASK)
    a.rect(0, 0, 2700, 60, (42, 96, 58))
    a.rect(2560, 60, 2700, 700, (38, 92, 54))
    a.tracks(kc85_tracks_top, 5, TRACK)
    for x, y in main_pads():
        a.pad(x, y)
    for x, y in lay.BUSHES:
        a.dot(x, y, 46, (48, 104, 62))
        a.dot(x, y, 20, (190, 160, 96))
    a.rect(16, 1270, 72, 1945, MASK)
    a.word(45, 1610, "4484.880-02902  B02", 40, TRACK, 90)
    b = Sheet(lay.BW, lay.BH, K * UNDER, (28, 84, 44))
    b.tracks(kc85_tracks_under, 5, (126, 182, 92), 14)
    for x, y in main_pads():
        b.pad(lay.BW - x, y, 8.5)
    b.rect(2622, 1160, 2684, 1840, (28, 84, 44))
    b.rect(1230, 20, 1420, 105, (28, 84, 44))
    b.word(1325, 48, "65396", 40, TRACK)
    b.word(1310, 84, "2489", 30, TRACK)
    b.word(2652, 1500, "4484.880-02902 L02", 40, TRACK, 90)
    return two_faces(a, b)


def fingers(s, up):
    """The bare contacts on the two tongues; the picture has 95 units of margin for them at the rear."""
    for x0, x1, out in lay.TONGUES:
        n = round((x1 - x0) / 25.4) - 1
        for i in range(n):
            x = (x0 + x1) / 2 + (i - (n - 1) / 2) * 25.4
            s.rect(x - 7, 95 - out + 4 if up else lay.UH, x + 7, 150 if up else lay.UH + out - 4, (196, 172, 104))


def upper_board():
    """First the solder side, front edge up in the picture; then the side with the parts, rear edge up."""
    h = lay.UH + 95
    a = Sheet(lay.UW, h, K, (30, 98, 42))
    for bar, w in lay.BARS:
        a.line(bar, w, (92, 160, 76))
    a.tracks(kc85_tracks_upper, 5, (112, 176, 84))
    for x0, y0, x1, y1 in (
        (70, 335, 155, 625),
        (200, 300, 370, 378),
        (370, 325, 690, 378),
        (645, 430, 690, 940),
        (100, 780, 290, 955),
        (290, 925, 570, 955),
        (345, 955, 505, 1005),
    ):
        a.rect(x0, y0, x1, y1, (190, 192, 190))
    for x in (195, 1040, 1590, 2430):
        a.pad(x, 45, 16, False)
    fingers(a, False)
    a.rect(2628, 740, 2690, 1190, (30, 98, 42))
    a.word(2655, 960, "4484.898-02903L01", 34, (150, 208, 112), 90)
    a.rect(2478, 770, 2522, 890, (30, 98, 42))
    a.word(2500, 830, "58762", 26, (150, 208, 112), 90)
    b = Sheet(lay.UW, h, K, (38, 94, 50))
    b.tracks(kc85_tracks_lower, 5, (116, 162, 86), 14, 95)
    for x0, y0, x1, y1 in lay.SHIELDS:
        b.rect(x0, y0 + 95, x1, y1 + 95, (186, 180, 170))
    for x, y in upper_pads():
        b.pad(x, y + 95, 9, False)
    for x, y in lay.SCREWS:
        b.dot(x, y + 95, 32, (96, 156, 96))
        b.dot(x, y + 95, 16, HOLE)
    fingers(b, True)
    b.rect(2632, 160, 2700, 660, (38, 94, 50))
    b.word(2665, 410, "4484.898-02903 B03", 36, (160, 208, 118), -90)
    return two_faces(a, b)


# solder side of the supply board, in the pixels of the photo: gaps between the copper areas, and solder joints
UNDER_GAPS = [
    [(165, 125), (165, 260), (55, 260), (55, 230)], [(365, 300), (345, 300), (345, 125), (370, 100), (440, 115), (440, 190)], [(150, 430), (250, 430), (290, 380), (290, 330)], [(155, 430), (155, 640)],
    [(170, 430), (170, 590), (205, 595), (265, 650), (350, 570), (245, 480), (250, 440), (320, 380)], [(365, 370), (365, 580)],
    [(185, 595), (185, 690), (220, 735), (260, 735), (325, 672), (470, 672), (470, 715), (410, 715), (410, 770)], [(440, 345), (505, 420), (505, 570), (470, 612), (365, 612)],
    [(150, 790), (180, 820), (290, 820), (330, 780), (560, 780)], [(540, 760), (540, 660), (560, 660)], [(180, 820), (180, 880)], [(330, 812), (350, 840), (400, 840), (440, 810), (540, 805)],
]  # fmt: skip
UNDER_SOLDER = """
130,29,8 384,36,9 552,40,10 108,76,11 131,121,8 36,193,7 55,248,7 120,232,18 95,245,9 166,250,6 36,287,8 206,315,10 262,303,9 466,190,8 385,238,10 552,238,10 390,292,12
488,298,12 353,365,22 189,415,8 223,414,8 271,408,14 395,378,5 485,380,7 561,398,9 487,416,9 523,414,7 560,432,12 447,402,8 392,416,8 431,417,6 355,437,8 369,452,7
371,470,7 335,508,7 372,490,6 312,511,8 430,437,7 430,453,7 428,471,7 440,500,13 430,530,7 430,547,7 432,567,8 428,584,7 317,454,7 337,460,9 336,480,7 372,437,6 298,490,8
372,512,8 372,529,8 372,546,7 336,545,7 313,549,9 358,567,8 376,567,8 468,454,8 486,462,10 486,512,7 465,525,8 484,540,9 524,537,9 467,565,7 484,583,9 472,605,11 446,621,10
486,624,12 462,640,8 167,472,7 202,491,7 186,511,8 242,495,10 224,530,9 260,525,7 250,545,14 214,565,14 206,582,12 248,588,12 298,567,8 315,585,8 275,583,6 288,602,13
297,622,16 334,606,9 316,641,8 375,603,9 375,642,10 224,621,11 206,662,9 281,663,9 281,698,9 339,680,9 166,677,7 245,715,8 318,717,10 206,737,9 392,698,10 470,679,11
522,656,8 484,734,9 541,734,11 391,754,11 317,773,10 262,755,11 261,794,9 214,802,15 280,830,11 418,803,14 469,811,11 524,811,11 391,867,11 578,770,6 580,826,8 583,905,9
170,850,12 180,880,12 208,866,9 92,927,7 224,903,11 130,925,9 150,923,12 322,920,15 375,918,9 250,935,20 500,890,20 526,872,22 435,922,18 420,935,14
"""


def supply_board():
    """Reddish brown laminate with its copper showing through as green, white lettering; below it the green solder side."""
    a = Sheet(lay.PW, lay.PH, 0.8, (92, 48, 42))
    g, rnd = (48, 96, 58), random.Random(854)
    copper = ((0, 280, 80, 640), (180, 230, 430, 270), (250, 60, 280, 240), (1370, 0, 1430, 300), (1270, 380, 1300, 640), (1300, 480, 1370, 660), (610, 420, 640, 640), (680, 700, 740, 890),
              (980, 230, 1240, 250), (740, 205, 1060, 250), (600, 780, 700, 800), (1120, 640, 1250, 660), (440, 640, 500, 700), (880, 480, 940, 640))  # fmt: skip
    for r in copper:
        a.rect(*r, g)
    a.rect(1335, 0, 1430, 890, (120, 104, 66))
    a.rect(1335, 180, 1430, 720, (92, 48, 42))
    a.rect(0, 0, 190, 180, (112, 78, 56))
    spots = [(rnd.randrange(620, 1000), rnd.randrange(240, 760)) for _ in range(70)] + [
        (rnd.randrange(1010, 1330), rnd.randrange(240, 860)) for _ in range(26)
    ]
    for x, y in spots:
        a.dot(x, y, 4, (40, 26, 24))
    for s, x, y, h in lay.SUPPLY_WORDS:
        a.word(x, y, s, h, SILK)
    for p in (
        [(600, 814), (720, 814)],
        [(808, 814), (940, 814)],
        [(480, 228), (670, 228)],
        [(1040, 228), (1275, 228)],
        [(1250, 610), (1330, 610)],
    ):
        a.line(p, 4, SILK)
    b = Sheet(lay.PW, lay.PH, 0.5, (36, 130, 66))
    dark = (22, 66, 40)
    f = lambda q: (502 + (q[1] - 310) * 1.742, lay.PH - 185 - (q[0] - 115) * 1.742)  # noqa: E731 as read off the photo
    for p in UNDER_GAPS:
        b.line([f(q) for q in p], 13, dark)
    b.rect(*f((370, 48)), *f((172, 105)), dark)
    b.word(*f((268, 80)), "35525N", 34, (58, 128, 76), 90)
    b.rect(*f((312, 265)), *f((280, 335)), (196, 198, 190))
    for x, y, r in lay.rows(UNDER_SOLDER):  # uneven, shiny: a dark foot, a grey body, a highlight towards the light
        x, y = f((x, y))
        r *= 1.6
        for i in range(3):
            dx, dy = rnd.uniform(-0.6, 0.6) * r, rnd.uniform(-0.6, 0.6) * r
            b.dot(x + dx, y + dy, r * 0.86, (96, 100, 94))
            b.dot(x + dx - 1, y + dy - 1, r * 0.7, (186, 190, 186))
        b.dot(x - r * 0.25, y - r * 0.2, r * 0.5, (250, 252, 248))
    return a.im, b.im.rotate(90, expand=True)  # the second one stands on end, to fit beside the first


# --- labels -------------------------------------------------------------------------------------------------------


def chip(w, h, lines, wide=False, bg=PATCHES["chip"], ink=GREY):
    """Top of a chip, w x h mm with h along the pins; the lettering runs from pin 1 away from it, notch at pin 1."""
    k = 22
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    dot = lines[-1] if lines[-1] in ("r", "w") else ""
    lines = lines[:-1] if dot else lines
    r, dark = 1.0 * k, tuple(c * 6 // 10 for c in bg)
    W, H = im.size
    if wide:
        d.rectangle((0, H - 1.6 * k, 1.8 * k, H), outline=dark, width=5)
        for x in (0.12, 0.88):
            d.ellipse((W * x - 2 * k, H / 2 - 2 * k, W * x + 2 * k, H / 2 + 2 * k), outline=dark, width=5)
        word(im, W * 0.46, H * 0.32, lines[0], 2.5 * k, ink)
        word(im, W * 0.55, H * 0.7, lines[1], 2.4 * k, ink)
        word(im, W * 0.63, H * 0.5, "MME", 2.7 * k, ink, 90)
    else:
        d.ellipse((-r, H / 2 - r, r, H / 2 + r), fill=dark)
        d.ellipse((W - 4.2 * k, H * 0.5 - r, W - 2.2 * k, H * 0.5 + r), outline=dark, width=3)
        mme = lines[0].startswith("U2164")
        x = W * (0.42 if mme else 0.5)
        word(im, x, H * 0.3, lines[0], 2.0 * k, ink)
        word(im, x + (2 * k if not mme else 0), H * 0.7, lines[1], 1.9 * k, ink)
        if mme:
            word(im, W * 0.86, H * 0.5, "MME", 1.9 * k, ink, 90)
        elif lines[0].startswith(("DL", "B0", "DS", "B2")):  # maker's oval, Halbleiterwerk Frankfurt (Oder)
            y = H * 0.7
            d.ellipse((x - 3.4 * k, y - 0.75 * k, x - 1.4 * k, y + 0.75 * k), outline=ink, width=4)
            d.line((x - 2.4 * k, y - 0.6 * k, x - 2.4 * k, y + 0.6 * k), fill=ink, width=4)
        if dot:
            d.ellipse((1.6 * k, H * 0.3, 4.2 * k, H * 0.85), fill=(214, 84, 70) if dot == "r" else (214, 214, 208))
    return im.rotate(-90, expand=True).resize((round(w * 9.5), round(h * 9.5)), art.Image.LANCZOS)


def rom(name):
    k = 12
    w, h = 13.9, 30.8 if name == "U2732" else 35.9
    im = art.Image.new("RGB", (round(w * k), round(h * k)), PATCHES["purple"] if name == "U2732" else PATCHES["chip"])
    W, H = im.size
    if name == "U2364":
        word(im, W * 0.45, H * 0.54, "U2364D45", 2.7 * k, GREY, -90)
        word(im, W * 0.72, H * 0.54, "X6", 2.6 * k, GREY, -90)
        word(im, W * 0.5, H * 0.72, "600", 2.2 * k, GREY)
    elif name == "U2732":
        word(im, W * 0.5, H * 0.08, "U2732CC35", 2.0 * k, (32, 30, 40))
        word(im, W * 0.45, H * 0.15, "MMEZ X6", 2.0 * k, (32, 30, 40))
        art.ImageDraw.Draw(im).rectangle((3, 3, 14, 18), outline=(214, 178, 96), width=3)
    else:
        for y, s in ((0.68, "88801S"), (0.79, "M2764AFI"), (0.86, "PGM 12.5V")):
            word(im, W * 0.55, H * y, s, 1.8 * k, GREY)
    return im


def cloth():
    rnd = random.Random(42)
    im = art.Image.new("RGB", (168, 136), PATCHES["cloth"])
    d = art.ImageDraw.Draw(im)
    for y in range(0, 136, 4):
        for x in range(0, 168, 4):
            c = rnd.randrange(-14, 8)
            d.rectangle((x, y, x + 2, y + 2), fill=tuple(v + c for v in PATCHES["cloth"]))
    word(im, 84, 56, "4.2", 58, (120, 108, 96), 0, "Barlow-Medium.ttf")
    return im


def box_label(lines, w, h):
    k = 1.1
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (186, 194, 200))
    for i, s in enumerate(lines):
        word(im, im.width / 2, im.height * (i + 1) / (len(lines) + 1), s, 27, (74, 80, 88))
    return im


def can(lines, w, h, bg, ink, band=None):
    """Sleeve of a lying capacitor: x along it, y once round; the words are on the upper side."""
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    if band:
        for x in (0.0, 0.93):
            d.rectangle((x * w, 0, (x + 0.07) * w, h), fill=band)
    for t in (0.0, 0.5, 1.0):
        for i, s in enumerate(lines):
            word(im, w * 0.5, h * (t + (i - (len(lines) - 1) / 2) * 0.095), s, h * 0.085, ink)
    return im


def choke():
    """Top of the pot-core choke: a lighter wheel shows through the blue cap."""
    im = art.Image.new("RGB", (240, 212), PATCHES["choke"])
    d = art.ImageDraw.Draw(im)
    light = PATCHES["chokelight"]
    d.ellipse((60, 46, 180, 166), fill=light)
    for x0, y0, x1, y1 in ((0, 82, 240, 130), (106, 14, 134, 198)):
        d.rounded_rectangle((x0, y0, x1, y1), 14, fill=light)
    for q in ((60, 46), (180, 46), (60, 166), (180, 166)):
        d.line((120, 106, *q), fill=light, width=26)
        d.ellipse((q[0] - 13, q[1] - 13, q[0] + 13, q[1] + 13), fill=light)
    d.ellipse((96, 82, 144, 130), fill=(196, 190, 170))
    d.ellipse((102, 88, 138, 124), fill=(28, 28, 30))
    return im


def coil():
    """Wrapping of the transformer: varnished yellow film, once from front to rear over the top."""
    rnd = random.Random(78)
    small = art.Image.new("RGB", (12, 9))
    small.putdata([tuple(round(c * q) for c in (200, 138, 66)) for q in (rnd.uniform(0.88, 1.04) for _ in range(108))])
    im = small.resize((330, 260), art.Image.BICUBIC)
    ink = (84, 54, 26)
    d = art.ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((150 + i * 5, 34 + i * 5, 190 - i * 5, 74 - i * 5), outline=ink, width=2)
    for x, y, s in ((160, 100, "EI 78/840503"), (110, 140, "220 V"), (215, 140, "15,5 V"), (215, 166, "2 A")):
        word(im, x, y, s, 24, ink)
    return im


def sheet_metal(c, seed):
    """Spangle of galvanised steel."""
    rnd = random.Random(seed)
    small = art.Image.new("RGB", (40, 40))
    small.putdata([tuple(round(v * q) for v in c) for q in (rnd.uniform(0.95, 1.03) for _ in range(1600))])
    return small.resize((160, 160), art.Image.BICUBIC)


def ribbon():
    im = art.Image.new("RGB", (26 * 7, 24), PATCHES["ribbon"])
    d = art.ImageDraw.Draw(im)
    for i in range(26):
        d.line((i * 7, 0, i * 7, 24), fill=(160, 160, 154), width=2)
    d.rectangle((0, 0, 6, 24), fill=PATCHES["ribbonedge"])
    return im


def contacts(n, rows, bg, w=560, h=70):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for j in range(rows):
        for i in range(n):
            x, y = w * (0.06 + 0.88 * (i + 0.5) / n), h * (j + 0.8) / (rows + 0.6)
            d.rectangle(
                (x - w * 0.31 / n, y - h * 0.045 * 2 / rows, x + w * 0.31 / n, y + h * 0.045 * 2 / rows),
                fill=(44, 42, 38),
            )
    return im


def comb():
    """Mating face of a 58-way direct connector: a slot between two rows of springs."""
    im = art.Image.new("RGB", (640, 70), PATCHES["greydirect"])
    d = art.ImageDraw.Draw(im)
    d.rectangle((14, 14, 626, 56), fill=(52, 54, 56))
    for i in range(29):
        x = 24 + i * 20.6
        for y in (16, 42):
            d.rectangle((x, y, x + 10, y + 12), fill=(190, 184, 160))
    return im


def artwork(a):
    main_board().save(f"{a}/kc85_mainboard.png")
    upper_board().save(f"{a}/kc85_upperboard.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    for n, c in PATCHES.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    top, low = supply_board()
    put("supply", top)
    put("supply_low", low)
    done = set()
    every = [(w, n) for _, w, _, _, n, _ in lay.CHIPS] + [(c[0], c[4]) for c in lay.UP_CHIPS] + [("B260D|X1", 16)]
    for w, n in sorted(every, key=lambda q: -q[1]):
        if (w, n) in done:
            continue
        done.add((w, n))
        big = n >= 24
        put(
            f"{w}{n}",
            rom(w)
            if w in ("U2732", "U2364", "M2764")
            else chip(13.9 if big else 6.3, n / 2 * 2.54 + 0.3, w.split("|"), big),
        )
    put("cloth", cloth())
    for words, _, _, w, h, up in lay.FILM:
        put(words + str(w), box_label(words.split("|"), h if up else w, w if up else h))
    tan, pale = PATCHES["bodyb"], PATCHES["bodyg"]
    b, y, n, o, g = (44, 116, 190), (222, 162, 44), (92, 48, 34), (214, 92, 40), (176, 52, 44)
    for name, bg, bands in (("b", tan, [(0.08, 0.2, b)]), ("y", tan, [(0.08, 0.2, y)]), ("n", tan, [(0.14, 0.26, n), (0.36, 0.44, (24, 22, 22)), (0.54, 0.62, n)]),
                            ("o", tan, [(0.12, 0.24, g), (0.34, 0.42, y), (0.52, 0.6, o)]), ("g", pale, [(0.18, 0.27, g), (0.36, 0.45, (30, 28, 28)), (0.54, 0.63, g)])):  # fmt: skip
        put(f"res_{name}", strip(64, 12, bg, bands))
    put("diode", strip(64, 12, (34, 34, 37), [(0.72, 0.84, (176, 178, 176))]))
    put("frolyt", can(["Frolyt", "1000/10"], 220, 260, (30, 30, 33), (190, 190, 186)))
    put(
        "elyt22",
        can(
            ["FROLYT", "+ Elyt 2200/16", "+ TGL 7198", "40/085/56"],
            330,
            390,
            PATCHES["canblue"],
            (18, 58, 92),
            (30, 116, 166),
        ),
    )
    put(
        "elyt47",
        can(
            ["FROLYT", "+ Elyt 4700/6,3", "+ TGL 7198", "40/085/56"],
            330,
            390,
            PATCHES["canblue"],
            (18, 58, 92),
            (30, 116, 166),
        ),
    )
    put("choke", choke())
    put("coil", coil())
    put("galv", sheet_metal(PATCHES["galv"], 1))
    put("tinplate", sheet_metal(PATCHES["can"], 2))
    put("ribbon", ribbon())
    put("idc", contacts(13, 2, PATCHES["white"]))
    put("comb", comb())
    lab = art.Image.new("RGB", (260, 44), PATCHES["greyplastic"])
    word(lab, 130, 22, "T 0,315 A", 34, (206, 206, 202))
    put("fuse", lab)
    at.im.convert("RGB").save(f"{a}/kc85_inside.png")
    return {"in_uv": uv, "in": rects}
