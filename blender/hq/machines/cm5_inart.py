"""Artwork for the inside of the CM-5: the faces of its boards, a backplane from both sides, the strip with the slot names and a blower."""

import os

import art
from art import Image, ImageDraw
from machines import cm5_boards as boards

PATCH = {
    "zinc": (172, 174, 171), "steel": (128, 131, 130), "black": (27, 27, 29), "dark": (40, 41, 43), "edge": (196, 176, 118), "tan": (190, 158, 84),
    "brown": (92, 53, 38), "foam": (74, 68, 60), "copper": (170, 106, 62), "white": (216, 214, 204), "red": (180, 34, 28), "green": (38, 58, 46),
    "strip": (30, 34, 32), "chip": (38, 37, 38), "relay": (96, 102, 110), "gold": (190, 156, 84), "tantal": (214, 168, 62), "grey": (140, 142, 140),
}  # fmt: skip
K = 2.2  # pixels a millimetre


def noise(im, amount, seed):
    import numpy as np

    a = np.asarray(im.convert("RGB")).astype(float)
    a += np.random.default_rng(seed).normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def part(d, q, x, y, w, h, style):
    """One component from above; q is pixels a millimetre."""

    def rect(a, b, c, e, fill):
        d.rectangle((a * q, b * q, c * q, e * q), fill=fill)

    if style in ("so", "qfp", "pack"):
        pin = (150, 152, 148)
        for k in range(int(h / 1.9)):
            t = y + 0.8 + k * 1.9
            rect(x - 1.2, t, x + w + 1.2, t + 0.9, pin)
        if style == "qfp":
            for k in range(int(w / 1.9)):
                t = x + 0.8 + k * 1.9
                rect(t, y - 1.2, t + 0.9, y + h + 1.2, pin)
        rect(x, y, x + w, y + h, (31, 31, 33))
    elif style in ("plcc", "ceramic"):
        rect(x, y, x + w, y + h, (88, 58, 48))
        rect(x + 2, y + 2, x + w - 2, y + h - 2, (58, 40, 36))
        if style == "plcc":
            rect(x + 5, y + 5, x + w - 5, y + h - 5, (206, 200, 184))
        else:
            rect(x + 7, y + 7, x + w - 7, y + h - 7, (72, 50, 44))
    elif style == "pga":
        rect(x, y, x + w, y + h, (60, 58, 60))
        for i in range(int(w / 3)):
            for j in range(int(h / 3)):
                rect(x + 1 + i * 3, y + 1 + j * 3, x + 1.9 + i * 3, y + 1.9 + j * 3, (142, 138, 122))
        m = w * 0.3
        rect(x + m, y + m, x + w - m, y + h - m, (188, 154, 80))
    elif style == "strip":
        for k in range(8):
            rect(x - 2, y + 2 + k * h / 8, x + w + 2, y + (k + 0.8) * h / 8, (120, 122, 118))
        rect(x, y, x + w, y + h, (70, 76, 72))
    else:
        rect(
            x,
            y,
            x + w,
            y + h,
            {"tantal": PATCH["tantal"], "relay": PATCH["relay"], "led": PATCH["red"], "can": (182, 184, 182)}[style],
        )


def board(kind):
    ss, (w, h) = 2, boards.SIZE
    q = K * ss
    im = Image.new("RGB", (round(w * q), round(h * q)), PATCH["tan"])
    d = ImageDraw.Draw(im)
    mask = {"cn": (22, 34, 30), "dr": (35, 39, 38), "pn": (28, 46, 36)}[kind]
    d.polygon(
        [
            (a * q, b * q)
            for a, b in ((10, 26), (60, 26), (60, 12), (270, 12), (270, 488), (60, 488), (60, 474), (10, 474))
        ],
        fill=mask,
    )
    import random

    r = random.Random(3)
    for _ in range(900):  # holes and short tracks
        x, y = 14 + r.random() * 236, 30 + r.random() * 440
        c = tuple(min(255, v + 34) for v in mask)
        if r.random() < 0.55:
            d.ellipse((x * q, y * q, (x + 1) * q, (y + 1) * q), fill=(150, 148, 130))
        else:
            d.line(
                (x * q, y * q, (x + (r.random() * 14 if r.random() < 0.5 else 0)) * q, (y + r.random() * 12) * q),
                fill=c,
                width=round(0.5 * q),
            )
    for it in boards.items(kind):
        x, y, bw, bh, _, style = it
        part(d, q, x, y, bw, bh, style)
        if style in ("so", "plcc", "qfp"):  # white print beside it
            d.rectangle((x * q, (y - 3) * q, (x + 5) * q, (y - 1.8) * q), fill=(176, 178, 170))
    return noise(im.resize((round(w * K), round(h * K)), Image.LANCZOS), 3, 4)


