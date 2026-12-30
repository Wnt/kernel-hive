"""Printed matter of the Consul 254: key legends, scales, the red marks of the card holders, the label at the rear, colours of the small parts."""

import art
import bits
from machines.consul254 import layout as lay

KEY = (114, 112, 108)
INK = (242, 240, 230)
SANS, SIGNS = "Helvetica Neue:medium", "Arial Unicode MS"
RED = (176, 44, 34)

FLAT = {"steel": (176, 177, 174), "bright": (206, 207, 204), "dull": (118, 118, 114), "iron": (62, 62, 62), "black": (22, 22, 23), "deep": (12, 12, 13), "ribbon": (17, 17, 18),
        "brass": (176, 148, 82), "gold": (190, 160, 88), "cream": (222, 214, 186), "grey": (116, 115, 110), "pale": (178, 176, 168), "red": (168, 42, 34), "blue": (44, 74, 150),
        "wire": (190, 160, 40), "green": (52, 104, 60), "copper": (150, 82, 44), "board": (112, 74, 40), "white": (226, 224, 216), "paint": (63, 107, 133), "tan": (150, 118, 84),
        "slot": (30, 28, 26), "bar": (150, 146, 134), "relay": (206, 200, 178)}  # fmt: skip


def line(d, k, x0, y0, x1, y1, w, ink=INK):
    d.line((x0 * k, y0 * k, x1 * k, y1 * k), fill=ink, width=max(1, round(w * k)))


def cap(w, h, up, low, ppm=11):
    """One key top: the upper sign over the lower one, or a drawn sign for the keys that carry no letter."""
    ss = 3
    k = ppm * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), KEY)
    d = art.ImageDraw.Draw(im)
    cx = w / 2
    if up == "@ret":
        d.arc(((cx - 3.4) * k, 4.6 * k, (cx - 0.4) * k, 7.6 * k), 90, 270, fill=INK, width=round(0.5 * k))
        line(d, k, cx - 2, 7.4, cx + 3.2, 7.4, 0.5)
        line(d, k, cx + 3.2, 7.6, cx + 3.2, 5.4, 0.5)
        line(d, k, cx - 2, 4.8, cx - 1, 4.8, 0.5)
    elif up in ("@ring", "@dot"):
        c = (184, 40, 32) if up == "@ring" else (40, 78, 176)
        d.ellipse(((cx - 1.6) * k, (h / 2 - 1.6) * k, (cx + 1.6) * k, (h / 2 + 1.6) * k), fill=c)
    elif not low:
        d.text((cx * k, h / 2 * k), up, font=art.font(SANS, 4.6 * k if len(up) == 1 else 4.0 * k), fill=INK, anchor="mm")
    else:
        for s, y in ((up, h * 0.29), (low, h * 0.71)):
            if s == "¯":
                line(d, k, cx - 1.3, y - 1.3, cx + 1.3, y - 1.3, 0.45)
            elif s == "␣":
                for a in ((-1.6, 0, -1.6, 1.2), (-1.6, 1.2, 1.6, 1.2), (1.6, 1.2, 1.6, 0)):
                    line(d, k, cx + a[0], y + a[1], cx + a[2], y + a[3], 0.4)
            elif s == "⏨":
                d.text((cx * k, (y + 0.4) * k), "10", font=art.font(SANS, 3.2 * k), fill=INK, anchor="mm")
            elif s == "⊃":
                d.arc(((cx - 1.4) * k, (y - 1.3) * k, (cx + 1.4) * k, (y + 1.3) * k), 270, 90, fill=INK, width=round(0.45 * k))
                line(d, k, cx - 1.5, y - 1.1, cx + 0.1, y - 1.1, 0.45)
                line(d, k, cx - 1.5, y + 1.1, cx + 0.1, y + 1.1, 0.45)
            elif s == "⌉":
                line(d, k, cx - 1.2, y - 1.3, cx + 1.2, y - 1.3, 0.45)
                line(d, k, cx + 1.2, y - 1.5, cx + 1.2, y + 1.5, 0.45)
            elif s == "◇":
                p = [(cx, y - 1.6), (cx + 1.4, y), (cx, y + 1.6), (cx - 1.4, y), (cx, y - 1.6), (cx + 1.4, y)]
                d.line([(a * k, b * k) for a, b in p], fill=INK, width=round(0.4 * k))
            elif s == "■":
                d.rectangle(((cx - 1.1) * k, (y - 1.1) * k, (cx + 1.1) * k, (y + 1.1) * k), fill=INK)
            else:
                f = SIGNS if s in "≠≤≥∨∧÷×‘’↑" else SANS
                d.text((cx * k, y * k), s, font=art.font(f, 4.3 * k), fill=INK, anchor="mm")
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def scale(w, h, ink, first, last, step=1, k=14, up=True, bg=None):
    """A ruled scale of one mark a character, numbered at the tens; `first` may be larger than `last`."""
    n = abs(last - first)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*(bg or ink), 255 if bg else 0))
    d = art.ImageDraw.Draw(im)
    for i in range(0, n + 1, step):
        v = first + (i if last > first else -i)
        x = (3 + (w - 6) * i / n) * k
        if v % 10 == 0 and v:
            d.text((x, h * k / 2), str(v), font=art.font(SANS, h * 0.72 * k), fill=(*ink, 255), anchor="mm")
        elif not any((v + s) % 10 == 0 and v + s for s in ((-1, 1) if n < 60 else (0,))):
            t = 0.5 if v % 5 == 0 else 0.34
            d.line((x, h * k * (0.5 - t / 2), x, h * k * (0.5 + t / 2)), fill=(*ink, 255), width=round(0.3 * k))
    return im


