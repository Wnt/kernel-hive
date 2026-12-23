"""Printed matter of the Dragon 32 set (Pillow only; no photo is used). The badge, its dragon and the joystick label
were traced in millimetres from squared-up photos: dragon32.sources.md."""

import math

import art
from machines import dragon32_font as font

BLACK = (22, 22, 24)
KEY = (38, 41, 44)
INK = (232, 232, 228)
RED = (216, 48, 42)
# plain small parts sample a flat patch of the decal atlas each: fewer draws
SWATCH = {"void": "#050506", "black": "#161618", "soft": "#242426", "rubber": "#5b626b", "nickel": "#bdbcb6", "gold": "#c2a058", "white": "#e4e1d8",
          "grey": "#85898c", "hood": "#4d565e", "lead": "#18181a", "leadgrey": "#8b8e90", "leadwhite": "#dcdad2", "red": "#c9302a", "iron": "#6d6d6a",
          "blackrib": "#1d1d20", "bay": "#373c41", "dinface": "#34363a", "zinc": "#a39a6c", "dull": "#8a7443", "dinlight": "#74787d", "tan": "#cdac74", "headerblue": "#2a5aa2"}  # fmt: skip

U = 19.05
SLOPE = math.degrees(math.atan2(35.4, 163.5))  # of the keyboard panel
TOP = (5.9, 6.2)  # keytop narrower than the pitch by this
ROW1, ROW2, ROW3, ROW4 = 110.4, 91.3, 72.2, 53.1  # middle of each row, along the panel from its front edge


def keys():
    """(name, middle x, middle along the panel, width) of the 52 square and wide keys; the space bar is a shape of its own."""
    out = [(c, -116.2 + U * i, ROW1, U) for i, c in enumerate([*"1234567890", ":", "-", "BREAK"])]
    out += [(c, -126.4 + U * i, ROW2, U) for i, c in enumerate(["up", *"QWERTYUIOP", "@", "left", "right"])]
    out += [(c, -121.7 + U * i, ROW3, U) for i, c in enumerate(["down", *"ASDFGHJKL", ";"])]
    out += [("ENTER", 97.4, ROW3, 2 * U), ("CLEAR", 126.2, ROW3, U)]
    out += [("SHIFT", -116.9, ROW4, 1.5 * U), *((c, -93.1 + U * i, ROW4, U) for i, c in enumerate("ZXCVBNM,./")), ("SHIFT", 102.3, ROW4, 1.5 * U)]
    return out


SHIFTED = {"1": "!", "2": '"', "3": "#", "4": "$", "5": "%", "6": "&", "7": "'", "8": "(", "9": ")", ":": "*", "-": "=", ";": "+", ",": "<", ".": ">", "/": "?"}
KPPM = 13.0


def stroke(d, ps, x, y, w, k, color):
    """Round-ended lines; (x, y) is where 0, 0 goes, y down, everything in mm."""
    r = w * k / 2
    for p in ps:
        q = [((x + a) * k, (y - b) * k) for a, b in p]
        d.line(q, fill=color, width=max(1, round(2 * r)), joint="curve")
        for a, b in (q[0], q[-1]):
            d.ellipse((a - r, b - r, a + r, b + r), fill=color)


