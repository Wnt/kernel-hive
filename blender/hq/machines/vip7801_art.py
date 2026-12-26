"""Printed matter of the Honeywell VIP7801: word mark, key legends, legends of the sockets and switches.

Everything is drawn. The word mark is the one redrawn for the VIP7201 from the title page of Honeywell's manual CP91.
"""

import math

import art
import keyboard as kb

U = kb.U
TOPCUT = (6.0, 5.4)
GOLD, WHITE = (232, 217, 172), (226, 226, 220)
TONES = {"a": ((222, 218, 206), (34, 34, 38)), "b": ((92, 93, 95), (232, 230, 222)), "c": ((34, 36, 42), (232, 230, 222)),
         "r": ((150, 26, 42), (236, 226, 218))}  # fmt: skip
HELV, BOLD, NARROW, OBLIQUE = (
    "Helvetica",
    "Helvetica Neue:style=Medium",
    "Helvetica Neue:style=Condensed Bold",
    "Helvetica:oblique",
)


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
            out.append(
                (
                    (1 - t) ** 2 * ax + 2 * t * (1 - t) * x + t * t * bx,
                    (1 - t) ** 2 * ay + 2 * t * (1 - t) * y + t * t * by,
                )
            )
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
TALL = 1.03  # the raised letters on the back are this much taller for their width; the print on the front is not


def _smooth(pts):
    """Two rounds of corner cutting, for the print; the raised letters keep the plain outline."""
    for _ in range(2):
        pts = [((3 * a + c) / 4, (3 * b + d) / 4) if k == 0 else ((a + 3 * c) / 4, (b + 3 * d) / 4)
               for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1], strict=True) for k in (0, 1)]  # fmt: skip
    return pts


def wordmark(h, color, tall=1.0):
    """The mark with capitals h px high, tight at the sides; 0.32 h of room below for the y."""
    ss = 4
    k = h * ss / 100
    im = art.Image.new("L", (round(WORD_W * k / tall) + 8, round(133 * k)), 0)
    d = art.ImageDraw.Draw(im)
    for i, letter in enumerate(WORD):
        outer, *holes = [_smooth(p) for p in letter] if 2 <= i <= 6 else letter
        for pts, v in ((outer, 255), *((q, 0) for q in holes)):
            d.polygon([(4 + x * k / tall, (101 - y) * k) for x, y in pts], fill=v)
    im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


# --- helpers ------------------------------------------------------------------------------------------


def canvas(w, h, ppm, bg=(0, 0, 0, 0)):
    im = art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), bg)
    return im, art.ImageDraw.Draw(im)


# --- legends round the case -----------------------------------------------------------------------------


def word(s, cap, color=WHITE, ppm=20, spec=NARROW):
    """One printed word or several lines, tight."""
    lines = s.split("\n")
    f = art.font(spec, cap * ppm / 0.717)
    w = max(f.getlength(q) for q in lines) / ppm + 0.6
    step = cap * 1.55
    im, d = canvas(w, cap + 0.8 + step * (len(lines) - 1), ppm)
    for i, q in enumerate(lines):
        d.text((w / 2 * ppm, (0.4 + cap + i * step) * ppm), q, font=f, fill=(*color, 255), anchor="ms")
    return im


# legend -> (text, capitals in mm)
WORDS = {"s1": ("S1", 2.2), "test": ("TEST   NORMAL", 2.2), "l1": ("L1", 2.2), "s2": ("S2", 2.2), "s3": ("S3", 2.2), "s4": ("S4", 2.2), "j1": ("J1", 2.4),
         "j2": ("J2", 2.4), "j3": ("J3", 2.4), "kbd": ("KEYBOARD", 2.2), "prt": ("PRINTER", 2.2), "dat": ("DATA SET", 2.2), "power": ("POWER", 2.5),
         "volt": ("115V", 2.5), "on": ("I", 5.0), "lit": ("POWER ON", 1.8), "ready": ("DATA SET\nREADY", 1.8)}  # fmt: skip


def ring(ppm=20):
    im, d = canvas(6, 6, ppm)
    d.ellipse([0.4 * ppm, 0.4 * ppm, 5.6 * ppm, 5.6 * ppm], outline=(*WHITE, 255), width=round(1.0 * ppm))
    return im


