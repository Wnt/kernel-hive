"""Printed matter for the inside of the zx6000: boards, chip tops, labels, plain colours, all in one opaque atlas, `zx_inside.png`. The
boards are drawn from zx6000_layout.py. Wording as far as it can be read in the photographs; numbers of the single machine, dates and
bar codes with content are left out."""

import math
import random

from machines import dl380g9_inlabels as lab
from machines import zx6000_layout as lay
from machines.dc5800_labels import Image, bars, hplogo, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import canvas, slot
from machines.ibm5160_open_art import mix, pack

GREEN, DEEP, SILK = (26, 84, 52), (20, 66, 42), (206, 216, 204)
FB, FM, HV = "Futura:bold", "Futura:medium", "Helvetica Neue:style=Medium"
COLOURS = lab.COLOURS | {
    "film": (196, 202, 214), "copper": (150, 90, 62), "copperd": (84, 46, 32), "copperh": (186, 124, 92), "nickel": (196, 188, 176), "nickeld": (140, 134, 126), "podgreen": (74, 92, 40), "lavender": (148, 156, 190), "lavd": (112, 120, 156),
    "cream": (228, 224, 196), "nylon": (222, 220, 206), "clear": (226, 222, 186), "ivory": (228, 222, 204), "redpcb": (126, 28, 34), "wblack": (26, 26, 28), "wred": (190, 60, 36), "wyellow": (222, 184, 50), "sleeve": (38, 38, 42),
    "wpurple": (92, 60, 132), "ptan": (182, 160, 118), "grey": (150, 154, 160), "plate": (170, 176, 180), "plated": (112, 118, 122), "black": (28, 28, 30), "brown": (84, 62, 54), "goldf": (226, 190, 70), "labelw": (234, 234, 228),
    "sheet": (146, 150, 153), "spring": (120, 116, 108), "fan": (32, 32, 35), "blade": (44, 45, 49), "pinfin": (38, 34, 34), "frameg": (150, 164, 112), "yellow": (236, 210, 40), "sinkb": (22, 22, 24), "toroid": (150, 74, 46),
}  # fmt: skip
C = COLOURS
YEL = (238, 212, 44)


def through():
    out = [(x - 63 + 2 * i, y + q, 0.42) for x, y in lay.SLOTS for q in (-1.9, 1.9) for i in range(64)]
    for x, y, w, h, _, _, n, m in lay.HEADERS:
        out += [
            (x + (i - (n - 1) / 2) * w * 0.9 / n, y + (j - (m - 1) / 2) * h * 0.8 / m, 0.5)
            for i in range(n)
            for j in range(m)
        ]
    x, y, w, h = lay.RISER
    return out + [
        (x - w / 2 + 5 + 1.9 * i, y + 6 + 1.6 * j, 0.42) for i in range(int((w - 10) / 1.9)) for j in range(3)
    ]


BUNDLES = (((-120, 262), (-60, 190), 60), ((-60, 262), (10, 190), 60), ((-110, 300), (-200, 250), 60), ((-60, 300), (20, 262), 60), ((-250, 420), (-280, 370), 40), ((-250, 420), (-300, 432), 30), ((-240, 330), (-280, 290), 40),
           ((-280, 320), (-300, 300), 20), ((20, 380), (70, 320), 40), ((30, 420), (78, 400), 30), ((-280, 215), (-292, 300), 24), ((-200, 330), (-90, 312), 50))  # fmt: skip


