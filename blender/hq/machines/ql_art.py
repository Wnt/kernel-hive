"""Printed matter of the Sinclair QL, its monitor and a Microdrive cartridge (Pillow only; no photo is
used). Letters are drawn; places and heights in millimetres are in ql.sources.md. The raised "sinclair"
is the outline traced for the Spectrum: the QL carries the same mark (checked beside gallery 03).
"""

import math

import art
from machines import spectrum_art as sp

P = 18.85  # pitch of the keys, and of the grooves across the case
R, CHORD, LIFT = 7.65, 5.1, 0.7  # round keytop: radius, flat rear side above its middle, middle above the key's
BLACK = (20, 21, 23)
WHITE = (232, 231, 224)
KPPM = 13.5
SWATCH = {"void": "#040405", "black": "#151517", "soft": "#232426", "rubber": "#4a4b4a", "gold": "#a58c4c", "wire": "#6b5539", "tan": "#6f6443", "steel": "#8e8f8d", "ivory": "#cdc39a",
          "led": "#6d1218", "amber": "#4a4318", "lead": "#17181a", "grey": "#55585b", "plug": "#dcdad2", "red": "#a3231d", "brass": "#b9a060", "white": "#d8d7d0"}  # fmt: skip


def keys():
    """(name, x of the left edge, row from the rear, width) in key pitches from the main block's corner."""
    out = [(f"F{i + 1}", -1.363, i, 1) for i in range(5)]

    def row(r, x, ents):
        for e in ents:
            n, w = e if isinstance(e, tuple) else (e, 1)
            out.append((n, x, r, w))
            x += w

    row(0, 0, ["ESC", *"1234567890", "-", "=", "£", "\\"])
    row(1, 0, [("TABULATE", 1.5), *"QWERTYUIOP", "[", "]"])
    row(2, 0, [("CAPS LOCK", 1.75), *"ASDFGHJKL", ";", "'", ("ENTER", 1.75)])
    row(3, 0, [("SHIFT", 2.25), *"ZXCVBNM", ",", ".", "/", ("SHIFT", 2.25)])
    row(4, 0, [("CTRL", 1.75), "left", "right", ("SPACE", 7), "up", "down", ("ALT", 1.75)])
    return out


UPPER = {"1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(", "0": ")", "-": "_", "=": "+", "£": "~", "\\": "|", "[": "{", "]": "}",
         ";": ":", "'": '"', ",": "<", ".": ">", "/": "?"}  # fmt: skip
WORDS = {"TABULATE": 18.8, "CAPS LOCK": 21.0, "SHIFT": 10.7, "CTRL": 9.6, "ALT": 6.2, "ENTER": 11.8, "ESC": 7.2, "F1": 4.2, "F2": 4.4, "F3": 4.4, "F4": 4.6, "F5": 4.4}


def glyph(s, cap, k, weight=0.0, bold=False, width=None):
    """White text, cropped to its ink; `weight` mm of extra stroke. (picture, ink below the base line, mm)"""
    ss = 4
    f = art.font("Nimbus Sans:bold" if bold else "Nimbus Sans", 100)
    f = art.font("Nimbus Sans:bold" if bold else "Nimbus Sans", 100 * cap * k * ss / -f.getbbox("H", anchor="ls")[1])
    im = art.Image.new("L", (round(f.getlength(s) + 4 * cap * k * ss), round(4 * cap * k * ss)), 0)
    base = 2.5 * cap * k * ss
    art.ImageDraw.Draw(im).text((cap * k * ss, base), s, font=f, fill=255, anchor="ls", stroke_width=round(weight * k * ss))
    b = im.getbbox()
    im = im.crop(b)
    w = im.width / ss if width is None else width * k
    return im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS), (b[3] - base) / (k * ss)


def arrow(way, k):
    ss, w, h = 6, 7.6, 5.6
    p = [(0.3, 1.75), (4.0, 1.75), (4.0, 0.4), (7.2, 2.8), (4.0, 5.2), (4.0, 3.85), (0.3, 3.85)]
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    q = [(x * k * ss, y * k * ss) for x, y in p]
    art.ImageDraw.Draw(im).line([*q, q[0], q[1]], fill=255, width=round(0.5 * k * ss), joint="curve")
    im = im.rotate({"right": 0, "up": 90, "left": 180, "down": 270}[way], expand=True)
    return im.resize((round(im.width / ss), round(im.height / ss)), art.Image.LANCZOS)


