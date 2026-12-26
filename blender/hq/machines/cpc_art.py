"""Printed matter for the Amstrad CPC 6128 set (Pillow only): plates, labels, raised legends, keytops.

Everything is drawn. The AMSTRAD letters are traced from the cover of the service manual; the rest
follows the photos named in cpc.sources.md. All sizes in millimetres.
"""

import math

import art
from machines.a500_art import fit, pressed

WHITE, SLATE, BLACK = (226, 228, 226), (44, 49, 58), (17, 18, 20)
CAP, INK = (198, 196, 185), (38, 40, 46)
RED, GREEN, BLUE = (196, 38, 52), (30, 142, 62), (30, 92, 172)
SQUEEZE = "Helvetica Neue:style=Condensed Black"  # drawn leaning, see `lean`
SANS, BOLD, THIN = "Helvetica Neue:medium", "Helvetica Neue:bold", "Helvetica Neue:regular"
KPPM = 9.0
SWATCH = {"void": "#050506", "socket": "#1b1c1e", "gold": "#b8a878", "pcb": "#4c4a33", "red": "#5e2a38", "lamp": "#6b2531", "cable": "#3b3f44",
          "groove": "#141517", "slot": "#1b1c1f", "rubber": "#26272a", "brass": "#a98048", "chrome": "#a9abac", "plug": "#2a2d31"}  # fmt: skip

# --- the word mark: (x, y, corner radius) in the units of the scan, 1523 x 486 ------

_A = [(90, 43, 0), (185, 43, 0), (260, 528, 0), (180, 528, 0), (165, 432, 0), (122, 432, 0), (110, 528, 0), (37, 528, 0)]
_A_HOLE = [(141, 230, 0), (158, 373, 0), (127, 373, 0)]
LETTERS = [
    (_A, [_A_HOLE]),
    ([(270, 42, 0), (360, 42, 0), (398, 300, 0), (440, 42, 0), (530, 42, 0), (530, 528, 0), (448, 528, 0), (453, 312, 0), (418, 528, 0),
      (385, 528, 0), (346, 312, 0), (348, 528, 0), (270, 528, 0)], []),
    ([(556, 42, 45), (742, 42, 45), (742, 198, 0), (665, 198, 6), (665, 113, 17), (632, 113, 17), (632, 205, 20), (742, 315, 30),
      (742, 528, 45), (556, 528, 45), (556, 358, 0), (636, 358, 0), (636, 460, 16), (667, 460, 16), (667, 340, 20), (556, 228, 30)], []),
    ([(748, 42, 0), (916, 42, 0), (916, 110, 0), (874, 110, 0), (874, 527, 0), (790, 527, 0), (790, 110, 0), (748, 110, 0)], []),
    ([(928, 42, 0), (1120, 42, 45), (1120, 268, 26), (1078, 284, 0), (1120, 300, 26), (1120, 528, 0), (1044, 528, 0), (1044, 322, 24),
      (1004, 322, 0), (1004, 528, 0), (928, 528, 0)], [[(1004, 105, 0), (1048, 105, 22), (1048, 260, 22), (1004, 260, 0)]]),
    ([(x + 1096, y, r) for x, y, r in _A], [[(x + 1096, y - 4, r) for x, y, r in _A_HOLE]]),
    ([(1361, 42, 0), (1556, 42, 45), (1554, 528, 45), (1360, 528, 0)], [[(1437, 105, 0), (1479, 105, 16), (1479, 458, 16), (1434, 458, 0)]]),
]  # fmt: skip


def _round(poly, n=8):
    out = []
    for i, (x, y, r) in enumerate(poly):
        if not r:
            out.append((x, y))
            continue
        (ax, ay, _), (bx, by, _) = poly[i - 1], poly[(i + 1) % len(poly)]
        da, db = math.dist((x, y), (ax, ay)), math.dist((x, y), (bx, by))
        p = (x + (ax - x) * min(r / da, 0.5), y + (ay - y) * min(r / da, 0.5))
        q = (x + (bx - x) * min(r / db, 0.5), y + (by - y) * min(r / db, 0.5))
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * p[j] + 2 * t * (1 - t) * (x, y)[j] + t * t * q[j] for j in (0, 1)))
    return out


