"""Printed matter of the Honeywell VIP7201: word mark, panel signs, rear labels, port words, key legends.

Everything is drawn. The word mark is redrawn from the print on the title page of Honeywell's own manual
CP91 (400 dpi scan) and checked against the badge, the raised letters on the back and the rating plate.
"""

import math

import art
import keyboard as kb

U = kb.U
TOPCUT = (6.0, 5.4)
CREAM, BLACK, DARK, INK = (236, 233, 222), (22, 22, 24), (82, 82, 84), (34, 34, 38)
TONES = {"a": ((203, 201, 192), INK), "b": (DARK, (232, 230, 220)), "c": ((27, 27, 29), (232, 230, 220))}
HELV, BOLD, NARROW, MEDIUM = "Helvetica", "Helvetica:bold", "Helvetica Neue:style=Condensed Bold", "Helvetica Neue:style=Medium"


# --- the word mark: capitals 100 high, x from the left of the H, y up from the base line -------------


def _ell(cx, cy, rx, ry, a, b, n, p=2.0):
    """Arc of a superellipse, degrees anticlockwise."""
    out = []
    for i in range(n + 1):
        t = math.radians(a + (b - a) * i / n)
        c, s = math.cos(t), math.sin(t)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / p), c), cy + ry * math.copysign(abs(s) ** (2 / p), s)))
    return out


def _soft(pts, r=4.5, n=3):
    """Every corner of a polygon rounded by up to r."""
    out = []
    for i, (x, y) in enumerate(pts):
        ends = []
        for qx, qy in (pts[i - 1], pts[(i + 1) % len(pts)]):
            d = math.hypot(qx - x, qy - y)
            k = min(r, d * 0.45) / d
            ends.append((x + (qx - x) * k, y + (qy - y) * k))
        (ax, ay), (bx, by) = ends
        for j in range(n + 1):
            t = j / n
            out.append(((1 - t) ** 2 * ax + 2 * t * (1 - t) * x + t * t * bx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * y + t * t * by))
    return out


def _e(x):
    bowl = _ell(x + 39.5, 33.5, 39.5, 34.8, 3, 300, 26)
    tail = [(x + 64, 5), (x + 73, 11.5), (x + 72, 14.5), (x + 68, 14.5), (x + 58, 7.5), (x + 47, 5.2)]
    inner = [(x + 38, 5.5), (x + 32, 10), (x + 29, 18), (x + 29.5, 25), (x + 33, 28.5), (x + 74, 28.8), (x + 78, 31)]
    eye = [(x + 34, 35.2), (x + 46, 35.2), (x + 50, 38.5), (x + 51, 47), (x + 49, 55), (x + 45, 59), (x + 40, 60.3), (x + 35, 58.5),
           (x + 31, 53), (x + 29, 46), (x + 30, 39)]  # fmt: skip
    return [bowl + tail + inner, eye]


def _l(x):
    return [_soft([(x, 0), (x + 27, 0), (x + 27, 99), (x, 99)])]


WORD = [
    [_soft([(0, 0), (34, 0), (35.5, 49.5), (59.5, 49.5), (59.5, 0), (95.5, 0), (96, 99.5), (60, 99.5), (59, 60), (36, 60), (35.5, 99.5), (1, 99.5)])],
    [_ell(150, 34, 40, 34.6, 0, 351, 39), _ell(149.8, 34.3, 11.7, 28.2, 0, 345, 23, 2.4)],
    [_soft([(201.5, 0), (230.5, 0), (231.5, 44)], 4.5)[:-4] + [(231.5, 42), (233.5, 49), (238, 53.5), (244, 55), (249, 53), (251.5, 48), (252, 40)]
     + _soft([(252, 40), (253, 0), (282, 0), (283, 40)], 4.5)[4:-4]
     + [(282.8, 44), (280.5, 55), (275.5, 63), (267, 67.6), (256, 68.6), (246, 67), (235.5, 63), (231, 66), (227, 67.3), (207, 67.3), (202.5, 65.5), (201.5, 60)]],
    _e(294),
    [[(374.5, 63.5), (376, 65.8), (379, 66.6), (402, 66.6), (406.5, 64.5), (409.5, 60), (420.5, 38), (423.5, 35), (426.5, 36.5), (429, 41), (439.5, 62),
      (442.5, 65.8), (447, 66.2), (449.8, 64), (449, 59), (424, 5), (412, -18), (405, -26), (395, -29.2), (383, -28), (375.5, -23), (373, -16), (374.5, -8.5),
      (379, -5), (386, -4.4), (392, -7), (396, -13), (398.5, -17), (401.5, -17), (405.5, -12), (409, -4), (408.5, 1), (405, 8), (386, 42), (380, 54)]],
    [[(453, 64), (455, 66), (459, 66.6), (479, 66.6), (483, 64.5), (486, 59.5), (491, 43), (495.5, 32), (498, 30.6), (500.5, 33), (504, 43), (509, 60),
      (511.5, 65), (516, 66.8), (531, 66.8), (535.5, 64), (538, 57), (543.5, 38), (546.5, 31), (549, 30.6), (551.5, 34), (556, 52), (560, 62), (563.5, 66),
      (567.5, 65.8), (569.5, 62.5), (568, 56), (557, 27), (551, 6), (547.5, 1), (542, -0.6), (531, -0.4), (526.5, 2), (523, 10), (514.5, 34), (511.5, 36),
      (508.5, 33), (501.5, 9), (498, 1.5), (493, -0.4), (480, -0.4), (475.5, 2), (472, 10), (456.5, 52)]],
    _e(572),
    _l(658.5),
    _l(699.5),
]  # fmt: skip
WORD_W = 727.0
TALL = 1.09  # the plates and the back carry the mark this much taller for its width than the title page


