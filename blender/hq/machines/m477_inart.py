"""Printed matter for the inside of the M477fdw: six boards, chip tops, labels, ribbon cables.

One opaque atlas, `m477_inside.png`, serves every inner part. Nothing is taken from a picture: boards are drawn from the
places in m477_layout.py, small parts are set at random between them, and the wording is set anew. Serial numbers are left
out; the square codes are random dots.
"""

import math
import random

import art
from bits import PATCHES

from machines import m477_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (226, 232, 222)
TIN = (190, 194, 190)
COLOURS = {
    **PATCHES, "ivory": (224, 219, 200), "tan": (206, 180, 142), "brown": (84, 52, 34), "sky": (126, 164, 212), "maroon": (74, 38, 46), "filmgrey": (150, 156, 158), "teal": (92, 160, 168), "disc": (22, 128, 196),
    "copperpad": (206, 138, 92), "phenol": (176, 116, 40), "yellow": (232, 208, 34), "green": (52, 160, 116), "winding": (150, 84, 50), "zinc": (138, 143, 148), "bright": (168, 172, 176), "alu": (160, 164, 167),
    "black": (24, 24, 26), "softblack": (38, 39, 42), "darkgrey": (62, 64, 68), "frost": (232, 234, 236), "cream": (228, 216, 180), "violet": (142, 150, 212), "drum": (54, 116, 128), "rubber": (116, 118, 122), "foam": (66, 67, 70),
    "wwhite": (226, 226, 222), "wgrey": (140, 142, 146), "wblack": (30, 30, 32), "wblue": (52, 88, 170), "wred": (176, 44, 40), "wpurple": (104, 78, 142), "wpink": (222, 186, 190), "wyellow": (214, 170, 52), "wgreen": (40, 160, 100),
    "tonerk": (44, 44, 48), "tonerc": (0, 146, 206), "tonerm": (206, 36, 122), "tonery": (240, 200, 20), "copper": (176, 104, 62), "belt": (52, 53, 56), "orange": (214, 120, 40),
}  # fmt: skip
# board: mask, track, pixels a millimetre, number of small parts, seed
LOOK = {
    "formatter": ((22, 84, 58), (52, 122, 84), 12, 620, 1),
    "engine": ((20, 98, 58), (62, 140, 88), 8, 1050, 2),
    "supply": ((176, 116, 40), (192, 134, 58), 7, 60, 3),
    "driver": ((20, 98, 58), (62, 140, 88), 8, 190, 4),
    "fax": ((22, 84, 58), (52, 122, 84), 8, 120, 5),
    "wifi": ((24, 92, 62), (52, 122, 84), 12, 60, 6),
}
SAY = {  # only what a photograph shows
    "formatter": [(1083, 372, "©2012-HPDC", 1.8), (1080, 330, "0.75V", 1.0), (1030, 405, "1.5V", 1.0), (640, 240, "1.0V", 1.0), (830, 22, "SCANNER", 1.2), (250, 128, "ADF", 1.2), (530, 222, "J21", 1.2),
                  (1410, 165, "J17", 1.2), (860, 180, "BT1", 1.3), (640, 790, "U1", 1.2), (1040, 690, "U2", 1.2), (420, 640, "L8", 1.2)],
    "engine": [(300, 168, "RM2-7368", 4.0), (490, 190, "RK26274", 2.4), (425, 555, "2", 4.0), (480, 690, "3", 3.4), (650, 905, "3", 3.4), (790, 780, "3", 3.4), (1090, 930, "3", 3.4), (1340, 750, "2", 3.4), (1550, 712, "2", 3.4), (1012, 140, "+3.3VB", 1.8),
               (1600, 205, "24VD", 2.0), (52, 685, "5", 3.6), (128, 685, "3", 3.6), (158, 685, "2", 3.6), (32, 825, "8", 3.6), (147, 825, "7", 3.6), (78, 655, "6", 3.6)],
    "supply": [(240, 436, "001", 3.0)], "driver": [(330, 130, "RK26277", 2.2)], "fax": [], "wifi": [(400, 60, "ANTENNA", 1.4)],
}  # fmt: skip