def keytop(name, w):
    ss, tw, th = 4, w - TOP[0], U - TOP[1]
    k = KPPM * ss
    im = art.Image.new("RGB", (round(tw * k), round(th * k)), KEY)
    d = art.ImageDraw.Draw(im)

    def put(s, cap, base, lw, width=None):
        ps, wd = font.lines(s, cap, width, fine=4)
        stroke(d, ps, tw / 2 - wd / 2, base, lw, k, INK)

    if name in ("up", "down", "left", "right"):
        cx, cy = tw / 2, th / 2 + 0.2
        turn = {"right": lambda a, b: (a, b), "left": lambda a, b: (-a, b), "up": lambda a, b: (b, -a), "down": lambda a, b: (b, a)}[name]
        at = lambda a, b: tuple(k * (c + q) for c, q in zip((cx, cy), turn(a, b), strict=True))  # noqa: E731
        d.line([at(-2.9, 0), at(1, 0)], fill=INK, width=round(0.75 * k))
        d.polygon([at(3.1, 0), at(0, 1.25), at(0, -1.25)], fill=INK)
    elif len(name) > 1:
        cap, wd = {"SHIFT": (2.7, 10.2), "ENTER": (2.7, 11.0), "CLEAR": (2.7, 9.0), "BREAK": (2.7, 9.2)}[name]
        put(name, cap, th / 2 + 1.35, 0.43, wd)
    elif name == "0":
        put("0", 4.4, th - 1.9, 0.55)
    elif name in SHIFTED:
        up = SHIFTED[name]
        cap = {"!": 4.0, '"': 3.4, "'": 3.4, "=": 3.4, "*": 3.8, "+": 3.8, "<": 4.0, ">": 4.0, "?": 4.0}.get(up, 3.8)
        put(up, cap, {"'": 5.4, '"': 5.4, "=": 5.4}.get(up, 5.3), 0.55)
        put(name, {"/": 4.0, "-": 4.4}.get(name, 4.6), th - (1.8 if name.isdigit() or name == "/" else 2.6), 0.55)
    else:
        put(name, 6.2 if name != "@" else 5.4, th / 2 + 3.2 - (0.3 if name == "@" else 0), 0.64)
    return im.resize((round(tw * KPPM), round(th * KPPM)), art.Image.LANCZOS)


# --- the dragon ----------------------------------------------------------------------
# traced from the name on the side of the box, 1200 x 650 units, y down; proportions as on the badge: 32.9 x 17.6 mm


def _path():
    """Middle line of the body from the tongue to the tail."""
    p = [(118, 180), (340, 180), *font.arc(340, 252, 68, 72, -90, 0, 12)[1:]]
    p += [(405, 285), (396, 312), (380, 340)]
    p += [*font.arc(442, 372, 78, 68, 180, 90, 12)]
    p += [(975, 440), *font.arc(975, 512, 72, 72, -90, 5, 12)[1:], (1040, 548), (1010, 625)]
    return p


def _band(d, p, w, k, color):
    q = [(x * k, y * k) for x, y in p]
    d.line(q, fill=color, width=round(w * k), joint="curve")
    r = w * k / 2 - 0.5
    for x, y in q[1:-1]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def dragon(k, bands=(255, 255), size=(1200, 640)):
    """Mask of the dragon: `bands` = grey of the broad stripes and of the thin one. k = pixels a unit."""
    ss = 3
    K = k * ss
    broad, thin = bands
    im = art.Image.new("L", (round(size[0] * K), round(size[1] * K)), 0)
    d = art.ImageDraw.Draw(im)
    poly = lambda p, c: d.polygon([(x * K, y * K) for x, y in p], fill=c)  # noqa: E731
    body = _path()
    _band(d, body, 142, K, broad)
    _band(d, body, 56, K, 0)
    poly([(0, 0), (108, 100), (200, 262), (0, 300)], 0)  # slanted front of the jaws
    poly([(0, 592), (1200, 592), (1200, 640), (0, 640)], 0)
    poly([(262, 100), (292, 148), (322, 100)], 0)
    _band(d, [(100, 180), *body[1:]], 11, K, thin)
    poly([(0, 592), (1200, 592), (1200, 640), (0, 640)], 0)
    poly([(55, 181), (106, 163), (98, 181), (106, 199)], thin)
    d.line([(x * K, y * K) for x, y in ((254, 101), (291, 68), (328, 101))], fill=thin, width=round(9 * K), joint="curve")
    # wing
    poly([(545, 350), (672, 130), (692, 104), (722, 84), (760, 75), (1040, 75), (1016, 115), (768, 115), (736, 124), (712, 146), (590, 350)], broad)
    d.line([(x * K, y * K) for x, y in ((612, 350), (738, 162), (760, 145), (790, 138), (1006, 138))], fill=thin, width=round(10 * K), joint="curve")
    poly([(655, 350), (752, 186), (772, 170), (800, 164), (986, 164), (940, 259), (758, 259), (702, 350)], broad)
    for a, b, c in ((445, 482, broad), (513, 524, thin), (558, 597, broad)):  # fore legs
        poly([(a, 525), (b, 525), (b - 42, 592), (a - 42, 592)], c)
    return im.resize((round(size[0] * k), round(size[1] * k)), art.Image.LANCZOS)


