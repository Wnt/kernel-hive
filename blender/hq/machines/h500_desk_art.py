"""Pictures of the H500's desk mates: HP EliteDisplay E232, Dell KB216, Logitech M100. Drawn with Pillow from the photos listed in
h500.sources.md. The keyboard is one picture of its whole top, laid out in the pixel frame of the maker's straight-down photo
(3.996 px a mm), which the model wears projected from above.
"""

import math

import art
from machines.h500_art import Board
from machines.xpst_art import logo as dell_logo

KW, KD, PX = 441.7, 127.3, 3.996
KX, KY = 20.0, 24.0  # the case's upper left corner in that frame
U = 76.1
R0, R1, R2, R3, R4 = (133, 197), (210, 273), (286, 349), (362, 425), (438, 501)
FR = (56, 99)


def keys():
    """[(x0, y0, x1, y1, legend)] in photo pixels."""
    k = []

    def add(x0, x1, r, s=""):
        k.append((x0, r[0], x1, r[1], s))

    for x, s in zip(
        (50, 162, 242, 322, 402, 515, 595, 676, 756, 870, 950, 1031, 1111),
        ("Esc", *(f"F{i}" for i in range(1, 13))),
        strict=True,
    ):
        add(x, x + 62, FR, s)
    for x, s in ((1214, "mute"), (1290, "vol-"), (1366, "vol+")):
        add(x, x + 60, FR, s)
    for i, s in enumerate(("~|`", "!|1", "@|2", "#|3", "$|4", "%|5", "^|6", "&|7", "*|8", "(|9", ")|0", "_|-", "+|=")):
        add(51 + U * i, 112 + U * i, R0, s)
    add(1042, 1175, R0, "Backspace>")
    add(52, 152, R1, "Tab")
    for i, s in enumerate((*"QWERTYUIOP", "{|[", "}|]")):
        add(166 + U * i, 228 + U * i, R1, s)
    add(1080, 1175, R1, "||\\")
    add(52, 171, R2, "Caps Lock")
    for i, s in enumerate((*"ASDFGHJKL", ":|;", "\"|'")):
        add(186 + U * i, 248 + U * i, R2, s)
    add(1023, 1175, R2, "Enter>")
    add(52, 208, R3, "Shift")
    for i, s in enumerate((*"ZXCVBNM", "<|,", ">|.", "?|/")):
        add(224 + U * i, 286 + U * i, R3, s)
    add(985, 1175, R3, "Shift>")
    for a, b, s in (
        (52, 135, "Ctrl"),
        (148, 210, "Fn"),
        (224, 287, "win"),
        (300, 362, "Alt"),
        (376, 818, ""),
        (833, 895, "Alt"),
        (909, 971, "Fn"),
        (985, 1047, "menu"),
        (1061, 1175, "Ctrl>"),
    ):
        add(a, b, R4, s)
    for i, s in enumerate(("Insert", "Home", "PgUp")):
        add(1210 + U * i, 1271 + U * i, R0, s)
    for i, s in enumerate(("Delete", "End", "PgDn")):
        add(1210 + U * i, 1271 + U * i, R1, s)
    add(1210 + U, 1271 + U, R3, "up")
    for i, s in enumerate(("left", "down", "right")):
        add(1210 + U * i, 1271 + U * i, R4, s)
    n = [1461 + U * i for i in range(4)]
    for i, s in enumerate(("Num\nLock", "/", "*", "-")):
        add(n[i], n[i] + 61, R0, s)
    for r, row in zip(
        (R1, R2, R3),
        (("7~Home", "8~up", "9~PgUp"), ("4~left", "5~", "6~right"), ("1~End", "2~down", "3~PgDn")),
        strict=True,
    ):
        for i, s in enumerate(row):
            add(n[i], n[i] + 61, r, s)
    add(n[3], n[3] + 61, (R1[0], R2[1]), "mid+")
    add(n[3], n[3] + 61, (R3[0], R4[1]), "midEnter")
    add(n[0], n[1] + 61, R4, "0~Insert")
    add(n[2], n[2] + 61, R4, ".~Delete")
    return k


