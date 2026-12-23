"""Drawn boards, chip tops, labels and metal inside the GT40 (art stage, no Blender).

Places come from gt40_layout.py, the photos were only looked at.  `gt40_inside.png`: every circuit board, chip tops,
labels and flat colours for bits.Kit; `gt40_shine.png`: which of them are bare metal; `gt40_chrome.png`: yellow-chromated sheet.
"""

import random

import art
import bits
from inside_art import EXTRA as COMMON
from inside_art import Board, mix, sheet, tight, zinc
from machines import gt40_layout as lay

K = 3.6  # pixels a millimetre
LAMINATE, TRACK, GOLD = (74, 84, 68), (150, 158, 146), (198, 160, 84)
GREEN = (58, 92, 66)  # the regulator board of the H740
SIZE = (4096, 4096)

EXTRA = {
    "res": (150, 112, 78), "res2": (112, 76, 52), "diode": (170, 70, 46), "tantal": (178, 152, 96), "can": (190, 190, 186), "small": (34, 34, 36),
    "adjust": (206, 208, 206), "pot": (52, 84, 140), "switch": (150, 38, 34), "former": (44, 44, 48), "delay": (38, 38, 42), "cover": (150, 152, 150),
    "dac": (28, 28, 30), "rail": (172, 174, 168), "lever": (178, 178, 170), "clip": (158, 160, 156), "guide": (222, 220, 210), "magenta": (138, 50, 84),
    "hgreen": (66, 104, 74), "hgrey": (136, 138, 136), "block": (34, 36, 42), "wrap": (196, 164, 92), "capgreen": (52, 116, 84), "sinkblack": (30, 31, 34),
    "to3": (172, 174, 170), "bright": (176, 180, 180), "cloth": (176, 176, 170), "kraft": (178, 146, 96), "core": (58, 54, 52), "sleeve": (44, 92, 158), "laminate": LAMINATE,
    "lamgreen": GREEN, "bulb": (74, 80, 82), "shield": (26, 27, 29), "yoke": (150, 96, 56), "hvbox": (32, 31, 32), "nylon": (226, 224, 214), "wgrey": (164, 164, 160),
    "wwhite": (222, 220, 212), "worange": (214, 108, 44), "wviolet": (104, 70, 134), "frame": (24, 25, 28), "rom": (208, 204, 196), "cone": (40, 38, 36),
    "magnet": (150, 152, 150), "keyframe": (30, 31, 33), "stem": (56, 57, 60),
}  # fmt: skip


# bare metal: (roughness, metalness)
METAL = {"bright": (0.34, 0.8), "to3": (0.36, 0.75), "can": (0.32, 0.75), "solder": (0.35, 0.7), "adjust": (0.35, 0.7), "brass": (0.35, 0.8),
         "wrap": (0.35, 0.7), "gold": (0.32, 0.8), "crystal": (0.35, 0.75), "rail": (0.42, 0.5), "clip": (0.4, 0.6)}  # fmt: skip


def greek(d, x, y, w, n, px, ink, seed):
    """Print too small to read in any photo: grey dashes in the place of the words."""
    r = random.Random(seed)
    for i in range(n):
        q, end = x, x + w * r.uniform(0.6, 1)
        while q < end:
            u = min(px * r.uniform(1.2, 3.6), end - q)
            d.rectangle((q, y + i * px * 1.45, q + u, y + i * px * 1.45 + px * 0.55), fill=ink)
            q += u + px * 0.6


def dip_top(pins, seed, bg):
    """Chip top, read along the pins."""
    k, wide = 7, 13.6 if pins >= 24 else 6.4
    w, h = round((pins / 2 * 2.54 + 0.8) * k), round(wide * k)
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=mix(bg, (255, 255, 255), 0.12), width=1)
    d.pieslice((-k, h / 2 - k, k, h / 2 + k), -90, 90, fill=mix(bg, (0, 0, 0), 0.55))
    ink = mix(bg, (210, 210, 204), 0.6)
    greek(d, w * 0.2, h / 2 - 1.4 * k, w * 0.6, 2, 1.5 * k, ink, seed)
    return im.rotate(90, expand=True)


