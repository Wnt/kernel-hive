"""Printed matter of the Xerox 8044 printer: name strip, key legends, cassette labels, colours of all small parts, plain boards.

One opaque sheet, x44_sheet.png. XEROX is drawn by star8010_art.xerox with the stroke widths of the brochure's masthead. The key legends follow
the sister panel of the DEC LN01 (same maker and layout). The key at the right end is Test by the operator's text, but its print is not known.
"""

import math
import random

import art
from machines.dialogue80.inart import dip_top, fins, winding
from machines.ibm5160.open_art import COLOURS, mix, pack, tracks
from machines.star8010.art import xerox

FACE = "Nimbus Sans"
MORE = {
    "red": (143, 60, 37), "redlow": (163, 72, 43), "lever": (128, 103, 74), "strip": (112, 94, 67), "console": (190, 173, 140), "consolelow": (150, 135, 106),
    "window": (30, 19, 17), "keyface": (44, 43, 41), "keyside": (62, 60, 56), "lampoff": (92, 28, 22), "segoff": (35, 22, 20), "flip": (217, 206, 186), "fliplow": (184, 172, 150),
    "binbrown": (47, 34, 27), "bindark": (28, 20, 16), "inner": (150, 147, 138), "innerlight": (186, 181, 166), "tyre": (30, 30, 31), "alu": (172, 174, 174),
    "cast2": (128, 132, 134), "rubber": (38, 38, 40), "motor": (60, 64, 68), "belt": (26, 26, 27), "drum": (72, 92, 86), "toner": (24, 24, 26), "fusergrey": (94, 96, 96),
    "teflon": (112, 78, 52), "steelgrey": (120, 122, 122), "lam": (74, 76, 80), "capblue": (52, 84, 136), "phenolic": (118, 74, 46), "stackpaper": (240, 238, 228), "green": (74, 120, 84),
    "warn": (200, 160, 50), "seam": (14, 12, 11), "fastener": (66, 62, 56),
}  # fmt: skip
LIGHT = (226, 218, 200)


def key(name, k=15, mm=15.6):
    n = round(mm * k)
    im = art.Image.new("RGB", (n, n), MORE["keyface"])
    d = art.ImageDraw.Draw(im)
    c, w = n / 2, round(0.75 * k)
    if len(name) == 1:
        d.text((c, c), name, font=art.font(FACE, 9.6 * k), fill=LIGHT, anchor="mm")
    elif name in ("on", "off"):
        # On Line: a line runs from the bar to the arrow. Off Line: the line is broken.
        x0, x1 = 0.27 * n, 0.75 * n
        d.line((x0, 0.3 * n, x0, 0.7 * n), fill=LIGHT, width=w)
        for a, b in ((x0, x1),) if name == "on" else ((x0, 0.40 * n), (0.55 * n, x1)):
            d.line((a, c, b, c), fill=LIGHT, width=w)
        q = 0.13 * n
        d.line([(x1 - q, c - q), (x1, c), (x1 - q, c + q)], fill=LIGHT, width=w, joint="curve")
    return im


def size(a, b, w, h, x, z, k=12):
    """Paler field of a cassette front, w x h mm, with 8 1/2 x 11 at x from the left and its line at z; a small raised fraction."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["redlow"])
    d = art.ImageDraw.Draw(im)
    big, small = art.font(FACE + ":bold", 9.6 * k), art.font(FACE + ":bold", 5.2 * k)
    x, base = x * k, (h - z) * k

    def put(s, f, y, gap):
        nonlocal x
        d.text((x, y), s, font=f, fill=LIGHT, anchor="ls")
        x += d.textlength(s, font=f) + gap * k

    put(a, big, base, 0.3)
    d.text((x, base - 3.4 * k), "1", font=small, fill=LIGHT, anchor="ls")
    d.line((x + 1.4 * k, base, x + 4.7 * k, base - 6.9 * k), fill=LIGHT, width=round(0.45 * k))
    x += 3.2 * k
    put("2", small, base, 2.2)
    put("x", big, base, 2.0)
    put(b, big, base, 0)
    return im


def console(lay, w, h, k=6.1):
    """The panel of the console with its two words, w x h mm on the slope."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["console"])
    x0, x1, y0, y1 = lay.CONSOLE
    for (x, y), s in zip(lay.LAMPS.values(), ("On Line", "Off Line"), strict=True):
        t = art.text(s, FACE, 3.0 * k * 1.39, (44, 37, 28), 2)
        im.paste(t, (round((x - x0 - 6.5) * k - t.width), round((y1 - y) / (y1 - y0) * h * k - t.height / 2)), t)
    return im


