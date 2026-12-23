"""Printed matter for the inside of the Archimedes 310: main board, ROM carrier, backplane, chip tops, labels.

One opaque atlas, `arc_inside.png`, serves every inner part. Nothing is taken from a picture: the boards are drawn from
the places in arc310_layout.py and the wording is set anew. Serial numbers, dates of single machines and stickers of
sellers are left out. The solder sides are ESTIMATES except for the pads.
"""

import math
import random

import art
from bits import PATCHES

from machines import arc310_layout as lay
from machines.ibm5160_open_art import mix, pack, words
from machines.iigs_inart import Sheet, cap, resistor, solder, via
from machines.iigs_tracks import Taken

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

MASK, TRACK, GROUND, SILK = (22, 42, 38), (152, 178, 116), (150, 196, 104), (226, 230, 224)
GREEN, GREENLINE, TIN = (14, 96, 74), (54, 150, 116), (186, 188, 180)
COLOURS = {
    **PATCHES, "chip": (46, 46, 49), "socket": (52, 46, 46), "tin": (190, 189, 182), "contact": (196, 178, 130), "pcbedge": (52, 74, 48), "bpedge": (30, 110, 82), "cream": (222, 214, 192), "nylon": (228, 226, 214),
    "brown": (106, 44, 30), "orange": (222, 138, 36), "yellow": (232, 176, 44), "filmy": (238, 178, 34), "teal": (104, 160, 152), "greydark": (92, 92, 100), "bluecap": (36, 92, 170), "bluesleeve": (44, 62, 92),
    "ribbon": (150, 150, 152), "wred": (184, 36, 28), "wyellow": (216, 168, 28), "wblack": (28, 28, 30), "wmauve": (106, 74, 154), "wwhite": (226, 224, 214), "wgreen": (52, 140, 74), "faston": (206, 140, 124),
    "redglass": (150, 50, 34), "zinc": (176, 180, 182), "sheet": (158, 161, 163), "paint": (112, 114, 116), "fan": (30, 30, 32), "blade": (46, 46, 49), "hole": (12, 12, 13), "copper": (178, 104, 62), "cell": (32, 33, 36), "cone": (34, 34, 35),
    "magnet": (72, 72, 76), "mask": MASK, "grommet": (24, 24, 25), "green": GREEN, "drivepcb": (30, 88, 60), "white": (232, 231, 225), "seal": (214, 208, 190), "can": (176, 168, 152), "paper": (214, 210, 198),
}  # fmt: skip
K = {"board": 9.0, "board_b": 4.4, "carrier": 9.0, "carrier_b": 5.0, "back": 8.0, "back_b": 6.0}