def leg_strip(pins, bg):
    """A row of tinned legs seen from the side, on the colour of the board."""
    k = 6
    w = round((pins / 2 * 2.54 + 0.8) * k)
    im = art.Image.new("RGB", (w, 3 * k), mix(bg, (0, 0, 0), 0.45))
    d = art.ImageDraw.Draw(im)
    for i in range(pins // 2):
        x = w / 2 + (i - (pins / 2 - 1) / 2) * 2.54 * k
        d.rectangle((x - 0.72 * k, k * 1.5, x + 0.72 * k, 3 * k), fill=(186, 188, 182))
        d.rectangle((x - 0.36 * k, 0, x + 0.36 * k, k * 1.5), fill=(170, 172, 166))
    return im


def dac_top():
    """The two converters in the middle of the A320: white label with "dec dac" on black and two small tables."""
    k = 8
    im, d = sheet(64.4, 94, k, (28, 28, 30))
    d.rectangle((4 * k, 4 * k, 60.4 * k, 90 * k), fill=(226, 226, 218))
    ink = (40, 40, 42)
    greek(d, 7 * k, 11 * k, 18 * k, 11, 1.7 * k, ink, 5)
    greek(d, 41 * k, 58 * k, 16 * k, 13, 1.7 * k, ink, 6)
    d.rectangle((7 * k, 36 * k, 57.4 * k, 54 * k), fill=(24, 24, 26))
    d.rectangle((8.4 * k, 37.6 * k, 56 * k, 51 * k), outline=(226, 226, 218), width=round(0.7 * k))
    t = tight("dec dac", 11 * k, (232, 232, 226), "Helvetica:bold", 42 * k)
    im.paste(t, (round(32.2 * k - t.width / 2), round(44.2 * k - t.height / 2)), t)
    return im


def core_cover():
    im, d = sheet(188, 129, 3, (150, 152, 150))
    for x in (6, 65, 123, 182):
        for y in (6, 64.5, 123):
            if y == 64.5 and x in (65, 123):
                continue
            d.ellipse(((x - 3) * 3, (y - 3) * 3, (x + 3) * 3, (y + 3) * 3), fill=(206, 208, 204), outline=(70, 72, 72))
            d.line(((x - 2) * 3, y * 3, (x + 2) * 3, y * 3), fill=(60, 60, 60), width=2)
    return im


def rail_label():
    """Paper label on the rail of the backplane: a table of ten boxes, empty here because it cannot be read."""
    im, d = sheet(146, 21, 6, (226, 224, 214))
    d.rectangle((52 * 6, 5 * 6, 118 * 6, 14 * 6), outline=(60, 60, 60), width=2)
    d.line((52 * 6, 9.5 * 6, 118 * 6, 9.5 * 6), fill=(60, 60, 60), width=2)
    for i in range(1, 9):
        d.line(((52 + i * 7.33) * 6, 9.5 * 6, (52 + i * 7.33) * 6, 14 * 6), fill=(60, 60, 60), width=1)
    return im


def wrap_field():
    """Wire-wrap side of the backplane, one contact row of nine slots: gold posts on black blocks."""
    k = 5
    im, d = sheet(66.4, 122, k, (30, 31, 35))
    for s in range(9):
        for r in range(2):
            for i in range(18):
                x, y = 4.8 + i * 3.34, 10 + s * 12.7 + r * 3.8
                d.rectangle(((x - 0.55) * k, (y - 0.55) * k, (x + 0.55) * k, (y + 0.55) * k), fill=(206, 172, 96))
        d.line((0, (5.2 + s * 12.7) * k, 66.4 * k, (5.2 + s * 12.7) * k), fill=(16, 16, 18), width=2)
    return im


def slot_field():
    """Contact side of the same block: nine slots."""
    k = 5
    im, d = sheet(66.4, 122, k, (36, 38, 44))
    for s in range(9):
        y = 11.6 + s * 12.7
        d.rectangle((3.4 * k, (y - 1.3) * k, 63 * k, (y + 1.3) * k), fill=(8, 8, 9))
        for i in range(18):
            x = 4.8 + i * 3.34
            d.rectangle(((x - 0.6) * k, (y - 1.2) * k, (x + 0.6) * k, (y - 0.2) * k), fill=(176, 146, 80))
    return im


def fins(n, light, dark):
    im, d = sheet(100, 40, 4, light)
    for i in range(n):
        x = (i + 0.5) * 400 / n
        d.rectangle((x - 100 / n, 0, x + 100 / n, 160), fill=dark)
    return im


def winding(c, seed=1):
    r = random.Random(seed)
    im, d = sheet(60, 40, 5, c)
    for i in range(60):
        d.line((0, i * 3.4, 300, i * 3.4 + r.uniform(-1, 1)), fill=mix(c, (0, 0, 0), r.uniform(0.05, 0.3)), width=1)
    return im


def grille(w, h, pitch, hole, bg, ink):
    im, d = sheet(w, h, 6, bg)
    y, j = pitch / 2, 0
    while y < h:
        x = pitch / 2 + (pitch / 2 if j % 2 else 0)
        while x < w:
            d.ellipse(((x - hole / 2) * 6, (y - hole / 2) * 6, (x + hole / 2) * 6, (y + hole / 2) * 6), fill=ink)
            x += pitch
        y, j = y + pitch * 0.866, j + 1
    return im


# --- boards ----------------------------------------------------------------------------------------------------------


def pads(b, x, y, pins, up, wide):
    for i in range(pins // 2):
        t = (i - (pins / 2 - 1) / 2) * 2.54
        for s in (-1, 1):
            b.dot(*((x + s * wide / 2, y + t) if up else (x + t, y + s * wide / 2)), 0.85, TRACK)


def fingers(b, w, h, rows):
    """Gold contacts, 18 to a row, with the notch between two rows."""
    y = -h / 2 + lay.FINGER / 2
    for r in range(rows):
        c = -w / 2 + (r + 0.5) * w / rows
        for i in range(18):
            b.rect(c + (i - 8.5) * 3.18, y, 2.0, lay.FINGER, fill=GOLD)
        if r:
            b.rect(c - w / rows / 2, y, 3.0, lay.FINGER, fill=(10, 11, 10))


def tracks(b, pts, n, seed, tint):
    """Runs from pin to pin with cut corners."""
    r = random.Random(seed)
    if len(pts) < 2:
        return
    for _ in range(n):
        (x0, y0), (x1, y1) = r.choice(pts), r.choice(pts)
        if not 5 < abs(x1 - x0) + abs(y1 - y0) < 90:
            continue
        q = min(abs(x1 - x0), abs(y1 - y0), 4) * (1 if r.random() < 0.7 else 0)
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        path = [(x0, y0), (x1 - sx * q, y0), (x1, y0 + sy * q), (x1, y1)]
        b.d.line([b.px(*p) for p in path], fill=tint, width=2)


def board(w, h, parts, seed, name=None, rows=0, mask=LAMINATE, k=K, quiet=False):
    """parts: the table of gt40_layout with places already in mm."""
    b = Board(w, h, mask, lambda x, y: ((x + w / 2) * k, (h / 2 - y) * k), seed, TRACK, k)
    b.fabric(12 if quiet else 90, 2.54, 0.05 if quiet else 0.12)
    pts, soft = [], mix(mask, TRACK, 0.55)
    for q in parts:
        x, y = q[1], q[2]
        if q[0] == "d":
            n, up, wide = q[3], q[4], 15.24 if q[3] >= 24 else 7.62
            pts += [
                (x + s * wide / 2, y + (i - n / 4) * 2.54) if up else (x + (i - n / 4) * 2.54, y + s * wide / 2)
                for i in range(n // 2)
                for s in (-1, 1)
            ]
        elif q[0] == "r":
            e = q[3] / 2 + 2
            pts += [(x, y + s * e) if q[4] else (x + s * e, y) for s in (-1, 1)]
        elif q[0] == "t":
            pts.append((x, y))
    if pts:
        tracks(b, pts, 6 * len(parts), seed, soft)
    for q in parts:
        x, y = q[1], q[2]
        if q[0] == "d":
            pads(b, x, y, q[3], q[4], 15.24 if q[3] >= 24 else 7.62)
        elif q[0] == "r":
            e = q[3] / 2 + 1.8
            for s in (-1, 1):
                p = (x, y + s * e) if q[4] else (x + s * e, y)
                b.dot(*p, 0.8, TRACK)
            b.rect(x, y, *((0.6, 2 * e) if q[4] else (2 * e, 0.6)), fill=(196, 198, 192))  # its leads
        elif q[0] == "t":
            b.dot(x, y, q[3] + 0.9, mix(mask, TRACK, 0.35))
        elif q[0] == "p":
            b.rect(x, y, 12, 17, fill=mix(mask, TRACK, 0.5))
    if rows:
        fingers(b, w, h, rows)
    if name:
        b.word(-w / 2 + 40, h / 2 - 5.2, name, 3.2, ink=TRACK, spec="Helvetica:bold")
        b.word(-w / 2 + 14, h / 2 - 5.2, "digital", 3.2, ink=TRACK, spec="Helvetica:bold")
    return b.im


def place(name):
    """The parts of one module in mm from its middle; `up` follows the turn of the drawing."""
    turn = lay.BOARDS[name][4]
    out = []
    for q in lay.BOARDS[name][5]:
        q = list(q)
        q[1], q[2] = lay.uv(name, q[1], q[2])
        if turn == 90 and q[0] in "dr":
            q[4] = not q[4]
        elif turn == 90 and q[0] in "bhj":
            q[3], q[4] = q[4], q[3]
        out.append(tuple(q))
    return out


def pack(pics, a, size, stem="gt40"):
    """Everything on one sheet, so that a module costs one draw: (uv of the flat colours, rects of the pictures), and a
    small map of the same layout that tells bare metal from paint and plastic."""
    at = art.Atlas(*size, bg=(40, 44, 38, 255), pad=6)
    flat = {**bits.PATCHES, **COMMON, **EXTRA, "under": mix(LAMINATE, TRACK, 0.3), "edge": (150, 146, 112)}
    pics = [*pics, *(("~" + n, art.Image.new("RGB", (40, 40) if n in METAL else (18, 18), c)) for n, c in flat.items())]
    shine = art.Image.new("RGB", (size[0] // 4, size[1] // 4), (0, 120, 0))
    d = art.ImageDraw.Draw(shine)
    uv, rects = {}, {}
    for n, im in sorted(pics, key=lambda q: -q[1].height):
        r = at.add(im)
        if n[0] != "~":
            rects[n] = (r, im.width / im.height)
            continue
        uv[n[1:]] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
        if n[1:] in METAL:
            rough, metal = METAL[n[1:]]
            w, h = shine.size
            d.rectangle(
                (r[0] * w - 1, (1 - r[3]) * h - 1, r[2] * w + 1, (1 - r[1]) * h + 1),
                fill=(0, round(rough * 255), round(metal * 255)),
            )
    at.im.convert("RGB").save(f"{a}/{stem}_inside.png")
    shine.save(f"{a}/{stem}_shine.png")
    return uv, rects


def regulator():
    """Regulator board 5409728 of the H740; its parts stand on it as shapes."""
    w, h = lay.REG_Y[1] - lay.REG_Y[0], 128
    b = Board(w, h, GREEN, lambda x, y: ((x + w / 2) * K, (h / 2 - y) * K), 31, TRACK, K)
    r = random.Random(4)
    for _ in range(120):  # wide supply tracks
        x, y, tint = r.uniform(36, 118), r.uniform(-60, 60), mix(GREEN, TRACK, r.uniform(0.25, 0.7))
        q = [(x, y), (x + r.uniform(-24, 24), y), (x + r.uniform(-24, 24), y + r.uniform(-20, 20))]
        b.d.line([b.px(*p) for p in q], fill=tint, width=round(r.choice((1, 1.5, 2.4)) * K), joint="curve")
    for _ in range(160):
        b.dot(r.uniform(36, 118), r.uniform(-60, 60), 0.9, TRACK, (30, 40, 32))
    b.rect(-28, 0, 140, 128, fill=mix(GREEN, (0, 0, 0), 0.45))
    return b.im


def boards():
    pics = {
        n: board(v[2], lay.DEEP, place(n), i + 11, n.upper(), {"hex": 6, "quad": 4, "dual": 2}[v[1]])
        for i, (n, v) in enumerate(lay.BOARDS.items())
    }
    pics["reg"] = regulator().rotate(90, expand=True)
    side = [("d", x, y, 14, True) for x in (-30, 0) for y in (-60, -30)] + lay.scatter(
        12, 60, (-60, -70, 60, 60), [], 1
    )
    pics["g836"] = board(133, 200, side, 41, "G836", 2)
    for i, (n, _) in enumerate(lay.CARDS):
        pics[n] = board(118, 128, lay.scatter(50 + i, 44, (-50, -44, 50, 54), [], 1), 60 + i, None, 0, quiet=True)
    return pics


def chip_pics(bg):
    pics = []
    for p in (8, 14, 16, 24, 40):
        for i, c in enumerate(((42, 42, 44), (58, 54, 56), (74, 50, 52))):
            pics.append((f"dip{p}_{i}", dip_top(p, p + i, c)))
        pics.append((f"legs{p}", leg_strip(p, bg)))
    return pics


def plain(uv, rects):
    """The boards as inside.plate wants them."""
    return {**{n: r for n, (r, _) in rects.items()}, "under": uv["under"], "edge": uv["edge"]}


def open_art(a):
    zinc(f"{a}/gt40_chrome.png")
    pics = chip_pics(LAMINATE)
    pics += [("dac", dac_top()), ("corecover", core_cover()), ("raillabel", rail_label()), ("wrap", wrap_field()), ("slots", slot_field()),
             ("fins", fins(22, (54, 56, 62), (16, 17, 20))), ("kraftwind", winding((182, 150, 100))), ("yokewind", winding((158, 92, 48), 2)),
             ("grille", grille(96, 96, 6.4, 4.4, (176, 170, 146), (22, 22, 24)))]  # fmt: skip
    uv, rects = pack([*boards().items(), *pics], a, SIZE)
    return {"in_uv": uv, "in_rects": rects, "in_boards": plain(uv, rects)}
