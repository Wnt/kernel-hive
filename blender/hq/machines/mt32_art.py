"""Printed matter of the Roland MT-32 and the Fostex 6301: lettering drawn at its true size, socket faces, the speaker's grille."""

import math

import art
from machines import mt32_marks as marks

try:
    from PIL import ImageFilter
except ImportError:  # inside Blender
    ImageFilter = None

WHITE, SKY, ORANGE, GREY = (216, 219, 224), (132, 172, 222), (232, 84, 42), (196, 198, 200)
SS = 4
HAAS, TEXT = "Helvetica Neue:light", "Helvetica Neue"

# the maker's own squared letters: strokes on a grid 1 high, y down, each with its left edge and width in the line
LETTERS = {
    "M": [[(0, 1), (0, 0.1), (0.06, 0.02), (0.5, 1), (0.94, 0.02), (1, 0.1), (1, 1)]],
    "U": [[(0, 0), (0, 0.8), (0.1, 1), (0.9, 1), (1, 0.8), (1, 0)]],
    "L": [[(0, 0), (0, 0.8), (0.12, 1), (1, 1)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "I": [[(0, 0), (0, 1)]],
    "B": [[(0, 0), (0.88, 0), (1, 0.14), (1, 0.86), (0.88, 1), (0.1, 1), (0, 0.86), (0, 0.5), (1, 0.5)]],
    "R": [[(0, 0), (0.88, 0), (1, 0.14), (1, 1)], [(0, 1), (0, 0.55), (1, 0.55)]],
    "E": [[(1, 0), (0.14, 0), (0, 0.16), (0, 0.84), (0.14, 1), (1, 1)], [(0, 0.5), (0.98, 0.5)]],
    "S": [[(1, 0), (0.12, 0), (0, 0.12), (0, 0.38), (0.12, 0.5), (0.88, 0.5), (1, 0.62), (1, 0.88), (0.88, 1), (0, 1)]],
    "O": [[(0.12, 0), (0.88, 0), (1, 0.14), (1, 0.86), (0.88, 1), (0.12, 1), (0, 0.86), (0, 0.14), (0.12, 0), (0.5, 0)]],
    "N": [[(0, 1), (0, 0.04), (0.08, 0), (0.92, 1), (1, 0.96), (1, 0)]],
    "D": [[(0, 0), (0.88, 0), (1, 0.16), (1, 0.86), (0.88, 1), (0.1, 1), (0, 0.88), (0, 0.36)]],
}  # fmt: skip
LINES = (
    (0, "MULTITIMBRE", ((60, 240), (262, 385), (415, 530), (490, 645), (662, 662), (780, 935), (950, 950), (985, 1150), (1168, 1310), (1328, 1460), (1478, 1600))),
    (172, "SOUNDMODULE", ((55, 195), (208, 350), (368, 508), (528, 665), (690, 825), (915, 1100), (1122, 1265), (1285, 1420), (1437, 1560), (1590, 1700), (1718, 1840))),
)  # fmt: skip


def ink(mask, col):
    im = art.Image.new("RGBA", mask.size, (*col, 0))
    im.putalpha(mask)
    return im


def smooth(mask, r):
    """Round off the corners of a coarse outline."""
    return mask.filter(ImageFilter.GaussianBlur(r)).point(lambda v: 255 if v > 127 else 0)


def traced(shape, w, k, col):
    """Mark from its outlines, w mm wide."""
    wide, outer, holes = shape
    q = w * k * SS / wide
    im = art.Image.new("L", (round(w * k * SS), round(200 * q)), 0)
    d = art.ImageDraw.Draw(im)
    for group, v in ((outer, 255), (holes, 0)):
        for p in group:
            d.polygon([(x * q, y * q) for x, y in p], fill=v)
    return ink(smooth(im, 2 * q).resize((round(w * k), round(200 * q / SS)), art.Image.LANCZOS), col)


def squared(w, k, col):
    """MULTI TIMBRE over SOUND MODULE in the maker's own letters, w mm wide."""
    q = w * k * SS / 1800
    im = art.Image.new("L", (round(w * k * SS), round(312 * q)), 0)
    d, t = art.ImageDraw.Draw(im), 22 * q
    for y, word, spans in LINES:
        for c, (a, b) in zip(word, spans, strict=True):
            for path in LETTERS[c]:
                pts = [((a - 48 + 13 + (b - a - 20) * u) * q, (y + 14 + 112 * v) * q) for u, v in path]
                d.line(pts, fill=255, width=round(t), joint="curve")
    return ink(smooth(im, 3.5 * q).resize((round(w * k), round(im.height / SS)), art.Image.LANCZOS), col)


def words(s, spec, w, h, k, col):
    """One line whose ink is exactly w x h mm."""
    f = art.font(spec, 260)
    x0, y0, x1, y1 = f.getbbox(s)
    im = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255)
    im = im.crop(im.getbbox())
    return ink(im.resize((max(2, round(w * k)), max(2, round(h * k))), art.Image.LANCZOS), col)


class Sheet:
    """Drawing board in millimetres, y down."""

    def __init__(self, w, h, k, bg=None):
        self.k, self.w, self.h, self.q = k, w, h, k * SS
        self.im = art.Image.new("RGBA" if bg else "L", (round(w * self.q), round(h * self.q)), (*bg, 255) if bg else 0)
        self.d = art.ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(x * self.q, y * self.q) for x, y in p]

    def line(self, p, w, v=255):
        self.d.line(self.pts(p), fill=v, width=max(1, round(w * self.q)), joint="curve")

    def poly(self, p, v=255):
        self.d.polygon(self.pts(p), fill=v)

    def dot(self, x, y, r, v=255):
        self.d.ellipse(self.pts([(x - r, y - r), (x + r, y + r)]), fill=v)

    def ring(self, x, y, r, w, v=255):
        self.d.ellipse(self.pts([(x - r, y - r), (x + r, y + r)]), outline=v, width=max(1, round(w * self.q)))

    def put(self, pic, x, y):
        """Paste the ink of a picture made at k*SS, centred on x, y."""
        a = pic.getchannel("A") if pic.mode == "RGBA" else pic
        self.im.paste(255, (round(x * self.q - a.width / 2), round(y * self.q - a.height / 2)), a)

    def done(self, col=None):
        im = self.im.resize((round(self.w * self.k), round(self.h * self.k)), art.Image.LANCZOS)
        return ink(im, col) if col else im


