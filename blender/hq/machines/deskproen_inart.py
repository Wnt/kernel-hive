"""Printed matter for the inside of the Deskpro EN SFF: processor board, riser board, chip tops, connector tops and labels.
One opaque atlas, `dp_inside.png`, serves every small inner part. The boards are drawn from the places in deskproen_layout.py;
the tracks between the pads, and both solder sides, are invented in the manner of the real ones.
"""

import math
import random

import art

from machines import deskproen_labels as labels
from machines import deskproen_layout as lay
from machines.gateway_inart import COLOURS as GATEWAY
from machines.gateway_inart import crimp, field, legs, lines, qfp_pads, ribbon, small_chip, soic_pads
from machines.gateway_labels import HEAVY, SILK, Draft, disc_label, plain
from machines.ibm5160_open_art import mix, pack

Image, ImageDraw = art.Image, art.ImageDraw
PAD, VIA = (170, 176, 170), (96, 150, 118)
MASK = {"base": (18, 78, 54), "pour": (26, 104, 68), "track": (42, 118, 80)}
COLOURS = {
    **GATEWAY, "chip": (42, 42, 45), "edge": (92, 128, 74), "wblack": (26, 26, 28), "white": (232, 232, 226), "pci": (232, 232, 224), "ivory": (222, 212, 178), "gmch": (28, 92, 74), "vga": (34, 82, 178), "plugblue": (24, 96, 176),
    "frame": (222, 222, 216), "alu": (188, 190, 188), "fan": (26, 27, 30), "blade": (32, 33, 37), "tape": (10, 146, 52), "lid": (150, 168, 174), "lidline": (112, 128, 134), "lever": (52, 178, 92), "brown": (142, 52, 38), "speaker": (24, 24, 26), "worange": (232, 118, 48),
    "wred": (206, 34, 34), "wwhite": (226, 226, 220), "cpu": (32, 104, 78), "die": (72, 88, 128), "slug": (158, 160, 158), "foam": (44, 45, 48), "zinc": (188, 192, 190), "socket": (232, 230, 218), "wgreen": (32, 142, 96),
    "ribbon": (190, 188, 184), "yellow": (232, 206, 70), "fibre": (40, 86, 58),
}  # fmt: skip


def bga(p, a, h, side, body, corner):
    """Green carrier with its printed frame, and the gilt mark in one corner."""
    p.rect(a, h, side, side, (24, 84, 68))
    p.rect(a, h, side - 2, side - 2, None, (44, 112, 92), 2)
    x, y = a + corner[0] * (side / 2 - 1.2), h + corner[1] * (side / 2 - 1.2)
    p.d.polygon([p.xy(x, y), p.xy(x - corner[0] * 3.4, y), p.xy(x, y - corner[1] * 3.4)], fill=(206, 172, 84))


def crowd(p, rng, a0, h0, a1, h1, da, dh, way):
    """Small resistors and capacitors the way the photo shows them: short groups in line, gaps, some lying across, a little printed
    reference beside many. Places of the fields are measured, the single parts are not."""
    x = a0
    while x <= a1 + 0.01:
        y, gap, shift, across = h0, 0, rng.uniform(-0.3, 0.3), rng.random() < 0.16
        while y <= h1 + 0.01:
            if rng.random() < 0.13:
                gap = rng.choice((1, 1, 2, 3))
                shift, across = rng.uniform(-0.4, 0.4), rng.random() < 0.2
            if gap:
                gap -= 1
                if rng.random() < 0.6:
                    p.rect(x + rng.uniform(-0.3, 0.3), y, *((0.5, 1.9) if way == "h" else (1.9, 0.5)), (128, 162, 144))
                y += dh
                continue
            big = rng.random() < 0.12
            w, t = (2.3, 1.35) if big else (1.7, 0.85)
            flat = (way == "h") != across
            r = rng.random()
            p.rect(x + shift, y, *((w, t) if flat else (t, w)), PAD if r > 0.1 else VIA)
            if r > 0.1:
                body = (30, 30, 32) if r < 0.62 else (146, 116, 90) if r < 0.93 else (112, 74, 56)
                p.rect(x + shift, y, *((w * 0.5, t) if flat else (t, w * 0.5)), body)
            y += dh
        x += da