def write(im, x, y, s, px, ink, turn=0, spec="Nimbus Sans", bold=False):
    t = art.text(s, spec + (":bold" if bold else ""), max(6, px), ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)


def triangle(d, x, y, r, line, fill=None):
    p = [(x, y - r), (x + r * 0.95, y + r * 0.7), (x - r * 0.95, y + r * 0.7)]
    d.polygon(p, outline=line, fill=fill, width=max(1, round(r / 7)))
    d.line((x, y - r * 0.35, x, y + r * 0.2), fill=line, width=max(1, round(r / 5)))
    d.point((x, y + r * 0.42), fill=line)


def taken(name):
    """Fields in table pixels where no small part may stand."""
    s = lay.SIZE[name][2]
    out = [(a - 12, b - 12, c + 12, d + 12) for a, b, c, d, *_ in lay.CHIPS[name] + lay.PLUGS[name]]
    out += [(x - r - 4, y - r - 4, x + r + 4, y + r + 4) for x, y, r, *_ in lay.CANS[name] + lay.HOLES[name]]
    for x, y, say, mm in SAY[name]:  # the printed words stay readable
        a, b = 0.45 * len(say) * mm * s, 0.85 * mm * s
        out.append((x - a - s, y - b - s, x + a + s, y + b + s))
    if name == "formatter":
        out += [
            (0, 190, 180, 690),
            (0, 730, 300, 1030),
            (150, 1050, 445, 1200),
            (765, 200, 965, 415),
            (500, 985, 690, 1075),
            (960, 340, 1210, 412),
        ]
        out += [(x - 48, y - 48, x + 48, y + 48) for x, y in ((578, 305), (695, 465), (592, 580), (400, 700))]
    if name == "engine":
        out += [
            (0, 180, 200, 480),
            (0, 640, 200, 959),
            (220, 440, 640, 959),
            (640, 610, 1200, 959),
            (1200, 600, 1660, 959),
            (1310, 150, 1430, 275),
            (1310, 380, 1650, 485),
            (170, 140, 560, 205),
            (1640, 630, 1830, 680),
        ]
    if name == "supply":
        out += [
            (0, 0, 200, 455),
            *((a - 6, b - 6, c + 6, e + 6) for a, b, c, e, *_ in lay.CHOKES + lay.BLOCKS),
            (910, 180, 1160, 410),
            (1180, 110, 1345, 375),
            (1440, 150, 1675, 360),
        ]
    return out, s


def small(d, x, y, turn, kind, k):
    """Chip resistor, chip capacitor or little transistor with its tinned ends, k pixels a millimetre."""
    a, b = (1.6, 0.8) if kind != "sot" else (1.7, 1.4)
    if kind == "tiny":
        a, b = 1.0, 0.5
    w, h = (b, a) if turn else (a, b)
    if kind == "sot":
        for q in (-0.9, 0.9):
            d.rectangle([(x + q - 0.25) * k, (y - 1.3) * k, (x + q + 0.25) * k, (y + 0.2) * k], fill=TIN)
        d.rectangle([(x - 0.25) * k, y * k, (x + 0.25) * k, (y + 1.3) * k], fill=TIN)
        d.rectangle([(x - 1.4) * k, (y - 0.7) * k, (x + 1.4) * k, (y + 0.7) * k], fill=(34, 34, 36))
        return
    d.rectangle(
        [(x - w / 2 - 0.12) * k, (y - h / 2 - 0.12) * k, (x + w / 2 + 0.12) * k, (y + h / 2 + 0.12) * k], fill=TIN
    )
    f = 0.3
    mid = (32, 32, 34) if kind == "res" else (168, 132, 96)
    if turn:
        d.rectangle([(x - w / 2) * k, (y - h / 2 + f) * k, (x + w / 2) * k, (y + h / 2 - f) * k], fill=mid)
    else:
        d.rectangle([(x - w / 2 + f) * k, (y - h / 2) * k, (x + w / 2 - f) * k, (y + h / 2) * k], fill=mid)


