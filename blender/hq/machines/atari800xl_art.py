"""Atari 800XL and 1050: every print, drawn. Widths and cap heights in millimetres were read from the
photos listed in atari800xl.sources.md; no picture is copied from them."""

import art
from keyboard import U, Key
from machines import vt100_font as pen

try:
    from PIL import ImageChops, ImageFilter
except ImportError:
    ImageChops = ImageFilter = None

HEAVY, LIGHT, COND = "Avenir:heavy", "Helvetica Neue:light", "Avenir Next Condensed:medium"
SANS, SANSB = "Helvetica Neue", "Helvetica Neue:bold"
CREAM = "#d5cdb3"
SWATCH = {"void": (7, 7, 8), "black": (24, 24, 26), "socket": (34, 34, 37), "rubber": (22, 22, 23), "cord": (27, 27, 28),
          "gold": (176, 142, 72), "tin": (150, 152, 152), "pin": (104, 102, 95), "steel": (170, 172, 172), "board": (38, 62, 46), "ivory": (222, 218, 205),
          "led": (196, 28, 40), "red": (120, 22, 24), "umber": (19, 16, 15)}  # fmt: skip

# what lies deep in the sockets: matt, and left out of the baked shade, which swallowed it
INLAY = {"pit": (4, 4, 5), "shell": (21, 21, 23), "insert": (72, 72, 76), "bright": (142, 139, 130), "cone": (177, 170, 150)}


def ink(s, font, cap, color, k, width=None, fat=0.0):
    """Text cut to its ink: cap height in mm, k pixels a millimetre, optional width in mm; strokes `fat` of the cap height wider a side."""
    ss = 4
    f = art.font(font, 200)
    x0, y0, x1, y1 = f.getbbox("H")
    f = art.font(font, 200 * cap * k * ss / (y1 - y0))
    fat = round(fat * cap * k * ss)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls", stroke_width=fat)
    im = art.Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0)
    art.ImageDraw.Draw(im).text((4 - x0, 4 - y0), s, font=f, fill=255, anchor="ls", stroke_width=fat)
    im = im.crop(im.getbbox())
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def paste(im, pic, x, low, k):
    """Left end x, lower edge `low` mm from the top."""
    im.alpha_composite(pic, (round(x * k), round(low * k) - pic.height))


# --- badges ------------------------------------------------------------------------


def brushed(w, h, k, seed, base=(201, 202, 205), along=True, depth=7):
    import numpy as np

    W, H = round(w * k), round(h * k)
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((H, W + 400))
    q = np.cumsum(n, 1)
    n = (q[:, 200 : 200 + W] - q[:, :W]) / 14
    n = n[:, ::1] * depth
    pic = np.clip(np.array(base)[None, None, :] + n[:, :, None], 0, 255).astype("uint8")
    return art.Image.fromarray(pic).convert("RGBA")


def badge(k=26.0):
    w, h, c = 49.3, 8.7, (24, 26, 38)
    im = brushed(w, h, k, 3)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(120, 121, 124, 255), width=round(0.12 * k))
    paste(im, ink("ATARI", HEAVY, 4.9, c, k, 17.2), 3.6, 6.75, k)
    paste(im, ink("800", LIGHT, 4.9, c, k, 12.0, 0.009), 23.4, 6.8, k)
    paste(im, ink("XL", LIGHT, 4.9, c, k, 8.4, 0.009), 36.4, 6.75, k)
    return im


def strip1050(k=22.0):
    """Lettering of the drive's metal strip."""
    c = (22, 21, 20)
    im = art.Image.new("RGBA", (round(50.6 * k), round(8.4 * k)), (*c, 0))
    paste(im, ink("ATARI", HEAVY, 7.9, c, k, 24.0), 0.1, 8.1, k)
    paste(im, ink("1", LIGHT, 7.9, c, k, None, 0.009), 27.7, 8.1, k)
    paste(im, ink("050", LIGHT, 7.9, c, k, 16.6, 0.009), 31.9, 8.2, k)
    return im