def board(back=False):
    k = 2.2 if back else 4.4
    s = Sheet(lay.BOX, k, DEEP if back else GREEN)
    rng, area = random.Random("zxboard" + str(back)), (-318, 158, 93, 452)
    s.tracks(area, 900, (62, 124, 78) if back else (58, 132, 82), rng, BUNDLES)
    s.vias(area, 1800, rng, (128, 150, 112))
    if back:  # stiffening plates of the two processors
        for x, y in lay.CPUS:
            s.rect(x + 8, y, 94, 68, (150, 152, 152), (90, 92, 92), 2)
            for a in (-40, 40):
                for b in (-28, 28):
                    s.ring(x + 8 + a, y + b, 3, (110, 112, 114), (70, 72, 74))
    else:
        for x, y, w, h in lay.GREENS:
            s.rect(x, y, w, h, (74, 176, 86))
        for x, y, w, h in lay.GOLDS:
            s.rect(x, y, w, h, (214, 188, 78))
        s.parts(lay.small(), rng, 0.2, GREEN)
        for q in (*lay.CHIPS, *lay.HEADERS):
            s.rect(*q[:2], q[2] + 2, q[3] + 2, None, SILK, 2)
        for x, y, d, _ in lay.CANS:
            s.ring(x, y, d / 2 + 0.8, DEEP, SILK, 2)
        for x, y in lay.SLOTS:
            s.rect(x, y, 139, 7.6, None, mix(GREEN, SILK, 0.6))
        for i, (x, y, w, h) in enumerate(lay.LABELS):
            s.rect(x, y, w, h, YEL)
            px, py = s.p(x - w / 2 + 1.5, y - 0.4)
            bars(s.d, px, py, (w - 3) * k, h * 0.42 * k, "zx" + str(i))
            if i < 2:
                s.text(x, y + h / 2 - 2.2, ("D-4714", "A7231-66510")[i], 2.4, (40, 40, 30), FM, 180)
        for x, y, t, mm in lay.WORDS:
            s.text(x, y, t, mm, SILK, FM, 180)
        x, y = lay.at(790, 226)
        s.rect(x, y, 11, 8, (74, 176, 86))
        logo = Image.new("RGB", (round(7 * k), round(7 * k)), (74, 176, 86))
        hplogo(logo, logo.width / 2, logo.height / 2, 6.2 * k, SILK, (74, 176, 86))
        px, py = s.p(x, y)
        s.im.paste(logo.rotate(180), (round(px - logo.width / 2), round(py - logo.height / 2)))
        x, y = lay.at(256, 1340)
        s.ring(x, y, 5, None, SILK, 3)
        s.line([(x - 3, y), (x + 3, y)], SILK, 5)
        s.line([(x, y - 3), (x, y + 3)], SILK, 5)
    for x, y in lay.HOLES:
        s.ring(x, y, 4.6, (214, 176, 84), SILK, 1)
        s.ring(x, y, 1.9, (22, 24, 22))
    for px, py, w, h in ((605, 1346, 58, 14), (1812, 1340, 58, 14), (150, 1346, 60, 14)):  # long holes on the edge
        x, y = lay.at(px, py)
        s.rect(x, y, w / lay.PX, h / lay.PX, (20, 22, 22), (190, 194, 186), 3)
    for x, y, r in through():
        s.ring(x, y, r + 0.25, (182, 186, 170))
    return s.im.transpose(Image.FLIP_LEFT_RIGHT) if back else s.im


def plain(box, n, seed, k=4.0, green=GREEN, small=(), back=False):
    s, rng = Sheet(box, k, green), random.Random(seed)
    area = (box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2)
    s.tracks(area, n, mix(green, (150, 210, 150), 0.32), rng)
    s.vias(area, n * 2, rng, mix(green, SILK, 0.5))
    s.parts(small, rng, 0 if back else 0.15, green)
    return s


def flip(s):
    return s.im.transpose(Image.FLIP_LEFT_RIGHT)


def rows(box, seed, thick=0.6, busy=(), per=5.0):
    x0, y0, x1, y1 = box
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return lay.small(((x0 + 3, y0 + 3, x1 - 3, y1 - 3, thick),), pts, list(busy), seed, per)