def runs(d, w, h, k, mask, track, rng, n):
    """Bundles of tracks: along, 45 degrees, across."""
    for _ in range(n):
        x, y, a, b = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(6, 40), rng.uniform(4, 22)
        sx, sy = rng.choice((-1, 1)), rng.choice((-1, 1))
        tint = mix(mask, track, rng.uniform(0.45, 1.0))
        for i in range(rng.choice((2, 3, 5, 8, 12))):
            o = i * 0.42
            if rng.random() < 0.5:
                p = [
                    (x, y + o),
                    (x + sx * a, y + o),
                    (x + sx * (a + 3), y + o + sy * 3),
                    (x + sx * (a + 3), y + sy * b),
                ]
            else:
                p = [
                    (x + o, y),
                    (x + o, y + sy * b),
                    (x + o + sx * 3, y + sy * (b + 3)),
                    (x + sx * a, y + sy * (b + 3)),
                ]
            d.line([(q * k, r * k) for q, r in p], fill=tint, width=max(1, round(0.18 * k)))


def board(name):
    mask, track, k, n, seed = LOOK[name]
    w, h, s = lay.SIZE[name]
    im, rng = Image.new("RGB", (round(w * k), round(h * k)), mask), random.Random(4770 + seed)
    d, f = ImageDraw.Draw(im), k / s
    for _ in range(16):  # ground areas, a shade lighter
        x, y, a, b = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(6, 34), rng.uniform(5, 22)
        d.rounded_rectangle([x * k, y * k, (x + a) * k, (y + b) * k], k, fill=mix(mask, track, rng.uniform(0.1, 0.4)))
    runs(d, w, h, k, mask, track, rng, 14 if name == "supply" else round(w * h / 70))
    if name == "engine":
        d.polygon([(x * f, y * f) for x, y in lay.FIELD], fill=mix(mask, (10, 60, 34), 0.45))
    keep, _ = taken(name)
    if name != "supply":
        for _ in range(round(w * h / 16)):
            x, y = rng.uniform(1, w - 1), rng.uniform(1, h - 1)
            d.ellipse([(x - 0.3) * k, (y - 0.3) * k, (x + 0.3) * k, (y + 0.3) * k], fill=mix(track, TIN, 0.55))
            d.point((x * k, y * k), fill=(20, 40, 30))
    done = tries = 0
    while done < n and tries < 20000:  # rows of small parts, each with its number beside it
        tries += 1
        x, y, turn = rng.uniform(2, w - 2), rng.uniform(2, h - 2), rng.random() < 0.5
        kind = rng.choice(("res", "res", "capc", "tiny", "tiny", "sot"))
        row = rng.choice((1, 2, 3, 4, 5))
        for i in range(row):
            step = i * (3.4 if kind == "sot" else 1.5)
            px, py = (x + step, y) if turn else (x, y + step)
            if px > w - 2 or py > h - 2 or any(a < px * s < c and b < py * s < e for a, b, c, e in keep):
                break
            keep.append(((px - 1.2) * s, (py - 1.2) * s, (px + 1.2) * s, (py + 1.2) * s))
            small(d, px, py, turn, kind, k)
            done += 1
    for x0, y0, x1, y1, _, sides, _ in lay.CHIPS[name]:
        legs(d, [q * f for q in (x0, y0, x1, y1)], sides, k)
    for x0, y0, x1, y1, _, _, way in lay.PLUGS[name]:
        q = [v * f for v in (x0 - 6, y0 - 6, x1 + 6, y1 + 6)]
        d.rectangle(q, outline=SILK, width=max(1, round(0.18 * k)))
        a, b = (q[0], q[2]) if way == "w" else (q[1], q[3])
        for i in range(int((b - a) / (1.25 * k))):
            t = a + (i + 0.7) * 1.25 * k
            for e in (0, 1):
                c = q[1 + 2 * e] if way == "w" else q[2 * e]
                p = (t, c) if way == "w" else (c, t)
                d.rectangle([p[0] - 0.25 * k, p[1] - 0.25 * k, p[0] + 0.25 * k, p[1] + 0.25 * k], fill=TIN)
    for x, y, r, *_ in lay.CANS[name]:
        d.ellipse(
            [(x - r - 5) * f, (y - r - 5) * f, (x + r + 5) * f, (y + r + 5) * f],
            outline=SILK,
            width=max(1, round(0.2 * k)),
        )
    if name == "engine":
        high_voltage(im, d, f, k)
    for x, y, r, kind in lay.HOLES[name]:
        q = [(x - r) * f, (y - r) * f, (x + r) * f, (y + r) * f]
        if kind == "screw":
            (d.rectangle if name == "engine" else d.ellipse)(
                q, fill=COLOURS["copperpad"] if name == "engine" else (150, 156, 150)
            )
        elif kind == "ring":
            d.ellipse(q, fill=(28, 34, 30), outline=TIN, width=round(1.4 * k))
        else:
            (d.rectangle if kind == "square" else d.ellipse)(q, fill=(16, 17, 18))
    for x, y, say, mm in SAY[name]:
        write(im, x * f, y * f, say, mm * k * 1.37, SILK)
    if name == "supply":
        for x in (610, 640, 940, 965, 1115, 1355, 1740):
            y = 60 if x < 1200 else 410
            d.rounded_rectangle([(x - 7) * f, (y - 22) * f, (x + 7) * f, (y + 22) * f], 3, outline=SILK, width=1)
            d.line([x * f, (y - 16) * f, x * f, (y + 16) * f], fill=TIN, width=2)
        d.rectangle([442 * f, 22 * f, 592 * f, 66 * f], fill=(238, 238, 234))
        triangle(d, 1688 * f, 405 * f, 28 * f, SILK)
        d.polygon(
            [
                (905 * f, 422 * f),
                (930 * f, 406 * f),
                (930 * f, 414 * f),
                (966 * f, 414 * f),
                (966 * f, 430 * f),
                (930 * f, 430 * f),
                (930 * f, 438 * f),
            ],
            fill=SILK,
        )
    return im


