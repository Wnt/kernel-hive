"""Drawn faces for the inside of the PDP-1's main frame, on one sheet with every flat colour; a second sheet says how rough and how
metallic each is. Nothing is cut from a photo. Sources: pdp1.sources.md, "Inside"."""

import math
import random

import art
import inside_art as ia
from machines import pdp1_layout_in as li
from machines import pdp1_module_art as ma
from machines.pdp1_art import font, spaced

SIZE = (4096, 3840)
INK = (38, 38, 40)
PLATE = (190, 185, 170)
FLAT = {  # sRGB, roughness, metalness
    "void": ((7, 7, 9), 1, 0), "dark": ((30, 31, 34), 0.7, 0), "frame": ((112, 118, 120), 0.5, 0.05), "post": ((150, 152, 150), 0.45, 0.2), "plate": (PLATE, 0.42, 0.35), "plateback": ((172, 168, 156), 0.45, 0.4),
    "gold": ((182, 164, 118), 0.42, 0.45), "goldlow": ((150, 134, 96), 0.5, 0.4), "alu": ((186, 186, 180), 0.36, 0.6), "aludark": ((132, 132, 128), 0.45, 0.5), "steel": ((190, 191, 190), 0.28, 0.8),
    "strip": ((34, 58, 128), 0.5, 0), "stripbrown": ((78, 50, 38), 0.55, 0), "lug": ((196, 186, 152), 0.35, 0.7), "black": ((24, 24, 27), 0.42, 0), "phenolic": ((58, 36, 28), 0.5, 0), "paper": ((226, 222, 206), 0.7, 0),
    "white": ((220, 215, 198), 0.55, 0), "wireyellow": ((206, 176, 74), 0.55, 0), "wireblue": ((66, 92, 160), 0.55, 0), "wirered": ((168, 50, 44), 0.55, 0), "wireblack": ((30, 30, 33), 0.55, 0), "wiregrey": ((128, 128, 126), 0.55, 0),
    "can": ((184, 184, 180), 0.3, 0.75), "board": ((122, 84, 48), 0.5, 0), "boardback": ((112, 78, 46), 0.5, 0), "green": ((66, 96, 74), 0.5, 0), "chute": ((176, 170, 150), 0.5, 0.1), "core": ((112, 84, 66), 0.8, 0),
    "lead": ((176, 170, 156), 0.35, 0.7), "goldlead": ((206, 168, 74), 0.3, 0.8), "bodybrown": ((122, 68, 36), 0.45, 0), "mica": ((98, 28, 18), 0.25, 0), "ceramic": ((176, 78, 44), 0.55, 0), "yellow": ((232, 192, 22), 0.4, 0), "fibre": ((120, 104, 60), 0.8, 0),
    "silver": ((204, 198, 186), 0.28, 0.8), "brass": ((190, 156, 84), 0.32, 0.8), "eyelet": ((196, 192, 180), 0.35, 0.7), "connector": ((30, 62, 158), 0.42, 0), "sheet": ((206, 204, 194), 0.45, 0.1), "teal": ((104, 116, 112), 0.45, 0.1),
    "red": ((168, 40, 36), 0.45, 0), "brown": ((118, 66, 40), 0.5, 0), "tan": ((186, 150, 104), 0.55, 0), "orange": ((196, 108, 50), 0.5, 0), "filter": ((88, 92, 90), 0.85, 0.1), "blower": ((52, 58, 62), 0.45, 0.1),
}  # fmt: skip
METAL = {"alu": 0.36, "plate": 0.42, "gold": 0.42}


def new(w, h, k, c):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), c)
    return im, art.ImageDraw.Draw(im)


def mix(c, d, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c, d, strict=True))


def disc(d, x, y, r, k, c, edge=None):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c, outline=edge)


def screw(d, x, y, r, k, c=(204, 202, 192), slot=0.6):
    """Pan head with its shadow and slot, as the manual's figures show them."""
    disc(d, x + 0.25 * r, y + 0.35 * r, r * 1.08, k, (92, 88, 78))
    disc(d, x, y, r, k, c)
    disc(d, x - 0.2 * r, y - 0.2 * r, r * 0.55, k, mix(c, (255, 255, 255), 0.35))
    dx, dy = math.cos(slot) * r * 0.7, math.sin(slot) * r * 0.7
    d.line(
        ((x - dx) * k, (y - dy) * k, (x + dx) * k, (y + dy) * k), fill=(110, 106, 96), width=max(1, round(0.28 * r * k))
    )


