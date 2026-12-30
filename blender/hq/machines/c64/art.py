"""Printed matter for the Commodore 64 set: badges, labels, key legends (Pillow only).

Fonts, both SIL OFL and fetched from github.com/google/fonts, are looked up in $HQ_FONTS:
Michroma.ttf (close to the Microgramma of the Commodore word mark) and
BarlowSemi-Medium.ttf (close to the engraved gothic on the keycaps). Lato stands in.
"""

import math
import os

import art
from machines.c128 import symbols as c128_symbols

SILVER, WHITE = (222, 220, 214), (238, 236, 226)
RAINBOW = ((222, 74, 58), (238, 160, 44), (236, 214, 60), (84, 178, 84), (62, 146, 212))
CAP, FCAP = (50, 43, 36), (106, 101, 88)
PPM = 9.0
# plain small parts share the badge material and sample one flat patch each: fewer draws
SWATCH = {"black": "#1f1f20", "dark": "#1c1917", "void": "#070707", "socket": "#3d3d40", "groove": "#8d8169",
          "seam": "#3c352b", "monline": "#6f685d", "rib": "#8f8570", "monrib": "#8a8277", "yellow": "#c9a52c", "red": "#8c1d18", "white": "#d8d6cf",
          "pcb": "#26402f", "gold": "#94865c", "cable": "#1d1d1e"}  # fmt: skip


def face(name, px):
    path = os.path.join(os.environ.get("HQ_FONTS", ""), name)
    if os.path.exists(path):
        return art.ImageFont.truetype(path, round(px))
    return art.font("Lato:black" if name.startswith("Mich") else "Lato:medium", px)


def chicken(d, x, y, s, ink):
    """The C= emblem in an s-high box."""
    r = s / 2
    cx, cy = x + r, y + r
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in _arc(78, 282)]
    q = 0.52 * r
    pts += [(cx + q * math.cos(a), cy + q * math.sin(a)) for a in reversed(_arc(66, 294))]
    d.polygon(pts, fill=ink)
    for f in (-1, 1):
        d.polygon([(cx + 0.30 * r, cy + f * 0.05 * r), (cx + 0.30 * r, cy + f * 0.46 * r),
                   (cx + 1.18 * r, cy + f * 0.46 * r), (cx + 0.80 * r, cy + f * 0.05 * r)], fill=ink)  # fmt: skip


def _arc(a, b, n=40):
    return [math.radians(a + (b - a) * i / n) for i in range(n + 1)]


def word(d, x, y, w, s, ink, h, fat=0.045):
    """Word mark squeezed to exactly w wide, h = font size, y = middle."""
    f = face("Michroma.ttf", h)
    st = max(1, round(h * fat))
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=st)
    im = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, stroke_width=st, stroke_fill=255)
    im = im.resize((round(w), im.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(x), round(y - im.height / 2)), im)


def plate(w, h, bg, k=14, ss=2):
    im = art.Image.new("RGB", (round(w * k) * ss, round(h * k) * ss), bg)
    return im, art.ImageDraw.Draw(im), k * ss


def done(im, ss=2):
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS).convert("RGBA")


def stripes(d, k, x0, x1, y0, y1, q=0.7):
    p = (y1 - y0) / (len(RAINBOW) - 1 + q)
    for i, c in enumerate(RAINBOW):
        d.rectangle((x0 * k, (y0 + i * p) * k, x1 * k, (y0 + (i + q) * p) * k), fill=c)


def badge64():
    im, d, k = plate(109, 9.4, (84, 80, 74))
    chicken(d, 3.6 * k, 1.5 * k, 6.4 * k, SILVER)
    word(d, 12.4 * k, 4.7 * k, 42.4 * k, "commodore", SILVER, 6.2 * k, 0.03)
    stripes(d, k, 56.8, 88.4, 1.6, 8.0, 0.58)
    word(d, 90.7 * k, 4.7 * k, 13.9 * k, "64", SILVER, 6.6 * k, 0.05)
    return done(im)


def badge_power():
    im, d, k = plate(26, 9.4, (84, 80, 74))
    word(d, 2.6 * k, 4.8 * k, 13.4 * k, "POWER", SILVER, 3.0 * k, 0.05)
    return done(im)