BADGE = (172.8, 22.4)
# letter: left and right end, upper and lower edge, mm from the badge's upper left corner
WORD = [("D", 68.3, 79.5, 5.8, 17.5), ("R", 80.4, 90.7, 5.8, 17.5), ("A", 91.8, 103.7, 5.8, 17.5), ("G", 103.3, 114.9, 5.5, 17.9), ("O", 116.0, 128.1, 5.5, 17.9),
        ("N", 128.8, 139.7, 5.8, 17.6), ("3", 142.2, 151.8, 5.7, 17.8), ("2", 151.8, 161.9, 6.0, 17.7)]  # fmt: skip
RAINBOW = [(68.3, (222, 40, 32)), (80, (226, 58, 34)), (89, (234, 104, 40)), (95, (240, 160, 46)), (102, (248, 220, 42)), (110.5, (244, 230, 62)), (114.5, (140, 180, 62)),
           (117, (88, 160, 72)), (121, (6, 130, 84)), (127, (0, 128, 94)), (130, (0, 132, 136)), (135, (0, 128, 218)), (139.7, (0, 120, 240))]  # fmt: skip


def heavy(c, w, h, k, grow):
    """One bold letter filling w x h mm, its strokes thickened by `grow` (x, y) mm."""
    from PIL import ImageFilter

    f = art.font("Nimbus Sans:bold", 600)
    b = f.getbbox(c)
    im = art.Image.new("L", (b[2] - b[0] + 200, b[3] - b[1] + 200), 0)
    art.ImageDraw.Draw(im).text((100 - b[0], 100 - b[1]), c, font=f, fill=255)
    n = max(1, round(grow * im.height / h / 2)) * 2 + 1
    im = im.filter(ImageFilter.MaxFilter(n))
    im = im.crop(im.getbbox())
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def badge(k=15.0):
    w, h = BADGE
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (24, 24, 26))
    s = 32.9 / 1062
    m = dragon(s * k, (255, 0))
    thin = dragon(s * k, (0, 255))
    asp = 17.6 / (517 * s)  # the box is seen at a slant: height as on the badge
    size = (m.width, round(m.height * asp))
    x, y = round((8.8 - 55 * s) * k), round((2.6 - 75 * s * asp) * k)
    im.paste((206, 104, 96), (x, y), thin.resize(size, art.Image.LANCZOS))
    im.paste(RED, (x, y), m.resize(size, art.Image.LANCZOS))
    ramp = art.Image.new("RGB", (im.width, 1), INK)
    for px in range(im.width):
        q = min(max(px / k, RAINBOW[0][0]), RAINBOW[-1][0])
        for (a, ca), (b, cb) in zip(RAINBOW, RAINBOW[1:], strict=False):
            if a <= q <= b:
                ramp.putpixel((px, 0), tuple(round(u + (v - u) * (q - a) / (b - a)) for u, v in zip(ca, cb, strict=True)))
    ramp = ramp.resize(im.size)
    for c, x0, x1, y0, y1 in WORD:
        g = heavy(c, x1 - x0, y1 - y0, k, {"A": 0.3, "3": 0.4, "2": 0.4, "R": 0.35}.get(c, 0.45))
        box = (round(x0 * k), round(y0 * k))
        if c in "32":
            im.paste(INK, box, g)
        else:
            im.paste(ramp.crop((*box, box[0] + g.width, box[1] + g.height)), box, g)
    for s_, x0, x1 in (("DATA", 123.4, 130.7), ("LTD.", 133.4, 139.4)):
        g = words(s_, 1.85, INK, k, x1 - x0, "Nimbus Sans:bold")
        im.paste(g, (round(x0 * k), round(18.75 * k)), g)
    return im.convert("RGBA")


def words(s, cap, color, k, width=None, face="Nimbus Sans"):
    ss = 3
    f = art.font(face, 300)
    f = art.font(face, 300 * cap * k * ss / -f.getbbox("H", anchor="ls")[1])
    b = f.getbbox(s, anchor="ls")
    im = art.Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
    art.ImageDraw.Draw(im).text((-b[0], -b[1]), s, font=f, fill=255, anchor="ls")
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


