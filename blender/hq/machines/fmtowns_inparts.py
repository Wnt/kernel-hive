"""Printed matter for the inside of the FM TOWNS, small things: colours, chip tops, sockets, flat cables and labels.
The boards themselves are drawn in fmtowns_inart.py."""

import random

import art
from bits import PATCHES

from machines.ibm5160_open_art import mix

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
MASK, COPPER, SILK, TIN = (34, 72, 56), (66, 110, 88), (204, 212, 200), (178, 182, 174)
MASK2, PAPER = (26, 122, 78), (222, 208, 160)
COLOURS = {
    **PATCHES, "body": (45, 42, 44), "bodygrey": (60, 57, 56), "edge": (112, 128, 88), "edge2": (52, 150, 96), "paper": PAPER, "solderedge": (60, 120, 70), "resistor_pack": (76, 138, 196), "resistor_dark": (46, 96, 152),
    "simm": (226, 212, 186), "simmdark": (190, 172, 142), "ceramic": (110, 92, 104), "osc": (196, 184, 164), "crystal2": (206, 184, 150), "coral": (214, 124, 116), "tag": (112, 160, 206), "sock": (26, 25, 27), "sock2": (44, 43, 46),
    "din": (222, 218, 204), "dinbeige": (206, 200, 180), "brown": (62, 40, 38), "can": (44, 46, 56), "cantop": (204, 204, 200), "maroon": (118, 28, 28), "redfilm": (176, 44, 34), "yellow": (190, 158, 50), "orangedisc": (214, 86, 34),
    "blueres": (130, 146, 178), "tealres": (84, 148, 140), "link": (176, 176, 164), "coreblack": (30, 29, 31), "tape": (222, 214, 186), "copper": (170, 92, 50), "alu": (170, 174, 180), "aludark": (130, 134, 142), "bobbin": (208, 204, 188),
    "relay": (28, 28, 32), "trimmer": (44, 76, 160), "wred": (186, 38, 34), "wblack": (28, 28, 30), "wwhite": (218, 216, 206), "worange": (222, 98, 34), "wyellow": (222, 184, 46), "wblue": (52, 92, 176), "wgrey": (150, 150, 152),
    "ribbon1": (176, 178, 180), "amber": (204, 130, 52), "ledgreen": (120, 208, 84), "ledred": (214, 60, 48), "backlight": (128, 200, 120), "cone": (84, 95, 90), "conecap": (120, 116, 106), "rim": (66, 62, 57), "gold2": (196, 160, 62), "fan": (30, 31, 33), "ivory": (226, 206, 142), "cage": (76, 79, 86), "fluid": (150, 152, 156),
    "battery": (34, 34, 38), "gilt": (190, 164, 100), "brasspost": (170, 160, 138), "wbrown": (112, 74, 50), "wgreen": (56, 130, 72), "flex": (196, 112, 40), "blackpl": (30, 30, 33), "fuse": (190, 200, 196),
}  # fmt: skip


def put(im, k, x, y, s, mm, ink=SILK, turn=0, spec=FONT, squeeze=1.0):
    """Text with its middle at x, y mm (y down)."""
    t = art.text(s, spec, mm * k * 1.38, ink, 1, squeeze)
    t = t.rotate(turn, expand=True, resample=Image.BICUBIC) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)


def rect(d, k, x, y, w, h, fill=None, outline=None, width=1):
    d.rectangle(
        ((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k), fill=fill, outline=outline, width=width
    )


def dot(d, k, x, y, r, fill):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=fill)


# --- chips and connectors --------------------------------------------------------------------------------------


def small_parts(d, k, rng, groups):
    """Small parts soldered flat beside each other, brown with bright ends: x, y and number of each group."""
    for x, y, n in groups:
        for i in range(n):
            a, b = x + rng.choice((0, 2.6)), y + i * 1.7
            rect(d, k, a, b, 2.0, 1.0, (188, 190, 182))
            rect(d, k, a + 0.5, b, 1.0, 1.0, rng.choice(((112, 74, 62), (84, 60, 54), (40, 40, 42))))


def solder(d, k, holes, w, seed, flip=True, r=0.95):
    rng = random.Random(seed)
    for x, y in holes:
        x = w - x if flip else x
        dot(d, k, x, y, r, rng.choice(((198, 202, 196), (172, 178, 172), (210, 212, 204))))
        dot(d, k, x - 0.2, y - 0.2, r * 0.35, (236, 238, 232))


