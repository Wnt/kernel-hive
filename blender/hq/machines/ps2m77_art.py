"""Printed and embossed matter of the IBM PS/2 Model 77 desk set, drawn with Pillow.

The eight-bar IBM letters are the traced LOGO of `ibm5160_art`; on this machine the bars have round
ends (M/logo-etu-1.jpg). Lettering uses Nimbus Sans Narrow, Nimbus Sans and Nimbus Roman as stand-ins for
IBM's faces. `relief` turns a drawn shape into an embossed one: a lit upper edge and a shaded lower edge.
Sources: ps2m77.sources.md. Nothing here carries a serial number.
"""

import math

import art

from machines import valuepoint_art as vpa
from machines.ibm5160_art import LOGO, sheet

INK = (52, 52, 54)
SWATCH = {"dark": "#17181a", "void": "#060607", "socket": "#1d1e21", "dblue": "#395f8c", "bowl": "#737378", "foot": "#aeaeb2", "cable": "#c9c5b6", "kcable": "#98948a", "mbase": "#c3bcac", "blank": "#a7a69f", "blue": "#1b72b0", "eject": "#1f7486",
          "pale": "#d3d1c8", "badge": "#a19e96", "dbadge": "#7f776d", "lock": "#9b9d9d", "louvre": "#6d685a", "green": "#4fd05a", "lampoff": "#3a3424", "gold": "#b39a5a", "white": "#dddcd4",
          "screwblack": "#232325", "red": "#8f2320", "fan": "#141416",
          "board": "#8f7f52", "cordblack": "#1a1a1c", "gap": "#3f3c33"}  # fmt: skip
K = 18  # pixels a millimetre of the embossed marks


def mask(w, h, k=K):
    im = art.Image.new("L", (round(w * k) * 2, round(h * k) * 2), 0)
    return im, art.ImageDraw.Draw(im), k * 2


def relief(im, k=K, t=0.28, light=(252, 249, 238), low=(48, 45, 36), body=26):
    """Embossed look of a white-on-black shape: RGBA, clear outside it."""
    import numpy as np

    im = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)
    a = np.asarray(im).astype(float) / 255
    n = max(1, round(t * k))
    down = np.zeros_like(a)
    down[n:, n // 2 :] = a[:-n, : a.shape[1] - n // 2]
    hi, lo = np.clip(a - down, 0, 1), np.clip(down - a, 0, 1)
    al = np.maximum(np.maximum(hi * 0.62, lo * 0.66), a * body / 255)
    mix = (lo > hi)[..., None]
    rgb = np.where(mix, np.array(low, float), np.array(light, float))
    return art.Image.fromarray(np.dstack([rgb, al * 255]).round().astype("uint8"), "RGBA")


# --- embossed signs: every one a function drawing on a white-on-black mask, sizes in mm -------


def _bars(d, k, items):
    for x0, y0, x1, y1 in items:
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=0.25 * k, fill=255)


def _frame(d, k, x0, y0, x1, y1, r, t):
    d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=r * k, outline=255, width=round(t * k))


def s_scsi(d, k):
    _bars(d, k, [(x, 1.2 + 1.55 * i, x + 2.3, 2.0 + 1.55 * i) for x in (1.2, 4.6) for i in range(4)])
    d.line((4.05 * k, 0.7 * k, 4.05 * k, 7.3 * k), fill=150, width=round(0.35 * k))


def s_display(d, k):
    _frame(d, k, 1.9, 0.8, 9.1, 7.0, 1.3, 0.75)
    _bars(d, k, [(0.5, 1.2, 1.15, 6.9), (9.85, 1.2, 10.5, 6.9)])


