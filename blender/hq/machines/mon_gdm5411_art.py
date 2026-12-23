"""Printed and moulded matter of the SGI GDM-5411 display, all drawn with Pillow: the white marks of the rear label, the signs of the control
strip, the moulded texts. The sgi letters are the traced outlines of fuel_marks.py. Positions are read in pixels of the rear photo, squared up
to a picture of 2037 x 1820 for the whole recess of 183 x 116 mm. The serial number, its bar code and the dates of manufacture are left out.
"""

import math

import art

from machines import fuel_marks as marks
from machines.fuel_art import Sign, polys

SWATCH = {
    "void": "#070708", "black": "#141416", "dark": "#1c1d21", "steel": "#a9abad", "lens": "#1c2420", "knob": "#4c4e58", "blueplug": "#2a3f8a",
}  # fmt: skip
RECESS = (183.0, 116.0)
LABEL = (180.4, 78.2)  # printed field, its corner at px 7, 12
FX, FY = RECESS[0] / 2037, RECESS[1] / 1820
PPM = 21.5
PAPER, WHITE = (62, 60, 65), (226, 222, 208)
SANS, BOLD, KOREAN, KANJI, SERIF = (
    "Helvetica Neue:medium",
    "Helvetica Neue:bold",
    "Apple SD Gothic Neo:semibold",
    "Hiragino Sans:weight=100",
    "Times:bold",
)


class Sheet:
    """Drawing sheet addressed in pixels of the squared photo."""

    def __init__(self, w, h, ppm, bg, x0=0.0, y0=0.0):
        self.k = ppm * 2
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)
        self.x0, self.y0 = x0, y0

    def at(self, x, y):
        return (x - self.x0) * FX * self.k, (y - self.y0) * FY * self.k

    def text(self, x0, x1, base, cap, s, spec=SANS, ink=WHITE):
        """One line set from x0 to x1, its capitals `cap` high above the base line."""
        f = art.font(spec, 200)
        a, b, c, e = f.getbbox(s, anchor="ls")
        pic = art.Image.new("L", (c - a + 4, e - b + 4), 0)
        art.ImageDraw.Draw(pic).text((2 - a, 2 - b), s, font=f, fill=255, anchor="ls")
        tall = -f.getbbox("H", anchor="ls")[1]
        sy = cap * FY * self.k / tall
        w = max(1, round((x1 - x0) * FX * self.k))
        pic = pic.resize((w, max(1, round(pic.height * sy))), art.Image.LANCZOS)
        px, py = self.at(x0, base)
        self.im.paste(art.Image.new("RGBA", pic.size, (*ink[:3], 255)), (round(px), round(py + (b - 2) * sy)), pic)

    def line(self, *pts, pen=0.4, ink=WHITE):
        self.d.line([self.at(*p) for p in pts], fill=ink, width=max(1, round(pen * self.k)), joint="curve")

    def frame(self, x0, y0, x1, y1, r=0.0, pen=0.4, ink=WHITE, fill=None):
        self.d.rounded_rectangle(
            (*self.at(x0, y0), *self.at(x1, y1)), radius=r * self.k, outline=ink, width=round(pen * self.k), fill=fill
        )

    def disc(self, x, y, r, pen=None, ink=WHITE):
        px, py = self.at(x, y)
        q = r * self.k
        box = (px - q, py - q, px + q, py + q)
        self.d.ellipse(box, outline=ink, width=round(pen * self.k)) if pen else self.d.ellipse(box, fill=ink)

    def arc(self, x, y, r, a0, a1, pen, ink=WHITE):
        px, py = self.at(x, y)
        q = r * self.k
        self.d.arc((px - q, py - q, px + q, py + q), a0, a1, fill=ink, width=round(pen * self.k))

    def poly(self, *pts, ink=WHITE):
        self.d.polygon([self.at(*p) for p in pts], fill=ink)

    def around(self, x, y, r, a0, a1, s, size, spec=BOLD, ink=WHITE, inward=False):
        """Letters along a circle of r mm, from angle a0 to a1 (degrees, clockwise from the right, y down)."""
        px, py = self.at(x, y)
        f = art.font(spec, size * self.k)
        for i, c in enumerate(s):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5) / len(s))
            n = round(size * self.k * 2)
            pic = art.Image.new("L", (n, n), 0)
            art.ImageDraw.Draw(pic).text((n / 2, n / 2), c, font=f, fill=255, anchor="mm")
            pic = pic.rotate(-math.degrees(a) - 90 + (180 if inward else 0), art.Image.BICUBIC)
            q = (round(px + r * self.k * math.cos(a) - n / 2), round(py + r * self.k * math.sin(a) - n / 2))
            self.im.paste(art.Image.new("RGBA", pic.size, (*ink[:3], 255)), q, pic)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)


