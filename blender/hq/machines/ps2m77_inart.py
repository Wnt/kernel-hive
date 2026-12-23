"""Printed matter for the inside of the IBM PS/2 Model 77: circuit boards, chips with their leads, sockets seen from
above, labels. One opaque atlas, `ps2_inside.png`, serves every inner part. All of it is drawn from
ps2m77_layout.py; serial numbers and dates of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import ps2m77_layout as lay
from machines.ibm5160_open_art import mix, pack, words

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (208, 212, 198)
# board: solder mask, copper under it, pixels a millimetre, solder side: the same
LOOK = {
    "main": ((62, 66, 38), (112, 106, 66), 8, (66, 92, 44), (112, 134, 76)),
    "riser": ((22, 70, 52), (58, 116, 84), 7.5, (24, 74, 54), (64, 122, 88)),
    "xga": ((40, 74, 42), (92, 118, 70), 7.5, (42, 78, 44), (92, 122, 74)),
}
COLOURS = {
    **PATCHES, "zinc": (150, 155, 158), "zincdark": (112, 117, 121), "hole": (16, 17, 18), "tan": (200, 156, 66), "smdtan": (168, 134, 100), "smdblack": (30, 30, 32), "smdblue": (74, 78, 140),
    "ptc": (206, 158, 40), "sip": (168, 84, 46), "mca": (112, 76, 52), "mcadark": (62, 40, 28), "header": (214, 204, 172), "headin": (150, 142, 116), "cream": (206, 200, 182), "creamdark": (164, 158, 142),
    "osc": (40, 40, 43), "alu": (200, 200, 196), "elco": (52, 58, 118), "elcotop": (190, 192, 190), "cansilver": (190, 190, 184), "extblue": (32, 104, 196), "extdark": (22, 76, 150),
    "ribbon": (156, 158, 156), "ribblue": (40, 96, 190), "conblue": (34, 80, 176), "tape": (212, 200, 112), "nylon": (222, 220, 208), "wred": (190, 34, 30), "wblue": (34, 110, 190), "wyellow": (222, 186, 60),
    "worange": (206, 110, 50), "wwhite": (208, 204, 190), "wblack": (26, 26, 28), "sleeve": (24, 24, 26), "goldfin": (196, 146, 84), "goldfoot": (150, 106, 58), "ceramic": (92, 86, 96), "fdgrey": (138, 146, 142),
    "fdblack": (34, 35, 36), "hddblack": (38, 40, 44), "cast": (150, 152, 150), "pcbmain": (74, 78, 44), "pcbriser": (26, 72, 52), "pcbxga": (46, 78, 46), "pcbram": (30, 92, 58), "cone": (30, 29, 28),
    "sinkcream": (212, 200, 162), "tin": (196, 198, 194), "handle": (28, 112, 196), "coin": (196, 198, 198), "white": (224, 224, 218),
}  # fmt: skip
BODY = {
    "chip": (50, 50, 52),
    "label": (46, 46, 48),
    "osc": (40, 40, 43),
    "tan": (202, 158, 68),
    "metal": (204, 203, 200),
}


def leads(c):
    """Middles of the leads round one chip: (a, h, side), side = (-1 or 1, 0) left or right, (0, -1 or 1) below or above."""
    for i in range(c["n"][0]):
        y = (i - (c["n"][0] - 1) / 2) * c["pitch"]
        for s in (-1, 1):
            yield s * (c["w"] / 2 + c["lead"] / 2), y, (s, 0)
    for i in range(c["n"][1]):
        x = (i - (c["n"][1] - 1) / 2) * c["pitch"]
        for s in (-1, 1):
            yield x, s * (c["d"] / 2 + c["lead"] / 2), (0, s)


def chip(c, base):
    """A chip from above with its leads on the board round it."""
    k, g = 13 if c["w"] > 20 else 16, c["lead"]
    w, d = c["w"] + 2 * g, c["d"] + 2 * g
    im = Image.new("RGB", (round(w * k), round(d * k)), base)
    q, half = ImageDraw.Draw(im), c["pitch"] * 0.27
    for a, h, (sx, sy) in leads(c):
        x, y = (w / 2 + a) * k, (d / 2 - h) * k
        u, v = (g / 2, half) if sx else (half, g / 2)
        q.rectangle((x - u * k, y - v * k, x + u * k, y + v * k), fill=(196, 198, 192))
        u, v = (g * 0.16, half) if sx else (half, g * 0.16)  # the dark knee of the lead
        q.rectangle((x - u * k, y - v * k, x + u * k, y + v * k), fill=(142, 144, 140))
    body = BODY[c["kind"]]
    x0, y0, x1, y1 = g * k, g * k, (w - g) * k, (d - g) * k
    q.rectangle((x0, y0, x1, y1), fill=body)
    q.rectangle((x0, y0, x1, y1), outline=mix(body, (0, 0, 0), 0.3), width=2)
    big = min(c["w"], c["d"]) > 9
    r = (0.8 if big else 0.4) * k
    if c["kind"] == "chip":
        m = (2.4 if big else 0.9) * k
        q.ellipse((x0 + m - r, y0 + m - r, x0 + m + r, y0 + m + r), fill=mix(body, (0, 0, 0), 0.45))
        if c["n"][1] > 30:  # ejector marks
            for x, y in ((x1 - 4 * k, y0 + 4 * k), (x0 + 4 * k, y1 - 4 * k)):
                q.ellipse(
                    (x - 1.6 * k, y - 1.6 * k, x + 1.6 * k, y + 1.6 * k), outline=mix(body, (0, 0, 0), 0.25), width=2
                )
    if c["kind"] == "label":
        q.rectangle((x0 + 1.2 * k, y0 + 1.6 * k, x1 - 1.2 * k, y1 - 1.6 * k), fill=(226, 226, 220))
    if c["top"]:
        rows, dark = c["top"].split("/"), c["kind"] in ("label", "tan")
        across, along = (c["w"], c["d"]) if c["turn"] % 180 else (c["d"], c["w"])
        size = min(
            across * 0.66 / len(rows) / 1.25,
            along * (0.5 if c["kind"] == "label" else 0.74) * 1.75 / max(map(len, rows)),
            2.4,
        )
        cx, cy = im.width / 2, im.height / 2
        for i, s in enumerate(rows):
            t = art.text(s, "Nimbus Sans", size * k * 1.15, (60, 60, 64) if dark else (168, 170, 168), 1).rotate(
                c["turn"], expand=True
            )
            o = (i - (len(rows) - 1) / 2) * size * 1.35 * k
            f = math.radians(c["turn"])  # next line: down as seen along the print
            im.paste(t, (round(cx + o * math.sin(f) - t.width / 2), round(cy + o * math.cos(f) - t.height / 2)), t)
    return im


def weave(d, rng, w, h, k, base, copper, up, n):
    """Long thin inner tracks that show through the mask, most of them in one direction."""
    for _ in range(n):
        tint, a = mix(base, copper, rng.uniform(0.08, 0.4)), rng.uniform(1, w if up else h)
        b = rng.uniform(0, h if up else w)
        e = b + rng.uniform(12, 90)
        for i in range(rng.choice((1, 3, 6, 9))):
            q = (a + 0.62 * i) * k
            line = (q, b * k, q, e * k) if up else (b * k, q, e * k, q)
            d.line(line, fill=tint, width=2)


def board(b, back=False):
    front, copper, k, rear, rcopper = LOOK[b.name]
    base, tone = (rear, rcopper) if back else (front, copper)
    W, H = round(b.w * k), round(b.h * k)
    im = Image.new("RGB", (W, H), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    area = b.w * b.h
    weave(d, rng, b.w, b.h, k, base, tone, b.name != "riser", int(area / 45))
    P = lambda x, y: (x * k, (b.h - y) * k)  # noqa: E731

    def via(x, y, r=0.38, ink=(176, 178, 164)):
        x, y = P(x, y)
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=ink)

    spots = []
    for c in b.chips:  # from every lead a short track to a plated hole
        g = c["lead"]
        for i, (x, y, (sx, sy)) in enumerate(leads(c)):
            fine = c["pitch"] < 0.8
            if fine and i % 4 > 1 and c["n"][1]:
                continue
            o = rng.choice((1.5, 2.6, 3.7) if fine else (1.3, 2.4))
            x0, y0 = c["a"] + x + sx * g / 2, c["h"] + y + sy * g / 2
            x1, y1 = (
                x0 + sx * o + (0 if sx else rng.choice((-0.4, 0, 0.4))),
                y0 + sy * o + (0 if sy else rng.choice((-0.4, 0, 0.4))),
            )
            if 1 < x1 < b.w - 1 and 1 < y1 < b.h - 1:
                if not back:
                    d.line((*P(x0, y0), *P(x1, y1)), fill=mix(base, tone, 0.9), width=2)
                spots.append((x1, y1))
    for x, y in rng.sample(spots, len(spots) // 2):  # runs on to another hole nearby
        near = [q for q in rng.sample(spots, 40) if 5 < abs(q[0] - x) + abs(q[1] - y) < 60]
        if near:
            u, v = near[0]
            c = min(abs(u - x), abs(v - y))
            sx, sy = (1 if u > x else -1), (1 if v > y else -1)
            pts = (
                [(x, y), (x, v - sy * c), (x + sx * c, v), (u, v)]
                if rng.random() < 0.6
                else [(x, y), (u - sx * c, y), (u, y + sy * c), (u, v)]
            )
            d.line([P(*q) for q in pts], fill=mix(base, tone, rng.uniform(0.35, 0.95)), width=2)
    for x, y in spots:
        via(x, y)
    for _ in range(int(area / 55)):
        via(rng.uniform(3, b.w - 3), rng.uniform(3, b.h - 3), 0.33)
    for x, y in through(b):
        via(x, y, 0.62 if back else 0.7, (198, 200, 194))
    for x, y, r in b.holes:
        via(x, y, r + 0.9, (186, 186, 176))
        via(x, y, r, (14, 14, 14))
    if back and b.name == "riser":
        riser_back(d, P, b, rng)
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for c in b.chips:
        w, h = c["w"] / 2 + c["lead"], c["d"] / 2 + c["lead"]
        if c["ref"]:
            words(im, k, b.h, c["a"] + (0 if c["n"][1] or c["w"] > 6 else 0.6), c["h"] + h + 1.4, c["ref"], 1.7, SILK)
        if c["n"][0] and not c["n"][1]:
            x, y = P(c["a"] - w - 0.6, c["h"] + h - 0.4)
            d.line((x - 4, y, x + 4, y), fill=SILK, width=2)
            d.line((x, y - 4, x, y + 4), fill=SILK, width=2)
        if c["kind"] == "osc":
            x0, y0 = P(c["a"] - w - 1.2, c["h"] + h + 0.6)
            x1, y1 = P(c["a"] + w + 1.2, c["h"] - h - 0.6)
            d.rounded_rectangle((x0, y0, x1, y1), 16, outline=SILK, width=3)
        if c["n"][1] and c["w"] > 14:
            for sx in (-1, 1):
                for sy in (-1, 1):  # orange corner marks of the big chips
                    x, y = P(c["a"] + sx * w, c["h"] + sy * h)
                    d.rectangle((x - 7, y - 7, x + 7, y + 7), fill=(128, 74, 40))
    if b.name == "main":
        plain_places(im, d, k, b)
    if b.name == "riser":
        for i in range(60):
            x, y = P(26 + 2.0 * i, 0.2)
            d.line((x, y - rng.uniform(9, 90) * k, x, y), fill=mix(base, tone, 0.8), width=3)
    for x, y, s, size, turn in b.text:
        words(im, k, b.h, x, y, s, size, SILK, turn)
    return im


def riser_back(d, P, b, rng):
    """Broad ground tracks and the rows of small parts on the solder side of the riser."""
    olive = (104, 110, 44)
    for a0, h0, a1, h1 in (
        (1, 2, 5, 96),
        (158, 2, 163, 96),
        (28, 83, 31, 24),
        (31, 82, 74, 84),
        (31, 61, 74, 63),
        (15, 41, 74, 44),
        (15, 21, 74, 23),
    ):
        x0, y0 = P(a0, max(h0, h1))
        x1, y1 = P(a1, min(h0, h1))
        d.rectangle((x0, y0, x1, y1), fill=olive)
    for h, n in ((79.5, 12), (77, 12), (58.5, 4), (56.5, 4), (40, 14), (37.5, 14), (35, 12), (19, 7), (16.5, 8)):
        for i in range(n):
            x, y = P(36 + (118 / n) * (i + rng.uniform(0.2, 0.6)), h)
            d.rectangle((x - 15, y - 7, x + 15, y + 7), fill=(196, 198, 194))
            d.rectangle((x - 9, y - 7, x + 9, y + 7), fill=rng.choice(((34, 34, 36), (34, 34, 36), (150, 118, 84))))


def plain_places(im, d, k, b):
    """Printed places without a part: the second processor U48, OS4, J20, J21; outlines and the part number strip."""
    P = lambda x, y: ((x - lay.X0) * lay.PX * k, (b.h - (lay.Y1 - y) * lay.PY) * k)  # noqa: E731
    pad = (172, 172, 160)
    for i in range(49):
        y, x = 776 + 217 * i / 48, 1328 + 232 * i / 48
        for u in (1295, 1572):
            d.rectangle((*P(u, y - 1.4), *P(u + 21, y + 1.4)), fill=pad)
        for v in (743, 1004):
            d.rectangle((*P(x - 1.5, v), *P(x + 1.5, v + 21)), fill=pad)
    for u in (1303, 1580):
        for v in (753, 1014):
            d.rectangle((*P(u - 6, v - 6), *P(u + 6, v + 6)), fill=(128, 74, 40))
    d.rounded_rectangle((*P(1383, 1157), *P(1482, 1252)), 16, outline=SILK, width=3)
    for u, v in ((1408, 1180), (1452, 1180), (1408, 1228), (1452, 1228)):
        d.rectangle((*P(u - 9, v - 9), *P(u + 9, v + 9)), fill=pad)
    d.rectangle((*P(385, 1508), *P(484, 1562)), outline=SILK, width=3)
    d.rectangle((*P(552, 1488), *P(592, 1560)), outline=SILK, width=3)
    d.rectangle((*P(1655, 612), *P(2010, 938)), outline=SILK, width=3)
    d.rectangle((*P(2140, 1246), *P(2196, 1490)), outline=SILK, width=3)
    d.rectangle((*P(2155, 1262), *P(2186, 1462)), fill=(196, 184, 140))
    d.rectangle((*P(386, 1572), *P(655, 1604)), fill=(206, 208, 206))
    words(im, k, b.h, *lay.mm(520, 1588), "39G6086 IBM FRU", 2.5, (120, 120, 122))


def through(b):
    """Joints of the parts whose legs go through the board, for both sides."""
    out = []
    if b.name == "main":
        for x in lay.SIMMS.values():
            out += [
                (lay.mm(x + s * 10, 1046)[0], lay.mm(0, 1046)[1] + (i - 35.5) * 1.27)
                for i in range(72)
                for s in (-1, 1)
                if (i + (s > 0)) % 2
            ]
        a, h = lay.mm(*lay.CPU)
        out += [
            (a + (i - 8) * 2.54, h + (j - 8) * 2.54)
            for i in range(17)
            for j in range(17)
            if min(i, j, 16 - i, 16 - j) < 3
        ]
        x, y0, y1 = lay.MCA
        out += [
            (lay.mm(x + s, 0)[0], lay.mm(0, y0 + 34)[1] - i * 1.27)
            for i in range(104)
            for s in (-18, -7, 7, 18)
            if (i + (abs(s) > 9)) % 2
        ]
        for (x, y), n, p in ((lay.SCSI, 25, 2.54), (lay.FLOPPY, 20, 2.54)):
            a, h = lay.mm(x, y)
            out += [(a + (i - (n - 1) / 2) * p, h + s * 1.27) for i in range(n) for s in (-1, 1)]
        a, h = lay.mm(*lay.POWER["J19"])
        out += [(a + s * 1.27, h + (i - 2.5) * 2.54) for i in range(6) for s in (-1, 1)]
        a, h = lay.mm(*lay.POWER["P2"])
        out += [(a + (i - 3) * 2.54, h) for i in range(7)]
        a, h = lay.mm(*lay.POWER["P1"])
        out += [(a + s * 3, h + (i - 1.5) * 7) for i in range(4) for s in (-1, 1)]
        for x, n in ((568, 25), (932, 9), (1206, 9)):
            a, h = lay.mm(x, 172)
            out += [(a + (i - (n - 1) / 2) * 1.385, h + 2.8 * (i % 2)) for i in range(n)]
        a, h = lay.mm(1886, 188)
        out += [(a + (i - 24.5) * 1.0, h + 1.9 * (i % 2)) for i in range(50)]
        out += [lay.mm(x + 24 * i, y) for x, y in ((399, 1522), (399, 1548)) for i in range(4)]
        out += [lay.mm(572, 1505 + 20 * i) for i in range(3)]
    elif b.name == "riser":
        for y0, y1, x0, x1 in lay.RISER_SLOTS:
            n = int((x1 - x0) / 7.9 / 1.27) - 6
            h = lay.rmm(0, (y0 + y1) / 2)[1]
            out += [
                (lay.rmm(x0, 0)[0] + 5 + 1.27 * i, h + s)
                for i in range(n)
                for s in (-3.2, -1.3, 1.3, 3.2)
                if (i + (abs(s) > 2)) % 2
            ]
    else:
        out += [(157 + 1.27 * i, h + 1.27 * (i % 2)) for h in lay.ZIPS for i in range(28)]
        a, h = 179.5, 18.5
        out += [(a + (i - 4) * 2.0, h + s * 9) for i in range(9) for s in (-1, 1)]
    return out


# --- sockets, modules and drives seen from above --------------------------------------------


def edge_socket(length, wide, pitch, keys, body, dark, metal, k=9, gap=2.0):
    """A card socket from above, lying along the picture: two rows of contacts beside a slot, plain where the keys are."""
    im = Image.new("RGB", (round(length * k), round(wide * k)), body)
    d, n = ImageDraw.Draw(im), int((length - 8) / pitch)
    d.rectangle((3.4 * k, wide * 0.36 * k, (length - 3.4) * k, wide * 0.64 * k), fill=dark)
    for i in range(n):
        x = 4 + pitch * (i + 0.5) + (length - 8 - n * pitch) / 2
        if any(abs(x - q) < gap for q in keys):
            d.rectangle(((x - pitch / 2) * k, wide * 0.36 * k, (x + pitch / 2) * k, wide * 0.64 * k), fill=body)
            continue
        for y0, y1 in ((0.12, 0.33), (0.67, 0.88)):
            d.rectangle(((x - pitch * 0.32) * k, wide * y0 * k, (x + pitch * 0.32) * k, wide * y1 * k), fill=dark)
            m = (y0 + y1) / 2
            d.rectangle(
                ((x - pitch * 0.2) * k, wide * (m - 0.05) * k, (x + pitch * 0.2) * k, wide * (m + 0.05) * k), fill=metal
            )
    return im


def pga(k=9, n=17):
    """Processor socket: three rings of holes, the corner of pin 1 cut off inside."""
    w = 44.6
    im = Image.new("RGB", (round(w * k),) * 2, (40, 41, 42))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < 3:
                x, y = (w / 2 + (i - 8) * 2.54) * k, (w / 2 + (j - 8) * 2.54) * k
                d.ellipse((x - 0.85 * k, y - 0.85 * k, x + 0.85 * k, y + 0.85 * k), fill=(168, 156, 118))
                d.ellipse((x - 0.45 * k, y - 0.45 * k, x + 0.45 * k, y + 0.45 * k), fill=(12, 12, 12))
    return im


def cpu(k=12, w=44.6):
    im = Image.new("RGB", (round(w * k),) * 2, (92, 86, 96))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, im.width - 6, im.height - 6), outline=(76, 70, 80), width=2)
    d.polygon([(im.width - 6, 6), (im.width - 34, 6), (im.width - 6, 34)], fill=(196, 160, 84))
    for y, s, px in ((0.3, "intel", 5.0), (0.52, "i486 DX2", 5.6), (0.72, "A80486DX2-66", 3.2)):
        t = art.text(s, "Nimbus Sans:bold" if y < 0.6 else "Nimbus Sans", px * k, (214, 212, 214), 1)
        im.paste(t, (round(im.width / 2 - t.width / 2), round(im.height * y - t.height / 2)), t)
    return im


def simm(back=False, k=8, w=108.0, h=25.4):
    im = Image.new("RGB", (round(w * k), round(h * k)), (30, 92, 58))
    d, rng = ImageDraw.Draw(im), random.Random(77 + back)
    weave(d, rng, w, h, k, (30, 92, 58), (70, 146, 100), False, 60)
    for i in range(72):
        x = (w / 2 + (i - 35.5) * 1.27 + (1.6 if i > 35 else -1.6)) * k
        d.rectangle((x - 0.45 * k, (h - 3.4) * k, x + 0.45 * k, h * k), fill=(206, 170, 88))
    for x in (3.4, w - 3.4):
        d.ellipse(((x - 1.6) * k, (h - 11.8) * k, (x + 1.6) * k, (h - 8.6) * k), fill=(12, 12, 12))
    return im


def fd_label(k=9, w=62, h=20):
    """Maker's label on the diskette drive, without its serial number."""
    im = Image.new("RGB", (w * k, h * k), (222, 224, 220))
    d, ink = ImageDraw.Draw(im), (60, 62, 66)
    d.text((2 * k, 2 * k), "2.88 MB DISKETTE DRIVE", font=art.font("Nimbus Sans:bold", 3.2 * k), fill=ink)
    d.text((2 * k, 7 * k), "+5V", font=art.font("Nimbus Sans", 2.6 * k), fill=ink)
    d.line((2 * k, 11.5 * k, 60 * k, 11.5 * k), fill=ink, width=2)
    return im


