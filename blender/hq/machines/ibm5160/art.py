"""Printed matter of the IBM 5160 desk set, drawn with Pillow: badges, labels, legends, connector faces.

The eight-bar IBM letters are traced: LOGO holds the measured edges of every bar (thousandths of the
width) off a straight photo of the front badge. Small label text uses Nimbus Sans (a Helvetica cut) and
Nimbus Roman / P052 italics; those are stand-ins for IBM's faces, the wording and line breaks are the real
ones. No serial numbers: their places are left blank.
"""

import random

import art

INK, SILVER, CREAM = (14, 14, 16), (156, 156, 155), (186, 180, 158)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#17181a", "void": "#060607", "socket": "#232427", "cable": "#1b1b1d", "red": "#b3241c", "led": "#7d1a1c", "hdled": "#84181a",
          "ledrim": "#b98f8f", "green": "#2f5a41", "cast": "#85847f", "ivory": "#c9b98d", "gold": "#b39a5a", "white": "#d9d8d2", "cork": "#c39c68",
          "hood": "#55585c", "rubber": "#c9bd8e", "knob": "#222326", "rivet": "#8fb0ae", "lever": "#a9a390", "msoft": "#c6c2b4", "mbutton": "#8b8881", "mline": "#4c4a46", "mcord": "#aba89e", "padrim": "#d2d2cc", "deck": "#2a2c31"}  # fmt: skip

# bar by bar: (x at top left, x at top right, x at bottom right, x at bottom left)
_I = [[(0, 173, 173, 0)]] * 2 + [[(43, 131, 131, 43)]] * 4 + [[(0, 173, 173, 0)]] * 2
_B = [
    [(213, 415, 476, 213)], [(213, 500, 516, 213)], [(255, 348, 348, 255), (425, 520, 520, 425)], [(255, 503, 474, 255)],
    [(255, 472, 502, 255)], [(255, 348, 348, 255), (425, 520, 522, 425)], [(213, 518, 508, 213)], [(213, 482, 420, 213)],
]  # fmt: skip
_M = [
    [(551, 694, 703, 551), (857, 1000, 1000, 848)], [(551, 716, 725, 551), (836, 1000, 1000, 827)],
    [(594, 737, 746, 594), (815, 957, 957, 806)], [(594, 758, 767, 594), (793, 957, 957, 784)],
    [(594, 680, 680, 594), (696, 855, 843, 708), (866, 957, 957, 866)],
    [(594, 680, 680, 594), (717, 833, 821, 729), (866, 957, 957, 866)],
    [(551, 680, 680, 551), (738, 811, 800, 750), (866, 1000, 1000, 866)],
    [(551, 680, 680, 551), (759, 790, 777, 773), (866, 1000, 1000, 866)],
]  # fmt: skip
LOGO = [i + b + m for i, b, m in zip(_I, _B, _M, strict=True)]


def logo(d, x, y, w, ink):
    """IBM, w wide, its top left corner at x, y (pixels)."""
    p, h = w * 0.0527, w * 0.0305
    for r, bars in enumerate(LOGO):
        for a, b, c, e in bars:
            t = y + r * p
            q = [(x + v * w / 1000, t + u) for v, u in ((a, 0), (b, 0), (c, h), (e, h))]
            if r in (0, 7) and a == 213:  # the shoulders of the B are curved
                q = [(x + v * w / 1000, t + u * h) for v, u in (
                    ((213, 0), (400, 0), (430, 0.14), (455, 0.45), (476, 1), (213, 1)) if r == 0
                    else ((213, 0), (482, 0), (462, 0.5), (440, 0.84), (410, 1), (213, 1)))]  # fmt: skip
            d.polygon(q, fill=ink)


def sheet(w, h, bg, k, brushed=0):
    """A label blank at 2x; `brushed` is the strength of the metal's horizontal lines."""
    im = art.Image.new("RGB", (round(w * k) * 2, round(h * k) * 2), bg)
    d = art.ImageDraw.Draw(im)
    if brushed:
        rnd = random.Random(5160)
        for y in range(im.height):
            v = rnd.gauss(0, brushed)
            d.line((0, y, im.width, y), fill=tuple(int(max(0, min(255, c + v))) for c in bg))
    return im, d, k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def write(d, k, x, y, size, s, spec="Nimbus Sans", ink=INK, anchor="ls", track=0.0):
    """Text with cap height size*0.72; x, y in mm at the base line. `track` spreads the letters."""
    f = art.font(spec, size * k)
    if not track:
        d.text((x * k, y * k), s, font=f, fill=ink, anchor=anchor)
        return
    for c in s:
        d.text((x * k, y * k), c, font=f, fill=ink, anchor="ls")
        x += d.textlength(c, font=f) / k + track


