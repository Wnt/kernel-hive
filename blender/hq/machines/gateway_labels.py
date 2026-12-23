"""Labels inside the Gateway 2000 P5-133, set anew after the photos, and the drafting sheet in millimetres they are drawn on.
Serial numbers and dates of the single machine are left out. Sources: gateway.sources.md, "Inside".
"""

import math

import art

Image, ImageDraw = art.Image, art.ImageDraw
SANS, HEAVY, SERIF = "Nimbus Sans", "Nimbus Sans:bold", "P052:bold"
SILK = (206, 216, 204)


class Draft:
    """A picture in millimetres, a to the right and h up from the lower left corner (a0, h0)."""

    def __init__(self, a0, h0, a1, h1, k, bg):
        self.a0, self.h1, self.k = a0, h1, k
        self.im = Image.new("RGB", (round((a1 - a0) * k), round((h1 - h0) * k)), bg)
        self.d = ImageDraw.Draw(self.im)

    def xy(self, a, h):
        return (a - self.a0) * self.k, (self.h1 - h) * self.k

    def rect(self, a, h, w, t, fill=None, outline=None, width=1):
        (x0, y0), (x1, y1) = self.xy(a - w / 2, h + t / 2), self.xy(a + w / 2, h - t / 2)
        self.d.rectangle((x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)), fill=fill, outline=outline, width=width)

    def dot(self, a, h, r, fill):
        x, y = self.xy(a, h)
        r *= self.k
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def words(self, a, h, s, mm, ink=SILK, turn=0, spec=SANS):
        t = art.text(s, spec, mm * self.k * 1.37, ink, 1)
        t = t.rotate(turn, expand=True) if turn else t
        x, y = self.xy(a, h)
        self.im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)


def power_label(k=11):
    """POWER TRONIC, 100 x 88 mm, set after the label in the same machine."""
    w, h = 100, 88
    orange, green, white = (214, 74, 34), (28, 122, 72), (228, 228, 218)
    im = Image.new("RGB", (w * k, h * k), orange)
    d = ImageDraw.Draw(im)
    d.rectangle((2 * k, 1.8 * k, (w - 2) * k, 56 * k), fill=white)

    def put(x, y, s, mm, ink=green, spec=SANS, anchor="ls", squeeze=1.0):
        t = Image.new(
            "RGBA", (round(d.textlength(s, font=art.font(spec, mm * k * 1.37))) + 8, round(mm * k * 2)), (*ink, 0)
        )
        ImageDraw.Draw(t).text((4, mm * k * 1.5), s, font=art.font(spec, mm * k * 1.37), fill=(*ink, 255), anchor="ls")
        t = t.resize((max(1, round(t.width * squeeze)), t.height), Image.LANCZOS)
        x = x * k - (t.width if anchor[0] == "r" else t.width / 2 if anchor[0] == "m" else 0)
        im.paste(t, (round(x), round(y * k - mm * k * 1.5)), t)

    for x, y, a, b, ink in (
        (4, 5.4, 21, 8.6, green),
        (4, 10.4, 17.5, 13.8, orange),
        (9.5, 15.6, 13.1, 23, green),
        (14.8, 13.8, 18.4, 23, orange),
    ):  # the double T
        d.polygon([(x * k + 0.5 * k, y * k), (a * k, y * k), (a * k, b * k), (x * k, b * k)], fill=ink)
    d.arc((15 * k, 5.4 * k, 26 * k, 16.4 * k), -90, 60, fill=green, width=round(3.2 * k))
    s = "POWER TRONIC"
    put(27.5, 11.2, s, 6.0, green, HEAVY, squeeze=1.08)
    for i in range(16):  # stencil cuts
        x = 30.5 + 4.3 * i
        d.rectangle((x * k, 4.4 * k, (x + 0.5) * k, 11.4 * k), fill=white)
    put(28, 17.6, "SWITCHING POWER SUPPLY", 3.4, (60, 62, 60), "P052", squeeze=0.98)
    put(28, 24.6, "PK\u20136145DT3", 4.4, green, SERIF, squeeze=0.92)
    put(65.5, 24.4, "(145W MAX)", 3.2, green, SERIF)
    ink = (84, 92, 88)
    for y, s, mm in (
        (30.4, "AC I/P: 100V-120V/200V-240V~, 4.2A/2.3A", 1.9),
        (35.6, "SELECTION ON METAL CASE.", 1.9),
        (40.6, "FREQUENCY: 47-63Hz", 1.9),
    ):
        put(4.4, y, s, mm, ink, squeeze=0.86)
    for x, s in ((54, "DC OUTPUT"), (73, "MIN"), (84, "MAX")):
        put(x, 29.8, s, 1.9, green)
    for i, r in enumerate(
        (
            ("+3.3V", "0.3A", "8A"),
            ("+5V", "1.5A", "18A"),
            ("+12V", "0.2A", "4A"),
            ("\u22125V", "0A", "0.3A"),
            ("\u221212V", "0A", "0.3A"),
            ("+5VSB", "0A", "0.1A"),
        )
    ):
        for x, s in zip((65, 78.5, 89), r, strict=True):
            put(x, 32.8 + 2.65 * i, s, 1.7, ink, anchor="rs")
    put(90, 34.6, "100W", 1.7, green)
    put(90, 37.4, "MAX", 1.7, green)
    for x, s in ((34, "N"), (54, ""), (81, "SA")):
        d.ellipse(((x - 2.8) * k, 48 * k, (x + 2.8) * k, 53.6 * k), outline=green, width=6)
        put(x, 51.9, s or " ", 2.2, green, HEAVY, "ms")
    d.polygon([(52.4 * k, 51.8 * k), (55.6 * k, 51.8 * k), (54 * k, 49 * k)], outline=green, width=5)
    put(5, 51.6, "RU", 4.0, green, HEAVY)
    put(85.4, 51.6, "LEVEL 3", 1.6, green)
    rows = ("UNDER NO CIRCUMSTANCES IS THIS CASE", "TO BE OPENED.  THIS POWER SUPPLY IS", "NOT USER-SERVICEABLE AND THERE ARE", "DANGEROUS HIGH VOLTAGES INSIDE THE", "POWER SUPPLY CASE. IN THE EVENT OF",
            "DIFFICULTY.  NOTIFY YOUR DEALER FOR", "PROMPT SERVICE.")  # fmt: skip
    put(3, 60.6, "CAUTION:", 2.7, white, HEAVY, squeeze=0.9)
    for i, s in enumerate(rows):
        put(20, 60.8 + 3.7 * i, s, 2.6, white, squeeze=0.93)
    put(24, 86.4, "manufactured by POWERTECH ELECTRONIC CO.,LTD.", 1.6, white)
    return im