def hdd_label(k=9, w=70, h=44):
    im = Image.new("RGB", (w * k, h * k), (206, 208, 206))
    d, ink = ImageDraw.Draw(im), (44, 46, 50)
    for y, s, px, spec in ((3, "IBM", 6.0, "Nimbus Sans:bold"), (12, "MODEL: WDS-3200", 3.4, "Nimbus Sans"), (17, "CAPACITY: 200 MB", 3.4, "Nimbus Sans"), (24, "MADE IN THAILAND", 3.0, "Nimbus Sans"), (32, "WARRANTY VOID IF THIS", 2.6, "Nimbus Sans"), (36, "LABEL IS REMOVED OR BROKEN", 2.6, "Nimbus Sans")):  # fmt: skip
        d.text((3 * k, y * k), s, font=art.font(spec, px * k), fill=ink)
    return im


def danger(k=9, w=78, h=66):
    """Yellow warning on the power supply, wording from the video frame of a Model 77."""
    im = Image.new("RGB", (w * k, h * k), (244, 196, 20))
    d, ink = ImageDraw.Draw(im), (46, 38, 14)
    d.rectangle((9 * k, 4 * k, 69 * k, 17 * k), outline=ink, width=5)
    d.polygon([(13 * k, 14.6 * k), (18.5 * k, 5.8 * k), (24 * k, 14.6 * k)], outline=ink, width=4)
    d.text((18.5 * k, 11.8 * k), "!", font=art.font("Nimbus Sans:bold", 5 * k), fill=ink, anchor="mm")
    d.text((46 * k, 10.6 * k), "DANGER", font=art.font("Nimbus Sans", 8.4 * k), fill=ink, anchor="mm")
    rows = ("HAZARDOUS VOLTAGE INSIDE. DO NOT OPEN.", "GEFÄHRLICHE SPANNUNG. ABDECKUNG NICHT ÖFFNEN.", "TENSION DANGEREUSE À L'INTÉRIEUR. NE PAS OUVRIR.",
            "VOLTAJE PELIGROSO EN EL INTERIOR. NO ABRA.", "TENSIONE PERICOLOSA ALL'INTERNO. NON APRIRE.", "FARLIG ELEKTRISK SPÆNDING INDENI. LUK IKKE OP.",
            "GEVAARLIJK VOLTAGE. NIET OPENMAKEN.", "SISÄPUOLELLA VAARALLINEN JÄNNITE. ÄLÄ AVAA.", "FARLIG SPENNING. MÅ IKKE ÅPNES.", "VOLTAGEM PERIGOSA NO INTERIOR. NÃO ABRA.",
            "FARLIG SPÄNNING INUTI. ÖPPNAS EJ.")  # fmt: skip
    for i, s in enumerate(rows):
        d.text((4 * k, (20 + 4.05 * i) * k), s, font=art.font("Nimbus Sans", 2.4 * k), fill=ink)
    return im