def legs(d, q, sides, k):
    x0, y0, x1, y1 = q
    p = 0.65 * k if x1 - x0 < 20 * k else 0.5 * k
    p = max(p, 3.2)
    for side in sides:
        a, b = (y0, y1) if side in "lr" else (x0, x1)
        n = int((b - a) / p)
        for i in range(n):
            t = a + (b - a - (n - 1) * p) / 2 + i * p
            o = {"l": x0, "r": x1, "t": y0, "b": y1}[side]
            lo, hi = (o - 1.1 * k, o + 0.2 * k) if side in "lt" else (o - 0.2 * k, o + 1.1 * k)
            r = [lo, t - p * 0.28, hi, t + p * 0.28] if side in "lr" else [t - p * 0.28, lo, t + p * 0.28, hi]
            d.rectangle(r, fill=TIN)


def high_voltage(im, d, f, k):
    """White toothed borders, warnings and the lot field of the engine controller."""
    for p in lay.CREEP:
        for a, b in zip(p, p[1:], strict=False):
            ln = math.dist(a, b)
            d.line([a[0] * f, a[1] * f, b[0] * f, b[1] * f], fill=SILK, width=max(1, round(0.3 * k)))
            for i in range(int(ln / 14)):
                x, y = (a[j] + (b[j] - a[j]) * (i + 0.5) * 14 / ln for j in (0, 1))
                d.rectangle([(x - 3) * f, (y - 3) * f, (x + 3) * f, (y + 3) * f], fill=SILK)
    for x0, y0, x1, y1 in lay.CAUTION:
        w, h = (x1 - x0) * f, (y1 - y0) * f
        a, b = max(w, h), min(w, h)
        t = Image.new("RGB", (round(a), round(b)), LOOK["engine"][0])
        e = ImageDraw.Draw(t)
        e.rectangle([0, 0, a - 1, b - 1], outline=SILK, width=2)
        for x in (b * 0.55, a - b * 0.55):
            triangle(e, x, b * 0.55, b * 0.36, SILK)
        write(t, a / 2, b * 0.3, "CAUTION", b * 0.5, SILK)
        write(t, a / 2, b * 0.73, "HIGH VOLTAGE", b * 0.5, SILK)
        im.paste(t.rotate(90, expand=True) if h > w else t, (round(x0 * f), round(y0 * f)))
    d.rectangle([1320 * f, 393 * f, 1600 * f, 442 * f], fill=(236, 237, 232))
    for i in range(10):
        q = [(1325 + 31 * i) * f, 452 * f, (1354 + 31 * i) * f, 480 * f]
        d.rectangle(q, outline=SILK)
        write(im, (q[0] + q[2]) / 2, (q[1] + q[3]) / 2, str((i + 1) % 10), 2.4 * k, SILK)
    d.polygon(
        [
            (x * f, y * f)
            for x, y in ((1305, 495), (1345, 495), (1345, 486), (1375, 503), (1345, 520), (1345, 511), (1305, 511))
        ],
        fill=SILK,
    )
    for x, y in (
        (1370, 558),
        (1652, 525),
        (1626, 548),
        (1626, 640),
        (1790, 612),
        (1698, 718),
        (62, 722),
        (38, 722),
        (120, 722),
        (152, 722),
        (32, 788),
        (128, 788),
    ):
        d.ellipse([(x - 13) * f, (y - 13) * f, (x + 13) * f, (y + 13) * f], fill=TIN, outline=SILK)
    d.rounded_rectangle([1475 * f, 1 * f, 1476 * f, 2 * f], 1, fill=SILK)