def rating64():
    """Plate under the machine, after a photo of an English-made one; the serial number is left out."""
    w, h = 47.5, 37.0
    im, d, k = plate(w, h, (20, 20, 22), 10)
    ink = (24, 24, 30)

    def at(px, py):  # pixels of the photo crop
        return (px - 190) * w / 1090 * k, (py - 1235) * h / 840 * k

    d.rounded_rectangle((*at(220, 1262), *at(1252, 2062)), 1.8 * k, fill=(158, 158, 172))
    for y in (1477, 1628, 1715, 1828, 1970):
        d.line((*at(220, y), *at(1252, y)), fill=ink, width=round(0.35 * k))
    chicken(d, *at(315, 1280), 7.7 * k, ink)
    x0, y0 = at(565, 1368)
    word(d, x0, y0, at(1160, 0)[0] - x0, "commodore", ink, 3.6 * k, 0.05)
    for x0, x1, base, size, s in ((615, 850, 1595, 3.9, "C 64"), (312, 1170, 1698, 2.3, "Allg. Gen. n. DBP-Vfg. 529/70"), (268, 812, 1803, 2.7, "5 V = ; 9 V ~"),
                                  (1025, 1225, 1803, 2.7, "15 W"), (250, 745, 1918, 2.9, "SER.NO.U.K."), (428, 1042, 2043, 2.3, "MADE IN ENGLAND")):  # fmt: skip
        f = face("Barlow-Medium.ttf", size * 1.42 * k)
        t = art.Image.new("L", (round(f.getlength(s)), round(size * 2 * k)), 0)
        art.ImageDraw.Draw(t).text((0, size * 1.45 * k), s, font=f, fill=255, anchor="ls")
        x, y = at(x0, base)
        t = t.resize((round(at(x1, 0)[0] - x), t.height), art.Image.LANCZOS)
        im.paste(ink, (round(x), round(y - size * 1.45 * k)), t)
    return done(im)


def curve_shade(path, high=30.0, reach=90.0):
    """The baked shadow worked out for a bare desk: across, how far a face looks down (0 to 1); upwards, its height over the desk
    (0 to `high` mm). It is the share of the light no desk stops within `reach` mm, as pipeline.bake_ao counts it, and fades out
    towards the floor of the case, which is lit as if the machine were lifted."""
    import numpy as np

    u, v = np.meshgrid((np.arange(64) + 0.5) / 64, (np.arange(128) + 0.5) / 128)
    r, ang = np.sqrt(u), math.tau * v  # directions spread as the light on a face counts
    side, out = r * np.cos(ang), np.sqrt(1 - u)
    im = art.Image.new("RGB", (128, 32))
    for i in range(128):
        s = i / 127
        t = min(max((s - 0.45) / 0.5, 0), 1)
        t = t * t * (3 - 2 * t)
        z = -s * out + math.sqrt(1 - s * s) * side
        for j in range(32):
            open_ = float((z > -(j / 31) * high / reach).mean())
            im.putpixel((i, 31 - j), (round(255 * (open_**0.85 * (1 - t) + t)),) * 3)
    im.save(path)


def badge1541():
    im, d, k = plate(182, 18.5, (84, 74, 72), 8)
    chicken(d, 6 * k, 4 * k, 10 * k, SILVER)
    word(d, 19 * k, 9.6 * k, 43.5 * k, "commodore", SILVER, 7.4 * k, 0.035)
    stripes(d, k, 67.5, 111, 1.6, 17.2)
    word(d, 143 * k, 9.4 * k, 23 * k, "1541", SILVER, 9 * k, 0.05)
    return done(im)


def badge1702():
    im, d, k = plate(115, 17.6, (92, 86, 76), 9)
    chicken(d, 3.4 * k, 3.3 * k, 8.6 * k, SILVER)
    word(d, 14.6 * k, 8.0 * k, 47.6 * k, "commodore", SILVER, 6.4 * k, 0.04)
    stripes(d, k, 65.4, 88.4, 1.4, 15.8)
    d.rectangle((91 * k, 0, 104.4 * k, 17.6 * k), fill=(14, 13, 13))
    d.text((97.7 * k, 14.6 * k), "POWER", font=face("BarlowSemi-Medium.ttf", 2.9 * k), fill=WHITE, anchor="ms")
    return done(im)