def _smooth(pts):
    """Two rounds of corner cutting, for the print; the raised letters keep the plain outline."""
    for _ in range(2):
        pts = [((3 * a + c) / 4, (3 * b + d) / 4) if k == 0 else ((a + 3 * c) / 4, (b + 3 * d) / 4)
               for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1], strict=True) for k in (0, 1)]  # fmt: skip
    return pts


def wordmark(h, color):
    """The mark with capitals h px high, tight at the sides; 0.32 h of room below for the y."""
    ss = 4
    k = h * ss / 100
    im = art.Image.new("L", (round(WORD_W * k / TALL) + 8, round(133 * k)), 0)
    d = art.ImageDraw.Draw(im)
    for i, letter in enumerate(WORD):
        outer, *holes = [_smooth(p) for p in letter] if 2 <= i <= 6 else letter
        for pts, v in ((outer, 255), *((q, 0) for q in holes)):
            d.polygon([(4 + x * k / TALL, (101 - y) * k) for x, y in pts], fill=v)
    im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


# --- helpers ------------------------------------------------------------------------------------------


def canvas(w, h, ppm, bg=(0, 0, 0, 0)):
    im = art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), bg)
    return im, art.ImageDraw.Draw(im)


def say(d, ppm, x, y, s, cap, color, spec=HELV, anchor="ls", im=None, squeeze=1.0):
    """One line with its base line at (x, y) mm, capitals `cap` mm high."""
    f = art.font(spec, cap * ppm / 0.717)
    if squeeze == 1.0 or im is None:
        d.text((x * ppm, y * ppm), s, font=f, fill=color, anchor=anchor)
        return
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    pic = art.Image.new("RGBA", (x1 - x0 + 4, y1 - y0 + 4), (*color[:3], 0))
    art.ImageDraw.Draw(pic).text((2 - x0, 2 - y0), s, font=f, fill=color, anchor="ls")
    pic = pic.resize((max(1, round(pic.width * squeeze)), pic.height), art.Image.LANCZOS)
    dx = {"l": 0, "m": pic.width / 2, "r": pic.width}[anchor[0]]
    im.alpha_composite(pic, (round(x * ppm - dx), round(y * ppm + y0 - 2)))


# --- front --------------------------------------------------------------------------------------------


def signs(ppm=24):
    """Filled and open dot over the switch: 12 x 4 mm."""
    im, d = canvas(12, 4, ppm)
    for x, full in ((1.95, True), (10.05, False)):
        d.ellipse([(x - 1.5) * ppm, 0.5 * ppm, (x + 1.5) * ppm, 3.5 * ppm], fill=(*CREAM, 255))
        if not full:
            d.ellipse([(x - 0.85) * ppm, 1.15 * ppm, (x + 0.85) * ppm, 2.85 * ppm], fill=(*BLACK, 255))
    return im