def edge(d, im, k, light=(196, 196, 195), low=(104, 104, 104)):
    t = round(0.16 * k)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=light, width=t)
    d.line((0, im.height - t, im.width, im.height - t), fill=low, width=t)


def badge(rows, w, h, k, spec, size, colours=False, top=0.0):
    im, d, k = sheet(w, h, SILVER, k, 5)
    edge(d, im, k)
    logo(d, w * 0.063 * k, (top or w * 0.085) * k, w * 0.89 * k, INK)
    for y, s in rows:
        write(d, k, w * 0.068, y, size, s, spec if s != "XT" else spec.replace(":italic", ""), track=0.06)
    if colours:
        t = h - 5.6
        for i, c in enumerate(((186, 22, 30), (24, 116, 34), (20, 66, 138))):
            d.rectangle((w * i / 3 * k, t * k, w * (i + 1) / 3 * k, h * k), fill=c)
            d.line((w * i / 3 * k, t * k, w * i / 3 * k, h * k), fill=INK, width=round(0.2 * k))
        d.line((0, t * k, w * k, t * k), fill=INK, width=round(0.2 * k))
    return done(im)


def number_plate(s, w, h, k):
    im, d, k = sheet(w, h, (200, 200, 202), k, 4)
    edge(d, im, k)
    logo(d, w * 0.05 * k, h * 0.085 * k, w * 0.9 * k, INK)
    write(d, k, w * 0.07, h * 0.95, h * 0.135, s)
    return done(im)


def ul(d, k, x, y, r):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=INK, width=round(0.28 * k))
    write(d, k, x - r * 0.62, y + r * 0.18, r * 1.05, "U")
    write(d, k, x + r * 0.02, y + r * 0.62, r * 1.05, "L")
    write(d, k, x - r * 1.62, y + r * 1.0, r * 0.62, "®")


def csa(d, k, x, y, r):
    """The CSA mark: a heavy C round S and A."""
    d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 42, 318, fill=INK, width=round(r * 0.3 * k))
    write(d, k, x - r * 0.6, y + r * 0.36, r * 1.05, "S", "Nimbus Sans:bold")
    write(d, k, x - r * 0.02, y + r * 0.36, r * 1.05, "A", "Nimbus Sans:bold")


def type_label():
    """Rear label of the 5160, 64 x 64 mm."""
    im, d, k = sheet(64, 64, CREAM, 14)
    s = 3.3
    for i, t in enumerate(("Manufactured by", "IBM Corporation", "Armonk,", "New York")):
        write(d, k, 2, 3.9 + 3.35 * i, s, t, track=0.05)
    for i, t in enumerate(("Made in USA", "Model No. 5160")):
        write(d, k, 2, 18.8 + 3.2 * i, s, t, track=0.05)
    for i, t in enumerate(("Listed", "EDP Equip.", "167G")):
        write(d, k, 35.6, 3.9 + 3.35 * i, s, t, track=0.05)
    ul(d, k, 40, 16.6, 4.7)
    csa(d, k, 56.6, 16.2, 4.2)
    write(d, k, 61.6, 22, 1.7, "H")

    def rule(y):
        d.line((0.8 * k, y * k, 63.2 * k, y * k), fill=INK, width=round(0.3 * k))

    rule(23.2)
    for i, t in enumerate(
        (
            "Certified to comply with Class B Part 15",
            "limits of FCC rules. See instructions if",
            "interference to radio operation is suspected.",
        )
    ):
        write(d, k, 2, 27.2 + 2.85 * i, 2.62, t)
    d.rectangle((2.2 * k, 35.8 * k, 62.6 * k, 40.2 * k), outline=INK, width=round(0.3 * k))
    write(d, k, 7.6, 39.2, 3.2, "FCC ID: AN09SA5160")
    rule(42.6)
    write(d, k, 32, 45.9, 2.95, "COPYRIGHTED CODE CONTAINED HEREIN", anchor="ms")
    write(d, k, 32, 49.0, 2.75, "© COPYRIGHT 1980, 1982 IBM CORP", anchor="ms")
    rule(49.8)
    d.line((32.6 * k, 49.8 * k, 32.6 * k, 62.6 * k), fill=INK, width=round(0.3 * k))
    write(d, k, 3, 52.9, 2.7, "Auxiliary", track=0.12)
    write(d, k, 3, 56.0, 2.7, "Power to", track=0.12)
    write(d, k, 3, 61.8, 2.7, "5151", track=0.12)
    for i, (t, v) in enumerate((("Hz", "50/60"), ("VAC", "100-125"), ("W", "400"), ("A", "4.2"))):
        write(d, k, 36.2, 52.9 + 2.97 * i, 2.7, t)
        write(d, k, 61, 52.9 + 2.97 * i, 2.7, v, anchor="rs")
    return done(im)