def lines(rows, w, h, bg, ink, k=10, border=None):
    """Small printed label: rows of (x_mm, baseline_mm, size_mm, text[, 'word'])."""
    im, d, k = plate(w, h, bg, k)
    if border:
        d.rectangle((1.2 * k, 1.2 * k, (w - 1.2) * k, (h - 1.2) * k), outline=ink, width=round(border * k))
    for x, y, s, t, *kind in rows:
        if kind and kind[0] == "logo":
            chicken(d, x * k, (y - s) * k, s * k, ink)
            word(d, (x + s * 1.35) * k, (y - s * 0.46) * k, s * 5.6 * k, t, ink, s * 0.98 * k, 0.03)
        else:
            d.text((x * k, y * k), t, font=face("BarlowSemi-Medium.ttf", s * k), fill=ink, anchor="ls")
    return done(im)


def tag1702():
    im, d, k = plate(60, 12.4, (255, 255, 255), 12)
    word(d, 4.6 * k, 3.7 * k, 43 * k, "VIDEO MONITOR", (0, 0, 0), 3.5 * k, 0.05)
    word(d, 4.6 * k, 8.8 * k, 35 * k, "MODEL  1702", (0, 0, 0), 3.5 * k, 0.05)
    ink = art.Image.new("RGBA", done(im).size, (40, 36, 34, 0))
    ink.putalpha(done(im).convert("L").point(lambda v: 255 - v))
    return ink


def jacks1702():
    """Signal panel on the back of the 1702; y runs down from its upper edge."""
    im, d, k = plate(62, 122, (17, 16, 16), 6)
    ink, lw = (226, 226, 222), round(0.6 * k)

    def text(x, y, s, size=4.6, gap=False):
        f = face("BarlowSemi-Medium.ttf", size * k)
        if gap:
            w = d.textlength(s, font=f) / 2 + k
            d.rectangle((x * k - w, (y - 3) * k, x * k + w, y * k), fill=(17, 16, 16))
        d.text((x * k, y * k), s, font=f, fill=ink, anchor="ms", stroke_width=round(0.12 * k), stroke_fill=ink)

    d.rectangle((2 * k, 14.2 * k, 60 * k, 36.5 * k), outline=ink, width=lw)
    d.rectangle((2 * k, 43.4 * k, 60 * k, 71.8 * k), outline=ink, width=lw)
    text(30, 16, "AUDIO", gap=True)
    text(31, 45.2, "COMMODORE VIDEO", gap=True)
    text(14, 56.5, "LUMA")
    text(47, 56.5, "CHROMA")
    text(31.5, 82.5, "SIGNAL SELECT")
    text(14.5, 89.4, "FRONT")
    text(47.5, 89.4, "REAR")
    return done(im)


def label1702():
    """European rating plate, after "Commodore 1702 (made by JVC) back.jpg"; the number stays blank."""
    im, d, k = plate(146, 124, (16, 15, 15), 7)
    ink = (226, 226, 222)
    d.rounded_rectangle((1.4 * k, 1.4 * k, 144.6 * k, 122.6 * k), 3 * k, outline=ink, width=round(0.6 * k))

    def P(x, y):  # pixels of the photo
        return (x - 315) * 0.445, (y - 343) * 0.443

    def text(x, y, s, size=5.0, w=None):
        x, y = P(x, y)
        f = face("BarlowSemi-Medium.ttf", size * k)
        t = art.Image.new("L", (round(d.textlength(s, font=f)) + 4, round(size * k * 1.4)), 0)
        art.ImageDraw.Draw(t).text((2, size * k), s, font=f, fill=255, anchor="ls", stroke_width=round(0.09 * k), stroke_fill=255)
        if w:
            t = t.resize((round(w * 0.445 * k), t.height), art.Image.LANCZOS)
        im.paste(ink, (round(x * k), round((y - size) * k)), t)

    x, y = P(350, 372)
    chicken(d, x * k, (y - 9) * k, 9 * k, ink)
    word(d, (x + 12.6) * k, (y - 4) * k, 60 * k, "commodore", ink, 9 * k, 0.03)
    for px, py, w, h, s in ((349, 388, 217, 11, "MODEL NO. 1702"), (349, 407, 57, 6.6, "220V ~"), (447, 408, 40, 6.6, "50Hz"), (529, 409, 37, 6.6, "70W")):
        x, y = P(px, py)
        word(d, x * k, y * k, w * 0.445 * k, s, ink, h * k, 0.01)
    for q in (0, 6):
        d.rectangle((P(594 + q, 0)[0] * k, P(0, 405 + q)[1] * k, P(617 - q, 0)[0] * k, P(0, 428 - q)[1] * k), outline=ink, width=round(0.9 * k))
    for py, w, s in ((443, 252, "CAUTION - TO PREVENT ELECTRIC SHOCK, DO NOT REMOVE COVER."), (455, 297, "NO USER-SERVICEABLE PARTS INSIDE. REFER SERVICING TO QUALIFIED SERVICE"),
                     (463, 43, "PERSONNEL."), (478, 262, "ACHTUNG - GEHÄUSE NICHT ENTFERNEN UM ELEKTRISCHE SCHLÄGE ZU"),
                     (488, 288, "VERMEIDEN. REPARATUREN DÜRFEN NUR DURCH FACHPERSONAL VORGENOMMEN"), (497, 31, "WERDEN."), (511, 53, "Vfg. 1046/84"),
                     (523, 134, "BAUARTZULASSUNG NDS 151/84 RÖ"), (535, 213, "DIE IN DIESEM GERÄT ENTSTEHENDE RÖNTGENSTRAHLUNG"), (546, 226, "IST AUSREICHEND ABGESCHIRMT (ORTSDOSISLEISTUNG IN 5cm"),
                     (557, 172, "ABSTAND WENIGER ALS 20µR/h (1.4pA/kg))."), (567, 166, "-BESCHLEUNIGUNGSSPANNUNG MAXIMAL 25kV")):
        text(320, py, s, 4.4, w)
    text(340, 615, "SERIAL NO", 5.0, 47)
    text(565, 605, "CM20716-A02", 3.8, 53)
    text(560, 616, "MADE IN JAPAN", 3.8, 58)
    (x0, y0), (x1, y1) = P(418, 597), P(546, 617)
    d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=(224, 222, 216))
    return done(im)