def back(name, k):
    """Solder side, ESTIMATE: mask, tracks and joints under the plugs."""
    mask, track, _, _, seed = LOOK[name]
    w, h, s = lay.SIZE[name]
    im, rng = Image.new("RGB", (round(w * k), round(h * k)), mix(mask, (0, 0, 0), 0.12)), random.Random(990 + seed)
    d = ImageDraw.Draw(im)
    runs(d, w, h, k, mask, track, rng, round(w * h / 60))
    for x0, y0, x1, y1, *_ in lay.PLUGS[name] + lay.CHIPS[name][:1]:
        for i in range(int((x1 - x0) / s / 1.25) + 1):
            for y in (y0, y1):
                x = w - x0 / s - i * 1.25
                d.ellipse([(x - 0.4) * k, (y / s - 0.4) * k, (x + 0.4) * k, (y / s + 0.4) * k], fill=TIN)
    return im


def chip(c, k=11):
    x0, y0, x1, y1, _, _, say = c[0]
    s = c[1]
    w, h = (x1 - x0) / s * k, (y1 - y0) / s * k
    im = Image.new("RGB", (max(8, round(w)), max(8, round(h))), (46, 47, 50))
    d = ImageDraw.Draw(im)
    d.ellipse([w * 0.06, h * 0.06, w * 0.06 + 0.9 * k, h * 0.06 + 0.9 * k], fill=(66, 67, 70))
    turned = im.copy()
    for i, t in enumerate(say):
        write(turned, w / 2, h * (0.3 + 0.2 * i), t, min(1.9 * k, w / max(4, len(t)) * 1.4), (112, 113, 115))
    im = turned.rotate(180) if say else im  # the formatter's memory stands on its head
    d = ImageDraw.Draw(im)
    if (x1 - x0) == 243:  # the formatter's processor: grey carrier with a small bare die window
        d.rectangle([0, 0, w, h], fill=(74, 78, 80), outline=(108, 112, 112), width=3)
        d.rectangle([w * 0.38, h * 0.31, w * 0.62, h * 0.69], fill=(138, 142, 142))
    return im


def code(size, seed):
    """Square code of random dots: it says nothing."""
    rng, n = random.Random(seed), 17
    im = Image.new("RGB", (n, n), (240, 240, 236))
    for i in range(n):
        for j in range(n):
            if i and j and i < n - 1 and j < n - 1 and rng.random() < 0.5:
                im.putpixel((i, j), (24, 24, 26))
    return im.resize((size, size), Image.NEAREST)


