"""Printed matter for the inside of the Quadra 800: logic board, chip tops, connector faces, labels. One opaque atlas,
`q800_inside.png`, serves every inner part. The board is drawn from quadra800_layout.py in the frame of its photo (u right,
v down) and turned by half a turn at the end. Labels are set anew from the wording in the photos, without serial numbers.
"""

import math
import random

import art
from bits import PATCHES
from machines import quadra800_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
MASK, COPPER, SILK, TIN = (13, 74, 56), (44, 112, 78), (206, 216, 206), (182, 186, 180)
COLOURS = {
    **PATCHES, "body": (47, 45, 48), "tant": (226, 160, 42), "orange": (232, 152, 34), "tantblack": (30, 32, 44), "tantgrey": (92, 86, 86), "mica": (150, 132, 118), "capblack": (44, 44, 50),
    "resist": (62, 62, 66), "nubus": (226, 224, 212), "molex": (226, 222, 206), "simm": (56, 58, 68), "simmdark": (22, 22, 26), "ceramic": (96, 78, 128), "sink": (24, 24, 27), "clip": (226, 224, 216), "din": (176, 174, 168),
    "jack": (150, 142, 124), "ribbonedge": (128, 128, 130), "wred": (186, 36, 34), "wblue": (48, 104, 176), "wblack": (28, 28, 30), "wwhite": (222, 220, 212), "worange": (222, 84, 30), "cone": (34, 33, 32),
    "gilt": (190, 170, 112), "alu": (188, 192, 196), "fan": (32, 33, 35), "phenolic": (184, 138, 80), "copper": (186, 104, 48), "lidgrey": (172, 178, 180), "flatplug": (138, 138, 142), "pcup": (222, 212, 172), "conecap": (62, 60, 58), "wbrown": (112, 84, 68), "umber": (54, 40, 42), "fluid": (196, 198, 200), "led": (118, 190, 84), "pcbblue": (28, 62, 92), "battery": (232, 226, 206),
    "batgreen": (36, 128, 84), "yellow": (232, 196, 40), "edge": (120, 132, 96),
}  # fmt: skip


def put(im, k, x, y, s, mm, ink=SILK, turn=0, spec=FONT, squeeze=1.0):
    """Text with its middle at x, y mm (y down)."""
    t = art.text(s, spec, mm * k * 1.38, ink, 1, squeeze)
    t = t.rotate(turn, expand=True, resample=Image.BICUBIC) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)


def chip_pins(c):
    """(u, v, along) of every pin's pad of a surface-mounted chip."""
    _n, u0, v0, u1, v1, _h, nu, nv, *_ = c
    for n, lo, hi, sides, along in ((nu, v0, v1, (u0 - 1.3, u1 + 1.3), "u"), (nv, u0, u1, (v0 - 1.3, v1 + 1.3), "v")):
        if not n:
            continue
        p = min(1.27, (hi - lo - 0.8) / max(n - 1, 1))
        for i in range(n):
            a = (lo + hi) / 2 + (i - (n - 1) / 2) * p
            for s in sides:
                yield (s, a, "u", p) if along == "u" else (a, s, "v", p)


