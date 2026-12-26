"""Artwork of the Sony NEWS NWS-3260, all drawn here: logos as traced polygons, prints as type.

NEWS and SONY follow the shapes of the maker's 1991 brochure and of the prints on the machine. All key
legends, the labels and the words round the sockets are read off photos of a 3260 (see the source table).
"""

import math
import os

import art

LIGHT = (206, 207, 194)
INK = (52, 51, 50)
BLUE = (60, 112, 188)
LATIN = "Helvetica Neue"
KANA = "Hiragino Kaku Gothic ProN:bold"
TOP = (7.2, 4.6)  # how much narrower a cap's top is than its pitch
U = 19.05

SWATCH = {
    "dark": (30, 30, 31), "black": (11, 11, 12), "led_off": (22, 25, 20),
    "frame": (62, 61, 60), "disk": (22, 22, 23), "red": (172, 44, 30), "green": (40, 122, 62), "cable": (176, 173, 160),
    "button": (176, 172, 155), "foot": (48, 48, 48), "mplate": (150, 150, 146), "cap": (24, 24, 27), "gold": (186, 152, 82), "pcb": (22, 74, 52), "cream": (226, 214, 180), "tin": (168, 166, 158), "blue": (34, 74, 146),
    "chipled": (150, 138, 116), "foil": (158, 166, 180), "pwhite": (218, 216, 206),
}  # fmt: skip


def rounded(pts, n=6):
    """Polygon whose corners (x, y[, r]) are rounded by r."""
    out = []
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0
        if not r:
            out.append(p[:2])
            continue
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % len(pts)]):
            dx, dy = q[0] - p[0], q[1] - p[1]
            ln = math.hypot(dx, dy)
            t = min(r, ln * 0.49)
            ends.append((p[0] + dx / ln * t, p[1] + dy / ln * t))
        (sx, sy), (ex, ey) = ends
        for k in range(n + 1):
            t = k / n
            a0, a1, a2 = (1 - t) ** 2, 2 * t * (1 - t) * 0.72, t * t  # rational: close to a circle
            s = a0 + a1 + a2
            out.append(((a0 * sx + a1 * p[0] + a2 * ex) / s, (a0 * sy + a1 * p[1] + a2 * ey) / s))
    return out


def smooth(pts, times=3):
    """Chaikin smoothing; a point with a third value stays a sharp corner."""
    for _ in range(times):
        out = []
        for i, p in enumerate(pts):
            if len(p) > 2:
                out.append(p)
                continue
            a, b = pts[i - 1], pts[(i + 1) % len(pts)]
            out.append((p[0] * 0.75 + a[0] * 0.25, p[1] * 0.75 + a[1] * 0.25))
            out.append((p[0] * 0.75 + b[0] * 0.25, p[1] * 0.75 + b[1] * 0.25))
        pts = out
    return [p[:2] for p in pts]


