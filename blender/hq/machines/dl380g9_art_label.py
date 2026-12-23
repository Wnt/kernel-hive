"""Lettering and labels of the DL380 Gen9 drawn from close photos: the front badge (its Futura is drawn here stroke by
stroke, there is no free cut of it), the regulatory label of the side wall, and the approval marks both labels carry."""

import math

import art
from machines.dl380g9_art import canvas, done, hp_mark, write

SERIF, SERIFB, CJK = "Liberation Serif:bold", "Liberation Serif:bold", "WenQuanYi Zen Hei,Hiragino Sans GB"


# --- the badge ------------------------------------------------------------------------------------------------


def ring(cx, cy, rx, ry, a0, a1):
    n = max(4, round(abs(a1 - a0) / 7))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]  # fmt: skip


# Middle lines of the strokes, cap height 1, base line 0; (width, strokes). Shapes follow case/etu-oikea-hp-kilpi.
T = 0.145  # weight of the stroke
A, Z, C, R = T / 2, 1 - T / 2, 0.325, 0.2525  # base, cap line, middle and radius of the round small letters
GLYPHS = {
    "P": (0.58, [[(A, 0), (A, 1)], [(A, Z), (0.28, Z), *ring(0.28, 0.70, 0.225, Z - 0.70, 90, -90), (A, 0.4725)]]),
    "D": (0.78, [[(A, 0), (A, 1)], [(A, Z), (0.26, Z), *ring(0.26, 0.5, 0.445, Z - 0.5, 90, -90), (A, A)]]),
    "L": (0.48, [[(A, 1), (A, A), (0.48, A)]]),
    "G": (1.02, [[*ring(0.51, 0.5, 0.44, 0.44, 42, 360), (0.55, 0.5)]]),
    "r": (0.36, [[(A, 0), (A, 0.65)], [(A, 0.36), *ring(0.29, 0.36, 0.2175, 0.215, 180, 70)]]),
    "o": (0.65, [ring(0.325, C, R, R, 0, 360)]),
    "i": (0.145, [[(A, 0), (A, 0.65)], [(A, 0.80), (A, 0.95)]]),
    "a": (0.66, [ring(0.325, C, R, R, 0, 360), [(0.5875, 0), (0.5875, 0.65)]]),
    "n": (0.57, [[(A, 0), (A, 0.65)], [(A, 0.32), *ring(0.285, 0.365, 0.2125, 0.2125, 180, 0), (0.4975, 0)]]),
    "t": (0.36, [[(0.18, 0), (0.18, 0.92)], [(0, 0.5775), (0.36, 0.5775)]]),
    "e": (0.65, [[(0.0725, C), (0.5775, C), *ring(0.325, C, R, R, 0, 318)]]),
    "3": (0.56, [[*ring(0.26, 0.74, 0.19, 0.1875, 160, -90)], [*ring(0.26, 0.3125, 0.2275, 0.24, 90, -160)]]),
    "8": (0.60, [ring(0.30, 0.74, 0.19, 0.1875, 0, 360), ring(0.30, 0.3125, 0.2275, 0.24, 0, 360)]),
    "0": (0.62, [ring(0.31, 0.5, 0.2375, 0.4275, 0, 360)]),
    "9": (0.62, [ring(0.31, 0.68, 0.2375, 0.2475, 0, 360), [(0.525, 0.57), (0.23, 0)]]),
}  # fmt: skip


def futura(im, s, cx, cy, cap, width, col):
    """`s` with capitals `cap` px high, middle of the capitals at (cx, cy), spaced out to `width` px."""
    d, w = art.ImageDraw.Draw(im), T * cap
    wider = 1.1  # the letters run a little wider than the table
    gap = (width - cap * wider * sum(GLYPHS[c][0] for c in s)) / (len(s) - 1)
    x = cx - width / 2
    for c in s:
        wide, strokes = GLYPHS[c]
        for st in strokes:
            p = [(x + u * wider * cap, cy + (0.5 - v) * cap) for u, v in st]
            d.line(p, fill=(*col, 255), width=round(w), joint="curve")
        x += wide * wider * cap + gap