def sun(ppm=24):
    """Brightness: a ring with eight stubby rays, 5.4 mm."""
    im, d = canvas(5.4, 5.4, ppm)
    c = 2.7
    for i in range(8):
        a = math.radians(45 * i + 8)
        d.line([((c + r * math.cos(a)) * ppm, (c + r * math.sin(a)) * ppm) for r in (1.2, 2.5)], fill=(*CREAM, 255), width=round(0.62 * ppm))
    d.ellipse([(c - 1.65) * ppm] * 2 + [(c + 1.65) * ppm] * 2, fill=(*CREAM, 255))
    d.ellipse([(c - 0.95) * ppm] * 2 + [(c + 0.95) * ppm] * 2, fill=(*BLACK, 255))
    return im


# --- rear ---------------------------------------------------------------------------------------------


def rating(ppm=20):
    """68 x 22.5 mm: the plate with VIP 7201; no serial number anywhere."""
    w, h = 68.0, 22.5
    im, d = canvas(w, h, ppm)
    ink, paper = (30, 30, 32, 255), (231, 228, 220, 255)
    d.rounded_rectangle((0, 0, w * ppm - 1, h * ppm - 1), 1.6 * ppm, fill=paper)

    def bar(x0, y0, x1, y1):
        d.rectangle((x0 * ppm, y0 * ppm, x1 * ppm, y1 * ppm), fill=ink)

    bar(1.0, 1.1, 52.6, 5.2)
    mark = wordmark(round(3.0 * ppm), paper[:3])
    im.alpha_composite(mark, (round(26.6 * ppm - mark.width / 2), round(1.45 * ppm)))
    for y0, y1, x1 in ((5.2, 5.45, 52.6), (9.35, 9.8, 39.6), (14.0, 14.45, 52.6), (10.9, 11.3, 52.6)):
        bar(1.0 if y0 != 10.9 else 39.6, y0, x1, y1)
    bar(39.2, 5.2, 39.7, 14.2)
    bar(52.3, 5.2, 52.6, 17)
    bar(1.0, 16.5, 52.6, 21.7)
    for x, y, s, c, a in ((1.3, 8.3, "INDEX NO.", 1.55, "ls"), (18.8, 8.6, "VIP 7201", 2.1, "ls"), (1.3, 12.9, "TI NO.", 1.55, "ls"),
                          (9.8, 13.1, "03850 112 002", 2.05, "ls"), (52.0, 7.6, "WIRES", 1.5, "rs"), (44.2, 10.2, "2", 1.4, "ls"), (52.0, 10.2, "+G", 1.4, "rs"),
                          (43.4, 13.4, "60", 1.5, "ls"), (52.0, 13.4, "HZ", 1.5, "rs"), (4.8, 16.2, "1.5 AMPS", 1.4, "ls"),
                          (26.6, 16.2, "115 VOLTS", 1.4, "ls"), (44.4, 16.2, "1", 1.4, "ls")):  # fmt: skip
        say(d, ppm, x, y, s, c, ink, MEDIUM if s[0] in "V0" else HELV, a)
    d.ellipse((50.0 * ppm, 14.8 * ppm, 51.3 * ppm, 16.1 * ppm), outline=ink, width=round(0.2 * ppm))
    d.line((49.8 * ppm, 16.4 * ppm, 51.5 * ppm, 14.5 * ppm), fill=ink, width=round(0.2 * ppm))
    say(d, ppm, 26.8, 18.0, "MANUFACTURED IN TAIWAN R.O.C. FOR", 1.0, paper, BOLD, "ms", im, 1.05)
    say(d, ppm, 26.8, 20.0, "HONEYWELL INFORMATION SYSTEMS INC.", 1.45, paper, BOLD, "ms", im, 1.1)
    say(d, ppm, 26.8, 21.4, "LAWRENCE, MA. U.S.A.", 0.95, paper, BOLD, "ms")
    # approval marks
    say(d, ppm, 61.0, 1.9, "LR 57410", 1.0, ink, HELV, "ms", im, 0.8)
    cx, cy, r = 61.0, 6.0, 3.1
    d.arc([(cx - r) * ppm, (cy - r) * ppm, (cx + r) * ppm, (cy + r) * ppm], 38, 322, fill=ink, width=round(1.0 * ppm))
    say(d, ppm, cx + 0.3, cy + 1.2, "SA", 2.4, ink, BOLD, "ms", im, 0.95)
    say(d, ppm, 61.0, 11.9, "EDP EQUIP 2017", 1.0, ink, HELV, "ms", im, 0.8)
    cy, r = 16.2, 3.3
    d.ellipse([(cx - r) * ppm, (cy - r) * ppm, (cx + r) * ppm, (cy + r) * ppm], outline=ink, width=round(0.18 * ppm))
    say(d, ppm, cx - 1.1, cy + 0.6, "U", 2.6, ink, BOLD, "ms", im, 0.8)
    say(d, ppm, cx + 1.0, cy + 2.1, "L", 2.6, ink, BOLD, "ms", im, 0.8)
    say(d, ppm, cx, 21.0, "LISTED", 0.95, ink, HELV, "ms", im, 0.85)
    return im


