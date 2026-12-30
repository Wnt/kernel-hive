"""Art of the Intergraph InterView 21 display: the maker's name, traced from the company's own logo picture, the signs under the front and the
connector faces. `intergraph` serves the keyboard of set_tdz2000 as well."""

import math

import art
import ports

GREY = (128, 131, 132)
SIGN = (112, 116, 118)
SWATCH = {
    "dark": "#17181a",
    "slot": "#2a2b2b",
    "black": "#202124",
    "lampoff": "#4d5a50",
    "rubber": "#3b3b3b",
    "cable": "#cfcdc4",
    "pin": "#c9c4b0",
}


def intergraph(width, colour, underline=False):
    """The lettering, `width` pixels wide. In the trace: letters 38 to 252, strokes 23, the line under them 275 to 297."""
    k, x0, y0 = 1.0, 23, 38
    big = art.Image.new("L", (round(1550 * k) + 1, round((259 if underline else 214) * k) + 1), 0)
    d = art.ImageDraw.Draw(big)

    def bar(a, b, c, e):
        d.rectangle((a - x0, b - y0, c - x0, e - y0), fill=255)

    def poly(*p):
        d.polygon([(a - x0, b - y0) for a, b in p], fill=255)

    def bend(cx, cy, r, a0, a1, w=23.5, n=40):
        ring = [
            (
                cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
            )
            for i in range(n + 1)
        ]
        ring += [
            (
                cx + (r - w) * math.cos(math.radians(a1 - (a1 - a0) * i / n)),
                cy + (r - w) * math.sin(math.radians(a1 - (a1 - a0) * i / n)),
            )
            for i in range(n + 1)
        ]
        poly(*ring)

    def bowl(a, c):  # upper half of P and R
        bar(a, 38, c, 62)
        bar(a, 132, c, 156)
        bar(a, 132, a + 23, 252)
        bend(c, 97, 59, -90, 90)

    def leg(a):  # the curved leg of R, from its bar to the foot 125 further on
        up, low = [], []
        for i in range(21):
            t = i / 20
            up.append((a + 30 * t * 2 * (1 - t) * 2 + 148 * t * t, 148 - 4 * 2 * t * (1 - t) + 104 * t * t))
            low.append((a - 18 + 66 * 2 * t * (1 - t) + 142 * t * t, 156 + 14 * 2 * t * (1 - t) + 96 * t * t))
        poly(*up, *low[::-1])

    bar(23, 38, 46, 252)
    poly((81, 38), (224, 186), (224, 38), (247, 38), (247, 252), (103, 102), (103, 252), (81, 252))
    bar(261, 38, 403, 62)
    bar(319, 38, 342, 252)
    bar(419, 38, 443, 252)
    for y in (38, 132, 229):
        bar(419, y, 550, y + 23)
    bowl(564, 655)
    leg(612)
    bend(812, 145, 107, 90, 270)
    bar(812, 38, 895, 62)
    bar(812, 229, 895, 252)
    bar(872, 132, 895, 252)
    bar(806, 132, 895, 156)
    bowl(915, 1000)
    leg(960)
    poly((1138, 38), (1242, 240), (1242, 252), (1219, 252), (1138, 90), (1060, 252), (1035, 252))
    bowl(1241, 1327)
    bar(1401, 38, 1424, 252)
    bar(1549, 38, 1573, 252)
    bar(1401, 132, 1573, 156)
    if underline:
        bar(23, 275, 1573, 297)
    mask = big.resize((width, round(big.height * width / big.width)), art.Image.LANCZOS)
    im = art.Image.new("RGBA", mask.size, (*colour, 0))
    im.putalpha(mask)
    return im


def sign(kind, k=20):
    """Signs over the buttons: the pictures show only that there are some, so these are plain symbols of the day."""
    s = 4 * k
    im = art.Image.new("RGBA", (6 * s, 6 * s), (*SIGN, 0))
    d = art.ImageDraw.Draw(im)
    c, w = 3 * s, round(0.45 * s)
    ink = (*SIGN, 255)
    if kind == "menu":
        for y in (1.5, 3, 4.5):
            d.line([(1 * s, y * s), (5 * s, y * s)], fill=ink, width=w)
    elif kind in ("minus", "plus"):
        d.line([(1 * s, c), (5 * s, c)], fill=ink, width=w)
        if kind == "plus":
            d.line([(c, 1 * s), (c, 5 * s)], fill=ink, width=w)
    elif kind == "sun":
        d.ellipse((2 * s, 2 * s, 4 * s, 4 * s), outline=ink, width=w)
        for i in range(8):
            a = math.pi * i / 4
            d.line(
                [
                    (c + 1.6 * s * math.cos(a), c + 1.6 * s * math.sin(a)),
                    (c + 2.5 * s * math.cos(a), c + 2.5 * s * math.sin(a)),
                ],
                fill=ink,
                width=round(0.35 * s),
            )
    elif kind == "contrast":
        d.ellipse((1 * s, 1 * s, 5 * s, 5 * s), outline=ink, width=round(0.35 * s))
        d.pieslice((1 * s, 1 * s, 5 * s, 5 * s), -90, 90, fill=ink)
    else:  # power
        d.arc((1 * s, 1.2 * s, 5 * s, 5.2 * s), -60, 240, fill=ink, width=w)
        d.line([(c, 0.6 * s), (c, 3 * s)], fill=ink, width=w)
    return im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS)


def artwork(a):
    out = {"swatch": {}}
    pt, dt = art.Atlas(512, 256, (24, 25, 26, 255), 5), art.Atlas(1024, 512, pad=6)
    hd15 = [((i - 2) * 2.29 + s, z, 0.55) for z, s in ((1.98, 0.57), (0, -0.57), (-1.98, 0.57)) for i in range(5)]
    pic = ports.face_art(18.4, 9.2, hd15)
    out["hd15"] = (pt.add(pic), pic.width / pic.height)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/iv21_print.png")
    pics = {"name": intergraph(700, GREY)} | {n: sign(n) for n in ("menu", "minus", "plus", "sun", "contrast", "power")}
    for n, pic in pics.items():
        out[n] = (dt.add(pic), pic.width / pic.height)
    dt.im.save(f"{a}/iv21_decals.png")
    return out
