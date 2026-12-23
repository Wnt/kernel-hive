"""Artwork of what shows through the 4000D's glass: ASUS Maximus VI Formula, GeForce GTX 980 shroud, cooler marks.
Drawn in the pixel frame of the square-on photo of the built machine, whose board measures 585 x 731 px = 244 x 305 mm."""

import math

import art

PX = 585 / 244.0  # photo pixels a mm on the board
X0, Y0 = 507.0, 153.0  # its rear upper corner in the photo
K = 5.0  # art pixels a mm
G = (62, 82, 1503, 302)  # the graphics card's side in the enlarged photo (2.1 px a photo pixel)

# strokes of the squared capitals on a 4 x 6 grid, y down
GLYPH = {
    "G": [[(4, 1), (3.4, 0), (0.6, 0), (0, 0.8), (0, 5.2), (0.6, 6), (4, 6), (4, 3), (2.2, 3)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.4, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3.4, 3)]],
    "O": [[(0.6, 0), (3.4, 0), (4, 0.8), (4, 5.2), (3.4, 6), (0.6, 6), (0, 5.2), (0, 0.8), (0.6, 0)]],
    "R": [[(0, 6), (0, 0), (3.4, 0), (4, 0.7), (4, 2.6), (3.4, 3.3), (0, 3.3)], [(2.4, 3.3), (4, 6)]],
    "C": [[(4, 0), (0.6, 0), (0, 0.8), (0, 5.2), (0.6, 6), (4, 6)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "S": [[(4, 0), (0, 0), (0, 3), (4, 3), (4, 6), (0, 6)]],
    "U": [[(0, 0), (0, 5.2), (0.6, 6), (3.4, 6), (4, 5.2), (4, 0)]],
    "P": [[(0, 6), (0, 0), (4, 0), (4, 3.4), (0, 3.4)]],
    "M": [[(0, 6), (0, 0), (4, 0), (4, 6)], [(2, 0), (2, 6)]],
    "A": [[(0, 6), (0, 0.8), (0.6, 0), (4, 0), (4, 6)], [(0, 3.4), (4, 3.4)]],
    "I": [[(2, 0), (2, 6)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    " ": [],
}


def squared(s, h, w, t, gap, ink):
    """Line of squared capitals: height, letter width, stroke, gap, all in px."""
    ss = 3
    thin = 0.55  # a word space takes this much less than a letter
    im = art.Image.new(
        "RGBA", (round((len(s) - thin * s.count(" ")) * (w + gap) - gap + t) * ss, round(h + t) * ss), (*ink, 0)
    )
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(s):
        for ln in GLYPH[c]:
            pts = [
                (((i - thin * s[:i].count(" ")) * (w + gap) + t / 2 + x * w / 4) * ss, (t / 2 + y * h / 6) * ss)
                for x, y in ln
            ]
            d.line(pts, fill=(*ink, 255), width=round(t * ss), joint="curve")
            for q in (pts[0], pts[-1]):
                d.rectangle(
                    (q[0] - t * ss * 0.42, q[1] - t * ss * 0.42, q[0] + t * ss * 0.42, q[1] + t * ss * 0.42),
                    fill=(*ink, 255),
                )
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def one(u, v):  # first enlargement: upper half of the board
    return 490 + u / 2.5, 140 + v / 2.5


def two(u, v):  # second enlargement: the lower half
    return 430 + u / 2.1, 540 + v / 2.1


ARM, EDGE, LINE, BLK = (60, 60, 63), (88, 88, 92), (44, 44, 47), (22, 22, 24)


class Sheet:
    def __init__(self):
        self.im = art.Image.new("RGB", (round(244 * K), round(305 * K)), BLK)
        self.d = art.ImageDraw.Draw(self.im)
        self.seed = 5

    def q(self, p):
        return (p[0] - X0) / PX * K, (p[1] - Y0) / PX * K

    def poly(self, f, pts, c, edge=None, w=2):
        a = [self.q(f(*p)) for p in pts]
        self.d.polygon(a, fill=c)
        if edge:
            self.d.line([*a, a[0]], fill=edge, width=w)

    def line(self, f, pts, c, w=2):
        self.d.line([self.q(f(*p)) for p in pts], fill=c, width=w)

    def box(self, f, x0, y0, x1, y1, c, r=0, edge=None):
        a, b = self.q(f(x0, y0)), self.q(f(x1, y1))
        self.d.rounded_rectangle((*a, *b), r, fill=c, outline=edge, width=2)

    def dot(self, f, x, y, r, c, edge=None):
        a, r = self.q(f(x, y)), r * K
        self.d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=c, outline=edge, width=3)

    def rnd(self, n):
        self.seed = (self.seed * 1103515245 + 12345) % 2147483648
        return (self.seed >> 8) % n

    def parts(self, f, x0, y0, x1, y1, n):
        """Filler of small resistors, capacitors and chips on bare board."""
        for _ in range(n):
            x, y = x0 + self.rnd(1000) / 1000 * (x1 - x0), y0 + self.rnd(1000) / 1000 * (y1 - y0)
            w, h = ((9, 5), (5, 9), (12, 7), (20, 18))[self.rnd(4) if self.rnd(4) else 3]
            c = ((118, 112, 100), (70, 66, 60), (150, 148, 144), (36, 36, 39))[self.rnd(4)]
            self.box(f, x, y, x + w, y + h, c if w < 20 else (32, 32, 35), 1, (92, 90, 84) if w >= 20 else None)

    def screw(self, f, x, y):
        self.dot(f, x, y, 4.2, (14, 14, 15), (96, 96, 98))
        self.dot(f, x, y, 2.6, (40, 40, 42), (120, 120, 122))
        self.dot(f, x, y, 1.0, (8, 8, 8))

    def text(self, f, s, x, y, mm, c, rot=0, spec="Lato:medium"):
        t = art.text(s, spec, mm * K * 1.36, c, 1)
        t = t.rotate(rot, expand=True)
        a = self.q(f(x, y))
        self.im.paste(t, (round(a[0] - t.width / 2), round(a[1] - t.height / 2)), t)

    def pins(self, f, x0, y0, x1, y1, nx, ny, c=(150, 144, 120)):
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny
                a = self.q(f(x, y))
                self.d.rectangle((a[0] - 2, a[1] - 2, a[0] + 2, a[1] + 2), fill=c)


def board():
    s = Sheet()
    p, b = s.poly, s.box
    s.parts(one, 45, 35, 470, 180, 150)
    s.parts(two, 170, 600, 1375, 715, 330)
    s.parts(two, 1312, 520, 1378, 610, 26)
    s.parts(one, 1395, 60, 1490, 330, 40)
    s.parts(one, 1050, 150, 1105, 1000, 60)
    # power sockets, screws and the red button of the upper edge
    for x0, x1, n in ((100, 210, 4), (280, 335, 2), (360, 465, 4)):
        b(one, x0, 32, x1, 100, (14, 14, 15), 4, (70, 70, 72))
        s.pins(one, x0 + 4, 38, x1 - 4, 95, n, 2, (52, 52, 54))
    s.text(one, "EATX12V", 58, 110, 1.6, (196, 196, 194), 90)
    # armour plate
    p(one, [(930, 100), (1330, 100), (1330, 20), (1395, 110), (1395, 330), (1480, 345), (1490, 520), (1395, 540), (1380, 900), (1495, 900), (1495, 1050),
            (560, 1050), (190, 1050), (0, 1050), (0, 960), (190, 880), (470, 880), (900, 880), (1050, 100)], ARM, EDGE)  # fmt: skip
    p(two, [(260, 0), (1385, 0), (1310, 300), (1310, 590), (1235, 630), (960, 625), (930, 570), (260, 590)], ARM, EDGE)
    p(two, [(160, 300), (245, 300), (245, 520), (205, 580), (160, 540)], (20, 20, 21), (60, 60, 62))
    t = squared("SUPREMEFX", 22, 13, 4.6, 5.5, (206, 40, 40)).rotate(90, expand=True)
    a = s.q(two(192, 420))
    s.im.paste(t, (round(a[0] - t.width / 2), round(a[1] - t.height / 2)), t)
    s.line(two, [(236, 430), (236, 535)], (150, 30, 32), 5)
    # heat sinks: rear cover, the slanted sink over the supply, its ribs and ring
    p(
        one,
        [(35, 185), (110, 185), (165, 480), (165, 680), (190, 860), (190, 965), (35, 965)],
        (46, 46, 49),
        (84, 84, 88),
        3,
    )
    s.line(one, [(150, 185), (163, 480), (40, 760)], (78, 78, 82), 3)
    p(
        one,
        [
            (190, 300),
            (520, 25),
            (830, 40),
            (930, 75),
            (900, 160),
            (470, 160),
            (470, 760),
            (445, 878),
            (225, 878),
            (190, 800),
        ],
        (50, 50, 53),
        (86, 86, 90),
        3,
    )
    p(one, [(600, 140), (690, 52), (850, 70), (850, 140)], (26, 26, 28), (74, 74, 78), 3)
    p(one, [(225, 455), (385, 315), (385, 765), (350, 797), (240, 797), (215, 720)], (26, 26, 28), (74, 74, 78), 3)
    for i in range(5):
        s.line(one, [(232, 500 + 37 * i), (384, 360 + 37 * i)], (78, 78, 82), 6)
    for x, y in ((318, 733), (790, 110)):
        s.dot(one, x, y, 7.4, (20, 20, 21), (84, 84, 88))
        s.dot(one, x, y, 5.6, (34, 34, 36))
    # the upper right corner: code display, buttons
    b(one, 1130, 38, 1325, 62, (26, 26, 28))
    s.pins(one, 1130, 42, 1325, 58, 9, 1, (204, 198, 176))
    b(one, 1333, 50, 1422, 100, (96, 98, 98), 3)
    s.text(one, "8.8.", 1377, 75, 4.6, (122, 126, 126), 0, "Lato:bold:italic")
    s.dot(one, 1455, 138, 6.6, (196, 26, 32), (214, 208, 206))
    s.text(one, "START", 1455, 138, 1.9, (240, 226, 222), 0, "Lato:bold")
    s.dot(one, 1455, 216, 4.8, (24, 24, 25), (214, 212, 208))
    s.dot(one, 952, 64, 2.6, (150, 30, 34), (180, 176, 170))
    # memory sockets: dark red, black, the fitted module, black
    for x, c in ((1105, (120, 26, 32)), (1162, (28, 28, 30)), (1218, (120, 26, 32)), (1280, (28, 28, 30))):
        b(one, x, 130, x + 44, 188, (214, 210, 200), 3)
        b(one, x, 188, x + 44, 990, c, 2, (12, 12, 13))
        s.line(one, [(x + 22, 200), (x + 22, 985)], (12, 12, 13), 5)
        for v in range(200, 980, 10):
            s.line(one, [(x + 8, v), (x + 14, v)], tuple(min(255, q + 30) for q in c), 1)
            s.line(one, [(x + 30, v), (x + 36, v)], tuple(min(255, q + 30) for q in c), 1)
        b(one, x, 985, x + 44, 1035, (214, 210, 200), 3)
    # main power socket, USB 3 header, SATA
    b(one, 1395, 540, 1492, 888, (13, 13, 14), 3, (66, 66, 68))
    s.pins(one, 1402, 550, 1485, 880, 2, 12, (48, 48, 50))
    b(one, 1376, 938, 1420, 1050, (122, 26, 40), 2, (70, 12, 20))
    s.pins(one, 1380, 945, 1416, 1045, 2, 9, (190, 170, 120))
    for i in range(3):
        b(two, 1324, 272 + i * 84, 1384, 352 + i * 84, (196, 38, 46), 1, (120, 18, 24))
    # expansion sockets: windows in the armour, then the sockets
    for v0, v1, v2, v3 in ((0, 38, -40, 26), (290, 350, 293, 335), (490, 555, 498, 540)):
        p(two, [(300, v0), (580, v0), (520, v1), (280, v1), (280, v0 + 20)], (24, 24, 26), EDGE)
        b(two, 366, v2, 500, v3, (36, 36, 39), 2, (70, 70, 74))
        s.pins(two, 372, v2 + 6, 494, v3 - 6, 18, 2, (92, 88, 78))
    for v0, v1, v2 in ((370, 465, 397), (575, 670, 601)):
        p(
            two,
            [
                (290, v0 + 20),
                (830, v0 + 20),
                (870, v0 - 8),
                (942, v0 - 8),
                (942, v1),
                (850, v1),
                (820, v1 - 10),
                (300, v1 - 10),
                (280, v1 - 25),
            ],
            (24, 24, 26),
            EDGE,
        )
        b(two, 363, v2, 820, v2 + 40, (190, 34, 46), 2, (120, 18, 26))
        for q in (12, 28):
            s.pins(two, 372, v2 + q - 5, 812, v2 + q + 5, 82, 1, (236, 112, 116))
        b(two, 812, v2 + 8, 880, v2 + 32, (196, 40, 52), 1)
        p(
            two,
            [(845, v2 + 10), (866, v2 - 18), (924, v2 - 18), (924, v2 + 58), (866, v2 + 58), (845, v2 + 30)],
            (222, 218, 206),
            (150, 146, 136),
        )
        s.dot(two, 325, v2 + 48, 2.6, (206, 204, 196))
    for x, y in ((252, 608), (288, 608), (324, 610), (324, 648), (324, 684), (320, 505), (320, 530), (1030, 652)):
        s.dot(two, x, y, 2.9, (196, 194, 188), (232, 230, 224))
    # chipset sink with its slanted grooves
    p(two, [(960, 300), (1285, 300), (1285, 440), (1250, 478), (995, 478), (960, 440)], (52, 52, 55), EDGE, 3)
    p(two, [(972, 306), (1262, 306), (1262, 435), (1240, 466), (1000, 466), (972, 432)], (24, 24, 25))
    for x in range(6):
        s.line(
            two,
            [(960 + 70 * x, 470), (1100 + 70 * x, 330)] if x < 3 else [(960 + 70 * x, 440), (1100 + 40 * x, 330)],
            (54, 54, 57),
            4,
        )
    for v in (345, 372, 402):
        s.line(two, [(972, v), (1262, v)], (12, 12, 13), 4)
    s.line(two, [(300, 80), (540, 80), (560, 55), (850, 55)], LINE, 3)
    s.line(two, [(515, 588), (568, 530), (830, 530), (880, 575)], LINE, 3)
    s.line(two, [(710, 388), (735, 368), (850, 368)], LINE, 3)
    s.line(two, [(1010, 605), (1130, 605), (1290, 460)], LINE, 3)
    t = squared("MAXIMUS VI FORMULA", 17, 17, 2.6, 3.6, (32, 32, 34))
    a = s.q(two(775, 326))
    s.im.paste(t, (round(a[0] - t.width / 2), round(a[1] - t.height / 2)), t)
    # headers along the lower edge
    for x0, x1, v in (
        (385, 450, 685),
        (625, 755, 685),
        (765, 830, 685),
        (835, 878, 685),
        (888, 940, 685),
        (948, 1022, 685),
        (1045, 1118, 678),
        (1125, 1180, 685),
    ):
        b(two, x0, v, x1, v + 26, (18, 18, 19), 1, (70, 70, 72))
        s.pins(two, x0 + 3, v + 3, x1 - 3, v + 23, max(3, round((x1 - x0) / 11)), 2)
    b(two, 480, 658, 610, 720, (30, 30, 32), 2, (96, 96, 98))
    b(two, 480, 684, 604, 700, (214, 212, 204))
    b(two, 520, 678, 566, 706, (30, 30, 32), 2)
    b(two, 178, 703, 380, 721, (216, 214, 208))
    b(two, 1330, 672, 1375, 712, (150, 148, 142), 2)
    s.dot(two, 1352, 692, 2.6, (22, 22, 23))
    for w, x, v in (("ROG_EXT", 952, 716), ("USB1112", 1050, 718), ("TB_HEADER", 795, 716), ("DirectKey", 1350, 665)):
        s.text(two, w, x, v, 1.3, (190, 190, 186))
    s.text(two, "SATA6G_E12", 1378, 565, 1.4, (190, 190, 186), 90)
    for f, x, y in ((one, 230, 70), (one, 1022, 66), (one, 1458, 64), (one, 95, 1013), (one, 1018, 1008), (one, 1455, 1012), (two, 207, 640), (two, 985, 640),
                    (two, 1352, 638)):  # fmt: skip
        s.screw(f, x, y)
    return s.im


def card():
    """Side of the graphics card towards the glass."""
    k = 1.3
    w, h = G[2] - G[0], G[3] - G[1]
    im = art.Image.new("RGB", (round(w * k * 2), round(h * k * 2)), (34, 34, 36))
    d = art.ImageDraw.Draw(im)

    def q(*pts):
        return [((x - G[0]) * k * 2, (y - G[1]) * k * 2) for x, y in pts]

    d.polygon(q((62, 82), (1503, 82), (1503, 96), (62, 100)), fill=(24, 24, 26))  # backplate
    for x in (895, 1130, 1195, 1430):
        d.line(q((x, 84), (x + 6, 104)), fill=(8, 8, 9), width=5)
    d.polygon(q((62, 101), (1500, 108), (1500, 118), (62, 114)), fill=(92, 92, 66))  # edge of the printed circuit
    d.line(q((120, 108), (400, 110)), fill=(196, 158, 84), width=8)
    alu, lit = (168, 167, 162), (206, 205, 200)
    d.polygon(
        q(
            (62, 180),
            (130, 180),
            (130, 204),
            (410, 212),
            (462, 128),
            (1178, 134),
            (1252, 213),
            (1480, 213),
            (1500, 186),
            (1500, 280),
            (1480, 302),
            (62, 296),
        ),
        fill=alu,
    )
    d.line(q((130, 204), (410, 212)), fill=(230, 229, 224), width=5)
    d.polygon(q((382, 206), (462, 129), (1178, 134), (1254, 213), (1180, 230), (478, 224)), fill=(186, 185, 180))
    d.line(q((382, 206), (462, 129), (1178, 134), (1254, 213)), fill=lit, width=5)
    d.polygon(
        q(
            (474, 212),
            (550, 142),
            (1088, 146),
            (1172, 230),
            (1290, 236),
            (1310, 268),
            (1280, 302),
            (905, 298),
            (860, 230),
            (480, 226),
        ),
        fill=(32, 32, 34),
    )
    d.polygon(q((860, 230), (1172, 230), (1290, 236), (1310, 268), (1280, 302), (905, 298)), fill=(16, 16, 17))
    d.line(q((352, 230), (290, 296)), fill=(96, 95, 92), width=5)
    d.line(q((352, 230), (860, 230), (905, 298)), fill=(108, 107, 104), width=5)
    d.polygon(
        q(
            (62, 118),
            (1500, 121),
            (1500, 184),
            (1482, 210),
            (1256, 210),
            (1180, 132),
            (460, 126),
            (384, 204),
            (134, 200),
            (134, 178),
            (62, 178),
        ),
        fill=(38, 38, 40),
    )
    d.polygon(q((130, 116), (394, 118), (376, 144), (136, 142)), fill=(26, 26, 28))
    d.polygon(q((178, 178), (206, 178), (216, 200), (190, 200)), fill=(12, 12, 13))
    d.rectangle((*q((1268, 122))[0], *q((1436, 208))[0]), fill=(13, 13, 14))
    for x, y, r in ((453, 176, 16), (1184, 182, 16), (99, 155, 12)):
        (u, v), r = q((x, y))[0], r * k * 2
        d.ellipse(
            (u - r, v - r, u + r, v + r),
            fill=(150, 146, 138) if r > 35 else (24, 24, 25),
            outline=(80, 78, 74),
            width=5,
        )
        d.ellipse((u - r * 0.4, v - r * 0.4, u + r * 0.4, v + r * 0.4), fill=(46, 44, 42))
    t = squared("GEFORCE GTX", 47, 33, 10.5, 12.6, (184, 232, 56))
    t = t.resize((round(486 * k * 2), round(57 * k * 2)), art.Image.LANCZOS)
    u, v = q((575, 154))[0]
    im.paste(art.Image.new("RGB", t.size, (12, 13, 10)), (round(u) + 5, round(v) + 6), t)
    im.paste(t, (round(u), round(v)), t)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def fins():
    """Edge of the cooler's stack: 45 fins with dark gaps."""
    im = art.Image.new("RGB", (450, 60), (30, 30, 31))
    d = art.ImageDraw.Draw(im)
    for i in range(45):
        d.rectangle((i * 10, 0, i * 10 + 3, 60), fill=(168, 170, 172))
    return im


# The cooler's stamped name, traced from the photo at 12 pixels a photo pixel, turned so that it reads. Letters are given
# upright (their base line is 700) and leaned over by SLANT.
SLANT, NAME = 0.41, (100, 110, 1870, 850)
BARS = [  # x0, y0, x1, y1 of upright strokes
    (50, 460, 252, 522), (131, 500, 181, 704), (247, 525, 297, 700), (488, 560, 537, 700), (580, 525, 627, 700), (692, 560, 740, 700),
    (884, 525, 932, 748), (965, 525, 1012, 655), (1090, 525, 1137, 697), (1190, 525, 1236, 697), (1190, 458, 1236, 497), (1285, 458, 1331, 695), (1380, 458, 1430, 692),
]  # fmt: skip
BENDS = [  # centre line and width
    ([(272, 600), (290, 560), (325, 545), (368, 550)], 46), ([(405, 575), (425, 548), (470, 545), (500, 560), (512, 590)], 44),
    ([(500, 612), (440, 616), (412, 640), (414, 664), (440, 678), (480, 672), (505, 645)], 42), ([(604, 590), (630, 555), (670, 545), (705, 555), (716, 590)], 46),
    ([(905, 560), (860, 545), (815, 560), (790, 610), (795, 655), (825, 678), (870, 670), (900, 640)], 46), ([(988, 640), (1000, 668), (1035, 675), (1080, 660), (1110, 630)], 46),
]  # fmt: skip
THREE = [(1380, 140), (1835, 140), (1725, 375), (1772, 415), (1812, 470), (1838, 535), (1846, 600), (1835, 665), (1808, 725), (1765, 775), (1705, 812), (1640, 832), (1570, 834), (1465, 800),
         (1455, 705), (1500, 730), (1550, 744), (1600, 748), (1650, 738), (1695, 710), (1728, 665), (1745, 610), (1744, 555), (1725, 505), (1692, 470), (1645, 448), (1570, 440), (1665, 245), (1385, 240)]  # fmt: skip
REV = [[(1172, 272), (1130, 420)], [(1172, 285), (1255, 285), (1262, 320), (1235, 345), (1160, 350)], [(1215, 345), (1245, 420)], [(1335, 272), (1292, 420)],
       [(1335, 285), (1425, 285)], [(1315, 346), (1395, 346)], [(1295, 407), (1390, 407)], [(1455, 270), (1492, 412), (1575, 270)]]  # fmt: skip


def stamped():
    """The name as the photo shows it: nothing but the shadowed and the lit edges of a shape in bare metal."""
    import numpy as np
    from PIL import ImageFilter

    from machines.c4000d_art import curve

    k, ss = 13 * 0.0323, 3  # 13 pixels a mm
    x0, y0, x1, y1 = NAME
    q = k * ss
    size = (round((x1 - x0) * q), round((y1 - y0) * q))

    def draw(shapes):
        im = art.Image.new("L", size, 0)
        d = art.ImageDraw.Draw(im)
        for pts, w in shapes:
            p = [((x - x0) * q, (y - y0) * q) for x, y in pts]
            if not w:
                d.polygon(p, fill=255)
                continue
            d.line(p, fill=255, width=round(w * q), joint="curve")
        return im

    def lean(pts):
        return [(x + SLANT * (700 - y), y) for x, y in pts]

    letters = [(lean([(a, b), (c, b), (c, e), (a, e)]), 0) for a, b, c, e in BARS] + [(lean(p), w) for p, w in BENDS]
    ring = [(1592 + 56 * math.cos(t / 5) + 0.3 * 78 * math.sin(t / 5), 603 - 78 * math.sin(t / 5)) for t in range(32)]
    dark, lit = np.zeros(size[::-1]), np.zeros(size[::-1])
    for shapes in (letters, [(curve(THREE), 0)], [(ring, 0)], [(p, 30) for p in REV]):
        hole = shapes[0][0] is ring
        a = np.asarray(draw(shapes).filter(ImageFilter.GaussianBlur(1.7 * ss)), float) / 255
        gy, gx = np.gradient(-a if hole else a)
        g = np.hypot(gx, gy) + 1e-9
        nx, ny = -gx / g, -gy / g  # outward from the letter
        edge = np.clip(g / (g.max() * 0.75), 0, 1)
        shade = 0.10 + 0.9 * np.abs(nx) * (0.62 + 0.38 * (-0.5 * nx - 0.85 * ny))
        dark = np.maximum(dark, edge * shade)
        lit = np.maximum(lit, np.roll(edge, (ss * 3, ss * 3), (0, 1)) * 0.35)
    alpha = np.clip(dark * 0.95 + lit * (1 - dark), 0, 1)
    tone = np.where(dark * 0.95 > lit * 0.6, 34, 236)
    pic = np.dstack([tone, tone, tone + 2, alpha * 255]).astype("uint8")
    return art.Image.fromarray(pic, "RGBA").resize((size[0] // ss, size[1] // ss), art.Image.LANCZOS)


def decals(put, sail):
    """Prints for the see-through sheet: the stamped name on the cooler's top fin."""
    put("tranq", stamped())


def sheet(a, out):
    at = art.Atlas(2048, 2048, (20, 20, 21, 255))
    for name, pic in (("card", card()), ("board", board()), ("fins", fins())):
        out[name] = (at.add(pic.convert("RGB")), pic.width / pic.height)
    from machines.c4000d_art import SWATCH

    for name, c in SWATCH.items():
        out["in_" + name] = (at.add(art.Image.new("RGB", (16, 16), c)), 1)
    at.im.convert("RGB").save(f"{a}/c4_in.png")