def rating(k=8, w=84, h=52):
    """White rating plate on the outer side of the supply."""
    im = Image.new("RGB", (w * k, h * k), (224, 225, 220))
    d, ink = ImageDraw.Draw(im), (40, 42, 46)
    for y, s, px in (
        (3, "IBM", 6.5),
        (12, "P/N 92F0058", 3.6),
        (18, "INPUT 100-125 V~  4.8 A", 3.4),
        (23, "200-240 V~  2.4 A   50/60 Hz", 3.4),
        (29, "197 W MAX", 3.4),
    ):
        d.text((4 * k, y * k), s, font=art.font("Nimbus Sans:bold" if px > 5 else "Nimbus Sans", px * k), fill=ink)
    d.line((4 * k, 36 * k, 80 * k, 36 * k), fill=ink, width=2)
    return im


def ribbon(n):
    im = Image.new("RGB", (16, n * 9), (158, 160, 160))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 9, 16, i * 9), fill=(112, 114, 116), width=2)
        d.line((0, i * 9 + 5, 16, i * 9 + 5), fill=(190, 192, 192), width=2)
    d.rectangle((0, 0, 16, 9), fill=(52, 118, 204))
    return im


def line(s, w, h, ink, bg, k=8, size=None, spec="Nimbus Sans", turn=0):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    t = art.text(s, spec, (size or h * 0.8) * k, ink, 1)
    if turn:
        t = t.rotate(turn, expand=True)
    im.paste(t, (round(im.width / 2 - t.width / 2), round(im.height / 2 - t.height / 2)), t)
    return im