def through():
    """(u, v) of every soldered pin that goes through the board."""
    for _n, u0, v0, u1, v1, up, _key in lay.SIMMS:
        n, ln = 36, (v1 - v0 if up else u1 - u0) - 16
        for i in range(n):
            a = 8 + ln * i / (n - 1)
            for s in (2.6, 5.2):
                yield (u0 + s, v0 + a) if up else (u0 + a, v0 + s)
    for u0, v0, u1, v1 in lay.NUBUS:
        for i in range(32):
            for j in (-2.54, 0, 2.54):
                yield (u0 + u1) / 2 + (i - 15.5) * 2.54, (v0 + v1) / 2 + j
    u0, v0, u1, v1 = lay.PDS
    for i in range(70):
        for s in (-1.9, 1.9):
            yield (u0 + u1) / 2 + (i - 34.5) * 1.27, (v0 + v1) / 2 + s
    u0, v0, u1, v1 = lay.CPU
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) < 4:
                yield (u0 + u1) / 2 + (i - 8.5) * 2.54, (v0 + v1) / 2 + (j - 8.5) * 2.54
    for (u0, v0, u1, v1), n in ((lay.FLOPPY, 10), (lay.SCSI, 25)):
        for i in range(n):
            for s in (-1.27, 1.27):
                yield (u0 + u1) / 2 + s, (v0 + v1) / 2 + (i - (n - 1) / 2) * 2.54
    for (u0, v0, u1, v1), n in ((lay.POWER10, 5), (lay.POWER4, 2)):
        for i in range(n):
            for s in (-2.1, 2.1):
                yield (u0 + u1) / 2 + (i - (n - 1) / 2) * 4.2, (v0 + v1) / 2 + s
    for kind, u0, u1, v, w, _h in lay.REAR:
        n = {"dsub": 13 if w > 40 else 8, "din": 4, "aaui": 7, "jack": 2, "power": 2}[kind]
        for i in range(n):
            for s in (0, 2.54):
                yield u0 - 1.4 + s, v + (i - (n - 1) / 2) * min(2.76, (w - 3) / n)


def track(d, k, n, pitch, *pts, col, w=0.32):
    """n parallel tracks through points, spread below and to the side of the first."""
    for i in range(n):
        o = i * pitch
        line = []
        for j, (x, y) in enumerate(pts):
            a = pts[max(j - 1, 0)]
            b = pts[min(j + 1, len(pts) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1
            line.append(((x - dy / ln * o) * k, (y + dx / ln * o) * k))
        d.line(line, fill=col, width=max(1, round(w * k)))


def board(back=False, k=8.0):
    w, h = lay.W, lay.H
    base = mix(MASK, (0, 0, 0), 0.12) if back else MASK
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(800 + back)
    pins = list(through())
    lit = mix(base, COPPER, 0.75)
    # poured copper shows as slightly lighter fields
    for x0, y0, x1, y1 in (
        (2, 2, 30, 34),
        (66, 2, 132, 4),
        (134, 128, 168, 176),
        (102, 66, 132, 78),
        (18, 146, 70, 154),
        (190, 130, 232, 145),
        (252, 2, 300, 46),
        (212, 196, 240, 208),
        (270, 122, 290, 158),
    ):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=mix(base, COPPER, 0.28))
    if not back:
        for n, pitch, *pts in lay.TRACKS:
            track(d, k, n, pitch, *pts, col=lit)
    marks = pins + [(u, v) for c in lay.CHIPS for u, v, *_ in chip_pins(c)]
    for _ in range(620 if not back else 420):  # single tracks from pad to pad, along, 45 degrees, across
        x0, y0 = rng.choice(marks)
        near = [p for p in rng.sample(marks, 50) if 5 < abs(p[0] - x0) + abs(p[1] - y0) < 60]
        if near:
            x1, y1 = rng.choice(near)
            c = min(abs(x1 - x0), abs(y1 - y0), 6.0)
            sx, sy = math.copysign(1, x1 - x0), math.copysign(1, y1 - y0)
            pts = (
                [(x0, y0), (x1 - sx * c, y0), (x1, y0 + sy * c), (x1, y1)]
                if (rng.random() < 0.65) != back
                else [(x0, y0), (x0, y1 - sy * c), (x0 + sx * c, y1), (x1, y1)]
            )
            d.line(
                [(x * k, y * k) for x, y in pts],
                fill=mix(base, COPPER, rng.uniform(0.35, 0.8)),
                width=max(1, round(0.3 * k)),
            )
    for _ in range(900):  # plated holes
        x, y, r = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k, 0.36 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(128, 146, 126))
        d.ellipse((x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill=(20, 40, 32))
    r = (0.72 if back else 0.55) * k
    for x, y in pins:
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=TIN if back else (150, 156, 146))
    if back:  # decoupling capacitors under the large chips, as in the photo of the assembled machine
        for c in lay.CHIPS:
            if c[6] + c[7] > 20:
                for i in range(6):
                    x, y = rng.uniform(c[1], c[3]) * k, rng.uniform(c[2], c[4]) * k
                    d.rectangle((x - 1.5 * k, y - 0.7 * k, x + 1.5 * k, y + 0.7 * k), fill=TIN)
                    d.rectangle((x - 0.8 * k, y - 0.7 * k, x + 0.8 * k, y + 0.7 * k), fill=(128, 104, 84))
    else:
        solder(im, d, k)
        prints(im, d, k)
    for u, v, q in lay.HOLES:
        ring = q + (6.5 if q > 2.4 else 1.2)
        d.ellipse(((u - ring) * k, (v - ring) * k, (u + ring) * k, (v + ring) * k), fill=(158, 164, 156))
        d.ellipse(((u - q) * k, (v - q) * k, (u + q) * k, (v + q) * k), fill=(12, 14, 13))
    for u, v, a, b in lay.SLOTS:
        for g, col in ((1.4, (22, 104, 78)), (0, (12, 14, 13))):
            d.rounded_rectangle(
                ((u - a / 2 - g) * k, (v - b / 2 - g) * k, (u + a / 2 + g) * k, (v + b / 2 + g) * k),
                (b / 2 + g) * k,
                fill=col,
            )
    im = im.rotate(180)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def solder(im, d, k):
    """Bright pads: the feet of the chips, the ends of the small parts and the places fitted with nothing."""

    def pad(u, v, a, b, col=TIN):
        d.rectangle(((u - a / 2) * k, (v - b / 2) * k, (u + a / 2) * k, (v + b / 2) * k), fill=col)

    for c in lay.CHIPS:
        for u, v, way, p in chip_pins(c):
            pad(u, v, *((2.2, p * 0.55) if way == "u" else (p * 0.55, 2.2)))
    for _c, u, v, a, b, _h in lay.SMALL:
        for s in (-1, 1):
            if a >= b:
                pad(u + s * a / 2, v, 1.7, b + 0.5)
            else:
                pad(u, v + s * b / 2, a + 0.5, 1.7)
    for u0, v0, u1, v1, nv, nu in lay.EMPTY:
        for i in range(nv):
            u = (u0 + u1) / 2 + (i - (nv - 1) / 2) * (1.27 if nu else 1.0)
            for v in (v0, v1):
                pad(u, v, 0.55, 2.2, (196, 198, 190))
        for i in range(nu):
            for u in (u0, u1):
                pad(u, (v0 + v1) / 2 + (i - (nu - 1) / 2) * 1.27, 2.2, 0.55, (196, 198, 190))


