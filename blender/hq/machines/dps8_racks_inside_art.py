"""Artwork for the insides of the DPS 8/70M cabinets that open: one sheet for all three. Everything is drawn; what each was
drawn from is in dps8_racks.sources.md, "Inside". No serial numbers."""

import math
import random

import art
from machines import dps8_racks_art as pr
from machines import dps8_racks_slots as sl

MORE = {"dr_lam": "#b39a5c", "dr_under": "#4b4022", "dr_bus": "#b4452a", "dr_white": "#e4e2d8", "dr_tan": "#b9a878", "dr_amber": "#d07a1c", "dr_gold": "#b8954a", "dr_yellowwire": "#cfa43c",
        "dr_blueblock": "#1f5fa0", "dr_blockgrey": "#8a8d92", "dr_brown": "#5f3c1f", "dr_strap": "#37343a", "dr_bail": "#b9b29c", "dr_plug": "#232326", "dr_rail": "#b4b9bc",
    "dr_sheet": "#9f9d90", "dr_ribbon": "#cbc8bd", "dr_duct": "#cdc9ba"}  # fmt: skip
FLAT = pr.FLAT | MORE
PPM = 1.65
TILES = 3  # different stretches of wiring; the fourth and fifth module repeat the first two
METAL = {
    "dr_rail": (0.36, 0.85),
    "dr_sheet": (0.34, 0.85),
    "dr_duct": (0.5, 0.45),
    "dr_zinc": (0.4, 0.8),
    "dr_steel": (0.34, 0.8),
    "dr_gold": (0.35, 0.8),
}  # roughness, metalness
SPAN = sl.CAGE[1] - sl.CAGE[0] - 6  # width of the wire-wrap field


def wires(w, h, ppm=PPM, seed=8):
    """Twisted pairs, yellow with dark blue, over the pin field; short yellow ends curl to the pins at the sides."""
    rng = random.Random(seed)
    W, H = round(w * ppm), round(h * ppm)
    im = art.Image.new("RGB", (W, H), (44, 27, 24))
    d = art.ImageDraw.Draw(im)
    y = 0.0
    while y < H:
        d.line((0, y, W, y), fill=(24, 14, 14), width=2)
        for i in range(int(W / 6.1)):
            d.point((3 + i * 6.1, y + 3), fill=(188, 180, 164))
        y += 7.6
    light = [(188, 160, 74), (206, 182, 100), (164, 138, 58), (180, 150, 52)]
    dark = [(38, 36, 40), (30, 34, 52), (58, 46, 26)]
    for n in range(790):
        x = W * (0.5 + 0.35 * max(-1.25, min(1.25, rng.gauss(0, 0.75))))
        y = rng.uniform(-0.12, 0.97) * H
        end = min(y + rng.uniform(0.05, 0.42) * H, H + 9)
        a = rng.uniform(-0.1, 0.1)
        while y < end:
            a += rng.uniform(-0.05, 0.05) - 0.03 * (x / W - 0.5) - a * 0.02
            x2, y2 = x + a * 7, y + 7
            d.line((x, y, x2, y2), fill=dark[n % 3], width=4)
            d.line((x - 1, y + 1.5, x2 * 0.45 + x * 0.55 + 1, y + 5), fill=light[n % 4], width=3)
            x, y = x2, y2
    for _ in range(320):
        x, y, r = W * (0.5 + rng.choice((-1, 1)) * rng.uniform(0.3, 0.44)), rng.uniform(0, H), rng.uniform(8, 34)
        d.arc(
            (x - r, y - r * 0.6, x + r, y + r * 0.6),
            rng.randint(0, 180),
            rng.randint(200, 360),
            fill=(208, 152, 44),
            width=2,
        )
    for i in range(8):  # white lacing cord
        y = (i + 0.4) / 8 * H
        pts = [(W * t, y + 26 * (0.5 - t) + 9 * math.sin(3 * t + i)) for t in (0.04, 0.25, 0.5, 0.75, 0.96)]
        d.line(pts, fill=(226, 218, 198), width=3, joint="curve")
    return im


def fingers(w, h, silver, ppm=5):
    """A tongue of a board from above, tip at the bottom: contacts, then the row of solder joints."""
    im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), (120, 104, 66) if silver else (74, 48, 26))
    d = art.ImageDraw.Draw(im)
    for i in range(43):
        x = (i + 0.5) * im.width / 43
        d.rectangle((x - 3.4, im.height * 0.36, x + 3.4, im.height), fill=(196, 192, 172) if silver else (134, 92, 46))
        y = im.height * 0.14 + 9 * (i % 2)
        d.ellipse((x - 3.4, y, x + 3.4, y + 7), fill=(222, 218, 204))
    return im