def amstrad(d, x, y, w, ink, paper, line=0.0):
    """The word mark w wide, its upper left corner at x, y (pixels). `line` draws outlines that thick instead."""
    s = w / 1520

    def put(poly):
        return [(x + (a - 37) * s, y + (b - 42) * s) for a, b in _round(poly)]

    for body, holes in LETTERS:
        for poly, fill in ((body, ink), *((h, paper) for h in holes)):
            p = put(poly)
            if line:
                d.line([*p, p[0], p[1]], fill=ink, width=max(1, round(line)), joint="curve")
            else:
                d.polygon(p, fill=fill)


def sheet(w, h, bg, k, ss=2):
    im = art.Image.new("RGB", (round(w * k) * ss, round(h * k) * ss), bg)
    return im, art.ImageDraw.Draw(im), k * ss


def done(im, ss=2):
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS).convert("RGBA")


def fitted(im, x, base, w, s, spec, cap, ink, k):
    """Text squeezed to w mm between its outer edges, capitals `cap` high, standing on `base`; w None keeps the font's width."""
    f = art.font(spec, cap / 0.72 * k)
    cy0, cy1 = f.getbbox("H", anchor="ls")[1::2]
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    mask = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(mask).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
    v = cap * k / (cy1 - cy0)
    wide = mask.width if w is None else w * k
    mask = mask.resize((max(1, round(wide)), max(1, round(mask.height * v))), art.Image.LANCZOS)
    im.paste(ink, (round(x * k), round(base * k + y0 * v)), mask)
    return wide / k


def lean(im, x, base, w, s, cap, ink, k, slant=0.21):
    """The heavy square-shouldered italic of the plates: condensed black letters, sheared, w mm wide between their outer edges."""
    f = art.font(SQUEEZE, 400)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    pad = 120
    big = art.Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 8), 0)
    art.ImageDraw.Draw(big).text((pad - x0, 4 - y0), s, font=f, fill=255, anchor="ls")
    base_y = 4 - y0
    big = big.transform(big.size, art.Image.AFFINE, (1, slant, -slant * base_y, 0, 1, 0), art.Image.BICUBIC)
    a, _, b, _ = big.getbbox()
    big = big.crop((a, 0, b, big.height))
    v = cap * k / -f.getbbox("H", anchor="ls")[1]
    big = big.resize((round(w * k), round(big.height * v)), art.Image.LANCZOS)
    im.paste(ink, (round(x * k), round(base * k - base_y * v)), big)


def name_plate():
    im, d, k = sheet(121, 13.2, SLATE, 16)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(24, 26, 30), width=round(0.35 * k))
    amstrad(d, 2.7 * k, 2.2 * k, 29.2 * k, WHITE, SLATE)
    for s, x0, x1 in (("128k", 35.6, 47.7), ("Colour", 50.3, 67.4), ("Personal", 69.3, 90.9), ("Computer", 93.0, 117.4)):
        lean(im, x0, 10.5, x1 - x0, s, 5.0, WHITE, k)
    return done(im)


def colour_plate():
    im, d, k = sheet(35, 13, SLATE, 16)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(24, 26, 30), width=round(0.3 * k))
    for x, c in ((2.6, RED), (7.3, GREEN), (12.4, BLUE)):
        d.polygon([(a * k, b * k) for a, b in ((x, 10.3), (x + 4.6, 3.4), (x + 8.3, 3.4), (x + 3.6, 10.3))], fill=c)
    fitted(im, 27.2, 6.1, 4.9, "ON", SANS, 2.6, WHITE, k)
    d.rectangle((26.1 * k, 6.6 * k, 33.0 * k, 10.2 * k), fill=(30, 8, 12))
    return done(im)