def prints(im, d, k):
    thin = max(1, round(0.16 * k))
    for c in lay.CHIPS:
        g = (1.0 if c[6] else -2.6, 1.0 if c[7] else -2.6)
        d.rectangle(
            ((c[1] - 1.6 - g[0]) * k, (c[2] - 1.6 - g[1]) * k, (c[3] + 1.6 + g[0]) * k, (c[4] + 1.6 + g[1]) * k),
            outline=mix(MASK, SILK, 0.75),
            width=thin,
        )
    for u0, v0, u1, v1, *_ in [
        *((s[1], s[2], s[3], s[4]) for s in lay.SIMMS),
        lay.PDS,
        lay.FLOPPY,
        lay.SCSI,
        lay.POWER10,
        lay.POWER4,
        lay.BATTERY,
    ]:
        d.rectangle(
            ((u0 - 0.9) * k, (v0 - 0.9) * k, (u1 + 0.9) * k, (v1 + 0.9) * k), outline=mix(MASK, SILK, 0.8), width=thin
        )
    for u, v in lay.FIDUCIALS:
        for r, col in ((1.5, (16, 18, 18)), (0.6, TIN)):
            d.ellipse(((u - r) * k, (v - r) * k, (u + r) * k, (v + r) * k), fill=col)
    for s, u, v, mm, turn in lay.SILK:
        put(im, k, u, v, s, mm, SILK, turn, BOLD if mm > 2 else FONT)
    u, v, r, s = lay.STICKER
    d.ellipse(((u - r) * k, (v - r) * k, (u + r) * k, (v + r) * k), fill=(238, 236, 224))
    put(im, k, u, v, s, 3.4, (60, 62, 66), 62)
    d.rectangle((74 * k, 264.4 * k, 103 * k, 268.6 * k), fill=(206, 164, 74))  # barcode label, its number left out
    d.rectangle((103 * k, 264.4 * k, 140 * k, 268.6 * k), fill=(232, 230, 222))