def type_label_5153():
    """Rear label of the display, 74 x 48.5 mm, brushed metal."""
    im, d, k = sheet(74, 48.5, (150, 154, 162), 15, 5)
    write(d, k, 2.4, 6.0, 2.75, "Manufactured for", track=0.08)
    logo(d, 2.6 * k, 7.2 * k, 8.4 * k, INK)
    write(d, k, 2.4, 13.6, 2.75, "Armonk, New York", track=0.08)
    write(d, k, 2.4, 18.6, 3.0, "S/N")
    for i, t in enumerate(("Model 5153", "LISTED", "EDP Equip  17J3", "60 HZ", "120V~@0.95A")):
        write(d, k, 33.6, 5.6 + 2.55 * i, 2.7, t, track=0.08)
    ul(d, k, 67.6, 7.6, 4.6)
    write(d, k, 60.6, 17.2, 2.3, "LR51008")
    csa(d, k, 67.4, 24, 3.7)
    write(d, k, 60.6, 28.0, 2.6, "®")
    d.rectangle((5.6 * k, 20.8 * k, 41.6 * k, 28.6 * k), outline=INK, width=round(0.28 * k))
    write(d, k, 8, 24.2, 2.7, "FCC ID. BJM9UBM5153", track=0.06)
    write(d, k, 8, 27.5, 2.7, "MADE IN TAIWAN, R.O.C.", track=0.06)
    write(d, k, 69.6, 33.4, 2.1, "F")
    d.line((1 * k, 34.6 * k, 73 * k, 34.6 * k), fill=INK, width=round(0.28 * k))
    for i, t in enumerate(
        (
            "Certified to comply with the limits for a Class B computing",
            "device pursuant to Subpart J of Part 15 of FCC Rules See",
            "instructions if interference to radio reception is suspected",
        )
    ):
        write(d, k, 2.6, 38.6 + 2.6 * i, 2.45, t)
    return done(im)


def barcode():
    """The serial strip beside the slots, 19 x 84 mm: bars only, no number."""
    im, d, k = sheet(19, 84, (38, 40, 45), 7)
    d.rectangle((5.4 * k, 1.6 * k, 17.6 * k, 81.6 * k), fill=(188, 181, 158))
    d.rectangle((1.4 * k, 1.6 * k, 5.4 * k, 39 * k), fill=(188, 181, 158))
    rnd, y = random.Random(83), 9.6
    while y < 73:
        h = rnd.choice((0.35, 0.35, 0.8))
        d.rectangle((5.4 * k, y * k, 17.6 * k, (y + h) * k), fill=INK)
        y += h + rnd.choice((0.4, 0.4, 0.85))
    write(d, k, 1.8, 6, 2.4, "S/N")
    return done(im)


def sockets(rows, w, h, k=22):
    """Mating face of a female D connector, long side level: rows of holes at 2.77 mm."""
    im, d, k = sheet(w, h, (46, 48, 53), k)
    for j, n in enumerate(rows):
        for i in range(n):
            x, y = w / 2 + (i - (n - 1) / 2) * 2.77, h / 2 + (j - 0.5) * 2.84
            for r, c in ((0.9, (66, 69, 76)), (0.76, (3, 3, 4))):
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)
    return done(im)