# --- lettering moulded into the plastic -----------------------------------------------


def sunk(rows, w, h, k=20.0, dark=(92, 84, 62), light=(255, 252, 238), strong=1.0, lines=()):
    """Letters pressed into the plastic: rows of (text, cap, x middle, low edge), y down."""
    m = art.Image.new("L", (round(w * k), round(h * k)), 0)
    for s, cap, x, low, *wd in rows:
        p = ink(s, SANS, cap, (0, 0, 0), k, *(wd or [None])).getchannel("A")
        m.paste(p, (round(x * k - p.width / 2), round(low * k) - p.height), p)
    d = art.ImageDraw.Draw(m)
    for x0, y0, x1, y1 in lines:
        d.line((x0 * k, y0 * k, x1 * k, y1 * k), fill=255, width=max(2, round(0.22 * k)))
    q = max(1, round(0.075 * k))
    soft = m.filter(ImageFilter.GaussianBlur(0.025 * k))
    up = ImageChops.subtract(soft, ImageChops.offset(soft, 0, q))
    dn = ImageChops.subtract(ImageChops.offset(soft, 0, q), soft)
    a = art.Image.new("RGBA", m.size, (*dark, 0))
    a.putalpha(art.Image.eval(ImageChops.add(up, m.point(lambda v: v // 5)), lambda v: min(255, round(v * 0.85 * strong))))
    b = art.Image.new("RGBA", m.size, (*light, 0))
    b.putalpha(dn.point(lambda v: round(v * 0.8 * strong)))
    return art.Image.alpha_composite(a, b)


# name -> (rows, w, h[, lines]); all are read on the parts themselves
PRESSED = {
    "PERIPHERAL": ([("PERIPHERAL", 1.9, 10, 2.6, 18.4)], 20, 3.2),
    "PARALLEL": ([("PARALLEL  BUS", 1.9, 46, 2.6, 27.6)], 92, 3.6, [(0.4, 1.7, 29.5, 1.7), (62.5, 1.7, 91.6, 1.7), (0.4, 1.7, 0.4, 3.5), (91.6, 1.7, 91.6, 3.5)]),
    "MONITOR": ([("MONITOR", 1.9, 7.5, 2.6, 13.9)], 15, 3.2),
    "TVOUT": ([("TV", 1.9, 3, 2.6)], 6, 3.2),
    "POWERIN": ([("POWER  IN", 1.9, 10, 2.6, 18.6), ("(D.C.)", 1.8, 10, 5.5)], 20, 6.2),
    "PON": ([("POWER", 1.7, 5.5, 2.3), ("ON", 1.7, 5.5, 5.0)], 11, 5.8),
    "POFF": ([("OFF", 1.9, 4, 2.6)], 8, 3.2),
    "CTRL": ([("1", 1.9, 2, 2.6), ("CONTROLLERS", 1.9, 20.6, 2.6, 18.2), ("2", 1.9, 39.4, 2.6)], 41.5, 3.2, [(6.2, 1.75, 8.8, 1.75), (32.4, 1.75, 35.0, 1.75)]),
}
# the bold raised letters at the rear of the drive: (text, width), picture size, bracket lines
RAISED = {
    "SEL1050": (("DRIVE SELECT", 27.6), 29.0, 4.0, ()),
    "IO1050": (("I/O CONNECTORS", 33.8), 50.0, 5.2, [[(0.7, 4.7), (0.7, 1.9), (6.7, 1.9)], [(49.3, 4.7), (49.3, 1.9), (43.3, 1.9)]]),
    "PWR1050": (("POWER  IN", 21.6), 23.0, 4.0, ()),
}


def raised(text, w, h, lines, k=14.0, cap=3.0):
    """Letters that stand out of the plastic: lit from above, with a shadow under every stroke."""
    m = art.Image.new("L", (round(w * k), round(h * k)), 0)
    p = ink(text[0], "Optima:extrablack", cap, (0, 0, 0), k, text[1]).getchannel("A")
    m.paste(p, (round((w * k - p.width) / 2), round(3.55 * k) - p.height), p)
    d = art.ImageDraw.Draw(m)
    for q in lines:
        d.line([(x * k, y * k) for x, y in q], fill=255, width=round(0.75 * k), joint="curve")
    n = round(0.2 * k)
    soft = m.filter(ImageFilter.GaussianBlur(0.05 * k))
    low = ImageChops.subtract(ImageChops.offset(soft, n // 3, n), soft)
    top = ImageChops.subtract(soft, ImageChops.offset(soft, 0, n // 2))
    out = art.Image.new("RGBA", m.size, (70, 64, 48, 0))
    out.putalpha(low.point(lambda v: round(v * 0.75)))
    for lum, a in (((250, 246, 228), m.point(lambda v: round(v * 0.16))), ((255, 253, 240), top.point(lambda v: round(v * 0.8)))):
        b = art.Image.new("RGBA", m.size, (*lum, 0))
        b.putalpha(a)
        out = art.Image.alpha_composite(out, b)
    return out


def fuji(w, h, k, c):
    """The Atari mark: an upright bar and two legs that sweep out."""
    ss = 4
    q = k * ss
    im = art.Image.new("L", (round(w * q), round(h * q)), 0)
    d = art.ImageDraw.Draw(im)
    sx, sy = w * q / 100, h * q / 92
    d.rectangle((43.5 * sx, 0, 56.5 * sx, 92 * sy), fill=255)

    def curve(p, n=12):
        out = []
        p = [p[0], *p, p[-1]]
        for i in range(1, len(p) - 2):
            for j in range(n):
                t = j / n
                a, b, c_, e = p[i - 1 : i + 3]
                out.append(tuple(0.5 * (2 * b[m] + (c_[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c_[m] - e[m]) * t * t + (3 * b[m] - a[m] - 3 * c_[m] + e[m]) * t**3) for m in (0, 1)))
        return [*out, p[-1]]

    left = curve([(29, 0), (28.6, 24), (24, 46), (14, 62), (0, 74)])
    right = curve([(14.5, 92), (27, 78), (36, 56), (40.3, 28), (40.6, 0)])
    leg = [*left, (0, 92), *right]
    for m in (0, 1):
        d.polygon([((100 - x if m else x) * sx, y * sy) for x, y in leg], fill=255)
    im = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*c, 0))
    out.putalpha(im)
    return out


def underlabel(k=12.0):
    """Label of the underside; the serial number is left blank."""
    w, h, c = 69.0, 46.0, (38, 36, 34)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 2.2 * k, fill=(214, 209, 194, 255))

    def t(s, cap, x, low, font=SANSB, width=None):
        paste(im, ink(s, font, cap, c, k, width), x, low, k)

    t("ATARI 800XL", 1.75, 3.0, 5.0)
    d.rounded_rectangle((3.0 * k, 7.0 * k, 28.4 * k, 14.6 * k), 0.6 * k, outline=(*c, 255), width=round(0.35 * k))
    t("ATARI, INC.", 1.5, 4.6, 10.2)
    t("MADE IN TAIWAN", 1.5, 4.6, 13.2)
    im.alpha_composite(fuji(7.8, 6.6, k, c), (round(56.6 * k), round(1.7 * k)))
    t("ATARI", 2.0, 56.4, 11.2, width=8.4)
    rows = ["COMPLIES WITH THE LIMITS FOR A CLASS B COMPUTING DEVICE PURSUANT", "TO VDE 0871/6.78. SEE INSTRUCTIONS IF INTERFERENCE TO RADIO", "RECEPTION IS SUSPECTED.", "",
            "THIS PRODUCT AND THE ASSOCIATED JOYSTICKS ARE COVERED BY", "PENDING AND ISSUED U.S. PATENTS INCLUDING: 3,723,652; 3,728,480;", "3,793,483; 3,900,886; 4,026,555; 4,045,789; 4,112,422; 4,139,099; 4,149,027;", "4,152,671; 4,214,360; 4,296,476; 4,314,236; 4,337,444; 4,349,708; RE28507;", "RE28598; D254,544; D255,315; D255,565."]  # fmt: skip
    y = 18.6
    for s in rows:
        if s:
            t(s, 1.18, 3.0, y, SANS, min(63.4, len(s) * 0.985))
            y += 2.02
        else:
            y += 1.0
    t("SERIAL NO.", 1.6, 3.0, 40.0)
    return im


def label1050(k=8.5):
    """Label under the drive; the serial number is left blank."""
    w, h, c = 73.0, 52.5, (40, 40, 42)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (221, 222, 219, 255))
    d = art.ImageDraw.Draw(im)

    def t(s, cap, x, low, font=SANSB, width=None):
        paste(im, ink(s, font, cap, c, k, width), x, low, k)

    t("ATARI 1050", 1.8, 2.8, 8.0, width=13.0)
    d.rounded_rectangle((2.6 * k, 10.0 * k, 29.8 * k, 18.6 * k), 0.7 * k, outline=(*c, 255), width=round(0.35 * k))
    t("ATARI, INC.", 1.5, 5.8, 13.6, width=11.6)
    t("MADE IN Singapore", 1.5, 5.8, 16.0, width=20.6)
    im.alpha_composite(fuji(9.0, 7.0, k, c), (round(60.2 * k), round(4.9 * k)))
    t("ATARI", 2.7, 60.2, 15.6, width=9.0)
    d.ellipse((42.0 * k, 16.2 * k, 44.4 * k, 18.4 * k), outline=(*c, 255), width=round(0.5 * k))
    t("A Warner Communications Company", 1.0, 45.0, 17.9, SANS, 24.0)
    for i, (s, x) in enumerate((("DESIGNED TO COMPLY WITH THE LIMITS FOR A CLASS B COMPUTING", 67.0), ("DEVICE PURSUANT TO VDE 0871/6.78. SEE INSTRUCTIONS IF INTERFERENCE", 67.0), ("TO RADIO RECEPTION IS SUSPECTED.", 34.0))):
        t(s, 1.2, 2.8, 27.8 + 2.05 * i, SANS, x)
    t("SERIAL NO.", 1.7, 2.8, 41.8, width=14.0)
    return im


def glow(k=14.0):
    """The red light as it shines through the smoked strip: a bright middle that fades out."""
    n = round(6.4 * k)
    im = art.Image.new("RGBA", (n, n), (226, 34, 44, 0))
    px = im.load()
    for y in range(n):
        for x in range(n):
            r = 2 * ((x - n / 2 + 0.5) ** 2 + (y - n / 2 + 0.5) ** 2) ** 0.5 / n
            v = 1 / (1 + (r / 0.5) ** 5) * max(0.0, 1 - r**4)
            px[x, y] = (226, 34 + round(40 * max(0, 1 - 2.6 * r)), 44 + round(30 * max(0, 1 - 2.6 * r)), round(235 * v))
    return im


def tab1050():
    """OFF POWER ON over the switch of the drive, raised in the brown plastic."""
    return sunk([("OFF", 1.9, 3.6, 2.7, 6.6), ("POWER", 1.9, 17.4, 2.7, 13.6), ("ON", 1.9, 31.6, 2.7, 5.4)], 36, 3.4, dark=(12, 10, 8), light=(128, 112, 98), strong=1.2)


# --- keyboard -------------------------------------------------------------------------

INK = (214, 210, 192)
TOP = (5.9, 6.3)  # how much narrower the flat top is than the pitch
CAP, WORD = 4.3, 1.9
LEFT = -167.2


def keys():
    """Rows from the rear; every entry (width in units, legend)."""
    rows = [
        [(1.25, "ESC"), (1, "!\n1"), (1, '"\n2'), (1, "#\n3"), (1, "$\n4"), (1, "%\n5"), (1, "&\n6"), (1, "'\n7"), (1, "@\n8"), (1, "(\n9"), (1, ")\n0"), (1, "CLEAR|<"), (1, "INSERT|>"), (1, "DELETE|BACK|SPACE"), (1, "BREAK")],
        [(1.75, "TAB"), *[(1, c) for c in "QWERTYUIOP"], (1, "^u"), (1, "^d"), (1.5, "RETURN")],
        [(2, "CONTROL"), *[(1, c) for c in "ASDFGHJKL"], (1, ":\n;"), (1, "^l"), (1, "^r"), (1.25, "CAPS")],
        [(2.5, "SHIFT"), *[(1, c) for c in "ZXCVBNM"], (1, "[\n,"), (1, "]\n."), (1, "?\n/"), (1.75, "SHIFT"), (1, "INV")],
    ]  # fmt: skip
    out = []
    for r, spec in enumerate(rows):
        x = LEFT
        for w, s in spec:
            k = Key(x, r * U, w * U, U, (), "a", r, 0.55)
            k.name = s
            out.append(k)
            x += w * U
    bar = Key(-111.0, 4 * U + 0.4, 174.0, U - 1.5, (), "a", 4, 0.0)
    bar.name = ""
    out.append(bar)
    return out


def legend(k, ppm=11.0):
    """One keytop: charcoal, cream engraving drawn with a pen of even width."""
    w, h = k.w - TOP[0], k.h - TOP[1]
    ss = 4
    q = ppm * ss
    mask = art.Image.new("L", (round(w * q), round(h * q)), 0)
    d = art.ImageDraw.Draw(mask)
    c, s = w / 2, k.name

    def word(t, cx, base, cap, weight=0.15, d=d, col=255):
        pen.draw(d, t, cx, base, cap, q, col, weight)

    def arrow(way, x, y, bw=3.6, bh=3.6):
        d.rounded_rectangle((x * q, y * q, (x + bw) * q, (y + bh) * q), 0.3 * q, fill=255)
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        mx, my = x + bw / 2, y + bh / 2
        d.line([((mx - dx * 1.2) * q, (my - dy * 1.2) * q), ((mx + dx * 0.4) * q, (my + dy * 0.4) * q)], fill=0, width=round(0.5 * q))
        tip = (mx + dx * 1.35, my + dy * 1.35)
        d.polygon([(a * q, b * q) for a, b in (tip, (mx - dy * 0.95 + dx * 0.1, my + dx * 0.95 + dy * 0.1), (mx + dy * 0.95 + dx * 0.1, my - dx * 0.95 + dy * 0.1))], fill=0)

    if s in ("^u", "^d", "^l", "^r"):
        arrow(s[1], c - 5.3, 1.2)
        up, low = {"u": ("-", "-"), "d": ("|", "="), "l": ("\\", "+"), "r": ("^", "*")}[s[1]]
        if up == "-":
            d.line([((c - 1.2) * q, 2.9 * q), ((c + 2.6) * q, 2.9 * q)], fill=255, width=round(0.4 * q))
        elif up == "^":
            d.line([((c - 0.6) * q, 4.4 * q), ((c + 1.0) * q, 1.2 * q), ((c + 2.6) * q, 4.4 * q)], fill=255, width=round(0.4 * q), joint="curve")
        elif up == "|":
            d.line([((c + 0.9) * q, 1.2 * q), ((c + 0.9) * q, 4.6 * q)], fill=255, width=round(0.4 * q))
        else:
            d.line([((c - 0.4) * q, 1.4 * q), ((c + 1.6) * q, 4.4 * q)], fill=255, width=round(0.4 * q))
        word(low, c, 10.4, 4.2, 0.1)
    elif s == "INV":
        a, b, e, f = c - 3.3, 4.0, c + 3.3, 8.2
        d.rectangle((a * q, b * q, e * q, f * q), fill=255)
        d.polygon([(x * q, y * q) for x, y in ((a + 1.3, f - 0.5), (e - 0.5, b + 0.9), (e - 0.5, f - 0.5))], fill=0)
    elif s == "TAB":  # CLR and SET stand over TAB
        d.rounded_rectangle(((c - 7.4) * q, 3.1 * q, (c - 0.6) * q, 6.4 * q), 0.3 * q, fill=255)
        word("CLR", c - 4.0, 5.7, WORD, 0.17, col=0)
        word("SET", c + 3.6, 5.7, WORD, 0.17)
        word("TAB", c, 9.1, WORD, 0.17)
    elif s == "CONTROL":
        d.rounded_rectangle(((c - 8.6) * q, 4.0 * q, (c + 8.6) * q, 8.6 * q), 0.3 * q, fill=255)
        word(s, c, 7.35, 2.1, 0.17, col=0)
    elif "|" in s:
        rows = s.split("|")
        if len(rows) == 3:
            for i, t in enumerate(rows):
                word(t, c, 4.0 + i * 3.1, WORD, 0.17)
        else:
            word(rows[0], c, 4.6, WORD, 0.17)
            word(rows[1], c, 11.0, 4.6, 0.09)
    elif "\n" in s:
        a, b = s.split("\n")
        if a == "'":  # a long slanting stroke
            d.line([((c - 1.15) * q, 5.1 * q), ((c + 1.15) * q, 1.5 * q)], fill=255, width=round(0.42 * q))
        else:
            word(a, c, 5.2, 3.6, 0.12)
        word(b, c, 10.9, CAP if b.isdigit() else 3.8, 0.11)
    elif len(s) == 1:
        word(s, c, 8.7, 5.3, 0.105)
    elif s:
        word(s, c, 7.2, 2.0, 0.2 if s in ("ESC", "SHIFT") else 0.165)
    size = (round(w * ppm), round(h * ppm))
    mask = mask.resize(size, art.Image.LANCZOS)
    out = art.Image.new("RGB", size, KEYTONE)
    out.paste(INK, (0, 0), mask)
    return out


KEYTONE = (47, 46, 48)


def artwork(a, tv, tv_swatch):
    at = art.Atlas(2048, 1024, bg=(*KEYTONE, 255), pad=6)
    ks = keys()
    blank = at.add(art.Image.new("RGB", (16, 16), KEYTONE))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = [at.add(legend(k)) if k.name else mid for k in ks]
    at.im.convert("RGB").save(f"{a}/atari800xl_keys.png")
    pics = dict(tv)
    pics["badge"] = (badge(), 8.7)
    pics["strip1050"] = (strip1050(), 8.4)
    pics["underlabel"] = (underlabel(), 46.0)
    pics["tab1050"] = (tab1050(), 3.4)
    pics["label1050"] = (label1050(), 52.5)
    pics["glow"] = (glow(), 6.4)
    for n, (rows, w, h, *ln) in PRESSED.items():
        pics[n] = (sunk(rows, w, h, 20.0, lines=ln[0] if ln else ()), h)
    for n, (s, w, h, ln) in RAISED.items():
        pics[n] = (raised(s, w, h, ln), h)
    widths = {"RESET": 7.9, "OPTION": 9.7, "SELECT": 9.0, "START": 8.0, "HELP": 6.5, "POWER": 9.7}
    for s, w in widths.items():
        p = ink(s, COND, 2.55, (188, 186, 176), 24.0, w, 0.022 if s in ("RESET", "OPTION", "SELECT") else 0.0)
        pics[s] = (p, p.height / 24.0)
    at = art.Atlas(2048, 2048)
    out = {"keys": {"white": mid, "rects": rects}, "swatch": {}, "w": widths}
    for n, c in {**SWATCH, **INLAY, **tv_swatch}.items():
        c = c if isinstance(c, str) else "#%02x%02x%02x" % c[:3]
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _h) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/atari800xl_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}
    return out


__all__ = ["CREAM", "SWATCH", "artwork", "keys"]