def s_serial(d, k):
    """IBM's serial port sign: two square waves, one above the other."""
    a = [(0.4, 3.0), (2.0, 3.0), (2.0, 0.6), (4.3, 0.6), (4.3, 3.0), (6.2, 3.0), (6.2, 0.6), (8.5, 0.6), (8.5, 3.0), (10.1, 3.0)]
    for f in (lambda y: y, lambda y: y + 4.0):
        d.line([(x * k, f(y) * k) for x, y in a], fill=255, width=round(0.5 * k), joint="curve")


def s_printer(d, k):
    p = [(1.3, 5.2), (1.3, 0.6), (3.7, 0.6), (5.7, 2.2), (5.7, 5.2)]
    d.line([(x * k, y * k) for x, y in p], fill=255, width=round(0.6 * k), joint="curve")
    d.line([(x * k, y * k) for x, y in ((3.6, 0.6), (3.6, 2.4), (5.7, 2.4))], fill=255, width=round(0.5 * k), joint="curve")
    _frame(d, k, 0.4, 5.0, 6.8, 7.4, 0.4, 0.6)
    d.ellipse((6.8 * k, 5.4 * k, 7.7 * k, 6.5 * k), fill=255)


def s_keyboard(d, k):
    _frame(d, k, 0.4, 0.5, 11.4, 6.9, 0.4, 0.6)
    for j in range(2):
        for i in range(6):
            _bars(d, k, [(1.5 + 1.52 * i, 1.6 + 1.42 * j, 2.65 + 1.52 * i, 2.7 + 1.42 * j)])
    _bars(d, k, [(1.5, 4.5, 2.65, 5.6), (3.0, 4.5, 8.75, 5.6), (9.1, 4.5, 10.25, 5.6)])


def s_mouse(d, k):
    d.rounded_rectangle((0.5 * k, 1.9 * k, 4.3 * k, 8.0 * k), radius=1.7 * k, outline=255, width=round(0.55 * k))
    d.rectangle((0.5 * k, 1.9 * k, 4.3 * k, 3.6 * k), fill=0)
    d.line([(x * k, y * k) for x, y in ((0.78, 4.0), (0.78, 2.2), (4.02, 2.2), (4.02, 4.0))], fill=255, width=round(0.55 * k), joint="curve")
    _bars(d, k, [(1.35, 3.0, 2.3, 4.6), (2.5, 3.0, 3.45, 4.6)])
    d.ellipse((1.85 * k, 0.3 * k, 2.95 * k, 1.7 * k), fill=255)


def s_locked(d, k):
    _frame(d, k, 0.6, 3.6, 5.6, 7.9, 0.4, 0.75)
    d.arc((1.3 * k, 0.6 * k, 4.9 * k, 5.4 * k), 180, 360, fill=255, width=round(0.75 * k))
    d.line((1.67 * k, 2.9 * k, 1.67 * k, 3.9 * k), fill=255, width=round(0.75 * k))
    d.line((4.53 * k, 2.9 * k, 4.53 * k, 3.9 * k), fill=255, width=round(0.75 * k))


def s_unlocked(d, k):
    _frame(d, k, 0.6, 3.2, 5.6, 8.0, 0.4, 0.75)
    d.arc((4.5 * k, 0.6 * k, 8.1 * k, 5.0 * k), 180, 360, fill=255, width=round(0.75 * k))
    d.line((4.87 * k, 2.7 * k, 4.87 * k, 3.5 * k), fill=255, width=round(0.75 * k))


def s_disk(d, k):
    d.arc((0.8 * k, 0.8 * k, 5.0 * k, 2.4 * k), 0, 360, fill=255, width=round(0.5 * k))
    d.line((1.05 * k, 1.6 * k, 1.05 * k, 5.6 * k), fill=255, width=round(0.5 * k))
    d.line((4.75 * k, 1.6 * k, 4.75 * k, 5.6 * k), fill=255, width=round(0.5 * k))
    d.arc((0.8 * k, 4.7 * k, 5.0 * k, 6.5 * k), 0, 180, fill=255, width=round(0.5 * k))
    d.arc((0.8 * k, 1.7 * k, 5.0 * k, 3.4 * k), 0, 180, fill=255, width=round(0.4 * k))