def dip(ppm=20):
    """Ten slide switches in a row, 26.4 x 7.4 mm, numbered below."""
    w, h = 26.4, 7.4
    im, d = canvas(w, h, ppm, (17, 17, 18, 255))
    f = art.font(BOLD, 1.25 * ppm / 0.717)
    for i in range(10):
        x = w / 2 + (i - 4.5) * 2.54
        d.rectangle([(x - 0.8) * ppm, 0.9 * ppm, (x + 0.8) * ppm, 4.7 * ppm], fill=(5, 5, 5, 255))
        top = 1.1 if i in (1, 4, 5, 8) else 2.7
        d.rectangle([(x - 0.65) * ppm, top * ppm, (x + 0.65) * ppm, (top + 1.8) * ppm], fill=(214, 211, 200, 255))
        d.text((x * ppm, 6.75 * ppm), str(i + 1), font=f, fill=(*WHITE, 255), anchor="ms")
    return im


def contacts(n, male, ppm=14):
    """Face of a D socket with n contacts, seen from outside, the long row on top."""
    top = (n + 1) // 2
    w, h = top * 2.77 + 2.6, 7.6
    im, d = canvas(w, h, ppm)
    if not male:  # the insulator is a lighter grey than the shell
        d.rounded_rectangle((0, 0, w * ppm - 1, h * ppm - 1), 1.4 * ppm, fill=(92, 93, 95, 255))
    for count, y in ((top, 2.4), (n - top, 5.2)):
        for i in range(count):
            x = w / 2 + (i - (count - 1) / 2) * 2.77
            for r, c in (
                ((0.62, (200, 164, 84, 255)),) if male else ((0.74, (3, 3, 3, 255)),)
            ):
                d.ellipse([(x - r) * ppm, (y - r) * ppm, (x + r) * ppm, (y + r) * ppm], fill=c)
    return im


def vent(ppm=3):
    """Air inlet in the bottom pan: slots in a 240 x 150 field."""
    im, d = canvas(240, 150, ppm)
    for j in range(5):
        for i in range(24):
            x, y = 5 + i * 10, 15 + j * 30
            d.rounded_rectangle(
                [(x - 1.6) * ppm, (y - 11) * ppm, (x + 1.6) * ppm, (y + 11) * ppm], 1.5 * ppm, fill=(3, 3, 3, 255)
            )
    return im


# --- keys: 108, positions from two photos of the VIP7800 keyboard, legends from the VIP7300's -------------
# Two photos of the VIP7300's 108 keys agree on most of them; where they differ, those of the BO1810 stand: ESTIMATE.

FN = -1.0  # row number of the function keys; keys.py gives them their own place


def layout():
    """[(x, row, width, legend, tone)] in key pitches; legend lines split by newline."""
    out = []

    def run(row, x, spec):
        for w, s, tone in spec:
            out.append((x, row, w, s, tone))
            x += w

    run(FN, 0, [(1.5, "CLEAR\nRESET", "r"), *((1, f"F{i}", "b") for i in range(1, 7))])
    run(FN, 8, [*((1, f"F{i}", "b") for i in range(7, 13)), (1.5, "TRANSMIT", "r")])
    run(FN, 16, [(1, "", "b"), (1, "", "b"), (1, "", "b")])
    run(FN, 19.5, [(1, "PRINT", "b"), (1, "AUTO\nLF", "b"), (1, "LOCAL", "b")])
    top = ["!\n1", '"\n2', "#\n3", "$\n4", "%\n5", "&\n6", "'\n7", "(\n8", ")\n9", "0", "=\n-", "~\n^", "\u00a6\n\\"]
    run(0, 0, [(1, "", "b"), *((1, s, "a") for s in top), (1.5, "BACK\nSPACE", "b")])
    run(
        1,
        0,
        [
            (1.5, "TAB", "b"),
            *((1, c, "a") for c in "QWERTYUIOP"),
            (1, "`\n@", "a"),
            (1, "{\n[", "a"),
            (1, "_", "a"),
            (1, "TAB", "b"),
        ],
    )
    run(
        2,
        0,
        [
            (1.75, "CAPS\nLOCK", "b"),
            *((1, c, "a") for c in "ASDFGHJKL"),
            (1, "+\n;", "a"),
            (1, "*\n:", "a"),
            (1, "}\n]", "a"),
            (1.75, "RETURN", "b"),
        ],
    )
    run(3, 0, [(1, "CTL", "b"), (1.25, "SHIFT", "b"), *((1, c, "a") for c in "ZXCVBNM"), (1, "<\n,", "a"), (1, ">\n.", "a"), (1, "?\n/", "a"),
               (1.25, "SHIFT", "b"), (1, "ESC", "b"), (1, "LF", "b")])  # fmt: skip
    run(4, 3.25, [(8, "", "a")])
    run(0, 16, [(1.5, "\u2212", "c"), (1.5, "+", "c")])
    for r, s in enumerate(("789", "456", "123"), 1):
        run(r, 16, [(1, c, "c") for c in s])
    run(4, 16, [(2, "0", "c"), (1, ".", "c")])
    block = (
        ("EOP\nERASE\nEOF", "CLR\nTAB\nSET", ""),
        ("DEL\nCHAR\nINS", "<up>", "DEL\nLINE\nINS"),
        ("<left>", "HOME", "<right>"),
        ("SEG<d>\nSCROL", "<down>", "SEG<u>\nSCROL"),
        ("TEXT\nFORM", "", "ATTRB"),
    )
    for r, s in enumerate(block):
        run(r, 19.5, [(1, q, "r" if (r, i) == (0, 2) else "b") for i, q in enumerate(s)])
    return out