def vc1541():
    """European rating plate, after "Commodore VC-1541 disk drive (rear badge).jpg"; number blank."""
    im, d, k = plate(51.8, 40, (212, 213, 216), 9)
    ink = (26, 25, 27)
    d.rectangle((1.6 * k, 2.4 * k, 50.2 * k, 37.6 * k), outline=ink, width=round(0.45 * k))
    for y in (9.2, 16.2, 21.2, 26.0):
        d.line((1.6 * k, y * k, 50.2 * k, y * k), fill=ink, width=round(0.35 * k))
    chicken(d, 5.4 * k, 3.7 * k, 4.2 * k, ink)
    word(d, 10.6 * k, 5.9 * k, 34 * k, "commodore", ink, 4.6 * k, 0.05)

    def text(x, y, s, size, w):
        f = face("BarlowSemi-Medium.ttf", size * k)
        t = art.Image.new("L", (round(d.textlength(s, font=f)) + 4, round(size * k * 1.4)), 0)
        art.ImageDraw.Draw(t).text((2, size * k), s, font=f, fill=255, anchor="ls", stroke_width=round(0.05 * k), stroke_fill=255)
        im.paste(ink, (round(x * k), round((y - size) * k)), t.resize((round(w * k), t.height), art.Image.LANCZOS))

    text(4.0, 14.6, "MODEL NO.", 4.6, 18.6)
    word(d, 25.4 * k, 12.7 * k, 20.6 * k, "VC-1541", ink, 5.2 * k, 0.055)
    text(4.0, 20.3, "POWER", 4.2, 10.8)
    text(20.4, 20.3, "220V  50VA", 4.2, 25)
    text(4.0, 25.2, "SERIAL NO.", 4.2, 17.4)
    for x, y, w, s in ((6, 29.0, 34, "ATTEMPTED  REPAIR  BY"), (6, 31.6, 34, "UNAUTHORIZED PERSONS"), (6, 34.2, 22, "VOIDS WARRANTY."), (17, 36.8, 23, "MADE  IN  JAPAN")):
        text(x, y, s, 2.9, w)
    return done(im)