def dip_pins(x, y, n, row, turned=0):
    for i in range(n // 2):
        for s in (-1, 1):
            a, b = s * row / 2, (i - (n / 2 - 1) / 2) * 2.54
            yield (x + b, y + a) if turned else (x + a, y + b)


def grid(x, y, n, rows, pitch=2.54, turned=0):
    """`n` places along the machine (across it if turned) in `rows` rows."""
    for i in range(n):
        for j in range(rows):
            a, b = (j - (rows - 1) / 2) * 2.54, (i - (n - 1) / 2) * pitch
            yield (x + b, y + a) if turned else (x + a, y + b)


def resistors():
    """Every resistor lying flat: (x, y, 1 if its length runs across the machine, kind)."""
    for py, a, b, n, kind in lay.ROWS_PX:
        for i in range(n):
            yield *lay.mm(a + (b - a) * i / (n - 1), py), 1, kind
    for px, a, b, n, kind in lay.ROWS_PY:
        for i in range(n):
            yield *lay.mm(px, a + (b - a) * i / max(n - 1, 1)), 0, kind
    for px, py, kind in lay.SINGLE:
        yield *lay.mm(px, py), 1, kind


def pins():
    """Every plated hole that carries a lead."""
    for px, py, n, row, turned, _ in lay.DIPS.values():
        yield from dip_pins(*lay.mm(px, py), n, row, turned)
    for px, py, n, row, _ in lay.EMPTY:
        yield from dip_pins(*lay.mm(px, py), n, row)
    for px, py, _, n, _, _ in lay.SET.values():
        x, y = lay.mm(px, py)
        for i in range(n):  # two staggered rows on each side
            q, r = (i - (n - 1) / 2) * 1.27, n * 0.635 + (1.6 if i % 2 else 4.1)
            yield from ((x + q, y + r), (x + q, y - r), (x + r, y + q), (x - r, y + q))
    for px, py, n, rows, _ in lay.PADS:
        yield from grid(*lay.mm(px, py), n, rows, turned=1)
    for px in lay.PL3[1]:
        yield from (lay.mm(px, lay.PL3[2] + s * 12.8) for s in (-1, 1))
    yield from (lay.mm(lay.RP1[0], lay.RP1[1] + 25.7 * i) for i in range(-4, 5))
    yield from grid(*lay.mm(*lay.SK7), 32, 3, turned=1)
    yield from grid(*lay.mm(*lay.SK11), 17, 2, turned=1)
    yield from grid(*lay.mm(*lay.SK5), 17, 1)
    for px, py in lay.ROMS:
        yield from dip_pins(*lay.mm(px, py), 32, 15.24)
    for x, y, across, _ in resistors():
        yield from (((x - 5.1, y), (x + 5.1, y)) if across else ((x, y - 5.1), (x, y + 5.1)))
    for px, py, along in lay.CAPS:
        x, y = lay.mm(px, py)
        yield from (((x, y - 3.8), (x, y + 3.8)) if along else ((x - 3.8, y), (x + 3.8, y)))
    for px, py, _ in lay.TANT:
        x, y = lay.mm(px, py)
        yield from ((x - 1.3, y), (x + 1.3, y))
    for (x, z), n in ((lay_xz, n) for lay_xz, n in (((93.8, 390), 5), ((43.6, 390), 5), ((-17.6, 390), 13))):
        yield from grid(x, z, n, 2, 2.77, 1)


def bundle(sh, taken, n, pitch, path, col, w=0.32):
    """Parallel tracks along a path in photo pixels, corners mitred."""
    q = [lay.mm(*p) for p in path]
    for i in range(n):
        o, out = (i - (n - 1) / 2) * pitch / 10, []
        for j, (x, y) in enumerate(q):
            nrm = []
            for a, b in ((j - 1, j), (j, j + 1)):
                if 0 <= a and b < len(q):
                    dx, dy = q[b][0] - q[a][0], q[b][1] - q[a][1]
                    ln = math.hypot(dx, dy) or 1
                    nrm.append((-dy / ln, dx / ln))
            mx, my = sum(v[0] for v in nrm), sum(v[1] for v in nrm)
            s = 2 / max(mx * mx + my * my, 0.6) if len(nrm) > 1 else 1
            out.append((x + mx * o * s, y + my * o * s))
        if taken.free(out):
            sh.line(out, col, w)
            for x, y in (out[0], out[-1]):
                via(sh, x, y)


def links(sh, taken, rng, spots, n, col, reach=14):
    """Short tracks from pads, bent at 45 degrees, none over another."""
    for _ in range(n):
        x, y = rng.choice(spots)
        dx, dy = rng.choice((-1, 1)) * rng.uniform(2, reach * 0.7), rng.choice((-1, 1)) * rng.uniform(3, reach)
        c = min(abs(dx), abs(dy))
        p = [(x, y), (x + math.copysign(c, dx), y + math.copysign(c, dy)), (x + dx, y + dy)]
        if taken.free(p):
            sh.line(p, col, 0.3)
            via(sh, x + dx, y + dy)


def board():
    sh = Sheet(lay.X0, lay.Y0, lay.X1, lay.Y1, K["board"], MASK)
    rng = random.Random(1987)
    for x0, y0, x1, y1 in lay.GROUND:
        sh.rect(*lay.mm(x0, y0), *lay.mm(x1, y1), fill=mix(MASK, GROUND, 0.7 if x0 < 3000 else 0.3))
    taken, spots = Taken(sh), list(pins())
    for i in range(32):  # the expansion bus fans out from its connector on both sides
        x, y = lay.mm(1767, 78 + i * 25.4)
        for s, ln in ((1, 9 + (i % 4) * 1.4), (-1, 8 + (i % 5) * 1.6)):
            taken.free([(x, y + 4 * s), (x, y + ln * s)])
            sh.line([(x, y + 4 * s), (x, y + ln * s)], mix(MASK, TRACK, 0.9), 0.3)
    for n, pitch, path in lay.BUNDLES:
        bundle(sh, taken, n, pitch, path, mix(MASK, TRACK, rng.uniform(0.7, 1.0)))
    for _ in range(900):  # small groups between the parts, as thick on the real board as there is room
        x, y = rng.uniform(150, 3380), rng.uniform(20, 2350)
        s, t, u = rng.choice((-1, 1)), rng.uniform(60, 330), rng.uniform(30, 160)
        p = [(x, y), (x + t, y), (x + t + u, y + s * u), (x + t + u, y + s * (u + t * 0.6))]
        p = p if rng.random() < 0.6 else [(x + (b - y), y + (a - x)) for a, b in p]
        if all(140 < a < 3410 and 10 < b < 2360 for a, b in p):
            bundle(sh, taken, rng.choice((2, 3, 4, 6)), 13, p, mix(MASK, TRACK, rng.uniform(0.6, 1.0)))
    links(sh, taken, rng, spots, 2200, mix(MASK, TRACK, 0.85))
    for _ in range(420):
        via(sh, *lay.mm(rng.uniform(300, 3350), rng.uniform(30, 2330)))
    for x, y in spots:
        sh.dot(x, y, 0.8, fill=TIN)
    silk(sh)
    for px, py in lay.HOLES:
        sh.dot(*lay.mm(px, py), 3.6, fill=mix(MASK, GROUND, 0.5))
    return sh.im


def frame(sh, x, y, w, h):
    sh.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, outline=SILK, width=3)


