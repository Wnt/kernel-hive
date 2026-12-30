"""Labels of the units inside the Power Macintosh 9500. What cannot be read in the pictures stands as grey bars; serial numbers and the
numbers of bar codes are left out."""

import random

from machines.quadra800 import labels as q8
from machines.ibm5160.open_art import mix

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

INK = (52, 54, 60)


def bars(d, rng, k, x0, x1, y, mm, bg, words=(1.6, 6.5), end=1.0):
    """One unreadable line of print: grey words between x0 and x1."""
    x, stop = x0, x0 + (x1 - x0) * end
    while x < stop - 1:
        q = min(rng.uniform(*words), stop - x)
        d.rectangle((x * k, (y - mm / 2) * k, (x + q) * k, (y + mm / 2) * k), fill=mix(bg, INK, 0.5))
        x += q + mm * 0.8


def caution(k=7):
    """Upper label on the wall of the supply: the sign of danger and lines in several languages."""
    w, h, bg = 106, 64, (222, 224, 228)
    im, rng = Image.new("RGB", (w * k, h * k), bg), random.Random(1)
    d = ImageDraw.Draw(im)
    d.polygon([(2 * k, 12 * k), (13 * k, 12 * k), (7.5 * k, 2.4 * k)], outline=INK, width=round(0.6 * k))
    d.line((7.5 * k, 5.4 * k, 7.5 * k, 9.2 * k), fill=INK, width=round(0.8 * k))
    d.rectangle((7.1 * k, 10 * k, 7.9 * k, 10.8 * k), fill=INK)
    for i in range(18):
        y = 4 + 3.3 * i
        bars(d, rng, k, 17 if i < 6 else 4, 101, y, 1.3, bg, end=rng.uniform(0.86, 1) if i % 3 else 0.62)
    return im


def ratings(k=7):
    """Lower label of the supply: ratings, signs of approval and a bar code without its number."""
    w, h, bg = 60, 78, (224, 226, 230)
    im, rng = Image.new("RGB", (w * k, h * k), bg), random.Random(2)
    d = ImageDraw.Draw(im)
    for i in range(3):
        bars(d, rng, k, 5, 56, 4 + 3.2 * i, 1.4, bg, end=(0.9, 0.7, 0.8)[i])
    for y in (18, 48):
        d.line((3 * k, y * k, 57 * k, y * k), fill=INK, width=2)
    d.line((29 * k, 18 * k, 29 * k, 48 * k), fill=INK, width=2)
    for i in range(8):
        bars(d, rng, k, 4.5, 27, 21.4 + 3.3 * i, 1.3, bg, end=rng.uniform(0.6, 1))
        bars(d, rng, k, 31.5, 56, 21.4 + 3.3 * i, 1.3, bg, end=rng.uniform(0.6, 1))
    for x in (8, 21, 35, 49):
        d.ellipse(((x - 3) * k, 50.4 * k, (x + 3) * k, 56.4 * k), outline=INK, width=3)
        bars(d, rng, k, x - 1.6, x + 1.6, 53.4, 1.4, bg)
    x = 4.0
    while x < 56:
        q = rng.choice((0.4, 0.4, 0.9))
        d.rectangle((x * k, 61 * k, (x + q) * k, 72 * k), fill=INK)
        x += q + rng.choice((0.5, 0.5, 1.0))
    return im


def laser(k=7):
    """Yellow laser label on the lid of the CD-ROM drive, in a black frame."""
    w, h, bg = 108, 24, (232, 212, 30)
    im, rng = Image.new("RGB", (w * k, h * k), (30, 30, 32)), random.Random(3)
    d = ImageDraw.Draw(im)
    d.rectangle((1.8 * k, 1.8 * k, (w - 1.8) * k, (h - 1.8) * k), fill=bg)
    for i in range(7):
        bars(d, rng, k, 5, 48, 4.4 + 2.5 * i, 1.0, bg, end=rng.uniform(0.7, 1))
        bars(d, rng, k, 53, 103, 4.4 + 2.5 * i, 1.0, bg, end=rng.uniform(0.6, 1))
    return im


def drive(k=7):
    """White label beside it: the maker's sign at one corner, columns of small print."""
    from machines.pm9500.inart import apple

    w, h, bg = 108, 42, (232, 234, 236)
    im, rng = Image.new("RGB", (w * k, h * k), bg), random.Random(4)
    d = ImageDraw.Draw(im)
    apple(d, 7 * k, 5.6 * k, 2.0 * k, INK, bg)
    for i in range(4):
        bars(d, rng, k, 13, 60, 4.4 + 2.8 * i, 1.2, bg, end=rng.uniform(0.6, 1))
    for i in range(8):
        bars(d, rng, k, 6, 38, 19 + 2.8 * i, 1.0, bg, end=rng.uniform(0.5, 1))
        bars(d, rng, k, 70, 102, 8 + 2.8 * i, 1.0, bg, end=rng.uniform(0.5, 1))
    d.rectangle((44 * k, 20 * k, 66 * k, 36 * k), outline=INK, width=2)
    return im


def plain(w, h, rows=0, k=8, seed=7, bg=(232, 232, 228)):
    im, rng = Image.new("RGB", (round(w * k), round(h * k)), bg), random.Random(seed)
    d = ImageDraw.Draw(im)
    for i in range(rows):
        bars(
            d,
            rng,
            k,
            w * 0.08,
            w * 0.92,
            h * (i + 0.8) / (rows + 0.6),
            min(1.2, h / rows * 0.4),
            bg,
            (1, w * 0.18),
            rng.uniform(0.6, 1),
        )
    return im


def cell(k=10):
    """Wrapper of the battery: white with a pink band at one end and dark blue print, not readable."""
    im = plain(25, 45, 3, k, bg=(232, 230, 234))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 2.6 * k, im.height), fill=(206, 62, 128))
    for y in (7, 22, 37):
        d.rectangle((7 * k, y * k, 19 * k, (y + 2.4) * k), fill=(38, 40, 92))
    return im


def labels():
    old = q8.labels()
    keep = {n: old[n] for n in ("l_x2", "l_trafo", "l_floppypcb", "l_diskpcb")}
    hub = Image.new("RGB", (342, 342), (32, 33, 35))
    ImageDraw.Draw(hub).ellipse((2, 2, 340, 340), fill=(214, 214, 222))
    return keep | {"l_caution": caution(), "l_ratings": ratings(), "l_laser": laser(), "l_cd": drive(), "l_code": plain(44, 7, 1), "l_white": plain(22, 9, 2), "l_disk": plain(70, 52, 9, seed=9), "l_fan": hub,
                   "l_battery": cell(), "l_top": plain(22, 8, 1, bg=(196, 198, 200))}  # fmt: skip