def fusecap():
    """White arrow and FUSE printed round the bayonet cap, screwdriver cross in the middle."""
    n = 360
    im = art.Image.new("RGBA", (n, n), (226, 226, 222, 0))
    d = art.ImageDraw.Draw(im)
    ink = (226, 226, 222, 255)
    d.arc((26, 26, n - 26, n - 26), 235, 300, fill=ink, width=12)
    x, y = n / 2 + 148 * math.cos(math.radians(232)), n / 2 + 148 * math.sin(math.radians(232))
    d.polygon([(x - 20, y + 14), (x + 26, y - 30), (x + 22, y + 22)], fill=ink)
    f = face("BarlowSemi-Medium.ttf", 58)
    for i, c in enumerate("FUSE"):
        a = 58 + (3 - i) * 21  # reads from the right, as the cap sits turned
        t = art.Image.new("L", (70, 70), 0)
        art.ImageDraw.Draw(t).text((35, 35), c, font=f, fill=255, anchor="mm", stroke_width=2, stroke_fill=255)
        t = t.rotate(90 - a, art.Image.BICUBIC)
        cx, cy = n / 2 + 138 * math.cos(math.radians(a)), n / 2 + 138 * math.sin(math.radians(a))
        im.paste(ink, (round(cx - 35), round(cy - 35)), t)
    for w, h in ((74, 12), (12, 74)):
        d.rectangle((n / 2 - w / 2, n / 2 - h / 2, n / 2 + w / 2, n / 2 + h / 2), fill=(4, 4, 4, 255))
    return im


def ink_only(s, h_mm, color, font="BarlowSemi-Medium.ttf", k=14):
    f = face(font, h_mm * k)
    x0, y0, x1, y1 = f.getbbox(s)
    im = art.Image.new("RGBA", (x1 - x0 + 8, y1 - y0 + 8), (*color, 0))
    art.ImageDraw.Draw(im).text((4 - x0, 4 - y0), s, font=f, fill=(*color, 255))
    return im


# --- PETSCII front legends: left = C= key, right = shift ---------------------


def petscii(d, x, y, s, name, ink, bg, lw):
    """One boxed 8x8 graphics character, y down. Only plus4/art.py uses it and GFX; the brown caps have FRONTS."""

    def r(x0, y0, x1, y1):
        d.rectangle((x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s), fill=ink)

    def ln(*p):
        d.line([(x + a * s, y + b * s) for a, b in p], fill=ink, width=lw)

    fills = {
        "upper": [(0, 0, 1, .3)], "upper2": [(0, 0, 1, .2)], "lower4": [(0, .5, 1, 1)], "lower3": [(0, .62, 1, 1)],
        "lower2": [(0, .75, 1, 1)], "left1": [(0, 0, .2, 1)], "left2": [(0, 0, .3, 1)], "left3": [(0, 0, .4, 1)],
        "left4": [(0, 0, .5, 1)], "right2": [(.7, 0, 1, 1)], "right1": [(.85, 0, 1, 1)], "qlr": [(.5, .5, 1, 1)],
        "qll": [(0, .5, .5, 1)], "qur": [(.5, 0, 1, .5)], "qul": [(0, 0, .5, .5)],
        "qdiag": [(0, 0, .5, .5), (.5, .5, 1, 1)], "top1": [(0, 0, 1, .12)], "bot1": [(0, .88, 1, 1)],
    }  # fmt: skip
    strokes = {
        "teeR": [((.5, 0), (.5, 1)), ((.5, .5), (1, .5))], "teeL": [((.5, 0), (.5, 1)), ((0, .5), (.5, .5))],
        "teeU": [((0, .5), (1, .5)), ((.5, 0), (.5, .5))], "teeD": [((0, .5), (1, .5)), ((.5, .5), (.5, 1))],
        "cSE": [((.5, 1), (.5, .5), (1, .5))], "cSW": [((.5, 1), (.5, .5), (0, .5))],
        "cNE": [((.5, 0), (.5, .5), (1, .5))], "cNW": [((.5, 0), (.5, .5), (0, .5))],
        "h": [((0, .5), (1, .5))], "h1": [((0, .3), (1, .3))], "h2": [((0, .7), (1, .7))], "v": [((.5, 0), (.5, 1))],
        "v1": [((.35, 0), (.35, 1))], "v2": [((.65, 0), (.65, 1))], "x": [((0, 0), (1, 1)), ((0, 1), (1, 0))],
        "up": [((0, 1), (1, 0))], "dn": [((0, 0), (1, 1))], "plus": [((0, .5), (1, .5)), ((.5, 0), (.5, 1))],
    }  # fmt: skip
    for q in fills.get(name, ()):
        r(*q)
    for q in strokes.get(name, ()):
        ln(*q)
    arcs = {"aSW": (0, 1), "aSE": (1, 1), "aNW": (0, 0), "aNE": (1, 0)}
    if name in arcs:  # quarter circle centred on a corner
        a, b = arcs[name]
        q = 0.6
        start = {(0, 1): -90, (1, 1): 180, (0, 0): 0, (1, 0): 90}[(a, b)]
        d.arc((x + (a - q) * s, y + (b - q) * s, x + (a + q) * s, y + (b + q) * s), start, start + 90, ink, lw)
    if name in ("chk", "chkL", "chkD"):
        n = 8
        for i in range(n):
            for j in range(n):
                if (i + j) % 2 and not (name == "chkL" and i >= n / 2) and not (name == "chkD" and j < n / 2):
                    r(i / n, j / n, (i + 1) / n, (j + 1) / n)
    if name in ("triLL", "triLR"):
        a = [(0, 0), (1, 1), (0, 1)] if name == "triLL" else [(1, 0), (1, 1), (0, 1)]
        d.polygon([(x + p * s, y + q * s) for p, q in a], fill=ink)
    if name in ("disc", "ring", "spade", "heart", "diam", "club"):
        r(0, 0, 1, 1)
        el = [((0.5, 0.5), 0.38)] if name in ("disc", "ring") else []
        poly = []
        if name == "heart":
            el, poly = [((0.33, 0.36), 0.2), ((0.67, 0.36), 0.2)], [(0.14, 0.43), (0.86, 0.43), (0.5, 0.88)]
        if name == "spade":
            el, poly = [((0.33, 0.56), 0.19), ((0.67, 0.56), 0.19)], [(0.14, 0.5), (0.86, 0.5), (0.5, 0.1)]
        if name == "club":
            el = [((0.5, 0.29), 0.18), ((0.29, 0.57), 0.18), ((0.71, 0.57), 0.18)]
        if name == "diam":
            poly = [(0.5, 0.08), (0.88, 0.5), (0.5, 0.92), (0.12, 0.5)]
        for (a, b), q in el:
            d.ellipse((x + (a - q) * s, y + (b - q) * s, x + (a + q) * s, y + (b + q) * s), fill=bg)
        if poly:
            d.polygon([(x + a * s, y + b * s) for a, b in poly], fill=bg)
        if name in ("spade", "club"):
            d.polygon([(x + a * s, y + b * s) for a, b in ((0.5, 0.5), (0.64, 0.9), (0.36, 0.9))], fill=bg)
        if name == "ring":
            d.ellipse((x + 0.24 * s, y + 0.24 * s, x + 0.76 * s, y + 0.76 * s), fill=ink)
    d.rectangle((x, y, x + s, y + s), outline=ink, width=lw)


