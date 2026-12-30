"""Artwork for the inside of the Amiga 500 (Pillow only): both faces of the board, chip labels, small labels.
All of it is drawn from the table in layout.py; no photograph is used."""

import random

import art
import bits
from machines.c64.art import face
from machines.a500 import layout as lay
from machines.a500.art import emblem

K, SK = 9.6, 5.0  # pixels a millimetre: component side, solder side
KEEP = 0.7  # of that is stored: drawn finer, then reduced
TEAL, POUR, LINE, HATCH = (82, 110, 82), (198, 158, 72), (208, 176, 88), (160, 122, 48)
WHITE, TIN, HOLE = (232, 230, 216), (206, 206, 200), (22, 22, 20)
FONT = "BarlowSemi-Medium.ttf"
COLOURS = {"pack": (30, 88, 122), "amber": (196, 122, 38), "teal": (32, 128, 112), "navy": (24, 24, 74), "ribbon": (128, 134, 142), "keypcb": (96, 164, 112),
           "zinc": (186, 188, 186), "fdpcb": (22, 74, 50), "cream": (222, 216, 196), "wirered": (180, 34, 34), "dimple": (120, 124, 124), "sheet": (196, 196, 190)}  # fmt: skip


def text(im, xy, s, px, fill, turn=0, anchor="mm"):
    f = face(FONT, px * 1.38)
    if not turn:
        art.ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    t = art.Image.new("L", (round(f.getlength(s)) + 8, round(px * 1.8)), 0)
    art.ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=255, anchor="mm")
    t = t.rotate(turn, expand=True)
    im.paste(fill, (round(xy[0] - t.width / 2), round(xy[1] - t.height / 2)), t)