def holder(w=62, h=24, k=12):
    """Red line with cross marks on the clear card holder."""
    im = art.Image.new("RGBA", (w * k, h * k), (*RED, 0))
    d = art.ImageDraw.Draw(im)
    y = (h - 6) * k
    for i in range(12):
        d.line(((2 + i * 5) * k, y, (5 + i * 5) * k, y), fill=(*RED, 255), width=round(0.5 * k))
    for x in (12, 44):
        d.line((x * k, y - 2.6 * k, x * k, y + 2.6 * k), fill=(*RED, 255), width=round(0.6 * k))
    d.rounded_rectangle((3, 3, w * k - 4, h * k - 4), radius=4 * k, outline=(236, 238, 236, 150), width=6)
    return im


def steps(k=16):
    """Plate of the line spacing lever: 0 to 3 with half steps."""
    im = art.Image.new("RGBA", (13 * k, 27 * k), (*FLAT["pale"], 255))
    d = art.ImageDraw.Draw(im)
    for y, s in ((4, "0"), (11, "1"), (14.5, ""), (18, "2"), (20.7, ""), (23.5, "3")):
        d.line((5.5 * k, y * k, 11.5 * k, y * k), fill=INK, width=round(0.6 * k))
        d.text((2.8 * k, y * k), s, font=art.font(SANS, 4 * k), fill=INK, anchor="mm")
    return im


def tag(k=14):
    im = art.Image.new("RGBA", (40 * k, 9 * k), (232, 230, 222, 255))
    d = art.ImageDraw.Draw(im)
    d.text((20 * k, 4.5 * k), "MADE IN CZECHOSLOVAKIA", font=art.font("Helvetica Neue:bold", 2.5 * k), fill=(30, 30, 30), anchor="mm")
    return im


def lever_scale(k=14):
    """Card behind each of the two levers in the front."""
    im = art.Image.new("RGBA", (18 * k, 22 * k), (*FLAT["white"], 255))
    d = art.ImageDraw.Draw(im)
    d.line((9 * k, 1 * k, 9 * k, 21 * k), fill=(20, 20, 20), width=round(1.4 * k))
    for y in (4, 8, 12, 16):
        d.line((11 * k, y * k, 15 * k, y * k), fill=(40, 40, 40), width=round(0.5 * k))
    return im


def pins(k=10):
    """Mating face of a cable plug: 26 contacts in three rows, a screw in the middle."""
    im = art.Image.new("RGB", (76 * k, 20 * k), (16, 16, 17))
    d = art.ImageDraw.Draw(im)
    for r, n in enumerate((9, 8, 9)):
        for i in range(n):
            x, y = (38 + (i - (n - 1) / 2) * 6.2) * k, (4.5 + 5.5 * r) * k
            if r == 1 and abs(x / k - 38) < 4:
                continue
            d.ellipse((x - 1.7 * k, y - 1.7 * k, x + 1.7 * k, y + 1.7 * k), fill=(8, 8, 8), outline=(170, 136, 60), width=round(0.6 * k))
    d.ellipse((36 * k, 8 * k, 40 * k, 12 * k), fill=(170, 168, 160))
    return im


def artwork(a):
    from machines.consul254.keys import keys

    out = {}
    sheet = art.Atlas(2048, 1024, bg=(*KEY, 255), pad=4)
    plain = sheet.add(art.Image.new("RGB", (16, 16), KEY))
    mid = [(plain[0] + plain[2]) / 2, (plain[1] + plain[3]) / 2] * 2
    out["keys"] = {"white": mid, "rects": [sheet.add(cap(k.w - 3.2, k.h - 3, *k.items)) if k.items else mid for k in keys()]}
    sheet.im.convert("RGB").save(f"{a}/c254_keys.png")

    dec = art.Atlas(4096, 1024)
    named = {"bail": scale(300, 6.5, RED, 60, -60, bg=(186, 186, 182), k=13), "ruler": scale(300, 5, (24, 24, 24), 0, 120, k=13, bg=(232, 230, 222)), "holder": holder(),
             "steps": steps(), "tag": tag(), "lever": lever_scale(), "pins": pins()}  # fmt: skip
    for n, im in named.items():
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/c254_decals.png")

    out["flat"] = patch = {}
    at = art.Atlas(256, 128, bg=(40, 40, 40, 255))
    for n, c in (bits.PATCHES | FLAT).items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    at.im.convert("RGB").save(f"{a}/c254_flat.png")
    return out


__all__ = ["artwork", "lay"]