def badge():
    """15.3 x 25.6 mm: HP mark over the three lines, on the satin plate."""
    im, d, q = canvas(15.3, 25.6, (150, 149, 149), 22, 4)
    edge = (15.15 * q, 25.45 * q)
    d.rounded_rectangle((0.15 * q, 0.15 * q, *edge), 1.3 * q, fill=(161, 160, 160), outline=(112, 111, 112), width=round(0.22 * q))  # fmt: skip
    im.alpha_composite(hp_mark(round(9.3 * q), (40, 41, 46)), (round(3.0 * q), round(2.7 * q)))
    for i, (s, w) in enumerate((("ProLiant", 10.0), ("DL380", 8.0), ("Gen9", 7.0))):
        futura(im, s, 7.65 * q, (16.5 + 3.3 * i) * q, 2.05 * q, w * q, (46, 47, 52))
    return done(im, 4)


# --- approval marks, each in a square of side s round (x, y) ----------------------------------------------------


def mark(im, name, x, y, s, col):
    d, c, h, w = art.ImageDraw.Draw(im), (*col, 255), s / 2, max(2, round(s * 0.09))

    def box(k=1.0, r=0.0, f=None):
        d.rounded_rectangle((x - h * k, y - h * k, x + h * k, y + h * k), r * s, outline=c, width=w, fill=f)

    def round_(k=1.0, v=1.0):
        d.ellipse((x - h * k, y - h * v, x + h * k, y + h * v), outline=c, width=w)

    def say(t, k, dx=0.0, dy=0.0, f="Lato:bold"):
        write(im, t, x + dx * s, y + dy * s, s * k, col, f)

    if name == "CE":
        for dx, bar in ((-0.42, False), (0.52, True)):
            d.arc((x + dx * s - h, y - h, x + dx * s + h, y + h), 100, 260, fill=c, width=w + 1)
            if bar:
                d.line((x + (dx - 0.46) * s, y, x + (dx - 0.12) * s, y), fill=c, width=w + 1)
    elif name == "UL":
        round_()
        say("U", 0.5, -0.12, -0.08)
        say("L", 0.5, 0.13, 0.06)
        say("c", 0.42, -0.68, 0.18)
        say("us", 0.36, 0.74, 0.18)
    elif name == "FC":
        say("F", 1.1, -0.28)
        d.arc((x - h * 0.5, y - h * 0.8, x + h * 1.1, y + h * 0.8), 45, 315, fill=c, width=w)
        d.arc((x - h * 0.1, y - h * 0.45, x + h * 0.8, y + h * 0.45), 45, 315, fill=c, width=w)
    elif name == "VCI":
        d.rounded_rectangle((x - h * 1.25, y - h * 0.85, x + h * 1.25, y + h * 0.85), 0.15 * s, outline=c, width=w)
        d.rectangle((x - h * 0.95, y - h * 0.52, x + h * 0.95, y + h * 0.52), outline=c, width=max(1, w // 2))
        say("VCI", 0.4)
    elif name == "CCC":
        round_(1.3, 0.95)
        for dx in (-0.22, 0.04, 0.3):
            d.arc((x + dx * s - 0.24 * s, y - 0.25 * s, x + dx * s + 0.24 * s, y + 0.25 * s), 70, 290, fill=c, width=w)
    elif name == "KC":
        d.line((x - 0.42 * s, y - h, x - 0.42 * s, y + h), fill=c, width=w + 2)
        d.line([(x + 0.02 * s, y - h), (x - 0.38 * s, y), (x + 0.02 * s, y + h)], fill=c, width=w + 1)
        d.arc((x - 0.12 * s, y - h, x + 0.8 * s, y + h), 90, 270, fill=c, width=w + 2)
    elif name == "GS":
        d.polygon([(x - 0.62 * s + 0.5 * s * math.cos(math.radians(22.5 + 45 * i)), y + 0.5 * s * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)],
                  outline=c, width=w + 1)  # fmt: skip
        d.ellipse((x - 0.86 * s, y - 0.24 * s, x - 0.38 * s, y + 0.24 * s), outline=c, width=w)
        d.rounded_rectangle(
            (x - 0.1 * s, y - 0.42 * s, x + 0.95 * s, y + 0.46 * s), 0.1 * s, outline=c, width=max(1, w // 2)
        )
        say("GS", 0.72, 0.42, 0.03, "Lato:black")
    elif name == "BSMI":
        round_()
        d.line((x - h, y, x + h, y), fill=c, width=w)
        d.arc((x - 0.26 * s, y - 0.3 * s, x + 0.26 * s, y + 0.3 * s), 60, 300, fill=c, width=w)
    elif name == "TW":
        box(1, 0.06)
        for a in (0, 90, 180, 270):
            t = math.radians(a)
            e, f = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            d.line([(x + s * (0.12 * e[0] + 0.1 * f[0]), y + s * (0.12 * e[1] + 0.1 * f[1])), (x + s * (0.36 * e[0] + 0.1 * f[0]), y + s * (0.36 * e[1] + 0.1 * f[1])),
                    (x + s * (0.24 * e[0] + 0.3 * f[0]), y + s * (0.24 * e[1] + 0.3 * f[1]))], fill=c, width=w)  # fmt: skip
    elif name == "WARN":
        d.polygon([(x - 0.56 * s, y + 0.46 * s), (x + 0.56 * s, y + 0.46 * s), (x, y - 0.5 * s)], outline=c, width=w)
        say("!", 0.55, 0, 0.14)
    elif name == "BIN":
        d.polygon([(x - 0.24 * s, y - 0.3 * s), (x + 0.28 * s, y - 0.3 * s), (x + 0.2 * s, y + 0.36 * s), (x - 0.16 * s, y + 0.36 * s)], outline=c, width=max(1, w // 2 + 1))  # fmt: skip
        for a in (-1, 1):
            d.line((x - 0.44 * s, y - a * 0.46 * s, x + 0.46 * s, y + a * 0.46 * s), fill=c, width=max(1, w // 2 + 1))
        d.rectangle((x - 0.36 * s, y + 0.58 * s, x + 0.4 * s, y + 0.74 * s), fill=c)
    elif name == "HAND":  # a plug drawn from its socket
        d.polygon([(x - 0.9 * s, y - 0.5 * s), (x - 0.2 * s, y - 0.42 * s), (x + 0.85 * s, y + 0.12 * s), (x + 0.7 * s, y + 0.4 * s), (x + 0.05 * s, y + 0.32 * s),
                   (x - 0.5 * s, y + 0.5 * s), (x - 0.3 * s, y + 0.1 * s)], outline=c, width=max(1, w // 2 + 1))  # fmt: skip
        for i in range(3):
            d.line((x + (0.0 + 0.22 * i) * s, y + (-0.16 + 0.12 * i) * s, x + (-0.3 + 0.24 * i) * s, y + (0.06 + 0.1 * i) * s), fill=c, width=w)  # fmt: skip
    elif name == "EAC":
        say("EAC", 1.15, 0, 0, "Lato:black")
    elif name == "TICK":
        d.arc((x - h, y - h, x + h, y + h), 30, 330, fill=c, width=w)
        d.line([(x - 0.24 * s, y - 0.12 * s), (x, y + 0.24 * s), (x + 0.3 * s, y - 0.26 * s)], fill=c, width=w)
    elif name == "RCM":
        d.polygon([(x - 0.7 * s, y + 0.46 * s), (x + 0.7 * s, y + 0.46 * s), (x, y - 0.5 * s)], outline=c, width=w)
        d.ellipse((x - 0.28 * s, y - 0.12 * s, x + 0.28 * s, y + 0.42 * s), outline=c, width=max(1, w // 2 + 1))
        d.line([(x - 0.13 * s, y + 0.12 * s), (x, y + 0.27 * s), (x + 0.2 * s, y)], fill=c, width=max(1, w // 2 + 1))
    elif name == "50":
        round_(0.8, 0.8)
        for a in (0, 180):
            d.arc((x - h, y - h, x + h, y + h), a + 20, a + 160, fill=c, width=w)
        say("50", 0.5)


# --- the regulatory label ---------------------------------------------------------------------------------------


def rating():
    """105 x 44 mm. Places and words follow case/kylki-ja-tyyppikilpi; the maker's name is the one of an HP-era
    unit (case/kylki-kisko-kiinni). Left out: serial and registration numbers and the bar code."""
    im, d, q = canvas(105, 44, (214, 214, 210), 12, 2)
    t = (50, 50, 53)

    def line(s, u, v, z=1.85, f=SERIF, wide=None):
        """One line from u, squeezed to `wide` mm if it runs longer; returns where it ends."""
        have = art.font(f, z * q).getlength(s) / q
        k = min(1.0, wide / have) if wide else 1.0
        write(im, s, u * q, v * q, z * q, t, f, "lm", k)
        return u + have * k + 0.8

    line("HEWLETT-PACKARD COMPANY", 3, 2.8, 2.5, SERIFB)
    left = ((5.2, "MADE IN CZECH REPUBLIC"), (8.0, "REGULATORY MODEL NUMBER: HSTNS-2145"), (12.1, "Server /"), (13.7, "CAN ICES-3(A)/NMB-3(A)"),
            (15.3, "Connect only to grounded outlet."), (17.1, "INPUT"), (18.9, "50/60Hz  100-120/200-240V~  5.8/2.8A"), (20.7, "Apparatet må tilkoples jordet stikkontakt."),
            (22.3, "Laite on liitettävä suojakoskettimilla varustettuun pistorasiaan."), (23.9, "Apparaten skall anslutas till jordat uttag."),
            (25.6, "This device complies with Part 15 of the FCC Rules. Operation is subject to"), (27.2, "the following two conditions: (1) this device may not cause harmful"),
            (28.8, "interference, and (2) this device must accept any interference received,"), (30.4, "including interference that may cause undesired operation."))  # fmt: skip
    end = {v: line(s, 3, v, wide=52) for v, s in left}
    line("捷克制造/捷克製造", end[5.2], 5.2, 1.6, CJK)
    line("(规定型号/規定型號)", end[8.0], 8.0, 1.6, CJK)
    line("型号/型號 : ProLiant DL380 Gen9", 3, 10.1, 1.8, CJK)
    line("服务器 / 伺服器", end[12.1], 12.1, 1.6, CJK)
    line("(输入, 輸入)", end[17.1], 17.1, 1.6, CJK)
    for name, u, s in (("KC", 12.5, 5.4), ("GS", 24.5, 5.4), ("BSMI", 36, 5.0), ("TW", 45.6, 5.0)):
        mark(im, name, u * q, 35.2 * q, s * q, t)
    line("RoHS", 34, 39.3, 1.6, "Lato:medium")
    line("HSTNS-2145", 3, 39.3, 1.6, "Lato:medium")
    for name, v, s in (("VCI", 14.4, 5.0), ("TICK", 20.0, 4.2), ("UL", 25.6, 4.8), ("CE", 36.0, 4.8)):
        mark(im, name, 60.5 * q, v * q, s * q, t)
    line("LISTED", 57.4, 29.2, 1.7, "Lato:medium")
    line("I.T.E.", 58.4, 31.0, 1.7, "Lato:medium")
    d.rectangle((66 * q, 1.6 * q, 103 * q, 10.4 * q), outline=(*t, 255), width=round(0.25 * q))
    line("(中国限定/中國限定)", line("FOR CHINA ONLY", 67, 3.0), 3.0, 1.6, CJK)
    line("(输入, 輸入)", line("INPUT", 67, 5.0), 5.0, 1.6, CJK)
    line("50/60Hz  100-120/200-240V~  5.8/2.8A", 67, 7.0, 1.75, SERIF, 28)
    line("OR 240V", 67, 9.0, 1.75)
    mark(im, "CCC", 98.6 * q, 7.8 * q, 4.0 * q, t)
    for i, s in enumerate(("警告使用者：這是甲類的資訊產品，在居住", "的環境中使用時，可能會造成射頻干擾，在", "這種情況下，使用者會被要求採取某些適當", "的對策。",
                           "注意：请使用带安全接地线的电源插座", "注意：請使用帶安全接地線的電源插座")):  # fmt: skip
        line(s, 69, 12.1 + 1.62 * i + (0.5 if i > 3 else 0), 1.6, CJK)
    for name, u, s in (("HAND", 72, 4.4), ("HAND", 81, 4.4), ("WARN", 89.6, 4.4), ("BIN", 98.6, 5.6)):
        mark(im, name, u * q, 25.0 * q, s * q, t)
    line("SEE INSTALLATION INSTRUCTIONS BEFORE", 68, 30.6, 1.5, SERIF, 33)
    line("CONNECTING TO THE SUPPLY.", 68, 32.2, 1.5)
    line("IS 13252 (Part 1)/", 68, 34.6, 2.0, "Lato:medium")
    line("IEC 60950-1", 70, 36.9, 2.0, "Lato:medium")
    for name, u, v, s in (("EAC", 89.5, 35.8, 3.8), ("TICK", 98.6, 35.4, 4.6), ("RCM", 89.5, 41.0, 4.0), ("50", 98.6, 41.0, 4.4)):  # fmt: skip
        mark(im, name, u * q, v * q, s * q, t)
    return done(im, 2)


__all__ = ["badge", "futura", "mark", "rating"]