def pads():
    """Every pin that goes through the board: (x, y)."""
    out = []
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:
        for i in range(n // 2):
            a = (i - (n / 2 - 1) / 2) * 2.54
            for s in (-1, 1):
                out.append((x + a, y + s * wide / 2) if turn == lay.R else (x + s * wide / 2, y + a))
    for x0, y, n, rows in lay.HEADERS.values():
        out += [(x0 + i * 2.54, y - j * 2.54) for i in range(n) for j in range(rows)]
    for x, y, ln, up, _ in lay.PACKS:
        n = round(ln / 2.54)
        out += [(x, y + (i - (n - 1) / 2) * 2.54) if up else (x + (i - (n - 1) / 2) * 2.54, y) for i in range(n)]
    ax, ay = lay.AGNUS
    for i in range(11):
        for j in range(11):
            if min(i, j, 10 - i, 10 - j) < 2:
                out.append((ax + (i - 5) * 2.54, ay + (j - 5) * 2.54))
    for i in range(lay.CNX[2]):
        out += [(-1.0 + 2.4 * q, lay.CNX[1] - i * 2.54) for q in (0, 1)]
    for x, n in ((-173.3, 12), (-100.6, 13), (-42.9, 13), (15.8, 12), (92.9, 5), (130.5, 5)):
        out += [(x + (i - (n - 1) / 2) * 2.77, 136.4 + q * 2.84) for i in range(n) for q in (0, 1)]
    return out


def leads():
    """The pins of the small parts."""
    out = []
    for x, y, up, _ in lay.AXIAL:
        out += [(x, y + s * 5.6) if up else (x + s * 5.6, y) for s in (-1, 1)]
    out += [(x + (0 if a else s * 2.5), y + (s * 2.5 if a else 0)) for x, y, a in lay.DISCS for s in (-1, 1)]
    out += [(x + s * 3.6, y) for x, y, *_ in lay.BIG for s in (-1, 1)]
    return out


def bodies():
    out = []
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:
        a, b = n * 0.635 + 1, wide / 2 + 1
        out.append((x, y, a, b) if turn == lay.R else (x, y, b, a))
    return [*out, (*lay.AGNUS, 20, 20)]


def bundles(d, P, k, rnd, line, step=1.27, w=0.62):
    """Traces side by side, each with a jog or two, and some that stop at a via."""
    for x0, y0, x1, y1, way in lay.TRACES:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if way == "x" else (y0, y1, x0, x1)
        n = int((b1 - b0) / step)
        jogs = sorted(rnd.uniform(a0 + 3, a1 - 3) for _ in range(rnd.randrange(1, 4)))
        offs = [rnd.choice((-1, 1)) * rnd.uniform(1.3, 5) for _ in jogs]
        for i in range(n):
            b = b0 + (i + 0.5) * step
            lo, hi = a0 + rnd.choice((0, 0, 0, 0.1, 0.35)) * (a1 - a0), a1 - rnd.choice((0, 0, 0, 0.1, 0.3)) * (a1 - a0)
            pts, c = [(lo, b)], b
            for j, o in zip(jogs, offs, strict=True):
                e = min(max(c + o, b0 + 0.4), b1 - 0.4)
                q = j + (i * step if o < 0 else -i * step) * 0.4
                if pts[-1][0] < q < hi - abs(e - c):
                    pts += [(q, c), (q + abs(e - c), e)]
                    c = e
            pts.append((hi, c))
            d.line(
                [P(*(p if way == "x" else (p[1], p[0]))) for p in pts],
                fill=line,
                width=max(1, round(w * k)),
                joint="curve",
            )


def frame(k):
    W, H = lay.BX[1] - lay.BX[0], lay.BY[1] - lay.BY[0]

    def P(x, y):
        return ((x - lay.BX[0]) * k, (lay.BY[1] - y) * k)

    return (round(W * k), round(H * k)), P


def component_side(path):
    rnd, k = random.Random(500), K
    size, P = frame(k)
    im = art.Image.new("RGB", size, POUR)
    d = art.ImageDraw.Draw(im)

    def rect(x0, y0, x1, y1, **kw):
        d.rectangle((*P(x0, y1), *P(x1, y0)), **kw)

    for i in range(int(size[0] / k / 0.9)):  # hatched ground copper under the clear mask
        d.line((i * 0.9 * k, 0, i * 0.9 * k, size[1]), fill=HATCH, width=2)
    for i in range(int(size[1] / k / 0.9)):
        d.line((0, i * 0.9 * k, size[0], i * 0.9 * k), fill=(178, 140, 58), width=2)
    for r in (
        (-214.5, -105.5, 6, -101.8),
        (-201, -60, -196.6, 50),
        (-28, -44, -22.4, 40),
        (22, -3, 24.4, 46),
        (96, -3, 99, 100),
        (-160, -69.4, -58, -65),
        (-214.5, -72, -160, -70),
    ):
        rect(*r, fill=LINE)
    for x0, y0, x1, y1, _ in lay.TRACES:
        rect(x0, y0, x1, y1, fill=TEAL)
    for x, y, a, b in bodies():
        rect(x - a - 1.6, y - b - 1.6, x + a + 1.6, y + b + 1.6, fill=TEAL)
    bundles(d, P, k, rnd, LINE)
    for x, y, a, b in bodies()[:-1]:  # fans from the pin rows
        n = int(max(a, b) * 2 / 2.54)
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.54
            for s in (-1, 1):
                ln, jog = rnd.uniform(1.5, 5), rnd.choice((-1.27, 0, 1.27))
                p = (
                    [(x + q, y + s * b), (x + q, y + s * (b + ln)), (x + q + jog, y + s * (b + ln + 1.3))]
                    if a > b
                    else [(x + s * a, y + q), (x + s * (a + ln), y + q), (x + s * (a + ln + 1.3), y + q + jog)]
                )
                d.line([P(*c) for c in p], fill=LINE, width=round(0.45 * k))
    rect(-214.5, 66, -212.6, 150.5, fill=TEAL)
    rect(145.8, -3, 148, 150.5, fill=TEAL)

    def dot(x, y, r=0.75, ring=TEAL, col=TIN):
        d.ellipse((*P(x - r - 0.28, y + r + 0.28), *P(x + r + 0.28, y - r - 0.28)), fill=ring)
        d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=col)

    clear = bodies()
    for _ in range(520):  # tinned vias with their teardrop
        x0, y0, x1, y1, way = rnd.choice(lay.TRACES)
        x, y = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(y0 + 1, y1 - 1)
        if any(abs(x - a) < c + 1.5 and abs(y - b) < e + 1.5 for a, b, c, e in clear):
            continue
        dot(x, y, 0.5)
        dx, dy = (rnd.choice((-1, 1)) * 1.5, 0) if way == "x" else (0, rnd.choice((-1, 1)) * 1.5)
        s = 0.5
        d.polygon(
            [P(x + dy * s / 1.5, y + dx * s / 1.5), P(x - dy * s / 1.5, y - dx * s / 1.5), P(x + dx, y + dy)], fill=TIN
        )
    for x, y in pads():
        dot(x, y, 0.72)
    for x, y in leads():
        dot(x, y, 0.72, (60, 74, 52))

    def outline(x0, y0, x1, y1):
        rect(x0, y0, x1, y1, outline=WHITE, width=3)

    for x, y, a, b in clear[:-1]:
        outline(x - a, y - b, x + a, y + b)
    for i, (x, y, up, kind) in enumerate(lay.AXIAL):
        a, b = (1.4, 4) if up else (4, 1.4)
        outline(x - a, y - b, x + a, y + b)
        s = f"{'R' if kind == 'r' else 'E' if kind == 'b' else 'C'}{301 + i}"
        text(im, P(x + (2.4 if up else 0), y + (0 if up else 2.2)), s, 1.15 * k, WHITE, 90 * up)
    for i, x in enumerate(lay.EMI):
        outline(x - 1.6, 122.8, x + 1.6, 133)
        text(im, P(x, 119.6), f"EMI{501 + i}", 1.35 * k, WHITE, 90)
    for x, y, r, _ in lay.BIG:
        d.ellipse((*P(x - r / 2 - 0.6, y + r / 2 + 0.6), *P(x + r / 2 + 0.6, y - r / 2 - 0.6)), outline=WHITE, width=3)
    for _, ref, x, y, n, wide, turn, _, _ in lay.CHIPS:
        flat = turn == lay.R
        text(
            im,
            P(x + (n * 0.635 + 3.2 if flat else wide / 2 + 2.6), y + (0 if flat else n * 0.635 - 3)),
            ref,
            1.7 * k,
            WHITE,
            90,
        )
    ax, ay = lay.AGNUS
    outline(ax - 20, ay - 20, ax + 20, ay + 20)
    outline(-7.8, 107.8, 35.6, 115.4)
    for s, x, y, h, turn in lay.SILK:
        text(im, P(x, y), s, h * k, WHITE, turn)
    ghost = art.Image.new("RGB", size, WHITE)
    mask = art.Image.new("L", size, 0)
    md = art.ImageDraw.Draw(mask)
    x, y = P(-104.4, -24.6)
    emblem(md, x, y, 7 * k, 255)
    md.text((x + 9.4 * k, y + 7 * k), "A500", font=face(FONT, 9.6 * k), fill=255, anchor="ls")
    inner = art.Image.new("L", size, 0)
    from PIL import ImageChops, ImageFilter

    box = (round(x - 8), round(y - 8), round(x + 38 * k), round(y + 9 * k))
    inner.paste(mask.crop(box).filter(ImageFilter.MinFilter(5)), box)
    im.paste(ghost, (0, 0), ImageChops.subtract(mask, inner))
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1, lines in lay.BLOCKS:
        rect(x0, y0, x1, y1, fill=TEAL)
        for i, s in enumerate(lines):
            text(
                im,
                P((x0 + x1) / 2, y1 - (i + 0.75) * (y1 - y0) / (len(lines) + (0.5 if len(lines) == 3 else 1.6))),
                s,
                (3.0 if len(lines) == 3 else 2.3) * k,
                LINE,
            )
    emblem(d, *P(107, 2.4), 5 * k, LINE)
    text(im, P(127, 0.2), "A500", 4 * k, LINE)
    first, count = lay.EDGE
    rect(-214.5, -60.5, -206.4, 50, fill=TEAL)
    for i in range(count):
        y = first - i * 2.54
        rect(-214.0, y - 0.8, -206.6, y + 0.8, fill=(214, 182, 96))
        if i % 6 > 1:
            dot(-204.6, y, 0.5)
    for x, y, a, b in lay.PLATES:
        rect(x - a / 2, y - b / 2, x + a / 2, y + b / 2, fill=(196, 197, 194))
        d.ellipse((*P(x - 3, y + 3), *P(x + 3, y - 3)), fill=(172, 174, 172))
        d.ellipse((*P(x - 1.8, y + 1.8), *P(x + 1.8, y - 1.8)), fill=HOLE)
    for x, y in lay.HOLES:
        rect(x - 4, y - 4, x + 4, y + 4, fill=TEAL)
        d.ellipse((*P(x - 1.7, y + 1.7), *P(x + 1.7, y - 1.7)), fill=HOLE)
    # stickers: the green test label and dot; the machine's serial label is left out
    d.polygon([P(-24, -91.4), P(-8, -92.8), P(-8.6, -102), P(-23, -101)], fill=(116, 186, 118))
    text(im, P(-16, -95), "Q C", 2.0 * k, (44, 92, 52), 8)
    text(im, P(-15, -99), "PASS", 2.2 * k, (44, 92, 52), 14)
    d.ellipse((*P(96, 74.4), *P(105, 65.4)), fill=(58, 140, 104))
    d.ellipse((*P(-14, 121.4), *P(-7.4, 114.8)), fill=(206, 78, 84))
    im.resize((round(im.width * KEEP), round(im.height * KEEP)), art.Image.LANCZOS).save(path)