# --- labels ---------------------------------------------------------------------------


def stick_label(k=12.0):
    """Black and red plate round the stick, 41 x 44 mm: four corner arrows, a red disc behind the opening. 820 x 820 units."""
    ss = 3
    w, h = 41.0, 44.0
    im = art.Image.new("RGB", (round(w * k * ss), round(h * k * ss)), (20, 20, 22))
    d = art.ImageDraw.Draw(im)
    f = lambda x, y: (x / 820 * im.width, y / 820 * im.height)  # noqa: E731
    red = (218, 34, 26)
    for sx in (0, 1):
        for sy in (0, 1):
            p = [(40, 55), (248, 55), (188, 125), (252, 185), (252, 250), (178, 268), (116, 205), (40, 272)]
            d.polygon([f(820 - x if sx else x, 820 - y if sy else y) for x, y in p], fill=red)
    d.ellipse((*f(150, 172), *f(670, 684)), fill=red)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS).convert("RGBA")


def embossed(mask, lit, dark, k, depth=0.12):
    """Relief in the plastic's own colour: a lit upper left and a dark lower right edge."""
    from PIL import ImageChops, ImageFilter

    d = max(1, round(depth * k))
    soft = mask.filter(ImageFilter.GaussianBlur(0.05 * k))
    a = ImageChops.subtract(soft, ImageChops.offset(soft, d, d))
    b = ImageChops.subtract(soft, ImageChops.offset(soft, -d, -d))
    out, under = art.Image.new("RGBA", mask.size, (*lit, 0)), art.Image.new("RGBA", mask.size, (*dark, 0))
    out.putalpha(a)
    under.putalpha(b)
    return art.Image.alpha_composite(under, out)


def stick_badge(k=16.0):
    w, h = 29.0, 16.5
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    s = 25.6 / 1062
    m = dragon(s * k)
    m = m.resize((m.width, round(m.height * 13.2 / (517 * s))), art.Image.LANCZOS)
    im.paste(m, (round((1.7 - 55 * s) * k), round((1.5 - 75 * s) * k)))
    return embossed(im, (92, 96, 102), (2, 2, 3), k)


def psu_text(k=16.0):
    """Raised lettering on the lid of the supply, 31 x 31 mm. 900 units."""
    n = round(31 * k)
    im = art.Image.new("L", (n, n), 0)
    u = 31 * k / 900
    rows = [("DRAGON 32K", 55, 385, 105, 40), ("AC Adaptor", 445, 800, 105, 40), ("Input 240 ~", 60, 262, 236, 40), ("50/60 HZ", 330, 600, 236, 40), ("Output A", 60, 235, 320, 40),
            ("6V ~ 1·5A", 368, 690, 320, 40), ("B", 200, 230, 390, 40), ("28V ~ 250 mA", 340, 780, 390, 40), ("CT", 245, 310, 528, 40), ("Dragon Data Ltd.,", 180, 675, 625, 40),
            ("Swansea", 285, 530, 712, 40), ("Made in Great Britain", 228, 808, 808, 40)]  # fmt: skip
    for s, x0, x1, base, cap in rows:
        f = art.font("Nimbus Sans", 300)
        c = -f.getbbox("H", anchor="ls")[1]
        g = words(s, cap * u / k, (0, 0, 0), k, (x1 - x0) * u / k)
        asc = -f.getbbox(s, anchor="ls")[1] / c * cap
        im.paste(255, (round(x0 * u), round((base - asc) * u)), g.getchannel("A"))
    d = art.ImageDraw.Draw(im)
    lw = max(2, round(0.28 * k))
    sh = [(18, 668), (195, 668), (195, 780), (108, 865), (18, 780), (18, 668), (195, 668)]
    d.line([(x * u, y * u) for x, y in sh], fill=255, width=lw, joint="curve")
    d.ellipse((60 * u, 690 * u, 152 * u, 782 * u), outline=255, width=lw)
    d.ellipse((74 * u, 712 * u, 138 * u, 776 * u), outline=255, width=lw)
    for i in range(4):  # approval mark: bars growing shorter to a point
        d.line([((412 + 22 * i) * u, (460 + 18 * i) * u), ((556 - 22 * i) * u, (460 + 18 * i) * u)], fill=255, width=lw)
    d.line([(470 * u, 445 * u), (478 * u, 535 * u), (505 * u, 520 * u)], fill=255, width=lw)
    return embossed(im, (255, 255, 252), (120, 118, 110), k, 0.1)


