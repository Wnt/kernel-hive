"""Printed matter for the Commodore C2N (1530) cassette recorder, drawn after the pictures in vic20.sources.md.

`pictures()` returns {name: picture}; the machine that uses the recorder packs them into its own atlas and hands the
rects to `c2n.recorder`. Sizes are millimetres, y runs down.
"""

import art
from c64_art import chicken, done, face, plate, word

ALU, INK = (206, 206, 208), (24, 21, 21)
FACE = (126.0, 37.0)  # printed strip under the cassette door
WINDOW = (108.4, 51.6)
GOTHIC = "BarlowSemi-Medium.ttf"


def _mask(w, h, k, draw, ss=2):
    """Ink-only print: `draw(d, k, on, off)` paints a mask, which becomes the alpha of INK."""
    im = art.Image.new("L", (round(w * k) * ss, round(h * k) * ss), 0)
    draw(art.ImageDraw.Draw(im), k * ss)
    im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*INK, 0))
    out.putalpha(im)
    return out


# The Commodore word mark in units of its x-height, traced from D/08 and D/02 (see vic20.sources.md): heavy stems (0.36),
# lighter bars (0.25), letters nearly touching. (letter, width)
WORD = (("c", 1.30), ("o", 1.32), ("m", 2.05), ("m", 2.05), ("o", 1.32), ("d", 1.28), ("o", 1.32), ("r", 0.98), ("e", 1.28))


def wordmark(im, x, y, w, ink, s=0.36, b=0.25):
    """Draw it w pixels wide with its left end at x and its base line at y; s, b = weight of stems and bars."""
    gap = 0.055
    total = sum(q for _, q in WORD) + gap * 8
    u = 160  # pixels per x-height while drawing
    t = art.Image.new("L", (round(total * u) + 2, round(1.5 * u)), 0)
    d = art.ImageDraw.Draw(t)

    def bar(x0, y0, x1, y1, c=255, r=0.0, **kw):  # y up from the base line
        box = (x0 * u, (1.46 - y1) * u, x1 * u, (1.46 - y0) * u)
        d.rounded_rectangle(box, r * u, fill=c, **kw) if r else d.rectangle(box, fill=c)

    q = 0.0
    for c, n in WORD:
        if c in "code":
            bar(q, 0, q + n, 1, r=0.40)
            bar(q + s, b, q + n - s, 1 - b, 0, r=0.17)
        if c == "c":
            bar(q + n - s - 0.05, 0.415, q + n, 0.60, 0)
        elif c == "d":
            bar(q + n - s, 0, q + n, 1.40)
        elif c == "e":
            bar(q + s - 0.02, 0.40, q + n, 0.60)
            bar(q + n - s - 0.12, 0.315, q + n, 0.405, 0)
        elif c == "m":
            bar(q, 0, q + n, 1, r=0.32)
            bar(q, 0, q + s, 1)
            bar(q + s, 0, q + n, 0.4)
            m = (n - 3 * s) / 2
            for i in (0, 1):
                a = q + s + i * (m + s)
                bar(a, -0.1, a + m, 1 - b, 0, r=0.14)
                bar(a, -0.1, a + m, 0.3, 0)
        elif c == "r":
            bar(q + 0.1, 0.45, q + n, 1, r=0.30)
            bar(q + s, 0, q + n - s, 1 - b, 0, r=0.14)
            bar(q + s, 0, q + n, 0.56, 0)
            bar(q, 0, q + s, 1)
        q += n + gap
    k = w / t.width
    t = t.resize((round(w), round(t.height * k)), art.Image.LANCZOS)
    im.paste(ink, (round(x), round(y - 1.46 * u * k)), t)


def spaced(d, x, y, s, size, gap, ink, k, stroke=0.0):
    """Text centred on x with its baseline at y, letters `gap` mm apart."""
    f = face(GOTHIC, size * 1.4 * k)
    n = [d.textlength(c, font=f) + gap * k for c in s]
    q = x * k - (sum(n) - gap * k) / 2
    for c, w in zip(s, n, strict=True):
        d.text((q, y * k), c, font=f, fill=ink, anchor="ls", stroke_width=round(stroke * k), stroke_fill=ink)
        q += w