def solder_side(path):
    """Seen from below; drawn in the frame of the component side, so the model mirrors it."""
    rnd, k = random.Random(501), SK
    size, P = frame(k)
    im = art.Image.new("RGB", size, (14, 66, 44))
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1, _ in lay.TRACES:
        d.rectangle((*P(x0, y1), *P(x1, y0)), fill=(9, 50, 34))
    bundles(d, P, k, rnd, (24, 92, 60), 1.6, 0.7)
    for r in ((-214, -104, 5, -90), (100, 0, 146, 100), (-201, -60, -196, 50)):
        d.rectangle((*P(r[0], r[3]), *P(r[2], r[1])), fill=(18, 78, 52))
    for x, y in [*pads(), *leads()]:
        r = 0.85
        d.ellipse((*P(x - r, y + r), *P(x + r, y - r)), fill=(138, 146, 140))
        d.ellipse((*P(x - 0.5, y + 0.65), *P(x + 0.4, y - 0.25)), fill=(214, 218, 214))
    first, count = lay.EDGE
    for i in range(count):
        d.rectangle((*P(-214, first - i * 2.54 + 0.8), *P(-206.6, first - i * 2.54 - 0.8)), fill=(214, 182, 96))
    for x, y, a, b in lay.PLATES:
        d.rectangle((*P(x - a / 2, y + b / 2), *P(x + a / 2, y - b / 2)), fill=(190, 191, 188))
        d.ellipse((*P(x - 1.8, y + 1.8), *P(x + 1.8, y - 1.8)), fill=HOLE)
    im.resize((round(im.width * KEEP), round(im.height * KEEP)), art.Image.LANCZOS).save(path)