def board(led, ppm=2.0):
    """A board from above, front edge at the bottom. The first 62 mm carry packages as in inside-02 and inside-03; no photo shows the rest."""
    w, h = sl.CAGE[1] - sl.CAGE[0], sl.BACK - sl.EDGE
    ss = 2
    k = ppm * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (70, 62, 38))
    d = art.ImageDraw.Draw(im)
    rng = random.Random(5 + led)

    def r(a, b, c, e, col):
        d.rectangle((a * k, (h - e) * k, c * k, (h - b) * k), fill=col)

    r(0, 0, w, 6, (146, 124, 74))
    for x in (9, 14):
        r(x, 0, x + 2.2, h - 14, (186, 128, 52))
    for i in range(58):
        r(26 + i * 4.3, 6, 26.7 + i * 4.3, 14 + rng.random() * 48, (112, 92, 48))
    for row in range(3):
        for i in range(16):
            x, y = 27 + i * 15.4, 12 + row * 18
            r(x, y, x + 7.2, y + 13, (150, 152, 146) if led and (i * 5 + row) % 7 == 3 else (26, 26, 28))
            for q in range(6):
                for a in (x - 1, x + 7.2):
                    r(a, y + 1 + q * 2.1, a + 1, y + 2 + q * 2.1, (176, 172, 156))
    r(18, h - 9, w - 18, h, (150, 118, 56))
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def tags(names, ppm=5):
    """Slot tags of one module side by side, 26 x 11 mm each."""
    im = art.Image.new("RGB", (26 * ppm * len(names), 11 * ppm), (222, 217, 198))
    d = art.ImageDraw.Draw(im)
    for i, n in enumerate(names):
        pr.put(d, (i * 26 + 14) * ppm, 5.5 * ppm, n, 6.0 * ppm, (30, 30, 30), spec=pr.PLAIN)
    return im


def label(w, h, upper, lower, side, colour, ppm=4):
    """Front of a free-edge connector: arrow, hand, the two boards it joins."""
    light = colour == "cream"
    im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), (221, 216, 192) if light else (138, 141, 146))
    d = art.ImageDraw.Draw(im)
    ink = (34, 34, 34)
    pen = ink if light else (232, 232, 228)
    x, c = 14 if side == "L" else w - 20, h / 2 - (4 if h < 32 else 1)
    d.line(
        [
            ((x + a) * ppm, (c - 4 + b) * ppm)
            for a, b in ((-1.3, 5), (-1.3, -1), (-3, -1), (0, -5), (3, -1), (1.3, -1), (1.3, 5), (-1.3, 5))
        ],
        fill=pen,
        width=2,
    )
    pr.put(d, (x + 1) * ppm, (c + 6) * ppm, "LEFT HAND" if side == "L" else "RIGHT HAND", 2.4 * ppm, pen, spec=pr.PLAIN)
    a, b = w / 2 - 17, w / 2 + 19
    d.rectangle((a * ppm, (c - 8.5) * ppm, b * ppm, (c + 8.5) * ppm), fill=(238, 236, 228))
    for s, y in ((upper, c - 4.4), (lower, c + 4.4)):
        pr.put(d, (a + 15) * ppm, y * ppm, s, 4.3 * ppm, ink, spec=pr.PLAIN)
    d.line(((a + 4) * ppm, c * ppm, (a + 26) * ppm, c * ppm), fill=ink, width=2)
    pr.put(d, (b - 5) * ppm, c * ppm, side, 4.0 * ppm, ink, spec=pr.PLAIN)
    return im


def strip(s, w=58, h=9, ppm=5, ink=(30, 30, 32), bg=(236, 234, 226)):
    im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), bg)
    pr.put(art.ImageDraw.Draw(im), im.width / 2, im.height / 2, s, h * 0.52 * ppm, ink, spec=pr.PLAIN)
    return im