def tco(s):
    """TCO 95: a ring of words, two arrow heads, the globe with the letters."""
    x, y = 565, 555
    s.disc(x, y, 9.4)
    s.disc(x, y, 9.0, ink=PAPER)
    for sx in (-1, 1):
        s.poly((x + sx * 118, y - 62), (x + sx * 78, y - 12), (x + sx * 100, y + 12)) if sx > 0 else s.poly(
            (x - 122, y - 12), (x - 74, y - 58), (x - 74, y - 6)
        )
    s.disc(x, y, 6.0)
    s.around(x, y, 7.45, 193, 345, "ECOLOGY•ENERGY", 2.0)
    s.around(x, y, 7.45, 176, 6, "ERGONOMICS•EMISSIONS", 1.75, inward=True)
    s.text(526, 604, 590, 62, "TCO", BOLD, PAPER)
    s.text(548, 580, 634, 30, "95", BOLD, PAPER)
    for a in ((528, 500, 1.0), (552, 482, 1.1), (590, 492, 1.3), (604, 510, 0.9)):  # land on the globe
        s.disc(*a, ink=PAPER)


def label():
    s = Sheet(*LABEL, PPM, (*PAPER, 255), 7, 12)
    k = 15.9 / 28.98
    logo = polys([[(x * k, y * k) for x, y in p] for p in marks.SGI], 28.98 * k, 24.3 * k, PPM * 2, WHITE)
    s.im.paste(logo, tuple(round(v) for v in s.at(45, 45)), logo)
    s.text(1546, 1986, 107, 50, "Color  Graphic  Display")
    s.text(1522, 1988, 180, 50, "SGI  P/N : 061-0043-001")
    s.text(1602, 1988, 252, 50, "MODEL : GDM-5411")
    s.line((20, 285), (2003, 285), pen=0.75)
    s.text(56, 204, 374, 36, "100-240V")
    s.line(*[(208 + 46 * i / 16, 357 - 10 * math.sin(2 * math.pi * i / 16)) for i in range(17)], pen=0.35)
    s.text(262, 550, 374, 36, "50-60Hz  2.0-1.0A")
    s.frame(42, 404, 427, 648, 0.7, 0.55)
    s.text(66, 110, 463, 28, "SGI")
    s.text(235, 361, 463, 28, "GDM-5411")
    s.poly(
        (67, 484), (112, 484), (112, 498), (82, 498), (82, 518), (108, 518), (108, 532), (82, 532), (82, 565), (67, 565)
    )  # the F of the FCC mark
    s.arc(120, 524, 2.65, 42, 318, 0.95)
    s.arc(122, 524, 1.35, 42, 318, 0.55)
    s.text(200, 374, 519, 26, "Tested To Comply", SERIF)
    s.text(200, 398, 562, 26, "With FCC Standards", SERIF)
    s.text(66, 401, 626, 28, "FOR HOME OR OFFICE USE")
    tco(s)
    for x in (752, 822):  # CE
        s.arc(x, 414, 3.8, 90, 270, 0.85)
    s.line((783, 414), (816, 414), pen=0.8)
    s.frame(844, 363, 942, 469, 1.0, 0.45)
    s.frame(855, 376, 931, 456, 0.8, 0.4)
    s.text(866, 921, 434, 36, "VCCI")
    s.poly((770, 504), (716, 610), (812, 610))
    s.poly((770, 528), (736, 600), (790, 600), ink=PAPER)
    s.text(772, 822, 610, 104, "S", BOLD, (140, 138, 134))
    s.line((770, 506), (814, 606), pen=0.7)
    s.text(819, 832, 611, 12, "®")
    s.frame(702, 656, 1083, 749, 0, 0.35)
    s.text(728, 820, 725, 44, "檢磁", KANJI)
    s.text(834, 1054, 727, 48, "3882A692")
    japan(s)
    s.frame(688, 1017, 1216, 1214, 0.8, 0.2, (214, 208, 190), (214, 208, 190))  # sticker: only its captions
    s.text(797, 938, 1146, 28, "SER. NO.", SANS, (40, 38, 38))
    s.text(715, 890, 1201, 30, "MANUFACTURED:", SANS, (40, 38, 38))
    korea(s)
    s.text(1312, 1372, 1033, 34, "SGI")
    s.text(1312, 1954, 1088, 27, "2011 N. SHORELINE BLVD. MTN. VIEW CA94043 USA")
    s.text(1312, 1733, 1143, 27, "MANUFACTURED BY SONY CORP.")
    s.text(1312, 1518, 1212, 34, "SCC-L22Q-A")
    s.text(1820, 1975, 1212, 26, "4-073-801-02")
    return s.done()