def chip(w, h, lines, bg, ink, cap):
    """Chip face, h along the pins; notch at the upper end, text reads downwards."""
    k = 14
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = min(1.5, w * 0.16) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(22, 22, 23))
    at, n = 0.5, len(lines)
    if lines[0] == "SIGNETICS":  # the 68000: marks at the notched end behind a painted line
        d.rectangle((0.345 * im.width, 0.04 * im.height, 0.35 * im.width, 0.96 * im.height), fill=ink)
        for x in (0.13, 0.87):
            c, q = x * im.width, 2.8 * k
            d.ellipse((c - q, im.height / 2 - q, c + q, im.height / 2 + q), outline=(60, 60, 63), width=3)
        at = 0.49
    for i, s in enumerate(lines):
        y, x, px = im.height * (i + 1) / (n + 1), im.width * at, cap * k
        if s == "MOS":  # block letters: bars, disc, bars
            for q in (-1, 1):
                for j in range(3):
                    d.rectangle(
                        (
                            x + q * px * 1.5 - px * 0.62,
                            y + (j - 1.5) * px * 0.38,
                            x + q * px * 1.5 + px * 0.62,
                            y + (j - 1.5) * px * 0.38 + px * 0.25,
                        ),
                        fill=ink,
                    )
            d.ellipse((x - px * 0.6, y - px * 0.6, x + px * 0.6, y + px * 0.6), fill=ink)
        else:
            text(im, (x, y), s, px, ink)
    return im.rotate(-90, expand=True).resize((round(w * 8), round(h * 8)), art.Image.LANCZOS)