def silk(sh):
    for px, py, n, row, name in lay.EMPTY:
        x, y = lay.mm(px, py)
        w, h = row - 2.2, n * 1.27 + 0.8
        frame(sh, x, y, w, h)
        a, b = sh.px(x, y + h / 2)
        r = 1.1 * sh.k
        sh.d.arc((a - r, b - r, a + r, b + r), 0, 180, fill=SILK, width=3)
        sh.text(x + row / 2 + 1.7, y - n * 0.3, name, 1.7, -90)
    for px, py, n, rows, _ in lay.PADS:
        frame(sh, *lay.mm(px, py), n * 2.54 + 1.4, rows * 2.54 + 1.0)
    for n, (px, py, c, row, turned, _) in lay.DIPS.items():
        if int(n[2:]) < 49 or n == "IC68":
            x, y = lay.mm(px, py)
            off = row / 2 + 1.9
            sh.text(*((x - c * 0.635 - 1.6, y) if turned else (x + off, y - c * 0.5)), n, 1.6, 0 if turned else -90)
    for px, py, d in lay.TANT:
        x, y = lay.mm(px, py)
        sh.dot(x, y, d / 2 + 0.9, outline=SILK, width=3)
        sh.text(x + d / 2 + 0.6, y + d / 2 + 0.6, "+", 2.2, -90)
    for px, py, *_, n in lay.TAGS:
        frame(sh, *lay.mm(px, py), *((4.0, 9.4) if n == "PL8" else (9.4, 4.0)))
    for px, py, _ in lay.TO92:
        sh.dot(*lay.mm(px, py), 3.3, outline=SILK, width=3)
    frame(sh, *lay.mm(sum(lay.PL3[1]) / 4, lay.PL3[2]), 5.4, 10.6)
    frame(sh, *lay.mm(*lay.RP1), 24.0, 3.2)
    for x0, y0, x1, y1 in (
        (2430, 1845, 2434, 1846),
        (2380, 2125, 2470, 2230),
        (2280, 2228, 2460, 2262),
    ):  # outlines of absent resistors
        for i in range(4):
            a, b = lay.mm(x0, y0 + 30 * i), lay.mm(x1 + 70, y1)
            sh.line([(a[0], a[1]), (a[0], b[1])], SILK, 0.3)
    for px, py, s, mm, turn in lay.SILK:
        sh.text(*lay.mm(px, py), s, mm, -90 + turn, spec="DejaVu Sans Mono" if mm == 2.5 else "Nimbus Sans")
    acorn(sh, *lay.mm(3066, 2140), 3.4, SILK, -90)


