"""Printed matter of the Presario 5000 desk set, drawn with Pillow. The COMPAQ and Presario marks are traced
outlines (presario5000_marks.py); the small print is drawn with stand-in faces, wording and layout as on the
machine. Serial numbers and the licence label are left out.
"""

import math

import art
import ports

from machines.presario5000_marks import COMPAQ, PRESARIO, SIDE_Q, ZERO

SWATCH = {"dark": "#1b1c1f", "void": "#070708", "steel": "#aeaea9", "galv": "#a09f99", "bright": "#c6c4bb", "gold": "#b2924a",
          "label": "#a9904c", "black": "#121315", "latch": "#c9c4b6", "pinkgrey": "#d8d3cc", "tongue": "#a6a9a8", "teal": "#1c4a48",
          "purple": "#5b4c93", "green": "#2f9a6b", "lime": "#93b96a", "blue": "#5d96bd", "pink": "#c97f86", "usbw": "#e6e6e2",
          "led": "#26331a", "tray": "#2c2d2f", "well": "#121214", "flap": "#6e6a5f", "ledgreen": "#6fb63a", "silver": "#989da3", "qblue": "#b4c1c6", "smoke": "#2a2e34", "rubber": "#8d9088",
          "wheel": "#a5a49f", "ball": "#686b69", "base": "#b3b4bc", "field": "#a2a5ab", "nickel": "#c6cac9", "psu": "#afb3b3", "cover": "#c9c4b6", "cord": "#c5c3ba", "blank": "#ccc5a8", "recess": "#8f897b",
          "shade": "#777264", "cap": "#d9d5ca", "bright2": "#dcd8cd", "groove": "#96958f", "ledon": "#9cff3a", "salmon": "#cf9a86", "vcable": "#d6d5cf", "plugblue": "#1f45a8"}  # fmt: skip
WX, WZ = (-94.0, 94.0), (-2.0, 380.0)  # what the window print covers, in the case's millimetres
BADGE_Z = 70.5
QY, QZ = (-127.0, 0.0), (221.0, 366.0)  # the big Q on the right side
GREY, WHITE = (104, 108, 118), (232, 234, 240)
S = 3  # supersampling


def canvas(w, h, k, bg=(0, 0, 0, 0)):
    im = art.Image.new("RGBA", (round(w * k) * S, round(h * k) * S), bg)
    return im, art.ImageDraw.Draw(im), k * S