def strokes(lines, k, t):
    """White straight strokes, `t` mm thick with cut ends; points in mm, y up, from the middle."""
    ss, h = 6, 2.4
    im = art.Image.new("L", (round(2 * h * k * ss),) * 2, 0)
    d = art.ImageDraw.Draw(im)
    for ln in lines:
        d.line([((x + h) * k * ss, (h - y) * k * ss) for x, y in ln], fill=255, width=round(t * k * ss), joint="curve")
    return im.resize((round(im.width / ss),) * 2, art.Image.LANCZOS)


def slants(xs, k):
    """The slanted ticks of ' and ": broad above, narrow below."""
    ss, h = 6, 2.4
    im = art.Image.new("L", (round(2 * h * k * ss),) * 2, 0)
    d = art.ImageDraw.Draw(im)
    for x in xs:
        d.polygon([((x + u + h) * k * ss, (h - v) * k * ss) for u, v in ((-0.05, 0.8), (0.72, 0.8), (-0.1, -0.8), (-0.55, -0.8))], fill=255)
    return im.resize((round(im.width / ss),) * 2, art.Image.LANCZOS)


def top_box(name, w):
    """Part of the keytop that is drawn: x0, y0, x1, y1 from the middle of the key (y up)."""
    if name == "ENTER":
        return -w * P / 2 + 1, -8.5, w * P / 2 - 1, P + 8.5
    h = w * P / 2 - 1.7
    return -h, LIFT - R, h, LIFT + CHORD


def keytop(name, w):
    k = KPPM
    x0, y0, x1, y1 = top_box(name, w)
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), BLACK)

    def put(pic, cx, cy):
        im.paste(WHITE, (round((cx - x0) * k - pic.width / 2), round((y1 - cy) * k - pic.height / 2)), pic)

    if name in WORDS:
        if name == "ESC":
            put(glyph("©", 3.9, k, 0.08)[0], 0, 3.1)
            put(glyph("ESC", 2.35, k, bold=True, width=7.2)[0], 0, -2.3)
        else:
            put(glyph(name, 2.5, k, bold=True, width=WORDS[name])[0], 0, 0)
    elif name in ("left", "right", "up", "down"):
        put(arrow(name, k), 0, 0)
    elif name == "'":
        put(slants((-0.65, 0.6), k), 0, 3.3)
        put(slants((0,), k), 0, -1.7)
    elif name in UPPER:
        up = UPPER[name]
        dy = {"_": 4.2, "~": 3.6, '"': 4.0, "*": 3.4}.get(up, 3.1)
        cap = {"*": 5.4, "^": 5.0, "@": 3.1, "(": 3.0, ")": 3.0, "{": 3.0, "}": 3.0, "|": 3.0, "<": 4.2, ">": 4.2, "~": 5.0, "_": 5.2, "+": 4.2}.get(up, 3.3)
        put(glyph(up, cap, k, 0.075)[0], 0, dy)
        if name in "[]":
            s = 1 if name == "[" else -1
            put(strokes([[(s * 1.05, 1.15), (-s * 0.7, 1.15), (-s * 0.7, -1.15), (s * 1.05, -1.15)]], k, 0.6), 0, -2.4)
            return im
        low = "–" if name == "-" else name
        cap = {"[": 3.0, "]": 3.0, "\\": 3.2, "/": 3.2, "=": 4.0, "'": 3.6, ",": 4.4, ".": 4.4}.get(name, 3.45)
        put(glyph(low, cap, k, 0.05)[0], 0, {"'": -1.6, ",": -2.6, ".": -2.0}.get(name, -2.5))
    else:
        put(glyph(name, 5.45, k, 0.04)[0], 0, 0)
    return im