def top(c, k=13):
    """Upper face of a chip as it lies in the photo, then turned by half a turn like the board."""
    _n, u0, v0, u1, v1, h, nu, nv, words, turn = c
    w, ln = round((u1 - u0) * k), round((v1 - v0) * k)
    im = Image.new("RGB", (w, ln), COLOURS["body"])
    d, big = ImageDraw.Draw(im), min(w, ln) > 20 * k
    if big:
        for x in (0.1, 0.9):
            for y in (0.1, 0.9):
                r = 0.036 * w
                d.ellipse((w * x - r, ln * y - r, w * x + r, ln * y + r), fill=(112, 110, 112))
    else:
        d.ellipse((0.8 * k, 0.8 * k, 1.8 * k, 1.8 * k), fill=(28, 27, 30))
    if words:
        rows = words.split("|")
        a, b = (ln, w) if turn in (90, -90) else (w, ln)  # the print's own field
        t = Image.new("RGBA", (a, b), (*COLOURS["body"], 0))
        q, ink = ImageDraw.Draw(t), (202, 202, 204)
        mark = rows[0][1:].split(" ")[0] if rows[0].startswith("@") else ""
        if mark:
            rows[0] = " ".join(rows[0].split(" ")[1:])
            rows = [r for r in rows if r]
        left = 0.0
        if mark == "att":
            r = b * 0.15
            for i in range(9):
                y = b * 0.5 - r + r * 2 * (i + 0.5) / 9
                x = math.sqrt(max(0, r * r - (y - b * 0.5) ** 2))
                q.line((a * 0.2 - x, y, a * 0.2 + x, y), fill=ink, width=max(1, round(r * 0.13)))
            left = 0.33
        elif mark == "tri":
            q.polygon(
                [(a * 0.1, b * 0.62), (a * 0.1 + b * 0.34, b * 0.62), (a * 0.1 + b * 0.17, b * 0.3)],
                outline=ink,
                width=2,
            )
            left = 0.32
        n = max(len(rows), 1)
        wide = (
            max([art.font(FONT, 100).getlength(r.replace("(M)", "MM")) for r in rows if "VLSI" not in r] or [100]) / 138
        )
        size = min(
            b * 0.78 / n * 0.62,
            a * ((0.85 if left else 0.78) - left - (0.02 if left else 0)) / wide,
            (1.6 if big else 1.35) * k,
        )
        if mark == "att":  # the longest line ends before the edge
            size = min(size, a * (0.94 - 0.1 - left) / (wide * 1.38 * 1.38))
        for i, s in enumerate(rows):
            y = b * (0.5 + (i - (n - 1) / 2) * min(0.8 / n, 1.6 * size / b))
            x = a * (0.1 + left) if left or big else a * 0.12
            if mark == "vlsi" and i == 0:
                r = size * 0.95
                q.ellipse((x, y - r, x + 2 * r, y + r), fill=ink)
                for j in range(3):
                    q.line(
                        (x + r * (0.45 + 0.4 * j), y + r * 0.6, x + r * (0.75 + 0.4 * j), y - r * 0.6),
                        fill=COLOURS["body"],
                        width=max(1, round(r * 0.16)),
                    )
                f = art.font(BOLD, size * 1.75)
                q.text((x + 2.6 * r, y), s, font=f, fill=ink, anchor="lm")
                continue
            f, x0 = art.font(FONT, size * 1.38), x
            if s.startswith("(M)"):  # maker's M in a ring
                r = size * 0.62
                q.ellipse((x0, y - r, x0 + 2 * r, y + r), outline=ink, width=max(1, round(r * 0.2)))
                q.text((x0 + r, y), "M", font=art.font(BOLD, r * 1.3), fill=ink, anchor="mm")
                x0, s = x0 + 2.6 * r, s[3:].strip()
            q.text((x0, y), s, font=f, fill=ink, anchor="lm")
        t = t.rotate(turn, expand=True)
        im.paste(t, (0, 0), t)
    return im.rotate(180)