INK, BLUE = (206, 209, 212), (62, 158, 206)
EXTRA = {"Insert": "Print\nScreen", "Home": "Scroll\nLock", "PgUp": "Pause\nBreak"}


def arrow(b, x, y, way, s, c=INK):
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[way]
    b.line([(x - dx * s, y - dy * s), (x + dx * s, y + dy * s)], c, 0.32)
    for q in (-1, 1):
        b.line(
            [(x + dx * s, y + dy * s), (x + dx * s * 0.2 + dy * q * s * 0.7, y + dy * s * 0.2 + dx * q * s * 0.7)],
            c,
            0.32,
        )


def lock(b, x, y, c, s=1.0):
    b.box(x - 0.9 * s, y, x + 0.9 * s, y + 1.4 * s, c, 0.2)
    b.ring(x, y, 0.65 * s, 0.25, c, 180, 360)


def legend(b, x, y, w, h, s):
    t = "Inter:regular"

    def small(q, yy, c=INK, right=False, at=1.7):
        b.text(q, x + (w - at if right else at), yy, 1.85, c, t, "rm" if right else "lm", 1.12)

    if s in ("mute", "vol-", "vol+"):
        cx, cy = x + w / 2, y + h / 2
        c = (226, 228, 230)
        b.box(cx - 2.2, cy - 0.7, cx - 1.2, cy + 0.7, c)
        b.poly([(cx - 1.4, cy - 0.7), (cx, cy - 1.6), (cx, cy + 1.6), (cx - 1.4, cy + 0.7)], c)
        if s == "mute":
            for q in (-1, 1):
                b.line([(cx + 0.7, cy - q * 0.7), (cx + 2.1, cy + q * 0.7)], c, 0.35)
        for r in {"vol-": (1.1,), "vol+": (1.1, 1.9, 2.7)}.get(s, ()):
            b.ring(cx, cy, r + 0.2, 0.32, c, -45, 45)
    elif s == "win":
        cx, cy = x + w / 2, y + h / 2
        for i in (0, 1):
            for j in (0, 1):
                x0, y0 = cx - 2.4 + 2.5 * i, cy - 2.3 + 2.4 * j
                k = 0.25 * (1 - i)
                b.poly(
                    [
                        (x0, y0 + (k if not j else 0)),
                        (x0 + 2.2, y0),
                        (x0 + 2.2, y0 + 2.2),
                        (x0, y0 + 2.2 - (k if j else 0)),
                    ],
                    (196, 199, 202),
                )
    elif s == "menu":
        cx, cy = x + 4.2, y + 4.0
        c = INK
        b.box(cx - 1.7, cy - 1.7, cx + 1.7, cy + 1.7, c, 0.3)
        b.box(cx - 1.35, cy - 1.35, cx + 1.35, cy + 1.35, (47, 47, 49), 0.2)
        for q in (-0.7, 0, 0.7):
            b.line([(cx - 0.9, cy + q), (cx + 0.9, cy + q)], c, 0.28)
    elif s in ("up", "down", "left", "right"):
        arrow(b, x + w / 2, y + h / 2, s, 1.5)
    elif s.startswith("mid"):
        if s == "mid+":
            b.text("+", x + 4.3, y + h / 2, 2.9, INK, t, "mm", 1.1)
        else:
            small("Enter", y + h / 2)
    elif "~" in s and len(s) > 1:
        a, z = s.split("~") if not s.startswith("~") else ("~", "`")
        if s.startswith("~"):
            b.text("~", x + 4.0, y + 4.4, 2.9, INK, t, "mm", 1.1)
            b.text("`", x + 4.0, y + 11.6, 2.9, INK, t, "mm", 1.1)
            return
        b.text(a, x + 2.8, y + 4.4, 2.95, INK, t, "lm", 1.1)
        if z in ("up", "down", "left", "right"):
            arrow(b, x + 4.2, y + 11.5, z, 1.25)
        elif z:
            small(z, y + 11.6, at=2.2)
    elif "|" in s and len(s) == 3:
        a, z = ("|", "\\") if s == "||\\" else s.split("|")
        b.text(a, x + 4.0, y + 4.4, 2.8, INK, t, "mm", 1.1)
        b.text(z, x + 4.0, y + 11.4, 2.9, INK, t, "mm", 1.1)
    elif s in "/*-" and s:
        b.text(s, x + 4.3, y + 4.6, 2.9, INK, t, "mm", 1.1)
    elif len(s) == 1:
        b.text(s, x + 2.7, y + 4.8, 3.5, INK, t, "lm", 1.12)
        if s in "FJ":
            b.box(x + w / 2 - 2, y + h - 2.4, x + w / 2 + 2, y + h - 1.9, (64, 64, 67), 0.2)
    elif s:
        blue = s == "Fn"
        if "\n" in s:
            for i, q in enumerate(s.split("\n")):
                small(q, y + 3.9 + 2.8 * i)
        else:
            small(s.rstrip(">"), y + (3.4 if h < 12 else 4.0), BLUE if blue else INK, s.endswith(">"))
        if s in EXTRA:
            for i, q in enumerate(EXTRA[s].split("\n")):
                small(q, y + 8.6 + 2.6 * i, BLUE)
        cx, cy = x + w - 4.0, y + h - 3.6
        if s == "Esc":
            lock(b, cx, cy - 0.3, BLUE, 1.5)
        elif s == "F1":
            b.ring(cx, cy, 1.7, 0.5, BLUE, 60, 300)
        elif s == "F9":
            b.ring(cx + 0.3, cy - 0.5, 1.4, 0.45, BLUE)
            b.line([(cx - 0.8, cy + 0.6), (cx - 2, cy + 1.8)], BLUE, 0.6)
        elif s in ("F10", "F12"):
            q = -1 if s == "F10" else 1
            for o in (-1.4, 0.6):
                b.poly([(cx + q * o, cy - 1.1), (cx + q * (o + 1.8), cy), (cx + q * o, cy + 1.1)], BLUE)
            b.line([(cx + q * 2.6, cy - 1.1), (cx + q * 2.6, cy + 1.1)], BLUE, 0.4)
        elif s == "F11":
            b.poly([(cx - 2.2, cy - 1.1), (cx - 0.4, cy), (cx - 2.2, cy + 1.1)], BLUE)
            for o in (0.5, 1.5):
                b.line([(cx + o, cy - 1.1), (cx + o, cy + 1.1)], BLUE, 0.5)