def ink(s, cap, color, k, width=None, bold=True, font="Nimbus Sans"):
    if font != "Nimbus Sans":
        f = art.font(font, 100)
        f = art.font(font, 400 * cap * k / -f.getbbox("H", anchor="ls")[1])
        b = f.getbbox(s)
        im = art.Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0)
        art.ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), s, font=f, fill=255)
        im = im.resize((max(1, im.width // 4), max(1, im.height // 4)), art.Image.LANCZOS)
    else:
        im = glyph(s, cap, k, 0, bold, width)[0]
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def paste(im, pic, cx, cy, k):
    """Centre of `pic` at (cx, cy) mm from the upper left corner."""
    im.paste(pic, (round(cx * k - pic.width / 2), round(cy * k - pic.height / 2)), pic)


def din_face():
    """8-pin DIN socket: the round insert with its flared contacts; mirrored side is the solder side."""
    k, d = 24 * 2, 13.4
    im = art.Image.new("RGB", (round(d * k),) * 2, (58, 59, 62))
    g = art.ImageDraw.Draw(im)
    pins = [(-2.5, 1.9, 25), (2.9, 1.9, -25), (-4.0, -0.7, -12), (4.0, -0.7, 12), (-2.6, -2.9, -58), (2.6, -2.9, 58), (0, 0.15, 90), (0, -4.1, 90)]
    for x, y, a in pins:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))

        def pt(u, v, x=x, y=y, c=c, s=s):
            return (x + u * c - v * s + d / 2) * k, (d / 2 - (y + u * s + v * c)) * k

        g.polygon([pt(-1.35, -0.42), (pt(1.35, -0.42)), pt(1.35, 0.42), pt(-1.35, 0.42)], fill=(5, 5, 6))
        q = pt(0, 0)
        g.ellipse((q[0] - 0.75 * k, q[1] - 0.75 * k, q[0] + 0.75 * k, q[1] + 0.75 * k), fill=(5, 5, 6))
        g.ellipse((q[0] - 0.32 * k, q[1] - 0.32 * k, q[0] + 0.32 * k, q[1] + 0.32 * k), fill=(46, 46, 46))
    g.rectangle(((d / 2 - 1.4) * k, 0, (d / 2 + 1.4) * k, 1.5 * k), fill=(4, 4, 5))
    return im.resize((im.width // 2,) * 2, art.Image.LANCZOS).convert("RGBA")


def cartridge_label():
    k, w, h = 20.0, 30.6, 19.8
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (206, 206, 202, 255))
    dark = (38, 37, 38)
    art.ImageDraw.Draw(im).rectangle((13.6 * k, 0, 28.0 * k, 6.2 * k), fill=(*dark, 255))
    paste(im, sp.sinclair_pic(13.2, (222, 222, 217), k), 20.8, 3.7, k)
    paste(im, ink("QL·Easel", 2.7, dark, k, font="Lato:medium"), 15.6, 11.4, k)
    paste(im, ink("© 1984 PSION Ltd", 1.35, dark, k, font="Lato:medium"), 15.6, 16.6, k)
    return im


def spine_label():
    k, w, h = 20.0, 31.0, 4.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (206, 206, 202, 255))
    paste(im, ink("QL·Easel", 2.0, (38, 37, 38), k, font="Lato:medium"), w / 2, h / 2, k)
    return im


def vision():
    """Small framed mark beside "sinclair" on the monitor."""
    k, w, h = 24.0, 11.0, 9.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*WHITE, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0.15 * k, 0.15 * k, (w - 0.15) * k, (h - 0.15) * k), radius=0.7 * k, outline=(170, 176, 182, 255), width=round(0.22 * k))
    paste(im, ink("VISION", 1.35, WHITE, k, 8.2), w / 2, 2.2, k)
    paste(im, ink("QL", 3.6, WHITE, k, bold=False), w / 2, 6.0, k)
    return im


def onoff():
    k, w, h = 24.0, 5.0, 7.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*WHITE, 0))
    d = art.ImageDraw.Draw(im)
    full = (*WHITE, 255)
    for y, up in ((0.2, 0.55), (3.9, 1.0)):  # pushed in and out
        d.rectangle((1.4 * k, (y + 1.0 - up) * k, 3.6 * k, (y + 1.1) * k), fill=full)
        d.rectangle((0.5 * k, (y + 1.1) * k, 4.5 * k, (y + 1.35) * k), fill=full)
    paste(im, ink("ON", 1.25, WHITE, k), w / 2, 2.6, k)
    paste(im, ink("OFF", 1.25, WHITE, k), w / 2, 6.4, k)
    return im


UNDER = ("SINCLAIR QL Professional Computer.", "No user serviceable parts inside.", "Use only approved AC adaptor.", "Designed in Cambridge, England", "by SINCLAIR Research Ltd. made in UK",
         "© 1983 SINCLAIR Research Ltd.", "Patent Applications, Design Applications")  # fmt: skip