def main_board(k=7.2):
    c, base = MASK, MASK["base"]
    p = Draft(0, 0, lay.W, lay.H, k, base)
    rng = random.Random(815)
    pins = lay.through()
    for poly in lay.POUR:
        p.d.polygon([p.xy(*q) for q in poly], fill=c["pour"])
    ends = [
        q for a, h, w, t, *_ in lay.QFP for q in lay.grid(a, h, 2, 9, w + 3, t / 9) + lay.grid(a, h, 9, 2, w / 9, t + 3)
    ]
    ends += [
        q
        for a, h, _, wide, n, pitch, turn, *_ in lay.SOIC + lay.SOIC_EMPTY
        for q in lay.rows(a, h, n, pitch, wide + 2, turn)
    ]
    for a, h, side in [q[:3] for q in lay.BGA] + [lay.BGA_EMPTY]:
        ends += lay.grid(a, h, 2, 12, side + 3, side / 12) + lay.grid(a, h, 12, 2, side / 12, side + 3)
    lines(p, rng, ends + pins[::6], 620, base, c["track"])
    for _ in range(2200):
        p.dot(rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3), 0.34, VIA)
    for poly in lay.POUR:
        a, h = zip(*poly, strict=True)
        for _ in range(16):
            p.dot(rng.uniform(min(a), max(a)), rng.uniform(min(h), max(h)), 0.4, PAD)
    for x, y in pins:
        p.dot(x, y, 0.7, PAD)
    # place of the graphics chip that was left out: ring of pads, dark ring, field in the middle
    a, h, side = lay.BGA_EMPTY
    p.rect(a, h, side, side, mix(base, (0, 0, 0), 0.2), SILK, 3)
    for i in range(26):
        for j in range(26):
            r = max(abs(i - 12.5), abs(j - 12.5))
            if r > 8 or r < 4.6:
                p.dot(a + (i - 12.5) * 1.27, h + (j - 12.5) * 1.27, 0.38, PAD)
    for a, h, side, body, *_ in lay.BGA:
        p.rect(a, h, side + 2.4, side + 2.4, None, SILK, 2)
    for a, h, w, t, nx, ny, *_ in lay.QFP:
        qfp_pads(p, a, h, w, t, nx, ny, PAD)
    for a, h, _, wide, n, pitch, turn, *_ in lay.SOIC + lay.SOIC_EMPTY:
        soic_pads(p, a, h, wide, n, pitch, turn, PAD)
    for a, h, ln, wide, _n, _p, turn, ref in lay.SOIC_EMPTY:
        p.rect(a, h, *((wide - 1, ln) if turn else (ln, wide - 1)), None, SILK, 2)
        p.words(*((a, h - ln / 2 - 1.6, ref, 1.4) if turn else (a, h, ref, 1.4)), turn=180)
    for f in lay.FIELDS:
        crowd(p, rng, *f)
    for a, h, w, t in lay.PLATES:
        p.rect(a, h, w, t, (198, 186, 142), SILK, 2)
        p.rect(a, h, w * 0.8, t * 0.8, (212, 206, 176))
    for a, h, d, _ in lay.CANS:
        r = d / 2 + 0.8
        p.d.ellipse((*p.xy(a - r, h + r), *p.xy(a + r, h - r)), outline=SILK, width=2)
        p.d.pieslice((*p.xy(a - r, h + r), *p.xy(a + r, h - r)), 90, 270, fill=SILK)
    for a, h, r in lay.CAN_PADS:
        p.d.ellipse((*p.xy(a - r, h + r), *p.xy(a + r, h - r)), outline=SILK, width=2)
        p.d.pieslice((*p.xy(a - r, h + r), *p.xy(a + r, h - r)), 110, 290, fill=SILK)
        for s in (-1, 1):
            p.dot(a + s * 1.8, h, 0.8, PAD)
    for a, h in lay.SMD_CANS:
        p.rect(a, h, 9.4, 2.4, PAD)
        p.rect(a, h, 7.6, 7.6, None, SILK, 2)
    for a, h, r in lay.HOLES:
        p.dot(a, h, r + 1.9, PAD if r > 2 else base)
        p.dot(a, h, r, (10, 12, 12))
    for a, h in lay.RINGS:
        p.dot(a, h, 2.4, PAD)
        p.dot(a, h, 1.3, base)
    for a, h, w, t, *_ in lay.DPAK:
        p.rect(a, h, w + 3, t + 1.4, PAD)
    a, h = lay.CMOS
    p.dot(a, h, 9.4, (222, 226, 220))
    p.words(a + 6.6, h, "CMOS", 1.6, (40, 60, 52), 90)
    a, h = lay.BATTERY
    p.d.ellipse((*p.xy(a - 13, h + 13), *p.xy(a + 13, h - 13)), outline=SILK, width=3)
    a, h, w, t = lay.PLCC
    p.d.rounded_rectangle(
        (*p.xy(a - w / 2 - 3, h + t / 2 + 3), *p.xy(a + w / 2 + 3, h - t / 2 - 3)),
        radius=2.4 * k,
        outline=SILK,
        width=3,
    )
    a, h, w, t = lay.SOCKET
    p.rect(a, h, w + 2, t + 2, None, SILK, 2)
    p.rect(126.4, 28, 15.6, 10, None, SILK, 2)  # box for the assembly number
    p.rect(126.4, 30.6, 9, 3.4, (40, 52, 46))
    p.rect(97, 25.0, 30, 6.0, (226, 228, 224))  # blank sticker
    # the three-dot mark and the maker's name, read from the drives' side
    for x, y in ((236.4, 86.6), (232.0, 84.4), (235.6, 82.4)):
        p.dot(x, y, 2.0, SILK)
    lg = Draft(0, 0, 19, 3.6, k, base)
    labels.logo(lg, 0.2, 0.2, 18.4, SILK)
    labels.turned(p, lg.im, 227, 73.2, 180)
    for a, h, ln, wide, *_, turn, _s, ref in lay.SOIC:
        p.words(*((a - wide / 2 - 3, h, ref, 1.4, SILK, 90) if turn else (a, h - wide / 2 - 3.0, ref, 1.4, SILK, 180)))
    for a, h, s, mm, turn in lay.SILK:
        p.words(a, h, s, mm, turn=turn)
    for a, ref in lay.IDE:
        p.rect(a, 5, 59, 12, None, SILK, 2)
    return p.im


