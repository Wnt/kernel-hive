"""What is engraved or printed on the four desks of the BESM-6, as pieces of a see-through sheet with their places: (desk, x, w, width, height,
height above the panel, rect). Words are read from close-ups of the London machine; `~` marks a letter that cannot be read there."""

import math
import random

from art import Image, ImageDraw
from machines.besm6_glyphs import lines, write

K = 6.4  # pixels a millimetre
INK, RED, WHITE = (44, 47, 50, 255), (142, 62, 52, 255), (226, 224, 214, 255)


class Sheet:
    def __init__(self, w=4096, h=2048):
        self.im = Image.new("RGBA", (w, h), (60, 62, 64, 0))
        self.x = self.y = self.row = 4
        self.items = []

    def put(self, desk, x, w, pic, k=K, h=0.25):
        if self.x + pic.width + 4 > self.im.width:
            self.x, self.y, self.row = 4, self.y + self.row + 4, 0
        assert self.y + pic.height < self.im.height, "decal sheet full"
        self.im.paste(pic, (self.x, self.y))
        W, H = self.im.size
        r = (self.x / W, 1 - (self.y + pic.height) / H, (self.x + pic.width) / W, 1 - self.y / H)
        self.items.append((desk, x, w, pic.width / k, pic.height / k, h, r))
        self.x += pic.width + 4
        self.row = max(self.row, pic.height)

    def text(self, desk, x, w, s, cap=3.0, ink=INK, width=None, gap=2.4):
        """`width` in millimetres, if the photo gives it."""
        wide = width or lines(s, gap)[0] * cap / 10
        im = blank(wide + 2.4, cap * 1.6 + 1.2, ink)
        write(ImageDraw.Draw(im), s, im.width / 2, im.height / 2, cap * K, ink, width=width and width * K, gap=gap)
        self.put(desk, x, w, im)


def blank(w, h, ink=INK, k=K):
    return Image.new("RGBA", (round(w * k), round(h * k)), (*ink[:3], 0))


def control_unit(s):
    s.text(1, 174, 36, "РЕГИСТР КОМАНДЫ", 4.4, width=67)
    s.text(1, 188, 77, "ОСТАНОВ ПО АДРЕСУ ЧИСЛА", 4.4, width=96)
    s.text(1, 195, 117, "ОСТАНОВ ПО АДРЕСУ КОМАНДЫ", 4.4, width=110)
    s.text(1, 2, 142.5, "ВКЛЮЧЕНИЕ ГЕНЕРАТОРА", 4.2, width=84)
    for x, w, t, n in ((-30, 151, "НА УО", 17), (2.7, 151, "НА УО", 17), (2.7, 158.7, "БЕЗ МОДИФ.", 34), (35, 151, "НА", 6), (35, 158.7, "ПУСК", 18), (228, 159, "ВК~~~АН", 30),
                       (409, 151, "УСТ.0", 16), (409, 159, "БЕЗ МОДИФ.", 34), (442, 159, "РЕ~~~~Р.", 27), (505, 151, "ЗАПРОС", 18), (505, 159, "МНОГ~~~", 26)):  # fmt: skip
        s.text(1, x, w, t, 3.4, width=n)
    s.put(1, -340, 116, paper(204, 222, 31, 3), 3)
    s.put(1, -240.5, 131, strip(38, 184), 3)
    s.put(1, -148, 131, paper(142, 190, 25, 5), 3)
    s.put(1, -421, 266, paper(90, 50, 7, 8), 3)


def paper(w, h, rows, seed):
    """A typed instruction sheet; the photo does not let its lines be read."""
    k, r = 3, random.Random(seed)
    im = Image.new("RGBA", (round(w * k), round(h * k)), (221, 203, 188, 255))
    d = ImageDraw.Draw(im)
    for i in range(rows):
        y = (h * (i + 0.8) / rows) * k
        x = 8.0
        end = w - (8 if r.random() < 0.7 else r.uniform(20, w * 0.6))
        while x < end:
            n = r.uniform(3, 13)
            d.line((x * k, y, min(x + n, end) * k, y), fill=(112, 100, 98, 255), width=4)
            x += n + 1.8
    return im


def strip(w, h):
    return Image.new("RGBA", (w * 3, h * 3), (214, 122, 66, 255))