def moulded_logo(w, h):
    """IBM raised in a sunk field of the black drive fronts."""
    im, d, k = sheet(w, h, (25, 27, 31), 18)
    logo(d, 1.1 * k + 0.12 * k, 0.85 * k + 0.14 * k, (w - 2.2) * k, (8, 8, 10))
    logo(d, 1.1 * k - 0.1 * k, 0.85 * k - 0.1 * k, (w - 2.2) * k, (78, 82, 92))
    logo(d, 1.1 * k, 0.85 * k, (w - 2.2) * k, (43, 46, 53))
    return done(im)


def knob_face(kind):
    """12.6 mm face of a display knob: power, contrast or brightness."""
    im, d, k = sheet(14, 14, (30, 31, 34), 20)
    c, w = 7 * k, (226, 228, 228)

    def ring(r, t):
        d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), outline=w, width=round(t * k))

    if kind == "power":
        x, y = 4.3, 5.3
        d.ellipse(((x - 1.25) * k, (y - 1.25) * k, (x + 1.25) * k, (y + 1.25) * k), outline=w, width=round(0.5 * k))
        d.arc((2.4 * k, 2.6 * k, 11.6 * k, 11.8 * k), 268, 372, fill=w, width=round(0.55 * k))
        d.polygon([(6.2 * k, 2.95 * k), (7.6 * k, 1.9 * k), (7.6 * k, 3.95 * k)], fill=w)
        d.polygon([(12.3 * k, 7.6 * k), (10.2 * k, 7.4 * k), (11.0 * k, 9.4 * k)], fill=w)
        d.line((9.2 * k, 11.6 * k, 10.9 * k, 10.0 * k), fill=w, width=round(0.7 * k))
    elif kind == "contrast":
        ring(4.1, 0.5)
        d.pieslice((c - 3.9 * k, c - 3.9 * k, c + 3.9 * k, c + 3.9 * k), -75, 105, fill=w)
    else:
        import math

        ring(2.7, 0.5)
        for i in range(8):
            a = math.radians(45 * i + 10)
            d.line(
                [(c + math.cos(a) * r * k, c + math.sin(a) * r * k) for r in (3.5, 4.7)], fill=w, width=round(0.5 * k)
            )
    return done(im)


def switch_plate():
    """On and Off marks beside the power paddle, 16 x 52 mm."""
    im, d, k = sheet(16, 52, (30, 31, 35), 14)
    w = (222, 222, 218)
    write(d, k, 8, 9.6, 4.6, "On", ink=w, anchor="ms", spec="Lato:medium")
    d.line((8 * k, 13.4 * k, 8 * k, 20 * k), fill=w, width=round(0.75 * k))
    d.ellipse((5.1 * k, 33.4 * k, 10.9 * k, 39.2 * k), outline=w, width=round(0.7 * k))
    write(d, k, 7.6, 48.4, 4.6, "Off", ink=w, anchor="ms", spec="Lato:medium")
    return done(im)


def stamp(kind):
    """White inspection stamps on the black rear panel (see-through)."""
    k, w = 24, (196, 204, 216, 235)
    if kind == "hipot":
        im = art.Image.new("RGBA", (13 * k, 13 * k), (*w[:3], 0))
        d = art.ImageDraw.Draw(im)
        d.ellipse((0.4 * k, 0.4 * k, 12.6 * k, 12.6 * k), outline=w, width=round(0.45 * k))
        write(d, k, 6.5, 5.9, 3.6, "HI", ink=w, anchor="ms")
        write(d, k, 6.5, 10.0, 3.6, "POT", ink=w, anchor="ms")
        return im
    im = art.Image.new("RGBA", (17 * k, 11 * k), (*w[:3], 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0.4 * k, 0.4 * k, 16.6 * k, 10.6 * k), 5 * k, outline=w, width=round(0.45 * k))
    for s in (-1, 1):
        q = ((3, 4.4), (4.9, 4.4), (4.9, 2.9), (7.4, 5.5), (4.9, 8.1), (4.9, 6.6), (3, 6.6))
        d.polygon([((8.5 + s * x) * k, y * k) for x, y in q], fill=w)
    write(d, k, 8.5, 5.0, 3.5, "OK", ink=w, anchor="ms")
    write(d, k, 8.5, 9.4, 3.5, "27", ink=w, anchor="ms")
    return im