GFX = {
    "Q": "teeR disc", "W": "teeL ring", "E": "teeU h1", "R": "teeD h2", "T": "top1 v1", "Y": "upper2 v2",
    "U": "upper aSE", "I": "lower4 aSW", "O": "lower3 left1", "P": "lower2 right1", "@": "bot1 right1",
    "*": "triLL h", "A": "cSE spade", "S": "cSW heart", "D": "qlr h1", "F": "qll h2", "G": "left1 v1",
    "H": "left2 v2", "J": "left3 aNE", "K": "left4 aNW", "L": "right2 bot1", "Z": "cNE diam", "X": "cNW club",
    "C": "qur h", "V": "qul x", "B": "qdiag v", "N": "right2 up", "M": "right1 dn", "+": "chk plus",
    "-": "chkL v", "£": "chkD triLR",
}  # fmt: skip


def keyface(w, h, bg, draw):
    ss = 3
    k = PPM * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    draw(art.ImageDraw.Draw(im), k)
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def top_art(key, w, h):
    f = "BarlowSemi-Medium.ttf"
    s, bg = key["top"], key["bg"]

    def center(d, k, y, t, size, gap=0.0):
        ft = face(f, size * 1.4 * k)
        st = round(0.03 * k)
        n = [d.textlength(c, font=ft) + gap * k for c in t]
        x = (w * k - sum(n) + gap * k) / 2
        for c, q in zip(t, n, strict=True):
            d.text((x, y * k), c, font=ft, fill=WHITE, anchor="ls", stroke_width=st, stroke_fill=WHITE)
            x += q

    def arrow(d, k, x, y, ln, way):
        art.arrow(d, (x - ln / 2) * k, (y - ln / 2) * k, ln * k, way, WHITE, round(0.34 * k))

    def draw(d, k):
        if s == "C=":
            chicken(d, (w / 2 - 2.5) * k, (h / 2 - 2.1) * k, 4.2 * k, WHITE)
        elif s in ("larr", "uarr"):
            arrow(d, k, w / 2, h / 2, 5.2, s[0])
        elif s.startswith("CRSR"):
            center(d, k, h / 2 + 1.2, "CRSR", 2.4, 0.15)
            a, b = ("u", "d") if s[-1] == "v" else ("l", "r")
            arrow(d, k, w / 2, h / 2 - 3.4, 2.7, a)
            arrow(d, k, w / 2, h / 2 + 3.4, 2.7, b)
        elif "\n" in s:
            a, b = s.split("\n")
            if len(a) == 1:  # shifted over unshifted
                center(d, k, h / 2 - 0.9, a, 3.0)
                center(d, k, h / 2 + 3.7, b, 3.5)
            else:
                center(d, k, h / 2 - 0.4, a, 2.7, 0.25)
                center(d, k, h / 2 + 3.5, b, 2.7, 0.25)
        elif len(s) == 1:
            center(d, k, h / 2 + 1.9, s, 4.3 if s not in "*" else 5.4)
        else:
            center(d, k, h / 2 + 1.5, s, 3.2, 1.9 if s[0] == "f" else 1.0 if len(s) < 6 else 0.5)

    return keyface(w, h, bg, draw)