def arithmetic(s):
    s.text(2, -7, 7.5, "ПУЛЬТЫ", 4.2, width=40)
    s.text(2, -57, 23, "ОПЕРАТОРА", 4.2, width=58)
    s.text(2, 20, 23, "МАТЕМАТИКОВ", 4.2, width=77)
    s.text(2, -4.5, 61, "МАГНИТНЫЕ  БАРАБАНЫ", 5, width=181)
    s.text(2, -11.5, 186, "МАГНИТНЫЕ  ЛЕНТЫ", 5, RED, width=153)
    for x, w, n in ((-149, 73, 2), (137, 75, 1)):
        s.text(2, x, w, f"{n} НАПРАВЛЕНИЕ", 3, width=39)
    for x, w, n in ((-397, 193, 6), (-138, 195, 5), (120, 198, 4), (378, 200, 3)):
        s.text(2, x, w, f"{n} НАПРАВЛЕНИЕ", 3, RED, width=39)
    for x, w in ((-257, 123), (4, 127)):
        s.text(2, x, w, "ДВИГАТЕЛЬ", 2.8, width=28)
        s.text(2, x - 4, w + 21, "ЗАПИСЬ", 2.8, width=18)
    for x, w in ((-512, 212), (-251, 214), (9, 217), (267, 219)):
        s.text(2, x, w, "ДВИГАТЕЛЬ", 2.8, RED, width=28)
        s.text(2, x - 6, w + 18, "ЗАПИСЬ", 2.8, RED, width=18)


# upper caption(s), then the words round the arc from the left end; the first ones hide behind the knob in the photo
KNOBS = (
    (-146, ("-60;-9;-3,5;-2;+33,5",), "123456", 40),
    (-90, ("+5,5ОБЩ;+5,5ФТА;+15;+30;+36",), "123456", 62),
    (-30, ("UД1;UД2",), "123456", 16),
    (33, ("-60;-9;-3,5;-2;-1,6",), ("БРУС", "КВУ", "КМБ1", "КМБ2", "УС"), 39),
    (102, ("+40;+15;+5вен;+5эм",), ("БРУС", "КВУ", "КМБ1", "КМБ2", "УС"), 37),
    (168, ("+40;-80;-40;-27;-12",), ("КМ~", "НМЛI", "НМЛII", "", ""), 41),
    (233, ("МОЗУ",), ("-9", "+33,5", "+5,5ОБЩ", "+5,5ФТА", "+15"), 12),
    (298, ("АУ;УУ;БРУС;УВУ", "КВУ;КМБ1;КМБ2;УС"), ("-9", "-2", "-1,6", "+40", "+15", "+5ВЕН"), 37),
    (365, ("КВУ;КМБ1;КМБ2", "УВУ;НМЛ;МОЗУ"), ("-40", "", "+40", "UД1", "UД2", ""), 31),
)
KNOB_W = 267


def dial(marks):
    im = blank(66, 44)
    d = ImageDraw.Draw(im)
    cx, cy, r = im.width / 2, im.height - 10 * K, 19 * K
    d.arc((cx - r, cy - r, cx + r, cy + r), 178, 2, fill=INK, width=3)
    n = len(marks)
    for i, t in enumerate(marks):
        a = math.radians(-92 + 184 * i / (n - 1))
        dx, dy = math.sin(a), -math.cos(a)
        d.line((cx + dx * r, cy + dy * r, cx + dx * (r + 2.6 * K), cy + dy * (r + 2.6 * K)), fill=INK, width=3)
        if t:
            side = "m" if abs(dx) < 0.3 else ("l" if dx > 0 else "r")
            x = cx + dx * (r + 4 * K)
            x = min(max(x, 2), im.width - 2)
            if side == "l" and lines(t)[0] * 0.21 * K > im.width - x:
                x, side = im.width - 4, "r"
            if side == "r" and lines(t)[0] * 0.21 * K > x and dx < 0:
                x, side = 4, "l"
            write(d, t, x, cy + dy * (r + 5.2 * K), 2.1 * K, INK, anchor=side)
    return im


def external(s):
    for x, tops, marks, wide in KNOBS:
        for i, t in enumerate(reversed(tops)):
            s.text(3, x + (0 if x > -90 else -2), 236.5 - 5.4 * i, t, 2.5, width=wide)
        s.put(3, x, KNOB_W + 10 - 22, dial(marks))
    bar = blank(150, 7)
    d = ImageDraw.Draw(bar)
    d.line((0, 12, bar.width - 4, 12, bar.width - 4, 40), fill=INK, width=3)
    s.put(3, -84, 233, bar)
    s.text(3, -90, 225, "МОЗУ", 4, width=18)
    for x, t in ((121, "3в"), (136, "7,5в"), (153, "15в"), (168, "60в"), (185, "120в")):
        s.text(3, x, 38, t, 3.6)
    s.text(3, 347, 97, "М-", 3.6)
    s.text(3, 397, 97, "-Б", 3.6)
    s.put(3, -37.5, 105.5, voltmeter(), 6, 4.3)
    s.put(3, 161, 143, gauge(), 8, 16.4)
    s.put(3, 266, 98, mesh(), 6, 1.1)
    s.put(3, 433, 138, hours(), 7, 13.4)