def pinrow(n, pitch, k=14):
    """Row of flat pins from above, green between them."""
    im = Image.new("RGB", (round(n * pitch * k), 16), mix(MASK, (0, 0, 0), 0.35))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle(((i + 0.24) * pitch * k, 0, (i + 0.76) * pitch * k, 16), fill=(188, 190, 186))
    return im


def nubus(k=9):
    im = Image.new("RGB", (round(94.4 * k), round(10.6 * k)), COLOURS["nubus"])
    d = ImageDraw.Draw(im)
    d.rectangle((5.6 * k, 0.5 * k, 88.8 * k, 10.1 * k), outline=(150, 148, 134), width=3)
    for i in range(32):
        for j in (-1, 0, 1):
            x, y = (47.2 + (i - 15.5) * 2.54) * k, (5.3 + j * 2.54) * k
            d.rectangle((x - 0.66 * k, y - 0.55 * k, x + 0.66 * k, y + 0.55 * k), fill=(38, 34, 28))
    for x in (2.4, 92.0):
        d.ellipse(((x - 1.3) * k, 4 * k, (x + 1.3) * k, 6.6 * k), fill=(110, 104, 88))
    return im


def pds(k=9):
    im = Image.new("RGB", (round(99 * k), round(8.8 * k)), (24, 24, 26))
    d = ImageDraw.Draw(im)
    d.rectangle((3 * k, 1.8 * k, 96 * k, 7 * k), fill=(8, 8, 9))
    for i in range(70):
        x = (49.5 + (i - 34.5) * 1.27) * k
        for y in (2.2, 5.6):
            d.rectangle((x - 0.3 * k, y * k, x + 0.3 * k, (y + 1.0) * k), fill=(150, 142, 118))
    d.rectangle((63.4 * k, 1.8 * k, 65.4 * k, 7 * k), fill=(30, 30, 32))
    return im


def simm(ln, key, k=9):
    """Memory socket from above: two rows of 36 springs, the slot, the key."""
    im = Image.new("RGB", (round(ln * k), 8 * k), COLOURS["simm"])
    d = ImageDraw.Draw(im)
    d.rectangle((6 * k, 3.2 * k, (ln - 6) * k, 4.8 * k), fill=(9, 9, 11))
    n = 72
    for i in range(n):
        x = (8 + (ln - 16) * (i + 0.5) / n) * k
        for y in (1.7, 5.0):
            d.rectangle((x - 0.32 * k, y * k, x + 0.32 * k, (y + 1.3) * k), fill=(196, 196, 194))
        d.rectangle((x - 0.32 * k, 0.4 * k, x + 0.32 * k, 1.1 * k), fill=(14, 14, 17))
        d.rectangle((x - 0.32 * k, 6.9 * k, x + 0.32 * k, 7.6 * k), fill=(14, 14, 17))
    x = ln * key * k
    d.rectangle((x - 1.7 * k, 1.2 * k, x + 1.7 * k, 6.8 * k), fill=(20, 20, 24))
    return im


def header(rows, pitch=2.54, wide=8.4, k=12, bg=(26, 25, 28), pin=(150, 134, 90), size=0.32):
    """Shrouded pin header from above, two pins side by side."""
    im = Image.new("RGB", (round(wide * k), round((rows * pitch + 4.4) * k)), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((1.2 * k, 1.2 * k, im.width - 1.2 * k, im.height - 1.2 * k), fill=mix(bg, (0, 0, 0), 0.6))
    for i in range(rows):
        for s in (-pitch / 2, pitch / 2):
            x, y = im.width / 2 + s * k, im.height / 2 + (i - (rows - 1) / 2) * pitch * k
            d.rectangle((x - size * k, y - size * k, x + size * k, y + size * k), fill=pin)
    return im


def molex(n, k=10):
    """White two-row power connector on the board, n wide."""
    w, h = n * 4.2 + 2.6, 11.4
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["molex"])
    d = ImageDraw.Draw(im)
    for i in range(n):
        for s in (-2.1, 2.1):
            x, y = (w / 2 + (i - (n - 1) / 2) * 4.2) * k, (h / 2 + s) * k
            d.rounded_rectangle((x - 1.6 * k, y - 1.6 * k, x + 1.6 * k, y + 1.6 * k), 0.4 * k, fill=(150, 144, 124))
            d.rectangle((x - 0.6 * k, y - 0.6 * k, x + 0.6 * k, y + 0.6 * k), fill=(78, 70, 56))
    return im