def pill(d, x, y, w, h, k, col=(236, 236, 230)):
    d.rounded_rectangle(((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k), h / 2 * k, fill=col)


def dimm(face, k=7):
    """DDR module, 133.35 x 31.75 mm: nine stacked chips, on the front two pill-shaped labels over them (those are geometry)."""
    im, d = canvas(133.35, 31.75, k, (30, 84, 48))
    rng = random.Random("ddr" + str(face))
    for _ in range(340):
        x, y = rng.uniform(2, 128) * k, rng.uniform(3, 27) * k
        d.line((x, y, x + rng.uniform(-6, 6) * k, y), fill=(50, 116, 70), width=1)
    for i in range(92):
        x = 4 + 1.27 * i + (4 if i > 51 else 0)
        d.rectangle((x * k, 28.4 * k, (x + 0.9) * k, 31.5 * k), fill=(204, 160, 78))
    for i in range(44):
        x = 4 + i * 2.8
        d.rectangle((x * k, 25.6 * k, (x + 1.5) * k, 26.6 * k), fill=(160, 134, 100))
        d.rectangle((x * k, 1.0 * k, (x + 0.9) * k, 2.2 * k), fill=(166, 136, 100))
    return im


def ram_label(k=9):
    im, d = canvas(36, 8, k, (44, 45, 48))
    pill(d, 18, 4, 35.6, 7.6, k)
    put(im, 11 * k, 2.2 * k, "A6746-60001", 1.9 * k, (40, 40, 42), FM)
    put(im, 28 * k, 5.9 * k, "PUERTO RICO", 1.7 * k, (40, 40, 42), FM)
    bars(d, 4 * k, 3.4 * k, 20 * k, 1.8 * k, "a6746")
    return im


def chips():
    def one(w, h, rows, bg=None):
        return lab.chip(w, h, rows, 8, bg)

    out = {
        "qfp": one(20, 15, ()),
        "bga": one(16, 16, (), (40, 41, 42)),
        "tsop": one(14, 9, ()),
        "blank": one(6, 8, ()),
        "tan": one(6, 5, (), (182, 160, 118)),
    }
    out["nec"] = one(14, 14, ((0.42, 0.36, "NEC JAPAN", 2.0, FM), (0.42, 0.55, "D720100AS1", 1.6, FM)))
    out["broadcom"] = one(18, 18, ((0.5, 0.2, "BCM5701KHB", 1.8, FM), (0.5, 0.78, "BROADCOM", 2.5, FB)), (46, 48, 50))
    im = out["broadcom"]
    d = lab.ImageDraw.Draw(im)
    w = [
        (x * 8, (10 - 2.2 * math.exp(-(((x - 9) / 1.6) ** 2)) * math.cos((x - 9) * 2.0)) * 8)
        for x in [3 + 0.2 * i for i in range(61)]
    ]
    d.line(w, fill=(178, 180, 182), width=3)
    out["pulse"] = one(12, 18, ((0.5, 0.35, "Pulse", 2.6, FM), (0.5, 0.55, "H5007", 1.9, FM)))
    im, d = canvas(22, 22, 8, (92, 74, 86))  # ceramic carrier with the bare chip in its middle
    d.rectangle((8 * 8, 8 * 8, 14 * 8, 14 * 8), fill=(168, 160, 156), outline=(40, 34, 38), width=8)
    for x, y in ((5, 5), (11, 4), (17, 5), (5, 11), (17, 11), (5, 17), (11, 18), (17, 17)):
        d.rectangle(((x - 1.3) * 8, (y - 0.7) * 8, (x + 1.3) * 8, (y + 0.7) * 8), fill=(206, 176, 140))
    put(im, 2.4 * 8, 11 * 8, "Agilent", 14, (206, 196, 200), FM, 90)
    out["agilent"] = im
    im, d = canvas(11, 11, 8, GREEN)  # a square pack that stands on its corner
    d.polygon(
        [(5.5 * 8, 4), (11 * 8 - 4, 5.5 * 8), (5.5 * 8, 11 * 8 - 4), (4, 5.5 * 8)],
        fill=C["chip"],
        outline=(196, 198, 194),
        width=6,
    )
    out["turned"] = im
    return {n: p.rotate(180) for n, p in out.items()}


def fan_label(k=9):
    im, d = canvas(30, 30, k, C["blade"])
    d.ellipse((0.2 * k, 0.2 * k, 29.8 * k, 29.8 * k), fill=(74, 78, 86))
    ink = (206, 208, 212)
    for y, t, mm, f in (
        (7.0, "Panaflo", 3.6, FB),
        (10.0, "DC BRUSHLESS", 1.8, FM),
        (14.6, "MODEL  FBA06A12U", 1.9, FM),
        (17.6, "DC12V   0.27A", 1.9, FM),
        (21.6, "UL   CE", 2.2, FM),
    ):
        put(im, 15 * k, y * k, t, mm * k, ink, f)
    return im


def pod(k=8):
    """Upper board of a power pod, 90 x 71 mm."""
    im, d = canvas(90, 71, k, (74, 92, 40))
    rng = random.Random("incep")
    for _ in range(260):
        x, y = rng.uniform(2, 86) * k, rng.uniform(2, 68) * k
        d.line((x, y, x + rng.uniform(-8, 8) * k, y), fill=(98, 118, 58), width=2)
    for _ in range(700):
        x, y = rng.uniform(1, 89) * k, rng.uniform(1, 70) * k
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(150, 160, 110))
    d.line((41 * k, 0, 41 * k, 71 * k), fill=(150, 162, 120), width=2)
    for x, y in ((14, 6), (60, 6), (14, 65), (60, 65)):  # rows of soldered pins, with the marks round them
        for i in range(7):
            for j in (-1.6, 1.6):
                d.ellipse(
                    ((x + 2.8 * i - 0.9) * k, (y + j - 0.9) * k, (x + 2.8 * i + 0.9) * k, (y + j + 0.9) * k),
                    fill=(196, 200, 190),
                )
    for i in range(20):
        x, y = rng.uniform(4, 84) * k, rng.uniform(12, 60) * k
        d.rectangle((x, y, x + 1.7 * k, y + 1.0 * k), fill=(196, 176, 130))
    put(im, 45 * k, 69 * k, "PATENT PENDING", 1.9 * k, (212, 218, 196), FM)
    put(im, 74 * k, 3 * k, "2305830-A", 2.0 * k, (212, 218, 196), FM)
    put(im, 82 * k, 9 * k, "AE", 5.0 * k, (212, 218, 196), FB)
    d.rectangle((42.5 * k, 22 * k, 46.5 * k, 49 * k), fill=(234, 234, 228))
    bars(d, 43.4 * k, 23 * k, 2.2 * k, 25 * k, "pod", along=False)
    return im.rotate(180)