def rule(word, a, b, h, k):
    """A name in the gap of its bracket line: a mm of line, the word, b mm of line."""
    w, gap = word[1], 0.6
    s = Sheet(a + b + w + 2 * gap, h, k)
    s.line([(0, h / 2), (a, h / 2)], 0.28)
    s.line([(a + w + 2 * gap, h / 2), (s.w, h / 2)], 0.28)
    s.put(words(word[0], TEXT, w, h, k * SS, WHITE), a + gap + w / 2, h / 2)
    return s


def switch_marks(k, w, h, tail):
    """The sunk key, ON, a stroke, the raised key, OFF: IEC marks for a push switch."""
    s = Sheet(w, h, k)
    u = w / 16.8
    s.poly(
        [
            (0, h - 0.35),
            (0, h),
            (2.8 * u, h),
            (2.8 * u, h - 0.35),
            (2.2 * u, h - 0.35),
            (2.2 * u, h - 0.75),
            (0.6 * u, h - 0.75),
            (0.6 * u, h - 0.35),
        ]
    )
    s.put(words("ON/", TEXT, 5.0 * u, h, k * SS, WHITE), 5.9 * u, h / 2)
    a = 8.7 * u
    s.poly(
        [
            (a, h - 0.35),
            (a, h),
            (a + 2.6 * u, h),
            (a + 2.6 * u, h - 0.35),
            (a + 2.0 * u, h - 0.35),
            (a + 2.0 * u, 0),
            (a + 0.6 * u, 0),
            (a + 0.6 * u, h - 0.35),
        ]
    )
    s.put(words(tail, TEXT, 5.1 * u, h, k * SS, WHITE), 14.1 * u, h / 2)
    return s


