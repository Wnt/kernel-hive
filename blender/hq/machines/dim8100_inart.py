"""Printed matter for the inside of the Dell Dimension 8100: boards, chip tops, labels and pressed sheets in one opaque
atlas, `dim_inside.png`. Everything is drawn from dim8100_layout.py; serial numbers and dates of single machines are left out."""

import math
import random

import art
from bits import PATCHES

from machines import dim8100_art as outer
from machines import dim8100_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (196, 206, 196)
ZINC = (143, 149, 156)
# fmt: off
LOOK = {"board": ((20, 38, 30), (40, 74, 54), 6.0), "geforce": ((16, 92, 58), (34, 122, 82), 6.6), "sblive": ((26, 18, 24), (62, 44, 46), 6.6), "modem": ((18, 84, 56), (40, 116, 80), 5.0)}
COLOURS = {**PATCHES, "chip": (34, 34, 37), "zinc": ZINC, "zincdark": (96, 101, 106), "cream": (226, 208, 164), "ivory": (226, 220, 196), "steel": (152, 155, 157), "captop": (162, 165, 168), "crystal": (158, 161, 163), "bga": (22, 72, 52),            "tantal": (222, 158, 48), "tan": (172, 134, 98), "res": (24, 24, 26), "pad": (178, 182, 174), "purple": (72, 56, 128), "browncap": (46, 38, 38), "bluecap": (58, 62, 84), "duct": (24, 150, 82), "psu": (206, 209, 202),
           "magenta": (150, 28, 74), "alu": (168, 171, 175), "aludark": (112, 114, 118), "agp": (52, 34, 26), "blue": (32, 62, 168), "bluedark": (22, 42, 118), "pcbg": (18, 78, 56), "pcbd": (22, 40, 32), "pcby": (40, 28, 32),
           "wred": (196, 30, 34), "wgreen": (34, 150, 112), "wyellow": (232, 190, 30), "worange": (214, 116, 34), "wblack": (28, 28, 30), "wgrey": (128, 130, 134), "nylon": (228, 226, 218), "white": (222, 222, 216),
           "orange": (222, 130, 28), "jyellow": (226, 196, 48), "jblue": (72, 130, 214), "jpink": (214, 92, 132), "jgreen": (128, 188, 112), "ribbongrey": (172, 172, 170), "hdblack": (30, 31, 34), "cast": (146, 149, 152),
           "copper": (168, 110, 64), "lid": (186, 190, 193)}
# fmt: on


def sans(px, bold=False):
    return art.font("Helvetica Neue:style=Bold" if bold else "Helvetica Neue", max(5, px))


def solder(d, i, k, h, rng):
    """Pads and the outline round one part."""
    a, y, w, dd = i["a"], h - i["h"], i["w"], i["d"]
    if i.get("turn") in (90, -90):
        w, dd = dd, w
    if i["kind"] == "can":
        r = w / 2 + 0.7
        d.ellipse([(a - r) * k, (y - r) * k, (a + r) * k, (y + r) * k], outline=SILK, width=1)
        return
    if i.get("turn") == 45:
        r = w * 0.76
        d.polygon(
            [(a * k, (y - r) * k), ((a + r) * k, y * k), (a * k, (y + r) * k), ((a - r) * k, y * k)], outline=SILK
        )
        return
    m = 1.3 if i.get("legs") else 0.6
    d.rectangle(
        [(a - w / 2 - m) * k, (y - dd / 2 - m) * k, (a + w / 2 + m) * k, (y + dd / 2 + m) * k],
        outline=mix(SILK, (60, 80, 70), 0.35),
    )
    legs = i.get("legs", "")
    pitch = 0.9
    for side in legs:
        n = int((w if side in "ns" else dd) / pitch) - 1
        for j in range(n):
            t = (j - (n - 1) / 2) * pitch
            for s in {"n": (-1,), "s": (1,), "w": (-1,), "e": (1,)}[side]:
                q = (
                    (a + t, y + s * (dd / 2 + 0.6), 0.25, 0.7)
                    if side in "ns"
                    else (a + s * (w / 2 + 0.6), y + t, 0.7, 0.25)
                )
                d.rectangle(
                    [(q[0] - q[2]) * k, (q[1] - q[3]) * k, (q[0] + q[2]) * k, (q[1] + q[3]) * k], fill=(168, 172, 164)
                )