def label(w, h, k, lines, qr=0, ink=(30, 30, 34), bg=(238, 238, 234), spec="Nimbus Sans"):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    x = 0
    if qr:
        x = round(h * k * qr)
        im.paste(code(x, len(lines)), (round(0.08 * h * k), round((h * k - x) / 2)))
        x += round(0.1 * h * k)
    for i, s in enumerate(lines):
        if s.startswith("~"):  # print that cannot be read: a grey line, as long as the digit says in tenths
            y, a = h * k * (i + 0.8) / (len(lines) + 0.6), x + 0.06 * w * k
            r = 0.13 * h * k / len(lines)
            ImageDraw.Draw(im).rectangle([a, y - r, a + (w * k - a) * int(s[1:]) / 10, y + r], fill=mix(bg, ink, 0.45))
            continue
        px = min(h * k / (len(lines) + 0.6) * 1.1, (w * k - x) / max(1, len(s)) * 1.35)
        write(im, (x + w * k) / 2, h * k * (i + 0.8) / (len(lines) + 0.6), s, px, ink, 0, spec)
    return im


def ribbon(say, w=24, ln=60, k=8, dark=False):
    """Flat cable with its printing, seen from the front; `ln` runs down."""
    bg, ink = ((34, 35, 38), (150, 150, 150)) if dark else ((236, 237, 236), (70, 72, 78))
    im = Image.new("RGB", (w * k, ln * k), bg)
    d = ImageDraw.Draw(im)
    for x in range(0, w * k, k):
        d.line([x, 0, x, ln * k], fill=mix(bg, ink, 0.1))
    for x in (0.28, 0.72):
        write(im, w * k * x, ln * k / 2, say, 2.3 * k, ink, 90)
    return im


def toner(right, k=9):
    """Dark label of an HP cartridge. Right of the grip: hp mark, "LaserJet", "410X", all grey on black. Left: unread lines."""
    im = Image.new("RGB", (62 * k, 14 * k), (30, 31, 33))
    d, ink = ImageDraw.Draw(im), (120, 122, 126)
    d.rounded_rectangle([0.5 * k, 0.5 * k, 61.5 * k, 13.5 * k], k, outline=(58, 60, 64), width=2)
    if right:
        d.ellipse([2 * k, 2.4 * k, 11 * k, 11.4 * k], fill=ink)
        write(im, 6.5 * k, 6.9 * k, "hp", 7 * k, (30, 31, 33), 0, "Nimbus Sans", True)
        write(im, 20 * k, 7 * k, "LaserJet", 3.2 * k, ink)
        write(im, 36 * k, 7 * k, "410X", 4.6 * k, ink, 0, "Nimbus Sans", True)
        for x in (28, 43):
            d.line([x * k, 3 * k, x * k, 11 * k], fill=(70, 72, 76), width=2)
        d.rectangle([49 * k, 4 * k, 55 * k, 10 * k], fill=(66, 68, 72))
    else:
        for x in (3, 22, 41):
            d.rounded_rectangle([x * k, 2.6 * k, (x + 17) * k, 11.4 * k], k, outline=(74, 76, 80), width=2)
            d.line([(x + 3) * k, 9 * k, (x + 14) * k, 5 * k], fill=(74, 76, 80), width=2)
    return im


def artwork(a):
    pics = {n: board(n) for n in LOOK}
    pics |= {n + "_b": back(n, 3) for n in ("formatter", "engine", "driver", "supply")}
    for n, rows in lay.CHIPS.items():
        for i, c in enumerate(rows):
            pics[f"ic:{n}:{i}"] = chip((c, lay.SIZE[n][2]))
    pics |= {
        "qr": label(13, 13, 14, (), 0.86), "tag": label(18, 8, 14, ("CF379", "~7", "~5"), 0.66), "wifitag": label(26, 22, 12, ("HP PN 0960", "~8", "~9", "~8", "~5")),
        "sumitomo": ribbon("SUMITOMO"), "sumiplain": ribbon("AWM 2896  80C 30V"), "motor": label(22, 12, 8, ("~7", "~8", "~5")), "laser": label(64, 30, 4, ("~5", "~9", "~8", "~6")),
        "belt": label(24, 8, 8, ("~8", "~6")), "yellow": label(25, 9.3, 8, ("~6", "~8"), 0, (90, 80, 20), COLOURS["yellow"]), "tonerleft": toner(False), "tonerright": toner(True),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3000, 4400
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
    im.save(f"{a}/m477_inside.png")
    print("[hq] m477_inside", w, "x", h)
    return {"in": {"xt": {"rects": rects, "patch": patch}}}  # the form that ibm5160_boards.Kit takes