def stickers(k=9):
    """The three test stickers low on the side of the supply, their numbers left blank."""
    red, ink = (188, 58, 60), (40, 40, 42)
    out = {}
    p = Draft(0, 0, 38, 16.5, k, (228, 226, 220))
    p.rect(19, 8.2, 36.4, 15, None, red, 5)
    for i, s in enumerate(("QC PASS", "MODEL NO.  PK-6145DT3", "SERIAL NO.")):
        p.words(16, 12.8 - 4.6 * i, s, 2.3 if not i else 1.7, red, 0, HEAVY)
    for h in (5.8, 10.6):
        p.rect(19, h, 36.4, 0.2, red)
    out["qc"] = p.im
    p = Draft(0, 0, 30, 9.4, k, (226, 226, 220))
    p.rect(15, 4.7, 28.4, 7.8, None, ink, 5)
    p.rect(15, 5.0, 28.4, 0.2, ink)
    p.words(15, 6.9, "AUTO TEST PASS", 2.0, ink)
    out["autotest"] = p.im
    p = Draft(0, 0, 13, 7, k, (222, 224, 206))
    p.rect(6.5, 3.5, 12, 6, None, (110, 130, 96), 4)
    p.words(6.5, 4.9, "HI-POT", 1.7, (90, 110, 80))
    p.words(6.5, 2.3, "PASS", 1.7, (90, 110, 80))
    out["hipot"] = p.im
    return out


def disc_label(words, r, bg, ink, k=14, square=None):
    """Round label; words: (text, y, size) or, for a ring, (text, radius, size, from degree, step)."""
    n = round(2 * r * k)
    im = Image.new("RGB", (n, n), bg)
    d = ImageDraw.Draw(im)
    for q in words:
        if len(q) == 3:
            d.text((n / 2, n / 2 - q[1] * k), q[0], font=art.font(HEAVY, q[2] * k * 1.37), fill=ink, anchor="mm")
            continue
        s, rad, mm, a, step = q
        for i, c in enumerate(s):
            t = art.text(c, HEAVY, mm * k * 1.37, ink, 1)
            g = math.radians(a - step * i)
            t = t.rotate(
                math.degrees(g) - 90 if step > 0 else math.degrees(g) + 90, expand=True, resample=Image.BICUBIC
            )
            im.paste(
                t,
                (
                    round(n / 2 + rad * k * math.cos(g) - t.width / 2),
                    round(n / 2 - rad * k * math.sin(g) - t.height / 2),
                ),
                t,
            )
    if square:
        s = square * k
        d.rectangle((n / 2 - s, n / 2 - s * 0.62, n / 2 + s, n / 2 + s * 0.62), outline=ink, width=5)
    return im


def bios_label(k=10):
    """The DIP ROM of the graphics card under its paper label."""
    p = Draft(0, 0, 36.6, 13.6, k, (38, 38, 40))
    p.rect(18.6, 6.6, 27, 12.6, (214, 214, 206))
    for i, s in enumerate(("RAGE II+ NTSC", "113-40108-100", "(C)1997")):
        t = art.text(s, SANS, 2.0 * k * 1.37, (30, 30, 32), 1).rotate(180)
        x, y = p.xy(31 - t.width / k, 3.6 + 3.3 * i)
        p.im.paste(t, (round(x), round(y - t.height / 2)), t)
    return p.im


def plain(w, h, k, bg, rows, ink, spec=SANS, turn=0):
    p = Draft(0, 0, w, h, k, bg)
    for a, u, s, mm in rows:
        p.words(a, u, s, mm, ink, turn, spec)
    return p.im