def marks(im, d, b, k, base):
    """Everything that is only printed on the board."""
    for p in b.prints:
        if p["kind"] == "ground":
            continue
        a, y, w, dd = p["a"] * k, (b.h - p["h"]) * k, p["w"] * k, p["d"] * k
        box = [a - w / 2, y - dd / 2, a + w / 2, y + dd / 2]
        kind = p["kind"]
        if kind == "ring":
            d.ellipse(box, outline=SILK, width=2)
            for s in (-1, 1):
                d.ellipse(
                    [a + s * 1.6 * k - 0.6 * k, y - 0.6 * k, a + s * 1.6 * k + 0.6 * k, y + 0.6 * k],
                    fill=(186, 190, 180),
                )
        elif kind == "pad":
            d.rectangle(box, fill=(158, 160, 152))
        elif kind == "pads":
            for j in range(p["n"]):
                t = box[1] + (j + 0.5) * dd / p["n"]
                for x0, x1 in ((box[0], box[0] + w * 0.36), (box[2] - w * 0.36, box[2])):
                    d.rectangle([x0, t - 0.4 * k, x1, t + 0.4 * k], fill=(190, 194, 186))
        elif kind == "holes":
            d.rectangle(box, outline=SILK, width=1)
            for j in range(p["n"]):
                for v in (0.3, 0.7):
                    x = box[0] + (j + 0.5) * w / p["n"]
                    q = box[1] + v * dd
                    d.ellipse([x - 0.7 * k, q - 0.7 * k, x + 0.7 * k, q + 0.7 * k], fill=(186, 190, 180))
        elif kind == "hole":
            d.ellipse(box, fill=(116, 84, 62) if p.get("ring") else (150, 160, 150))
            m = w * (0.3 if p.get("ring") else 0.16)
            d.ellipse([box[0] + m, box[1] + m, box[2] - m, box[3] - m], fill=(12, 14, 14))
        elif kind == "dell":
            t = outer.dell(round(dd), (222, 226, 220))
            im.paste(t, (round(a - t.width / 2), round(y - t.height / 2)), t)
        elif kind in ("barcode", "label"):
            d.rectangle(box, fill=(226, 226, 220))
            r = random.Random(b.name + str(p["a"]))
            x = box[0] + 0.05 * w
            while x < box[2] - 0.06 * w:
                n = r.choice((1, 1, 2, 3))
                d.rectangle([x, box[1] + 0.16 * dd, x + n - 1, box[1] + 0.62 * dd], fill=(40, 40, 42))
                x += n + r.choice((2, 2, 3))
        elif kind == "creative":
            d.rectangle([box[0], box[1], box[2], y + 0.08 * dd], outline=(226, 226, 230), width=3)
            d.rectangle([box[0], box[1], box[2], y - 0.2 * dd], fill=(230, 230, 234))
            d.text((a, y - 0.35 * dd), "Sound", font=sans(0.33 * dd, True), fill=(20, 18, 24), anchor="mm")
            d.text(
                (a, y - 0.06 * dd), "BLASTER", font=art.font("Michroma", 0.15 * dd), fill=(226, 226, 230), anchor="mm"
            )
            t = art.text("Live!", "Brush Script MT", 0.52 * dd, (232, 232, 236), 1)
            im.paste(t, (round(box[2] - t.width * 0.98), round(y + 0.12 * dd)), t)
        elif kind == "word":
            d.text((a, y), p["text"], font=sans(p["mm"] * 1.3 * k, True), fill=SILK, anchor="mm")