def warning(ppm=12):
    """97 x 22.5 mm, black. Read in the photos: ...CONNECT SUPPLY / ...UE, DEBRANCHEZ / ...LE COUVERCLE."""
    w, h = 97.0, 22.5
    im, d = canvas(w, h, ppm)
    pale = (232, 220, 180, 255)
    d.rounded_rectangle((-9 * ppm, 0, w * ppm - 1, h * ppm - 1), 4.0 * ppm, fill=(28, 27, 26, 255))
    d.rectangle((0, 11.4 * ppm, w * ppm, 11.75 * ppm), fill=pale)
    for y, head, lines in ((3.9, "WARNING:", (6.6,)), (15.0, "AVERTISSEMENT:", (16.3, 20.3))):
        del y
        tall = 11.4 if head == "WARNING:" else 22.5
        top = tall - 11.0
        d.rectangle((1.2 * ppm, (top + 1.2) * ppm, 24.0 * ppm, (tall - 1.2) * ppm), outline=pale, width=round(0.25 * ppm))
        say(d, ppm, 12.6, top + 6.7, head, 2.3 if len(head) < 9 else 2.0, pale, BOLD, "ms", im, 0.72)
        said = ("BEFORE REMOVING COVER, DISCONNECT SUPPLY",) if len(lines) == 1 else ("RISQUE DE CHOC ELECTRIQUE, DEBRANCHEZ", "AVANT D'ENLEVER LE COUVERCLE.")
        for yy, s in zip(lines, said, strict=True):
            say(d, ppm, 92.5, yy, s, 2.55, pale, BOLD, "rs", im, 0.62)
    return im


def fcc(ppm=14):
    """88 x 9 mm: the notice printed in the manual CP91, set as on the sticker (three line ends are legible)."""
    w, h = 88.0, 9.0
    im, d = canvas(w, h, ppm)
    d.rounded_rectangle((0, 0, w * ppm - 1, h * ppm - 1), 0.8 * ppm, fill=(229, 224, 204, 255))
    for i, s in enumerate(("Warning: This equipment has been tested and found to comply with the limits for a Class A com-",
                           "puting device. Operation in a residential area may cause unacceptable",
                           "interference, which the user must correct at his own expense by whatever steps are")):  # fmt: skip
        f = 82.0 * ppm / art.font(HELV, 1.35 * ppm / 0.717).getlength(s)
        say(d, ppm, 86.0, 2.5 + 2.35 * i, s, 1.35, (62, 60, 58, 255), HELV, "rs", im, min(f, 1.05))
    return im


def serial(ppm=16):
    """66 x 10 mm: the word only, the number is left out on purpose."""
    im, d = canvas(66, 10, ppm)
    d.rounded_rectangle((0, 0, 66 * ppm - 1, 10 * ppm - 1), 1.2 * ppm, fill=(231, 227, 212, 255))
    f = art.font("Helvetica:italic", 5.2 * ppm)
    d.text((8 * ppm, 7.2 * ppm), "serial", font=f, fill=(40, 40, 42, 255), anchor="ls")
    return im