def tangle(w=113, h=34, ppm=5, seed=3):
    """Wires fanned out behind the clear cover of a cable connector."""
    rng = random.Random(seed)
    im = art.Image.new("RGB", (w * ppm, h * ppm), (66, 58, 48))
    d = art.ImageDraw.Draw(im)
    for i in range(43):
        x = (i + 0.5) * im.width / 43
        d.line((x, 0, x, 22), fill=(206, 202, 190), width=4)
    for i in range(90):
        x0, x1 = rng.uniform(0, im.width), im.width * 0.5 + rng.uniform(-60, 60)
        p = [
            (x0, 20),
            (x0 + rng.uniform(-14, 14), im.height * rng.uniform(0.3, 0.7)),
            (x1 + rng.uniform(-90, 90), im.height * rng.uniform(0.5, 0.9)),
            (x1, im.height * 0.8),
        ]
        c = []
        for j in range(10):
            t = j / 9
            f = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
            c.append(tuple(sum(q[n] * v for q, v in zip(p, f, strict=True)) for n in (0, 1)))
        d.line(c, fill=((214, 200, 150), (190, 170, 104), (222, 216, 196))[i % 3], width=3, joint="curve")
    return im


def front(name, w, h, ppm=3.2):
    """Fronts of the power column: open-01 for the look, the CPU power panel figure for words and places."""
    if name in ("voltage", "control", "entry"):
        return pr.power(name, w, h, ppm)
    im = pr.zinc(w, h, ppm, 40 + len(name))
    d = art.ImageDraw.Draw(im)
    dark, k = (40, 39, 35), ppm

    def tx(x, y, s, c=2.4, turn=0):
        t = art.text(s, pr.BOLD, round(c * k / 0.72), dark, 2)
        t = t.rotate(turn, expand=True) if turn else t
        im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)

    def hole(x, y, r=2.2):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 26, 26))

    if name in ("slave", "master"):
        x = 88 if name == "slave" else 122
        d.rounded_rectangle((22 * k, 5 * k, (w - 20) * k, (h - 5) * k), radius=6 * k, outline=(118, 114, 98), width=3)
        d.rectangle((x * k, 13 * k, (x + 62) * k, (h - 24) * k), fill=(206, 158, 48), outline=(120, 90, 28))
        d.line(((x + 37) * k, 13 * k, (x + 37) * k, (h - 24) * k), fill=(150, 112, 34), width=2)
        for i in range(8):
            y = (20 + i * (h - 50) / 7) * k
            for a, b in ((4, 33), (41, 58)):
                d.line(((x + a) * k, y, (x + b - 5 * (i % 3)) * k, y), fill=(128, 92, 28), width=2)
        for a in (222, 241):
            for b in (18, h - 14):
                hole(a, b)
        tx(74, h / 2, "FAULT", 2.6, 270)
        tx(w - 27, h / 2, "F1 OPEN", 2.4, 270)
        if name == "master":
            tx(w - 27, h * 0.19, "OVER TEMP", 2.0, 270)
            tx(w - 27, h * 0.79, "SENSE", 2.0, 270)
            for a, b, s in ((112, h - 13, "V.OUT"), (166, h - 13, "O.V."), (208, h * 0.66, "O.C.")):
                hole(a, b, 3)
                tx(a + 10, b, s, 2.0, 270)
    elif name == "option":
        tx(68, h * 0.34 + 11, "CAPACITOR CHARGED", 2.4)
        for a in (90, 140, 190):
            hole(a, h - 7)
    elif name == "breaker":
        d.rectangle((52 * k, 8 * k, 64 * k, (h - 34) * k), fill=(206, 158, 48))
        d.rectangle((72 * k, 6 * k, 200 * k, 15 * k), fill=(214, 210, 192))
        tx(136, 10.5, "CIRCUIT BREAKER", 3)
        d.polygon([(166 * k, 38 * k), (166 * k, 76 * k), (198 * k, 57 * k)], fill=(214, 168, 46), outline=dark)
        d.line((206 * k, 0, 206 * k, h * k), fill=(110, 106, 92), width=3)
    return im


def warning(tri, ppm=4):
    """The two yellow labels on the rear cover of the plenum (inside-04): a triangle, and an upright strip."""
    w, h = (44, 40) if tri else (17, 76)
    im = art.Image.new("RGB", (w * ppm, h * ppm), (217, 212, 189) if tri else (212, 166, 48))
    d = art.ImageDraw.Draw(im)
    ink = (52, 42, 20)
    if tri:
        d.polygon(
            [(w / 2 * ppm, 2 * ppm), (2 * ppm, (h - 2) * ppm), ((w - 2) * ppm, (h - 2) * ppm)],
            fill=(212, 166, 48),
            outline=ink,
            width=4,
        )
        for i in range(3):
            d.line(((18 - 2 * i) * ppm, (24 + 4 * i) * ppm, (26 + 2 * i) * ppm, (24 + 4 * i) * ppm), fill=ink, width=2)
    else:
        d.rectangle((1, 1, w * ppm - 2, h * ppm - 2), outline=ink, width=4)
        for i in range(3):
            d.line(((5 + 3.5 * i) * ppm, 9 * ppm, (5 + 3.5 * i) * ppm, (h - 9 - 8 * (i % 2)) * ppm), fill=ink, width=2)
    return im