def ceramic(k=12, w=46):
    """Top of the 68040 with what is left of the heat-conducting paste, as in the photo of the second board."""
    im = Image.new("RGB", (w * k, w * k), COLOURS["ceramic"])
    d, rng = ImageDraw.Draw(im), random.Random(68040)
    d.rectangle((2, 2, w * k - 3, w * k - 3), outline=(122, 104, 152), width=3)
    d.polygon([(1.2 * k, 1.2 * k), (4 * k, 1.2 * k), (1.2 * k, 4 * k)], fill=(196, 168, 92))
    for _ in range(700):
        a, q = rng.uniform(0, 2 * math.pi), rng.gauss(0, 0.19)
        x, y, r = (w / 2 + math.cos(a) * q * w) * k, (w / 2 + math.sin(a) * q * w) * k, rng.uniform(0.2, 1.5) * k
        d.ellipse(
            (x - r, y - r * 0.7, x + r, y + r * 0.7), fill=mix((214, 206, 176), COLOURS["ceramic"], rng.uniform(0, 0.5))
        )
    return im


def under(k=12, w=46):
    """Pins of the 68040 from below."""
    im = Image.new("RGB", (w * k, w * k), mix(COLOURS["ceramic"], (0, 0, 0), 0.25))
    d = ImageDraw.Draw(im)
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) < 4:
                x, y = (w / 2 + (i - 8.5) * 2.54) * k, (w / 2 + (j - 8.5) * 2.54) * k
                d.ellipse((x - 0.8 * k, y - 0.8 * k, x + 0.8 * k, y + 0.8 * k), fill=(206, 176, 98))
    return im


def pga(k=10, w=46):
    im = Image.new("RGB", (w * k, w * k), (30, 30, 33))
    d = ImageDraw.Draw(im)
    d.rectangle((13 * k, 13 * k, 33 * k, 33 * k), fill=mix(MASK, (0, 0, 0), 0.2))
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) < 4:
                x, y = (w / 2 + (i - 8.5) * 2.54) * k, (w / 2 + (j - 8.5) * 2.54) * k
                d.ellipse((x - 0.7 * k, y - 0.7 * k, x + 0.7 * k, y + 0.7 * k), fill=(150, 130, 84))
                d.ellipse((x - 0.35 * k, y - 0.35 * k, x + 0.35 * k, y + 0.35 * k), fill=(12, 12, 13))
    return im


def ribbon(n=50):
    """Grey flat cable, one red edge."""
    im = Image.new("RGB", (16, n * 8), (134, 133, 134))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=(104, 103, 105), width=2)
        d.line((0, i * 8 + 4, 16, i * 8 + 4), fill=(158, 157, 158), width=2)
    d.rectangle((0, 0, 16, 7), fill=(168, 52, 52))
    return im


SHEET = (127.4, 171.4)  # rear sheet of the power supply


def slots(k=6, bg=None):
    """Rear sheet of the power supply seen from behind, the fan on the left: lying slots in straight rows and columns.
    Two columns go on up beside the mains sockets. Counted from the photo."""
    w, h = SHEET
    im = Image.new("RGB", (round(w * k), round(h * k)), bg or COLOURS["lidgrey"])
    d, rng = ImageDraw.Draw(im), random.Random(614)
    for c in range(8):
        x, ln = 10.6 + 14.7 * c, 10.6
        for r in range(0 if c < 2 else 6, 19):
            y = 4.4 + 8.7 * r
            deep = rng.choice(((14, 14, 15), (14, 14, 15), (20, 20, 22), (58, 36, 20) if 2 < c < 7 else (17, 17, 18)))
            d.rounded_rectangle((x * k, y * k, (x + ln) * k, (y + 5.4) * k), 2.6 * k, fill=deep)
    return im