def keyboard_top():
    b = Board(KW, KD, 9, (45, 45, 47))

    def mm(x, y):
        return (x - KX) / PX, (y - KY) / PX

    b.box(0, 0, KW, 22.3, (27, 27, 29))
    b.line([(0, 22.4), (KW, 22.4)], (58, 58, 61), 0.3)
    for x0, y0, x1, y1, s in keys():
        (a, c), (d, e) = mm(x0, y0), mm(x1, y1)
        b.box(a - 0.9, c - 0.8, d + 0.9, e + 1.0, (13, 13, 14), 1.9)
        b.box(a + 0.1, c + 0.1, d - 0.1, e - 0.1, (47, 47, 49), 1.3)
        legend(b, a, c, d - a, e - c, s)
    for x, q in ((1493, "9"), (1569, "A"), (1646, "")):  # num, caps and scroll lock, the last with an arrow up and down
        cx, cy = mm(x, 87)
        lock(b, cx, cy, (206, 208, 211), 1.25)
        if q:
            b.text(q, cx, cy + 0.95, 0.95, (30, 30, 32), "Inter:bold")
        else:
            b.line([(cx, cy + 0.5), (cx, cy + 1.4)], (30, 30, 32), 0.16)
            for s in (-1, 1):
                b.poly(
                    [(cx, cy + 0.95 + s * 0.72), (cx - 0.32, cy + 0.95 + s * 0.36), (cx + 0.32, cy + 0.95 + s * 0.36)],
                    (30, 30, 32),
                )
        b.dot(*mm(x, 102), 0.62, (16, 16, 17))  # the lamp sits in a small dark hole (kb216-oikea-paa)
    cx, cy = mm(1724, 69)
    b.dot(cx, cy, 7.7, (20, 20, 21))
    b.ring(cx, cy, 7.6, 0.55, (104, 105, 109))
    k = b.k
    w = 10.4 * k
    dell_logo(b.d, cx * k - w / 2, cy * k - w * 0.135, w, (120, 121, 125), (20, 20, 21))
    return b.done().convert("RGB")