def s_power(d, k, w=0.6):
    d.arc((0.6 * k, 1.4 * k, 6.6 * k, 7.4 * k), -52, 232, fill=255, width=round(w * k))
    d.line((3.6 * k, 0.4 * k, 3.6 * k, 4.2 * k), fill=255, width=round(w * k))


def s_mains(d, k):
    """Mains input: an arrow into a circle with a wave."""
    d.ellipse((3.4 * k, 0.5 * k, 7.4 * k, 4.5 * k), outline=255, width=round(0.5 * k))
    d.line([((4.3 + 0.1 * i) * k, (2.5 - 0.6 * math.sin(i / 22 * 2 * math.pi)) * k) for i in range(23)], fill=255, width=round(0.45 * k))
    d.line((0.5 * k, 2.5 * k, 3.4 * k, 2.5 * k), fill=255, width=round(0.45 * k))
    d.polygon([(x * k, y * k) for x, y in ((3.2, 2.5), (2.0, 1.7), (2.0, 3.3))], fill=255)


def s_emblem(d, k):
    """Rear emblem, raised IBM and a small PS/2 to its right, both level here; the machine turns it."""
    ibm(d, 0.5 * k, 0.5 * k, 12.6 * k, 255)
    f = art.font("Nimbus Sans Narrow:bold", 3.4 * k)
    d.text((13.6 * k, 5.6 * k), "PS/2", font=f, fill=255, anchor="ls")


SIGNS = {"i_scsi": (s_scsi, 8.2, 8), "i_display": (s_display, 11, 7.8), "i_serial": (s_serial, 10.5, 7.6), "i_printer": (s_printer, 8.1, 8),
         "i_keyboard": (s_keyboard, 11.8, 7.4), "i_mouse": (s_mouse, 4.8, 8.4), "i_locked": (s_locked, 6.2, 8.6), "i_unlocked": (s_unlocked, 8.7, 8.6),
         "i_disk": (s_disk, 5.8, 7), "i_power": (s_power, 7.2, 8), "i_emblem": (s_emblem, 19.5, 6.2),
         "i_mains": (s_mains, 8, 5)}  # fmt: skip


def ibm(d, x, y, w, ink):
    """The letters with round bar ends, w wide, top left corner at x, y (pixels)."""
    p, h = w * 0.0527, w * 0.0300
    for r, bars in enumerate(LOGO):
        for a, b, c, e in bars:
            t = y + r * p
            q = [(x + v * w / 1000, t + u) for v, u in ((a, 0), (b, 0), (c, h), (e, h))]
            d.polygon(q, fill=ink)


def numeral(s):
    im, d, k = mask(6, 8)
    d.text((3 * k, 7 * k), s, font=art.font("Nimbus Sans:bold", 8.2 * k), fill=255, anchor="ms")
    return relief(im)


def knockout(size, rnd=False):
    """Outline of a square or round part that can be broken out: thin cuts with bridges between."""
    k = K * 2
    im = art.Image.new("RGBA", (round((size + 1) * k),) * 2, (30, 28, 22, 0))
    d = art.ImageDraw.Draw(im)
    c, a, b = (28, 26, 20, 235), 0.5 * k, (size + 0.5) * k
    t = round(0.5 * k)
    if rnd:
        for s in (20, 200):
            d.arc((a, a, b, b), s, s + 140, fill=c, width=t)
    else:
        m = size * k
        d.rectangle((a, a, b, b), outline=c, width=t)
        g = (28, 26, 20, 0)
        d.rectangle((a + m * 0.44, 0, a + m * 0.56, a + 2 * t), fill=g)
        for x in (0, b - 2 * t):
            d.rectangle((x, a + m * 0.24, x + 3 * t, a + m * 0.35), fill=g)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


# --- the badges ---------------------------------------------------------------------------------


