"""Stickers on the front of the Deskpro EN, the approval label under it and the face of its PS/2 sockets. Every stroke is drawn
from points read off listing 820000800004, photo 01, and video frames gq_pBDOTGX0 01m50s and 03m15s; no picture data is used."""

import math

import art
from machines.deskproen_kit import curve

K = 26 * 3
BLACK = (22, 23, 26)
RED, BLUE, GREEN, GOLD = (214, 84, 60), (92, 128, 186), (72, 150, 70), (222, 156, 62)
TEAL = (26, 62, 72)


class Sheet:
    def __init__(self, w, h, r, fill, k=K):
        self.w, self.h, self.k = w, h, k
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
        self.d = art.ImageDraw.Draw(self.im)
        self.d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=fill)

    def poly(self, pts, ink):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=ink)

    def dot(self, x, y, r, ink):
        self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=ink)

    def stroke(self, pts, ink):
        """Smooth line through (x, y, width) points."""
        n = len(pts)
        fs = [curve([(i, p[j]) for i, p in enumerate(pts)]) for j in range(3)]
        for i in range((n - 1) * 60 + 1):
            x, y, t = (f(i / 60) for f in fs)
            self.dot(x, y, t / 2, ink)

    def set(self, s, x, base, cap, width, spec, ink=BLACK):
        """A line of type with its capitals `cap` high on `base`, run out to `width`."""
        f = art.font(spec, 300)
        ch = -f.getbbox("H", anchor="ls")[1]
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls", stroke_width=5)
        im = art.Image.new("RGBA", (x1 - x0, y1 - y0), (*ink, 0))
        art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=(*ink, 255), anchor="ls", stroke_width=5)
        q = cap * self.k / ch
        im = im.resize((round(width * self.k), max(1, round(im.height * q))), art.Image.LANCZOS)
        self.im.alpha_composite(im, (round(x * self.k), round(base * self.k + y0 * q)))

    def done(self):
        return self.im.resize((self.im.width // 3, self.im.height // 3), art.Image.LANCZOS)


def sx(px):
    """Millimetres along the front from the pixels of frame 01m50s: 9.37 to the millimetre both ways."""
    return px / 9.37


# upper and lower edge of the flag, in pixels from the sticker's corner, by the distance from its left edge
TOP = curve([(20, 54), (40, 59), (62, 62), (76, 60), (92, 53), (115, 47), (135, 48), (156, 53)])
LOW = curve([(20, 141), (40, 147), (62, 152), (76, 150), (92, 146), (115, 143), (135, 146), (156, 153)])


def windows():
    p = Sheet(sx(185), sx(276), 0.9, (202, 204, 206, 255), 20 * 3)

    def cell(x0, x1, v0, v1, ink):
        xs = [x0 + (x1 - x0) * i / 10 for i in range(11)]
        y = lambda x, v: TOP(x) + (LOW(x) - TOP(x)) * v  # noqa: E731
        p.poly([(sx(x), sx(y(x, v0))) for x in xs] + [(sx(x), sx(y(x, v1))) for x in reversed(xs)], ink)

    cell(91, 156, 0, 1, BLACK)
    for x0, x1, v0, v1, c in ((92, 113, 0.12, 0.455, RED), (122, 144, 0.13, 0.43, GREEN), (92, 113, 0.545, 0.87, BLUE), (123, 145, 0.55, 0.86, GOLD)):
        cell(x0, x1, v0, v1, c)
    rows = (BLACK, RED, RED, BLACK, BLUE, BLUE, BLACK)
    for x, w, h in ((21, 5, 0.05), (31, 7, 0.06), (42, 9, 0.075), (53, 10, 0.09), (65, 11, 0.105), (78, 12, 0.125)):
        for i, c in enumerate(rows):
            v = i * 0.1475 + (0.115 - h) / 2
            cell(x, x + w, max(0, v), min(1, v + h), BLACK if x > 77 else c)
    t = "Nimbus Sans"
    p.set("®", sx(159), sx(150), 0.7, 0.8, t)
    for text, x, base, cap, w, f in (("Designed for", 20, 40, 17, 135, t), ("Microsoft®", 21, 181, 18, 148, t), ("Windows®2000", 21, 206, 13.5, 134, t), ("Professional", 21, 227, 13, 134, t),
                                     ("Windows NT®", 21, 250, 13, 146, t), ("Workstation 4.0", 21, 265, 11.5, 134, t)):  # fmt: skip
        p.set(text, sx(x), sx(base), sx(cap), sx(w), f)
    for y in (189, 234):
        p.poly([(sx(21), sx(y)), (sx(155), sx(y)), (sx(155), sx(y + 1.5)), (sx(21), sx(y + 1.5))], BLACK)
    return p.done()


def intel():
    p = Sheet(sx(185), sx(219), 0.8, (190, 197, 202, 255), 20 * 3)

    def s(pts, t=20):
        """Strokes in the pixels of listing 820000800004, photo 01, set to the size and place the frame shows."""
        p.stroke([(sx(14 + (q[0] - 995) * 0.262), sx(28 + (q[1] - 170) * 0.327), sx((q[2] if len(q) > 2 else t) * 0.27)) for q in pts], TEAL)

    s([(1488, 206, 42), (1410, 192, 46), (1320, 198, 42), (1190, 235, 36), (1070, 312, 30), (1008, 410, 26), (1026, 492, 22), (1100, 556, 20), (1230, 584, 20), (1370, 568, 20),
       (1500, 512, 22), (1566, 430, 24), (1552, 348, 30), (1505, 294, 36), (1430, 266, 40)])  # fmt: skip
    p.dot(sx(14 + (1432 - 995) * 0.262), sx(28 + (267 - 170) * 0.327), 0.32, (190, 197, 202))
    for line in (
        [(1096, 380), (1090, 450)], [(1097, 350, 26), (1099, 350, 26)],  # i
        [(1134, 350), (1128, 428)], [(1130, 378), (1156, 348), (1176, 362), (1172, 420)],  # n
        [(1216, 296), (1212, 380), (1218, 410), (1232, 408)], [(1184, 326), (1252, 308)],  # t
        [(1256, 362), (1298, 346), (1292, 316), (1264, 322), (1252, 360), (1268, 390), (1306, 374)],  # e
        [(1340, 252, 26), (1330, 384, 26)],  # l
        [(1180, 488), (1172, 538)], [(1181, 458, 26), (1183, 458, 26)],  # i
        [(1218, 458), (1214, 532)], [(1216, 484), (1242, 456), (1264, 470), (1260, 526)],  # n
        [(1334, 444), (1302, 440), (1292, 462), (1320, 480), (1318, 504), (1284, 512)],  # s
        [(1360, 430), (1354, 494)], [(1361, 400, 26), (1363, 400, 26)],  # i
        [(1424, 418), (1396, 426), (1384, 458), (1400, 484), (1422, 468)], [(1430, 374), (1422, 492)],  # d
        [(1456, 440), (1504, 420), (1498, 392), (1470, 400), (1454, 440), (1470, 470), (1512, 452)],  # e
    ):  # fmt: skip
        s(line)
    p.set("pentium", sx(11), sx(198), sx(16), sx(113), "Nimbus Sans:bold", (52, 56, 62))
    p.set("®", sx(126), sx(188), sx(7), sx(8), "Nimbus Sans")
    for i in range(3):
        x = 136 + i * 10.5
        p.poly([(sx(x + 6), sx(170)), (sx(x + 13), sx(170)), (sx(x + 7), sx(193)), (sx(x), sx(193))], (84, 160, 72))
        p.poly([(sx(x - 2), sx(197)), (sx(x + 5), sx(197)), (sx(x + 4), sx(200)), (sx(x - 3), sx(200))], BLACK)
    return p.done()


def bottom():
    """Approval label under the unit, 41.5 x 177 mm, read off frame 03m15s; no serial number stands on it."""
    p = Sheet(41.5, 177, 0.8, (222, 225, 228, 255), 10 * 3)
    q = lambda py: (py - 740) / 9.83  # noqa: E731
    f, b = "Lato:semibold", "Lato:bold"

    def row(text, py, width, spec=f, cap=1.4):
        p.set(text, 2.0, q(py), cap, width, spec)

    def bar(x0, x1, y0, y1):
        p.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BLACK)

    for text, py, w in (("ASSEMBLED IN THE U.K.", 804, 21.5), ("COMPAQ IS A REGISTERED TRADEMARK OF", 830, 38), ("COMPAQ COMPUTER CORPORATION", 856, 32.5),
                        ("THIS PRODUCT ALONE OR IN CERTAIN COMBINATIONS", 898, 38.5), ("IS COVERED BY THE FOLLOWING U.S. PATENTS:", 920, 33.5), ("4,574,279; 5,381,530; 4,942,606; 5,166,936;", 941, 33),
                        ("5,389,947; 5,570,107; 5,506,997; 5,828,583.", 961, 32.5), ("OTHER U.S. AND FOREIGN PATENTS MAY APPLY.", 983, 35), ("SEE INSTALLATION INSTRUCTIONS BEFORE", 1018, 31.5),
                        ("CONNECTING TO THE POWER SUPPLY.", 1042, 28), ("AGENCY SERIES  PD1060P", 1080, 19), ("CONNECT ONLY TO GROUNDED OUTLET.", 1118, 29.5), ("APPARATET MÅ KUN TILKOPLES JORDET STIKKONTAKT.", 1139, 39),
                        ("APPARATEN SKALL ANSLUTAS TILL JORDAT NÄTTUTAG.", 1160, 38), ("LIGUE SOMENTE A UMA TOMADA ATERRADA.", 1180, 32.5), ("ENCHUFAR SOLAMENTE A UNA TOMA DE TIERRA.", 1201, 35.5),
                        ("COMPLIES WITH CANADIAN ICES-003 CLASS B.", 1239, 35), ("FOR TELECOMMUNICATION APPROVALS SEE LABEL", 1280, 36.5), ("ON THE INTEGRATED TELECOMMUNICATIONS DEVICE.", 1300, 39), ("REFER TO USERS GUIDE FOR ACCESS.", 1320, 26.5),
                        ("INPUT:", 1366, 5), ("Hz   50-60", 1385, 8), ("A    4/2", 1401, 6.2), ("V    100-127/200-240~", 1418, 17)):  # fmt: skip
        row(text, py, w, cap=1.35 if py < 1360 else 1.25)
    row("COMPAQ COMPUTER CORPORATION", 778, 37.5, b, 1.6)
    for py in (872, 994, 1052, 1092, 1212, 1254, 1337):
        bar(1.5, 40.5, q(py) - 0.12, q(py) + 0.12)
    bar(19.3, 19.5, q(1337), q(1445))
    bar(1.5, 19.5, q(1445) - 0.1, q(1445) + 0.1)
    white = (222, 225, 228)
    p.dot(30.5, q(1378), 3.8, BLACK)  # C-tick
    p.stroke([(28.4, q(1378) - 0.4, 1.0), (30.0, q(1378) + 1.6, 1.0), (33.6, q(1378) - 2.6, 1.0)], white)
    p.set("N119", 26, q(1452), 3.1, 9.6, "Nimbus Sans")
    y = q(1572)
    for x, c in ((5.8, "S"), (15.9, "D"), (26.0, "N"), (36.0, "FI")):
        p.dot(x, y, 4.0, BLACK)
        p.dot(x, y, 3.65, white)
        w = 3.6 if c != "S" else 3.0
        p.set(c, x - w / 2, y + 2.0, 4.0, w, "Nimbus Sans" if c in ("S", "FI") else "Nimbus Roman:bold")
    y = q(1735)
    for x in (8.0, 14.6):  # CE: arcs of two circles
        p.stroke([(x + 4.0 * math.cos(math.radians(a)), y + 4.0 * math.sin(math.radians(a)), 1.15) for a in range(285, 74, -15)], BLACK)
    p.stroke([(10.9, y, 1.0), (14.0, y, 1.0)], BLACK)
    for g, c in ((0, BLACK), (0.55, white)):
        p.poly([(16.9 + 1.7 * g, y - 4.2 + g), (26.9 - 1.7 * g, y - 4.2 + g), (21.9, y + 4.4 - 2.1 * g)], c)
    p.set("B", 20.6, y + 0.4, 3.2, 2.7, "Nimbus Sans")
    for g, c in ((0, BLACK), (0.45, white), (1.0, BLACK), (1.35, white)):
        p.d.rounded_rectangle([v * p.k for v in (28.6 + g, y - 4.3 + g, 39.9 - g, y + 4.3 - g)], 1.0 * p.k, fill=c)
    p.set("VCCI", 30.8, y + 1.5, 3.0, 7.0, "Nimbus Sans:bold")
    y = q(1885)
    p.set("TÜV", 9.6, y + 0.8, 4.3, 11.6, "Nimbus Sans:bold")
    p.set("PRODUCT SERVICE", 9.8, y + 2.7, 0.9, 11, "Nimbus Sans")
    bar(9.4, 22.6, y + 3.3, y + 4.1)
    for g, c in ((0, BLACK), (0.35, white)):
        p.d.rounded_rectangle([v * p.k for v in (22.4 + g, y - 4.2 + g, 32.0 - g, y + 4.1 - g)], 3.0 * p.k, fill=c)
    p.set("GS", 23.5, y + 2.3, 4.8, 7.2, "Nimbus Sans:bold")
    y = q(2032)
    bar(15.3, 16.7, y - 4, y + 4)
    bar(15.3, 20.0, y - 4, y - 2.7)
    bar(15.3, 19.4, y - 0.6, y + 0.6)
    for r in (3.4, 1.6):
        p.stroke([(23.6 + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), 1.1) for a in range(312, 47, -12)], BLACK)
    p.set("Tested To Comply With FCC Standards", 8.6, q(2112), 1.2, 25, "Nimbus Sans")
    p.set("FOR HOME OR OFFICE USE", 12.6, q(2134), 1.2, 17.5, "Nimbus Sans")
    p.set("231278-001      S2", 2, 175, 1.5, 15, "Nimbus Sans")
    p.set("DP", 37, 175, 1.5, 3, "Nimbus Sans")
    return p.done()


def minidin():
    """Six-way socket, 9.6 mm: dark grey body, six holes, the upright key slot and the three notches of the shell."""
    p = Sheet(9.6, 9.6, 0, (98, 98, 101, 255), 40 * 3)
    for x, y in ((-1.3, -2.4), (1.3, -2.4), (-3.2, -0.1), (3.2, -0.1), (-2.1, 2.3), (2.1, 2.3)):
        p.dot(4.8 + x, 4.8 + y, 0.62, (8, 8, 9))
    p.poly([(4.1, 3.5), (5.5, 3.5), (5.5, 5.9), (4.1, 5.9)], (8, 8, 9))
    for x, y, w, h in ((3.8, 8.7, 2.0, 0.9), (0.1, 5.9, 0.8, 1.5), (8.7, 5.9, 0.8, 1.5)):
        p.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (150, 152, 152))
    return p.done()