KEYNUM = [
    [(1, n) for n in (66, 64, 65, 57, 56, 49, 48, 41, 40, 33, 32, 25, 24, 16, 79, 10, 11, 3)],
    [(1.5, 68), *((1, n) for n in (67, 59, 58, 50, 51, 43, 42, 35, 34, 27, 26, 17)), (1.5, 18), *((1, n) for n in (20, 12, 4))],
    [(1.75, 70), *((1, n) for n in (69, 60, 61, 53, 52, 44, 45, 37, 36, 29, 28, 19)), (1.25, None), *((1, n) for n in (13, 14, 5))],
    [(2.25, 21), *((1, n) for n in (71, 63, 62, 55, 54, 46, 38, 39, 31, 30, 22)), (1.75, 21), *((1, n) for n in (15, 0, 7))],
    [(2.25, 23), (1.75, 9), (8, 47), (3, 6), *((1, n) for n in (8, 2, 1))],
]
COLOURS = ["BLACK", "BLUE", "BRIGHT BLUE", "RED", "MAGENTA", "MAUVE", "BRIGHT RED", "PURPLE", "BRIGHT MAGENTA", "GREEN", "CYAN", "SKY BLUE",
           "YELLOW", "WHITE", "PASTEL BLUE", "ORANGE", "PINK", "PASTEL MAGENTA", "BRIGHT GREEN", "SEA GREEN", "BRIGHT CYAN", "LIME GREEN",
           "PASTEL GREEN", "PASTEL CYAN", "BRIGHT YELLOW", "PASTEL YELLOW", "BRIGHT WHITE"]  # fmt: skip


def drive_label():
    im, d, k = sheet(95, 139, SLATE, 10)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(24, 26, 30), width=round(0.35 * k))

    def rule(y, c, w=0.75, x0=2.9, x1=91.8):
        d.line((x0 * k, y * k, x1 * k, y * k), fill=c, width=round(w * k))

    lean(im, 53.6, 12.6, 14, "DISC", 5.3, WHITE, k)
    lean(im, 69.0, 12.6, 17.4, "DRIVE", 5.3, WHITE, k)
    rule(17.6, RED, 0.75)
    fitted(im, 33.4, 24.8, 28.6, "KEY NUMBERS", THIN, 3.1, WHITE, k)
    wave = []
    n = 47
    for i in range(n):  # a row of small battlements
        x = 3.2 + i * 87.2 / n
        wave += [(x, 27.8), (x + 0.75, 27.0), (x + 1.15, 27.0), (x + 1.45, 27.8)]
    d.line([(a * k, b * k) for a, b in wave], fill=WHITE, width=round(0.28 * k), joint="curve")
    rule(31.8, WHITE, 0.45)
    x0, y0, u, v = 9.8, 35.1, 75.8 / 18, 20.6 / 5
    ln = round(0.24 * k)
    for r, line in enumerate(KEYNUM):
        x = x0
        for w, num in line:
            box = [x * k, (y0 + r * v) * k, (x + w * u) * k, (y0 + (r + 1) * v) * k]
            if num is not None:
                d.rectangle(box, outline=WHITE, width=ln)
                f = art.font(BOLD, 2.0 * k)
                d.text(((x + w * u / 2) * k, (y0 + (r + 0.5) * v) * k), str(num), font=f, fill=WHITE, anchor="mm")
            x += w * u
    # RETURN fills the end of two rows: take out the line inside it
    xa, xb = x0 + 13.75 * u, x0 + 15 * u
    d.rectangle((xa * k + ln, (y0 + 2 * v) * k - ln, xb * k - ln, (y0 + 2 * v) * k + ln), fill=SLATE)
    d.line((xa * k, (y0 + 2 * v) * k, xa * k, (y0 + 3 * v) * k), fill=WHITE, width=ln)
    d.line((xa * k, (y0 + 3 * v) * k, xb * k, (y0 + 3 * v) * k), fill=WHITE, width=ln)
    rule(58.7, WHITE, 0.45)
    rule(65.8, GREEN, 0.7)
    d.rectangle((7.1 * k, 73.2 * k, 88.2 * k, 116.0 * k), outline=WHITE, width=round(0.45 * k))
    rule(78.9, WHITE, 0.4, 7.1, 88.2)
    fitted(im, 23.0, 77.7, 49.2, "MASTER COLOUR CHART", THIN, 3.0, WHITE, k)
    for x in (34.0, 61.1):
        d.line((x * k, 78.9 * k, x * k, 116 * k), fill=WHITE, width=round(0.4 * k))
    for i, c in enumerate(COLOURS):
        col, r = divmod(i, 9)
        x, y = (8.1, 35.2, 62.2)[col], 82.4 + r * 3.97
        for s, q in ((str(i), 0), (c, (3.0, 3.6, 3.7)[col])):
            f = art.font(THIN, 2.0 / 0.72 * k)
            w = f.getlength(s) / k * 0.8
            fitted(im, x + q, y, w, s, THIN, 2.0, WHITE, k)
    rule(120.5, BLUE, 1.0)
    lean(im, 62.2, 130.9, 24.2, "CPC6128", 5.3, WHITE, k)
    return done(im)