def strip(w, h, k=20):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["strip"])
    t = xerox(round(7.9 * k), (232, 222, 202), 60, 30, 0.845)
    im.paste(t, (round(9.5 * k), round((h * k - t.height) / 2)), t)
    return im


def card(k=5):
    """Uppermost flip card: holes along its rear edge, no words, as none can be read."""
    im = art.Image.new("RGB", (127 * k, 72 * k), MORE["flip"])
    d = art.ImageDraw.Draw(im)
    for i in range(24):
        x = (4.6 + 5.12 * i) * k
        d.rectangle((x - 0.9 * k, 2.2 * k, x + 0.9 * k, 4.2 * k), fill=(120, 110, 94))
    for y in (13, 20):
        d.line((8 * k, y * k, 119 * k, y * k), fill=(188, 178, 160), width=2)
    return im


def pile(w, h, k=4, seed=5):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["stackpaper"])
    d, rng = art.ImageDraw.Draw(im), random.Random(seed)
    for y in range(0, im.height, 2):
        d.line((0, y, im.width, y), fill=mix(MORE["stackpaper"], (160, 154, 140), rng.uniform(0.05, 0.6)), width=1)
    return im


def board(b, back, k=3.4):
    green, copper = (36, 92, 60), (92, 148, 100)
    base = mix(green, (0, 0, 0), 0.15) if back else green
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random("x44" + str(back)), list(b.pins())
    tracks(d, rng, pins, b.w, b.h, k, base, copper, 260)
    for x, y in pins:
        r = 0.8 * k
        d.ellipse((x * k - r, (b.h - y) * k - r, x * k + r, (b.h - y) * k + r), fill=(196, 198, 190))
    return im.transpose(art.Image.FLIP_LEFT_RIGHT) if back else im


def mesh(k=5):
    """Fine wire mesh of the lower front panel, 100 x 60 mm."""
    im = art.Image.new("RGB", (100 * k, 60 * k), (22, 22, 22))
    d = art.ImageDraw.Draw(im)
    for i in range(0, im.width, 2 * k):
        d.line((i, 0, i, im.height), fill=(128, 126, 118), width=2)
    for i in range(0, im.height, 2 * k):
        d.line((0, i, im.width, i), fill=(128, 126, 118), width=2)
    return im


def artwork(a, lay):
    x0, x1, z0, z1 = lay.STRIP
    b = lay.board()
    pics = {"strip": strip(x1 - x0, z1 - z0), "card": card(), "pile": pile(120, 26), "mesh": mesh(), "x44": board(b, False), "x44_b": board(b, True, 2.0),
            "copper": winding((176, 96, 50), 5), "fins": fins(5)}  # fmt: skip
    pics |= {"key_" + n: key(n) for n in lay.KEYS}
    pics |= {
        f"size{i}": size(p, q, lay.TAB[1] - lay.TAB[0], lay.TAB[3] - lay.TAB[2], 50, 6.4)
        for i, (_, p, q) in enumerate(lay.TRAYS)
    }
    long = (lay.CONSOLE[3] - lay.CONSOLE[2]) / math.cos(math.radians(lay.TILT))
    pics["console"] = console(lay, lay.CONSOLE[1] - lay.CONSOLE[0] - 1, long - 1)
    pics |= {f"ic::{n}:chip": dip_top("", n, 7.62, "chip") for n in (14, 16)}
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    w = 2304
    at, used = pack(pics, w, 4000)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (60, 56, 50))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(
            p.getpixel((0, 0)), (x - 3, y - 3, x + p.width + 3, y + p.height + 3)
        )  # no dark rim when seen from afar
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/x44_sheet.png")
    art.Image.new("RGB", (16, 16), (255, 255, 255)).save(f"{a}/x44_paper.png")
    print("[hq] x44_sheet", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