def strip():
    """Black band with the word mark left bare, seven bars that thin out, and the six key names."""

    def draw(d, k):
        d.rounded_rectangle((1.3 * k, 1.8 * k, 60 * k, 23.7 * k), 1.8 * k, fill=255)
        d.rectangle((50 * k, 1.8 * k, 89.2 * k, 23.7 * k), fill=255)
        chicken(d, 3.7 * k, 11.0 * k, 11.0 * k, 0)
        wordmark(d._image, 17.6 * k, 20.2 * k, 69.4 * k, 0)
        d.ellipse((54.6 * k, 2.6 * k, 57.4 * k, 5.4 * k), fill=205)
        d.ellipse((55.0 * k, 3.0 * k, 57.0 * k, 5.0 * k), fill=255)
        for a, b in ((90.2, 94.4), (96.1, 99.6), (101.9, 104.6), (107.6, 110.2), (113.4, 115.6), (119.2, 121.0), (124.9, 125.8)):
            d.rectangle((a * k, 1.8 * k, b * k, 23.7 * k), fill=255)
        for i, s in enumerate(("RECORD", "PLAY", "REWIND", "F.FWD", "STOP", "EJECT")):
            x, y = 16.6 + i * 18.95, 32.4
            spaced(d, x, 29.6, s, 2.0, 0.18, 255, k)
            if i == 0:
                d.ellipse(((x - 1.05) * k, (y - 1.05) * k, (x + 1.05) * k, (y + 1.05) * k), fill=255)
            elif i == 4:
                d.rectangle(((x - 1) * k, (y - 1) * k, (x + 1) * k, (y + 1) * k), fill=255)
            elif i == 5:
                d.polygon([((x + a) * k, (y + b) * k) for a, b in ((-1.9, 1.1), (1.9, 1.1), (0, -1.2))], fill=255)
            else:
                for q in ((0,) if i == 1 else (-2.0, 2.0)):
                    s1 = -1 if i == 2 else 1
                    d.polygon([((x + q + s1 * a) * k, (y + b) * k) for a, b in ((-1.9, -1.1), (-1.9, 1.1), (1.9, 0))], fill=255)

    return _mask(*FACE, 14, draw)


def window():
    """What shows through the smoked door: ribs at both ends, spindles, label field, AUTO STOP."""
    w, h = WINDOW
    im, d, k = plate(w, h, (44, 40, 41), 9)
    for i in range(round(h)):  # a little lighter toward the front, as in the photo
        c = 38 + round(16 * i / h)
        d.rectangle((0, i * k, w * k, (i + 1.1) * k), fill=(c, c - 1, c))
    for x0, x1 in ((0, 7.6), (w - 7.6, w)):
        d.rectangle((x0 * k, 0, x1 * k, h * k), fill=(20, 20, 26))
        for i in range(43):
            y = 6.0 + i * 0.95
            d.rectangle((x0 * k, y * k, x1 * k, (y + 0.42) * k), fill=(50, 50, 60))
    for x in (9.6, w - 13.4):
        d.rounded_rectangle((x * k, 16 * k, (x + 3.8) * k, 42 * k), 1.2 * k, fill=(17, 16, 17))
    d.rounded_rectangle((50.4 * k, 1.8 * k, 57.6 * k, 7.6 * k), 1.6 * k, fill=(24, 22, 23))
    d.rectangle((43.8 * k, 18.2 * k, 66.4 * k, 34.8 * k), fill=(62, 59, 67), outline=(28, 26, 28), width=round(0.25 * k))
    for x in (34.9, 75.1):
        d.ellipse(((x - 5.8) * k, 21.2 * k, (x + 5.8) * k, 32.8 * k), fill=(12, 11, 12))
        d.ellipse(((x - 2.4) * k, 23.4 * k, (x + 2.4) * k, 28.2 * k), fill=(34, 32, 33))
        d.ellipse(((x - 0.9) * k, 23.9 * k, (x + 0.7) * k, 25.5 * k), fill=(110, 108, 108))
    d.line([(q[0] * k, q[1] * k) for q in ((23, 50.4), (24, 44.2), (86, 44.2), (87, 50.4))], fill=(22, 20, 21), width=round(0.4 * k))
    ink = (226, 224, 220)
    tip = [(48.0, 40.2), (56.6, 40.2), (56.6, 39.0), (63.2, 42.6), (48.0, 42.6)]
    d.line([(a * k, b * k) for a, b in [*tip, tip[0]]], fill=ink, width=round(0.36 * k), joint="curve")
    word(d, 41.6 * k, 46.7 * k, 11.8 * k, "AUTO", ink, 2.5 * k, 0.01)
    word(d, 56.6 * k, 46.7 * k, 11.8 * k, "STOP", ink, 2.5 * k, 0.01)
    return done(im)