def under_label():
    """Label on the underside. The lines follow the Amstrad pattern; the number is left out."""
    im, d, k = sheet(50, 50, (32, 33, 36), 10)
    amstrad(d, 1.7 * k, 2.2 * k, 29.8 * k, WHITE, (32, 33, 36))
    fitted(im, 32.2, 11.9, 16.8, "CPC 6128", SANS, 2.8, WHITE, k)
    rows = (("128K MICROCOMPUTER", 39.0), ("POWER SUPPLY 5V DC", 37.0), ("1.7 AMP/12V DC 0.4AMP", 40.3), ("DISCONNECT FROM POWER", 45.8), ("SUPPLY WHEN NOT IN USE.", 43.5),
            ("WARNING! LIVE PARTS", 37.5), ("INSIDE, DO NOT REMOVE", 41.5), ("ANY SCREWS.", 24.0), ("made in korea", 24.0))  # fmt: skip
    for i, (s, w) in enumerate(rows):
        fitted(im, 1.6, 15.3 + 3.58 * i, w, s, SANS, 2.4, WHITE, k)
    fitted(im, 1.2, 48.6, 15.8, "SERIAL  NO.", SANS, 2.0, WHITE, k)
    d.rectangle((18 * k, 45.0 * k, 49.2 * k, 48.9 * k), fill=WHITE)
    return done(im)


# --- monitor ------------------------------------------------------------------


def monitor_badge():
    im, d, k = sheet(62, 17, (38, 41, 48), 16)
    amstrad(d, 8.5 * k, 1.4 * k, 45 * k, WHITE, None, 0.42 * k)
    return done(im)


def monitor_type():
    im, d, k = sheet(33, 9, (49, 52, 58), 15)
    grey = (132, 138, 148)
    fitted(im, 2.6, 4.9, 27.8, "CTM 644", SANS, 3.7, grey, k)
    fitted(im, 5.0, 7.9, 23.2, "Colour   Monitor", SANS, 1.8, grey, k)
    return done(im)