def perforation():
    """Three staggered rows of 48 round holes under the cover, 226 x 16 mm (see-through)."""
    k = 8
    im = art.Image.new("RGBA", (226 * k, 16 * k), (8, 8, 9, 0))
    d = art.ImageDraw.Draw(im)
    for j in range(3):
        for i in range(48 - j % 2):
            x, y, r = 2.4 + 4.7 * i + 2.35 * (j % 2), 3.6 + 4.2 * j, 1.65
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(8, 8, 9, 255))
    return im


def word(s, size, ink, spec="Nimbus Sans", k=24):
    return art.text(s, spec, size * k, ink)


# --- keyboard: legends as (kind, x, y, size, value) of art.keytop, y at the base line ---------

BIG, MID, SMALL = 4.1, 3.15, 2.3


def shift_arrow(d, x, y, s, ink):
    """Hollow upward arrow."""
    q = ((0.5, 0), (1, 0.38), (0.69, 0.38), (0.69, 0.78), (0.31, 0.78), (0.31, 0.38), (0, 0.38))
    p = [(x + a * s, y + b * s) for a, b in q]
    d.line([*p, p[0], p[1]], fill=ink, width=round(s * 0.085), joint="curve")


def tab_arrows(d, x, y, s, ink):
    w = round(s * 0.075)
    for yy, f in ((y, -1), (y + s * 1.13, 1)):
        x0, x1 = (x, x + s) if f > 0 else (x + s, x)
        d.line((x0, yy, x1, yy), fill=ink, width=w)
        d.polygon([(x1 - f * w, yy), (x1 - f * s * 0.3, yy - s * 0.17), (x1 - f * s * 0.3, yy + s * 0.17)], fill=ink)
        d.line((x1, yy - s * 0.24, x1, yy + s * 0.24), fill=ink, width=w)


def back_arrow(d, x, y, s, ink):
    w = round(s * 0.08)
    d.line((x, y, x + s, y), fill=ink, width=w)
    d.polygon([(x, y), (x + s * 0.38, y - s * 0.24), (x + s * 0.38, y + s * 0.24)], fill=ink)


def enter_arrow(d, x, y, s, ink):
    back_arrow(d, x, y, s, ink)
    d.line((x + s, y + 1, x + s, y - s * 0.34), fill=ink, width=round(s * 0.08))


def broken_bar(d, x, y, s, ink):
    for a, b in ((0, 0.42), (0.58, 1)):
        d.line((x, y + a * s, x, y + b * s), fill=ink, width=round(s * 0.12))


def back_stroke(d, x, y, s, ink):
    d.line((x, y, x + s * 0.36, y + s), fill=ink, width=round(s * 0.12))


def legend(s):
    """Items for one keycap, from a short code. Heights and base lines are measured in K/02, K/03 and K/04."""
    if s in ("TAB", "SHIFT", "BKSP", "ENTER"):
        fn, x, y, z = {"TAB": (tab_arrows, 1.1, 3.3, 6.2), "SHIFT": (shift_arrow, 1.3, 4.6, 5.3),
                       "BKSP": (back_arrow, 1.4, 6.6, 6.0), "ENTER": (enter_arrow, 1.2, 7.1, 6.4)}[s]  # fmt: skip
        return [("fn", x, y, z, fn)]
    if s.startswith("num:"):  # keypad: figure above, its second function below
        n, t = s[4:].split("|")
        it = [("t", 1.0, 5.9, BIG, n)] if n.isdigit() else [("t", 1.4, 7.4 if n == "+" else 4.6, MID, n)]
        if t in ("l", "r", "u", "d"):
            it.append(("a", 1.4, 9.2, 2.5, t))
        elif t:
            it.append(("t", 1.2, 12.3, SMALL, t))
        return it
    if len(s) == 1:
        return [("t", 1.3, 5.9, BIG, s)]
    if "\n" in s:
        a, b = s.split("\n")
        if a == "|":  # a broken bar over a thin stroke
            return [("fn", 1.5, 1.2, 4.4, broken_bar), ("fn", 1.3, 8.3, 4.4, back_stroke)]
        if len(a) == 1:
            return [("t", 1.2, 4.8, MID, a), ("t", 1.2, 12.0, MID, b)]
        if a == "PrtSc":
            return [("t", 1.0, 3.7, SMALL, a), ("t", 1.4, 11.3, MID, b)]
        return [("t", 0.9, 5.6, SMALL, a), ("t", 0.9, 9.6, SMALL, b)]
    return [("t", 1.1, 7.9, SMALL + 0.25, s)]


