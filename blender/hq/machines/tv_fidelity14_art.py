"""Printed matter of the Fidelity 14 inch television (tv_fidelity14.py), drawn from its photos.

`pictures()` gives {name: (picture, height in mm)}: put them all into the decal atlas of the machine
that shows the set, and SWATCH into its patches of plain colour (see spectrum_art.artwork).
"""

import math
import os

import art

SYS = "/System/Library/Fonts/"
# plain small parts of the set; names start with tv so that they do not meet the machine's own
SWATCH = {"tvvoid": "#060606", "tvblack": "#101012", "tvsoft": "#161617", "tvpanel": "#120a0d", "tvred": "#e8203c", "tvcloth": "#2a2620", "tvnickel": "#b7b6b1",
          "tvscrew": "#6d6c6a", "tvlead": "#1d1d1f", "tvtan": "#8a4a30", "tvrubber": "#101011"}  # fmt: skip
CREAM, WHITE = (216, 212, 196), (232, 232, 228)
PPM = 18.0


def face(px, index=10, name="HelveticaNeue.ttc"):
    path = SYS + name
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)), index=index)
    return art.font("Nimbus Sans:bold", px)


def words(s, cap, color, width=None, index=10, name="HelveticaNeue.ttc", k=PPM):
    ss = 3
    f = face(200, index, name)
    f = face(200 * cap * k * ss / -f.getbbox("H", anchor="ls")[1], index, name)
    im = art.Image.new("L", (round(f.getlength(s) + 4 * cap * k * ss), round(3 * cap * k * ss)), 0)
    art.ImageDraw.Draw(im).text((2 * cap * k * ss, 2 * cap * k * ss), s, font=f, fill=255, anchor="ls")
    im = im.crop(im.getbbox())
    w = im.width / ss if width is None else width * k
    im = im.resize((round(w), round(im.height / ss)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


# FIDELITY as drawn on the set: heavy condensed letters with soft corners; x along the frame, y down, frame 255 x 72
LETTERS = [
    [(18, 11), (46, 11), (46, 21), (30, 21), (30, 31), (45, 31), (45, 41), (30, 41), (30, 61), (18, 61)],
    [(49, 11), (61, 11), (61, 61), (49, 61)],
    [(103, 11), (130, 11), (130, 21), (115, 21), (115, 31), (129, 31), (129, 41), (115, 41), (115, 51), (131, 51), (131, 61), (103, 61)],
    [(134, 11), (146, 11), (146, 51), (159, 51), (159, 61), (134, 61)],
    [(163, 11), (175, 11), (175, 61), (163, 61)],
    [(178, 11), (217, 11), (225, 29), (233, 11), (246, 11), (231, 42), (231, 61), (219, 61), (219, 42), (209, 21), (200, 21), (200, 61), (188, 61), (188, 21), (178, 21)],
]  # fmt: skip


def logo():
    """The two framed fields: the round-headed f and the name. 23.6 x 5.6 mm."""
    k = 24.0
    ss = 4
    u = 19.1 / 255 * k * ss  # one unit of the traced drawing
    w, h = round(317 * u), round(74 * u)
    im = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(im)

    def frame(x0, x1):
        d.rounded_rectangle((x0 * u, 1 * u, x1 * u, 73 * u), radius=2 * u, fill=255)
        d.rectangle(((x0 + 4) * u, 5 * u, (x1 - 4) * u, 69 * u), fill=0)

    frame(1, 53)
    frame(61, 316)
    ox = 61
    for p in LETTERS:
        d.polygon([((ox + x) * u, (y + 1) * u) for x, y in p], fill=255)
    # the D with its round bowl
    d.rounded_rectangle(((ox + 65) * u, 12 * u, (ox + 99) * u, 62 * u), radius=11 * u, fill=255)
    d.rectangle(((ox + 65) * u, 12 * u, (ox + 78) * u, 62 * u), fill=255)
    d.rounded_rectangle(((ox + 77) * u, 22 * u, (ox + 87) * u, 52 * u), radius=4 * u, fill=0)
    # the f: stem, thin cross bar, hook, and the ball that cuts into it
    d.polygon([(x * u, y * u) for x, y in ((18, 35), (37, 35), (37, 62), (18, 62))], fill=255)
    d.polygon([(x * u, y * u) for x, y in ((13, 35), (43, 35), (37, 39), (18, 39))], fill=255)
    d.ellipse((17 * u, 15 * u, 41 * u, 45 * u), fill=255)
    d.polygon([(x * u, y * u) for x, y in ((37.5, 39), (45, 39), (45, 50), (37.5, 50))], fill=0)
    d.ellipse((23.5 * u, 12.5 * u, 45.5 * u, 34.5 * u), fill=0)
    d.ellipse((25 * u, 14 * u, 44 * u, 33 * u), fill=255)
    d.rectangle((41 * u, 33.5 * u, 46 * u, 35 * u), fill=0)
    im = im.resize((w // ss, h // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*WHITE, 0))
    out.putalpha(im)
    return out


def bars():
    """Green, red and blue leaning bars, 13.4 x 5.7 mm."""
    k, ss, w, h = 24.0, 4, 13.4, 5.7
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
    for i, c in enumerate(((66, 170, 142), (226, 76, 52), (38, 104, 214))):
        m = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
        x = 0.05 + i * 3.95
        p = [(x, h), (x + 2.75, h), (x + 5.4, 0), (x + 2.65, 0)]
        art.ImageDraw.Draw(m).polygon([(a * k * ss, b * k * ss) for a, b in p], fill=255)
        q = art.Image.new("RGBA", out.size, (*c, 0))
        q.putalpha(m.resize(out.size, art.Image.LANCZOS))
        out = art.Image.alpha_composite(out, q)
    return out


def selector():
    """Print between the two programme keys: 1-8 with its two triangles, 10 x 9.4 mm."""
    k, ss, w, h = 20.0, 4, 6.4, 9.6
    m = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(m)
    u = k * ss
    t = round(0.24 * u)
    for p in ([(4.5, 3.0), (5.95, 3.0), (5.22, 0.75)], [(0.45, 6.9), (1.9, 6.9), (1.17, 9.15)]):
        p = [(x * u, y * u) for x, y in p]
        d.line([*p, p[0], p[1]], fill=255, width=t, joint="curve")
    d.line([(0.6 * u, 4.15 * u), (1.0 * u, 4.15 * u), (1.0 * u, 5.95 * u)], fill=255, width=t)
    d.line([(1.8 * u, 5.0 * u), (3.9 * u, 5.0 * u)], fill=255, width=t)
    d.ellipse((4.6 * u, 4.05 * u, 5.7 * u, 5.05 * u), outline=255, width=t)
    d.ellipse((4.5 * u, 4.85 * u, 5.8 * u, 6.05 * u), outline=255, width=t)
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*CREAM, 0))
    out.putalpha(m.resize(out.size, art.Image.LANCZOS))
    return out


def warning():
    """White print on the sunk black field at the rear, 87 x 51 mm."""
    k, w, h = 9.0, 87.0, 51.0
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))

    def put(s, cap, x, low, width, index=1, name="Helvetica.ttc"):
        p = words(s, cap, WHITE, width, index, name, k)
        im.paste(p, (round(x * k), round((h - low) * k) - p.height), p)

    x0, y0, x1, y1 = 16.9, 30.9, 71.4, 38.0
    art.ImageDraw.Draw(im).rectangle((x0 * k, (h - y1) * k, x1 * k, (h - y0) * k), outline=WHITE, width=round(0.55 * k))
    put("WARNING  HIGH  VOLTAGE", 3.0, 18.9, 32.9, 50.6)
    put("DISCONNECT FROM MAINS SUPPLY", 2.2, 15.3, 27.0, 57.2)
    put("BEFORE REMOVING THIS COVER", 2.2, 17.8, 22.9, 52.4)
    put("240v", 2.2, 33.4, 12.2, 7.6)
    put("50Hz", 2.2, 45.2, 12.2, 7.6)
    d = art.ImageDraw.Draw(im)
    d.line([((41.4 + 3.2 * i / 16) * k, (h - 13.3 - 0.6 * math.sin(2 * math.pi * i / 16)) * k) for i in range(17)], fill=WHITE, width=round(0.4 * k))
    put("MADE IN ENGLAND", 1.6, 32.6, 3.0, 21.0)
    return im