def done(im):
    return im.resize((im.width // S, im.height // S), art.Image.LANCZOS)


def shapes(im, polys, x, y, w, ink, slope=0.0):
    """Outlines with holes (even-odd), w wide, top left corner at x, y; all in pixels of `im`."""
    from PIL import ImageChops

    mask = art.Image.new("1", im.size)
    for p in polys:
        one = art.Image.new("1", im.size)
        art.ImageDraw.Draw(one).polygon([(x + (u - slope * v) * w / 1000, y + v * w / 1000) for u, v in p], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    im.paste(ink if len(ink) == 4 else (*ink, 255), (0, 0), mask)


def wordmark(w, k, ink, polys=COMPAQ, ratio=0.186):
    im, _d, q = canvas(w + 1, w * ratio + 1, k, (*ink, 0))
    shapes(im, polys, 0.5 * q, 0.5 * q, w * q, ink)
    return done(im)


def five_thousand(k, ink):
    """5000 on the tab under the lid: the traced 0 of the poster, and a 5 drawn to go with it."""
    im, _d, q = canvas(18, 5.2, k, (*ink, 0))
    five = [[(330, 0), (960, 0), (935, 160), (460, 160), (420, 370), (560, 375), (760, 430), (850, 560), (830, 740), (720, 900), (500, 990), (200, 1000),
             (30, 975), (60, 810), (280, 840), (480, 815), (610, 730), (640, 620), (580, 535), (420, 505), (180, 500)]]  # fmt: skip
    shapes(im, five, 0.6 * q, 0.6 * q, 3.9 * q, ink)
    for i in range(3):
        shapes(im, ZERO, (4.9 + 4.25 * i) * q, 0.55 * q, 4.0 * q, ink)
    return done(im)


def window(path):
    """The blue front: dark navy, the moulded ripples behind it, and the drive lamp's symbol."""
    import numpy as np

    k = 5.0
    w, h = round((WX[1] - WX[0]) * k), round((WZ[1] - WZ[0]) * k)
    x = WX[0] + (np.arange(w) + 0.5) / k
    z = WZ[1] - (np.arange(h) + 0.5) / k
    x, z = np.meshgrid(x, z)
    r = np.hypot(x, z - BADGE_Z)
    wave = 0.5 + 0.5 * np.cos((r - 34) / 9.4 * 2 * math.pi)
    amp = np.clip((r - 34) / 14, 0, 1) * np.clip(1.15 - r / 420, 0.35, 1)
    v = 1 + 0.3 * amp * (wave**1.4 - 0.42)
    base = np.array([37, 41, 64.0])
    out = np.clip(base * v[..., None] + 0.0, 0, 255)
    im = art.Image.fromarray(out.astype("uint8")).convert("RGBA")
    im.save(path)


def zinc(path):
    """Galvanised sheet, 200 x 400 mm: silvery grey with the fine weave of a rolled surface and barely any spangle (photos 13, 14)."""
    import numpy as np

    rng = np.random.default_rng(5320)
    w, h, n = 512, 1024, 30000
    pts, tone = rng.random((n, 2)) * (w, h), rng.normal(0, 1, n)
    best, pick = np.full((h, w), 1e9), np.zeros((h, w), int)
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    for i, (px, py) in enumerate(pts):
        x0, x1, y0, y1 = (int(max(0, v)) for v in (px - 13, px + 13, py - 13, py + 13))
        d = (x[y0:y1, x0:x1] - px) ** 2 + (y[y0:y1, x0:x1] - py) ** 2
        near = d < best[y0:y1, x0:x1]
        best[y0:y1, x0:x1][near] = d[near]
        pick[y0:y1, x0:x1][near] = i
    weave = 0.008 * np.repeat(rng.normal(0, 1, (h, w // 16)), 16, axis=1) + 0.008 * np.repeat(rng.normal(0, 1, (h // 16, w)), 16, axis=0)
    v = 1 + 0.007 * tone[pick] + weave + rng.normal(0, 0.008, (h, w))
    a = np.clip(np.array([214, 219, 217.0]) * v[..., None], 0, 255)
    art.Image.fromarray(a.astype("uint8")).save(path)


def disc_logo(d, x, y, w, q, ink, extra=False):
    """The Compact Disc mark: COMPACT over the outlined, squared letters of disc."""
    size = w * 0.185 * q  # the word stands right of the stem of the d
    f = art.font("Helvetica:bold", size)
    f = art.font("Helvetica:bold", size * 0.64 * w * q / f.getlength("COMPACT"))
    d.text(((x + w * 0.98) * q, (y + w * 0.17) * q), "COMPACT", font=f, fill=ink, anchor="rs")
    t, h = 0.075 * w * q, 0.42 * w
    lw = max(1, round(0.028 * w * q))

    def stroke(pts):  # an outlined bar: ink, then its middle taken away
        p = [((x + a * w) * q, (y + w * 0.2 + b * h) * q) for a, b in pts]
        d.line(p, fill=ink, width=round(t * 1.75), joint="curve")
        d.line(p, fill=(0, 0, 0, 0), width=round(t * 1.75 - 2 * lw), joint="curve")

    stroke([(0.26, -0.22), (0.26, 1), (0.05, 1), (0.05, 0.3), (0.26, 0.3)])
    stroke([(0.37, 0.22), (0.37, 1.07)])
    stroke([(0.69, 0.3), (0.49, 0.3), (0.49, 0.62), (0.69, 0.62), (0.69, 1), (0.46, 1)])
    stroke([(1.0, 0.3), (0.81, 0.3), (0.81, 1), (1.0, 1)])
    if extra:
        y2, b = y + w * 0.69, w * 0.2
        d.rectangle((x * q, y2 * q, (x + w * 1.03) * q, (y2 + b) * q), fill=ink)
        d.rectangle((x * q, (y2 + b) * q, (x + w * 1.03) * q, (y2 + 2 * b) * q), outline=ink, width=lw)
        f = art.font("Helvetica", w * 0.17 * q)
        d.text(((x + w * 0.515) * q, (y2 + b * 0.5) * q), "Recordable", font=f, fill=(206, 200, 188, 255), anchor="mm")
        d.text(((x + w * 0.515) * q, (y2 + b * 1.5) * q), "ReWritable", font=f, fill=ink, anchor="mm")


def dvd_logo(d, x, y, w, q, ink):
    f = art.font("Helvetica:bold:italic", w * 0.44 * q)
    d.text(((x + w * 0.5) * q, (y + w * 0.33) * q), "DVD", font=f, fill=ink, anchor="ms")
    d.ellipse((x * q, (y + w * 0.37) * q, (x + w) * q, (y + w * 0.56) * q), fill=ink)
    f = art.font("Helvetica:bold", w * 0.13 * q)
    d.text(((x + w * 0.5) * q, (y + w * 0.465) * q), "ROM", font=f, fill=(0, 0, 0, 0), anchor="mm")


def embossed(draw, w, h, k):
    """Raised lettering in the colour of the plastic: a lit upper left edge, a shaded lower right one."""
    im, _d, q = canvas(w, h, k)
    one = art.Image.new("RGBA", im.size)
    draw(art.ImageDraw.Draw(one), q)
    a = one.split()[3]
    o = round(0.2 * q)
    for dx, c in ((o, (92, 87, 76, 255)), (-o, (252, 250, 243, 255)), (0, (204, 198, 185, 255))):
        im.paste(c, (dx, dx), a)
    return done(im)


def icon(name, s, k, ink, wide=1.0):
    """Small symbols, s mm high."""
    im, d, q = canvas(s * wide, s, k, (*ink, 0))
    w, h, c = im.width, im.height, (*ink, 255)
    lw = max(2, round(0.085 * h))

    def p(*v):
        return [(a * w, b * h) for a, b in v]

    def line(*v, t=1.0):
        d.line(p(*v), fill=c, width=max(1, round(lw * t)), joint="curve")

    def ell(x0, y0, x1, y1, fill=True, t=1.0):
        d.ellipse((x0 * w, y0 * h, x1 * w, y1 * h), fill=c if fill else None, outline=c, width=max(1, round(lw * t)))

    if name == "power":
        d.arc((0.1 * w, 0.14 * h, 0.9 * w, 0.94 * h), -55, 235, fill=c, width=lw)
        line((0.5, 0.02), (0.5, 0.5))
    elif name == "hdd":
        d.rounded_rectangle((0.22 * w, 0.05 * h, 0.78 * w, 0.95 * h), 0.2 * h, outline=c, width=lw)
        ell(0.22, 0.05, 0.78, 0.36, False)
    elif name == "up":
        d.polygon(p((0.5, 0.06), (0.94, 0.9), (0.06, 0.9)), fill=c)
    elif name == "eject":
        d.polygon(p((0.5, 0.08), (0.95, 0.6), (0.05, 0.6)), fill=c)
        d.rectangle((0.05 * w, 0.74 * h, 0.95 * w, 0.92 * h), fill=c)
    elif name == "play":
        d.polygon(p((0.05, 0.15), (0.5, 0.5), (0.05, 0.85)), fill=c)
        line((0.65, 0.15), (0.65, 0.85), t=1.4)
        line((0.88, 0.15), (0.88, 0.85), t=1.4)
    elif name in ("rew", "fwd"):
        for a in (0.08, 0.46):
            v = ((a, 0.18), (a + 0.38, 0.5), (a, 0.82))
            d.polygon(p(*(v if name == "fwd" else [(1 - x, y) for x, y in v])), fill=c)
        line(*(((0.9, 0.18), (0.9, 0.82)) if name == "fwd" else ((0.1, 0.18), (0.1, 0.82))))
    elif name == "stop":
        d.rectangle((0.16 * w, 0.16 * h, 0.84 * w, 0.84 * h), fill=c)
    elif name in ("minus", "plus"):
        line((0.15, 0.5), (0.85, 0.5), t=1.5)
        if name == "plus":
            line((0.5, 0.15), (0.5, 0.85), t=1.5)
    elif name == "mute":
        d.polygon(p((0.1, 0.38), (0.28, 0.38), (0.52, 0.15), (0.52, 0.85), (0.28, 0.62), (0.1, 0.62)), fill=c)
        line((0.62, 0.35), (0.92, 0.65))
        line((0.92, 0.35), (0.62, 0.65))
    elif name == "moon":
        ell(0.1, 0.08, 0.9, 0.92)
        d.ellipse((0.36 * w, -0.02 * h, 1.08 * w, 0.72 * h), fill=(*ink, 0))
    elif name in ("i", "?", "1", "A"):
        spec = {"i": "Georgia:bold:italic", "?": "Trebuchet MS:bold", "1": "Helvetica", "A": "Helvetica"}[name]
        d.text((0.5 * w, 0.5 * h), name, font=art.font(spec, h * (1.05 if name == "i" else 0.98)), fill=c, anchor="mm")
    elif name == "person":
        ell(0.32, 0.05, 0.68, 0.42, False)
        d.arc((0.16 * w, 0.42 * h, 0.84 * w, 1.4 * h), 180, 360, fill=c, width=lw)
    elif name == "search":  # a page and a magnifying glass over its corner
        d.polygon(p((0.04, 0.2), (0.56, 0.06), (0.7, 0.68), (0.18, 0.84)), outline=c, width=lw)
        for i in range(3):
            line((0.17 + 0.03 * i, 0.32 + 0.14 * i), (0.5 + 0.03 * i, 0.23 + 0.14 * i), t=0.7)
        d.ellipse((0.42 * w, 0.4 * h, 0.9 * w, 0.88 * h), fill=(*ink, 0))
        ell(0.47, 0.45, 0.83, 0.81, False)
        line((0.78, 0.76), (0.97, 0.96), t=1.5)
    elif name == "target":
        ell(0.08, 0.2, 0.8, 0.92, False)
        ell(0.3, 0.42, 0.58, 0.7)
        line((0.5, 0.5), (0.95, 0.06), t=1.3)
    elif name == "mail":
        d.rectangle((0.02 * w, 0.24 * h, 0.98 * w, 0.8 * h), outline=c, width=round(lw * 0.85))
        line((0.04, 0.26), (0.5, 0.58), (0.96, 0.26), t=0.85)
    elif name == "q":
        shapes(im, COMPAQ[-2:], -0.81 * 1000 * w / 230 / 1, 0.1 * h, 1000 * w / 230, ink)
    elif name == "cart":
        line((0.02, 0.14), (0.2, 0.14), (0.36, 0.66), (0.86, 0.66))
        d.polygon(p((0.25, 0.26), (0.96, 0.26), (0.85, 0.54), (0.33, 0.54)), fill=c)
        ell(0.36, 0.74, 0.52, 0.92)
        ell(0.7, 0.74, 0.86, 0.92)
    elif name == "film":
        d.rectangle((0.04 * w, 0.1 * h, 0.62 * w, 0.7 * h), outline=c, width=lw)
        for i in range(4):
            line((0.12 + 0.13 * i, 0.1), (0.12 + 0.13 * i, 0.22), t=0.8)
        ell(0.5, 0.74, 0.72, 0.94)
        line((0.7, 0.84), (0.7, 0.36), (0.94, 0.44))
    elif name == "down":
        line((0.5, 0.05), (0.5, 0.55))
        d.polygon(p((0.25, 0.42), (0.75, 0.42), (0.5, 0.74)), fill=c)
        line((0.2, 0.9), (0.8, 0.9))
    elif name == "kbd":  # seen upright; the panel's marks all lie on their side
        d.rounded_rectangle((0.03 * w, 0.12 * h, 0.97 * w, 0.88 * h), 0.1 * h, outline=c, width=lw)
        for i in range(8):
            for j in range(3):
                d.rectangle((w * (0.1 + 0.1 * i), h * (0.26 + 0.17 * j), w * (0.16 + 0.1 * i), h * (0.36 + 0.17 * j)), fill=c)
        d.rectangle((0.28 * w, 0.76 * h, 0.7 * w, 0.8 * h), fill=c)
    elif name == "mouse":
        d.rounded_rectangle((0.42 * w, 0.1 * h, 0.98 * w, 0.9 * h), 0.36 * h, outline=c, width=lw)
        line((0.62, 0.1), (0.62, 0.9))
        line((0.42, 0.5), (0.62, 0.5))
        line((0.42, 0.5), (0.3, 0.42), (0.2, 0.6), (0.02, 0.5))
    elif name == "printer":  # a solid bar with a sheet standing in it, its corner cut
        d.rectangle((0, 0.6 * h, w, h), fill=c)
        d.polygon(p((0.16, 0.8), (0.16, 0.04), (0.62, 0.04), (0.84, 0.24), (0.84, 0.8)), fill=(189, 192, 190, 255), outline=c, width=lw)
        for y in (0.3, 0.46, 0.62):
            line((0.3, y), (0.7, y), t=0.8)
    elif name in ("lineout", "linein"):  # a flat line with a dot, the arrow leaving it or coming in
        ell(0.0, 0.5, 0.26, 0.8)
        line((0.1, 0.78), (0.98, 0.78), t=0.8)
        line((0.8, 0.78), (0.84, 1.0), t=0.8)
        d.polygon(p((0.56, 0.02), (0.74, 0.3), (0.38, 0.3)) if name == "lineout" else p((0.56, 0.6), (0.74, 0.32), (0.38, 0.32)), fill=c)
        line(*(((0.56, 0.25), (0.56, 0.58)) if name == "lineout" else ((0.56, 0.04), (0.56, 0.36))), t=1.5)
    elif name == "mic":  # lying down
        d.rounded_rectangle((0.42 * w, 0.32 * h, w, 0.68 * h), 0.18 * h, fill=c)
        d.arc((0.24 * w, 0.06 * h, 0.72 * w, 0.94 * h), 90, 270, fill=c, width=lw)
        line((0.02, 0.5), (0.26, 0.5))
        line((0.03, 0.26), (0.03, 0.74))
    elif name == "usb":
        line((0.02, 0.5), (0.86, 0.5))
        d.polygon(p((0.84, 0.36), (1.0, 0.5), (0.84, 0.64)), fill=c)
        ell(0.0, 0.36, 0.16, 0.64)
        line((0.24, 0.5), (0.4, 0.2), (0.6, 0.2))
        line((0.36, 0.5), (0.52, 0.8), (0.7, 0.8))
        ell(0.56, 0.08, 0.7, 0.32)
        d.rectangle((0.68 * w, 0.68 * h, 0.8 * w, 0.92 * h), fill=c)
    elif name == "lan":
        line((0.02, 0.5), (0.98, 0.5))
        for x, up in ((0.25, 1), (0.75, 1), (0.25, 0), (0.75, 0)):
            y0, y1 = (0.06, 0.3) if up else (0.7, 0.94)
            d.rectangle(((x - 0.14) * w, y0 * h, (x + 0.14) * w, y1 * h), outline=c, width=lw)
            line((x, 0.5), (x, y1 if up else y0))
    return done(im)


def word(s, mm, k, ink, spec="Helvetica"):
    """Text whose capitals are mm high."""
    px = mm * k * 1.39
    return art.text(s, spec, px, ink, pad=4)


def badge():
    """Dark slate disc with the two marks in silver."""
    im, d, q = canvas(51.6, 51.6, 18, (37, 42, 55, 255))
    shapes(im, COMPAQ, 3.3 * q, 20.2 * q, 45 * q, (188, 192, 198))
    shapes(im, PRESARIO, 14.2 * q, 30.2 * q, 24.2 * q, (188, 192, 198))
    return done(im)


def side_q():
    """The big Q of the right side: the traced points joined by smooth curves, sharp only where the original is."""
    k = 4
    im = art.Image.new("RGBA", (round((QY[1] - QY[0]) * k) * S, round((QZ[1] - QZ[0]) * k) * S), (180, 193, 198, 0))
    im.paste((180, 193, 198, 255), (0, 0), _even_odd(im.size, [[((y - QY[0]) * k * S, (QZ[1] - z) * k * S) for y, z in soft(p)] for p in SIDE_Q]))
    return done(im)


def soft(p, corner=38, steps=10):
    """Closed curve through the points of `p`; a turn of more than `corner` degrees stays a corner."""
    n, out = len(p), []

    def bend(i):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        return abs(math.degrees((t + math.pi) % (2 * math.pi) - math.pi)) > corner

    for i in range(n):
        b, c = p[i], p[(i + 1) % n]
        a = tuple(2 * q - r for q, r in zip(b, c, strict=True)) if bend(i) else p[i - 1]
        d = tuple(2 * r - q for q, r in zip(b, c, strict=True)) if bend((i + 1) % n) else p[(i + 2) % n]
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - u) * t * t + (3 * q - o - 3 * r + u) * t**3) for o, q, r, u in zip(a, b, c, d, strict=True)))
    return out


def _even_odd(size, polys):
    from PIL import ImageChops

    mask = art.Image.new("1", size)
    for p in polys:
        one = art.Image.new("1", size)
        art.ImageDraw.Draw(one).polygon(p, fill=1)
        mask = ImageChops.logical_xor(mask, one)
    return mask


def tongue_q():
    """Raised Q on the grey thumb piece of the hood, its top to the rear right."""
    tone = (170, 173, 172)
    im, _d, q = canvas(27, 17, 20, (*tone, 0))
    one = art.Image.new("RGBA", im.size)
    pts = [p for shape in COMPAQ[-2:] for p in shape]
    x0, w = min(p[0] for p in pts), max(p[0] for p in pts) - min(p[0] for p in pts)
    wide = 17.0
    s = wide * q / (w / 1000)
    shapes(one, COMPAQ[-2:], 5.0 * q - x0 * s / 1000, 1.6 * q, s, (0, 0, 0))
    a = one.split()[3]
    o = round(0.3 * q)
    for dx, c in ((o, (112, 116, 116, 255)), (-o, (222, 225, 224, 255)), (0, (182, 185, 184, 255))):
        im.paste(c, (dx, dx), a)
    return done(im)


def violet():
    """Coloured panel of the Internet keyboard, 149 x 30 mm over the roll at its rear: slate blue with faint ripples, the marks of its buttons below them."""
    import numpy as np

    k = 8
    w, h = 149 * k, 30 * k
    x, y = np.meshgrid((np.arange(w) + 0.5) / k - 74.5, (np.arange(h) + 0.5) / k)
    r = np.hypot(x, (y - 17) * 1.05)
    v = 1 + 0.045 * np.sin(r / 7.5 * 2 * math.pi)[..., None]
    a = np.clip(np.array([82, 88, 128.0]) * v, 0, 255)
    im = art.Image.fromarray(a.astype("uint8")).convert("RGBA")
    for n, u in zip(("search", "target", "mail", "q", "cart", "film"), (-62.5, -42.5, -23, 21, 41, 60.5), strict=True):
        ic = icon(n, 5.6, k, (184, 192, 214))
        im.alpha_composite(ic, (round((u * 1.015 + 74.5 - 2.8) * k), round(22.2 * k)))
    mask = art.Image.new("L", (w * 2, h * 2), 0)
    art.ImageDraw.Draw(mask).rounded_rectangle((4, 4, w * 2 - 5, h * 2 - 5), 3.2 * k * 2, fill=255)
    im.putalpha(mask.resize((w, h), art.Image.LANCZOS))
    return im


def caution():
    im, d, q = canvas(32, 16, 18, (226, 224, 214, 255))
    ink = (44, 46, 52, 255)
    d.polygon([(8.7 * q, 1.7 * q), (13.2 * q, 8.6 * q), (4.2 * q, 8.6 * q)], outline=ink, width=round(0.35 * q))
    d.text((8.7 * q, 7.9 * q), "!", font=art.font("Helvetica:bold", 5.6 * q), fill=ink, anchor="ms")
    d.text((8.7 * q, 11.7 * q), "CAUTION", font=art.font("Helvetica:bold", 2.75 * q), fill=ink, anchor="ms")
    d.text((8.7 * q, 14.3 * q), "225002-001", font=art.font("Helvetica", 1.75 * q), fill=ink, anchor="ms")
    for i, s in enumerate(("Powered", "speakers", "required", "for sound.")):
        d.text(((23.6) * q, (4.5 + 3.0 * i) * q), s, font=art.font("Helvetica:bold", 2.75 * q), fill=ink, anchor="ms")
    return done(im)


def warning():
    im, d, q = canvas(62, 12.4, 14, (*GREY, 0))
    c = (58, 60, 66, 255)
    d.polygon([(19.6 * q, 0.6 * q), (21.6 * q, 3.8 * q), (17.6 * q, 3.8 * q)], outline=c, width=round(0.3 * q))
    d.text((19.6 * q, 3.6 * q), "!", font=art.font("Helvetica:bold", 2.6 * q), fill=c, anchor="ms")
    d.text((22.4 * q, 3.8 * q), "WARNING:", font=art.font("Helvetica", 4.1 * q), fill=c, anchor="ls")
    d.line((0.6 * q, 4.9 * q, 61.4 * q, 4.9 * q), fill=c, width=round(0.2 * q))
    for i, s in enumerate(("To reduce risk of serious injury to hands,", "wrists or other joints,", "read Safety & Comfort Guide.")):
        d.text((31 * q, (7.1 + 2.15 * i) * q), s, font=art.font("Helvetica", 2.45 * q), fill=c, anchor="ms")
    return done(im)


def latch_marks():
    """Embossed directions beside the thumb latch: 1 locked, 2 pull down to open. 22 x 70 mm, x from the fan's side."""
    im, d, q = canvas(22, 70, 11)
    c, lw = (222, 226, 226, 240), round(0.34 * q)

    def ln(pts):
        d.line([(x * q, y * q) for x, y in pts], fill=c, width=lw, joint="curve")

    for n, x, y in (("1", 4.0, 4.6), ("2", 4.6, 36.0)):
        d.ellipse(((x - 3.0) * q, (y - 3.0) * q, (x + 3.0) * q, (y + 3.0) * q), outline=c, width=lw)
        d.text((x * q, y * q), n, font=art.font("Trebuchet MS", 4.4 * q), fill=c, anchor="mm")
    for x, y, u in ((6.4, 10.6, 6.9), (6.6, 46.6, 6.9)):  # padlocks: body, then the shackle, shut and swung open
        ln([(x, y), (x + u, y), (x + u, y + 5.4), (x, y + 5.4), (x, y)])
    for x, y in ((9.9, 7.4), (4.2, 44.2)):
        d.arc(((x - 2.6) * q, (y - 2.6) * q, (x + 2.6) * q, (y + 2.6) * q), 180, 360, fill=c, width=lw)
        ln([(x - 2.6, y), (x - 2.6, y + 3.1 - (0.6 if y > 20 else 0))])
        ln([(x + 2.6, y), (x + 2.6, y + 3.1 - (0.8 if y > 20 else 0))])
    ln([(8.4, 56.3), (10.8, 56.3), (10.8, 59.4), (12.4, 59.4), (9.6, 62.4), (6.8, 59.4), (8.4, 59.4), (8.4, 56.3)])
    ln([(21.6, 0.9), (0.9, 0.9), (0.9, 69), (11, 69)])
    return done(im)


def keypics(at, dt, out):
    """Everything small: opaque prints go on the sheet `at`, see-through ones are collected in `dt`."""

    def put(sheet, name, im):
        if sheet is at:
            out[name] = (at.add(im), im.width / im.height)
        else:
            dt[name] = im

    p25 = ports.DSUB[25]
    put(at, "db25", ports.face_art(p25[0] + 0.4, p25[1] + 0.4, ports.rows(25), bg=(150, 42, 104)))
    hd = [(x, z, 0.5) for z, o in ((1.98, 0), (0, -1.15), (-1.98, 0)) for x in [(i - 2) * 2.29 + o for i in range(5)]]
    put(at, "vga", ports.face_art(17.3, 8.7, hd, bg=(52, 88, 158)))
    for n, c in (("md_purple", (91, 76, 147)), ("md_green", (47, 154, 107))):
        r6 = [(-1.3, 2.4), (1.3, 2.4), (-3.2, 0.1), (3.2, 0.1), (-2.1, -2.3), (2.1, -2.3)]
        slots = [(0, 0.2, 1.5, 2.6, (8, 8, 9)), (0, 4.4, 2.0, 1.0, (8, 8, 9)), (-4.3, -1.8, 1.0, 1.4, (8, 8, 9)), (4.3, -1.8, 1.0, 1.4, (8, 8, 9))]
        put(at, n, ports.face_art(9.6, 9.6, [(x, z, 0.55) for x, z in r6], slots, bg=c))
    put(dt, "violet", violet())
    put(at, "caution", caution())
    put(dt, "warning", warning())
    put(dt, "latchmarks", latch_marks())
    put(dt, "sideq", side_q())
    put(dt, "tongueq", tongue_q())
    put(dt, "kmark", wordmark(37, 22, (112, 116, 128)))
    put(dt, "mmark", wordmark(20, 26, (84, 96, 104)))
    put(dt, "n5000", five_thousand(26, (78, 80, 84)))
    put(dt, "dvd", embossed(lambda d, q: dvd_logo(d, 0.7, 0.5, 17, q, (0, 0, 0, 255)), 18.4, 10.8, 18))
    put(dt, "cd", embossed(lambda d, q: disc_logo(d, 0.6, 0.4, 10.6, q, (0, 0, 0, 255)), 12.4, 7.6, 18))
    im, d, q = canvas(14.2, 14.2, 20, (110, 110, 108, 0))
    disc_logo(d, 0.4, 0.3, 12.4, q, (110, 110, 108, 255), True)
    put(dt, "cdrw", done(im))
    put(dt, "ej_sm", embossed(lambda d, q: (d.polygon([(2 * q, 0.5 * q), (3.6 * q, 2.1 * q), (0.4 * q, 2.1 * q)], fill=(0, 0, 0, 255)),
                                            d.rectangle((0.4 * q, 2.6 * q, 3.6 * q, 3.1 * q), fill=(0, 0, 0, 255))), 4, 3.6, 18))  # fmt: skip
    put(dt, "power", icon("power", 7, 26, (120, 123, 128)))
    put(dt, "hdd", icon("hdd", 6, 26, (190, 194, 210)))
    ink = (60, 62, 72)
    for n, wide in (("play", 1.1), ("rew", 1.2), ("fwd", 1.2), ("stop", 1), ("eject", 1), ("minus", 1), ("plus", 1), ("mute", 1.2), ("moon", 1), ("i", 1),
                    ("?", 1), ("person", 1), ("down", 1), ("1", 1), ("A", 1), ("mail", 1.3)):  # fmt: skip
        put(dt, "k_" + n, icon(n, 8 if n == "i" else 5, 24, ink, wide))
    put(dt, "k_tri", icon("up", 5, 24, (52, 54, 60)))
    put(dt, "help", word("help", 2.4, 20, (70, 72, 78), "Trebuchet MS"))
    dark = (38, 42, 46)
    for n, s, wide in (("kbd", 5, 1.8), ("mouse", 4.6, 2.1), ("printer", 7, 0.92), ("lineout", 3.2, 1.35), ("linein", 3.2, 1.35), ("mic", 3.2, 1.9), ("usb", 3.2, 2),
                       ("lan", 6.4, 1.3)):  # fmt: skip
        put(dt, "p_" + n, icon(n, s, 24, dark, wide))
    for n, s in (("p_A", "A"), ("p_B", "B"), ("p_ser", "IOIOI")):
        put(dt, n, word(s, 3.6, 22, dark))
    im, d, q = canvas(6, 6, 20)
    d.line((0.6 * q, 3 * q, 5.4 * q, 3 * q), fill=(24, 25, 27, 255), width=round(0.9 * q))
    d.line((3 * q, 0.6 * q, 3 * q, 5.4 * q), fill=(24, 25, 27, 255), width=round(0.9 * q))
    put(dt, "cross", done(im))


def monitor_prints():
    """Prints of the shared MV540 monitor, under names of their own."""
    from machines import deskproen_art as mv

    marks = {"grille": mv.grille(), "sideholes": mv.side_holes(), "logogrey": mv.tinted(mv.logo_mask(760), mv.GREY), "logoemb": mv.embossed(mv.logo_mask(700), 6),
             "bigq": mv.embossed(mv.logo_mask(640, True), 8), "mv540": mv.mv540(), "tco": mv.tco(), "miccover": mv.mic_cover(),
             "osd": mv.osd(), "osign": mv.menu_sign(), "pring": mv.power_ring(), "caution": mv.embossed(mv.caution(), 2), "jacksigns": mv.embossed(mv.jack_signs(), 2),
             "screwpit": mv.screw_pit(), "psign": mv.tinted(mv.icon("power"), mv.GREY)}  # fmt: skip
    return {"m_" + n: im for n, im in marks.items()}


def artwork(a):
    art.grain(a)
    window(f"{a}/pre_window.png")
    zinc(f"{a}/pre_zinc.png")
    at = art.Atlas(2048, 2048, bg=(120, 124, 126, 255), pad=5)
    from machines import deskproen_art as mv

    label, round_mark = mv.monitor_label(), badge()
    out = {"m_monlabel": (at.add(label), label.width / label.height), "badge": (at.add(round_mark), 1.0), "swatch": {}}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    marks = monitor_prints()
    for n, im in marks.items():  # the monitor's large prints are finer than they need to be at this distance
        if max(im.size) > 600:
            marks[n] = im.resize((round(im.width * 0.75), round(im.height * 0.75)), art.Image.LANCZOS)
    keypics(at, marks, out)
    dt = art.Atlas(4096, 2048, pad=5)
    for n, im in sorted(marks.items(), key=lambda q: -q[1].height):  # tall ones first: the shelves pack tighter
        out[n] = (dt.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/pre_plates.png")
    dt.im.save(f"{a}/pre_decals.png")

    import keyboard as kb

    from machines import presario5000_kbd as kbd

    # upright grotesque, as on the photographed keyboard
    out["keys"] = kb.legends(kbd.layout(), f"{a}/pre_keys.png", (26, 28, 36), "Helvetica", kbd.TOP, 11.0, (2048, 2048))
    return out
