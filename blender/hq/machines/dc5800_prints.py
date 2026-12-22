"""Printed matter of the dc5800's desk set (monitor L1950g, keyboard KU-0316, mouse), drawn with Pillow. No serial numbers,
no seller's stickers. Sources: dc5800.sources.md.
"""

import art
import ports

from machines import dc5800_mark as hp
from machines.ibm5160_art import write
from machines.pc300pl_art import clear, done, line, rect

FONT = "Helvetica Neue"
BOLD = FONT + ":bold"
NIGHT = (44, 42, 116, 255)


# letters of two words as (glyph, left, right, top, bottom) read off level photographs, the base line at 0 and capitals 1 high
COMPAQ = (("H", 0.0, 0.742, 1, 0), ("P", 0.932, 1.547, 1, 0), ("C", 1.932, 2.695, 1.02, -0.02), ("o", 2.747, 3.405, 0.74, -0.02), ("m", 3.526, 4.400, 0.74, 0),
          ("p", 4.516, 5.179, 0.74, -0.33), ("a", 5.268, 5.879, 0.74, -0.02), ("q", 6.026, 6.668, 0.74, -0.33))  # fmt: skip
L1950G = (("H", 0.0, 0.896, 1, 0), ("P", 1.016, 1.632, 1, 0), ("L", 2.056, 2.560, 1, 0), ("1", 2.640, 2.976, 1, 0), ("9", 3.120, 3.872, 1.02, 0), ("5", 4.0, 4.656, 1, -0.02),
          ("0", 4.776, 5.536, 1.02, -0.02), ("g", 5.656, 6.416, 0.72, -0.35))  # fmt: skip


def traced(letters, ink, cap=80, bold=0):
    """A word with every letter set to its traced place and size; `bold` thickens the strokes by that many pixels a side."""
    from PIL import ImageFilter

    top, low = 1.04, -0.36
    im = art.Image.new("L", (round(letters[-1][2] * cap) + 4, round((top - low) * cap) + 4), 0)
    for c, x0, x1, z1, z0 in letters:
        g = art.text(c, "Futura:medium", 4 * cap, (0, 0, 0), 0).getchannel("A")
        w, h = round((x1 - x0) * cap) - 2 * bold, round((z1 - z0) * cap) - 2 * bold
        cell = art.Image.new("L", (w + 2 * bold, h + 2 * bold), 0)
        cell.paste(g.crop(g.getbbox()).resize((w, h), art.Image.LANCZOS), (bold, bold))
        if bold:
            cell = cell.filter(ImageFilter.MaxFilter(2 * bold + 1))
        im.paste(255, (2 + round(x0 * cap), 2 + round((top - z1) * cap)), cell)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def roundel(light, dark=None, side=274):
    """The round hp mark: a light disc with the letters cut out of it, or filled with `dark`."""
    n = 1300
    s = n / (2 * hp.DISC[2])
    ox, oy = hp.DISC[0] - hp.DISC[2], hp.DISC[1] - hp.DISC[2]
    whole, cut = art.Image.new("L", (n, n), 0), art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(cut)
    for im in (whole, cut):
        art.ImageDraw.Draw(im).ellipse((0, 0, n - 1, n - 1), fill=255)
    for p, v in ((hp.H, 0), (hp.P, 0), (hp.EYE, 255)):
        d.polygon([((x - ox) * s, (y - oy) * s) for x, y in p], fill=v)
    im = art.Image.new("RGBA", (n, n), (*light, 0))
    im.putalpha(cut)
    if dark:
        under = art.Image.new("RGBA", (n, n), (*dark, 0))
        under.putalpha(whole)
        under.alpha_composite(im)
        im = under
    return im.resize((side, side), art.Image.LANCZOS)