def raised(s, cap=4.2, ppm=22):
    """Letters standing up from the moulding in its own colour: a lit and a shaded edge."""
    f = art.font(HELV, cap * ppm / 0.717)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    im = art.Image.new("RGBA", (x1 - x0 + 16, y1 - y0 + 16), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for dx, dy, c in ((4, 4, (104, 98, 86, 215)), (-3, -3, (250, 248, 240, 220)), (0, 0, (214, 209, 196, 255))):
        d.text((8 - x0 + dx, 8 - y0 + dy), s, font=f, fill=c, anchor="ls")
    return im


def sockets(ppm=20):
    """Face of a 25-way socket, 38.6 x 8 mm: thirteen holes over twelve."""
    w, h = 38.6, 8.0
    im, d = canvas(w, h, ppm)
    for n, y, x0 in ((13, 2.58, 0.0), (12, 5.42, 0.5)):
        for i in range(n):
            x = w / 2 + (i - (13 - 1) / 2 + x0) * 2.77
            for r, c in ((0.92, (64, 63, 60, 255)), (0.62, (4, 4, 4, 255))):
                d.ellipse([(x - r) * ppm, (y - r) * ppm, (x + r) * ppm, (y + r) * ppm], fill=c)
    return im


# Bottom plate, slots 2.6 x 16 mm in rows: name -> (x to the viewer's right, y of the first row, columns, column pitch, rows)
VENTS = {"vent_mid": (-70.0, 302.0, 12, 4.75, 7), "vent_left": (-126.0, 271.0, 10, 4.7, 6), "vent_right": (30.0, 210.0, 23, 5.3, 5)}
ROWS = 34.3


def vent(cols, pitch, rows, ppm=3):
    """One block of ventilation slots."""
    w, h = cols * pitch, rows * ROWS - ROWS + 18
    im, d = canvas(w, h, ppm)
    for j in range(rows):
        for i in range(cols):
            x, y = (i + 0.5) * pitch, 9 + j * ROWS
            d.rounded_rectangle([(x - 1.3) * ppm, (y - 8) * ppm, (x + 1.3) * ppm, (y + 8) * ppm], 1.2 * ppm, fill=(12, 12, 12, 255))
    return im


def cross(ppm=20):
    im, d = canvas(4, 4, ppm)
    for a, b in (((0.6, 2), (3.4, 2)), ((2, 0.6), (2, 3.4))):
        d.line([a[0] * ppm, a[1] * ppm, b[0] * ppm, b[1] * ppm], fill=(25, 22, 16, 255), width=round(0.6 * ppm))
    return im


# --- keys: Figure 3-1 of the manual CP92, 92 keys ------------------------------------------------------


def layout():
    """[(x, row, width, height, legend, tone)] in key pitches; legend lines split by newline."""
    out = []

    def run(row, x, spec):
        for w, s, tone in spec:
            out.append((x, row, w, 1, s, tone))
            x += w

    run(0, 0, [(2, "SET UP", "b"), *((1, f"F{i}", "b") for i in range(1, 8)), (1, "", "b"), (1, "<up>", "b"), (1, "<down>", "b"),
               (1, "<left>", "b"), (1, "<right>", "b"), (1.5, "HOME", "b")])  # fmt: skip
    shifted = ["!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "_\n-", "+\n=", "~\n`"]
    run(1, 0, [(1, "ESC", "b"), *((1, s, "a") for s in shifted), (1.5, "BACK\nSPACE", "b")])
    run(2, 0, [(1.5, "<tab>", "b"), *((1, c, "a") for c in "QWERTYUIOP"), (1, "]\n[", "a"), (1, "\u00a6\n\\", "a"), (1, "", "b"), (1, "BREAK", "b")])
    run(3, 0, [(1.75, "CAP\nLOCK", "b"), *((1, c, "a") for c in "ASDFGHJKL"), (1, ":\n;", "a"), (1, "\"\n'", "a"), (1, "}\n{", "a"), (1.75, "RETURN", "b")])
    run(4, 0.5, [(1.75, "SHIFT", "b"), *((1, c, "a") for c in "ZXCVBNM"), (1, "<\n,", "a"), (1, ">\n.", "a"), (1, "?\n/", "a"), (1.75, "SHIFT", "b"), (1, "LINE\nFEED", "b")])
    run(5, 2.25, [(1, "CTRL", "b"), (8, "", "a"), (1, "SAVE", "b")])
    run(0, 16, [(1, "INSERT", "b"), (1, "DELETE", "b"), (1, "EOP\nEOL", "b"), (1, "CLEAR\n<skip>", "b")])
    for r, s in enumerate(("789", "456", "123"), 1):
        run(r, 16, [(1, c, "c") for c in s])
    run(1, 19, [(1, "_", "b")])
    run(2, 19, [(1, ",", "b")])
    out.append((19, 3, 1, 2, "X\nM\nI\nT", "b"))
    run(4, 16, [(2, "<zero>", "c"), (1, ".", "c")])
    return out


def _arrow(d, x0, y0, x1, y1, ink, k, bar=False):
    """Line arrow with a slim head, as printed; `bar` closes it like a tab stop."""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    d.line([x0 * k, y0 * k, (x1 - ux) * k, (y1 - uy) * k], fill=ink, width=round(0.36 * k))
    a, b = 2.0, 0.62
    d.polygon([(p * k, q * k) for p, q in ((x1, y1), (x1 - ux * a - uy * b, y1 - uy * a + ux * b), (x1 - ux * a + uy * b, y1 - uy * a - ux * b))], fill=ink)
    if bar:
        d.line([(x1 - uy * 1.2) * k, (y1 - ux * 1.2) * k, (x1 + uy * 1.2) * k, (y1 + ux * 1.2) * k], fill=ink, width=round(0.36 * k))


def keytop(w, h, s, tone, ppm):
    ss = 3
    k = ppm * ss
    bg, ink = TONES[tone]
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    arrows = {"<up>": (0, 3, 0, -3), "<down>": (0, -3, 0, 3), "<left>": (3, 0, -3, 0), "<right>": (-3, 0, 3, 0)}
    if s in arrows:
        a = arrows[s]
        _arrow(d, cx + a[0], cy + a[1], cx + a[2], cy + a[3], ink, k)
    elif s == "<tab>":
        _arrow(d, cx + 4.2, cy - 1.8, cx - 4.2, cy - 1.8, ink, k, True)
        _arrow(d, cx - 4.2, cy + 1.8, cx + 4.2, cy + 1.8, ink, k, True)
    elif s == "<zero>":
        d.text((cx * k, (cy + 1.4) * k), "0", font=art.font(BOLD, 2.8 * k / 0.717), fill=ink, anchor="ms")
        d.line([(cx - 1.3) * k, (cy + 1.7) * k, (cx + 1.3) * k, (cy - 1.7) * k], fill=ink, width=round(0.4 * k))
    elif s:
        lines = s.split("\n")
        words = max(len(q) for q in lines if q[0] != "<" or len(q) == 1) > 1
        cap = 2.1 if words else 3.0 if len(lines) == 1 else 2.5
        step = 3.5 if words else 4.9 if len(lines) == 2 else 5.4
        y = cy + cap / 2 - step * (len(lines) - 1) / 2
        for q in lines:
            if q == "<skip>":
                _arrow(d, cx - 3.6, y - cap / 2, cx + 3.6, y - cap / 2, ink, k, True)
            else:
                f = art.font(BOLD, cap * k / 0.717)
                wide = f.getlength(q)
                room = (w - 1.0) * k
                if wide > room:  # long words are set narrower, not smaller
                    pic = art.Image.new("L", (round(wide), round(cap * k * 1.5)), 0)
                    art.ImageDraw.Draw(pic).text((0, cap * k * 1.2), q, font=f, fill=255, anchor="ls")
                    pic = pic.resize((round(room), pic.height), art.Image.LANCZOS)
                    im.paste(art.Image.new("RGB", pic.size, ink), (round(cx * k - pic.width / 2), round((y - cap * 1.2) * k)), pic)
                else:
                    d.text((cx * k, y * k), q, font=f, fill=ink, anchor="ms")
            y += step
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def keytops(a, ppm=8.4):
    at = art.Atlas(2048, 1024, bg=(*TONES["a"][0], 255), pad=3)
    flat = {}
    for t, (bg, _) in TONES.items():
        r = at.add(art.Image.new("RGB", (14, 14), bg))
        flat[t] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    rects = []
    for _x, _r, w, h, s, tone in layout():
        if not s:
            rects.append(flat[tone])
            continue
        r = at.add(keytop(w * U - TOPCUT[0], h * U - TOPCUT[1], s, tone, ppm))
        e = (2 / at.im.width, 2 / at.im.height)  # keep clear of the neighbours when the picture is made smaller
        rects.append((r[0] + e[0], r[1] + e[1], r[2] - e[0], r[3] - e[1]))
    at.im.convert("RGB").save(f"{a}/dps8_keys.png")
    return {"flat": flat, "rects": rects}


def artwork(a):
    at = art.Atlas(2048, 2048)
    out = {}
    pics = {"rating": rating(), "warning": warning(), "fcc": fcc(), "serial": serial(), "badge": wordmark(150, CREAM),
            "signs": signs(), "sun": sun(), "main": raised("MAIN"), "aux": raised("AUX"), "kb": raised("KB"), "sockets": sockets(), "cross": cross()}  # fmt: skip
    pics |= {n: vent(*v[2:]) for n, v in VENTS.items()}
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/dps8_decals.png")
    out["keys"] = keytops(a)
    return out