def warning():
    im, d, k = sheet(112, 57, (22, 24, 38), 10)
    d.rectangle((20 * k, 2.4 * k, 80.5 * k, 8.0 * k), outline=WHITE, width=round(0.4 * k))
    fitted(im, 21.5, 6.8, 57.5, "WARNING! HIGH VOLTAGE", BOLD, 3.2, WHITE, k)
    rows = (("DISCONNECT FROM MAINS SUPPLY BEFORE", 85), ("REMOVING BACK COVER OR ANY SCREWS.", 84), ("SWITCH OFF WHEN LEFT UNATTENDED.", 77.5),
            ("DISCONNECT FROM MAINS SUPPLY WHEN", 81), ("NOT IN USE.", 23.7), ("WARNING-DANGEROUS VOLTAGE INSIDE.", 76), ("MAINS SUPPLY:245V~50Hz", 53.5),
            ("DC OUTPUT PLUG 5V-1.7AMP", 56), ("DC OUTPUT JACK 12V-0.4AMP", 59.5), ("AMSTRAD CONSUMER ELECTRONICS plc", 76.5), ("MODEL CTM 644-2      made in korea", 69))  # fmt: skip
    for n, (t, w) in enumerate(rows):
        fitted(im, 3.2, 13.6 + n * 3.66, w, t, SANS, 2.3, WHITE, k)
    fitted(im, 31, 55.0, 16.5, "SERIAL  NO.", SANS, 1.9, WHITE, k)
    d.rectangle((50 * k, 51.2 * k, 101.5 * k, 56.0 * k), fill=WHITE)
    d.line([(a * k, b * k) for a, b in ((103.8, 2.6), (99.3, 11.5), (104.0, 10.6), (102.0, 18))], fill=WHITE, width=round(1.0 * k), joint="curve")
    d.polygon([(a * k, b * k) for a, b in ((98.9, 17.2), (104.4, 17.2), (101.4, 21.4))], fill=WHITE)
    for a, w in ((5.6, 0.5), (2.6, 0.5)):
        d.rectangle(((89.5 - a) * k, (34 - a) * k, (89.5 + a) * k, (34 + a) * k), outline=WHITE, width=round(w * k))
    return done(im)


# --- keys ----------------------------------------------------------------------


def key_art(w, h, s):
    """One keytop w x h mm. `s`: a word, "a\\nb" for two symbols, "<l" style arrows as "ar:l", "f:7"."""
    ss = 3
    k = KPPM * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), CAP)
    d = art.ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2

    def t(x, y, q, cap, spec=SANS):
        d.text((x * k, y * k), q, font=art.font(spec, cap / 0.72 * k), fill=INK, anchor="ms")

    def bar(x, y, n, q=0.42):
        d.line(((x - n / 2) * k, y * k, (x + n / 2) * k, y * k), fill=INK, width=round(q * k))

    def up(x, y, ln, way=(0, -1), q=0.5, head=1.1):
        dx, dy = way
        a, b = (x - dx * ln / 2, y - dy * ln / 2), (x + dx * ln / 2, y + dy * ln / 2)
        d.line((a[0] * k, a[1] * k, (b[0] - dx * head) * k, (b[1] - dy * head) * k), fill=INK, width=round(q * k))
        n = (b[0] - dx * head * 1.7, b[1] - dy * head * 1.7)
        d.polygon([(b[0] * k, b[1] * k), ((n[0] - dy * head) * k, (n[1] + dx * head) * k), ((n[0] + dy * head) * k, (n[1] - dx * head) * k)], fill=INK)

    if s.startswith("ar:"):
        up(cx, cy, 5.8, {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}[s[3]], 1.0, 1.2)
    elif s.startswith("f:"):
        t(cx - 1.35, cy + 2.0, "f", 4.1, "Helvetica Neue:medium:italic")
        t(cx + 1.05, cy + 2.0, s[2], 4.1)
        if s[2] == "0":
            d.line(((cx + 2.75) * k, (cy - 2.4) * k, (cx - 0.55) * k, (cy + 2.3) * k), fill=INK, width=round(0.4 * k))
    elif s == "CAPS\nLOCK":
        t(cx, cy - 0.6, "CAPS", 2.4, BOLD)
        t(cx, cy + 3.1, "LOCK", 2.4, BOLD)
    elif s == "RETURN":
        t(cx, h * 0.76, s, 2.45, BOLD)
    elif s == "0":
        bar(cx, cy - 3.6, 3.4)
        t(cx, cy + 3.7, "0", 3.5)
        d.line(((cx + 1.2) * k, (cy - 0.1) * k, (cx - 1.2) * k, (cy + 4.1) * k), fill=INK, width=round(0.36 * k))
    elif s == "=":
        for y in (-3.4, -2.2):
            bar(cx, cy + y, 3.0)
        bar(cx, cy + 2.0, 2.4)
    elif s == "£":
        t(cx, cy - 1.0, "£", 3.3)
        up(cx, cy + 2.1, 3.6, (0, -1), 0.45, 0.8)
    elif s == ".":
        d.ellipse(((cx - 0.4) * k, (cy - 0.4) * k, (cx + 0.4) * k, (cy + 0.4) * k), fill=INK)
    elif "\n" in s:
        a, b = s.split("\n")
        t(cx, cy - 0.9, a, 3.6)
        t(cx, cy + 4.2, b, 3.6 if b != "@" else 2.9)
    elif len(s) == 1:
        t(cx, cy + 2.4, s, 4.9)
    elif s:
        t(cx, cy + 1.0, s, 2.45, BOLD)
    return im.resize((round(w * KPPM), round(h * KPPM)), art.Image.LANCZOS)


