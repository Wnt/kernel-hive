"""Printed matter of the IBM 3211: names, the operator's panel of figure 12, the rear panel of figure 13, forms, colours of small parts."""

import math

import art
from machines.gould5000_inart import stack
from machines.ibm5160_open_art import COLOURS, mix, pack

LIGHT, DARK = (226, 227, 222), (24, 24, 26)
FACE = "Nimbus Sans:bold"
MORE = {
    "trim": (196, 196, 190), "panel": (17, 17, 19), "key": (82, 83, 82), "keydark": (46, 47, 48), "lamp": (106, 106, 101), "form": (248, 248, 243), "alu": (172, 174, 174),
    "cast2": (128, 132, 134), "shaft": (150, 152, 152), "rubber": (40, 40, 42), "inkribbon": (22, 21, 27), "motor": (58, 62, 66), "belt2": (30, 30, 31),
    "zincdark": (118, 120, 118), "bag": (188, 172, 138), "hose": (92, 94, 96), "coil": (150, 78, 44), "lam": (74, 76, 80), "capblue": (52, 84, 136), "phenolic": (118, 74, 46),
    "yellowwire": (206, 176, 64), "slate": (70, 74, 80), "typesteel": (134, 136, 138), "bay": (20, 20, 22), "seam": (10, 10, 11), "orange": (196, 92, 42),
}  # fmt: skip


def poly(shapes, w, h, k, colour=LIGHT, ss=4):
    """Outlines (positive) and holes (negative) in units of the letter height, as see-through ink."""
    mask = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(mask)
    for kind, pts in shapes:
        d.polygon([(x * k * ss, y * k * ss) for x, y in pts], fill=255 if kind else 0)
    mask = mask.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    im = art.Image.new("RGBA", mask.size, (*colour, 0))
    im.putalpha(mask)
    return im


def bar(x0, y0, x1, y1):
    return (1, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def lobe(x0, x1, y0, y1, r, n=8):
    """Right half of a B: straight at the left, round at the right."""
    out = [(x0, y0)]
    for cy, a0 in ((y0 + r, -90), (y1 - r, 0)):
        out += [
            (x1 - r + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n)))
            for i in range(n + 1)
        ]
    return [*out, (x0, y1)]


def ibm(k=3.0):
    """The maker's mark of 1970: solid slab-serif letters, before the stripes. 290 x 100 units."""
    s = [bar(0, 0, 70, 19), bar(0, 81, 70, 100), bar(21, 0, 49, 100)]
    s += [bar(80, 0, 130, 19), bar(80, 81, 130, 100), (1, lobe(94, 166, 0, 53, 22)), (1, lobe(94, 170, 47, 100, 24))]
    s += [(0, [(122, 20), (142, 20), (142, 40), (122, 40)]), (0, [(122, 59), (145, 59), (145, 80), (122, 80)])]
    s += [
        bar(180, 0, 216, 19),
        bar(254, 0, 290, 19),
        bar(180, 81, 219, 100),
        bar(251, 81, 290, 100),
        bar(192, 0, 212, 100),
        bar(258, 0, 278, 100),
    ]
    s += [
        (1, [(192, 0), (218, 0), (235, 46), (252, 0), (278, 0), (244, 94), (226, 94)]),
        (0, [(212, 38), (212, 81), (227, 81)]),
        (0, [(258, 38), (258, 81), (243, 81)]),
    ]
    return poly(s, 290, 100, k)


def stroke(d, pts, t, k):
    for a, b in zip(pts, pts[1:], strict=False):
        d.line([(a[0] * k, a[1] * k), (b[0] * k, b[1] * k)], fill=255, width=round(t * k))
    for x, y in pts[1:-1]:
        d.ellipse(((x - t / 2) * k, (y - t / 2) * k, (x + t / 2) * k, (y + t / 2) * k), fill=255)


DIGIT = {
    "3": [[(6, 9), (58, 9), (30, 42), (46, 44), (58, 56), (58, 76), (46, 90), (22, 91), (5, 84)]],
    "2": [[(6, 18), (20, 9), (44, 9), (57, 20), (57, 38), (8, 82), (8, 91), (61, 91)]],
    "1": [[(4, 20), (22, 9), (24, 9), (24, 100)]],
    "8": [[(20, 9), (44, 9), (55, 19), (55, 34), (44, 45), (20, 45), (9, 34), (9, 19), (20, 9)], [(20, 45), (6, 58), (6, 78), (19, 91), (45, 91), (58, 78), (58, 58), (44, 45)]],
}  # fmt: skip


def number(s, k=3.0, ss=4):
    wide = {"1": 44}
    w = sum(wide.get(c, 76) for c in s)
    mask = art.Image.new("L", (round(w * k * ss), round(104 * k * ss)), 0)
    x = 0
    for c in s:
        one = art.Image.new("L", mask.size, 0)
        for line in DIGIT[c]:
            stroke(art.ImageDraw.Draw(one), [(px + x + 3, py + 2) for px, py in line], 15, k * ss)
        mask.paste(255, (0, 0), one)
        x += wide.get(c, 76)
    mask = mask.resize((round(w * k), round(104 * k)), art.Image.LANCZOS)
    im = art.Image.new("RGBA", mask.size, (*LIGHT, 0))
    im.putalpha(mask)
    return im