def fujitsu_mark(q, x, y, r, ink):
    """The old maker's mark as it is printed on chips: two crossing strokes between two bars."""
    w = max(1, round(r * 0.26))
    q.line((x - r * 0.8, y - r, x + r * 0.8, y - r), fill=ink, width=w)
    q.line((x - r * 0.8, y + r, x + r * 0.8, y + r), fill=ink, width=w)
    q.line((x - r * 0.6, y - r, x + r * 0.6, y + r), fill=ink, width=w)
    q.line((x + r * 0.6, y - r, x - r * 0.6, y + r), fill=ink, width=w)


def top(w, h, words, turn=0, k=13, body="body", big=False, ink=(172, 170, 168), size=None):
    """Upper face of a chip, w x h mm, print from the left; turned prints are set in the turned field."""
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS[body])
    d = ImageDraw.Draw(im)
    if big:
        for x, y in ((0.1, 0.1), (0.9, 0.9), (0.9, 0.1)):
            r = 0.035 * min(im.size)
            d.ellipse(
                (im.width * x - r, im.height * y - r, im.width * x + r, im.height * y + r),
                fill=mix(COLOURS[body], (0, 0, 0), 0.25),
            )
    else:
        r = 0.09 * min(im.size)
        d.ellipse((r, im.height - 3.4 * r, 2.8 * r, im.height - 1.6 * r), fill=mix(COLOURS[body], (0, 0, 0), 0.35))
    if not words:
        return im
    rows = words.split("|")
    a, b = (im.height, im.width) if turn in (90, -90) else im.size
    t = Image.new("RGBA", (a, b), (*COLOURS[body], 0))
    q = ImageDraw.Draw(t)
    if rows[0] == "@ti":
        rows, left = rows[1:], 0.3
        q.polygon(
            [
                (a * 0.1, b * 0.42),
                (a * 0.2, b * 0.42),
                (a * 0.2, b * 0.5),
                (a * 0.25, b * 0.5),
                (a * 0.18, b * 0.62),
                (a * 0.13, b * 0.56),
            ],
            fill=ink,
        )
    else:
        left = 0.16 if big else 0.14
    n = len(rows)
    longest = max(art.font(FONT, 100).getlength(s) for s in rows) / 100
    s = min(b * 0.66 / n, a * (0.92 - left) / longest, (size or (1.9 if big else 1.6)) * k * 1.38)
    y0 = b * 0.5 - (n - 1) * s * 0.58
    for i, word in enumerate(rows):
        y, x = y0 + i * s * 1.16, a * left
        if word.startswith("JAPAN") and i == 0:
            fujitsu_mark(q, x + s * 0.4, y, s * 0.42, ink)
            x += s * 1.3
        q.text((x, y), word, font=art.font(FONT, s), fill=ink, anchor="lm")
    if turn:
        t = t.rotate(turn, expand=True)
    im.paste(t, (0, 0), t)
    return im


def pinrow(n, k=12):
    """Row of flat pins from above, board green between them."""
    im = Image.new("RGB", (max(24, round(n * 0.8 * k)), 14), mix(MASK, (0, 0, 0), 0.4))
    d = ImageDraw.Draw(im)
    p = im.width / n
    for i in range(n):
        d.rectangle(((i + 0.24) * p, 0, (i + 0.72) * p, 14), fill=(176, 178, 172))
    return im


def cpu(k=12, w=37):
    im = top(w, w, "", 0, k, "ceramic", True)
    ink = (62, 52, 58)
    for s, x, y, mm in (("A80386DX-16", 19, 15.4, 2.0), ("INTEL (C) (M) 1985", 19, 19.4, 1.7)):
        put(im, k, x, y, s, mm, ink)
    put(im, k, 9.6, 16.6, "i", 4.2, ink, 0, BOLD)
    return im


def pga(k=10, w=39, under=False):
    im = Image.new("RGB", (w * k, w * k), COLOURS["ceramic"] if under else (30, 29, 31))
    d = ImageDraw.Draw(im)
    if under:
        rect(d, k, w / 2, w / 2, 17, 17, (178, 160, 110))
    for i in range(14):
        for j in range(14):
            if min(i, j, 13 - i, 13 - j) < 3:
                dot(
                    d,
                    k,
                    w / 2 + (i - 6.5) * 2.54,
                    w / 2 + (j - 6.5) * 2.54,
                    0.72,
                    (196, 174, 112) if under else (92, 80, 52),
                )
    return im


def simm(k=9, ln=108, w=8.4):
    """Upper face of a cream module socket: gilt contacts in a slit, holes along one side, a gap in the middle."""
    im = Image.new("RGB", (round(ln * k), round(w * k)), COLOURS["simm"])
    d = ImageDraw.Draw(im)
    for x0, x1 in ((6, 52.4), (55.6, 102)):
        d.rectangle((x0 * k, 2.3 * k, x1 * k, 5.4 * k), fill=(112, 84, 52))
        for i in range(36):
            x = x0 + 0.8 + i * 1.27
            d.rectangle((x * k, 2.0 * k, (x + 0.62) * k, 4.8 * k), fill=(206, 160, 84))
            d.rectangle((x * k, 6.5 * k, (x + 0.6) * k, 7.3 * k), fill=(74, 60, 44))
    return im