def aerial_sign():
    """ANT. and the aerial sign, moulded into the panel: drawn as a dark sunk mark, 9.4 x 11 mm."""
    k, w, h = 18.0, 9.6, 11.0
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (12, 12, 13, 0))
    p = words("ANT.", 2.9, (12, 12, 13), 9.2, 1, "Helvetica.ttc", k)
    im.paste(p, (2, 2), p)
    d = art.ImageDraw.Draw(im)
    x, t = 4.6, round(0.55 * k)
    d.line([(x * k, 4.4 * k), (x * k, 10.4 * k)], fill=(12, 12, 13, 255), width=t)
    for s in (-1, 1):
        d.line([(x * k, 6.4 * k), ((x + s * 1.5) * k, 4.4 * k)], fill=(12, 12, 13, 255), width=t)
    return im


def moulded(s, cap, width, k=PPM):
    """Raised letters in the plastic's own colour: a lit and a dark edge."""
    lit, dark = words(s, cap, (92, 92, 97), width, 0, "Helvetica.ttc", k), words(s, cap, (6, 6, 7), width, 0, "Helvetica.ttc", k)
    im = art.Image.new("RGBA", (lit.width + 5, lit.height + 5), (0, 0, 0, 0))
    im.paste(dark, (4, 4), dark)
    im.paste(lit, (2, 2), lit)
    mid = words(s, cap, (30, 30, 33), width, 0, "Helvetica.ttc", k)
    im.paste(mid, (3, 3), mid)
    return im


def pictures():
    out = {"tv_logo": (logo(), 74 * 19.1 / 255), "tv_bars": (bars(), 5.7), "tv_sel": (selector(), 9.6), "tv_warn": (warning(), 51.0), "tv_ant": (aerial_sign(), 11.0)}
    out["tv_made"] = (words("MADE  IN  ENGLAND", 1.65, CREAM, 22.1, 0, "Helvetica.ttc"), 1.65)
    for i in range(1, 9):
        p = words(str(i), 2.1, CREAM, None, 5, "Avenir Next.ttc")
        out[f"tv_{i}"] = (p, 2.1)
    for s, w in (("VOLUME", 15.0), ("BRIGHTNESS", 22.4), ("CONTRAST", 19.7), ("COLOUR", 14.3), ("POWER", 13.4)):
        out["tv_" + s] = (words(s, 2.1, CREAM, w, 7, "Avenir Next.ttc"), 2.1)
    for s, w in (("SEARCH", 17.0), ("STORE", 13.4)):
        p = moulded(s, 3.6, w)
        out["tv_" + s] = (p, p.height / PPM)
    return out