def board(b):
    base, copper, k = LOOK[b.name]
    w, h = round(b.w * k), round(b.h * k)
    im = Image.new("RGB", (w, h), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name)
    for p in b.prints:
        if p["kind"] == "ground":  # filled copper areas under the green mask
            d.polygon([(x * k, (b.h - y) * k) for x, y in p["pts"]], fill=(10, 104, 72))
    # bundles of tracks with 45 degree bends
    for _ in range(int(b.w * b.h / 420)):
        x, y = rng.uniform(4, b.w - 4), rng.uniform(4, b.h - 4)
        ln, lead, sx, sy = rng.uniform(12, 60), rng.uniform(4, 14), rng.choice((-1, 1)), rng.choice((-1, 1))
        tint, flat = (
            mix(im.getpixel((int(x * k), int((b.h - y) * k))), copper, rng.uniform(0.4, 1.0)),
            rng.random() < 0.5,
        )
        for j in range(rng.choice((2, 4, 6, 9, 12))):
            o = j * 0.62
            pts = [
                (x, y + o),
                (x + sx * ln, y + o),
                (x + sx * (ln + lead), y + o + sy * lead),
                (x + sx * (ln + lead), y + o + sy * (lead + 8)),
            ]
            if not flat:
                pts = [(x + (q[1] - y), y + (q[0] - x)) for q in pts]
            d.line([(q[0] * k, (b.h - q[1]) * k) for q in pts], fill=tint, width=1)
    if b.name == "board":  # the grid of plated holes that fills every empty corner
        for i in range(int(b.w / 2.55)):
            for j in range(int(b.h / 2.55)):
                x, y = 1.6 + i * 2.55, 1.6 + j * 2.55
                if (x * 0.07 + math.sin(y * 0.05) * 2) % 4 < 2.7 and b.free(x, y, 0.3):
                    d.rectangle(
                        [(x - 0.42) * k, (b.h - y - 0.42) * k, (x + 0.42) * k, (b.h - y + 0.42) * k],
                        fill=(112, 122, 88),
                    )
    for _ in range(int(b.w * b.h / 16)):
        x, y = rng.uniform(1, b.w - 1) * k, rng.uniform(1, b.h - 1) * k
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=mix(base, (170, 176, 150), 0.6))
    for i in b.items:
        solder(d, i, k, b.h, rng)
    ink = {"tan": (176, 140, 104), "res": (22, 22, 24), "pad": (150, 156, 146)}
    f = sans(1.05 * k)
    for n, (a, y, t, kind, _) in enumerate(b.small):
        u, v = (0.95, 0.5) if t else (0.5, 0.95)
        x0, y0 = a * k, (b.h - y) * k
        d.rectangle(
            [x0 - (u + 0.25) * k, y0 - (v + 0.25) * k, x0 + (u + 0.25) * k, y0 + (v + 0.25) * k],
            outline=mix(base, SILK, 0.55),
        )
        d.rectangle([x0 - u * k, y0 - v * k, x0 + u * k, y0 + v * k], fill=(188, 192, 186))
        u, v = (0.5, 0.5) if t else (0.5, 0.5)
        d.rectangle([x0 - u * k, y0 - v * k, x0 + u * k, y0 + v * k], fill=ink[kind])
        if n % 3 == 0:
            d.text(
                (x0 + 2.4 * k, y0),
                f"{'C' if kind == 'tan' else 'R'}{100 + n}",
                font=f,
                fill=mix(base, SILK, 0.8),
                anchor="mm",
            )
    marks(im, d, b, k, base)
    if hasattr(b, "edge"):  # gilt contacts
        for x0, x1 in b.edge:
            n = int((x1 - x0) / 1.27)
            d.rectangle([x0 * k, (b.h - b.gold) * k, x1 * k, b.h * k], fill=mix(base, (200, 190, 150), 0.35))
            for j in range(n):
                x = x0 + (j + 0.5) * (x1 - x0) / n
                d.rectangle(
                    [(x - 0.42) * k, (b.h - b.gold + 0.6) * k, (x + 0.42) * k, (b.h - 0.6) * k], fill=(206, 164, 84)
                )
    return im