# --- marks -----------------------------------------------------------------


def hp_disc(b, x, y, r, disc, ink):
    """HP's round mark: slanted letters, the h running out at the top, the p at the foot."""
    b.dot(x, y, r, disc)
    layer = art.Image.new("L", b.im.size, 0)
    d = art.ImageDraw.Draw(layer)
    k = b.k

    def at(p):
        return ((x + (p[0] + 0.34 * p[1]) * r) * k, (y - p[1] * r) * k)

    def bar(x0, z0, z1, t=0.19):
        d.polygon([at(p) for p in ((x0, z0), (x0 + t, z0), (x0 + t, z1), (x0, z1))], fill=255)

    def arch(x0, x1, z0, z1, t=0.19):  # top right corner turned
        d.polygon(
            [
                at(p)
                for p in (
                    (x0, z1),
                    (x1 + t - 0.16, z1),
                    (x1 + t, z1 - 0.13),
                    (x1 + t, z0),
                    (x1, z0),
                    (x1, z1 - 0.2),
                    (x1 - 0.05, z1 - 0.17),
                    (x0, z1 - 0.17),
                )
            ],
            fill=255,
        )

    bar(-0.62, -0.50, 1.1)
    arch(-0.62, -0.23, -0.50, 0.42)
    bar(0.11, -1.1, 0.42)
    arch(0.11, 0.50, -0.38, 0.42)
    d.polygon(
        [at(p) for p in ((0.11, -0.50), (0.53, -0.50), (0.69, -0.37), (0.69, -0.3), (0.50, -0.33), (0.11, -0.33))],
        fill=255,
    )
    round_ = art.Image.new("L", b.im.size, 0)
    art.ImageDraw.Draw(round_).ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=255)
    empty = art.Image.new("L", b.im.size, 0)
    b.im.paste(ink, (0, 0), art.Image.composite(layer, empty, round_))
    b.d = art.ImageDraw.Draw(b.im)


def disc(size, colour, ink):
    b = Board(size, size, 20, (0, 0, 0, 0))
    hp_disc(b, size / 2, size / 2, size / 2 - 0.2, colour, ink)
    return b.done()