# Key fronts as printed on the brown caps of the C64 and the VIC-20, measured on "Commodore-VIC-20-FL.jpg"
# (Evan-Amos) and checked against pictures of a C64. A number is the share of the box that a bar fills or where a line runs.
FRONTS = {
    "Q": "teeR disc", "W": "teeL ring", "E": "teeU h.27", "R": "teeD h.77", "T": "top.18 v.27", "Y": "top.32 v.73",
    "U": "top.47 aSE", "I": "bot.52 aSW", "O": "bot.4 left.2+top.2", "P": "bot.3 right.22+top.2", "@": "bot.18 right.2+bot.18",
    "*": "triUR h.5", "A": "cSE spade", "S": "cSW heart", "D": "qSE h.36", "F": "qSW h.66", "G": "left.16 v.36",
    "H": "left.3 v.66", "J": "left.42 aNE", "K": "left.52 aNW", "L": "right.45 left.18+bot.18", "Z": "cNE diam", "X": "cNW club",
    "C": "qNE h.5", "V": "qNW x", "B": "qNW+qSE v.5", "N": "right.33 up", "M": "right.18 dn", "+": "chk plus",
    "-": "chkL v.5", "£": "chkD triUL",
}  # fmt: skip


def front_symbol(d, x, y, s, name, ink, bg, lw):
    """One boxed symbol: light print on the dark cap, a filled suit touches its box."""
    if name == "ring":
        for q, col in ((0.47, ink), (0.29, bg)):
            d.ellipse((x + (0.5 - q) * s, y + (0.5 - q) * s, x + (0.5 + q) * s, y + (0.5 + q) * s), fill=col)
    elif name in ("disc", "spade", "heart", "diam", "club"):
        g = 0.08 * s
        c128_symbols.symbol(d, x - g, y - g, s + 2 * g, name, ink, bg, 0)
    elif name[0] == "a":
        a, b, r = "E" in name[1:], "S" in name[1:], 0.55 * s
        cx, cy = x + a * s, y + b * s
        start = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[(a, b)]
        d.arc((cx - r, cy - r, cx + r, cy + r), start, start + 90, ink, lw)
    elif name.startswith("chk"):  # small dark dots in a light ground, eight to a side
        n = 8
        for j in range(n):
            for i in range(n):
                if (name == "chkL" and i >= n / 2) or (name == "chkD" and j < n / 2):
                    continue
                q = (x + i * s / n, y + j * s / n, x + (i + 1) * s / n, y + (j + 1) * s / n)
                d.rectangle(q, fill=ink)
                if (i + j) % 2:
                    m = 0.12 * s / n
                    d.ellipse((q[0] + m, q[1] + m, q[2] - m, q[3] - m), fill=bg)
    else:
        c128_symbols.symbol(d, x, y, s, name, ink, bg, lw)
    d.rectangle((x, y, x + s, y + s), outline=ink, width=lw)


