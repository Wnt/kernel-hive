"""Printed matter of the Spectravideo SVI-738 (Pillow only; no photo is used): key legends of the international keyboard, the SVI
badge, the name card, embossed signs and contact faces. Places and proportions were read off photos: svi738.sources.md."""

import math

import art
import ports

SWATCH = {"void": "#050506", "black": "#141416", "soft": "#232326", "drive": "#27272a", "drive2": "#121214", "cream": "#cbcac3", "nickel": "#c6c6c2",
          "zinc": "#a79e7c", "white": "#d9d8d2", "pale": "#b7b6ae", "led": "#4a1a1c", "lead": "#19191b", "psu": "#1d1d1f", "rubber": "#1b1b1c",
          "clear": "#c3c2b8", "screw": "#8d8c88"}  # fmt: skip
INK = (24, 38, 44)
LIGHT, GREY = (190, 191, 186), (140, 143, 139)  # the tops of the letter keys; the other tops and every skirt
U = 19.05
TOP = (6.1, 6.4)  # how much smaller the top of a key is than its pitch
X0 = -159.3  # left edge of the key field
ROWS = (123.6, 104.4, 85.3, 66.3, 47.2, 28.2)  # y of the middle of each row on the case
KPPM = 17.0

REG, BOLD, CONDENSED = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow:bold"


def keys():
    """(legend, row, left edge in units, width in units, tone, extra)."""
    out = [(f"F{i + 6}|F{i + 1}", 0, 1.75 * i, 1.75, "g", None) for i in range(5)]
    out += [(s, 0, 8.75 + i, 1, "l" if i < 2 else "g", None) for i, s in enumerate(("bar", "dead", "STOP", "CLS/HM/COPY", "INS/PASTE", "DEL/CUT"))]
    out.append(("ESC", 1, 0.25, 1, "g", "left"))
    out += [(s, 1, 1.25 + i, 1, "l", None) for i, s in enumerate(("!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+="))]
    out.append(("left", 1, 13.25, 1.5, "g", None))
    out.append(("tab", 2, 0, 1.75, "g", None))
    out += [(s, 2, 1.75 + i, 1, "l", None) for i, s in enumerate([*"QWERTYUIOP", "{[", "}]", "~`"])]
    out += [("CTRL", 3, 1, 1, "g", None), *((s, 3, 2 + i, 1, "l", None) for i, s in enumerate([*"ASDFGHJKL", ":;", "\"'"])), ("ENTER", 3, 13, 1.75, "g", None)]
    out += [("SHIFT", 4, 1, 1.5, "g", None), *((s, 4, 2.5 + i, 1, "l", None) for i, s in enumerate([*"ZXCVBNM", "<,", ">.", "?/"])), ("SHIFT", 4, 12.5, 1.5, "g", "right")]
    return [*out, ("GRAPH", 5, 2.5, 1, "g", None), ("CODE", 5, 3.5, 1, "g", None), ("SELECT", 5, 12.5, 1, "g", None)]