def japan(s):
    s.frame(46, 734, 577, 1172, 1.7, 0.9)
    s.line((259, 752), (259, 1154), pen=0.45)
    s.line((58, 867), (254, 867), pen=0.45)
    s.line((102, 776), (76, 842), (130, 842), (102, 776), pen=0.4)
    s.line((102, 794), (102, 824), pen=0.45)
    s.disc(102, 833, 0.3)
    s.text(140, 240, 838, 58, "警告", KANJI)
    s.text(334, 474, 829, 30, "高 圧 注 意", KANJI)
    for y, t in (
        (895, "サービスマン以外の方は裏ぶ"),
        (972, "たをあけないでください。内"),
        (1048, "部には高電圧部分が数多くあ"),
        (1125, "り、万一さわると危険です。"),
    ):
        s.text(265, 558, y, 28, t, KANJI)
    s.poly((158, 890), (86, 1070), (231, 1070))
    s.poly((158, 918), (106, 1056), (211, 1056), ink=PAPER)
    s.poly(
        (152, 932),
        (166, 940),
        (156, 972),
        (174, 974),
        (160, 1026),
        (168, 1022),
        (156, 1052),
        (144, 1022),
        (153, 1026),
        (160, 988),
        (138, 986),
    )
    s.text(120, 198, 1124, 42, "感電", KANJI)


def korea(s):
    s.frame(1145, 322, 1978, 971, 0, 0.22)
    s.text(1160, 1627, 388, 30, "전기용품  안전관리법에  의한  표시사항", KOREAN)
    s.line((1160, 397), (1627, 397), pen=0.2)
    rows = (("형식승인번호", "11-3259", 1430), ("제조자", "Sony Ichinomiya Corporation", 1613), ("제조국", "일본(Ichinomiya-shi)", 1524), ("정격입력전압", "AC  110V~220V,  60Hz", 1557),
            ("정격전류", "2.0A~1.0A", 1434), ("모델명", "GDM-5411", 1430), ("제품명", "칼라모니터", 1442), ("화면의크기", "50.4 cm", 1401), ("정격소비전력", "140 W", 1390),
            ("수입원", "(주)한국실리콘그래픽스", 1563), ("A/S연락처", "", 0))  # fmt: skip
    for i, (a, b, x1) in enumerate(rows):
        y = 440 + 39.3 * i
        n = len(a)
        for j, c in enumerate(a):  # spread over the column
            x = 1160 + (1303 - 1160 - 22) * j / (n - 1)
            s.text(x, x + (12 if c in "AS" else 5 if c == "/" else 21), y, 20, c, KOREAN)
        s.text(1320, 1324, y, 13, ":", KOREAN)
        if b:
            x0 = 1335
            if i == 0:
                s.disc(1346, y - 10, 1.0, 0.18)
                s.text(1339, 1353, y - 4, 12, "전", KOREAN)
                x0 = 1361
            s.text(x0, x1, y, 21, b, KOREAN)
    for j, c in enumerate("제조년월일:"):
        s.text(1160 + 29 * j, 1160 + 29 * j + (21 if c != ":" else 4), 914, 20 if c != ":" else 13, c, KOREAN)
    s.frame(1645, 356, 1950, 578, 7.0, 0.25)
    s.frame(1702, 416, 1893, 526, 3.5, 0.25)
    s.text(1716, 1881, 494, 40, "EMI(B)/EMS")
    for c, x, y in (
        ("전", 1684, 428),
        ("자", 1720, 405),
        ("파", 1760, 404),
        ("적", 1800, 404),
        ("합", 1840, 404),
        ("등", 1880, 407),
        ("록", 1914, 436),
    ):
        s.text(x - 11, x + 11, y, 21, c, KOREAN)
    s.text(1688, 1910, 561, 22, "정보통신부-00-OTC-0010", KOREAN)
    s.text(1705, 1890, 643, 23, "사용상의  주의사항", KOREAN)
    for y, x1, t in ((694, 1931, "본 제품의 내부에는 고전압이"), (733, 1953, "흐르므로 제품의 커버를 임의로"), (769, 1785, "열지 마십시오."),
                     (836, 1931, "고장시는 A/S센터로 연락하여"), (876, 1942, "자격요원에게 수리를 받으시기"), (914, 1730, "바랍니다.")):  # fmt: skip
        s.text(1637, x1, y, 23, t, KOREAN)