def dots(k):
    """Scale round the knob: 21 dots, 15 degrees apart, the first, the middle and the last larger."""
    s = Sheet(27, 27, k)
    for i in range(21):
        t = math.radians(-150 + 15 * i)
        s.dot(13.5 + 12.3 * math.sin(t), 13.5 - 12.3 * math.cos(t), 0.42 if i in (0, 10, 20) else 0.24)
    return s


def polarity(k):
    """Plus - centre contact - minus: the centre is negative on Roland's adaptors, as the photo shows."""
    s = Sheet(14.2, 2.0, k)
    for x in (1, 13.2):
        s.ring(x, 1, 0.95, 0.2)
        s.line([(x - 0.5, 1), (x + 0.5, 1)], 0.18)
    s.line([(1, 0.5), (1, 1.5)], 0.18)
    s.line([(1.95, 1), (5.9, 1)], 0.2)
    s.ring(7.1, 1, 0.95, 0.24)
    s.dot(7.1, 1, 0.42)
    s.line([(7.1, 1), (12.25, 1)], 0.2)
    return s


def fcc(k):
    s = Sheet(38, 20.8, k)
    s.line([(0.15, 0.15), (37.85, 0.15), (37.85, 20.65), (0.15, 20.65), (0.15, 0)], 0.3)
    rows = (
        ("“COMPLIES WITH THE LIMITS", 1.6, 34.0),
        ("FOR A CLASS B COMPUTING", 2.9, 33.4),
        ("DEVICE PURSUANT TO", 2.9, 26.0),
        ("SUBPART J OF PART 15", 2.9, 27.0),
        ("OF FCC RULES.”", 2.9, 18.8),
    )
    for i, (t, x, w) in enumerate(rows):
        s.put(words(t, "Arial:bold:italic", w, 1.95, k * SS, WHITE), x + w / 2, 5.3 + 2.62 * i)
    return s


def scale(k):
    """The speaker's volume scale: figures 0 to 10, MIN and MAX."""
    s = Sheet(30, 27, k)
    for i in range(11):
        t = math.radians(-155 + 31 * i)
        n = str(i)
        s.put(
            words(n, TEXT, 1.6 if n == "10" else 0.5 if n == "1" else 0.95, 1.4, k * SS, WHITE),
            15 + 10.6 * math.sin(t),
            13 - 10.6 * math.cos(t),
        )
    s.put(words("MIN", TEXT, 3.9, 1.4, k * SS, WHITE), 5.6, 22.6)
    s.put(words("MAX", TEXT, 4.6, 1.4, k * SS, WHITE), 24.6, 22.6)
    return s


def dinface(k=26, r=6.1):
    """Five-pin DIN socket seen from in front, key up."""
    s = Sheet(2 * r, 2 * r, k, (38, 38, 40))
    s.poly([(r - 1.5, 0), (r + 1.5, 0), (r + 1.5, 2.5), (r - 1.5, 2.5)], (6, 6, 7, 255))
    for t in (-90, -45, 0, 45, 90):
        x, y = r + 3.7 * math.sin(math.radians(t)), r + 3.7 * math.cos(math.radians(t))
        s.dot(x, y, 0.95, (58, 58, 60, 255))
        s.dot(x, y, 0.72, (2, 2, 3, 255))
    return s.done()


def cross(k=20):
    s = Sheet(4, 4, k)
    s.line([(0.5, 2), (3.5, 2)], 0.75)
    s.line([(2, 0.5), (2, 3.5)], 0.75)
    return s.done((10, 10, 11))


def grille(w, h, k=9):
    """Perforated steel: staggered round holes 2.5 mm wide at 3.5 mm, see-through."""
    n = 3
    im = art.Image.new("L", (round(w * k * n), round(h * k * n)), 255)
    d = art.ImageDraw.Draw(im)
    pitch, row, r = 3.5, 3.5 * math.sqrt(3) / 2, 1.24
    for j in range(int((h - 5) / row) + 1):
        y = 3 + j * row
        for i in range(int((w - 5) / pitch) + 1):
            x = 3 + i * pitch + (pitch / 2 if j % 2 else 0)
            if x > w - 2.4:
                continue
            d.ellipse([q * k * n for q in (x - r, y - r, x + r, y + r)], fill=0)
    a = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    return ink(a, (24, 24, 25))