def strip(k=8):
    im, d = canvas(64, 9, k, (22, 22, 24))
    put(im, 17 * k, 4.6 * k, "INCEP", 6.4 * k, (208, 210, 212), FB)
    put(im, 46 * k, 4.8 * k, "An iWatt Company", 3.0 * k, (208, 210, 212), FM)
    return im


def tri(d, x, y, s, k):
    d.polygon(
        [(x * k, (y - s * 0.55) * k), ((x - s * 0.62) * k, (y + s * 0.5) * k), ((x + s * 0.62) * k, (y + s * 0.5) * k)],
        fill=YEL,
        outline=(24, 24, 24),
        width=round(0.4 * k),
    )
    d.line((x * k, (y - s * 0.2) * k, x * k, (y + s * 0.18) * k), fill=(24, 24, 24), width=round(0.7 * k))
    d.ellipse(((x - 0.4) * k, (y + s * 0.26) * k, (x + 0.4) * k, (y + s * 0.26 + 0.8) * k), fill=(24, 24, 24))


def lines(d, x, y, w, n, step, k, ink=(110, 112, 110), seed="z"):
    """Small print that cannot be read in the photographs: grey dashes, no invented words."""
    rng = random.Random(seed)
    for i in range(n):
        q, end = x, x + w * (1 if i < n - 1 else 0.6)
        while q < end - 1:
            b = min(rng.uniform(1.4, 5.0), end - q)
            d.line((q * k, (y + i * step) * k, (q + b) * k, (y + i * step) * k), fill=ink, width=max(2, round(0.8 * k)))
            q += b + 0.9