def bands(cols, bg):
    im = art.Image.new("RGB", (72, 12), bg)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        d.rectangle((14 + i * 13, 0, 19 + i * 13, 12), fill=c)
    return im


def plain(w, h, bg, items, k=10):
    """Small printed face: items (text, x, y, capital height, ink), millimetres from the upper left corner."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    for s, x, y, cap, ink in items:
        text(im, (x * k, y * k), s, cap * k, ink)
    return im


def inside(path):
    at = art.Atlas(2048, 1536, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in (bits.PATCHES | COLOURS).items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    body, ink = bits.PATCHES["chip"], (188, 188, 184)
    done = set()
    for part, ref, _, _, pins, wide, _, _, lines in sorted(lay.CHIPS, key=lambda c: -c[4]):
        if lines not in done:
            done.add(lines)
            put(
                "chip" + "|".join(lines),
                chip(wide - 2.0, pins * 1.27 + 0.3, lines, body, ink, 1.9 if wide > 9 else 1.4),
            )
    im = art.Image.new("RGB", (261, 261), body)
    for s, x, y in (("MOS", 196, 212), ("8370", 196, 160), ("3087 23", 78, 96)):
        text(im, (x, y), s, 24, ink)
    rects["agnus"] = (at.add(im.rotate(180)), 1.0)
    put(
        "osc",
        plain(
            19,
            11.6,
            (206, 206, 202),
            (
                ("NDK  JAPAN", 9.5, 2.4, 1.3, (70, 70, 72)),
                ("28.63636 MHz", 9.5, 5.6, 1.6, (70, 70, 72)),
                ("2100HA  6724", 9.5, 8.8, 1.3, (70, 70, 72)),
            ),
        ).rotate(180),
    )
    tan = (190, 150, 104)
    br, bk, rd, og, ye, vi = (92, 54, 30), (28, 26, 26), (160, 40, 32), (212, 112, 36), (214, 180, 50), (104, 60, 124)
    for i, c in enumerate(((br, bk, rd), (ye, vi, og), (rd, rd, br), (og, og, bk))):
        put(f"res{i}", bands((*c, (186, 150, 70)), tan))
    put("diode", bands((bk, bk, bk, (190, 190, 186)), (34, 32, 32)))
    for name, lines in (
        ("cna", ("FOXCONN", "DT10721", "01 8727")),
        ("cnb", ("FOXCONN", "DT10321", "02 8727")),
        ("cnc", ("FOXCONN", "DT11726", "02 8726")),
        ("cnd", ("FOXCONN", "DT10121", "02 8726")),
    ):
        put(
            name, plain(16, 9, (34, 34, 36), [(s, 8, 1.8 + i * 2.7, 1.7, (184, 184, 180)) for i, s in enumerate(lines)])
        )
    put(
        "drive",
        plain(
            19.6,
            9.6,
            (214, 204, 176),
            (("WEST CHESTER", 9.8, 3.2, 1.8, (96, 116, 78)), ("BURN-IN", 9.8, 6.8, 1.8, (96, 116, 78))),
        ),
    )
    put("kbd", chip(13.2, 51.1, ("MOS", "6570-036", "4287 14"), body, ink, 1.6))
    put("mitsumi", plain(22, 4, COLOURS["keypcb"], (("MITSUMI", 11, 2, 1.8, (232, 238, 228)),)))
    put(
        "sleeve",
        plain(12, 18, (24, 24, 74), (("16V 47", 6, 5, 1.5, (120, 124, 160)), ("16V 47", 6, 14, 1.5, (120, 124, 160)))),
    )
    im = plain(
        27,
        44,
        (26, 26, 62),
        (
            ("16V 3300\u00b5F", 13, 8, 3, (190, 194, 210)),
            ("85\u00b0C", 13, 15, 3, (190, 194, 210)),
            ("16V 3300\u00b5F", 13, 30, 3, (190, 194, 210)),
        ),
        7,
    )
    art.ImageDraw.Draw(im).rectangle((0, 150, 189, 176), fill=(150, 156, 176))
    put("bigcap", im)
    at.im.convert("RGB").save(path)
    return {"in_uv": uv, "in": rects}


def artwork(a):
    component_side(f"{a}/a500_board.png")
    solder_side(f"{a}/a500_solder.png")
    return inside(f"{a}/a500_inside.png")