def moulded():
    """Raised letters of the case's own colour under the label: a dark edge and a light one."""
    x0, y0, x1, y1 = 80, 1340, 1980, 1785
    out = None
    for ink, off in (((128, 129, 138), (1.8, 3.0)), ((48, 49, 55), (0, 0))):
        s = Sheet((x1 - x0) * FX, (y1 - y0) * FY, 11.5, (*ink, 0), x0 - off[0], y0 - off[1])
        for a, b, y, t in ((92, 978, 1390, "This Class B digital apparatus complies with Canadian ICES-003."), (92, 940, 1443, "Cet appareil numérique de la classe B est conforme à la norme"),
                           (92, 384, 1496, "NMB-003 du Canada."), (1104, 1838, 1393, "Product complies with DHHS Rules-21CFR-Subchapter"), (1104, 1590, 1446, "J-applicable at date of manufacture."),
                           (1104, 1945, 1518, "Die in diesem Gerät entstehenden Röntgenstrahlen werden durch"), (1104, 1926, 1572, "die eigensichere Kathodenstrahlröhre ausreichend abgeschirmt."),
                           (1104, 1710, 1646, "Apparatet må kun tilkoples jordet stikkontakt."), (1754, 1965, 1714, "MADE IN JAPAN"), (1680, 1965, 1770, "FABRIQUE AU JAPON"),
                           (192, 300, 1632, "US LISTED"), (92, 104, 1625, "C"), (114, 294, 1694, "E73362  13C1 I.T.E.")):  # fmt: skip
            s.text(a, b, y, 24 if y != 1694 else 18, t, BOLD, ink)
        s.disc(148, 1592, 3.4, 0.3, ink)  # UL
        s.text(126, 146, 1600, 44, "U", BOLD, ink)
        s.text(152, 170, 1620, 44, "L", BOLD, ink)
        s.frame(379, 1548, 588, 1698, 0.5, 0.25, ink)  # ergonomics approved
        s.line((464, 1552), (464, 1694), pen=0.2, ink=ink)
        s.line((464, 1622), (586, 1622), pen=0.2, ink=ink)
        for y, x, t in (
            (1580, 572, "ERGONOMIE"),
            (1610, 546, "GEPRÜFT"),
            (1655, 582, "ERGONOMICS"),
            (1686, 560, "APPROVED"),
        ):
            s.text(470, x, y, 22, t, BOLD, ink)
        s.line((422, 1566), (400, 1622), (444, 1622), (422, 1566), pen=0.4, ink=ink)
        for x, y, w in ((404, 1646, 30), (398, 1660, 44), (390, 1676, 66)):
            s.line((x, y), (x + w, y), pen=0.35, ink=ink)
        s.frame(648, 1548, 780, 1698, 2.6, 0.3, ink)  # GS
        s.text(664, 716, 1686, 100, "G", BOLD, ink)
        s.text(712, 766, 1668, 100, "S", BOLD, ink)
        s.line((683, 1510), (664, 1552), (702, 1552), (683, 1510), pen=0.4, ink=ink)
        s.arc(912, 1636, 6.4, 180, 330, 0.3, ink)  # energy star
        s.text(842, 942, 1660, 34, "energy", "Snell Roundhand:bold", ink)
        star = [
            (
                958 + (34 if i % 2 == 0 else 14) * math.sin(math.pi * i / 5),
                1648 - (46 if i % 2 == 0 else 19) * math.cos(math.pi * i / 5),
            )
            for i in range(11)
        ]
        s.line(*star, pen=0.3, ink=ink)
        s.line((840, 1696), (984, 1696), pen=0.3, ink=ink)
        pic = s.im
        out = pic if out is None else art.Image.alpha_composite(out, pic)
    return out.resize((out.width // 2, out.height // 2), art.Image.LANCZOS)


def signs():
    """The moulded signs of the control strip and the rear, as {name: picture}: light edge below, dark line above."""
    out = {}

    def make(name, w, h, draw, ppm=36, pen=0.32):
        both = None
        for ink, off in (((150, 152, 162), 0.16), ((34, 35, 40), 0.0)):
            s = Sign(w + 0.4, h + 0.4, ppm, ink, pen)
            line = s.line
            s.line = lambda *p, line=line, off=off, **q: line(
                *[(x + 0.2 + off * 0.5, y + 0.2 + off) for x, y in p], **q
            )
            s.arc = lambda x, y, *p, off=off, **q: ring(s, x + 0.2 + off * 0.5, y + 0.2 + off, *p, **q)
            draw(s)
            pic = finish(s)
            both = pic if both is None else art.Image.alpha_composite(both, pic)
        out[name] = both

    def ring(s, x, y, r, a0=0, a1=360, pen=None, ry=None, n=40):
        ry = ry or r
        turn = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        Sign.line(s, *[(x + r * math.cos(t), y + ry * math.sin(t)) for t in turn], pen=pen)

    def finish(s):
        im = s.im.resize((round(s.w * s.ppm), round(s.h * s.ppm)), art.Image.LANCZOS)
        pic = art.Image.new("RGBA", im.size, (*s.colour, 0))
        pic.putalpha(im)
        return pic

    def tube(s, x, y, w, h):  # screen outline with bowed sides
        n = 8
        p = [(x + w * i / n, y - 0.28 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [
            (x + w + 0.2 * math.sin(math.pi * i / n), y + h * i / n) for i in range(1, n + 1)
        ]
        p += [(x + w - w * i / n, y + h + 0.28 * math.sin(math.pi * i / n)) for i in range(1, n + 1)] + [
            (x - 0.2 * math.sin(math.pi * i / n), y + h - h * i / n) for i in range(1, n + 1)
        ]
        s.line(*p)

    def reset(s):
        for x, d in ((0.2, 1), (7.4, -1)):
            s.line((x, 1.2), (x + 2.6 * d, 1.2))
            s.line((x + 1.6 * d, 0.3), (x + 2.6 * d, 1.2), (x + 1.6 * d, 2.1))
        s.line((3.8, 1.1), (3.8, 1.3), pen=0.8)

    def auto(s):
        tube(s, 0.4, 0.4, 4.2, 3.2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                s.line(
                    (2.5 + sx * 1.4, 2 + sy * 0.55),
                    (2.5 + sx * 1.4, 2 + sy * 1.0),
                    (2.5 + sx * 0.8, 2 + sy * 1.0),
                    pen=0.24,
                )
        s.line((2.1, 2), (2.9, 2), pen=0.24)
        s.line((2.5, 1.6), (2.5, 2.4), pen=0.24)

    def inp(s):
        s.line((2.1, 1.3), (2.2, 0.4), (6.2, 0.4), (6.4, 1.9), (6.2, 3.5), (2.2, 3.5), (2.1, 2.6))
        s.line((0.2, 1.95), (4.2, 1.95))
        s.line((3.2, 1.0), (4.2, 1.95), (3.2, 2.9))

    def bright(s):
        s.arc(2.3, 2.3, 1.2)
        for i in range(8):
            c, q = math.cos(math.pi * i / 4), math.sin(math.pi * i / 4)
            s.line((2.3 + 1.7 * c, 2.3 + 1.7 * q), (2.3 + 2.1 * c, 2.3 + 2.1 * q), pen=0.26)

    def menu(s):
        tube(s, 0.4, 0.4, 3.8, 2.8)
        s.line((1.1, 1.1), (3.5, 1.1), (3.5, 2.5), (1.1, 2.5), (1.1, 1.1), pen=0.26)

    def contrast(s):
        s.arc(1.9, 1.9, 1.6)
        s.line((1.9, 0.3), (1.9, 3.5))
        for x in (2.3, 2.7, 3.1):
            t = math.sqrt(1.5**2 - (x - 1.9) ** 2)
            s.line((x, 1.9 - t), (x, 1.9 + t), pen=0.5)

    def power(s):
        s.arc(2.4, 2.6, 2.0, -58, 238)
        s.line((2.4, 0.2), (2.4, 2.4))

    def arrow(turn):
        def draw(s):
            p = [(0.2, 1.0), (1.4, 1.0), (1.4, 0.3), (2.8, 1.5), (1.4, 2.7), (1.4, 2.0), (0.2, 2.0), (0.2, 1.0)]
            c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            s.line(
                *[(1.5 + (x - 1.5) * c - (y - 1.5) * q, 1.5 + (x - 1.5) * q + (y - 1.5) * c) for x, y in p], pen=0.28
            )

        return draw

    for n, w, h, f in (("reset", 7.6, 2.4, reset), ("auto", 5.0, 4.0, auto), ("input", 6.7, 3.9, inp), ("bright", 4.6, 4.6, bright), ("menu", 4.6, 3.6, menu),
                       ("contrast", 3.8, 3.8, contrast), ("power", 4.8, 4.8, power), ("right", 3, 3, arrow(0)), ("down", 3, 3, arrow(90)), ("left", 3, 3, arrow(180)), ("up", 3, 3, arrow(270)),
                       ("one", 1.4, 3.0, lambda s: s.line((0.3, 0.9), (0.9, 0.3), (0.9, 2.8))),
                       ("two", 2.2, 3.0, lambda s: s.line((0.3, 0.9), (0.6, 0.4), (1.1, 0.2), (1.6, 0.4), (1.8, 0.9), (1.5, 1.5), (0.3, 2.8), (1.9, 2.8))),
                       ("dash", 8.8, 0.3, lambda s: s.line((0.1, 0.15), (8.7, 0.15), pen=0.2))):  # fmt: skip
        make(n, w, h, f)
    for n, t, h in (("acin", "AC IN", 3.0), ("hd15", "(HD15)", 2.4), ("n1", "1", 2.6), ("n2", "2", 2.6)):
        f = art.font(SANS, h * 1.4 * 24)
        a, b, c, e = f.getbbox(t, anchor="ls")
        pic = art.Image.new("RGBA", (c - a + 8, e - b + 8), (34, 35, 40, 0))
        art.ImageDraw.Draw(pic).text((4 - a, 4 - b), t, font=f, fill=(34, 35, 40, 255), anchor="ls")
        out[n] = pic
    return out


def artwork(a):
    out = {}
    at, dt = art.Atlas(4096, 2048, bg=(*PAPER, 255), pad=6), art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("label", label(), at)
    put("hd15face", hd15(), at)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/g5411_plates.png")
    pics = {"moulded": moulded(), "sgi": polys(marks.SGI, 28.98, 24.3, 14, (214, 206, 184)), **signs()}
    for n in sorted(pics, key=lambda n: -pics[n].height):
        put(n, pics[n], dt)
    dt.im.save(f"{a}/g5411_decals.png")
    return out


def hd15():
    """Face of the 15-pin socket, 16.4 x 7.4 mm: three rows of five."""
    k = 24
    im = art.Image.new("RGB", (round(16.4 * k), round(7.4 * k)), (42, 63, 138))
    d = art.ImageDraw.Draw(im)
    for r, off in ((0, 0.0), (1, -1.14), (2, 0.0)):
        for i in range(5):
            x, y = 8.2 + off + (i - 2) * 2.29 + 0.57, 1.7 + 1.98 * r
            d.ellipse(((x - 0.52) * k, (y - 0.52) * k, (x + 0.52) * k, (y + 0.52) * k), fill=(6, 6, 9))
    return im