def acorn(sh, x, y, r, ink, turn=0):
    """The maker's acorn: dome, gap, cup, twig; `turn` as for text."""
    a = math.radians(turn)

    def at(u, v):
        return x + (u * math.cos(a) - v * math.sin(a)) * r, y + (u * math.sin(a) + v * math.cos(a)) * r

    def shape(pts):
        sh.d.polygon([sh.px(*at(*p)) for p in pts], fill=ink)

    n = 14
    shape([(0.62 * math.cos(math.pi * i / n), 0.1 + 0.95 * math.sin(math.pi * i / n)) for i in range(n + 1)])
    shape([(0.72 * math.cos(math.pi * i / n), -0.04 - 0.55 * math.sin(math.pi * i / n)) for i in range(n + 1)])
    shape([(-0.1, -0.5), (0.1, -0.5), (0.45, -1.0), (0.3, -1.06)])


def back_board():
    sh = Sheet(lay.X0, lay.Y0, lay.X1, lay.Y1, K["board_b"], MASK)
    solder(sh, pins(), MASK, TRACK, 7, 500)
    rng = random.Random(3)
    for _ in range(700):
        sh.dot(rng.uniform(lay.X0 + 3, lay.X1 - 3), rng.uniform(lay.Y0 + 6, lay.Y1 - 3), 0.45, fill=TIN)
    return sh.im.transpose(Image.FLIP_LEFT_RIGHT)


def carrier_span():
    a, b, c, d = lay.CARRIER
    (x1, y1), (x0, y0) = lay.mm(a, c), lay.mm(b, d)
    return x0, y0, x1, y1


def carrier(back=False):
    """Board that takes four 32-pin ROMs into the four sockets of the first ones."""
    span = carrier_span()
    sh = Sheet(*span, K["carrier_b" if back else "carrier"], GREEN)
    spots = [p for q in lay.ROMS for p in dip_pins(*lay.mm(*q), 32, 15.24)]
    if back:
        solder(sh, spots, GREEN, GREENLINE, 5, 60)
        return sh.im.transpose(Image.FLIP_LEFT_RIGHT)
    links(sh, Taken(sh), random.Random(31), spots, 260, mix(GREEN, GREENLINE, 0.8), 9)
    x0, y0, x1, y1 = span
    sh.line([(x0 + 2, y0 + 1.2), (x1 - 1, y0 + 1.2)], GROUND, 1.4)
    for x, y in spots:
        sh.dot(x, y, 0.8, fill=TIN)
    for px, s in ((1335, "J1"), (1425, "J2"), (1555, "J3")):
        sh.text(lay.mm(px, 868)[0] + 3.6, lay.mm(px, 868)[1], s, 1.8, -90)
    return sh.im