def solid(polys, holes, box, h_px, color):
    """Filled outlines -> RGBA picture h_px high, cropped to box = (x0, y0, x1, y1)."""
    ss = 4
    x0, y0, x1, y1 = box
    k = h_px * ss / (y1 - y0)
    im = art.Image.new("L", (round((x1 - x0) * k), round(h_px * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for ps, v in ((polys, 255), (holes, 0)):
        for p in ps:
            d.polygon([((x - x0) * k, (y - y0) * k) for x, y in p], fill=v)
    im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def ellipse(x0, y0, x1, y1, n=72):
    c = [2 * math.pi * i / n for i in range(n)]
    return [((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(t), (y0 + y1) / 2 + (y1 - y0) / 2 * math.sin(t)) for t in c]


def news(h_px, color):
    n = [(101, 1091), (104, 877, 28), (218, 877, 46), (345, 1047, 14), (366, 1047, 10), (368, 879, 3), (430, 879, 3), (428, 1094, 30), (314, 1094, 44), (190, 924, 14), (167, 924, 10), (163, 1091)]
    e = [(464, 880), (723, 880), (723, 928), (525, 928, 4), (525, 960, 4), (723, 960), (723, 1008), (525, 1008, 4), (525, 1048, 10), (723, 1048), (723, 1097), (464, 1097, 42)]
    w = [(757, 882), (818, 882), (818, 1051, 8), (838, 1051, 14), (940, 884, 12), (995, 884), (995, 1053, 8), (1015, 1053, 14), (1122, 884, 6), (1188, 884), (1054, 1098, 46), (938, 1098, 28), (938, 966, 3), (858, 1098, 46), (757, 1098, 34)]
    s = [(1441, 885), (1441, 938), (1252, 938, 14), (1252, 966, 14), (1452, 966, 66), (1452, 1098, 66), (1148, 1098), (1148, 1045), (1388, 1045, 15), (1388, 1015, 15), (1188, 1015, 66), (1188, 885, 66)]
    return solid([rounded(p) for p in (n, e, w, s)], [], (95, 872, 1457, 1103), h_px, color)


def sony(h_px, color):
    s = [(392, 1326, 1), (392, 1397, 1), (363, 1397, 1), (350, 1372), (310, 1349), (255, 1345), (205, 1356), (188, 1380), (205, 1399), (260, 1410), (330, 1418), (380, 1438), (408, 1472), (407, 1500), (385, 1527), (340, 1545), (275, 1550), (210, 1542), (168, 1522, 1), (166, 1541, 1), (132, 1541, 1), (132, 1458, 1),
         (165, 1458, 1), (180, 1487), (220, 1510), (275, 1517), (330, 1511), (348, 1492), (335, 1474), (290, 1464), (220, 1456), (165, 1440), (130, 1408), (128, 1376), (145, 1343), (185, 1321), (250, 1312), (310, 1318), (357, 1339, 1), (362, 1326, 1)]  # fmt: skip
    n = [(792, 1330), (905, 1330), (1042, 1452), (1042, 1358), (1000, 1358), (1000, 1330), (1126, 1330), (1126, 1358), (1087, 1358), (1087, 1537), (1040, 1537), (876, 1393), (876, 1508), (918, 1508), (918, 1537), (792, 1537), (792, 1508), (833, 1508), (833, 1358), (792, 1358)]
    y = [(1150, 1330), (1300, 1330), (1300, 1358), (1278, 1358), (1330, 1420), (1385, 1358), (1356, 1358), (1356, 1330), (1477, 1330), (1477, 1358), (1447, 1358), (1347, 1465), (1347, 1510), (1389, 1510), (1389, 1537), (1240, 1537), (1240, 1510), (1281, 1510), (1281, 1465), (1178, 1358), (1150, 1358)]
    # the counter of the O only touches the O, so it can be cut last
    return solid([smooth(s), ellipse(444, 1311, 768, 1549), n, y], [ellipse(515, 1345, 697, 1515)], (122, 1306, 1483, 1555), h_px, color)


def canvas(w, h, ppm=40, color=LIGHT):
    im = art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), (*color, 0))
    return im, art.ImageDraw.Draw(im), ppm


def contrast():
    im, d, k = canvas(4, 4)
    d.ellipse((0.8 * k, 0.8 * k, 3.2 * k, 3.2 * k), outline=(*LIGHT, 255), width=round(0.28 * k))
    d.pieslice((0.8 * k, 0.8 * k, 3.2 * k, 3.2 * k), -90, 90, fill=(*LIGHT, 255))
    return im


def bright():
    im, d, k = canvas(4, 4)
    d.ellipse((1.2 * k, 1.2 * k, 2.8 * k, 2.8 * k), outline=(*LIGHT, 255), width=round(0.28 * k))
    for i in range(8):
        c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        d.line([((2 + c * r) * k, (2 + s * r) * k) for r in (1.15, 1.6)], fill=(*LIGHT, 255), width=round(0.26 * k))
    return im


def latch_mark():
    """Open arrow head moulded in the slider, drawn as its shaded groove."""
    im, d, k = canvas(4, 4, 30, (24, 24, 24))
    d.line([(1.1 * k, 3.2 * k), (2 * k, 0.8 * k), (2.9 * k, 3.2 * k)], fill=(24, 24, 24, 235), width=round(0.4 * k), joint="curve")
    return im


def cross():
    im, d, k = canvas(4, 4, 24, (20, 20, 22))
    for q in ((1.6, 0.5, 2.4, 3.5), (0.5, 1.6, 3.5, 2.4)):
        d.rectangle([c * k for c in q], fill=(20, 20, 22, 235))
    return im


def enter():
    im, d, k = canvas(9, 13, 20, INK)
    d.line([(7.4 * k, 1.2 * k), (7.4 * k, 9.6 * k), (2.6 * k, 9.6 * k)], fill=(*INK, 255), width=round(0.36 * k))
    d.polygon([(1.2 * k, 9.6 * k), (3.8 * k, 8.7 * k), (3.8 * k, 10.5 * k)], fill=(*INK, 255))
    return im


def type_label():
    """Underside label, 58 x 26 mm, as printed; the field of the serial number stays blank."""
    k, f = 22, LATIN + ":medium"
    im = art.Image.new("RGB", (58 * k, 26 * k), (16, 16, 17))
    d = art.ImageDraw.Draw(im)
    lg = sony(round(3.1 * k), LIGHT)
    im.paste(lg, (round(2 * k), round(1.7 * k)), lg)

    def t(x, y, h, text):
        d.text((x * k, y * k), text, font=art.font(f, h * 1.38 * k), fill=LIGHT, anchor="ls")

    t(24.5, 4.8, 1.7, "MODEL")
    t(33, 4.8, 2.7, "NWS-3260")
    for x0, y, x1 in ((2, 6.0, 56), (24, 14.6, 56)):
        d.line((x0 * k, y * k, x1 * k, y * k), fill=LIGHT, width=6)
    d.line((22.8 * k, 1.2 * k, 22.8 * k, 6 * k), fill=LIGHT, width=6)
    t(2, 9.9, 2.5, "NET WORK STATION")
    d.rectangle((2 * k, 11.0 * k, 23 * k, 15.4 * k), fill=(150, 151, 154))
    t(2, 19.6, 2.6, "AC100V 50/60Hz 1.2A")
    t(2, 23.6, 1.5, "SONY CORP.   MADE IN JAPAN")
    return im


def care_label():
    """Label on the riser, 48 x 21.5 mm: care, a hard disk is built in; no knocks or shaking when it is moved, and do not
    move it while it runs. The part number in the corner is not readable: a plain line."""
    k, ink = 24, (214, 216, 216)
    im = art.Image.new("RGB", (48 * k, round(21.5 * k)), (74, 78, 86))
    d = art.ImageDraw.Draw(im)
    f = art.font(KANA, 2.5 * k)
    d.text((22.5 * k, 3.6 * k), "注 意", font=f, fill=ink, anchor="mm")
    for y, s in ((7.8, "ハードディスクが内蔵されています。"), (11.6, "データの保護のため、移動時の衝撃や振動、"), (15.4, "および動作時の移動は、避けてください。")):
        w = d.textlength(s, font=f)
        line = art.Image.new("L", (round(w), 4 * k), 0)
        art.ImageDraw.Draw(line).text((0, 2 * k), s, font=f, fill=255, anchor="lm")
        line = line.resize((round(43.5 * k * len(s) / 20), 4 * k), art.Image.LANCZOS)
        im.paste(ink, (round(2.5 * k), round((y - 2) * k)), line)
    d.rectangle((38 * k, 18.7 * k, 45 * k, 19.3 * k), fill=(140, 143, 148))
    return im


def switch_print(a, b):
    """The two settings of a small switch with the mark under each, 12 x 4 mm."""
    im, d, k = canvas(12, 4, 30)
    f = art.font(LATIN + ":medium", 2.0 * k)
    for x, m, t, an in ((4.6, 4.3, a, "rs"), (5.6, 7.3, b, "ls")):
        d.text((x * k, 2.0 * k), t, font=f, fill=(*LIGHT, 255), anchor=an)
        d.rectangle(((m - 0.45) * k, 2.7 * k, (m + 0.45) * k, 3.4 * k), fill=(*LIGHT, 255))
    return im


def speaker():
    """Grid of small holes under the keyboard, a square with cut corners."""
    k = 12
    im = art.Image.new("RGBA", (36 * k, 36 * k), (10, 10, 11, 0))
    d = art.ImageDraw.Draw(im)
    for i in range(17):
        for j in range(17):
            if abs(i - 8) + abs(j - 8) < 13:
                x, y = 2 + 2 * i, 2 + 2 * j
                d.ellipse(((x - 0.6) * k, (y - 0.6) * k, (x + 0.6) * k, (y + 0.6) * k), fill=(10, 10, 11, 255))
    return im


# --- keys -------------------------------------------------------------------


def kana(x, y, s, t, color=BLUE):
    """Blue kana as an 'fn' item; x, y = left end of the base line, s = body height in mm."""

    def draw(d, px, py, ps, ink):
        d.text((px, py), t, font=art.font(KANA, ps), fill=color, anchor="ls")

    return ("fn", x, y, s, draw)


def mid(t, s, w=U, y=8.4, font=LATIN + ":medium"):
    """Word centred on a cap of width w."""

    def draw(d, px, py, ps, ink):
        for i, line in enumerate(t.split("\n")):
            d.text((px, py + i * ps * 1.5), line, font=art.font(font, ps * 1.36), fill=INK, anchor="ms")

    return ("fn", (w - TOP[0]) / 2, y, s, draw)


# strokes of the wide signs in mm from the left end of the base line; a type face draws them too small
SIGNS = {
    "+": [((0, -1.25), (2.6, -1.25)), ((1.3, -2.55), (1.3, 0.05))], "=": [((0, -1.7), (2.7, -1.7)), ((0, -0.7), (2.7, -0.7))],
    "*": [((1.4 + 1.35 * math.cos(t), -2.0 + 1.35 * math.sin(t)), (1.4 - 1.35 * math.cos(t), -2.0 - 1.35 * math.sin(t))) for t in (math.pi / 2, math.pi / 6, -math.pi / 6)],
    "–": [((0, -1.2), (2.3, -1.2))], "—": [((-0.1, -0.9), (4.4, -0.9))], "¦": [((0.9, -3.0), (0.9, -1.75)), ((0.9, -1.05), (0.9, 0.2))],
}  # fmt: skip
STROKE = 0.38


def sign(x, y, t):
    if t not in SIGNS:
        return ("t", x, y, 3.15, t)

    def draw(d, px, py, k, ink):
        for a, b in SIGNS[t]:
            d.line([(px + p * k, py + q * k) for p, q in (a, b)], fill=INK, width=round(STROKE * k))

    return ("fn", x, y, 1.0, draw)


def voicing(t):
    """Blue dashed square with the voicing mark at its upper right corner."""

    def draw(d, x, y, k, ink):
        w, e = round(0.3 * k), 2.7
        dash = [((0, 0), (e, 0)), ((0, -e), (0, 0)), ((e, -1.5), (e, 0)), ((0, -e), (1.4, -e))]
        for (ax, ay), (bx, by) in dash:
            n = max(2, round(math.hypot(bx - ax, by - ay) / 0.75))
            for i in range(n):
                u, v = i / n, (i + 0.68) / n
                d.line([(x + (ax + (bx - ax) * q) * k, y + (ay + (by - ay) * q) * k) for q in (u, v)], fill=BLUE, width=w)
        if t == "゛":
            for q in (0, 0.75):
                d.line([(x + (1.9 + q) * k, y - 3.0 * k), (x + (2.25 + q) * k, y - 2.25 * k)], fill=BLUE, width=w)
        else:
            d.ellipse((x + 2.0 * k, y - 3.2 * k, x + 2.95 * k, y - 2.25 * k), outline=BLUE, width=round(0.2 * k))

    return ("fn", 7.4, 12.1, 1.0, draw)


def pair(up, low, ku="", k=""):
    out = [sign(2.0, 5.5, up), sign(2.0, 12.2, low)]
    if ku:
        out.append(kana(7.6, 5.4, 3.2, ku))
    if k:
        out.append(voicing(k) if k in "゛゜" else kana(7.4, 12.3, 3.7, k))
    return out


def letter(t, k, ku=""):
    out = [("t", 1.5, 5.2, 3.65, t), kana(7.5, 12.3, 3.7, k)]
    return out + ([kana(7.5, 5.4, 3.2, ku)] if ku else [])


def tab_mark(w):
    def draw(d, x, y, s, ink):
        t = round(s * 0.09)
        d.line((x, y, x + s * 1.1, y), fill=INK, width=t)
        d.polygon([(x + s * 1.35, y), (x + s * 0.75, y - s * 0.26), (x + s * 0.75, y + s * 0.26)], fill=INK)
        d.line((x + s * 1.42, y - s * 0.3, x + s * 1.42, y + s * 0.3), fill=INK, width=t)

    return ("fn", (w - TOP[0]) / 2 - 2.6, 7.6, 3.6, draw)


def shift_mark(w):
    def draw(d, x, y, s, ink):
        p = [(0, -0.6), (0.6, 0), (0.28, 0), (0.28, 0.45), (-0.28, 0.45), (-0.28, 0), (-0.6, 0)]
        p = [(x + a * s, y + b * s) for a, b in p]
        d.line([*p, p[0], p[1]], fill=INK, width=round(s * 0.09), joint="curve")

    return ("fn", (w - TOP[0]) / 2, 7.4, 4.0, draw)


def way(v, w=U):
    """Long thin cursor arrow."""

    def draw(d, x, y, s, ink):
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[v]
        a, tip = s * 0.5, (x + dx * s * 0.5, y + dy * s * 0.5)
        d.line((x - dx * a, y - dy * a, x + dx * a * 0.6, y + dy * a * 0.6), fill=INK, width=round(s * 0.075))
        b = (tip[0] - dx * s * 0.34, tip[1] - dy * s * 0.34)
        d.polygon([tip, (b[0] - dy * s * 0.16, b[1] + dx * s * 0.16), (b[0] + dy * s * 0.16, b[1] - dx * s * 0.16)], fill=INK)

    return ("fn", (w - TOP[0]) / 2, 7.4, 6.0, draw)


FX = (62.6, 191.4)  # left ends of the two function-key wells, from the left edge of the case
FY, MX, MY = 28.4, 25.6, 55.4  # top of the function row; left and top of the main block


def layout():
    """All rectangular keys; the reversed-L Enter key is built apart. Tones: a white, g grey."""
    import keyboard as kb

    ks = []
    for q, x in enumerate(FX):
        ks += kb.row(x, FY, [(1.25, [("t", 1.6, 4.7, 2.5, f"F{5 * q + i + 1}")], "g") for i in range(5)], row=1)[0]
    num = [("!", "1", "", "ぬ"), ("@", "2", "", "ふ"), ("#", "3", "ぁ", "あ"), ("$", "4", "ぅ", "う"), ("%", "5", "ぇ", "え"), ("^", "6", "ぉ", "お"), ("&", "7", "ゃ", "や"),
           ("*", "8", "ゅ", "ゆ"), ("(", "9", "ょ", "よ"), (")", "0", "を", "わ"), ("—", "–", "", "ほ"), ("+", "=", "", "へ"), ("¦", "¥", "", "")]  # fmt: skip
    r1 = [(1, [mid("Esc", 2.2)], "g"), *((1, pair(*n)) for n in num), (1.5, [mid("Bs", 2.2, 1.5 * U)], "g")]
    q = [letter(a, b, c) for a, b, c in zip("QWERTYUIOP", "たていすかんなにらせ", ["", "", "ぃ"] + [""] * 7, strict=True)]
    r2 = [(1.5, [tab_mark(1.5 * U)], "g"), *((1, i) for i in q), (1, pair("{", "[", "", "゛")), (1, pair("}", "]", "「", "゜")), (1, [("t", 3.0, 5.3, 2.75, "Ins"), ("t", 3.0, 12.0, 2.75, "Del")], "g")]
    r3 = [(1.75, [mid("Ctrl", 2.2, 1.75 * U)], "g"), *((1, letter(a, b)) for a, b in zip("ASDFGHJKL", "ちとしはきくまのり", strict=True)), (1, pair(":", ";", "", "れ")), (1, pair('"', "'", "", "け")), (1, pair("~", "`", "」", "む"))]
    z = [letter(a, b, c) for a, b, c in zip("ZXCVBNM", "つさそひこみも", ["っ"] + [""] * 6, strict=True)]
    r4 = [(2.25, [shift_mark(2.25 * U)], "g"), *((1, i) for i in z), (1, pair("<", ",", "、", "ね")), (1, pair(">", ".", "。", "る")), (1, pair("?", "/", "・", "め")), (1, [sign(2.0, 5.5, "_"), kana(7.4, 12.3, 3.7, "ろ")]), (2.25, [shift_mark(2.25 * U)], "g")]
    r5 = [(1.25, [mid("Alt", 2.2, 1.25 * U)], "g"), (1, [mid("かな\n英数", 2.5, U, 6.2, KANA)], "g"), (1, [mid("Caps", 2.2)], "g"), (1.25, [mid("無変換", 2.4, 1.25 * U, 6.4, KANA)]), (4.5, []), (1.25, [mid("変換", 2.4, 1.25 * U, 6.4, KANA)]),
          *((1, [way(v)], "g") for v in "ldur"), (1.25, [mid("実行", 2.4, 1.25 * U, 7.6, KANA)], "g")]  # fmt: skip
    for i, r in enumerate((r1, r2, r3, r4, r5)):
        ks += kb.row(MX, MY + i * U, r, row=(1, 2, 2, 3, 3)[i])[0]
    return ks


def power_key():
    k = 24
    im = art.Image.new("RGB", (14 * k, 14 * k), (218, 216, 206))
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(("POWER", "ON")):
        d.text((7 * k, (6.8 + 3.5 * i) * k), t, font=art.font(LATIN + ":medium", 3.2 * k), fill=INK, anchor="ms")
    return im


def fine_grain(a):
    """The shared grain at a third of its size: the photos show a fine, even surface."""
    d = f"{a}/nws_grain"
    os.makedirs(d, exist_ok=True)
    art.grain(d)
    for n in ("grain_n", "grain_r"):
        im = art.Image.open(f"{d}/{n}.png").convert("RGB")
        big = art.Image.new("RGB", (im.width * 3, im.height * 3))
        for i in range(9):
            big.paste(im, (i % 3 * im.width, i // 3 * im.height))
        big.resize((1024, 1024), art.Image.LANCZOS).save(f"{d}/{n}.png")


def artwork(a):
    import keyboard as kb
    import ports

    fine_grain(a)

    out = {}
    dt = art.Atlas(2048, 1024, pad=6)
    pt = art.Atlas(2048, 2048, bg=(60, 60, 60, 255), pad=6)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("news", news(230, LIGHT))
    put("speaker", speaker())
    put("k_enter", enter())
    for n, t in (("contrast", contrast()), ("bright", bright()), ("latch", latch_mark()), ("cross", cross())):
        put(n, t)
    put("sony", sony(110, (190, 188, 176)))
    for t in ("ON", "DISK", "NETWORK", "MOUSE", "PHONES", "LINE IN", "MIC", "PLUG IN POWER", "MIC ATT", "INPUT SELECT"):
        put("t_" + t.lower().replace(" ", "_"), art.text(t, LATIN + ":medium", 100, LIGHT, 4))
    put("t_model", art.text("NET WORK STATION NWS-3260", LATIN + ":medium", 60, LIGHT, 4))
    put("s_att", switch_print("0dB", "–20dB"))
    put("s_sel", switch_print("ST", "MONO"))
    for i in range(12):
        put(f"pf{i}", art.text(f"PF{i + 1}", LATIN, 60, (30, 30, 30), 3))
    dt.im.save(f"{a}/nws_decals.png")

    put("type", type_label(), pt)
    put("care", care_label(), pt)
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)), pt)
    put("da15", ports.face_art(25.6, 8.7, ports.rows(15)), pt)
    put("de9", ports.face_art(17.3, 8.7, ports.rows(9)), pt)
    put("md", ports.minidin_art(9.6, 8), pt)
    put("power", power_key(), pt)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/nws_plates.png")
    out["keys"] = kb.legends(layout(), f"{a}/nws_keys.png", INK, LATIN + ":medium", TOP, 13.0, (4096, 1024))
    return out