def rating(k=12.0):
    """White label underneath, 60 x 42 mm. The number is left out."""
    im = art.Image.new("RGBA", (round(60 * k), round(42 * k)), (236, 236, 236, 255))
    dark = (28, 28, 34)
    # text, left, right, base line, height of a capital: 233 x 162 units
    for s, x0, x1, b, cap, face in (("Dragon Data Ltd., Kenfig Industrial Estate,", 9, 214, 31, 6.4, "Nimbus Sans"), ("Margam, Port Talbot, West Glam. S13 1PE", 8, 216, 43, 6.4, "Nimbus Sans"),
                                    ("Serial No.", 9, 54, 73, 6.4, "Nimbus Sans"), ("DG", 183, 216, 82, 19, "Nimbus Sans Narrow:bold"),
                                    ("USE ONLY WITH POWER UNIT SUPPLIED", 9, 217, 94, 6.4, "Nimbus Sans"), ("Model No. 32K", 17, 87, 114, 6.4, "Nimbus Sans"),
                                    ("Made in Great Britain", 112, 210, 114, 6.4, "Nimbus Sans"), ("Patents applied for", 70, 158, 131, 6.4, "Nimbus Sans")):  # fmt: skip
        q = 60 / 233
        f = art.font(face, 300)
        c = -f.getbbox("H", anchor="ls")[1]
        g = words(s, cap * q, dark, k, (x1 - x0) * q, face)
        im.paste(g, (round(x0 * q * k), round((b + 2) * q * k - (-f.getbbox(s, anchor="ls")[1] / c * cap * q * k))), g)
    art.ImageDraw.Draw(im).line([(9 * 60 / 233 * k, 145 * 60 / 233 * k), (216 * 60 / 233 * k, 145 * 60 / 233 * k)], fill=dark, width=round(0.4 * k))
    return im


def seal(length, k=12.0):
    """Red seal over a case screw, 15.6 mm wide; the print is the same on the longer front ones and the rear ones."""
    im = art.Image.new("RGBA", (round(length * k), round(15.6 * k)), (204, 22, 52, 255))
    for i, (s, w) in enumerate((("Breaking this seal", 24.0), ("invalidates", 14.2), ("the guarantee.", 19.4))):
        g = words(s, 1.85, (250, 232, 234), k, w, "Nimbus Sans:bold")
        im.paste(g, ((im.width - g.width) // 2, round((1.9 + 4.8 * i) * k)), g)
    return im


def artwork(a, tv):
    """All artwork; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    from machines import tv_fidelity14_art

    at = art.Atlas(2048, 1024, bg=(*KEY, 255), pad=6)
    out = {"white": None, "rects": []}
    u0, v0, u1, v1 = at.add(art.Image.new("RGB", (24, 24), KEY))
    out["white"] = [(u0 + u1) / 2, (v0 + v1) / 2] * 2
    for name, _, _, w in keys():
        out["rects"].append(at.add(keytop(name, w)))
    at.im.convert("RGB").save(f"{a}/dragon32_keys.png")
    pics = dict(tv) | {"badge": (badge(), BADGE[1]), "stick": (stick_label(), 44.0), "stickbadge": (stick_badge(), 16.5), "psu": (psu_text(), 31.0), "rating": (rating(), 42.0),
                       "seal": (seal(32.0), 15.6), "sealrear": (seal(27.0), 15.6)}  # fmt: skip
    at = art.Atlas(4096, 1280)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: (q[0] != "badge", -q[1][0].height)):
        out[n] = (at.add(pic), pic.width / pic.height)
    out["swatch"] = {}
    for n, c in {**SWATCH, **tv_fidelity14_art.SWATCH}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    at.im.save(f"{a}/dragon32_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    return out