FLAT = {"cone": (62, 40, 34), "surround": (112, 48, 38), "cap": (74, 66, 64), "basket": (20, 20, 21), "steel": (170, 171, 168), "black": (22, 22, 24), "orange": (226, 82, 40)}  # fmt: skip


def artwork(a, lay):
    p, k = {}, 36
    pics = []

    def put(name, pic, kk=k):
        pics.append((name, pic, kk))

    put("roland", traced(marks.ROLAND, 22.2, k, WHITE))
    put("mt32", traced(marks.MT32, 28.6, k, WHITE))
    put("module", squared(30.7, k, WHITE))
    put("part", rule(("PART", 7.0), 14.6, 14.6, 1.95, k).done(WHITE))
    for n, w, h, c in (("MIDI MESSAGE", 20, 1.95, WHITE), ("SOUND GROUP", 20.0, 1.95, SKY), ("VOLUME", 11.0, 1.95, SKY), ("SOUND", 9.8, 1.95, SKY),
                       ("MASTER VOLUME", 23.8, 1.95, WHITE), ("SELECT/VOLUME", 22.4, 1.95, WHITE), ("RHYTHM", 12.3, 1.95, WHITE)):  # fmt: skip
        put("f_" + n, words(n, TEXT, w, h, k, c))
    for n, w in zip("12345", (0.9, 1.7, 1.7, 1.8, 1.7), strict=True):
        put("f_" + n, words(n, TEXT, w, 2.35, k, WHITE))
    put("dots", dots(20).done(WHITE), 20)
    for n, w in (
        ("POWER", 11.9),
        ("DC IN 9V", 14.4),
        ("650mA", 12.0),
        ("USE ROLAND ACB", 24.4),
        ("ADAPTOR ONLY", 21.2),
        ("THRU", 8.8),
        ("OUT", 6.9),
        ("IN", 3.2),
        ("R", 1.9),
        ("L", 1.5),
        ("(MONO)", 11.2),
    ):
        put("r_" + n, words(n, TEXT, w, 2.35 if n == "(MONO)" else 1.95, 30, WHITE), 30)
    put("r_midi", rule(("MIDI", 6.9), 26.8, 26.8, 1.95, 30).done(WHITE), 30)
    put("r_output", rule(("OUTPUT", 13.0), 13.2, 13.2, 1.95, 30).done(WHITE), 30)
    put("r_onoff", switch_marks(30, 16.8, 1.95, "OFF").done(WHITE), 30)
    put("r_polarity", polarity(30).done(WHITE), 30)
    put("r_fcc", fcc(24).done(WHITE), 24)
    put("fostex", traced(marks.FOSTEX, 22.6, k, ORANGE))
    for n, w, h in (
        ("MODEL 6301", 27.8, 2.7),
        ("PERSONAL MONITOR", 48.5, 2.7),
        ("POWER", 13.8, 2.7),
        ("VOLUME", 15.9, 2.7),
    ):
        put("s_" + n, words(n, TEXT, w, h, 30, GREY), 30)
    put("s_onoff", switch_marks(30, 17.2, 1.8, "OFF").done(GREY), 30)
    put("s_scale", scale(18).done(GREY), 18)
    put("cross", cross(), 20)
    w, z0, z1 = lay.GRILLE
    grille(w, z1 - z0).save(f"{a}/mt32_grille.png")
    sheet = art.Atlas(2048, 1792, bg=(200, 204, 210, 0), pad=6)
    for name, pic, kk in sorted(pics, key=lambda q: -q[1].height):
        p[name] = (sheet.add(pic), pic.width / kk, pic.height / kk)
    sheet.im.save(f"{a}/mt32_decals.png")
    flat = art.Atlas(512, 512, bg=(20, 20, 21, 255))
    im = dinface()
    p["din5"] = (flat.add(im), 12.2, 12.2)
    patch = {}
    for n, c in FLAT.items():
        r = flat.add(art.Image.new("RGBA", (18, 18), (*c, 255)))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    flat.im.convert("RGB").save(f"{a}/mt32_print.png")
    return {"p": p, "flat": patch}