def _arrow(d, x0, y0, x1, y1, ink, k, bar=False):
    """Line arrow with a slim head, as printed; `bar` closes it like a tab stop."""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    d.line([x0 * k, y0 * k, (x1 - ux) * k, (y1 - uy) * k], fill=ink, width=round(0.36 * k))
    a, b = 2.0, 0.62
    d.polygon(
        [
            (p * k, q * k)
            for p, q in (
                (x1, y1),
                (x1 - ux * a - uy * b, y1 - uy * a + ux * b),
                (x1 - ux * a + uy * b, y1 - uy * a - ux * b),
            )
        ],
        fill=ink,
    )
    if bar:
        d.line(
            [(x1 - uy * 1.2) * k, (y1 - ux * 1.2) * k, (x1 + uy * 1.2) * k, (y1 + ux * 1.2) * k],
            fill=ink,
            width=round(0.36 * k),
        )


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
    elif s:
        lines = s.split("\n")
        words = max(map(len, lines)) > 1
        spec = BOLD if words or tone != "a" else HELV
        cap = (2.1 if len(lines) < 3 else 1.9) if words else 4.0 if len(lines) == 1 else 3.0
        step = (3.2 if len(lines) < 3 else 2.9) if words else 5.0
        y = cy + cap / 2 - step * (len(lines) - 1) / 2
        for q in lines:
            f = art.font(spec, cap * k / 0.717)
            if q[-3:] in ("<u>", "<d>"):  # small arrow after the word
                up = 1 if q[-3:] == "<u>" else -1
                q, e = q[:-3], cx + f.getlength(q[:-3]) / k / 2 + 0.5
                _arrow(d, e, y - cap / 2 + up * 1.35, e, y - cap / 2 - up * 1.35, ink, k)
                d.text(((cx - 0.9) * k, y * k), q, font=f, fill=ink, anchor="ms")
                y += step
                continue
            wide, room = f.getlength(q), (w - 1.0) * k
            if wide > room:  # long words are set narrower, not smaller
                pic = art.Image.new("L", (round(wide), round(cap * k * 1.5)), 0)
                art.ImageDraw.Draw(pic).text((0, cap * k * 1.2), q, font=f, fill=255, anchor="ls")
                pic = pic.resize((round(room), pic.height), art.Image.LANCZOS)
                im.paste(
                    art.Image.new("RGB", pic.size, ink),
                    (round(cx * k - pic.width / 2), round((y - cap * 1.2) * k)),
                    pic,
                )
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
    for _x, _r, w, s, tone in layout():
        if not s:
            rects.append(flat[tone])
            continue
        r = at.add(keytop(w * U - TOPCUT[0], U - TOPCUT[1], s, tone, ppm))
        e = (2 / at.im.width, 2 / at.im.height)  # keep clear of the neighbours when the picture is made smaller
        rects.append((r[0] + e[0], r[1] + e[1], r[2] - e[0], r[3] - e[1]))
    at.im.convert("RGB").save(f"{a}/vip7801_keys.png")
    return {"flat": flat, "rects": rects}


def artwork(a):
    at = art.Atlas(2048, 1024)
    out = {}
    pics = {n: word(s, c) for n, (s, c) in WORDS.items()}
    pics |= {"name": wordmark(200, GOLD), "off": ring(), "dip": dip(), "pins25": contacts(25, True), "pins15": contacts(15, True), "holes25": contacts(25, False), "vent": vent(),
             "init": word("INIT", 1.8, TONES["r"][1], spec=OBLIQUE)}  # fmt: skip
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/vip7801_decals.png")
    out["keys"] = keytops(a)
    return out