def word(s, spec, cap, color, k, width=None, gap=0.0, grow=0.0):
    """Text with capitals `cap` mm high at k pixels a mm, cropped to its ink. `width` mm stretches it, `gap` letter-spaces it (in caps),
    `grow` thickens every stroke by that many mm a side."""
    ss = 4
    probe = art.font(spec, 400)
    y0 = probe.getbbox("H", anchor="ls")[1]
    px = 400 * cap * k * ss / -y0
    f = art.font(spec, px)
    g = gap * cap * k * ss
    fat = {"font": f, "fill": 255, "anchor": "ls", "stroke_width": round(grow * k * ss), "stroke_fill": 255}
    ln = sum(f.getlength(c) + g for c in s)
    im = art.Image.new("L", (round(ln + 2 * px), round(3 * px)), 0)
    d = art.ImageDraw.Draw(im)
    x = px
    if gap:
        for c in s:
            d.text((x, 2 * px), c, **fat)
            x += f.getlength(c) + g
    else:
        d.text((x, 2 * px), s, **fat)
    box = im.getbbox()
    im = im.crop(box)
    w = round(im.width / ss) if width is None else round(width * k)
    im = im.resize((max(1, w), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out, (box[3] - 2 * px) / (k * ss)  # picture, mm below the base line


def drawing(w, h, k, color, fn):
    """fn(draw, scale) paints in white on an h mm high mask, y down."""
    ss = 4
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    fn(art.ImageDraw.Draw(im), k * ss)
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*color, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def arrow(way):
    """Hollow arrow of the tab and the backspace key, 9.6 x 4.4 mm."""
    p = [(0.3, 1.2), (5.7, 1.2), (5.7, 0.35), (9.2, 2.2), (5.7, 4.05), (5.7, 3.2), (0.3, 3.2)]
    if way == "l":
        p = [(9.6 - x, y) for x, y in p]
    return drawing(9.6, 4.4, KPPM, INK, lambda d, s: d.line([(x * s, y * s) for x, y in [*p, p[0], p[1]]], fill=255, width=round(0.36 * s), joint="curve"))


def strokes(lines, w, h, width):
    return drawing(w, h, KPPM, INK, lambda d, s: [d.line([(x * s, y * s) for x, y in ln], fill=255, width=round(width * s), joint="curve") for ln in lines])


def keytop(name, w, tone):
    """Face of one key, 13 mm wide a unit; places are from its upper left corner."""
    k, tw, th = KPPM, w * U - TOP[0], U - TOP[1]
    im = art.Image.new("RGB", (round(tw * k), round(th * k)), LIGHT if tone == "l" else GREY)

    def put(pic, x, y, centre=True):
        im.paste(pic, (round(x * k - (pic.width / 2 if centre else 0)), round(y * k - pic.height / 2)), pic)

    def line(s, spec, cap, x, base, width=None, gap=0.0, centre=True):
        pic, low = word(s, spec, cap, INK, k, width, gap, 0.1)
        im.paste(pic, (round(x * k - (pic.width / 2 if centre else 0)), round((base + low) * k) - pic.height), pic)

    mid = tw / 2
    if name in ("tab", "left"):
        put(arrow("r" if name == "tab" else "l"), mid - (0.7 if name == "tab" else -0.6), 6.0)
    elif name[0] == "F" and "|" in name:
        for s, base in zip(name.split("|"), (5.0, 9.9), strict=True):
            line("F", REG, 3.1, 5.8, base, centre=False)
            line(s[1:], REG, 3.1, 12.6 - (1.7 if len(s) > 2 else 0), base, centre=False)
    elif len(name) == 1:
        line(name, REG, 5.0, mid, 9.0)
    elif len(name) == 2 and name[1].isdigit():
        up = {"*": 3.4, "^": 3.6}.get(name[0], 2.7)
        base = {"*": 5.7, "^": 5.6}.get(name[0], 4.2)
        line(name[0], BOLD if name[0] not in "%^*" else REG, up, mid, base)
        line(name[1], CONDENSED, 4.0, mid, 9.9)
    elif name == "bar":
        put(strokes([[(0.4, 0.2), (0.4, 1.1)], [(0.4, 1.7), (0.4, 2.6)]], 0.8, 2.8, 0.42), mid, 3.4)
        put(strokes([[(0.3, 0.2), (1.7, 2.8)]], 2.0, 3.0, 0.45), mid, 8.6)
    elif name == "dead":
        put(strokes([[(1.0, 0.2), (0.4, 1.3)]], 1.4, 1.5, 0.45), mid - 2.7, 3.2)
        line("¨", BOLD, 3.6, mid + 2.2, 5.0)
        put(strokes([[(0.4, 0.2), (1.0, 1.3)]], 1.4, 1.5, 0.45), mid - 2.7, 8.3)
        put(strokes([[(0.3, 1.7), (1.2, 0.3), (2.1, 1.7)]], 2.4, 2.0, 0.42), mid + 2.2, 8.4)
    elif "/" in name and len(name) > 3:
        cut = name.rindex("/")
        line(name[:cut], REG, 2.55, mid, 4.9, min(11.2, 2.45 * cut) if cut > 3 else 6.6)
        line(name[cut + 1 :], REG, 2.55, mid, 10.0, {"COPY": 7.2, "PASTE": 9.4, "CUT": 7.0}[name[cut + 1 :]])
        ln = 10.4 if cut > 3 else 9.6
        put(strokes([[(0, 0.4), (ln, 0.4)]], ln, 0.8, 0.34), mid, 6.15)
    elif len(name) == 2:
        marks = {"_-": [[(0, 1.0), (5.4, 1.0)], [(1.0, 5.4), (4.4, 5.4)]], "+=": [[(0.7, 1.8), (4.7, 1.8)], [(2.7, 0), (2.7, 3.6)], [(0.9, 5.2), (4.5, 5.2)], [(0.9, 6.5), (4.5, 6.5)]]}
        if name in marks:
            put(strokes(marks[name], 5.4, 7.0, 0.4), mid, 6.2)
        elif name == "~`":
            wave = [(0.3 + 4.0 * i / 20, 1.0 - 0.62 * math.sin(2 * math.pi * i / 20)) for i in range(21)]
            put(strokes([wave], 4.6, 2.0, 0.42), mid + 0.3, 3.2)
            put(strokes([[(0.3, 0.2), (1.0, 1.5)]], 1.4, 1.7, 0.5), mid + 0.3, 7.6)
        else:
            up = {"{": (3.3, 5.0), "}": (3.3, 5.0), "<": (3.4, 4.9), ">": (3.4, 4.9), "?": (3.3, 4.6), ":": (3.4, 4.9), '"': (3.6, 5.6)}[name[0]]
            low = {"[": (3.3, 9.6), "]": (3.3, 9.6), "/": (4.0, 10.0), ",": (4.2, 9.0), ".": (4.2, 9.0), ";": (3.4, 9.6), "'": (3.8, 11.0)}[name[1]]
            line(name[0], REG if name[0] in "<>?" else BOLD, up[0], mid, up[1])
            line(name[1], REG if name[1] == "/" else BOLD, low[0], mid, low[1])
    else:
        spec = {"ESC": (3.0, 8.2, 0.28), "CTRL": (2.35, 7.4, 0.3), "SHIFT": (2.75, 7.6, 0.24)}.get(name)
        if spec:
            line(name, CONDENSED, spec[0], mid - (0.8 if name == "SHIFT" else 0), spec[1], None, spec[2])
        else:
            width = {"STOP": 9.4, "ENTER": 14.4, "GRAPH": 9.4, "CODE": 9.6, "SELECT": 10.0}[name]
            line(name, REG, 3.0 if name in ("STOP", "ENTER", "CODE") else 2.7, mid, 7.6, width)
    return im


def capslock(w, h):
    im = art.Image.new("RGB", (round(w * KPPM), round(h * KPPM)), GREY)
    for s, base in (("CAPS", 4.9), ("LOCK", 8.9)):
        pic, low = word(s, REG, 3.0, INK, KPPM, 9.2, 0, 0.1)
        im.paste(pic, (round((w * KPPM - pic.width) / 2), round((base + low) * KPPM) - pic.height), pic)
    return im


# --- the SVI mark ----------------------------------------------------------------------------------


def svi(d, x, y, s, fill):
    """Mark in units of its height, upper left corner at x, y: a round S, a V with a deep flat notch, an I. Traced from the badge
    (30 pixels high in 1000bit-1) and checked against the one printed on the manual (muu-1000bit-5)."""

    def arc(cx, cy, r, a0, a1, rz=None):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), cy + (rz or r) * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]

    t, m = 0.27, 0.365  # weight of the bars; the middle bar runs from m to 1 - m
    shape = [(0.60, 0.0), (0.60, t), (0.32, t), *arc(0.32, (t + m) / 2, 0.045, 270, 90, (m - t) / 2), (0.55, m), *arc(0.55, (1 + m) / 2, 0.29, -90, 90, (1 - m) / 2),
             (0.07, 1.0), (0.07, 1 - t), (0.52, 1 - t), *arc(0.52, 1 - (t + m) / 2, 0.045, 90, -90, (m - t) / 2), (0.29, 1 - m), *arc(0.29, (1 - m) / 2, 0.29, 90, 270, (1 - m) / 2)]  # fmt: skip
    v = [(0.67, 0), (0.93, 0), (1.14, 0.47), (1.33, 0), (1.58, 0), (1.17, 1.02), (1.11, 1.02)]
    i = [(1.66, 0), (1.97, 0), (1.97, 1.0), (1.66, 1.0)]
    for p in (shape, v, i):
        d.polygon([(x + a * s, y + b * s) for a, b in p], fill=fill)