def winding(k=12):
    """Turns of copper wire side by side; the lie of the wire is up and down."""
    im = Image.new("RGB", (36 * k // 2, 12), COLOURS["copper"])
    d = ImageDraw.Draw(im)
    for x in range(im.width):
        q = abs((x % 6) - 2.5) / 3
        d.line((x, 0, x, 12), fill=mix((226, 146, 76), (92, 44, 18), q**1.5))
    return im


def smoothing(k=8):
    """Sleeve of the 820 uF capacitors: along the can to the right, round it downwards."""
    w, h = 46, 94
    t = Image.new("RGB", (h * k, w * k), (34, 34, 38))
    ink = (214, 214, 214)
    for x in (24, 71):
        put(t, k, x, 26, "200 V 820\u00b5F", 5.2, ink, 0, BOLD)
        put(t, k, x - 8, 34, "NEGATIVE", 2.4, ink)
        put(t, k, x - 12, 19, "SMG", 2.6, ink)
        ImageDraw.Draw(t).rectangle(((x + 2) * k, 10 * k, (x + 17) * k, 17 * k), outline=ink, width=3)
        put(t, k, x + 9.5, 12, "NIPPON", 1.9, ink)
        put(t, k, x + 9.5, 15, "CHEMI-CON", 1.9, ink)
    return t.rotate(-90, expand=True)


def solderside(w=62, h=88, k=7):
    """Back of the small upright board of the supply: dense bright solder joints on green."""
    im, rng = Image.new("RGB", (w * k, h * k), (62, 84, 62)), random.Random(267)
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y, a = rng.uniform(2, w - 12), rng.uniform(2, h - 4), rng.uniform(3, 12)
        d.line((x * k, y * k, (x + a) * k, y * k), fill=(88, 112, 84), width=k)
    for _ in range(520):
        x, y, r = rng.uniform(2, w - 2), rng.uniform(2, h - 2), rng.uniform(0.35, 0.8)
        d.ellipse(
            ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=rng.choice(((206, 210, 204), (170, 176, 168)))
        )
    return im


def artwork(a):
    from machines import quadra800_labels as lab

    pics = {"board": board(), "board_b": board(True, 5.0), "nubus": nubus(), "pds": pds(), "cpu": ceramic(), "cpu_b": under(), "pga": pga(), "ribbon": ribbon(), "slots": slots(), "winding": winding(), "cap200": smoothing(), "solderside": solderside(),
            "header10": header(10, 2.54, 8.2), "header25": header(25, 2.54, 8.8), "molex5": molex(5), "molex2": molex(2), "molex11": molex(11), "header5": header(5, 2.3, 13, 12)}  # fmt: skip
    pics |= {
        f"simm{n}": simm(ln, key) for n, ln, key in (("rom", 103.4, 0.5), ("dram", 114.4, 0.5), ("vram", 107, 0.49))
    }
    seen = {}
    for c in lay.CHIPS:
        key = (round(c[3] - c[1], 1), round(c[4] - c[2], 1), c[8], c[9])
        if key not in seen:
            seen[key] = c[0]
            pics["ic:" + c[0]] = top(c)
        for n in (c[6], c[7]):
            if n:
                pics.setdefault(f"pins{n}", pinrow(n, 0.8))
    pics |= lab.labels()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3600, 5200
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
    for c in lay.CHIPS:  # the same print is drawn once
        rects["ic:" + c[0]] = rects["ic:" + seen[(round(c[3] - c[1], 1), round(c[4] - c[2], 1), c[8], c[9])]]
    im.save(f"{a}/q800_inside.png")
    print("[hq] q800_inside", w, "x", h)
    return {"xt": {"rects": rects, "patch": patch}}