def backplane(back=False):
    """0176,040: two card sockets on the rear side, three supply tags. Seen from the rear, so +x is on the left."""
    x0, x1, _, z0, z1 = lay.BP
    sh = Sheet(-x1, z0, -x0, z1, K["back_b" if back else "back"], GREEN)
    rng = random.Random(40)
    rows = [z + d for z in (*lay.BP_SOCKETS, 34.4) for d in (-2.54, 0, 2.54)]
    holes = [(-(114.1 + (i - 15.5) * 2.54), z) for i in range(32) for z in rows]
    if not back:
        for i in range(32):
            x = holes[i * 9][0]
            sh.line([(x, 71), (x, 64), (x + 1.27, 62.7), (x + 1.27, 56), (x, 54.7), (x, 51)], GREENLINE, 0.4)
        for x, z, *_ in lay.BP_TAGS:
            sh.line([(-73, z + 6), (-60, z + 6), (-x - 9, z), (-x, z)], GREENLINE, 1.5)
        for i in range(5):
            sh.line([(-72, 77.4 - i), (-32, 77.4 - i), (-29 + i, 74.4)], GREENLINE, 0.35)
        sh.rect(-156.6, 30.0, -71.6, 38.6, outline=SILK, width=3)
        for x, z, _, s in lay.BP_TAGS:
            frame(sh, -x, z, 9.0, 4.8)
            sh.text(-x - 9.4, z + 2.4, s, 2.6)
        for i, s in enumerate(("ACORN COMPUTERS", "PROJECT A", "0176,040 ISS.1")):
            sh.text(-103 - (0, 7.4, 3.0)[i], 65.6 - 3.5 * i, s, 2.6, spec="DejaVu Sans Mono")
        acorn(sh, -127, 62, 3.6, SILK)
        for x, z, s, mm in (
            (-51, 61.5, "TIP 1 94V0", 2.2),
            (-52, 49, "0176,040", 2.2),
            (-51, 45, "SIDE.1.ISS.1", 2.2),
            (-66.5, 34.4, "SK1", 2.8),
            (-23, 74.0, "IC1", 1.8),
            (-76.4, 56.5, "32", 1.8),
            (-150, 57, "1", 1.8),
        ):
            sh.text(x, z, s, mm)
    else:
        for _ in range(30):
            x, z = rng.choice(holes)
            sh.line([(x, z), (x, z - 5), (x + 4, z - 9)], GREENLINE, 0.4)
        sh.rect(-124, 55, -78, 66, fill=(226, 226, 220))
        sh.text(-101, 60.5, "25-AKA01", 3.4, 180, (90, 90, 92))
    for x, z in holes:
        sh.dot(x, z, 0.85, fill=TIN)
        sh.dot(x, z, 0.35, fill=(120, 122, 116))
    for x, z, *_ in lay.BP_TAGS:
        for s in (-2, 2):
            sh.dot(-x + s, z, 1.5, fill=TIN)
    for p in dip_pins(-19.5, 67.8, 16, 7.62, 1):
        sh.dot(*p, 0.8, fill=TIN)
    return sh.im.transpose(Image.FLIP_LEFT_RIGHT) if back else sh.im


def dip_top(n, row, rows):
    """Lid of a chip: reads along the machine towards the front, the end of pin 1 at the rear."""
    ln, w = n * 1.27 + 1.0, row - 2.0
    im = cap(ln, w, rows, 11 if n > 20 else 12, dots=[(2.6, w * 0.24, 0.7)], mm=1.5 if row < 9 else 1.9)
    d, k = ImageDraw.Draw(im), im.width / ln
    d.rectangle((0, 0, 1.4 * k, im.height), fill=(66, 66, 69))
    d.ellipse((-1.1 * k, (w / 2 - 1.1) * k, 1.1 * k, (w / 2 + 1.1) * k), fill=(18, 18, 19))
    return im.rotate(-90, expand=True)


def maker_ball(d, x, y, r, ink):
    """VLSI's ball: a disc with slanting stripes."""
    d.ellipse((x - r, y - r, x + r, y + r), fill=ink)
    for i in (-0.36, -0.04, 0.28):
        a, b = (x + (i - 0.42) * r, y - 0.62 * r), (x + (i + 0.3) * r, y + 0.62 * r)
        d.line((*a, *b), fill=COLOURS["chip"], width=max(2, round(r * 0.13)))


def set_top(side, rows, turned, k=16):
    """Lid of a chip of the set: large maker's name over the lines, or a small ball at the left of them."""
    im, ink = Image.new("RGB", (round(side * k),) * 2, COLOURS["chip"]), (134, 136, 140)
    d = ImageDraw.Draw(im)

    def put(s, x, y, mm, spec):
        t = art.text(s, spec, mm * k * 1.37, ink, 1)
        im.paste(t, (round(x * k), round(y * k - t.height / 2)), t)

    c = side / 2
    if turned:
        maker_ball(d, (c - 6.2) * k, (c - 1.0) * k, 1.5 * k, ink)
        for i, s in enumerate(rows):
            put(s, c - 4.5, c - 2.2 + 1.65 * i, 1.15, "DejaVu Sans Mono")
        return im.rotate(180)
    maker_ball(d, (c - 5.6) * k, (c - 5.0) * k, 2.2 * k, ink)
    put("VLSI", c - 2.6, c - 5.0, 3.5, "Nimbus Roman")
    for i, s in enumerate(rows):
        put(s, c - 9.2, c + 0.4 + 1.85 * i, 1.35, "DejaVu Sans Mono")
    return im