def solder_side(w, h, seed, pins, holes, k, n):
    """Back of a board: the soldered pins at their true places, tracks between them. No photo shows it: an ESTIMATE."""
    p = Draft(0, 0, w, h, k, MASK["base"])
    rng = random.Random(seed)
    lines(p, rng, pins, n, MASK["base"], MASK["track"], 110)
    for x, y in pins:
        p.dot(x, y, 0.8, PAD)
    for a, y, r in holes:
        p.dot(a, y, r + 1.9, PAD)
        p.dot(a, y, r, (10, 12, 12))
    return p.im.transpose(Image.FLIP_LEFT_RIGHT)


def riser_board(back=False, k=9):
    u0, v0, u1, v1 = lay.RISER_BOX
    p = Draft(u0, v0, u1, v1, k, (14, 66, 42))
    rng = random.Random(370 + back)
    rows = [q for v in lay.SLOTS_V for q in lay.grid(lay.SLOT_U, v, 60, 2, 1.32, 5.6)]
    edge = lay.grid(41.8, 52, 58, 1, 1.32, 0)
    lines(p, rng, rows + edge, 150, (14, 66, 42), (34, 100, 62), 60)
    for q in rows:
        p.dot(*q, 0.55 if not back else 0.7, PAD)
    for a, b in lay.EDGE:
        n = round((b - a) / 1.27)
        for i in range(n):
            p.rect(a + 0.7 + 1.27 * i, 57.4, 0.96, 8.2 if i % 2 else 7.2, (206, 168, 88))
    if not back:
        for f in lay.RISER_FIELDS:
            crowd(p, rng, *f)
        p.rect(-22.4, 25, 11, 16.4, None, SILK, 2)
        p.rect(-20.4, 25, 4, 14, (52, 44, 38))
        p.rect(-11.8, 15, 8, 34, (232, 234, 232))  # sticker, left blank
        lg = Draft(0, 0, 17, 3.4, k, (14, 66, 42))
        labels.logo(lg, 0.2, 0.2, 16.4, SILK)
        labels.turned(p, lg.im, -25.4, 0, 90)
        p.rect(36.6, -6.8, 20.4, 3.0, None, SILK, 2)
        for i in range(8):
            p.dot(27.6 + 2.54 * i, -6.8, 0.8, PAD)
        for a, h, s, mm, turn in lay.RISER_SILK:
            p.words(a, h, s, mm, turn=turn)
        p.words(-18.4, 26, "010636-001", 1.6, SILK, 90)
    for x, y, r in ((-26.8, 49.4, 2.0), (-26.8, 39.2, 1.3), (72.0, -7.2, 1.3)):
        p.dot(x, y, r + 1.4, PAD)
        p.dot(x, y, r * 0.8, (10, 12, 12))
    return p.im.transpose(Image.FLIP_LEFT_RIGHT) if back else p.im