def backplane(back=False):
    """Between the connectors, 200 x 200 mm: dark board full of plated holes; from behind also the pins."""
    k = 2
    im = Image.new("RGB", (200 * k, 200 * k), (44, 58, 48) if back else (52, 62, 54))
    d = ImageDraw.Draw(im)
    for i in range(0, 200, 4):
        for j in range(0, 200, 4):
            if back or (i // 20) % 2:
                d.rectangle((i * k, j * k, i * k + 3, j * k + 3), fill=(176, 160, 104) if back else (112, 118, 104))
    if back:
        for i in range(0, 200, 25):
            d.rectangle((i * k, 0, (i + 4) * k, 200 * k), fill=(34, 40, 36))
    return im


def rail(w=440, h=15, names=()):
    k = 4
    im = Image.new("RGB", (w * k, h * k), (186, 189, 188))
    d = ImageDraw.Draw(im)
    f = art.ImageFont.truetype(f"{os.environ.get('HQ_FONTS', '')}/BarlowSemi-Medium.ttf", 8 * k)
    for x, s in names:
        d.text((x * k, h / 2 * k), s, font=f, fill=(48, 52, 56), anchor="mm")
    return im


def blower():
    s = 440
    im = Image.new("RGB", (s, s), PATCH["steel"])
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((14, 14, s - 14, s - 14), fill=(14, 14, 15), outline=(90, 92, 92), width=6)
    for a in range(0, 360, 20):
        d.pieslice((30, 30, s - 30, s - 30), a, a + 9, fill=(64, 66, 66))
    d.ellipse((c - 92, c - 92, c + 92, c + 92), fill=(20, 20, 21))
    d.ellipse((c - 66, c - 66, c + 66, c + 66), fill=(110, 112, 111))
    return im


def slot_names():
    """DR0 to DR7, BUF, DR8 to DR15 as on the strip under the upper cage, left to right."""
    from machines import cm5_inside as inside

    words = [f"DR{n}" for n in range(8)] + ["BUF"] + [f"DR{n}" for n in range(8, 16)]
    return [(inside.slot(n) - inside.RAIL_X0, s) for n, s in enumerate(words)]


def artwork(a):
    sheet = art.Atlas(2048, 2048, (30, 30, 32, 255))
    shine = art.Atlas(2048, 2048, (30, 30, 32, 255))
    out = {"patch": {}, "xt": {}}
    metal = {"zinc": (100, 160), "steel": (110, 150), "copper": (90, 200), "gold": (90, 180)}
    pics = {k: board(k) for k in boards.KINDS}
    pics |= {"plane": backplane(), "plane_back": backplane(True), "blower": blower(), "rail": rail(names=slot_names())}
    for n, im in pics.items():
        out["xt"][n] = [sheet.add(im.convert("RGBA")), im.width / im.height]
        shine.add(Image.new("RGBA", im.size, (255, 140, 0, 255)))
    for n, c in PATCH.items():
        r = sheet.add(Image.new("RGBA", (18, 18), (*c, 255)))
        rough, me = metal.get(n, (140, 0))
        shine.add(Image.new("RGBA", (18, 18), (255, rough, me, 255)))
        out["patch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    sheet.im.convert("RGB").save(f"{a}/cm5_inside.png")
    shine.im.convert("RGB").resize((512, 512), Image.BOX).save(f"{a}/cm5_inside_shine.png")
    return out