def hpbox(w, h, back, light, dark, k=22):
    """Rectangular hp badge: the round mark in the middle of a dark plate."""
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*back, 255))
    r = roundel(light, dark, round(h * 0.84 * k))
    im.alpha_composite(r, ((im.width - r.width) // 2, (im.height - r.height) // 2))
    return im


def tco():
    """TCO'03 approval label of the monitor, 11.4 x 11.4 mm. Tall narrow letters: the bar of the T runs on over the small c and o."""
    im, d, k = clear(11.4, 11.4, 30, NIGHT[:3])
    white, red, amber = (240, 240, 240, 255), (232, 70, 44, 255), (240, 196, 50, 255)
    d.rounded_rectangle((0, 0, 11.4 * k, 11.4 * k), radius=0.7 * k, fill=NIGHT)
    for i, c in enumerate(((206, 60, 60), (226, 150, 50), (240, 214, 60), (90, 170, 80))):
        rect(d, k, 4.9 + 1.45 * i, 1.5, 1.4, 0.5, (*c, 255))
    write(d, k, 1.5, 2.0, 1.4, "TCO", BOLD, white, "ls")
    rect(d, k, 3.3, 3.45, 4.7, 0.75, white)
    rect(d, k, 1.95, 5.0, 0.85, 3.6, white)
    for x, gap in ((3.55, True), (5.05, False)):
        d.rounded_rectangle(((x - 0.62) * k, 4.25 * k, (x + 0.62) * k, 6.8 * k), radius=0.5 * k, outline=white, width=round(0.45 * k))
        if gap:
            rect(d, k, x + 0.5, 5.5, 0.6, 0.7, NIGHT)
    d.rounded_rectangle((6.35 * k, 3.1 * k, 8.0 * k, 6.8 * k), radius=0.7 * k, outline=red, width=round(0.55 * k))
    line(d, k, [(8.6, 3.4), (10.1, 3.4), (9.3, 4.65), (10.0, 5.1), (10.0, 6.2), (9.6, 6.55), (8.6, 6.55)], 0.55, amber)
    write(d, k, 5.7, 8.7, 1.6, "DISPLAYS", BOLD, white, "ms")
    rect(d, k, 5.7, 10.0, 8.6, 0.35, (150, 150, 200, 255))
    return done(im)


def button(kind):
    """Embossed sign of one monitor button, 16 x 5.4 mm."""
    ink = (112, 114, 118)
    im, d, k = clear(16, 5.4, 24, ink)
    c = (*ink, 255)
    if kind == "menu":
        for i in range(4):
            line(d, k, [(6.0, 1.2 + i), (9.2, 1.2 + i)], 0.35, c)
        line(d, k, [(8.2, 0.9), (10.0, 2.7), (8.2, 4.5)], 0.3, c)
    elif kind == "power":
        d.arc((6.4 * k, 1.1 * k, 9.6 * k, 4.3 * k), -55, 235, fill=c, width=round(0.35 * k))
        line(d, k, [(8, 0.6), (8, 2.6)], 0.35, c)
    else:
        line(d, k, [(6.6, 2.7), (9.4, 2.7)], 0.4, c)
        if kind == "plus":
            line(d, k, [(8, 1.3), (8, 4.1)], 0.4, c)
        write(d, k, 15.6, 4.8, 1.7, "auto" if kind == "minus" else "input", FONT, c, "rs")
    return done(im)


def dvid_face():
    """DVI-D: three rows of eight, the flat blade alone at the end."""
    holes = [(-9.0 + 1.905 * i, 1.905 * (1 - j), 0.5) for j in range(3) for i in range(8)]
    return ports.face_art(24.4, 7.2, holes, [(9.4, 0, 4.4, 0.7, (12, 12, 12))], bg=(226, 226, 220))


def lamps():
    """Signs over the three keyboard lamps, 46 x 4 mm: 1, A and an arrow to a line."""
    ink = (52, 53, 56)
    im, d, k = clear(46, 4, 24, ink)
    c = (*ink, 255)
    write(d, k, 3.8, 3.5, 3.1, "1", FONT, c, "ms")
    write(d, k, 23.0, 3.5, 3.1, "A", FONT, c, "ms")
    line(d, k, [(42.2, 0.5), (42.2, 2.7)], 0.32, c)
    d.polygon([(41.3 * k, 1.8 * k), (43.1 * k, 1.8 * k), (42.2 * k, 3.0 * k)], fill=c)
    line(d, k, [(41.2, 3.4), (43.2, 3.4)], 0.32, c)
    return done(im)


def notice():
    """Safety notice between the Page keys and the arrows, 56 x 13.6 mm. The photographs show it in Spanish and Arabic; the English
    wording is an ESTIMATE."""
    k, back = 24, (54, 55, 58, 255)
    im = art.Image.new("RGBA", (56 * k, round(13.6 * k)), back)
    d = art.ImageDraw.Draw(im)
    c = (206, 206, 204, 255)
    d.polygon([(8.6 * k, 4.2 * k), (10.2 * k, 1.3 * k), (11.8 * k, 4.2 * k)], fill=c)
    write(d, k, 10.2, 3.9, 2.0, "!", BOLD, back, "ms")
    write(d, k, 13.2, 4.2, 3.0, "IMPORTANT NOTICE", BOLD, c, "ls")
    line(d, k, [(1.5, 5.2), (54.5, 5.2)], 0.2, c)
    for i, s in enumerate(("For safe and comfortable use, read the", "Safety & Comfort Guide.", "www.hp.com/ergo")):
        write(d, k, 28, 7.6 + 2.3 * i, 1.95, s, FONT, c, "ms")
    return im


__all__ = ["COMPAQ", "L1950G", "button", "dvid_face", "hpbox", "lamps", "notice", "roundel", "tco", "traced"]