# --- chips and connectors ---------------------------------------------------------------------


def intel_top(side, k=10):
    """Dull black moulding with the maker's name, its e hung lower."""
    p = Draft(0, 0, side, side, k, (38, 39, 42))
    p.rect(side / 2, side / 2, side - 1.2, side - 1.2, None, (52, 53, 56), 2)
    p.words(side * 0.45, side * 0.56, "int", side * 0.13, (118, 120, 124), 0, HEAVY)
    w = p.d.textlength("int", font=art.font(HEAVY, side * 0.13 * k * 1.37)) / k
    p.words(side * 0.45 + w * 0.78, side * 0.53, "el", side * 0.13, (118, 120, 124), 0, HEAVY)
    p.words(side * 0.62, side * 0.40, "\u00ae", side * 0.05, (104, 106, 110))
    return p.im


def socket_top(k=12):
    """Socket 370: staggered contact holes round an open middle."""
    p = Draft(0, 0, 50, 50, k, (226, 222, 204))
    for i in range(37):
        for j in range(37):
            if (i + j) % 2 == 0 and max(abs(i - 18), abs(j - 18)) > 9:
                p.dot(25 + (i - 18) * 1.27, 25 + (j - 18) * 1.27, 0.46, (92, 84, 66))
    p.rect(25, 25, 20, 20, (206, 202, 184), (170, 166, 148), 3)
    return p.im


def smsc(k=10):
    p = Draft(0, 0, 18, 14, k, (40, 41, 44))
    p.words(9, 10.2, "smsc", 3.0, (176, 178, 180), 0, HEAVY)
    p.words(9, 6.2, "LPC47B357-NC", 1.6, (164, 166, 168))
    p.dot(1.8, 1.8, 0.7, (24, 24, 26))
    return p.im


def memory_top(k=9):
    p = Draft(0, 0, 20.9, 9.6, k, (44, 45, 48))
    for i, s in enumerate(("HYUNDAI  KOREA", "HY57V161610D", "TC-8")):
        p.words(10.6, 7.3 - 2.4 * i, s, 1.4, (150, 152, 152))
    p.dot(1.6, 1.6, 0.6, (28, 28, 30))
    return p.im


def slot_top(w, t, body, gap, n, pitch, key, k=7):
    """Card slot from above: long opening, the rows of contact slits at both sides, the key."""
    p = Draft(0, 0, w, t, k, body)
    p.rect(w / 2, t / 2, w - 3.4, t * 0.17, gap)
    for i in range(n):
        x = w / 2 + (i - (n - 1) / 2) * pitch
        for s in (-1, 1):
            p.rect(
                x, t / 2 + s * t * 0.3, pitch * 0.32, t * 0.15, (104, 100, 86) if sum(body) > 300 else (150, 128, 80)
            )
    p.rect(key, t / 2, 1.9, t * 0.5, body)
    return p.im


def dimm(k=8, back=False):
    """Memory module 133.35 x 31.8 mm: contacts below, eight chips, the usual green."""
    p = Draft(0, 0, 133.4, 31.8, k, (16, 86, 58))
    rng = random.Random(168)
    lines(p, rng, lay.grid(66, 14, 40, 4, 3.2, 6), 70, (16, 86, 58), (40, 120, 82), 40)
    for a, b in ((3.4, 14.8), (17.6, 54.6), (57.8, 129.6)):
        for i in range(round((b - a) / 1.27)):
            p.rect(a + 0.7 + 1.27 * i, 2.0, 0.96, 3.6, (206, 170, 92))
    for i in range(8):
        x = 13 + 14.6 * i + (3.4 if i > 3 else 0)
        for s in (-1, 1):
            for j in range(13):
                p.rect(x + s * 5.6, 8.6 + 1.28 * j, 1.8, 0.6, PAD)
    field(p, rng, 12, 6.6, 124, 6.8, 7.3, 3, "h")
    if not back:
        p.rect(66.7, 27.8, 26, 5, (236, 237, 234))
        p.words(66.7, 27.8, "SDRAM DIMM", 1.6, (40, 42, 46))
    return p.im


def ribbon10():
    im = Image.new("RGB", (16, 90), (190, 188, 184))
    d = ImageDraw.Draw(im)
    for i in range(10):
        d.line((0, i * 9, 16, i * 9), fill=(128, 126, 124), width=2)
    d.rectangle((0, 0, 16, 8), fill=(196, 60, 60))
    return im