def gloss(rough, metal):
    return (0, round(rough * 255), round(metal * 255))


def bare(im):
    """A drawn front plate as bright bare sheet: (picture, its roughness and metalness). Labels, words and holes stay paint."""
    im = im.convert("RGB")
    r, g, b = im.split()
    from PIL import ImageChops as ops

    span = ops.subtract(ops.lighter(ops.lighter(r, g), b), ops.darker(ops.darker(r, g), b)).point(
        lambda v: 255 if v < 42 else 0
    )
    mask = ops.multiply(span, g.point(lambda v: 255 if 118 < v < 206 else 0))
    light = im.point([min(255, round(v * q + 4)) for q in (0.93, 0.95, 1.0) for v in range(256)])
    how = art.Image.new("RGB", im.size, gloss(0.5, 0))
    how.paste(
        art.Image.merge("RGB", (g.point(lambda v: 0), g.point(lambda v: 118 - v // 5), g.point(lambda v: 217))),
        (0, 0),
        mask,
    )
    return art.Image.composite(light, im, mask), how


def doors_sheet(a):
    """The closed model's sheet without the pictures that only its own, simpler inside uses: a fifth of the bytes once packed."""
    sheet = art.Image.open(f"{a}/dps8_racks_print.png").convert("RGB")
    w, h = sheet.size
    for n, q in pr.artwork(a).items():
        if n in ("wrap", "mesh") or n.startswith("p_"):
            r = q[0]
            sheet.paste((22, 22, 24), (int(r[0] * w), int((1 - r[3]) * h), int(r[2] * w), int((1 - r[1]) * h)))
    sheet.save(f"{a}/dps8_racks_open_doors.png")


def open_art(a):
    doors_sheet(a)
    long = wires(SPAN, TILES * sl.MODULE)
    t = long.height // TILES
    pics = {f"wrap{i}": long.crop((0, i * t, long.width, (i + 1) * t)) for i in range(TILES)}
    pics |= {
        "fin_silver": fingers(113, 22, True),
        "fin_brown": fingers(113, 22, False),
        "board": board(False),
        "ledboard": board(True),
        "tangle": tangle(),
        "mesh": pr.mesh(250, 262, 1.4),
    }
    for r in sl.CPU:
        pics[f"tags{r}"] = tags([sl.tag(n) for _, n in sl.boards(r)])
    for r, u, w, s, n, q, col in sl.EDGE_CONNECTORS:
        pics[f"lab_{r}{u}{s}"] = label(116, sl.z(r, u) - sl.z(r, w) + 12, n, q, s, col)
    for s in [e[3] for _, _, ends in sl.CABLES for e in ends] + ["ETCMP-L"]:
        pics["end_" + s] = strip(s)
    for loc, z0, z1 in sl.COLUMN:
        for n in {sl.PLATES[c][loc] for c in ("cpu", "iom")} - {"blank"}:
            pics["f_" + n] = front(n, 273, z1 - z0 - 5)
    for s in sl.OPENINGS:
        pics["o_" + s] = strip(s, 24, 10)
    for n in ("maint", "scope", "warn"):
        pics["p_" + n] = pr.power(n, *pr.POWER[n], 4)
    pics |= {"tri": warning(True), "upright": warning(False)}
    at, shine = art.Atlas(4096, 4096, (22, 22, 24, 255), 5), art.Image.new("RGB", (4096, 4096), gloss(0.55, 0))
    out, flat = {}, {}

    def add(im, how=None):
        """Into the sheet, and `how` (a colour or a picture) into the same place of the roughness and metalness map."""
        r = at.add(im.convert("RGBA"))
        x, y = round(r[0] * 4096), round((1 - r[3]) * 4096)
        if how:
            shine.paste(how, (x, y, x + im.width, y + im.height) if isinstance(how, tuple) else (x, y))
        return r

    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        how = None
        if n.startswith(("f_", "p_maint", "p_scope")):
            im, how = bare(im)
        out[n] = (add(im, how), im.width / im.height)
    for n, c in FLAT.items():
        r = add(art.Image.new("RGBA", (44, 44), c), gloss(*METAL[n]) if n in METAL else None)
        flat[n[3:]] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dps8_racks_open.png")
    shine.resize((1024, 1024), art.Image.BOX).save(f"{a}/dps8_racks_open_shine.png")
    return {"inside": out, "colour": flat}