def back(b):
    """Solder side, seen from behind: pins of what goes through the board. No photo shows it."""
    base, copper, _ = LOOK[b.name]
    base, k = mix(base, copper, 0.35), 3.2
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + "back")
    for _ in range(int(b.w * b.h / 300)):
        x, y, ln = rng.uniform(0, b.w), rng.uniform(0, b.h), rng.uniform(10, 60)
        for j in range(rng.choice((2, 5, 9))):
            q = [(x, y + j * 0.8), (x + ln, y + j * 0.8), (x + ln + 6, y + j * 0.8 + 6)]
            d.line([(u * k, v * k) for u, v in q], fill=mix(base, copper, 0.8), width=1)
    for _ in range(int(b.w * b.h / 12)):
        x, y = rng.uniform(0, b.w) * k, rng.uniform(0, b.h) * k
        d.point((x, y), fill=(150, 156, 140))

    def pin(a, h, r=0.8):
        x, y = (b.w - a) * k, (b.h - h) * k
        d.ellipse([x - r * k, y - r * k, x + r * k, y + r * k], fill=(188, 191, 186))

    for i in b.items:
        a, h, dd = i["a"], i["h"], i["d"]
        if i["kind"] in ("pci", "agp", "rimm", "vrmslot"):
            for j in range(int(dd / 1.9)):
                for s in (-1.9, 1.9):
                    pin(a + s, h - dd / 2 + (j + 0.5) * 1.9, 0.5)
        elif i["kind"] == "socket":
            for u in range(21):
                for v in range(21):
                    if max(abs(u - 10), abs(v - 10)) > 5:
                        pin(a + (u - 10) * 2.4, h + (v - 10) * 2.4, 0.55)
        elif i["kind"] in ("atx", "header"):
            n, t = i["n"], i.get("turn") or i["kind"] == "atx"
            p = 4.2 if i["kind"] == "atx" else 2.54
            for j in range(n):
                for s in (-1, 1):
                    q = (j - (n - 1) / 2) * p
                    pin(*((a + s * p / 2, h + q) if t else (a + q, h + s * p / 2)))
        elif i["kind"] == "can":
            for s in (-1.8, 1.8):
                pin(a + s, h)
    if hasattr(b, "edge"):
        for x0, x1 in b.edge:
            n = int((x1 - x0) / 1.27)
            for j in range(n):
                x = b.w - (x0 + (j + 0.5) * (x1 - x0) / n)
                d.rectangle([(x - 0.42) * k, (b.h - b.gold) * k, (x + 0.42) * k, b.h * k], fill=(200, 160, 84))
    return im


def chip_top(i):
    """Upper face of a chip that carries words; `turn` is the way the print runs."""
    k = 12
    w, h = (i["d"], i["w"]) if i.get("turn") in (90, -90) else (i["w"], i["d"])
    light = i["col"] == "white"
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS[i["col"]])
    d, n = ImageDraw.Draw(im), len(i["text"])
    ink = (40, 40, 44) if light else (190, 192, 192)
    if i["text"][0] == "nVIDIA":  # the eye, simplified: a square with a spiral
        q, cx, cy = 0.11 * im.width, im.width / 2, 0.27 * im.height
        d.rectangle([cx - 0.2 * q, cy - q, cx + 1.7 * q, cy + q], fill=ink)
        for r, c in ((1.0, ink), (0.72, COLOURS["chip"]), (0.46, ink), (0.2, COLOURS["chip"])):
            d.ellipse([cx - 1.7 * q * r, cy - q * r, cx + 1.2 * q * r, cy + q * r], fill=c)
        d.rectangle([cx + 0.1 * q, cy - 0.2 * q, cx + 0.6 * q, cy + 0.2 * q], fill=ink)
        for y, s, f in ((0.5, "nVIDIA", 0.12), (0.63, "GeForce2 MX", 0.1), (0.76, "TAIWAN", 0.05)):
            d.text((cx, y * im.height), s, font=sans(f * im.height, True), fill=ink, anchor="mm")
        return im
    for j, s in enumerate(i["text"]):
        px = min(im.height * 0.62 / n, im.width * (1.35 if j or n == 1 else 1.5) / max(4, len(s)))
        d.text((im.width / 2, im.height * (j + 0.7) / (n + 0.4)), s, font=sans(px, j == 0), fill=ink, anchor="mm")
    if not light:
        d.ellipse([0.06 * im.width, 0.86 * im.height, 0.06 * im.width + 8, 0.86 * im.height + 8], fill=(70, 70, 72))
    return im.rotate(i.get("turn", 0), expand=True) if i.get("turn") else im


def artwork(a, more):
    bs = lay.boards()
    pics = {b.name: board(b) for b in bs} | {b.name + "_b": back(b) for b in bs}
    for b in bs:
        for i in b.items:
            if i["kind"] == "box" and i["text"]:
                pics[f"ic:{b.name}:{i['text'][0]}"] = chip_top(i)
    pics |= more
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 5000
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/dim_inside.png")
    print("[hq] dim_inside used", used)
    return {"dim": {"rects": rects, "patch": patch}}