def brushed(im, seed, amp=3.0):
    import numpy as np

    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype("float32")
    h, w = a.shape[:2]
    n = np.repeat(rng.normal(0, 1, (h, w // 40 + 1)), 40, axis=1)[:, :w] * amp
    return art.Image.fromarray(np.clip(a + n[..., None], 0, 255).astype("uint8"))


# --- wiring side ------------------------------------------------------------------------------------------------------


def strip(base, k=6):
    """Connector of one slot seen from the wiring side: 22 lugs in two staggered halves, 10 x 90 mm."""
    im, d = new(10, 90, k, base)
    for i in range(22):
        y = 1.4 + 3.96 * (i + 0.5)
        d.rectangle((0.6 * k, (y - 1.85) * k, 9.4 * k, (y + 1.55) * k), fill=mix(base, (0, 0, 0), 0.28))
        d.rectangle((0.6 * k, (y - 1.85) * k, 9.4 * k, (y - 1.45) * k), fill=mix(base, (255, 255, 255), 0.14))
        d.rectangle((3.4 * k, (y - 0.9) * k, 6.6 * k, (y + 0.8) * k), fill=(74, 66, 48))
        d.rectangle((2.9 * k, (y - 0.55) * k, 7.1 * k, (y + 0.45) * k), fill=(208, 199, 168))
        d.rectangle((4.3 * k, (y - 1.2) * k, 5.6 * k, (y + 1.1) * k), fill=(222, 216, 194))
    return im


def web(kind, seed=1, k=3.5):
    """Wiring of one panel painted over its 25 connectors, 381 x 90.3 mm: how thick it lies follows figure 2-3, each wire is free."""
    rng = random.Random(seed)
    w, h = li.PITCH * 25, li.BOX - 2 * li.RAIL + 0.8
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (9, 9, 11))
    s = strip(FLAT["strip"][0]).resize((round(9.6 * k), round(h * k)), art.Image.LANCZOS)
    s = s.point(lambda v: round(v * 0.8))
    slot = lambda n: li.PITCH * (n + 0.5)  # noqa: E731
    for n in range(25):
        im.paste(s, (round((slot(n) - 4.8) * k), 0))
    d = art.ImageDraw.Draw(im)
    tone = [FLAT[c][0] for c in ("white", "white", "white", "white", "wireyellow", "wireblue", "wiregrey", "wireblack")]
    if kind == "white":
        tone = tone[:1]
    lug = lambda: 2.5 + 3.96 * rng.randrange(22)  # noqa: E731

    def wire(p, t=1.45):
        c = mix(rng.choice(tone), (12, 12, 14), rng.uniform(0.04, 0.34))
        q = [(x * k, y * k) for x, y in p]
        d.line([(x + 2, y + 3) for x, y in q], fill=(6, 6, 9), width=round(t * k) + 1, joint="curve")
        d.line(q, fill=c, width=round(t * k), joint="curve")

    across, down, short = {
        "vert": (3, 95, 60),
        "mixed": (34, 55, 60),
        "horiz": (62, 34, 40),
        "sparse": (18, 12, 24),
        "white": (70, 8, 10),
    }[kind]
    jobs = ["d"] * (down // 2) + ["s"] * short + ["a"] * across
    rng.shuffle(jobs)
    for j in jobs + ["d"] * (down // 2):
        if j == "s":
            n, y = rng.randrange(24), lug()
            m, e = n + rng.choice((0, 1, 1)), y + rng.choice((-12, -8, 8, 12, 20))
            wire([(slot(n), y), ((slot(n) + slot(m)) / 2 + 3, (y + e) / 2), (slot(m), e)], 1.15)
        elif j == "a":
            n = rng.randrange(20)
            m = min(24, n + rng.choice((4, 6, 9, 12, 16, 20)))
            y = rng.gauss(46, 13) if kind != "white" else rng.uniform(22, 78)
            a, b, sag = slot(n) + rng.uniform(4, 8), slot(m) - rng.uniform(4, 8), rng.uniform(-1.5, 2)
            wire(
                [
                    (slot(n), lug()),
                    (a, y + rng.choice((-3, 3))),
                    (a + 3, y),
                    ((a + b) / 2, y + sag),
                    (b - 3, y),
                    (b, y + rng.choice((-4, 4))),
                    (slot(m), lug()),
                ]
            )
        else:  # beside a connector, off to the panel above or below
            n, up = rng.randrange(24), rng.random() < 0.5
            x, y = slot(n) + li.PITCH / 2 + rng.uniform(-2.6, 2.6), lug()
            e = -2 if up else h + 2
            g = 5 if up else -5
            wire(
                [
                    (slot(n + rng.randrange(2)), y),
                    (x, y - g),
                    (x + rng.uniform(-1, 1), (y + e) / 2),
                    (x + rng.uniform(-1, 1), e),
                ]
            )
    return im


WEBS = {"vert": 1, "mixed": 2, "mixed2": 3, "horiz": 4, "horiz2": 5, "sparse": 6, "white": 7}


def rail(k=4.4):
    """Bent edge of the mounting panel with a nut over every slot, 414 x 12 mm, x from the end with the switches."""
    c = FLAT["gold"][0]
    im, d = new(414, li.RAIL, k, c)
    d.rectangle((0, 0, im.width, 0.8 * k), fill=mix(c, (255, 255, 255), 0.35))
    d.rectangle((0, (li.RAIL - 1.1) * k, im.width, im.height), fill=mix(c, (0, 0, 0), 0.45))
    for n in range(25):
        x = li.SLOT1 - 48 + li.PITCH * n
        disc(d, x + 0.4, 6.4, 3.7, k, mix(c, (0, 0, 0), 0.4))
        p = [
            ((x + 3.5 * math.cos(a)) * k, (6 + 3.5 * math.sin(a)) * k) for a in (math.tau * i / 6 + n for i in range(6))
        ]
        d.polygon(p, fill=(196, 192, 178))
        disc(d, x, 6, 1.9, k, (150, 146, 132))
        disc(d, x - 0.3, 5.7, 1.0, k, (222, 220, 208))
    return im


def flange(k=4):
    """Screw flange of a mounting panel, 33 x 113.5 mm: slots open to the edge, screws, eyelets. The edge lies to the left."""
    c = FLAT["gold"][0]
    im, d = new(33, li.BOX, k, c)
    d.rectangle((0, 0, im.width, 0.7 * k), fill=mix(c, (255, 255, 255), 0.3))
    for z in (26.5, 87.0):
        d.rectangle((0, (z - 3.2) * k, 11 * k, (z + 3.2) * k), fill=(52, 50, 46))
        screw(d, 10.5, z, 5.6, k, slot=0.3 + z)
    for z in (12.0, 101.5):
        disc(d, 10.5, z, 4.6, k, mix(c, (255, 255, 255), 0.35))
        disc(d, 10.5, z, 3.3, k, mix(c, (0, 0, 0), 0.35))
        disc(d, 10.5, z, 2.3, k, (16, 16, 18))
    d.rectangle(((33 - 1.2) * k, 0, im.width, im.height), fill=mix(c, (0, 0, 0), 0.3))
    return im


def tag(s, k=8):
    """Engraved tag with the name of a panel, 17 x 9 mm."""
    im, d = new(17, 9, k, (214, 210, 194))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(120, 116, 104), width=2)
    d.text((8.5 * k, 4.6 * k), s, font=font("Barlow-Medium.ttf", 7.4 * k), fill=INK, anchor="mm")
    return im


def twist(a, b, k=4, turns=7, w=6.0, h=88.0):
    """Two wires twisted together, drawn over the length of one panel; it repeats."""
    im, d = new(w, h, k, (22, 22, 25))
    p = h / turns
    for i in range(im.height):
        t = (i / k) / p * math.tau
        x = w / 2 + (w / 2 - 1.5) * math.sin(t)
        for s, c in sorted(((math.cos(t), a), (-math.cos(t), b))):
            xx = x if c is a else w - x
            f = 0.62 + 0.38 * (s + 1) / 2
            d.line(((xx - 1.5) * k, i, (xx + 1.5) * k, i), fill=tuple(round(q * f) for q in c))
            d.line(
                ((xx - 0.6) * k, i, (xx + 0.1) * k, i), fill=mix(tuple(round(q * f) for q in c), (255, 255, 255), 0.2)
            )
    return im


def bunch(cols, k=4, w=8.0, h=88.0, seed=1):
    """Parallel wires laced into a bunch."""
    rng = random.Random(seed)
    im, d = new(w, h, k, (40, 38, 36))
    n = 7
    ph = [rng.uniform(0, 6) for _ in range(n)]
    for i in range(im.height):
        for j in range(n):
            x = (j + 0.5) * w / n + 0.35 * math.sin(i / im.height * math.tau + ph[j])
            c = cols[j % len(cols)]
            d.line(((x - 0.52) * k, i, (x + 0.52) * k, i), fill=mix(c, (0, 0, 0), 0.05 + 0.3 * (j in (0, n - 1))))
    return im


def label(k=4):
    im, d = new(118, 20, k, (226, 224, 212))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(160, 158, 146), width=1)
    return im


# --- rear -------------------------------------------------------------------------------------------------------------


def plug(k=5):
    """In-out connector on the rear of row E and F: a black block with rows of contacts in a light frame, 58 x 74 mm."""
    im, d = new(58, 74, k, PLATE)
    d.rounded_rectangle((3 * k, 9 * k, 55 * k, 66 * k), 4 * k, fill=(206, 202, 190), outline=(96, 92, 82), width=2)
    d.rounded_rectangle((5.5 * k, 11.5 * k, 52.5 * k, 63.5 * k), 3 * k, fill=(20, 20, 23))
    for r in range(11):
        for c in range(9):
            x, y = 10.6 + 4.6 * c + 2.3 * (r % 2), 15.5 + 4.4 * r
            if x < 50:
                disc(d, x, y, 0.95, k, (150, 140, 108))
    for x, y in ((9, 15), (49, 15), (9, 60), (49, 60), (9, 37.5), (49, 37.5)):
        disc(d, x, y, 2.0, k, (186, 182, 168))
    for y in (4.5, 69.5):  # spring clips
        d.rectangle((17 * k, (y - 2.6) * k, 41 * k, (y + 2.6) * k), fill=(150, 148, 138))
        d.rectangle((24 * k, (y - 3.6) * k, 34 * k, (y + 3.6) * k), fill=(212, 210, 200))
    return im


def cover(k=5):
    im, d = new(58, 74, k, PLATE)
    d.rectangle((9 * k, 15 * k, 49 * k, 60 * k), fill=(200, 196, 182), outline=(120, 116, 104))
    for x in (9, 49):
        for y in (15, 60):
            screw(d, x, y, 2.6, k)
    return im


def core(k=4):
    """The core bank from the rear: a woven cover of thread over the stack, in a light frame, 128 x 108 mm."""
    rng = random.Random(4)
    im, d = new(128, 108, k, (206, 200, 184))
    x0, y0, x1, y1 = 12, 5, 116, 103
    d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=(116, 92, 72))
    for i in range(round((y1 - y0) * k / 3)):
        for j in range(round((x1 - x0) * k / 5)):
            v = rng.uniform(-26, 30) + (12 if (i + j) % 2 else -12)
            c = tuple(max(0, min(255, round(q + v))) for q in (128, 102, 80))
            d.rectangle((x0 * k + j * 5, y0 * k + i * 3, x0 * k + j * 5 + 3, y0 * k + i * 3 + 1), fill=c)
    for x in (6, 122):
        for y in (7, 101):
            disc(d, x, y, 3.4, k, (110, 104, 92))
            disc(d, x, y, 1.9, k, (30, 30, 32))
    return im


def taper(k=4):
    """Field of taper pins with their wires in orange and brown, 198 x 90 mm (3H, slots 13 to 25)."""
    rng = random.Random(8)
    im, d = new(198, 90, k, (26, 24, 24))
    for c in range(13):
        x = 7.5 + 15.24 * c
        d.rectangle(((x - 4.5) * k, 0, (x + 4.5) * k, im.height), fill=(60, 40, 32))
        for r in range(22):
            disc(d, x, 3.2 + 3.96 * r, 1.0, k, (196, 184, 148))
    for _ in range(170):
        x, y = rng.uniform(4, 194), rng.uniform(3, 70)
        c = rng.choice(((206, 118, 56), (128, 76, 48), (206, 118, 56), (222, 214, 194)))
        p = [(x, y), (x + rng.uniform(-6, 6), y + 9), (x + rng.uniform(-10, 10), y + 20 + rng.uniform(0, 14))]
        d.line(
            [(a * k, b * k) for a, b in p],
            fill=mix(c, (0, 0, 0), rng.uniform(0, 0.3)),
            width=round(0.9 * k),
            joint="curve",
        )
    return im


# --- plates of the plenum doors, outside ------------------------------------------------------------------------------
PW = li.OPEN_Y[1] - li.OPEN_Y[0]  # 410


def heights():
    return {kind: zt - zb for b in li.BAYS for kind, zt, zb in li.plates(b)}


def plate(kind, k=2.1):
    """Outer face of a plate, read from the rear of the machine: figures 2-4, 5-4, 5-5."""
    h = heights()[kind] if kind != "blank" else 140
    im, d = new(PW, h, k, PLATE)
    im = brushed(im, len(kind) + sum(map(ord, kind)), 2.2)
    d = art.ImageDraw.Draw(im)
    S = lambda x, y, r=3.4: screw(d, x, y, r, k, slot=x * 0.7 + y)  # noqa: E731

    def words(s, x, y, w=None):
        f = font("Barlow-Medium.ttf", 6.6 * k)
        tw = f.getlength(s) / k + 4
        d.rectangle(
            ((x - tw / 2) * k, (y - 4) * k, (x + tw / 2) * k, (y + 4) * k),
            fill=(212, 208, 194),
            outline=(150, 146, 132),
        )
        d.text((x * k, y * k), s, font=f, fill=INK, anchor="mm")

    if kind == "813":
        q = PW / 546  # figure 5-4, pixels from the corner of the opening
        P = lambda x, y: ((x - 163) * q, (y - 229) * q)  # noqa: E731
        for x, y in (
            (347, 267),
            (347, 338),
            (347, 465),
            (347, 536),
            (464, 302),
            (464, 499),
            (239, 330),
            (254, 330),
            (239, 502),
            (254, 502),
        ):
            S(*P(x, y))
        for x in (552, 677):
            for y in (322, 372, 421, 600, 649, 698):
                S(*P(x, y))
        x0, y0 = P(415, 371)
        x1, y1 = P(479, 434)
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), 4 * k, fill=(20, 20, 22))
        for x in (x0 + 6, x1 - 6):
            for y in (y0 + 6, y1 - 6):
                S(x, y, 3.0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        disc(d, cx, cy, 19, k, (30, 30, 32), (90, 90, 88))
        d.rectangle(((cx - 8) * k, (cy - 4) * k, (cx + 8) * k, (cy + 1) * k), fill=(196, 194, 184))
        d.rectangle(((cx - 7) * k, (cy + 5) * k, (cx + 5) * k, (cy + 12) * k), fill=(212, 210, 200))
        d.text(
            ((cx - 1) * k, (cy + 8.6) * k),
            "HOURS",
            font=font("BarlowSemi-Medium.ttf", 4.4 * k),
            fill=(20, 20, 22),
            anchor="mm",
        )
        words("MEM", *P(447, 609))
        words("POWER", *P(447, 619.5))
        for x in (392, 419, 447, 474, 502):
            S(*P(x, 646))
            S(*P(x, 720))
        for s, x in (("MAIN", 423), ("POWER", 423), ("PUNCH", 489.5), ("POWER", 489.5)):
            words(s, *P(x, 739 if s != "POWER" else 749))
    elif kind in ("734", "mc"):
        q = PW / 548  # figure 5-5
        oy = 299 if kind == "734" else 585
        P = lambda x, y: ((x - 178) * q, (y - oy) * q)  # noqa: E731
        if kind == "734":
            for x, y in ((608, 321), (708, 321), (608, 460), (708, 460), (445, 356), (555, 356), (500, 453)):
                S(*P(x, y), 4.2)
            S(*P(208, 463), 2.6)
            S(*P(300, 554), 2.6)
            x, y = P(313, 468)
            words("MARGINAL CHECK", x, y)
        else:
            for x in (203, 215, 675, 687):
                S(*P(x, 595), 2.8)
                S(*P(x, 716), 2.8)
            cx, cy = P(320, 657)
            f = font("Barlow-Medium.ttf", 5.6 * k)
            for i, s in enumerate(("+10MC", "OFF", "-15MC")):
                a = math.radians(-90 + (i - 1) * 52)
                t = art.Image.new("RGBA", (round(26 * k), round(9 * k)), (212, 208, 194, 255))
                art.ImageDraw.Draw(t).text((13 * k, 4.5 * k), s, font=f, fill=INK, anchor="mm")
                t = t.rotate(-(i - 1) * 52, expand=True, resample=art.Image.BICUBIC)
                im.paste(
                    t,
                    (
                        round((cx + 31 * math.cos(a)) * k - t.width / 2),
                        round((cy + 31 * math.sin(a)) * k - t.height / 2),
                    ),
                    t,
                )
            for x, a, b in ((422, "SENSE", "AMP"), (477, "FEED", "HOLE"), (532, "INFO", "HOLES")):
                u, v = P(x, 678)
                words(a, u, v - 1)
                words(b, u, v + 5)
    elif kind in ("728", "742"):
        # figure 2-4, bay 3: 353 px across the opening
        q = PW / 353
        X = (134, 210, 288, 397, 459) if kind == "728" else (127, 203, 282, 390, 455)
        for i, x in enumerate(X):
            for y in (20, 103):
                S((x - 117) * q, y * h / 177, 3.6)
            if i in (1, 2, 3) and i < 3:
                S((x - 117) * q, 82 * h / 177, 3.0)
                S((x - 117) * q, 160 * h / 177, 3.0)
        for y in (82, 160):
            S((348 - 117) * q, y * h / 177, 3.0)
        for y in (20, 48, 103, 131, 160) if kind == "728" else (36, 148):
            x = (370 - 117) * q
            disc(d, x + 0.8, y * h / 177 + 1, 6.6, k, (84, 80, 72))
            disc(d, x, y * h / 177, 6, k, (120, 114, 102))
            disc(d, x - 1, y * h / 177 - 1, 3.0, k, (206, 202, 190))
    elif kind == "735":
        q = PW / 353
        for x, y in ((155, 58), (155, 170), (155, 277), (454, 20), (456, 205), (456, 312)):
            S((x - 117) * q, y * h / 320, 3.6)
        for x in (231, 264, 296, 328, 360, 392, 425, 457):
            S((x - 117) * q, 168 * h / 320, 5.6)
    elif kind == "812":
        q = PW / 353
        for x, y in (
            (8, 65),
            (8, 78),
            (50, 65),
            (50, 78),
            (72, 65),
            (72, 78),
            (112, 65),
            (112, 78),
            (160, 80),
            (200, 108),
            (290, 80),
            (292, 108),
            (325, 20),
            (325, 128),
        ):
            S(x * q, y * h / 136, 3.4)
    else:
        for x in (9, PW - 9):
            for y in (10, h - 10):
                S(x, y, 2.4)
    return im


def meter(k=4.6):
    """Voltmeter of the marginal check supply, 88 x 90 mm (figure 5-5)."""
    im, d = new(88, 90, k, (206, 204, 196))
    d.rounded_rectangle((4 * k, 4 * k, 84 * k, 86 * k), 6 * k, fill=(230, 228, 216))
    cx, cy = 44, 66
    for i in range(31):
        a = math.radians(-150 + 4 * i)
        r1 = 47 if i % 5 == 0 else 44
        d.line(
            [((cx + r * math.cos(a)) * k, (cy + r * math.sin(a)) * k) for r in (41, r1)],
            fill=INK,
            width=max(1, round(0.5 * k)),
        )
        if i % 5 == 0:
            d.text(
                (
                    (cx + (39 + 14 * abs(math.sin(a)) ** 2) * math.cos(a)) * k,
                    (cy + 53 * math.sin(a) + 6 * abs(math.cos(a)) ** 3) * k,
                ),
                str(i),
                font=font("Barlow-Medium.ttf", 7 * k),
                fill=INK,
                anchor="mm",
            )
    d.text((44 * k, 40 * k), "D-C VOLTS", font=font("Barlow-Medium.ttf", 7 * k), fill=INK, anchor="mm")
    a = math.radians(-150)
    d.line(
        (cx * k, cy * k, (cx + 45 * math.cos(a)) * k, (cy + 45 * math.sin(a)) * k),
        fill=(20, 20, 22),
        width=round(0.8 * k),
    )
    d.polygon([(20 * k, 51 * k), (68 * k, 51 * k), (77 * k, 84 * k), (11 * k, 84 * k)], fill=(34, 34, 36))
    for i in range(9):
        y = 54 + 3.4 * i
        d.line((13 * k, y * k, 75 * k, y * k), fill=(70, 70, 72), width=round(0.8 * k))
    disc(d, 44, 74, 5.5, k, (22, 22, 24), (90, 90, 90))
    return im


def breakers(k=4.5):
    """Five circuit breakers in a row, 104 x 41 mm (figure 5-4)."""
    im, d = new(104, 41, k, (24, 24, 27))
    for i in range(5):
        x = 11.5 + 20.3 * i
        d.rectangle(((x - 9.6) * k, 1 * k, (x + 9.6) * k, 40 * k), outline=(58, 58, 60), width=2)
        d.rectangle(((x - 6.5) * k, 11 * k, (x + 6.5) * k, 32 * k), fill=(12, 12, 14))
        d.text((x * k, 18 * k), "OFF", font=font("BarlowSemi-Medium.ttf", 5 * k), fill=(226, 224, 214), anchor="mm")
    d.rectangle((5 * k, 33 * k, 37 * k, 35.5 * k), fill=(150, 148, 140))
    return im


# --- inside of the doors ----------------------------------------------------------------------------------------------


def candisc(k=5):
    """End of a large capacitor: black disc with two terminals in a rolled rim, 66 mm."""
    im, d = new(66, 66, k, (184, 184, 180))
    disc(d, 33, 33, 32.6, k, (206, 206, 202))
    disc(d, 33, 33, 30.0, k, (120, 120, 118))
    disc(d, 33, 33, 28.6, k, (26, 26, 28))
    for y in (21, 45):
        disc(d, 33.8, y + 0.8, 4.4, k, (8, 8, 9))
        disc(d, 33, y, 4.0, k, (190, 186, 172))
        disc(d, 32.4, y - 0.6, 2.0, k, (232, 230, 220))
    return im


def terminals(n, k=4):
    im, d = new(26, 11 * n, k, (26, 26, 28))
    for i in range(n):
        y = 11 * i + 5.5
        d.line((0, 11 * i * k, im.width, 11 * i * k), fill=(70, 70, 72), width=2)
        for x in (8, 18):
            screw(d, x, y, 3.2, k, slot=i)
    return im


def relay(k=3.6):
    """Three-pole contactor from the inside, 88 x 62 mm: three light marks and screw terminals."""
    im, d = new(88, 62, k, (28, 28, 31))
    for i in range(3):
        y = 11 + 20 * i
        d.rectangle((8 * k, (y - 6) * k, 32 * k, (y + 6) * k), fill=(224, 222, 208))
        for x in (48, 66, 80):
            screw(d, x, y, 3.6, k, slot=i + x)
    return im


def supplylabel(k=4):
    im, d = new(34, 90, k, (28, 28, 31))
    d.rectangle((2 * k, 2 * k, 32 * k, 60 * k), fill=(216, 214, 202))
    d.rectangle((2 * k, 60 * k, 32 * k, 88 * k), fill=(134, 132, 124))
    return im


def regulator(k=4.5):
    """Etched board of the memory supply 735 in its socket, 128 x 88 mm (figure 2-6)."""
    im, d = new(128, 88, k, FLAT["board"][0])
    rng = random.Random(3)
    ma.tracks(d, k, 128, 88, rng, 26, (176, 150, 96))
    d.rectangle((0, 0, 14 * k, im.height), fill=(34, 34, 37))
    for i in range(22):
        d.rectangle((14 * k, (3 + 3.8 * i) * k, 20 * k, (5.2 + 3.8 * i) * k), fill=(214, 206, 176))
    return im


def heatsink(k=3):
    im, d = new(150, 100, k, (22, 22, 24))
    for i in range(30):
        x = 5 * i + 2.5
        d.line((x * k, 0, x * k, im.height), fill=(44, 44, 47), width=round(1.2 * k))
    return im


def weave(k=2.4):
    """Air filter: a mat of metal wool, 254 x 254 mm."""
    rng = random.Random(6)
    im, d = new(120, 120, k, (74, 78, 76))
    for _ in range(3200):
        x, y, a = rng.uniform(0, 120), rng.uniform(0, 120), rng.uniform(0, 6.3)
        c = rng.randint(70, 168)
        d.line((x * k, y * k, (x + 5 * math.cos(a)) * k, (y + 5 * math.sin(a)) * k), fill=(c, c + 3, c))
    return im


def tapeholes(k=6):
    """Punched tape, 25.4 x 60 mm."""
    rng = random.Random(9)
    im, d = new(25.4, 60, k, (212, 198, 132))
    for i in range(23):
        y = 1.6 + 2.54 * i
        disc(d, 10.9, y, 0.6, k, (40, 38, 34))
        for x in (3.3, 5.8, 8.4, 13.5, 16.0, 18.5, 21.1, 23.6):
            if rng.random() < 0.42:
                disc(d, x, y, 0.92, k, (40, 38, 34))
    return im


def face735(k=2.5):
    """Holes and lugs in the plate behind the memory supply, 200 x 90 mm."""
    im, d = new(200, 90, k, FLAT["plateback"][0])
    for i in range(6):
        x = 18 + 32 * i
        disc(d, x, 24, 9, k, (20, 20, 22))
        disc(d, x, 66, 9, k, (20, 20, 22))
        d.rounded_rectangle(((x - 10) * k, 41 * k, (x + 10) * k, 50 * k), 3 * k, fill=(34, 34, 36))
        screw(d, x - 13, 45, 3.6, k)
    return im


def artwork(a):
    W, Y, B, K, G = (FLAT[n][0] for n in ("white", "wireyellow", "wireblue", "wireblack", "wiregrey"))
    names = [li.NAMES.get((b, r), b + r) for b, rows in li.MAP.items() for r in rows]
    pics = [
        *(("p_" + n, plate(n)) for n in ("813", "735", "734", "mc", "728", "742", "812", "blank")),
        *(("e_" + t, ma.edge(t)) for t in li.types()),
        *ma.faces(), *(("web_" + n, web(n.rstrip("2"), q)) for n, q in WEBS.items()),
        ("strip", strip(FLAT["strip"][0])), ("stripbrown", strip(FLAT["stripbrown"][0])), ("rail", rail()), ("flange", flange()), ("label", label()), *(("t_" + n, tag(n)) for n in names),
        ("tw_bw", twist(W, K)), ("tw_wy", twist(W, Y)), ("tw_wb", twist(W, B)), ("bu_w", bunch((W, W, (204, 198, 180)))), ("bu_mix", bunch((W, G, Y, W, B), seed=3)), ("bu_dark", bunch((K, W, K, G), seed=5)),
        ("plug", plug()), ("cover", cover()), ("core", core()), ("taper", taper()), ("meter", meter()), ("breakers", breakers()), ("candisc", candisc()), ("term10", terminals(12)), ("relay", relay()), ("slabel", supplylabel()),
        ("regulator", regulator()), ("heatsink", heatsink()), ("weave", weave()), ("tape", tapeholes()), ("face735", face735()),
    ]  # fmt: skip
    print("[hq] inside art", sum(p.width * p.height for _, p in pics) / 1e6, "Mpx", flush=True)
    uv, rects = ia.pack(pics, f"{a}/pdp1_inside.png", SIZE, {n: c for n, (c, _, _) in FLAT.items()})
    shine = art.Image.new("RGB", SIZE, (255, 140, 0))
    d = art.ImageDraw.Draw(shine)
    for n, (_, rough, metal) in FLAT.items():
        x, y = uv[n][0] * SIZE[0], (1 - uv[n][1]) * SIZE[1]
        d.rectangle((x - 13, y - 13, x + 13, y + 13), fill=(255, round(rough * 255), round(metal * 255)))
    for n, (u0, v0, u1, v1) in ((n, r[0]) for n, r in rects.items()):
        metal = 0.55 if n.startswith("e_") else 0.35 if n.startswith("p_") or n in ("rail", "flange") else 0
        if metal:
            d.rectangle(
                (u0 * SIZE[0], (1 - v1) * SIZE[1], u1 * SIZE[0], (1 - v0) * SIZE[1]),
                fill=(255, 102, round(metal * 255)),
            )
    shine.save(f"{a}/pdp1_inside_shine.png")
    return {"in_uv": uv, "in": rects}


__all__ = ["artwork", "spaced"]
