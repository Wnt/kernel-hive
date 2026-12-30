"""Commodore marks drawn as outlines (Pillow only): the C= emblem, the lower-case word mark, "plus/4" and "1551".

Traced from square-on photographs, in their pixels: the word and "1551" from the front of a 1551
(open-sources-2026-12-22/plus4/ch-32124-105735.jpg), "plus/4" and the emblem from the white rating
plate (ebay-2026-12-22/plus-4/267855432066/12.webp). No typeface is used for any of them.
"""

import math

import art

SS = 4


def superellipse(x0, y0, x1, y1, r, n=9, p=2.5):
    """Rounded box whose corners are a little squarer than a circle, like the letters of the word mark."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            c, s = math.cos(a), math.sin(a)
            pts.append((cx + r * math.copysign(abs(c) ** (2 / p), c), cy + r * math.copysign(abs(s) ** (2 / p), s)))
    return pts


class Pen:
    """Adds (ink 255) and removes (0) shapes given in the photo's pixels."""

    def __init__(self, box, scale):
        self.box, self.k, self.x0 = box, scale * SS, box[0]
        size = (math.ceil((box[2] - box[0]) * self.k), math.ceil((box[3] - box[1]) * self.k))
        self.im = art.Image.new("L", size, 0)
        self.d = art.ImageDraw.Draw(self.im)

    def poly(self, pts, ink=255):
        self.d.polygon([((x - self.box[0]) * self.k, (y - self.box[1]) * self.k) for x, y in pts], fill=ink)

    def shift(self, dx):
        """Moves the following shapes right by dx photo pixels."""
        self.box = (self.x0 - dx, *self.box[1:])

    def round(self, x0, y0, x1, y1, r, ink=255):
        self.poly(superellipse(x0, y0, x1, y1, r), ink)

    def rect(self, x0, y0, x1, y1, ink=255):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ink)

    def done(self):
        return self.im.resize((self.im.width // SS, self.im.height // SS), art.Image.LANCZOS)


WORD = (42, 452, 1850, 644)


def _o(p, x0, x1, y0=505, y1=644):
    p.round(x0, y0, x1, y1, 58)
    p.round(x0 + 43, y0 + 38, x1 - 43, y1 - 38, 22, 0)


def word(scale, gap=0):
    """The word mark; `scale` is output pixels per photo pixel. `gap` widens the letter spacing: the
    badge of the computer is set looser than that of the drive."""
    p = Pen((*WORD[:2], WORD[2] + 8 * gap, WORD[3]), scale)
    _o(p, 42, 207)
    p.rect(150, 564, 210, 586, 0)  # the mouth of the c
    p.shift(gap)
    _o(p, 215, 382)
    for n, x in enumerate((392, 672)):
        p.shift(gap * (n + 2))
        p.round(x + 20, 505, x + 158, 640, 42)
        p.round(x + 126, 505, x + 266, 640, 46)
        p.rect(x + 20, 575, x + 266, 640)
        p.rect(x, 508, x + 46, 640)
        for a in (x + 46, x + 156):
            p.round(a, 545, a + 64, 700, 20, 0)
        p.poly([(x + 46, 505), (x + 70, 505), (x + 46, 520)], 0)
    p.shift(gap * 4)
    _o(p, 955, 1130)
    p.shift(gap * 5)
    _o(p, 1142, 1320)
    p.rect(1274, 452, 1320, 640)
    p.shift(gap * 6)
    _o(p, 1332, 1508)
    p.shift(gap * 7)
    p.round(1540, 505, 1665, 640, 46)  # r
    p.round(1565, 546, 1626, 700, 18, 0)
    p.rect(1600, 577, 1670, 650, 0)
    p.rect(1520, 508, 1565, 640)
    p.poly([(1565, 505), (1588, 505), (1565, 519)], 0)
    p.shift(gap * 8)
    p.round(1680, 505, 1850, 644, 58)  # e
    p.round(1722, 538, 1808, 563, 11, 0)
    p.round(1722, 585, 1822, 609, 11, 0)
    p.rect(1790, 585, 1852, 597, 0)
    return p.done()


PLUS4 = (66, 1240, 1810, 1636)


def plus4(scale):
    p = Pen(PLUS4, scale)
    p.round(74, 1328, 366, 1542, 82)
    p.rect(68, 1334, 136, 1634)
    p.poly([(136, 1326), (190, 1326), (136, 1342)], 0)
    p.round(134, 1378, 292, 1488, 40, 0)
    p.poly([(410, 1246), (464, 1246), (474, 1536), (402, 1536)])
    p.round(512, 1290, 780, 1542, 80)
    p.rect(500, 1280, 810, 1334, 0)
    p.rect(738, 1334, 804, 1536)
    p.round(582, 1250, 738, 1486, 44, 0)
    p.poly([(690, 1545), (738, 1522), (738, 1545)], 0)
    # s: two stacked lobes with their mouths on opposite sides
    p.round(838, 1326, 1112, 1452, 56)
    p.round(836, 1410, 1130, 1538, 56)
    p.round(912, 1370, 1130, 1408, 17, 0)
    p.poly([(1060, 1370), (1140, 1384), (1140, 1428), (1060, 1407)], 0)
    p.round(836, 1458, 1050, 1494, 17, 0)
    p.poly([(826, 1451), (890, 1459), (890, 1470), (826, 1478)], 0)
    p.poly([(1334, 1246), (1354, 1246), (1140, 1634), (1116, 1626)])
    p.poly([(1608, 1240), (1745, 1240), (1745, 1474), (1808, 1474), (1808, 1552), (1745, 1552), (1745, 1630), (1645, 1630), (1645, 1552), (1320, 1552), (1315, 1412)])
    p.poly([(1645, 1336), (1645, 1476), (1408, 1476)], 0)
    return p.done()


STRIP4 = (88, 92, 1190, 326)


def strip4(scale):
    """"plus/4" of the name strip: lighter and wider set than on the rating plate. Traced from
    .../267855432066/01.webp, tenths of its pixels from (770, 290)."""
    p = Pen(STRIP4, scale)
    p.round(104, 150, 272, 283, 48)
    p.rect(92, 150, 135, 325)
    p.poly([(135, 146), (158, 146), (135, 153)], 0)
    p.round(134, 186, 232, 247, 24, 0)
    p.rect(309, 103, 350, 279)
    p.round(382, 120, 540, 283, 48)  # u
    p.rect(376, 110, 560, 153, 0)
    p.rect(512, 153, 553, 279)
    p.round(422, 110, 512, 245, 26, 0)
    p.rect(422, 110, 512, 160, 0)
    p.poly([(478, 285), (512, 268), (512, 285)], 0)
    p.round(590, 150, 754, 232, 38)  # s
    p.round(588, 200, 757, 284, 38)
    p.round(631, 183, 770, 201, 8, 0)
    p.poly([(712, 183), (775, 183), (775, 232), (748, 211), (712, 201)], 0)
    p.round(574, 232, 714, 250, 8, 0)
    p.poly([(574, 200), (594, 222), (628, 232), (628, 246), (574, 246)], 0)
    p.poly([(904, 92), (934, 92), (806, 320), (776, 320)])
    p.poly([(1040, 108), (1146, 108), (1146, 239), (1188, 239), (1188, 281), (1146, 281), (1146, 326), (1092, 326), (1092, 284), (918, 284), (913, 226)])
    p.poly([(1092, 148), (1092, 240), (966, 240)], 0)
    return p.done()


N1551 = (74, 803, 880, 1062)


def n1551(scale):
    p = Pen(N1551, scale)
    p.rect(75, 803, 152, 1050)
    p.rect(800, 814, 878, 1062)
    for dx, dy in ((0, 0), (308, 7)):
        q = [dx, dy, dx, dy]
        p.round(*(a + b for a, b in zip((182, 888, 466, 1055), q, strict=True)), 66)
        p.rect(190 + dx, 850 + dy, 330 + dx, 956 + dy)
        p.rect(190 + dx, 805 + dy, 450 + dx, 864 + dy)
        p.rect(250 + dx, 864 + dy, 470 + dx, 889 + dy, 0)
        p.round(*(a + b for a, b in zip((246, 940, 396, 1000), q, strict=True)), 24, 0)
        p.rect(176 + dx, 956 + dy, 262 + dx, 972 + dy, 0)
    return p.done()


EMBLEM = (85, 1003, 471, 1351)


def emblem(scale):
    p = Pen(EMBLEM, scale)
    cx, cy, r = 258.5, 1177, 173.5

    def disc(q, ink):
        p.poly([(cx + q * math.cos(math.tau * i / 96), cy + q * math.sin(math.tau * i / 96)) for i in range(96)], ink)

    disc(r, 255)
    disc(100, 0)
    p.rect(305, 990, 480, 1360, 0)
    for s in (-1, 1):
        p.poly([(311, cy + s * 7), (398, cy + s * 7), (471, cy + s * 80), (311, cy + s * 80)])
    return p.done()


def ink(mask, w=None, h=None):
    """Mask scaled to w (and h) pixels."""
    if w is None:
        w = mask.width * h / mask.height
    if h is None:
        h = mask.height * w / mask.width
    return mask.resize((max(1, round(w)), max(1, round(h))), art.Image.LANCZOS)


def put(im, mask, x, y, w, h, color):
    m = ink(mask, w, h)
    im.paste(color, (round(x), round(y)), m)
