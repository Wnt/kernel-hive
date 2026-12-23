"""Solder side of the Hi-Tek keyboard of the Dragon 32, "A/W 107044-1F", drawn after one photo: dragon32.sources.md, "Inside".
ESTIMATE: which line of the key matrix goes where."""

import random

import art
from c64_art import face
from machines import dragon32_art as closed

FONT = "BarlowSemi-Medium.ttf"
GREEN = (104, 204, 112)
KPPM = 6.4
TAN, SHADE = (205, 172, 116), (15, 13, 10)
KB = (-151.5, 149.5, 38.5, 125.6)  # keyboard board along its own slope, mm

KEYSCREWS = [(141, 114.7), (83.5, 113.8), (-46, 112.0), (-141, 112.9), (136, 99.3), (76, 98.4), (17, 98.4), (-38, 98.4), (-97, 98.4), (134, 82.0), (112, 82.0), (43, 81.1), (-55, 80.2), (-120, 81.1),
             (121, 63.5), (55, 63.0), (-27, 62.1), (-92, 62.1), (23, 43.0)]  # fmt: skip
PEGS = [(9, 110.0), (87, 43.0), (-60, 43.0)]


def keyboard_back():
    """Solder side of the keyboard as one sees it from below: the right-hand end of the keys is at the left."""
    x0, x1, y0, y1 = KB
    k = KPPM
    green, copper = GREEN, (98, 142, 62)
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), green)
    d = art.ImageDraw.Draw(im)
    rnd = random.Random(53)

    def p(x, y):
        return (x1 - x) * k, (y1 - y) * k

    def line(pts, w=0.55):
        d.line([p(*q) for q in pts], fill=copper, width=max(1, round(w * k)), joint="curve")

    pin = [-74.6 + (i - 7.5) * 2.54 for i in range(16)]
    rows = {closed.ROW1: 101.6, closed.ROW2: 82.4, closed.ROW3: 63.4, closed.ROW4: 45.2}
    n = 0
    for base, cnt in (
        (101.6, 4),
        (82.4, 5),
        (63.4, 4),
        (45.2, 3),
    ):  # bundles between the rows, each line to its place in the ribbon
        for i in range(cnt):
            y = base + (i - cnt / 2) * 1.35
            a, b = 128 - 9 * i, -100 + 14 * i
            line([(a, y - 3), (a - 3, y), (0, y), (-10, y + 1.2 * (i % 2)), (b, y + 1.2 * (i % 2)), (b - 4, y + 4)])
            x = -112 - 1.5 * n if base < 80 else pin[n] + 3
            line(
                [(b, y), (x, y), (x, 113.4 - 0.7 * n * 0.4), (pin[n], 120), (pin[n], 124.0)]
                if base < 80
                else [(x, y), (pin[n], y + 5), (pin[n], 124.0)]
            )
            n += 1
    line([(-146, 120), (-146, 47), (-138, 40.6), (132, 40.6), (147, 52), (147, 112), (136, 122), (-40, 122)], 0.8)
    line([(143, 108), (143, 55), (131, 43), (108, 43)])
    for i, (name, x, y, _) in enumerate(q for q in closed.keys()):
        base = rows[y]
        line([(x - 2.5, y - 2), (x - 6, y - 5.6)])
        if i % 2:
            line([(x + 2.6, y), (x + 5.2, y - 3), (x + 5.2, base + 1.4)])
        else:
            line([(x - 2.5, y - 2), (x - 2.5, base + 2.5)])
        for dx, dy in ((-2.4, -1.8), (2.6, 0), (-6.0, -5.6), *(((6.4, 0.6),) if rnd.random() < 0.7 else ())):
            cx, cy = p(x + dx, y + dy)
            r = 0.95 * k
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(104, 112, 92))
            d.ellipse((cx - r * 0.7, cy - r * 0.8, cx + r * 0.5, cy + r * 0.4), fill=(214, 214, 206))
        if name in "13579QTUAGLZB":
            d.text(p(x + 8, y - 2), str(i + 1), font=face(FONT, 1.5 * k * 1.35), fill=copper, anchor="mm")
    for x in pin:
        a, b = p(x, 124.0)
        d.rectangle((a - 0.75 * k, b - 1.0 * k, a + 0.75 * k, b + 1.0 * k), fill=(206, 206, 200))
    for s, x, y, mm in (("A/W", 146, 123.4, 1.8), ("107044 - 1F", 138, 120.4, 1.8), ("P1-16", -47, 122.8, 1.4)):
        d.text(p(x, y), s, font=face(FONT, mm * k * 1.35), fill=(58, 104, 40), anchor="mm")
    return im


def keyboard_front():
    """Tan side of the board, seen from above: bare, and dark under the rim of the lid's opening, where no light comes in."""
    from PIL import ImageFilter

    from machines.dragon32_case import WELL, C

    x0, x1, y0, y1 = KB
    k = 4.0
    size = round((x1 - x0) * k), round((y1 - y0) * k)
    im, mask = art.Image.new("RGB", size, TAN), art.Image.new("L", size, 0)
    pts = [((x - x0) * k, (y1 - y / C) * k) for x, y in WELL]
    d = art.ImageDraw.Draw(mask)
    d.polygon(pts, fill=255)
    d.line([*pts, pts[0]], fill=255, width=round(12 * k), joint="curve")
    im.paste(SHADE, (0, 0), mask.filter(ImageFilter.GaussianBlur(0.8 * k)))
    return im