def rating():
    """Label in the monitor's recess: headings only, no serial, product or spare number."""
    b = Board(140, 21, 12, (19, 19, 21))
    c = (196, 197, 200)
    hp_disc(b, 4.4, 3.6, 2.2, (214, 215, 218, 255), (20, 20, 22, 255))
    b.text("HP EliteDisplay E232 Monitor", 8.4, 2.8, 1.8, c, "Inter:semibold", "lm")
    b.text("E232 58.4 cm Moniteur, Monitor, Monitor", 8.4, 5.4, 1.1, c, "Inter", "lm")
    b.box(9, 9.6, 44, 18.6, (232, 232, 233))
    x, i = 11.0, 0
    while x < 42:
        w = 0.16 * (1 + (i * 7 + i // 3) % 3)
        if i % 2 == 0:
            b.box(x, 11, x + w, 16.8, (20, 20, 22))
        x, i = x + w, i + 1
    for i, s in enumerate(("Assembly Part No.", "Product No.", "Spare No.", "Manufactured")):
        b.text(s, 47, 3.0 + 3.4 * i, 1.15, c, "Inter", "lm")
    b.box(62, 2, 90, 10.6, (232, 232, 233))
    b.text("100-240 V~  50/60 Hz  1.5 A", 94, 3.4, 1.25, c, "Inter", "lm")
    b.text("Made in China / Fabriqué en Chine", 47, 18.2, 1.25, c, "Inter", "lm")
    for x, s in ((97, "CE"), (106, "UL"), (115, "FC"), (124, "TÜV")):
        b.text(s, x, 13.0, 2.4, c, "Inter:bold")
    b.ring(133, 13, 3.4, 0.4, c)
    b.text("e", 133, 13, 2.6, c, "Inter:bold")
    return b.done()


def vent():
    """A length of the monitor's slot line: 96 x 4 mm of small upright openings: a black line with lighter bars, as the photo from behind shows it."""
    b = Board(96, 4, 16, (0, 0, 0, 0))
    b.box(0, 0.4, 96, 3.6, (2, 2, 3, 255))
    for i in range(48):
        b.box(0.6 + 2 * i, 1.2, 1.3 + 2 * i, 2.8, (52, 54, 57, 255), 0.2)
    return b.done()


def buttons():
    b = Board(76, 9, 14, (0, 0, 0, 0))
    c = (66, 67, 71, 255)
    for i in range(5):
        x = 1 + 15 * i
        k = b.k
        b.d.rounded_rectangle((x * k, 1.6 * k, (x + 11.4) * k, 7.2 * k), 1.6 * k, outline=c, width=round(0.35 * k))
    return b.done()


def words():
    b = Board(34, 4, 24, (0, 0, 0, 0))
    b.text("EliteDisplay  E232", 0.6, 2.0, 1.75, (118, 120, 126, 255), "Inter", "lm")
    return b.done()


def logitech():
    """The maker's eye-and-rays mark with its name, 24 x 19 mm, as on the mouse of the period."""
    b = Board(14, 11, 40, (0, 0, 0, 0))
    c = (150, 150, 156, 255)
    k = b.k

    def oval(x, y, rx, ry, fill):
        b.d.ellipse(((x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k), fill=fill)

    # read off the straight-down photo: a crescent, a small eye and three rays that swell in the middle
    oval(5.8, 3.75, 3.2, 3.25, c)
    oval(8.0, 3.75, 2.95, 3.9, (0, 0, 0, 0))
    b.box(6.6, 0, 9, 8, (0, 0, 0, 0))
    oval(7.55, 3.85, 1.75, 1.15, c)
    oval(7.75, 3.75, 1.05, 0.72, (0, 0, 0, 0))
    oval(7.75, 3.75, 0.62, 0.42, c)
    for x0, y0, x1, y1 in ((8.8, 1.9, 10.6, 0.75), (9.75, 3.8, 11.6, 3.85), (9.1, 5.5, 10.6, 6.75)):
        d = math.hypot(x1 - x0, y1 - y0)
        n = (-(y1 - y0) / d, (x1 - x0) / d)
        side = [
            (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.3 * math.sin(math.pi * t) ** 0.7)
            for t in (i / 10 for i in range(11))
        ]
        b.poly(
            [(x + n[0] * h, y + n[1] * h) for x, y, h in side]
            + [(x - n[0] * h, y - n[1] * h) for x, y, h in reversed(side)],
            c,
        )
    b.text("Logitech", 7, 9.0, 1.95, c, "Lato:medium")
    return b.done()


def wheel_tread():
    """The rubber of the mouse wheel rolled flat, 7 x 26 mm: shallow cross grooves, short of the edges, 13 on what is modelled."""
    b = Board(7, 26, 16, (39, 39, 42))
    for i in range(13):
        y = i * 2 + 1.0
        b.box(1.15, y - 0.36, 5.85, y + 0.36, (30, 30, 32), 0.36)
        b.box(1.3, y - 0.2, 5.7, y + 0.16, (17, 17, 18), 0.18)
        b.box(1.5, y + 0.36, 5.5, y + 0.56, (52, 52, 55), 0.1)
    return b.done()


def extra(a):
    keyboard_top().save(f"{a}/h500_keys.png")
    return {
        "solid": {"rating": rating(), "mwheel": wheel_tread()},
        "clear": {"hpwhite": disc(13, (232, 233, 235, 255), (22, 22, 24, 255)), "hpblack": disc(45, (18, 18, 20, 255), (190, 192, 196, 255)),
                  "mvent": vent(), "mbtn": buttons(), "mword": words(), "logi": logitech()},
    }  # fmt: skip