def rom_top(i, k=11):
    """White paper label on the lid of a ROM."""
    ln, w = 41.6, 13.2
    im = Image.new("RGB", (round(ln * k), round(w * k)), COLOURS["chip"])
    d = ImageDraw.Draw(im)
    d.rectangle((4.2 * k, 0.5 * k, 37.6 * k, (w - 0.5) * k), fill=(234, 234, 230))
    for j, s in enumerate(("RISC OS 3.11", f"ROM {i}")):
        words(im, k, w, 21, w - 4.6 - 4.2 * j, s, 2.2, (34, 34, 36))
    return im.rotate(90, expand=True)


def caution(w=70.0, h=46.0, k=8):
    """Label of the supply: maker and part number in black, the warning in red."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (222, 220, 218))
    red, ink = (186, 30, 40), (24, 24, 28)
    words(im, k, h, w / 2, h - 3.6, "CAUTION", 3.4, red)
    for i, s in enumerate(
        (
            "HIGH VOLTAGES ARE STORED ON",
            "COMPONENTS WITHIN POWER SUPPLY.",
            "DO NOT PUSH OR DANGLE OBJECTS",
            "THROUGH VENT SLOTS, NO USER",
            "SERVICABLE PARTS WITHIN THIS",
            "POWER SUPPLY. DO NOT REMOVE UNIT",
        )
    ):
        words(im, k, h, w / 2, h - 8.2 - 3.1 * i, s, 1.9, red)
    words(im, k, h, w / 2 - 6, 17.0, "ACORN", 4.2, ink, spec="Nimbus Roman:bold")
    words(im, k, h, w / 2 + 15, 17.0, "COMPUTERS LTD.", 1.8, ink, spec="Nimbus Roman")
    words(im, k, h, w / 2 - 4, 11.4, "P/N:0176,002", 3.2, ink, spec="Nimbus Roman")
    words(im, k, h, w / 2 - 16, 6.6, "SN             WK", 1.8, ink, spec="Nimbus Roman")
    words(im, k, h, w / 2 - 12, 2.8, "MADE IN TAIWAN", 1.9, ink)
    return im.rotate(180)


def slip(w, h, ground, rows, ink, mm, k=9, spec="Nimbus Sans"):
    im = Image.new("RGB", (round(w * k), round(h * k)), ground)
    for i, s in enumerate(rows):
        words(im, k, h, w / 2, h / 2 + ((len(rows) - 1) / 2 - i) * mm * 1.6, s, mm, ink, spec=spec)
    return im


def ribbon(n=34, k=8, p=1.27):
    """Flat cable seen from above: grooves between the wires, one edge red."""
    im = Image.new("RGB", (round(n * p * k), 24), COLOURS["ribbon"])
    d = ImageDraw.Draw(im)
    for i in range(n):
        x = i * p * k
        d.rectangle((x, 0, x + 1.4, 24), fill=(104, 104, 107))
        d.rectangle((x + 4, 0, x + 6, 24), fill=(176, 176, 178))
    d.rectangle((0, 0, p * k - 1, 24), fill=(140, 60, 56))
    return im


def cell(k=9):
    """Sleeve of an AA cell, unrolled: 50 mm along, once round. Plain make."""
    w, h = 50.0, 14.2 * math.pi / 2
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["cell"])
    ImageDraw.Draw(im).rectangle((35 * k, 0, w * k, h * k), fill=COLOURS["copper"])
    for y in (0.25, 0.75):
        words(im, k, h, 17, h * y, "ALKALINE  AA  1.5 V", 2.4, (222, 220, 212))
        words(im, k, h, 44, h * y, "+", 5.0, (30, 28, 26))
    return im


def din(k=8):
    """Face of a 96-way socket: three rows of holes in cream plastic."""
    im = Image.new("RGB", (round(84 * k), round(8.6 * k)), COLOURS["cream"])
    d = ImageDraw.Draw(im)
    for i in range(32):
        for j in (-1, 0, 1):
            x, y = (42 + (i - 15.5) * 2.54) * k, (4.3 + j * 2.54) * k
            d.rectangle(
                (x - 0.62 * k, y - 0.62 * k, x + 0.62 * k, y + 0.62 * k), fill=(168, 142, 88) if j else (52, 46, 40)
            )
            d.rectangle((x - 0.3 * k, y - 0.4 * k, x + 0.3 * k, y + 0.4 * k), fill=(40, 34, 28))
    return im


def drive_top(k=6):
    """Sheet lid of the drive: brushed grey with the date slip in its rear corner."""
    im = Image.new("RGB", (round(98 * k), round(110 * k)), (166, 169, 171))
    rng = random.Random(35)
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rng.uniform(0, 98) * k, rng.uniform(0, 110) * k
        c = rng.randint(160, 174)
        d.line((x, y, x, y + rng.uniform(4, 22) * k), fill=(c, c + 3, c + 5), width=1)
    im.paste(
        slip(20, 10, COLOURS["seal"], ("8709",), (60, 58, 54), 3.4, k, "DejaVu Sans Mono"), (round(4 * k), round(2 * k))
    )
    for x, y in ((8, 106), (90, 106)):
        d.rectangle(((x - 1.4) * k, (y - 0.8) * k, (x + 1.4) * k, (y + 0.8) * k), fill=(24, 24, 26))
    return im


def pictures():
    p = {
        "board": board(),
        "board_b": back_board(),
        "carrier": carrier(),
        "carrier_b": carrier(True),
        "back": backplane(),
        "back_b": backplane(True),
    }
    for _, _, c, row, _, rows in lay.DIPS.values():
        p.setdefault(f"ic:{'/'.join(rows)}:{c}", dip_top(c, row, rows))
    for n, (_, _, s, _, _, rows) in lay.SET.items():
        p["sq:" + n] = set_top(s, rows, n in lay.TURNED)
    p |= {f"rom{i + 1}": rom_top(i + 1) for i in range(4)}
    p |= {"caution": caution(), "ribbon": ribbon(), "cell": cell(), "din": din(), "drive_top": drive_top()}
    p["pass"] = slip(40, 9, (218, 190, 58), ("PASSED",), (60, 56, 40), 3.6)
    p["bpic"] = dip_top(16, 7.62, ("PC74HC139P",))
    im = p["cantop"] = Image.new("RGB", (96, 96), COLOURS["captop"])
    for a in (0, 90):
        c, s = 40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a))
        ImageDraw.Draw(im).line((48 - c, 48 - s, 48 + c, 48 + s), fill=(128, 130, 132), width=3)
    p["r_tan"] = resistor(((150, 84, 40), (24, 24, 26), (176, 44, 34), (196, 160, 70)), (178, 138, 104))
    p["r_blue"] = resistor(((90, 60, 140), (60, 110, 60), (24, 24, 26), (150, 84, 40)), (138, 146, 158))
    p["r_teal"] = resistor(((150, 84, 40), (24, 24, 26), (176, 44, 34), (150, 84, 40)), (112, 164, 156))
    p["r_cap"] = resistor(((206, 122, 28),) * 4, (224, 146, 44))
    p["r_diode"] = resistor(((30, 28, 28),), (168, 62, 38))
    return p


def artwork(a):
    pics = pictures()
    for n, c in COLOURS.items():
        pics["patch:" + n] = Image.new("RGB", (14, 14), c)
    places, used = pack(pics, 4096, 4096)
    w, h = 4096, math.ceil(used / 16) * 16
    im, rects, patch = Image.new("RGB", (w, h), MASK), {}, {}
    for n, (x, y) in places.items():
        q = pics[n]
        for o in (4, 2):  # spread the edge colour a little, against seams in the smaller mip levels
            im.paste(q.resize((q.width + 2 * o, q.height + 2 * o)), (x - o, y - o))
        im.paste(q, (x, y))
        if n.startswith("patch:"):
            patch[n[6:]] = ((x + 7) / w, 1 - (y + 7) / h)
        else:
            rects[n] = ((x / w, 1 - (y + q.height) / h, (x + q.width) / w, 1 - y / h), q.width / q.height)
    im.save(f"{a}/arc_inside.png")
    print("[hq] arc_inside", (w, h), flush=True)
    return {"inside": {"rects": rects, "patch": patch}}