def badge(w=35.6, h=20.0, k=26.0):
    """Metal badge with a black ground: silver mark, SPECTRAVIDEO below it, TM."""
    ss = 3
    im = art.Image.new("RGB", (round(w * k * ss), round(h * k * ss)), (17, 17, 20))
    d = art.ImageDraw.Draw(im)
    s = k * ss
    svi(d, 6.4 * s, 2.2 * s, 11.5 * s, (202, 204, 206))
    im = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    t, _ = word("SPECTRAVIDEO", BOLD, 2.45, (224, 228, 226), k, 23.3)
    im.paste(t, (round(6.3 * k), round(15.6 * k)), t)
    t, _ = word("TM", BOLD, 0.8, (170, 176, 174), k)
    im.paste(t, (round(30.0 * k), round(2.8 * k)), t)
    return im.convert("RGBA")


def michroma(s, cap, color, k, width):
    """Wide technical capitals (Michroma, open font) for X'PRESS."""
    import os

    path = os.path.join(os.environ.get("HQ_FONTS", ""), "Michroma.ttf")
    if not os.path.exists(path):
        return word(s, BOLD, cap, color, k, width)
    f = art.ImageFont.truetype(path, 300)
    b = f.getbbox(s, anchor="ls", stroke_width=9)
    im = art.Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
    art.ImageDraw.Draw(im).text((-b[0], -b[1]), s, font=f, fill=255, anchor="ls", stroke_width=9, stroke_fill=255)
    im = im.resize((round(width * k), round(cap * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out, 0.0


# --- moulded signs: a lit upper left and a dark lower right edge ------------------------------------------------


def embossed(mask, k, depth=0.12, lit=0.95, dark=0.75):
    from PIL import ImageChops, ImageFilter

    d = max(1, round(depth * k))
    soft = mask.filter(ImageFilter.GaussianBlur(0.05 * k))
    a = ImageChops.subtract(soft, ImageChops.offset(soft, d, d))
    b = ImageChops.subtract(soft, ImageChops.offset(soft, -d, -d))
    out = art.Image.new("RGBA", mask.size, (250, 249, 243, 0))
    out.putalpha(a.point(lambda v: round(v * lit)))
    under = art.Image.new("RGBA", mask.size, (70, 68, 58, 0))
    under.putalpha(b.point(lambda v: round(v * dark)))
    ground = art.Image.new("RGBA", mask.size, (112, 106, 86, 0))  # keeps lines along the light visible
    ground.putalpha(soft.point(lambda v: round(v * 0.3)))
    return art.Image.alpha_composite(ground, art.Image.alpha_composite(under, out))


def sign(w, h, fn, k=20.0):
    im = art.Image.new("L", (round((w + 1) * k), round((h + 1) * k)), 0)
    fn(art.ImageDraw.Draw(im), lambda *p: [((x + 0.5) * k, (y + 0.5) * k) for x, y in p], k)
    return embossed(im, k), h + 1


def signs():
    ln = 0.36

    def path(d, at, k, *paths):
        for p in paths:
            d.line(at(*p), fill=255, width=round(ln * k), joint="curve")

    def frame(d, at, k, x0, y0, x1, y1):
        path(d, at, k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), (x1, y0)])

    def ring(d, at, k, x, y, r, w=ln, fill=255):
        d.ellipse(at((x - r, y - r), (x + r, y + r)), outline=fill, width=round(w * k))

    def text(d, at, k, s, x, y, cap, spec=BOLD, width=None):
        pic, _ = word(s, spec, cap, (255, 255, 255), k, width)
        d._image.paste(255, tuple(round(q) for q in at((x, y))[0]), pic.getchannel("A"))

    def io(d, at, k):
        d.rectangle(at((0, 0), (13.4, 13.2)), fill=120)
        text(d, at, k, "I/O", 2.7, 0.9, 4.0, width=9.0)

    def disk(d, at, k):
        d.rectangle(at((0, 0), (13.2, 13.2)), fill=120)
        path(d, at, k, [(1.7, 0.1), (1.7, 3.9), (11.0, 3.9), (11.0, 0.1)])
        d.rectangle(at((3.6, 1.0), (4.6, 2.8)), fill=255)
        ring(d, at, k, 6.8, 6.7, 1.7)
        d.rectangle(at((11.3, 10.4), (11.9, 11.4)), fill=255)

    def joysticks(d, at, k):
        text(d, at, k, "1", 0, 3.6, 3.4, REG)
        path(d, at, k, [(3.0, 5.4), (10.4, 5.4)], [(20.6, 5.4), (28.0, 5.4)])
        text(d, at, k, "2", 30.0, 3.6, 3.4, REG)
        d.polygon(at((12.6, 5.0), (18.4, 5.0), (19.2, 7.2), (11.8, 7.2)), fill=230)
        d.polygon(at((15.2, 5.0), (14.6, 1.4), (13.5, 0.2), (14.5, 0), (16.2, 1.8), (17.0, 5.0)), fill=230)

    def cassette(d, at, k):
        frame(d, at, k, 0, 0, 7.4, 4.4)
        ring(d, at, k, 2.2, 2.3, 0.95)
        ring(d, at, k, 5.2, 2.3, 0.95)
        path(d, at, k, [(2.2, 1.4), (5.2, 1.4)])

    def floppy(d, at, k):
        frame(d, at, k, 0, 0, 5, 5)
        path(d, at, k, [(1.2, 0), (1.2, 1.5), (3.8, 1.5), (3.8, 0)])
        ring(d, at, k, 2.5, 2.9, 0.7)

    def printer(d, at, k):
        frame(d, at, k, 0, 2.2, 6.4, 4.6)
        path(d, at, k, [(1.2, 2.2), (1.2, 0), (5.2, 0), (5.2, 2.2)], [(1.0, 4.6), (0.4, 5.6), (6.0, 5.6), (5.4, 4.6)])

    def channel(d, at, k):
        text(d, at, k, "3", 0, 0.1, 1.9)
        text(d, at, k, "ch", 7.0, 0.0, 1.9)
        text(d, at, k, "4", 15.4, 0.1, 1.9)
        path(d, at, k, [(2.5, 1.1), (5.9, 1.1)], [(11.0, 1.1), (14.4, 1.1)])

    def tv(d, at, k):
        frame(d, at, k, 0, 1.4, 6.2, 5.4)
        frame(d, at, k, 0.8, 2.1, 4.3, 4.7)
        path(d, at, k, [(1.8, 0), (3.1, 1.4), (4.4, 0)], [(5.2, 2.4), (5.2, 3.0)])

    def monitor(d, at, k):
        frame(d, at, k, 0, 0, 5.4, 4.2)
        path(d, at, k, [(1.0, 5.2), (4.4, 5.2)])

    def note(d, at, k):
        frame(d, at, k, 0, 0, 5.0, 5.0)
        path(d, at, k, [(2.0, 3.8), (2.0, 1.2), (3.8, 1.0), (3.8, 3.4)])
        for x, y in ((1.7, 3.8), (3.5, 3.4)):
            d.ellipse(at((x - 0.5, y - 0.4), (x + 0.4, y + 0.4)), fill=255)

    def mains(d, at, k):
        path(d, at, k, [(0.4 + 5.2 * i / 20, 1.4 - 1.1 * math.sin(2 * math.pi * i / 20)) for i in range(21)])

    def power(d, at, k):
        text(d, at, k, "I/O", 0, 0, 3.0, width=6.6)

    def serial(d, at, k):
        text(d, at, k, "RS-232", 0, 0, 1.9, width=9.0)

    def tri(p):
        return lambda d, at, k: path(d, at, k, [*p, p[0], p[1]])

    out = {n: sign(w, h, f) for n, w, h, f in (
        ("io", 13.4, 13.2, io), ("disk", 13.2, 13.2, disk), ("joysticks", 32.6, 7.2, joysticks), ("cassette", 7.4, 4.4, cassette), ("floppy", 5, 5, floppy),
        ("printer", 6.4, 5.6, printer), ("channel", 17, 2.2, channel), ("tv", 6.2, 5.4, tv), ("monitor", 5.4, 5.2, monitor), ("note", 5, 5, note),
        ("mains", 6, 2.8, mains), ("power", 6.8, 3.0, power), ("serial", 9.2, 2.0, serial),
        ("up", 5.8, 2.9, tri([(0.3, 2.7), (2.9, 0.3), (5.5, 2.7)])), ("down", 5.8, 2.9, tri([(0.3, 0.3), (2.9, 2.7), (5.5, 0.3)])),
        ("lt", 2.9, 5.4, tri([(2.7, 0.3), (0.3, 2.7), (2.7, 5.1)])), ("rt", 2.9, 5.4, tri([(0.3, 0.3), (2.7, 2.7), (0.3, 5.1)])))}  # fmt: skip
    k = 20.0
    t, _ = michroma("X'PRESS", 4.4, (255, 255, 255), k, 38.0)
    im = art.Image.new("L", (round(39 * k), round(5.4 * k)), 0)
    im.paste(255, (round(0.5 * k), round(0.5 * k)), t.getchannel("A"))
    out["xpress"] = (embossed(im, k, 0.16), 5.4)
    return out


# --- rear --------------------------------------------------------------------------------------------------------------


def card(w=38.0, h=14.6, k=22.0):
    """Yellow name card: NAME and I.D. with ruled lines."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (234, 198, 48))
    d = art.ImageDraw.Draw(im)
    for s, x, base in (("NAME:", 2.0, 4.6), ("I.D.", 2.0, 9.9)):
        t, _ = word(s, BOLD, 1.55, (32, 28, 18), k, 6.6 if s[0] == "N" else 3.4)
        im.paste(t, (round(x * k), round(base * k) - t.height), t)
    for x0, y in ((9.4, 4.5), (2.0, 7.3), (6.2, 9.9), (2.0, 12.8)):
        d.line([(x0 * k, y * k), ((w - 2.6) * k, y * k)], fill=(32, 28, 18), width=round(0.3 * k))
    return im.convert("RGBA")


def centronics(w=21.0, h=9.4):
    """14-way Amphenol socket: a tongue with seven contacts above and below."""
    s = [(0, 0, w - 1.6, h - 1.8, (7, 7, 8)), (0, 0, w - 4.4, 3.7, (30, 30, 33))]
    for i in range(7):
        s += [((i - 3) * 2.16, z, 1.0, 0.7, (178, 170, 140)) for z in (2.05, -2.05)]
    return ports.face_art(w, h, slots=s)


def din8(d=13.4, k=40):
    """8-pin DIN socket (tape): short radial slots, seven on an arc that opens downwards on the socket's upper half and one in
    the middle; the key notch is at the top."""
    im = art.Image.new("RGB", (round(d * k), round(d * k)), (38, 40, 46))
    dr = art.ImageDraw.Draw(im)

    def at(r, deg):
        return (d / 2 + r * math.cos(math.radians(deg))) * k, (d / 2 - r * math.sin(math.radians(deg))) * k

    def slot(deg, r0, r1, w, c, off=0.0):
        pts = [(x, y + off * k) for x, y in (at(r0, deg), at(r1, deg))]
        dr.line(pts, fill=c, width=round(w * k))
        for x, y in pts[:1]:
            dr.ellipse((x - w * 0.75 * k, y - w * 0.75 * k, x + w * 0.75 * k, y + w * 0.75 * k), fill=c)

    for c, off in (((92, 95, 102), 0.14), ((4, 4, 5), 0.0)):
        for a in (-131, -90, -45, 0, 45, 90, 131):
            slot(270 + a, 2.9, 4.5, 0.75, c, off)
        slot(270, 0.0, 0.8, 0.75, c, off)
        dr.rectangle((*(v * k for v in (d / 2 - 1.2, 0.3 + off)), *(v * k for v in (d / 2 + 1.2, 2.0 + off))), fill=c)
    return im


def msx(w=17.7, h=7.7, k=30.0):
    """The blue MSX badge: slanted white letters that touch each other, drawn as strokes."""
    ss = 3
    im = art.Image.new("RGB", (round(w * k * ss), round(h * k * ss)), (14, 136, 176))
    d = art.ImageDraw.Draw(im)
    s = k * ss

    def line(pts, wide):
        p = [((x + 0.32 * (6.3 - y)) * s, y * s) for x, y in pts]
        d.line(p, fill=(240, 243, 243), width=round(wide * s), joint="curve")

    line([(2.4, 6.4), (2.4, 1.4)], 1.35)
    line([(2.5, 1.7), (4.3, 5.6), (5.8, 1.7)], 1.2)
    line([(5.9, 1.4), (5.9, 6.4)], 1.35)
    line([(10.9, 1.95), (7.7, 1.95), (7.4, 2.9), (7.9, 3.8), (10.1, 3.8), (10.5, 4.8), (10.1, 5.75), (6.9, 5.75)], 1.25)
    line([(10.9, 1.3), (14.6, 6.4)], 1.5)
    line([(14.6, 1.3), (10.9, 6.4)], 1.5)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS).convert("RGBA")


def psu_label(w=59.0, h=67.0, k=17.0):
    """Aluminium label of the TP-259 adaptor, the Finnish version with one approval mark."""
    ink = (26, 26, 28)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), 1.6 * k, fill=(186, 186, 184, 255))
    svi(d, 17.9 * k, 3.9 * k, 10.3 * k, ink)

    def put(pic, x, y):
        im.alpha_composite(pic, (round(x * k - pic.width / 2), round(y * k)))

    t, _ = word("TM", REG, 0.8, ink, k)
    put(t, 41.2, 3.9)
    t, _ = word("SPECTRAVIDEO", BOLD, 1.75, ink, k, 22.0)
    put(t, 28.9, 15.8)
    for s, y, wide in (("MODEL : TP-259", 20.2, 22.6), ("AC/AC ADAPTOR", 24.5, 23.6), ("INPUT : 220 V~ / 50 Hz / 40 W", 28.9, 38.8), ("OUTPUT : 16 V~ / 2 A", 33.6, 29.6),
                       ("TEKNOPISTE  OY", 49.6, 24.8), ("KUUSISAARENTIE 3", 54.8, 30.8), ("00340 HELSINKI", 60.1, 26.0)):  # fmt: skip
        t, _ = word(s, REG, 2.75, ink, k, wide)
        put(t, 29.3, y)
    d.ellipse([v * k for v in (14.4, 38.6, 22.4, 46.6)], outline=ink, width=round(0.2 * k))
    t, _ = word("FI", BOLD, 2.5, ink, k, 4.2)
    put(t, 18.4, 41.3)
    d.rectangle([v * k for v in (37.0, 38.6, 44.8, 46.4)], outline=ink, width=round(0.45 * k))
    d.rectangle([v * k for v in (39.1, 40.7, 42.7, 44.3)], outline=ink, width=round(0.45 * k))
    return im


# --- underside and handle: in an atlas of their own with the adaptor label ------------------------------------------------------------


def outlined(mask, k, w):
    """Only the outline of a mask, `w` mm wide."""
    from PIL import ImageChops, ImageFilter

    n = max(1, round(w * k / 2)) * 2 + 1
    return ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(n)), mask.filter(ImageFilter.MinFilter(n)))


def under_name(w=151.0, h=20.0, k=13.0):
    """X'PRESS in raised outlined capitals."""
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    t, _ = michroma("X'PRESS", 17.6, (255, 255, 255), k, 148.0)
    im.paste(255, (round(1.5 * k), round(1.2 * k)), t.getchannel("A"))
    return embossed(outlined(im, k, 0.7), k, 0.16)


def under_plate(w=153.0, h=25.0, k=13.0):
    """The maker's plate: raised letters; the strip for the serial number is left blank."""
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    d = art.ImageDraw.Draw(im)

    def put(s, x, y, cap=1.3, wide=None):
        t, _ = word(s, BOLD, cap, (255, 255, 255), k, wide)
        im.paste(255, (round(x * k), round(y * k)), t.getchannel("A"))

    m = art.Image.new("L", im.size, 0)
    svi(art.ImageDraw.Draw(m), 8.0 * k, 3.4 * k, 11.6 * k, 255)
    m = outlined(m, k, 0.6)
    im.paste(255, (0, 0), m)
    put("TM", 31.6, 3.2, 0.9)
    put("SPECTRAVIDEO", 7.4, 17.6, 2.3, 23.6)
    for s, y in (("SPECTRAVIDEO INTERNATIONAL LIMITED", 2.4), ("MODEL: X'PRESS", 4.9), ("SERIAL NO.:", 7.4), ("(C) 1985 SPECTRAVIDEO INTERNATIONAL LIMITED", 11.6), ("PATENT PENDING", 14.1), ("MADE IN HONG KONG", 16.6)):
        put(s, 37.0, y)
    for s, y in (("FCC ID:", 3.0), ("SPECTRAVIDEO INTERNATIONAL LIMITED", 5.2), ("MADE IN HONG KONG", 7.4), ("CERTIFIED TO COMPLY WITH CLASS B LIMITS, PART 15", 12.4),
                 ("OF FCC RULES. SEE INSTRUCTIONS IF INTERFERENCE", 14.7), ("TO RADIO RECEPTION IS SUSPECTED.", 17.0)):  # fmt: skip
        put(s, 94.5, y)
    d.rectangle([v * k for v in (93.2, 1.7, 131.5, 9.7)], outline=255, width=round(0.45 * k))
    d.rectangle([v * k for v in (0.3, 0.3, w - 0.3, h - 0.3)], outline=255, width=round(0.5 * k))
    out = embossed(im, k, 0.12)
    q = art.ImageDraw.Draw(out)
    q.rectangle([v * k for v in (53.0, 6.6, 88.5, 10.4)], fill=(142, 146, 176, 255))
    q.ellipse([v * k for v in (134.4, 1.4, 146.6, 9.6)], fill=(186, 172, 112, 255), outline=(40, 38, 30, 255), width=round(0.3 * k))
    for s, y, cap in (("Q.C.", 2.9, 1.3), ("PASSED", 5.1, 1.7)):
        t, _ = word(s, BOLD, cap, (34, 32, 26), k)
        out.alpha_composite(t, (round(140.5 * k - t.width / 2), round(y * k)))
    return out


def bar_name(w=102.0, h=13.0, k=13.0):
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    t, _ = michroma("X'PRESS", 11.4, (255, 255, 255), k, 100.0)
    im.paste(255, (round(1.0 * k), round(0.8 * k)), t.getchannel("A"))
    return embossed(outlined(im, k, 0.7), k, 0.16)


def artwork(a, tv, tvswatch):
    """Key atlas and decal atlas; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    at = art.Atlas(2048, 2048, bg=(*GREY, 255), pad=6)
    out = {"keys": [], "swatch": {}}
    for n, c in (("l", LIGHT), ("g", GREY)):
        u0, v0, u1, v1 = at.add(art.Image.new("RGB", (24, 24), c))
        out["plain_" + n] = ((u0 + u1) / 2, (v0 + v1) / 2) * 2
    for name, _, _, w, tone, _ in keys():
        out["keys"].append(at.add(keytop(name, w, tone)))
    out["caps"] = at.add(capslock(U - TOP[0], 11.6))
    at.im.convert("RGB").save(f"{a}/svi738_keys.png")

    blue = (58, 120, 200)
    pics = {**tv, **signs(), "badge": (badge(), 20.0), "card": (card(), 14.6), "msx": (msx(), 7.7)}
    pics["db9"] = (ports.face_art(17.3, 8.7, [(-x, z, r) for x, z, r in ports.rows(9)], bg=blue).convert("RGBA"), 8.7)
    pics["db25"] = (ports.face_art(39.3, 8.7, [(-x, z, r) for x, z, r in ports.rows(25)], bg=blue).convert("RGBA"), 8.7)
    pics["cen"] = (centronics().convert("RGBA"), 9.4)
    pics["din8"] = (din8().convert("RGBA"), 13.4)
    at = art.Atlas(2048, 2048)
    for n, c in {**SWATCH, **tvswatch}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/svi738_decals.png")
    low = {"underxpress": (under_name(), 20.0), "underplate": (under_plate(), 25.0), "barxpress": (bar_name(), 13.0), "psulabel": (psu_label(), 67.0)}
    at = art.Atlas(2048, 2048)
    for n, (pic, _) in low.items():
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/svi738_under.png")
    out["h"] = {n: h for n, (_, h) in {**pics, **low}.items()}  # millimetres
    return out