def din96(k=9, w=94, h=8.8, rows=3):
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["din"])
    d = ImageDraw.Draw(im)
    rect(d, k, w / 2, h / 2, 84, h - 1.4, None, (150, 146, 134), 3)
    for i in range(32):
        for j in range(rows):
            rect(d, k, w / 2 + (i - 15.5) * 2.54, h / 2 + (j - (rows - 1) / 2) * 2.3, 1.3, 1.1, (52, 48, 42))
    for x in (2.4, w - 2.4):
        dot(d, k, x, h / 2, 1.4, (150, 146, 140))
    return im


def pinfield(n, rows, k=10, pitch=2.54, wide=8.4, bg=(24, 23, 25), pin=(178, 146, 78), size=0.34):
    im = Image.new("RGB", (round((n * pitch + 2) * k), round(wide * k)), bg)
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(rows):
            rect(
                d,
                k,
                1 + (i + 0.5) * pitch,
                wide / 2 + (j - (rows - 1) / 2) * min(pitch, (wide - 1.6) / rows),
                2 * size,
                2 * size,
                pin,
            )
    return im


def combs(n=48, k=6, ln=94, w=14.0):
    """Right-angle socket at the edge of the board: housing with its row of bright bent pins."""
    im = Image.new("RGB", (round(ln * k), round(w * k)), (30, 29, 31))
    d = ImageDraw.Draw(im)
    d.rectangle((3 * k, 0.5 * k, (ln - 3) * k, 5.0 * k), fill=(12, 12, 13))
    for i in range(n):
        x = 4 + (ln - 8) * (i + 0.5) / n
        rect(d, k, x, 2.8, 0.42 * (ln - 8) / n, 4.0, (166, 164, 152))
    d.line((2 * k, 6.4 * k, (ln - 2) * k, 6.4 * k), fill=(58, 57, 60), width=3)
    return im


def ribbon(n=34):
    im = Image.new("RGB", (16, n * 6), (206, 199, 184))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((0, i * 6, 16, i * 6 + 1), fill=(182, 175, 161))
    return im


def winding(k=10):
    im = Image.new("RGB", (14 * k, 18 * k), COLOURS["copper"])
    d = ImageDraw.Draw(im)
    for i in range(30):
        d.line((0, i * 6, 14 * k, i * 6 + 2), fill=(112, 54, 26), width=2)
        d.line((0, i * 6 + 3, 14 * k, i * 6 + 5), fill=(218, 140, 92), width=1)
    return im


def tape(name, w, h, k=9):
    """Paper label round a transformer, its words along the longer side."""
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["tape"])
    rows = name.split("|")
    tall = h > w
    for i, s in enumerate(rows):
        ln = max(w, h)
        mm = min(2.6, 0.8 * ln / max(len(name), 1) * 1.5)
        x, y = w / 2, h / 2
        if len(rows) > 1:
            y = h * 0.13 if i == 0 else h * 0.62
        put(im, k, x, y, s, mm, (40, 38, 34), -90 if tall else 0, BOLD)
    return im


def plaque(w, h, rows, k=8, bg=(226, 226, 220), ink=(40, 42, 46), frame=True):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    if frame:
        rect(d, k, w / 2, h / 2, w - 1.4, h - 1.4, None, ink, 2)
    for x, y, s, mm in rows:
        put(im, k, x, y, s, mm, ink)
    return im


def grid_label(k=8):
    """Label of the supply: heading and a table of outputs."""
    im = plaque(
        66,
        24,
        [
            (18, 4, "POWER SUPPLY UNIT", 2.2),
            (46, 4, "FUJITSU LIMITED", 2.0),
            (12, 9.6, "INPUT", 1.6),
            (12, 14, "AC100V 50/60Hz", 1.4),
            (38, 9.6, "OUTPUT", 1.6),
        ],
        k,
    )
    d = ImageDraw.Draw(im)
    for y in (7, 12, 17):
        d.line((1 * k, y * k, 65 * k, y * k), fill=(90, 92, 96), width=1)
    for i, s in enumerate(("+5V", "+12V", "-12V")):
        put(im, k, 30 + 13 * i, 14, s, 1.6, (40, 42, 46))
        d.line(((24 + 13 * i) * k, 7 * k, (24 + 13 * i) * k, 23 * k), fill=(90, 92, 96), width=1)
    return im