def raised(s, w, h=2.5):
    """Letters moulded in the dark plastic: a light upper edge and a shadow, w mm wide."""

    def draw(d, q):
        fit(d, 0.6 * q, (h + 0.6) * q, w * q, s, 255, h * q, "Helvetica:bold", round(0.02 * h * q))

    return pressed(draw, w + 1.2, h + 1.2, 20, True, (8, 9, 11), (196, 202, 210))


RAISED = {"PRINTER": 16, "EXPANSION": 22, "12V DC": 13.5, "5V DC": 11.5, "MONITOR": 17, "DISC DRIVE 2": 24.5, "POWER": 13.5, "ON": 4.6,
          "OFF": 6.4, "VOLUME": 15, "TAPE": 10.5, "JOYSTICK": 17.5, "STEREO": 13.5, "+": 2.4, "-": 2.4, "BRIGHTNESS": 25}  # fmt: skip


def artwork(a, keys):
    """keys: (width, height, legend) of every keytop in mm. Returns the atlas places."""
    out, at = {}, art.Atlas(2048, 3072, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("name", name_plate())
    put("drive", drive_label())
    for name, make in (("bmon", monitor_badge), ("tmon", monitor_type), ("colour", colour_plate), ("under", under_label)):
        put(name, make())
    put("warning", warning())
    for s, w in RAISED.items():
        put(s, raised(s, w))
    im = art.Image.new("RGBA", (round(15 * 16), round(6.4 * 16)), (*WHITE, 0))
    d = art.ImageDraw.Draw(im)
    d.text((im.width / 2, 2.6 * 16), "POWER", font=art.font(BOLD, 2.0 / 0.72 * 16), fill=(*WHITE, 255), anchor="ms")
    d.text((im.width / 2, 5.9 * 16), "ON  OFF", font=art.font(BOLD, 1.7 / 0.72 * 16), fill=(*WHITE, 255), anchor="ms")
    put("ponoff", im)
    im = art.Image.new("RGBA", (round(11 * 16), round(3 * 16)), (*WHITE, 0))
    art.ImageDraw.Draw(im).text((im.width / 2, 2.4 * 16), "12V DC", font=art.font(BOLD, 1.7 / 0.72 * 16), fill=(*WHITE, 255), anchor="ms")
    put("p12", im)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    ka = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    r = ka.add(art.Image.new("RGB", (16, 16), CAP))
    out["white"] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    out["rects"] = [ka.add(key_art(w, h, s)) if s else out["white"] for w, h, s in keys]
    at.im.save(f"{a}/cpc_decals.png")
    ka.im.convert("RGB").save(f"{a}/cpc_keys.png")
    return out