def digits():
    im, d, k = plate(14.8, 6.2, (13, 13, 14), 20)
    f = face(GOTHIC, 5.4 * k)
    for x in (2.6, 7.7, 12.6):
        d.text((x * k, 5.2 * k), "0", font=f, fill=(226, 224, 218), anchor="ms")
        d.arc(((x - 1.1) * k, -1.6 * k, (x + 1.1) * k, 0.8 * k), 0, 180, fill=(196, 194, 188), width=round(0.4 * k))
    return done(im)


def raised(s, w, h):
    """Lettering moulded in the case: a lit upper edge and a shaded lower one."""
    k = 24
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (150, 142, 118, 0))
    f = face(GOTHIC, h * 1.18 * k)
    d = art.ImageDraw.Draw(im)
    n = d.textlength(s, font=f)
    layer = art.Image.new("RGBA", (round(n) + 24, im.height), (150, 142, 118, 0))
    e = art.ImageDraw.Draw(layer)
    for dx, dy, c in ((3, 4, (140, 131, 106, 210)), (-2, -3, (255, 253, 240, 235)), (0, 0, (236, 230, 210, 255))):
        e.text((12 + dx, im.height * 0.9 + dy), s, font=f, fill=c, anchor="ls", stroke_width=1, stroke_fill=c)
    return layer.resize(im.size, art.Image.LANCZOS)


def rating():
    """Plate under the recorder; the number is left blank."""
    im, d, k = plate(54, 34, (196, 197, 203), 8)
    chicken(d, 2.0 * k, 1.8 * k, 5.8 * k, INK)
    wordmark(im, 10 * k, 6.5 * k, 42 * k, INK)
    for y in (9, 17.6, 25.2):
        d.line((0, y * k, 54 * k, y * k), fill=INK, width=round(0.25 * k))
    word(d, 2 * k, 13.4 * k, 50 * k, "C2N  CASSETTE", INK, 4.4 * k, 0.005)
    word(d, 2 * k, 21.6 * k, 30 * k, "SERIAL NO.", INK, 4.2 * k, 0.005)
    word(d, 14 * k, 29.8 * k, 27 * k, "MADE IN TAIWAN", INK, 2.8 * k, 0.005)
    return done(im)


def notices():
    """The two stickers and the small black plate beside the rating plate."""
    fcc, d, k = plate(54, 20, (206, 206, 210), 6)
    d.rectangle((1.6 * k, 1.6 * k, 52.4 * k, 18.4 * k), outline=INK, width=round(0.35 * k))
    word(d, 3.4 * k, 5.4 * k, 47 * k, "FCC ID: BR99VMC2N-A", INK, 3.6 * k, 0.005)
    chicken(d, 7 * k, 8.8 * k, 4.4 * k, INK)
    wordmark(fcc, 14.5 * k, 12.4 * k, 33 * k, INK)
    word(d, 13.5 * k, 15.4 * k, 27 * k, "MADE IN TAIWAN", INK, 2.5 * k, 0.005)
    note, d, k = plate(55, 21.6, (190, 190, 200), 6)
    for i, s in enumerate(("CERTIFIED TO COMPLY WITH CLASS", "B LIMITS PART 15 OF FCC RULES.", "SEE INSTRUCTIONS IF INTERFERENCE", "TO RADIO RECEPTION IS SUSPECTED.")):
        word(d, 2.6 * k, (4.2 + i * 4.4) * k, 49.5 * k, s, INK, 2.5 * k, 0.005)
    tag, d, k = plate(16.2, 6.2, INK, 9)
    word(d, 1.4 * k, 2.0 * k, 13.4 * k, "MADE IN TAIWAN", (214, 212, 206), 1.3 * k, 0.005)
    word(d, 1.0 * k, 4.3 * k, 14.2 * k, "REPUBLIC OF CHINA", (214, 212, 206), 1.3 * k, 0.005)
    return {"c2nfcc": done(fcc), "c2nclass": done(note), "c2norigin": done(tag)}


def pictures():
    return {"c2nwindow": window(), "c2nstrip": strip(), "c2nrating": rating(), **notices(), "c2ndigits": digits(),
            "c2nCOUNTER": raised("COUNTER", 20.4, 3.4), "c2nSAVE": raised("SAVE", 10.8, 3.4)}  # fmt: skip