def underside():
    k, w, h = 13.0, 77.0, 28.0
    rows = []
    for i, s in enumerate(UNDER):
        pic = ink(s, 2.3, (0, 0, 0), k, bold=False)
        rows.append((pic, h - 4 * i - 3.2))
    from PIL import ImageChops, ImageFilter

    mask = art.Image.new("L", (round(w * k), round(h * k)), 0)
    for pic, low in rows:
        mask.paste(255, (0, round((h - low) * k) - pic.height), pic.getchannel("A"))
    d = 2
    soft = mask.filter(ImageFilter.GaussianBlur(0.6))
    out = art.Image.new("RGBA", mask.size, (205, 205, 207, 0))
    out.putalpha(ImageChops.subtract(soft, ImageChops.offset(soft, d, d)).point(lambda v: min(255, round(v * 1.1))))
    low = art.Image.new("RGBA", mask.size, (3, 3, 4, 0))
    low.putalpha(ImageChops.subtract(soft, ImageChops.offset(soft, -d, -d)).point(lambda v: min(255, round(v * 1.2))))
    return art.Image.alpha_composite(low, out)


def ql(width=12.9):
    """Raised "QL" as outlines in mm: light even strokes, the tail of the Q runs on as the foot of the L."""
    k, ss = 40, 1
    im = art.Image.new("L", (round(width * k), round(8.4 * k)), 0)
    d = art.ImageDraw.Draw(im)
    t = 1.05
    d.ellipse((0, 0, 7.5 * k, 7.5 * k), fill=255)
    d.ellipse((t * k, t * k, (7.5 - t) * k, (7.5 - t) * k), fill=0)
    d.polygon([(4.2 * k, 4.9 * k), (5.5 * k, 4.9 * k), (8.2 * k, 8.3 * k), (6.9 * k, 8.3 * k)], fill=255)
    d.rectangle((8.3 * k, 0.1 * k, (8.3 + t) * k, 7.5 * k), fill=255)
    d.rectangle((8.3 * k, (7.5 - t) * k, 12.8 * k, 7.5 * k), fill=255)
    px = im.load()
    out = []
    for p in sp.trace([[px[x, y] > 127 for x in range(im.width)] for y in range(im.height)]):
        far = max(range(len(p)), key=lambda i: (p[i][0] - p[0][0]) ** 2 + (p[i][1] - p[0][1]) ** 2)
        q = sp.simplify(p[: far + 1], 1.6)[:-1] + sp.simplify([*p[far:], p[0]], 1.6)[:-1]
        out.append([(x / k / ss, 7.5 - y / k / ss) for x, y in q])
    return out


def artwork(a):
    at = art.Atlas(2048, 2048, bg=(*BLACK, 255), pad=6)
    out = {"keys": []}
    pics = [(i, keytop(n, w)) for i, (n, _, _, w) in enumerate(keys()) if n != "SPACE"]
    u0, v0, u1, v1 = at.add(art.Image.new("RGB", (20, 20), BLACK))
    out["plain"] = ((u0 + u1) / 2, (v0 + v1) / 2)
    rects = {i: at.add(p) for i, p in sorted(pics, key=lambda q: -q[1].height)}
    out["keys"] = [rects.get(i) for i in range(len(keys()))]
    at.im.convert("RGB").save(f"{a}/ql_keys.png")

    k = 24.0
    pics = {}
    for s in ("NET", "POWER", "RGB", "UHF", "SER1", "SER2", "CTL1", "CTL2", "ROM"):
        pics[s] = (ink(s, 2.0, WHITE, k), 2.0)
    pics["BRIGHT"] = (ink("BRIGHT", 2.0, WHITE, k), 2.0)
    pics["MPOWER"] = (ink("POWER", 2.2, WHITE, k), 2.2)
    pics["monlogo"] = (sp.sinclair_pic(36.0, WHITE, k), 36 * 213 / 1662)
    pics["vision"], pics["onoff"] = (vision(), 9.4), (onoff(), 7.4)
    pics["din"] = (din_face(), 13.4)
    pics["label"], pics["spine"] = (cartridge_label(), 19.8), (spine_label(), 4.4)
    pics["under"] = (underside(), 28.0)
    pics["rgd"] = (ink("RGD.DESIGN APP.", 1.7, (3, 3, 4), 20.0, bold=False), 1.7)
    at = art.Atlas(2048, 1024)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, h) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/ql_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}
    out["sinclair"], out["ql"] = sp.sinclair(82.4), ql()
    return out