def bow(cx, cy, rx, ry, a, b, n=10):
    """Points on an ellipse from angle a to b, in degrees clockwise from the right (y grows downwards)."""
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def glyph(c):
    """Middle lines of the badge's letters, traced from the photo: x in letter widths, y from the top 0 to the foot 1."""
    two = [(0, 0.28), *bow(0.5, 0.19, 0.5, 0.19, 180, 360), (1, 0.3), (0.93, 0.45), (0, 1), (1, 1)]
    ess = [(1, 0.27), *bow(0.5, 0.19, 0.5, 0.19, 0, -180), (0, 0.27), (0.12, 0.4), (0.88, 0.6), (1, 0.73), *bow(0.5, 0.81, 0.5, 0.19, 0, 180), (0, 0.73)]
    return {
        "P": [[(0, 1), (0, 0), (0.5, 0), *bow(0.5, 0.17, 0.5, 0.17, -90, 0), (1, 0.38), *bow(0.5, 0.38, 0.5, 0.17, 0, 90), (0, 0.55)]],
        "S": [ess], "/": [[(1, -0.07), (0, 1.07)]], "2": [two], "7": [[(0, 0), (1, 0), (0.42, 1)]],
        "4": [[(0.72, 1), (0.72, 0), (0.55, 0), (0, 0.72), (1.02, 0.72)]],
        "8": [[*bow(0.5, 0.19, 0.44, 0.19, -180, 0), (0.94, 0.3), *bow(0.5, 0.3, 0.44, 0.17, 0, 180), (0.06, 0.19)],
              [(0, 0.66), *bow(0.5, 0.64, 0.5, 0.17, 180, 360), (1, 0.81), *bow(0.5, 0.81, 0.5, 0.19, 0, 180), (0, 0.64)]],
        "6": [[(1, 0.27), *bow(0.5, 0.19, 0.5, 0.19, 0, -180), (0, 0.81), *bow(0.5, 0.81, 0.5, 0.19, 180, 0), (1, 0.6), *bow(0.5, 0.6, 0.5, 0.17, 0, -180)]],
        "D": [[(0, 0), (0.45, 0), *bow(0.45, 0.2, 0.55, 0.2, -90, 0), (1, 0.8), *bow(0.45, 0.8, 0.55, 0.2, 0, 90), (0, 1), (0, 0)]],
        "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    }[c]


# left and right edge of every letter, mm from the start of the line, measured in the photo
BADGE = (("P", 0, 1.33), ("S", 1.45, 2.74), ("/", 2.74, 3.84), ("2", 3.84, 5.31), ("7", 6.13, 7.53), ("7", 7.95, 9.36), ("4", 10.04, 11.63),
         ("8", 11.86, 13.26), ("6", 13.57, 14.9), ("D", 15.25, 16.61), ("X", 16.77, 18.18), ("2", 18.53, 20.0))  # fmt: skip


def word(item):
    """The text of a legend made by `valuepoint_modelm.txt`; None for its arrows."""
    fn = item[4]
    names = getattr(getattr(fn, "__code__", None), "co_freevars", ())
    return fn.__closure__[names.index("s")].cell_contents if names == ("s",) else None


def fitted(keys):
    """The keyboard's legends as in the photo from above: a word on a single key is at most 9.4 mm wide, and the
    figures of the main block are heavier than the letters."""
    for k in keys:
        items = []
        for it in k.items:
            kind, x, y, s, v = it
            t = word(it)
            if t and len(t) > 1 and k.w < 20:
                f = art.font("Nimbus Sans", 100)
                wide = max(f.getlength(q) for q in t.split("\n")) * s * 1.372 / 100
                s *= min(1.0, 9.4 / wide)
            items += [(kind, x + d, y, s, v) for d in ((0, 0.1, 0.2) if t and t.isdigit() and s < 3.8 else (0,))]
        k.items = items
    return keys


def front_print(t, ink):
    """Lettering on the front face of a key, 10 x 3.4 mm."""
    k = K * 2
    im = art.Image.new("L", (10 * k, round(3.4 * k)), 0)
    f = art.font("Nimbus Sans", 2.15 * 1.372 * k)
    art.ImageDraw.Draw(im).text((0.5 * k, 2.7 * k), t, font=f, fill=255, anchor="ls", stroke_width=1, stroke_fill=255)
    return inked(im, ink)


def badge_text():
    """'PS/2 77 486DX2': raised pale condensed letters, 20 x 3.6 mm, with their shade."""
    k, t, h = 48, 0.5, 3.6
    im = art.Image.new("L", (21 * k, round(4.7 * k)), 0)
    d = art.ImageDraw.Draw(im)
    for c, a, b in BADGE:
        w = 0.24 if c == "/" else t
        for line in glyph(c):
            p = [((0.4 + a + w / 2 + x * (b - a - w)) * k, (0.5 + t / 2 + y * (h - t)) * k) for x, y in line]
            d.line(p, fill=255, width=round(w * k), joint="curve")
            for x, y in (p[0], p[-1]):
                d.ellipse((x - w * k / 2, y - w * k / 2, x + w * k / 2, y + w * k / 2), fill=255)
    out = art.Image.new("RGBA", im.size, (58, 55, 44, 0))
    shade = art.Image.new("RGBA", im.size, (58, 55, 44, 255))
    shade.putalpha(im.point(lambda v: v * 0.75))
    for s in range(1, 9):
        out.alpha_composite(shade, (round(s * 0.012 * k), round(s * 0.035 * k)))
    pale = art.Image.new("RGBA", im.size, (226, 226, 222, 255))
    pale.putalpha(im)
    out.alpha_composite(pale)
    return out.resize((out.width // 2, out.height // 2), art.Image.LANCZOS)


def inked(im, ink=INK):
    im = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def g40():
    ink = (96, 104, 110)
    im = art.Image.new("RGBA", (24 * 24, 10 * 24), (*ink, 0))
    pic = art.text("G40", "Nimbus Roman", 11 * 24, ink, 0).resize((round(19.8 * 24), round(7.4 * 24)), art.Image.LANCZOS)
    im.alpha_composite(pic, ((im.width - pic.width) // 2, (im.height - pic.height) // 2))
    return im


def printed_power():
    im, d, k = mask(7.2, 8)
    s_power(d, k, 0.42)
    return inked(im)


def dimple(out, x, y, r, k):
    """A round hollow lit from above: shaded under its upper edge, light in its lower half."""
    import numpy as np

    n = round(2 * r * k)
    v, u = np.mgrid[0:n, 0:n] / (n / 2) - 1
    q = np.hypot(u, v)
    slope = np.clip(q, 0, 1) ** 1.4 * np.clip((1 - q) / 0.12, 0, 1)  # steepest near the edge, level in the middle
    lit = slope * (0.94 * v + 0.34 * u) / np.maximum(q, 1e-6)
    a = np.where(lit > 0, lit * 0.7, -lit * 0.34)
    rgb = np.where((lit > 0)[..., None], (255.0, 254.0, 246.0), (62.0, 58.0, 48.0))
    pic = art.Image.fromarray(np.dstack([rgb, a * 255]).round().astype("uint8"), "RGBA")
    out.alpha_composite(pic, (round(x * k - n / 2), round(y * k - n / 2)))


def display_sign(kind):
    """One button of the display's strip, 27 x 11 mm: its symbol between two round dimples. Traced from the photo of the strip."""
    im, d, k = mask(27, 11)
    cx, cy = 13.5, 5.2
    thick, thin = round(0.46 * k), round(0.28 * k)

    def ln(*p, w=thick):
        d.line([((cx + x) * k, (cy + y) * k) for x, y in p], fill=255, width=w, joint="curve")

    def screen(x=0.0, y=0.0, a=3.3, b=2.7, w=thick):
        """A picture tube's outline: four bulging sides and rounded corners."""
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            c, s = math.cos(t), math.sin(t)
            pts.append((x + a * math.copysign(abs(c) ** 0.42, c), y + b * math.copysign(abs(s) ** 0.42, s)))
        ln(*pts, *pts[:2], w=w)

    def arrow(x, y, dx, dy, s=1.5):
        """Open head with its point at x, y."""
        ln((x - dx * s - dy * s * 0.85, y - dy * s - dx * s * 0.85), (x, y), (x - dx * s + dy * s * 0.85, y - dy * s + dx * s * 0.85), w=thin)

    def solid(*p):
        d.polygon([((cx + x) * k, (cy + y) * k) for x, y in p], fill=255)

    if kind == 0:  # degauss: two strokes, two short arrows that meet at a dot
        ln((-4.4, 2.0), (-3.4, -2.1), w=round(0.6 * k))
        ln((-2.5, 2.0), (-1.5, -2.1), w=round(0.6 * k))
        for s in (-1, 1):
            c = 2.3 - s * 0.7
            solid((c, 0), (c - s * 0.95, -0.9), (c - s * 0.95, 0.9))
            ln((c - s * 0.9, 0), (c - s * 1.35, 0), w=round(0.5 * k))
        d.ellipse([v * k for v in (cx + 2.12, cy - 0.18, cx + 2.48, cy + 0.18)], fill=255)
    elif kind == 1:  # position: a thin outline and a bold one, shifted
        screen(0, -0.95, 3.0, 2.2, thin)
        screen(0, 0.6)
    elif kind == 2:
        screen(1.5, 0, 2.7, 2.3, thin)
        screen(-0.8, 0)
    elif kind in (3, 4):  # size
        screen()
        e, q = ((0, 1), 2.3) if kind == 3 else ((1, 0), 2.9)
        ln((-q * e[0], -q * e[1]), (q * e[0], q * e[1]), w=thin)
        for s in (-1, 1):
            arrow(s * q * e[0], s * q * e[1], s * e[0], s * e[1])
    elif kind == 5:  # pincushion: two curves bent inwards
        screen()
        for s in (-1, 1):
            ln(*((s * (2.7 - 1.25 * (1 - (i / 6 - 1) ** 2)), -2.4 + 0.4 * i) for i in range(13)), w=thin)
    elif kind == 6:  # trapezoid: two lines that run together upwards
        screen()
        for s in (-1, 1):
            ln((s * 1.7, -2.5), (s * 2.8, 2.3), w=thin)
    elif kind == 7:
        d.ellipse([v * k for v in (cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9)], outline=255, width=thick)
        for i in range(8):
            a = math.pi * i / 4
            ln(*((r * math.cos(a), r * math.sin(a)) for r in (2.5, 3.1)), w=round(0.4 * k))
    else:
        d.ellipse([v * k for v in (cx - 2.2, cy - 2.2, cx + 2.2, cy + 2.2)], outline=255, width=thick)
        d.pieslice([v * k for v in (cx - 2.2, cy - 2.2, cx + 2.2, cy + 2.2)], -90, 90, fill=255)
    out = inked(im)
    for s in (-1, 1):
        dimple(out, cx + s * 8.7, cy, 3.1, K)
    return out


def vent_grid():
    """Behind the ribs of the display's vents: brown-grey bars, 6 mm apart, over the dark inside. 77 mm high, stretched sideways."""
    im = art.Image.new("RGB", (16, 77 * 8), (14, 13, 12))
    d = art.ImageDraw.Draw(im)
    for i in range(14):
        d.rectangle((0, (2 + 5.95 * i) * 8, 16, (4.1 + 5.95 * i) * 8), fill=(172, 154, 138))
    return im


def g40_plate():
    """Rating plate of the display, 217.5 x 33 mm. Serial number, date and bar code are left out."""
    im, d, k = sheet(217.5, 33, (216, 212, 200), 8)
    ink = (52, 52, 54)

    def write(x, y, s, t, bold=False):
        pic = art.text(t, "Nimbus Sans:bold" if bold else "Nimbus Sans", round(s * k), ink, 0)
        im.paste(pic, (round(x * k), round((y - s * 0.72) * k)), pic)

    vpa.logo(d, 6 * k, 5 * k, 22.5 * k, (62, 128, 176), 0.03)
    for i, t in enumerate(("Marca Registrada", "", "®Registered Trademark of", "International Business Machines", "Corporation. IBM Canada", "Limited Registered User.")):
        write(4.5, 18 + 2.5 * i, 1.9, t)
    for x in (33.5, 92.5, 158):
        d.line((x * k, 0.8 * k, x * k, (32 if x < 40 else 18) * k), fill=ink, width=round(0.2 * k))
    write(35, 3, 2.5, "Type/Model:   6542 - 103", True)
    write(35, 5.9, 2.5, "Part Number: 96G1572", True)
    write(35, 8.8, 2.5, "Serial Number:", True)
    for i, t in enumerate(("V:  100 - 240", "A:  1.1 - 0.6", "Hz: 50/60")):
        write(76, 3 + 2.9 * i, 2.5, t, True)
    lines = ("Die in diesem Gerät entstehenden Röntgenstrahlen werden", "durch die eigensichere Kathodenstrahlröhre ausreichend", "abgeschirmt.", "",
             "This device complies with Part 15 of the FCC rules. Operation is", "subject to the following two conditions: (1) this device may not", "cause harmful interference, and (2) this device must accept any", "interference received, including interference that may cause", "undesired operation.")  # fmt: skip
    for i, t in enumerate(lines):
        write(35, 12.4 + 2.35 * i, 1.95, t)
    write(94, 3, 2.1, "Product complies with DHHS Rules - 21CFR")
    write(94, 5.6, 2.1, "Subchapter J applicable at date of manufacture")
    write(94, 8.4, 2.5, "Manufactured:", True)
    write(94, 11.6, 2.1, "Copyright code contained herein.")
    d.rectangle([v * k for v in (94, 13.4, 124, 17.4)], outline=ink, width=round(0.25 * k))
    write(95.5, 16.3, 2.4, "FCC ID:  ANO65421")
    write(128, 14.6, 2.1, "Canada ICES - 003 Class B")
    write(128, 17.3, 2.1, "Canada NMB - 003 Classe B")
    for i, t in enumerate(("Manufactured by", "IBM United Kingdom Limited", "Greenock, Scotland, UK")):
        write(159.5, 2.6 + 2.6 * i, 2.1, t)
    for x, t in ((195, "25 kV"), (205, "12 Kg")):
        d.polygon([v * k for v in (x, 7.2, x + 7.6, 7.2, x + 3.8, 0.8)], fill=(226, 184, 40))
        write(x + 0.8, 9.2, 2.3, t, True)
    vpa.csa(d, k, 163, 14, 2.4)
    vpa.ul(d, k, 171, 13, 2.4)
    write(166.5, 17.8, 1.9, "167G ITE")
    write(167, 20, 1.9, "LISTED")
    write(177, 15.2, 3.0, "NOM-018", True)
    d.line([v * k for v in (177, 11.8, 183.5, 11.8)], fill=ink, width=round(0.25 * k))
    d.ellipse([v * k for v in (190, 12, 193.8, 15.8)], outline=ink, width=round(0.25 * k))
    write(191.1, 14.8, 2.4, "S")
    d.rounded_rectangle([v * k for v in (196, 11.4, 202.4, 16.2)], 0.8 * k, outline=ink, width=round(0.25 * k))
    write(197.1, 14.7, 2.3, "VCCI")
    for x in (208.3, 212.6):  # CE
        d.arc([v * k for v in (x - 2.4, 11.4, x + 2.4, 16.2)], 90, 270, fill=ink, width=round(0.7 * k))
    d.line([v * k for v in (210.4, 13.8, 212.4, 13.8)], fill=ink, width=round(0.7 * k))
    for i, t in enumerate(("Apparaten skall anslutas till jordat nätuttag.", "", "A sample of this type was tested and complied with", "guidelines in the Swedish document MPR 1990: 10")):
        write(166, 23.4 + 2.3 * i, 2.05, t)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def comb60(w, h, k=22):
    """Mating face of the 60-contact SCSI port: a tongue with a row of contacts on each long side."""
    im, d, k = sheet(w, h, (16, 16, 18), k)
    d.rounded_rectangle((1.6 * k, (h / 2 - 1.1) * k, (w - 1.6) * k, (h / 2 + 1.1) * k), radius=0.4 * k, fill=(34, 34, 37))
    for i in range(30):
        x = w / 2 + (i - 14.5) * 1.27
        for y in (h / 2 - 1.0, h / 2 + 0.5):
            d.rectangle(((x - 0.22) * k, y * k, (x + 0.22) * k, (y + 0.5) * k), fill=(148, 126, 74))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def key_badge():
    """Keyboard badge of this set: blue letters on a grey oval, as on the keyboard photographed with this display."""
    def paint(d, k, c):
        vpa.logo(d, c - 8.9 * k, c - 3.5 * k, 17.6 * k, (56, 126, 186), 0.034)

    return vpa.slanted(27, 19, 24, (166, 161, 152), 36, paint)


def artwork(a):
    import keyboard as kb
    import ports

    from machines import valuepoint_modelm as mm

    out = {}
    at = art.Atlas(4096, 2048, bg=(40, 40, 42, 255), pad=6)
    dt = art.Atlas(2048, 2048, pad=6)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("btext", badge_text())
    for n, (fn, w, h) in SIGNS.items():
        im, d, k = mask(w, h)
        fn(d, k)
        put(n, relief(im))
    for s in "12345":
        put("n" + s, numeral(s))
    put("ko14", knockout(14.5))
    put("ko9", knockout(9.0, True))
    put("volt", art.text("115V", "Nimbus Sans Narrow:bold", 72, (232, 226, 214), 0))
    put("mb288", art.text("2.88", "Nimbus Sans:bold", 60, (226, 238, 242), 0))
    put("vp_mlabel", vpa.mouse_label())
    put("vp_mlogo", vpa.mouse_logo())
    put("cross", vpa.cross())
    put("g40", g40())
    put("power", printed_power())
    for i in range(9):
        put(f"s{i}", display_sign(i))
    put("sysrq", front_print("SysRq", (58, 122, 92)))
    put("break", front_print("Break", INK))
    dt.im.save(f"{a}/ps2_decals.png")

    put("g40plate", g40_plate(), at)
    put("g40grid", vent_grid(), at)
    put("vp_klabel", vpa.label_kbd(), at)
    put("vp_kbadge", key_badge(), at)
    put("vp_locks", vpa.lock_panel(), at)
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)), at)
    hd = [((i - 2) * 2.29 + s, z, 0.55) for z, s in ((1.98, 0.38), (0, -0.38), (-1.98, 0.38)) for i in range(5)]
    put("hd15", ports.face_art(17.3, 8.7, hd, bg=(34, 33, 32)), at)
    put("minidin", ports.minidin_art(9.6, 6), at)
    put("scsi", comb60(41.6, 6.6), at)
    out["swatch"] = {}
    for n, c in {**vpa.SWATCH, **SWATCH}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ps2_plates.png")
    out["vp_keys"] = kb.legends(fitted(mm.layout()), f"{a}/ps2_keys.png", (36, 37, 44), "Nimbus Sans", mm.TOP, 10.0, (4096, 1024))
    return out