def mesh():
    """Woven wire in front of the loudspeaker."""
    k, r = 6, 45
    im = Image.new("RGBA", (2 * r * k, 2 * r * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((1, 1, 2 * r * k - 1, 2 * r * k - 1), fill=(58, 42, 30, 255))
    c = r * k
    for i in range(-r * k, r * k, 8):
        e = math.sqrt(max(0, (c - 4) ** 2 - i * i))
        d.line((c + i, c - e, c + i, c + e), fill=(112, 82, 55, 255), width=3)
        d.line((c - e, c + i, c + e, c + i), fill=(98, 71, 48, 255), width=3)
    return im


def voltmeter():
    k, w, h = 6, 122, 86
    im = Image.new("RGBA", (w * k, h * k), (222, 212, 200, 255))
    d = ImageDraw.Draw(im)
    ink = (40, 38, 40, 255)
    cx, cy = 56, 106  # pivot in millimetres on the face
    for r, side in ((71, 1), (68, -1)):
        d.arc(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), 228, 318, fill=ink, width=2)
        for i in range(61):
            a = math.radians(-42 + 90 * i / 60)
            n = 6 if i % 10 == 0 else (4 if i % 5 == 0 else 2.4)
            p, q = (r, r + side * n)
            d.line([((cx + t * math.sin(a)) * k, (cy - t * math.cos(a)) * k) for t in (p, q)], fill=ink, width=3 if i % 10 == 0 else 2)
            if i % 10 == 0:
                t = r + side * 11
                write(d, str(i), (cx + t * math.sin(a)) * k, (cy - t * math.cos(a)) * k, (5 if side > 0 else 4.4) * k, ink)
    a = math.radians(-42)
    d.line([((cx + t * math.sin(a)) * k, (cy - t * math.cos(a)) * k) for t in (34, 75)], fill=ink, width=4)
    write(d, "ВОЛЬТМЕТР", 72 * k, 63 * k, 4.6 * k, ink)
    write(d, "1,5-3-7,5-15", 70 * k, 71 * k, 3.6 * k, ink)
    return im


def gauge():
    k, r = 8, 27
    im = Image.new("RGBA", (2 * r * k, 2 * r * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 2 * r * k - 2, 2 * r * k - 2), fill=(26, 27, 29, 255))
    c = r * k
    for i in range(25):
        a = math.radians(-105 + 195 * i / 24)
        n = 6 if i % 6 == 0 else 3.4
        d.line([(c + t * k * math.sin(a), c - t * k * math.cos(a)) for t in (24.5, 24.5 - n)], fill=WHITE, width=4 if i % 6 == 0 else 2)
    write(d, "0", c + 3 * k, c - 10 * k, 7 * k, WHITE)
    write(d, "3", c + 15 * k, c - 3 * k, 6.5 * k, WHITE)
    write(d, "6", c - 9 * k, c + 9 * k, 5 * k, WHITE)
    write(d, "x10°С", c + 2 * k, c + 18 * k, 3.4 * k, (150, 150, 145, 255))
    a = math.radians(-104)
    d.line([(c, c), (c + 22 * k * math.sin(a), c - 22 * k * math.cos(a))], fill=WHITE, width=7)
    d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=(16, 16, 18, 255))
    return im


def hours():
    """White upper half of the hour counter with its figures; the number on the wheels is not the real one."""
    k, w, h = 7, 60, 32
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.pieslice((0, 0, w * k, w * k), 183, 357, fill=(219, 210, 196, 255))
    for i in range(5):
        x = (16 + 6 * i) * k
        d.rectangle((x, 12 * k, x + 5 * k, 19.5 * k), fill=(24, 24, 26, 255))
        write(d, "0", x + 2.5 * k, 15.8 * k, 4.4 * k, WHITE)
    write(d, "220в", 13 * k, 24 * k, 2.8 * k, (50, 48, 50, 255))
    return im


def artwork(path):
    s = Sheet()
    control_unit(s)
    arithmetic(s)
    external(s)
    s.im.save(path)
    return s.items