def front_pi(d, k, cx, ink):
    """The bold pi under the up arrow, 3 mm high."""
    for line in ([(-1.35, 1.5), (-1.1, 1.1), (-0.7, 0.95), (1.4, 0.95)], [(-0.5, 1.0), (-0.6, 2.4), (-0.85, 3.2), (-1.1, 3.4)],
                 [(0.55, 1.0), (0.5, 2.6), (0.6, 3.2), (0.9, 3.4), (1.25, 3.2)]):  # fmt: skip
        w = 0.56 * k
        q = [((cx + a) * k, b * k) for a, b in line]
        d.line(q, fill=ink, width=round(w), joint="curve")
        for a, b in (q[0], q[-1]):
            d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=ink)


def front_art(key, w, h):
    s, bg = key["front"], key["bg"]

    def draw(d, k):
        if s == "π":
            return front_pi(d, k, w / 2, WHITE)
        if s in FRONTS:
            b, gap, y = 3.5, 0.9, 0.7
            for i, n in enumerate(FRONTS[s].split()):
                front_symbol(d, (w / 2 - b - gap / 2 + i * (b + gap)) * k, y * k, b * k, n, WHITE, bg, round(0.27 * k))
            return
        rows = s.split("\n")
        size = (3.6 if s[0] == "f" else 3.0) if len(rows) == 1 else 1.75
        for i, t in enumerate(rows):
            ft = face("BarlowSemi-Medium.ttf", size * 1.4 * k)
            t = t.replace("f", "f  ") if t[0] == "f" else t
            d.text((w / 2 * k, (0.7 + size + i * (size + 0.45)) * k), t, font=ft, fill=WHITE, anchor="ms",
                   stroke_width=0, stroke_fill=WHITE)  # fmt: skip

    return keyface(w, h, bg, draw)


def artwork(a, keys, top, front):
    """keys: list of dicts (w, top, front, bg); top/front: functions width -> (w, h) in mm."""
    out = {}
    at = art.Atlas(2048, 2048, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("rear1702", label1702())  # tall ones first: the atlas fills shelf by shelf
    put("jacks1702", jacks1702())
    put("rear1541", vc1541())
    put("rating64", rating64())
    put("fusecap", fusecap().resize((200, 200), art.Image.LANCZOS))
    put("b64", badge64())
    put("b1541", badge1541())
    put("bpower", badge_power())
    put("b1702", badge1702())
    dark = (44, 40, 38)
    put("m1702", tag1702())
    put("dPWR", ink_only("POWER", 3.0, (208, 208, 204)))
    ink = (208, 208, 204)
    for s in ("1-on", "0-off"):
        put(s, ink_only(s, 4.4, (226, 226, 222)))
    for s in ("CONTROL", "PORT 1", "PORT 2", "ON", "OFF"):
        put(s, ink_only(s, 3.0, ink))
    for s in ("VIDEO", "AUDIO", "POWER"):
        put("d" + s, ink_only(s, 3.6, dark))
    for s in ("TINT", "COLOR", "BRIGHT", "CONTRAST", "H.POSITION", "V.HOLD", "VOLUME"):  # raised, in the colour of the case
        put("k" + s, ink_only(s, 2.6, (134, 126, 114)))
    em = art.Image.new("RGBA", (240, 240), (120, 110, 94, 0))
    d = art.ImageDraw.Draw(em)
    d.rounded_rectangle((3, 3, 236, 236), 24, fill=(120, 110, 94, 46))
    d.rounded_rectangle((3, 3, 236, 236), 24, outline=(104, 94, 78, 230), width=5)
    chicken(d, 40, 44, 156, (232, 224, 204, 200))
    chicken(d, 44, 48, 156, (104, 94, 78, 170))
    chicken(d, 42, 46, 156, (170, 160, 140, 255))
    put("emblem", em.resize((160, 160), art.Image.LANCZOS))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/c64_decals.png")

    curve_shade(f"{a}/c64_curve.png")
    ka = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    blank = {}
    for c in (CAP, FCAP):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[c] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    tops = [ka.add(top_art(k, *top(k["w"]))) if k["top"] else None for k in keys]
    fronts = [ka.add(front_art(k, *front(k["w"]))) if k["front"] else None for k in keys]
    ks = [{"top": t, "front": f, "blank": blank[k["bg"]]} for k, t, f in zip(keys, tops, fronts, strict=True)]
    ka.im.convert("RGB").save(f"{a}/c64_keys.png")
    out["keys"] = ks
    out["capblank"] = blank[CAP]
    return out