def cage_label(k=5):
    """The label of the card cage, 318 x 118 mm, read from the front of the machine: it is printed across."""
    im, d = canvas(118, 318, k, C["cream"])
    ink = (52, 54, 54)

    def say(x, y, t, mm, f=HV, a="lm"):
        put(im, x * k, y * k, t, mm * k, ink, f, 0, a)

    say(6, 10, "Memory Installation", 6.2, FM)
    tri(d, 14, 24, 14, k)
    d.ellipse((24 * k, 17 * k, 38 * k, 31 * k), outline=ink, width=round(1.2 * k))
    d.line((26 * k, 19 * k, 36 * k, 29 * k), fill=ink, width=round(1.2 * k))
    say(42, 18, "DISCONNECT POWER CABLE(S) BEFORE", 3.4)
    say(42, 23, "ADDING OR REMOVING MEMORY MODULES", 3.4)
    say(6, 38, "For workstation configurations, install memory", 3.6)
    say(6, 43, "DIMMs in matched pairs. See diagram", 3.6)
    for i, t in enumerate(
        ("1st pair:  DIMMs 0A and 0B", "2nd pair:  DIMMs 1A and 1B", "3rd pair:  DIMMs 2A and 2B (etc.)")
    ):
        say(16, 49 + 5 * i, t, 3.6)
    say(6, 68, "For server configurations, install memory", 3.6)
    say(6, 73, "DIMMs in matched sets of four. See diagram", 3.6)
    for i, t in enumerate(
        ("1st set:  DIMMs 0A, 0B, 1A, 1B", "2nd set:  DIMMs 2A, 2B, 3A, 3B", "3rd set:  DIMMs 4A, 4B, 5A, 5B")
    ):
        say(16, 79 + 5 * i, t, 3.6)
    for g, y in enumerate((56, 108)):
        for i in range(6):
            t = (("1A", "5A", "3A", "1B", "5B", "3B"), ("0A", "4A", "2A", "0B", "4B", "2B"))[g][i]
            yy = y + 5 * (i % 3) + 24 * (i // 3) - 20
            d.line((93 * k, yy * k, 97 * k, yy * k), fill=ink, width=2)
            say(98, yy, "DIMM " + t, 3.0)
    say(6, 124, "For detailed information on installing memory", 3.6)
    say(6, 129, "see the Operation and Maintenance Guide,", 3.6)
    say(6, 134, "online at www.hp.com/go/bizsupport", 3.6)
    d.polygon(
        [(q[0] * k, q[1] * k) for q in ((70, 176), (92, 176), (98, 184), (92, 192), (70, 192))], fill=(58, 60, 60)
    )
    for i, t in enumerate(("Lift to", "remove", "PCI Cage")):
        put(im, 80 * k, (180 + 4.4 * i) * k, t, 3.8 * k, (232, 230, 210), FM)
    say(28, 202, "PCI / AGP Card Access", 6.0, FM)
    say(14, 212, "1. Remove PCI Cage", 4.0)
    say(14, 254, "2. Unclip and open side panel", 4.0)
    say(14, 306, "3. Install or remove card(s)", 4.0)
    g = (96, 98, 94)

    def cage(x, y, open_):
        q = [(0, 12), (44, 0), (52, 6), (8, 19)]
        d.polygon([((x + a) * k, (y + b) * k) for a, b in q], outline=g, width=3)
        for a, b in q[1:]:
            d.line(((x + a) * k, (y + b) * k, (x + a) * k, (y + b + 10) * k), fill=g, width=3)
        d.line([((x + a) * k, (y + b + 10) * k) for a, b in q[1:]], fill=g, width=3)
        if open_:
            d.polygon(
                [((x + a) * k, (y + b) * k) for a, b in ((44, 0), (58, -12), (62, -8), (52, 6))], outline=g, width=3
            )
            for t, a, b in (("a", 12, 26), ("b", 62, 4)):
                d.ellipse(
                    ((x + a - 2.6) * k, (y + b - 2.6) * k, (x + a + 2.6) * k, (y + b + 2.6) * k), outline=g, width=2
                )
                put(im, (x + a) * k, (y + b) * k, t, 3.2 * k, g, FM)

    cage(40, 222, False)
    cage(38, 270, True)
    return im.rotate(90, expand=True)


def cover_label(k=5):
    """Label of the air cover, 124 x 96 mm. Its headings are read, the small print stays dashes."""
    im, d = canvas(96, 124, k, C["cream"])
    ink = (52, 54, 54)
    d.rounded_rectangle((5 * k, 7 * k, 50 * k, 32 * k), 2 * k, outline=ink, width=3)
    tri(d, 13, 14, 10, k)
    put(im, 22 * k, 13 * k, "CAUTION!", 4.4 * k, ink, FM, 0, "lm")
    put(im, 22 * k, 19 * k, "Some surfaces", 3.8 * k, ink, HV, 0, "lm")
    put(im, 22 * k, 24 * k, "may be HOT", 3.8 * k, ink, HV, 0, "lm")
    tri(d, 13, 44, 10, k)
    put(im, 22 * k, 40 * k, "WARNING!", 4.4 * k, ink, FM, 0, "lm")
    lines(d, 22, 46, 66, 7, 4.4, k, seed="w1")
    lines(d, 6, 84, 82, 7, 4.6, k, seed="w2")
    return im.rotate(90, expand=True)


def dvd_label(k=6):
    im, d = canvas(50, 74, k, C["cream"])
    for i, t in enumerate(("To replace cover,", "align front edge here", "then slide forward.")):
        put(im, 25 * k, (8 + 6 * i) * k, t, 4.2 * k, (46, 48, 48), HV)
    d.line((8 * k, 26 * k, 42 * k, 26 * k), fill=(40, 42, 42), width=6)
    d.polygon([(42 * k, 26 * k), (37 * k, 24 * k), (37 * k, 28 * k)], fill=(40, 42, 42))
    d.rectangle((10 * k, 34 * k, 40 * k, 68 * k), outline=(70, 72, 72), width=4)
    d.rectangle((10 * k, 56 * k, 40 * k, 60 * k), outline=(70, 72, 72), width=3)
    d.rectangle((13 * k, 38 * k, 19 * k, 46 * k), outline=(70, 72, 72), width=3)
    return im.rotate(90, expand=True)


def dvd_strip(k=8):
    im, d = canvas(120, 16, k, YEL)
    ink = (28, 28, 24)
    for i, t in enumerate(("DISCONNECT INTERNAL", "DRIVE CABLE BEFORE", "REMOVING DRIVE")):
        put(im, 28 * k, (3.4 + 4.6 * i) * k, t, 3.7 * k, ink, FM)
    tri(d, 56, 8, 11, k)
    tri(d, 68, 8, 11, k)
    put(im, 96 * k, 5.4 * k, "DO NOT LIFT", 4.8 * k, ink, FM)
    put(im, 96 * k, 11.4 * k, "SYSTEM BY DRIVE", 3.7 * k, ink, FM)
    return im.rotate(-90, expand=True)


def tag(w, h, t, mm, k=8, bg=None, turn=0, ink=(44, 46, 50), code=False):
    im, d = canvas(w, h, k, bg or (236, 236, 230))
    put(im, w / 2 * k, h * (0.32 if code else 0.5) * k, t, mm * k, ink, FM)
    if code:
        bars(d, 0.1 * w * k, 0.52 * h * k, 0.8 * w * k, 0.32 * h * k, t)
    return im.rotate(turn, expand=True) if turn else im


def fan_tag(t, k=8):
    im, d = canvas(24, 26, k, C["cream"])
    for i in range(4):  # the little wheel
        a = math.radians(90 * i + 20)
        x, y = 12 + 2.8 * math.cos(a), 6.4 + 2.8 * math.sin(a)
        d.ellipse(((x - 2.0) * k, (y - 2.0) * k, (x + 2.0) * k, (y + 2.0) * k), outline=(70, 72, 72), width=3)
    put(im, 12 * k, 19 * k, t, 5.2 * k, (46, 48, 48), FM)
    return im.rotate(90, expand=True)


def disk_label(k=6):
    """Label of a 3.5-inch disk, 62 x 96 mm."""
    im, d = canvas(62, 96, k, (236, 236, 232))
    ink = (34, 34, 38)
    d.rectangle((4 * k, 4 * k, 16 * k, 13 * k), fill=(26, 26, 30))
    hplogo(im, 10 * k, 8.5 * k, 7.6 * k, (236, 236, 232), (26, 26, 30))
    put(im, 28 * k, 8 * k, "CE", 6 * k, ink, FB)
    put(im, 46 * k, 8 * k, "UL", 5 * k, ink, FB)
    lines(d, 5, 19, 50, 4, 3.6, k, seed="d1")
    bars(d, 6 * k, 32 * k, 40 * k, 3 * k, "d2")
    d.rectangle((0, 39 * k, 62 * k, 63 * k), fill=YEL)
    put(im, 14 * k, 44 * k, "CAUTION", 4.8 * k, ink, FB)
    for i in range(3):
        tri(d, 32 + 11 * i, 46, 8, k)
    lines(d, 5, 53, 50, 2, 4, k, (90, 84, 30), "d3")
    d.rectangle((5 * k, 66 * k, 14 * k, 73 * k), fill=(26, 26, 30))
    hplogo(im, 9.5 * k, 69.5 * k, 5.8 * k, (236, 236, 232), (26, 26, 30))
    lines(d, 18, 68, 38, 2, 4, k, seed="d4")
    bars(d, 6 * k, 78 * k, 46 * k, 4 * k, "d5")
    bars(d, 6 * k, 87 * k, 46 * k, 4 * k, "d6")
    return im


def riser():
    s = plain(
        lay.RISER_BOX,
        300,
        "zxr",
        5.0,
        (24, 78, 46),
        rows(lay.RISER_BOX, "zxriser", 0.6, [(-296, -40, -150, 40), (-78, -30, 38, 40)], 9),
    )
    for i, (x, y) in enumerate(lay.PCI):
        s.rect(x, y, 132, 10, None, SILK, 2)
        s.text(x + 78, y, f"PCI SLOT {4 - i}", 2.6, SILK, FM)
    return s


def card(k=5):
    """The red graphics card, 178 x 78 mm, seen from its parts' side."""
    im, d = canvas(178, 78, k, C["redpcb"])
    rng = random.Random("fire")
    for _ in range(420):
        x, y = rng.uniform(2, 170) * k, rng.uniform(2, 74) * k
        d.line((x, y, x + rng.uniform(-9, 9) * k, y + rng.uniform(-5, 5) * k), fill=(156, 50, 52), width=1)
    for _ in range(300):  # rows of small parts between their pads
        x, y, n = rng.uniform(3, 166) * k, rng.uniform(4, 68) * k, rng.choice((1, 2, 3, 4))
        for i in range(n):
            q = x + i * 1.7 * k
            d.rectangle((q, y, q + 0.9 * k, y + 1.8 * k), fill=(190, 184, 176))
            d.rectangle((q, y + 0.5 * k, q + 0.9 * k, y + 1.3 * k), fill=rng.choice(((150, 126, 96), (52, 48, 48))))
    for i in range(48):
        x = 34 + i * 1.5
        if not 60 < x < 64:
            d.rectangle((x * k, 73.4 * k, (x + 0.9) * k, 77.6 * k), fill=(212, 176, 84))
    return im


def punched(w, h, k=6, metal=(168, 172, 172), pitch=4.4, r=1.7):
    im, d = canvas(w, h, k, metal)
    n, x = 0, 2.6
    while x < w - 1:
        y = 2.4 + (pitch / 2 if n % 2 else 0)
        while y < h - 1:
            d.polygon(
                [
                    ((x + r * math.cos(math.radians(60 * i))) * k, (y + r * math.sin(math.radians(60 * i))) * k)
                    for i in range(6)
                ],
                fill=(18, 19, 20),
            )
            y += pitch
        x += pitch * 0.87
        n += 1
    return im


def carrier_top(k=6):
    """Upper plate of the disk cage, 176 x 122 mm: rows of long slots through which the top disk shows."""
    im, d = canvas(176, 122, k, (176, 180, 180))
    for j in range(12):
        for i in range(6):
            x, y = 8 + 27 * i + (6 if j % 2 else 0), 8 + 9.4 * j
            if x < 150:
                d.rounded_rectangle(
                    (x * k, (y - 2.6) * k, (x + 21) * k, (y + 2.6) * k),
                    2.6 * k,
                    fill=(206, 206, 200) if 40 < x < 120 else (70, 72, 74),
                )
    return im


def artwork(a):
    st, bp, vr = lay.STATUS, (-42, 44, 42, 166), (-59, 0, 59, 26)
    pics = {
        "board": board(), "board_b": board(True), "riser": riser().im, "riser_b": flip(plain(lay.RISER_BOX, 200, "zxrb", 3.0, (24, 78, 46))), "dimm1": dimm(True), "dimm0": dimm(False), "ramtag": ram_label(),
        "status": plain(st, 220, "zxst", 6.0, (24, 104, 56), rows(st, "zxstat", 0.8, [(st[0], 236, st[0] + 8, 268)])).im, "status_b": flip(plain(st, 90, "zxstb", 3.0, (24, 104, 56))),
        "bp": plain(bp, 220, "zxbp", 5.0, (24, 92, 52), rows(bp, "zxbp", 0.4, (), 9)).im, "bp_b": flip(plain(bp, 140, "zxbpb", 3.0, (24, 92, 52))),
        "vrm": plain(vr, 200, "zxv", 7.0, GREEN, rows(vr, "zxvrm", 1.0, (), 5)).im, "vrm_b": plain(vr, 200, "zxvb", 7.0, GREEN, rows(vr, "zxvrmb", 0.8, (), 6)).im,
        "panaflo": fan_label(), "pod": pod(), "incep": strip(), "cagelabel": cage_label(), "coverlabel": cover_label(), "dvdlabel": dvd_label(), "dvdstrip": dvd_strip(), "disk": disk_label(), "card": card(), "cagetop": carrier_top(),
        "fan1a": fan_tag("FAN 1A"), "fan1b": fan_tag("FAN 1B"), "statustag": tag(26, 7, "A7231-66550", 3.2, 8, YEL), "cputag": tag(40, 11, "A9666-62010", 3.0, 8, None, 0, (44, 46, 50), True), "cabtag": tag(24, 13, "MADE IN INDIA", 2.6),
        "psutag": tag(70, 40, "DPS-650AB A", 5, 6, None, 0, (44, 46, 50), True), "chanb": tag(30, 7, "CHANNEL B", 3.2), "mesh": punched(100, 50), "mesh2": punched(130, 36),
        "s:dimm": slot(137, 6, C["black"], 1.27, 72), "s:pci": slot(128, 8, C["ivory"], 1.27, 96), "s:agp": slot(76, 8, C["brown"], 1.0, 24), "s:scsi": slot(48, 6, C["black"], 1.27, 80), "atifan": lab.fan_label(), "socket": lab.cells(27, 23, 1.95, C["wblack"], 0.42, 8),
    } | chips()  # fmt: skip
    im, d = canvas(22, 22, 8, C["sinkb"])
    d.ellipse((2, 2, 174, 174), fill=(210, 214, 218))
    d.ellipse((34, 58, 142, 118), fill=(52, 92, 170))  # the maker's oval, its lettering is not legible
    d.ellipse((58, 74, 118, 102), fill=(210, 214, 218))
    pics["atifan"] = im
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    w = 3584
    at, used = pack(pics, w, 6000)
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
    im = im.resize((2816, round(h * 2816 / w)), Image.LANCZOS)
    im.save(f"{a}/zx_inside.png")
    print("[hq] zx_inside", w, h)
    return {"rects": rects, "patch": patch}