def flat80():
    """Fine 80-wire cable of the ATA drives, red at one edge."""
    im = Image.new("RGB", (16, 480), (196, 195, 192))
    d = ImageDraw.Draw(im)
    for i in range(80):
        d.line((0, i * 6, 16, i * 6), fill=(158, 157, 155), width=1)
    d.rectangle((0, 0, 16, 7), fill=(206, 96, 104))
    return im


def disk_board(k=6):
    """Underside of the hard disk: black cover with its motor, the bare back of the electronics across the connector end. ESTIMATE."""
    p = Draft(0, 0, 101.6, 146, k, (34, 34, 36))
    p.rect(50.8, 110, 96, 66, (22, 74, 50))
    rng = random.Random(20)
    lines(p, rng, lay.grid(50, 110, 20, 8, 4.4, 7), 90, (22, 74, 50), (48, 112, 76), 50)
    for q in lay.grid(50.8, 138.4, 20, 2, 2.54, 2.54):
        p.dot(q[0] + 14, q[1], 0.8, PAD)
    for r, ink in (
        (30, (26, 26, 28)),
        (28.8, (44, 44, 47)),
        (14, (24, 24, 26)),
        (12.6, (150, 150, 148)),
        (5, (60, 60, 62)),
    ):
        p.dot(50.8, 46, r, ink)
    for x, y in ((6, 6), (95.6, 6), (6, 140), (95.6, 140), (6, 80), (95.6, 80)):
        p.dot(x, y, 2.4, (168, 168, 164))
    return p.im


def artwork(a):
    w, h = lay.W, lay.H
    pics = {
        "main": main_board(),
        "main_b": solder_side(w, h, 816, lay.through(), lay.HOLES, 3.4, 420),
        "riser": riser_board(),
        "riser_b": riser_board(True, 5),
        "dimm": dimm(),
        "q:gmch": intel_top(28.5), "q:ich": intel_top(18.5), "q:smsc": smsc(), "q:plainq": plain(7, 7, 9, (42, 42, 45), (), (0, 0, 0)),
        "socket": socket_top(), "diskpcb": disk_board(), "disk": labels.disk_label(), "sup_top": labels.supply_label(), "sup_side": labels.supply_side(), "cdlabel": labels.cd_label(), "spare": labels.spare_label(), "hoodlabel": labels.hood_label(),
        "fdlabel": labels.floppy_label(), "arrow": labels.arrow_label(), "barcode": labels.barcode(), "ribbon80": flat80(), "ribbon34": ribbon(34), "ribbon10": ribbon10(), "crimp40": crimp(40), "crimp34": crimp(34),
        "pci": slot_top(84.8, 9.6, (232, 232, 224), (92, 70, 48), 60, 1.27, 68), "mainslot": slot_top(84.8, 9.6, (232, 232, 224), (92, 70, 48), 60, 1.27, 67), "dimmtop": slot_top(140, 7.6, (30, 30, 32), (6, 6, 7), 84, 1.55, 46),
        "bios": plain(12, 9.6, 10, (48, 49, 52), (), (0, 0, 0)),
        "cell": disc_label((("CR2032", 1.5, 2.4), ("LITHIUM BATTERY", -3, 1.5), ("3V", -6.2, 2.0), ("+", 6, 3.2)), 10, (190, 192, 190), (92, 94, 94)),
        "cantop": disc_label((), 5, (196, 198, 198), (120, 122, 122)), "amp": plain(23, 7, 9, (40, 40, 42), ((11.5, 3.5, "LA4301", 1.9),), (168, 170, 168)),
    }  # fmt: skip
    d = ImageDraw.Draw(pics["cantop"])
    n = pics["cantop"].width
    d.pieslice((0, 0, n, n), 60, 120, fill=(44, 46, 52))
    for t in (0, 60, 120):
        c, s = math.cos(math.radians(t)) * n * 0.4, math.sin(math.radians(t)) * n * 0.4
        d.line((n / 2 - c, n / 2 - s, n / 2 + c, n / 2 + s), fill=(160, 162, 162), width=3)
    for ln, wide, s in {(q[2], q[3], q[7]) for q in lay.SOIC}:
        pics[f"s:{s}:{ln}:{wide}"] = memory_top() if s == "ram" else small_chip(s, ln, wide)
    pics |= {f"legs{n}": legs(n) for n in {q[4] for q in lay.SOIC} | {12, 20, 32, 8}}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3200, 4200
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
    im.save(f"{a}/dp_inside.png")
    print("[hq] dp_inside", w, "x", h)
    return {"dpin": {"rects": rects, "patch": patch}}