def key(c):
    """Atlas name of a chip: equal chips share one picture."""
    return "ic:{kind}:{top}:{w:.1f}:{d:.1f}:{n}:{turn}".format(**c)


def artwork(a):
    boards = {"main": lay.planar(), "riser": lay.riser(), "xga": lay.xga()}
    pics = {}
    for n, b in boards.items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
        for c in b.chips:
            pics.setdefault(key(c), chip(c, LOOK[n][0]))
    for n, f in (("main", 0.55), ("riser", 0.7), ("xga", 0.6)):  # solder sides are seen from farther away
        pics[n + "_b"] = pics[n + "_b"].resize([round(v * f) for v in pics[n].size], Image.LANCZOS)
    c = dict(
        ref="",
        a=0,
        h=0,
        w=11.4,
        d=13.9,
        n=(9, 7),
        top="39G3299/IBM",
        lead=0.7,
        high=3.3,
        kind="label",
        turn=-90,
        pitch=1.27,
    )
    pics["bios"] = chip(c, (34, 34, 36))
    c |= dict(top="IBM/87F4774", turn=180, w=13.9, d=13.9, n=(9, 9))
    pics["xgarom"] = chip(c, (62, 48, 40))
    ln = lay.PY * (lay.SIMM_Y[1] - lay.SIMM_Y[0])
    x, y0, y1 = lay.MCA
    pics |= {
        "simmsock": edge_socket(ln - 14, 7.6, 1.27, [(ln - 14) / 2], (32, 33, 35), (10, 10, 11), (190, 164, 98)),
        "mca13": edge_socket((y1 - y0) * lay.PY, 8.8, 1.27, [(505 - y0) * lay.PY, (962 - y0) * lay.PY], (112, 76, 52), (30, 20, 14), (188, 158, 92), gap=0.65),
        "pga": pga(), "cpu": cpu(), "simm": simm(), "simm_b": simm(True),
        "fdlabel": fd_label(), "hddlabel": hdd_label(), "danger": danger(), "rating": rating(), "ribbon50": ribbon(50), "ribbon34": ribbon(34),
        "xga2": line("XGA-2", 20, 6, (14, 44, 92), COLOURS["extblue"], turn=180, size=4.4),
        "fdfru": line("IBM FRU PN", 44, 9, (70, 72, 76), (214, 216, 212), size=3.4),
    }  # fmt: skip
    for _, _, x0, x1 in lay.RISER_SLOTS:  # the key in the middle, and that of the 32-bit part
        ln = (x1 - x0) / 7.9
        pics[f"mca{round(ln)}"] = edge_socket(
            ln,
            8.4,
            1.27,
            [(918 - x0) / 7.9, *([16.4] if ln > 120 else [])],
            (112, 76, 52),
            (30, 20, 14),
            (188, 158, 92),
            gap=0.65,
        )
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 5600
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [(x + 1) / w, 1 - (y + p.height - 1) / h, (x + p.width - 1) / w, 1 - (y + 1) / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/ps2_inside.png")
    print("[hq] ps2_inside", w, h, len(pics))
    return {"ps2in": {"rects": rects, "patch": patch}}