def lines(im, words, cx, cy, cap, step, colour):
    """Centred capitals, `cap` pixels high."""
    f = art.font(FACE, cap * 1.39)
    d = art.ImageDraw.Draw(im)
    for i, w in enumerate(words):
        d.text((cx, cy + (i - (len(words) - 1) / 2) * step), w, font=f, fill=colour, anchor="mm")


def legend(text, w, h, k=16):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*DARK, 0))
    lines(im, text.split("|"), im.width / 2, im.height / 2, 2.35 * k, 4.4 * k, (*DARK, 255))
    return im


def counter(k=16):
    """Small black window at the right of the hood with three light figures; which ones cannot be read, so they stay blurred bars."""
    im = art.Image.new("RGB", (44 * k, 16 * k), (18, 18, 20))
    d = art.ImageDraw.Draw(im)
    for x in (10, 22, 34):
        d.rounded_rectangle(((x - 3) * k, 3.5 * k, (x + 3) * k, 12.5 * k), 2 * k, fill=(150, 150, 146))
    return im


def rear_panel(k=8):
    """Figure 13, 535 x 807 in the print, without the knob, which is modelled."""
    w, h = 100, 150
    im = art.Image.new("RGB", (w * k, h * k), (30, 31, 33))
    d, s = art.ImageDraw.Draw(im), w * k / 537
    ink = (222, 223, 218)
    lines(im, ["STACKER RATE"], 270 * s, 48 * s, 15 * s, 0, ink)
    for t, x, y in (
        ("1", 153, 131),
        ("2", 206, 98),
        ("3", 269, 83),
        ("4", 330, 95),
        ("5", 386, 132),
        ("SLOW", 92, 196),
        ("FAST", 445, 195),
    ):
        lines(im, [t], x * s, y * s, 15 * s, 0, ink)
    for x, y in ((169, 152), (216, 122), (269, 111), (324, 121), (369, 153), (140, 200), (395, 198)):
        d.ellipse(((x - 7) * s, (y - 7) * s, (x + 7) * s, (y + 7) * s), outline=ink, width=3)
    for t, x, y in (("", 158, 506), ("CARRIAGE|RESTORE", 379, 506), ("PRINTER|READY", 158, 688), ("STOP", 379, 688)):
        d.rectangle(((x - 85) * s, (y - 62) * s, (x + 85) * s, (y + 62) * s), fill=(14, 14, 15))
        d.rectangle(((x - 75) * s, (y - 52) * s, (x + 75) * s, (y + 52) * s), fill=(150, 151, 146))
        if t:
            lines(im, t.split("|"), x * s, y * s, 14 * s, 26 * s, DARK)
    return im


def forms(width, tall, k=2.2):
    """Unprinted stock forms: pale bars half an inch high, holes every half inch, a fold every 11 inches. Upper end first."""
    im = art.Image.new("RGB", (round(width * k), round(tall * k)), MORE["form"])
    d = art.ImageDraw.Draw(im)
    for i in range(math.ceil(tall / 12.7)):
        if i % 2:
            d.rectangle((14 * k, i * 12.7 * k, im.width - 14 * k, (i + 1) * 12.7 * k), fill=(212, 226, 212))
        for x in (6.35, width - 6.35):
            y = (i + 0.5) * 12.7
            d.ellipse(((x - 2) * k, (y - 2) * k, (x + 2) * k, (y + 2) * k), fill=(38, 38, 40))
    for i in range(1, math.ceil(tall / 279.4)):
        d.line((0, i * 279.4 * k, im.width, i * 279.4 * k), fill=(186, 186, 178), width=1)
    return im


def type_strip(k=6):
    """Type on the train: the 48 characters of arrangement A11, mirrored as on the slugs."""
    row = "1234567890,-PQR$*/STUVWXYZ@#HIJKLMNO.+ABCDEFG&"
    im = art.Image.new("RGB", (240 * k, 10 * k), (112, 114, 116))
    d, f = art.ImageDraw.Draw(im), art.font(FACE, 4.2 * k)
    for i, c in enumerate(row[:48]):
        d.text(((i + 0.5) * 5 * k, 5 * k), c, font=f, fill=(204, 206, 206), anchor="mm")
    return im.transpose(art.Image.FLIP_LEFT_RIGHT)


def artwork(a, lay):
    out = {}
    dec = art.Atlas(2048, 2048)
    pics = {"ibm": ibm(), "n3211": number("3211"), "n3811": number("3811")}
    pics |= {f"key{i}": legend(t, *lay.KEY) for i, (t, _, _) in enumerate(lay.KEYS) if t}
    for n, im in pics.items():
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/i32_decals.png")
    pics = {
        "forms": forms(lay.PX1 - lay.PX0, lay.length(lay.SUPPLY)),
        "rearpanel": rear_panel(),
        "counter": counter(),
        "edge": stack(140, 70),
        "type": type_strip(),
    }
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    w = 2048
    at, used = pack(pics, w, 4000)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), mix((30, 31, 33), (0, 0, 0), 0.0))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/i32_sheet.png")
    art.Image.new("RGB", (16, 16), (255, 255, 255)).save(f"{a}/i32_paper.png")
    out["xt"] = {"rects": rects, "patch": patch}
    return out