def mouse_label(k=14):
    """Grey plate "PC MOUSE", 23 x 12 mm."""
    im = art.Image.new("RGB", (23 * k, 12 * k), (138, 137, 132))
    d = art.ImageDraw.Draw(im)
    for s, y in (("PC", 5.4), ("MOUSE", 8.9)):
        d.text((11.6 * k, y * k), s, font=art.font("Nimbus Sans:bold", 3.6 * k), fill=(206, 205, 198), anchor="ms")
    return im


def tpi_label(k=16):
    """Silver label inside the load lever, 30 x 7.6 mm: "48 TPI DSR"."""
    im = art.Image.new("RGB", (30 * k, round(7.6 * k)), (176, 174, 166))
    art.ImageDraw.Draw(im).text(
        (15 * k, 5.2 * k), "48 TPI DSR", font=art.font("Nimbus Sans:bold", 4.2 * k), fill=(34, 34, 36), anchor="ms"
    )
    return im


def mouse_pad(w=231, h=193, k=4):
    """Aluminium pad with the printed grid that the mouse counts."""
    im = art.Image.new("RGB", (w * k, h * k), (166, 172, 176))
    d = art.ImageDraw.Draw(im)
    for x in range(0, w * k, k):
        d.line((x, 0, x, h * k), fill=(140, 147, 153))
    for y in range(0, h * k, k):
        d.line((0, y, w * k, y), fill=(132, 140, 147))
    return im


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2048, bg=(30, 31, 34, 255), pad=6)
    dt = art.Atlas(2048, 512, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("type5160", type_label())
    put("type5153", type_label_5153())
    put(
        "bxt",
        badge(
            ((19.4, "Personal"), (22.3, "Computer"), (25.7, "XT")),
            26,
            27,
            20,
            "Nimbus Roman:bold:italic",
            3.2,
            top=1.45,
        ),
    )
    put("bkbd", badge(((19.6, "Personal"), (23.3, "Computer")), 26, 26, 20, "Nimbus Roman:bold:italic", 4.7))
    put(
        "b5153",
        badge(
            ((12.6, "Personal"), (15.2, "Computer"), (17.8, "Color Display")), 20.5, 27, 22, "Nimbus Roman:bold:italic", 2.75, True
        ),
    )
    put("n5160", number_plate("5160", 25, 26, 18))
    put("n5153", number_plate("5153", 28, 28, 18))
    put("barcode", barcode())
    put("sw", switch_plate())
    put("pcmouse", mouse_label())
    put("pad", mouse_pad())
    put("db25", sockets((13, 12), 38.0, 7.8))
    put("dc37", sockets((19, 18), 54.8, 7.8))
    put("de9", sockets((5, 4), 16.2, 7.8))
    put("fdlogo", moulded_logo(19.5, 8.5))
    put("tpi", tpi_label())
    for s in ("power", "contrast", "bright"):
        put("k" + s, knob_face(s))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ibm_plates.png")
    put("perf", perforation(), dt)
    put("hipot", stamp("hipot"), dt)
    put("ok27", stamp("ok"), dt)
    for n, s in (("vsize", "V.SIZE"), ("vhold", "V.HOLD")):
        put(n, word(s, 3.4, (120, 118, 108)), dt)
    put("break", word("Break", 2.9, (40, 40, 42), "Nimbus Sans:bold"), dt)
    dt.im.save(f"{a}/ibm_decals.png")

    import keyboard as kb

    from machines.ibm5160 import kbd as ibm5160_kbd

    out["keys"] = kb.legends(
        ibm5160_kbd.layout(), f"{a}/ibm_keys.png", (24, 25, 27), "Nimbus Sans:bold", ibm5160_kbd.TOP, 10.5, (2048, 1024)
    )
    return out
