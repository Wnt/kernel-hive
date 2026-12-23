"""Printed matter inside the BBC Micro: both sides of the main board and of the keyboard's board, chip
labels, the power supply's label and its yellow passivated steel. Pillow only, no photo is used."""

import math
import random

import art
import bits
from machines import bbc_layout as lay
from machines import bbc_psuart as psu

MASK, POUR, LINE = (10, 62, 52), (18, 92, 74), (32, 112, 92)
BACK = (30, 146, 118), (54, 192, 154), (112, 218, 184)  # the solder side is seen in the shade
SILK, PAD, TINNED = (222, 214, 122), (142, 152, 138), (212, 214, 208)
PPM = 9.0
EXTRA = {
    "kbtop": (203, 178, 152), "kbedge": (170, 146, 112), "brownpcb": (190, 162, 112), "film": (176, 40, 34), "ochre": (206, 148, 62),
    "bluebox": (34, 104, 196), "trimgreen": (52, 150, 104), "yellow": (214, 178, 74), "greycase": (173, 183, 193), "bluecan": (112, 172, 214),
    "redcan": (196, 74, 58), "tag": (196, 192, 176), "pink": (198, 134, 132), "copper": (186, 92, 38), "amber": (190, 116, 30), "greencan": (30, 128, 62),
    "tie": (226, 226, 220), "earth": (40, 132, 74), "leadred": (178, 30, 38), "leadblack": (30, 30, 34), "leadviolet": (96, 70, 130), "core": (52, 40, 28),
    "brown": (110, 66, 44), "leadblue": (70, 140, 206), "sleeve": (206, 204, 180), "silpack": (150, 202, 218), "ceramic": (92, 70, 62),
    "ribbon": (168, 184, 208), "ribbonlow": (128, 144, 172), "void": (9, 9, 10), "darksteel": (74, 71, 68), "greenpcb": (44, 128, 92), "greenres": (52, 116, 84),
    "stripe": (218, 200, 60), "tape": (118, 46, 14), "copperlit": (150, 70, 22),
}  # fmt: skip


def offset_bus(d, pts, n, pitch, w, col):
    """n parallel tracks along a polyline, mitred at its corners."""
    for i in range(n):
        o, out = (i - (n - 1) / 2) * pitch, []
        for k, p in enumerate(pts):
            a = pts[max(k - 1, 0)]
            b = pts[min(k + 1, len(pts) - 1)]
            u = (p[0] - a[0], p[1] - a[1]) if k else (b[0] - p[0], b[1] - p[1])
            v = (b[0] - p[0], b[1] - p[1]) if k < len(pts) - 1 else u
            u, v = ((q[0] / math.hypot(*q), q[1] / math.hypot(*q)) for q in (u, v))
            m = (-(u[1] + v[1]), u[0] + v[0])
            s = 2 / max(0.3, m[0] ** 2 + m[1] ** 2)
            out.append((p[0] + m[0] * o * s, p[1] + m[1] * o * s))
        d.line(out, fill=col, width=w, joint="curve")


def all_chips():
    """x, y, pins, half row in px, across."""
    out = [(x, y, n, 75 if w else 37.5, False) for _, _, x, y, n, w, _, _ in lay.CHIPS]
    out += [(x, y, 28, 75, False) for _, x, y in lay.EMPTY]
    return out + [(x, y, n, 37.5, True) for _, x, y, n, _ in lay.ACROSS]


def pads(x, y, n, half, across):
    for i in range(n // 2):
        t = (i - (n / 2 - 1) / 2) * 25
        for s in (-1, 1):
            yield ((x + t, y + s * half) if across else (x + s * half, y + t)), s


BUSES = [
    ([(985, 900), (1500, 900), (1560, 960), (1560, 2060)], 8, 11), ([(400, 1020), (1440, 1020), (1492, 1072), (1492, 2080)], 5, 11),
    ([(1100, 960), (1540, 960)], 5, 12), ([(170, 665), (1000, 665)], 5, 12), ([(1765, 660), (1765, 1290)], 8, 10), ([(1765, 1330), (1765, 2080)], 6, 11),
    ([(1780, 600), (3030, 600)], 4, 12), ([(1800, 855), (3040, 855)], 5, 11), ([(2060, 1105), (3000, 1105)], 5, 12), ([(2380, 1368), (3030, 1368)], 5, 11),
    ([(1800, 1625), (2900, 1625)], 5, 12), ([(1500, 2070), (2900, 2070)], 7, 10), ([(150, 1165), (560, 1165)], 5, 11), ([(790, 1110), (790, 1500)], 5, 11),
    ([(1110, 1100), (1110, 1500)], 6, 11), ([(400, 1505), (1300, 1505)], 6, 11), ([(400, 1615), (1180, 1615)], 5, 11), ([(160, 1820), (1180, 1820)], 4, 12),
    ([(400, 2045), (1100, 2045)], 6, 11), ([(1300, 1000), (1300, 2060)], 5, 10), ([(560, 440), (900, 440)], 6, 12), ([(960, 600), (1240, 600)], 5, 12),
    ([(1190, 200), (1190, 640)], 6, 10), ([(1450, 560), (1560, 560), (1560, 900)], 5, 11), ([(1990, 300), (1990, 900)], 5, 11), ([(2060, 860), (2060, 1500)], 5, 10),
    ([(2360, 620), (2360, 1600)], 4, 10), ([(2587, 300), (2587, 1600)], 3, 9), ([(2700, 300), (2700, 1600)], 3, 9), ([(2813, 300), (2813, 1600)], 3, 9),
    ([(2926, 300), (2926, 1600)], 3, 9), ([(2090, 1760), (2090, 2060)], 4, 10), ([(330, 640), (330, 1140)], 5, 10), ([(2040, 330), (2480, 330)], 4, 11),
    ([(300, 455), (420, 575), (420, 660)], 4, 11), ([(840, 480), (840, 660)], 4, 11), ([(1100, 1840), (1300, 2040), (1470, 2040)], 6, 11),
]  # fmt: skip


def tracks(d, rnd, side):
    _, pour, line = (MASK, POUR, LINE) if side == "top" else BACK
    for r in ((1610, 0, 2640, 185), (0, 1540, 24, 2202), (3040, 340, 3067, 2202), (1380, 30, 1480, 190), (190, 5, 520, 60), (150, 1040, 330, 1130), (2400, 1095, 2720, 1150),
              (940, 790, 1200, 870), (1130, 440, 1230, 560), (430, 1990, 660, 2060), (0, 2010, 180, 2120), (2560, 560, 3040, 620)):  # fmt: skip
        d.rectangle(r, fill=pour)
    for pts, n, pitch in BUSES:
        if side == "top":
            offset_bus(d, pts, n, pitch, 5, line)
    for x, y, n, half, across in all_chips():
        for (px, py), s in pads(x, y, n, half, across):
            ln, q = rnd.randrange(14, 50), rnd.choice((-13, 0, 13))
            u, v = ((0, s) if across else (s, 0)) if side == "top" or across else (0, rnd.choice((-1, 1)))
            pts = [(px, py), (px + u * ln, py + v * ln), (px + u * (ln + 13) + v * q, py + v * (ln + 13) + u * q)]
            d.line(pts, fill=line, width=5, joint="curve")
            if side == "top" and rnd.random() < 0.4 and not across:
                d.line(
                    [(px, py), (px - s * 26, py), (px - s * 38, py + 12), (px - s * 38, py + rnd.randrange(30, 130))],
                    fill=line,
                    width=5,
                    joint="curve",
                )
    if side == "back":  # the solder side runs mostly from front to rear, between the rows of pins
        for x in range(50, 3040, 41):
            y = rnd.randrange(40, 300)
            while y < 1950:
                ln, n = rnd.randrange(160, 620), rnd.randrange(2, 5)
                q = rnd.choice((-36, -20, 20, 36))
                pts = [(x, y), (x, y + ln * 0.6), (x + q, y + ln * 0.6 + abs(q)), (x + q, min(2110, y + ln + 40))]
                offset_bus(d, pts, n, 10, 4, line)
                y += ln + rnd.randrange(10, 80)
        for _ in range(170):  # short links across
            x, y, ln = rnd.randrange(60, 2900), rnd.randrange(60, 2080), rnd.randrange(40, 150)
            d.line(
                [(x, y), (x + ln, y), (x + ln + 16, y + 16), (x + ln + 16, y + 60)], fill=line, width=5, joint="curve"
            )
        for _ in range(26):
            x, y = rnd.randrange(60, 2900), rnd.randrange(60, 2000)
            d.polygon([(x, y), (x + 70, y), (x + 70, y + 60), (x + 40, y + 120), (x, y + 90)], fill=pour)


def small_pads():
    """Holes of the small parts, with their radius."""
    for x, y, turned, _ in lay.AXIAL:
        for s in (-1, 1):
            yield x + s * 60 * (1 - turned), y + s * 60 * turned, 10
    for v, ps in ((0, lay.CAPS), (1, lay.CAPS_V)):
        for x, y in ps:
            for s in (-1, 1):
                yield x + s * 25 * (1 - v), y + s * 25 * v, 8
    for x, y, _ in lay.STANDING:
        yield x, y, 9
    for x, y, _, _ in lay.DISCS:
        yield x - 25, y, 9
        yield x + 25, y, 9
    for x, y, _ in lay.TRANSISTORS:
        for q in (-13, 0, 13):
            yield x + q, y, 8
    for x0, y, n in (lay.PL13, lay.PL14, lay.PL15):
        for i in range(n):
            yield x0 + (i - (n - 1) / 2) * 25, y, 9
    for _, cx, n in lay.HEADERS:
        for i in range(n // 2):
            for q in (0, -25):
                yield cx * lay.PXMM + lay.XM + (i - (n / 2 - 1) / 2) * 25, lay.PIN_ROW + q, 9


def board(out):
    rnd = random.Random(6502)
    im = art.Image.new("RGB", (lay.W, lay.H), MASK)
    d = art.ImageDraw.Draw(im)
    tracks(d, rnd, "top")

    def dot(x, y, r, hole=True):
        d.ellipse((x - r, y - r, x + r, y + r), fill=PAD)
        if hole:
            d.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=(60, 74, 60))

    chips = all_chips()
    for _ in range(900):
        x, y = rnd.randrange(40, 3030), rnd.randrange(40, 2130)
        if all(
            abs(x - c[0]) > (c[2] * 6 if c[4] else c[3]) + 16 or abs(y - c[1]) > (c[3] if c[4] else c[2] * 6) + 16
            for c in chips
        ):
            dot(x, y, 6)
    for c in chips:
        for (x, y), _ in pads(*c):
            dot(x, y, 8, False)
    for x, y, r in small_pads():
        dot(x, y, r - 1, False)

    def box(x0, y0, x1, y1, w=4):
        d.rectangle((x0, y0, x1, y1), outline=SILK, width=w)

    def word(x, y, s, px=20, turn=0, **kw):
        psu.put_text(im, x, y, s, px, SILK, turn, **kw)

    for ref, x, y, n, half in [(c[1], c[2], c[3], c[4], 75 if c[5] else 38) for c in lay.CHIPS] + [
        (r, x, y, 28, 75) for r, x, y in lay.EMPTY
    ]:
        h = n * 6.25 + 8
        if half < 50:
            box(x - 26, y - h, x + 26, y + h, 3)
        else:
            box(x - half - 22, y - h - 4, x + half + 22, y + h + 4)
        if ref in ("IC91", "IC89", "IC23"):  # the next chip is too near for a name at the side
            word(x, y - h - 13, ref, 17)
        else:
            word(x - half - 34, y - h + 34, ref, 20, 90)
    for ref, x, y, n, _ in lay.ACROSS:
        box(x - n * 6.25 - 8, y - 26, x + n * 6.25 + 8, y + 26, 3)
        word(x + 20, y + 62, ref, 20)
    for name, x, y, turned in lay.NAMES:
        word(x, y, name, 15, 90 * turned)
    for x, y in lay.CAPS:
        word(x, y - 24, "A", 16)
    for x, y in lay.CAPS_V:
        word(x + 24, y, "A", 16)
    for s, x, y, w, h in lay.LINKS:
        box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        n = max(2, round(max(w, h) / 25))
        for i in range(n):
            t = (i - (n - 1) / 2) * 24
            dot(*((x + t, y) if w >= h else (x, y + t)), 8)
        word(*((x, y + h / 2 + 14) if w >= h else (x - w / 2 - 14, y)), s, 16, 0 if w >= h else 90)
    # name of the board, with the solid acorn beside it
    word(450, 893, "© COPYRIGHT 1982", 15, anchor="lm", wide=0.95)
    word(655, 891, "203,000  Issue 7", 31, anchor="lm", wide=1.38)
    word(410, 977, "ACORN COMPUTERS    Ltd", 31, anchor="lm", wide=1.42)
    d.ellipse((338, 890, 402, 958), fill=SILK)
    d.polygon([(342, 930), (398, 930), (384, 972), (370, 988), (356, 972)], fill=SILK)
    d.line([(336, 926), (404, 926)], fill=MASK, width=5)
    d.line([(370, 890), (376, 868)], fill=SILK, width=9)
    for (_, cx, n), px in zip(lay.HEADERS, (375, 870, 1540, 2010, 2740), strict=True):
        x, w = cx * lay.PXMM + lay.XM, n / 2 * 12.5 + 14
        box(x - w, 2138, x + w, lay.H + 9, 3)
        word(px, 2150, _, 18)
    for name, x, y in (("SK6", 1010, 160), ("SK7", 480, 18), ("PL13", 880, 1588), ("PL14", 232, 1588), ("PL15", 600, 2125), ("X1", 1830, 460), ("X2", 2700, 610),
                       ("VC1", 2470, 520), ("VR1", 395, 1990), ("VR2", 70, 1400), ("VCC1", 318, 1078), ("VCC2", 1195, 655), ("0V", 985, 765), ("0V", 262, 1145),
                       ("-5V", 40, 1600), ("RP1", 545, 1335), ("PL16", 40, 1705)):  # fmt: skip
        word(x, y, name, 18)
    box(262, 0, 448, 166)
    box(500, 1200, 532, 1450, 3)
    for x in range(100, 3060, 98):
        d.line([(x, 2116), (x, 2128)], fill=SILK, width=4)
    for y in range(100, 2150, 98):
        d.line([(0, y), (12, y)], fill=SILK, width=4)
    for x, y in lay.SCREWS:
        d.ellipse((x - 38, y - 38, x + 38, y + 38), fill=PAD)
    d.ellipse((30, 30, 66, 66), fill=(12, 16, 14))
    im.resize((2560, round(lay.H * 2560 / lay.W)), art.Image.LANCZOS).save(out + "_top.png")

    im = art.Image.new("RGB", (lay.W, lay.H), BACK[0])
    d = art.ImageDraw.Draw(im)
    tracks(d, rnd, "back")

    def joint(x, y, r):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 156, 150))
        d.ellipse((x - r * 0.7, y - r * 0.75, x + r * 0.5, y + r * 0.45), fill=TINNED)

    for _ in range(700):
        joint(rnd.randrange(30, 3040), rnd.randrange(30, 2130), 6)
    for c in chips:
        for (x, y), _ in pads(*c):
            joint(x, y, 11)
    for x, y, r in small_pads():
        joint(x, y, r + 1)
    for x in (1960, 2150, 2340):  # lugs of the three round sockets
        joint(x - 140, 40, 18)
        joint(x - 80, 40, 18)
    d.rectangle((2700, 0, 3060, 170), fill=BACK[1])  # hatched ground under the modulator
    for i in range(14):
        d.line([(2700 + i * 40 - 60, 170), (2700 + i * 40 + 60, 0)], fill=BACK[0], width=12)
    d.rectangle((2790, 45, 3000, 125), fill=BACK[0])
    for x, y in lay.SCREWS:
        d.ellipse((x - 38, y - 38, x + 38, y + 38), fill=PAD)
        d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(20, 24, 22))
    im.resize((round(lay.W * 0.48), round(lay.H * 0.48)), art.Image.LANCZOS).save(out + "_back.png")


def keyboard(out, keys, u, esc, edge):
    """Upper half: the bare component side. Lower half: the copper, in the same frame."""
    x0, x1, y0, y1 = lay.KB
    k, rnd = 5.0, random.Random(251)
    w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    im = art.Image.new("RGB", (w, 2 * h), EXTRA["kbtop"])
    d = art.ImageDraw.Draw(im)

    def P(x, y, back=0):
        return ((x - x0) * k, (y1 - y) * k + back * h)

    d.rectangle((0, h, w, 2 * h), fill=(48, 200, 150))
    trace = (176, 246, 208)
    places = [(esc + q["x"] * u, edge + (0.5 - q["row"]) * u) for q in keys] + [(esc + 6.75 * u, edge - 4.5 * u)]

    def run(pts, n=1, pitch=1.7):
        pts = [q for i, q in enumerate(pts) if not i or math.dist(q, pts[i - 1]) > 0.05]
        offset_bus(d, [P(x, y, 1) for x, y in pts], n, pitch * k, 3, trace)

    hx, hy = lay.KX(lay.KB_HEAD[0]), lay.KY(lay.KB_HEAD[1])
    xl, xr, lo, hi = x0 + 38, x1 - 20, y0 + 12, y1 - 27
    # the wide bundle: along the edge with the chips, round the left end, and back along the front
    run([(hx - 6, hi), (xl + 14, hi), (xl, hi - 14), (xl, lo + 12), (xl + 12, lo), (x0 + 175, lo)], 11)
    run([(hx + 24, hi - 1), (xr - 40, hi - 1), (xr - 26, hi - 15), (xr - 26, hi - 34)], 9)
    run([(hx - 16, hi - 14), (xr - 74, hi - 14), (xr - 66, hi - 22)], 6)
    run([(x1 - 9, y0 + 18), (x1 - 9, hi + 2), (x1 - 16, hi + 9), (hx + 60, hi + 9)], 4)
    for i in range(lay.KB_HEAD[2]):  # the header fans out into the bundles
        x = hx + (i - 8) * 2.54
        run([(x, hy), (x, hi + 11 - abs(i - 8) * 0.5), (x + (i - 8) * 0.5, hi + 7 - abs(i - 8) * 0.4)])
    for _, px, py, n, _ in lay.KB_CHIPS:
        for i in range(n // 2):
            x, y = lay.KX(px) + (i - (n / 2 - 1) / 2) * 2.54, lay.KY(py)
            run([(x, y - 3.8), (x, y - 7 - i * 0.7), (x + 4, y - 11 - i * 0.7)])
            if i % 2:
                run([(x, y + 3.8), (x, y + 8), (x + 5, y + 8)])
    rows = {}
    for x, y in places:
        rows.setdefault(round(y, 1), []).append(x)
    levels = sorted(rows)
    for y in levels:  # from key to key along the row, dodging the contacts
        xs = sorted(rows[y])
        for a, b in zip(xs, xs[1:], strict=False):
            q = rnd.choice((2.4, -2.6, -4.6))
            if b - a < 70:
                run([(a - 3, y), (a - 3 + abs(q), y + q), (b - 3 - abs(q), y + q), (b - 3, y)])
            if rnd.random() < 0.5 and b - a < 30:
                run([(a + 3, y + 5), (a + 6, y + 8), (b, y + 8), (b + 3, y + 5)])
    for y, up in zip(levels, levels[1:], strict=False):  # and from row to row
        for x in rows[y]:
            to = min(rows[up], key=lambda v: abs(v - x - 4))
            if abs(to - x) < 22:
                s = 1 if to > x else -1
                bend = min(abs(to - x), 6.0)
                run(
                    [
                        (x + 3, y + 5),
                        (x + 3, y + 8),
                        (x + 3 + s * bend, y + 8 + bend),
                        (to + 3, up - 5),
                        (to + 3, up + 5),
                    ]
                )
    for i in range(6):  # wide ground areas at the rear corners
        d.line([P(x0 + 5 + i * 3, y1 - 8, 1), P(x0 + 5 + i * 3, y1 - 26 - i * 3, 1)], fill=(74, 218, 168), width=11)

    def joint(x, y, r=1.1):
        a, b = P(x, y, 1)
        r *= k
        d.ellipse((a - r, b - r, a + r, b + r), fill=(136, 144, 132))
        d.ellipse((a - r * 0.7, b - r * 0.7, a + r * 0.5, b + r * 0.5), fill=TINNED)
        a, b = P(x, y)
        d.ellipse((a - 2, b - 2, a + 2, b + 2), fill=(96, 78, 60))

    for x, y in places:
        joint(x - 3.0, y, 1.3)
        joint(x + 3.0, y + 5, 1.3)
    for _, px, py, n, _ in lay.KB_CHIPS:
        for i in range(n // 2):
            for s in (-1, 1):
                joint(lay.KX(px) + (i - (n / 2 - 1) / 2) * 2.54, lay.KY(py) + s * 3.81, 0.9)
    for i in range(lay.KB_HEAD[2]):
        joint(lay.KX(lay.KB_HEAD[0]) + (i - 8) * 2.54, lay.KY(lay.KB_HEAD[1]), 0.9)
    for a, b, c, e in lay.KB_LINKS:
        joint(lay.KX(a), lay.KY(b), 0.8)
        joint(lay.KX(c), lay.KY(e), 0.8)
    for i in range(24):  # the plated-through rows at the left edge of the component side
        joint(lay.KX(130), 118 - i * 2.54, 0.7)
        joint(lay.KX(150), 118 - i * 2.54, 0.7)
    for x, y, r in lay.KB_HOLES:
        for back in (0, 1):
            a, b = P(x, y, back)
            q = (r + 1.2) * k
            d.ellipse((a - q, b - q, a + q, b + q), fill=PAD if back else (186, 160, 134))
    im.save(out)


def chip_face(w, ln, lines, bg, ink, white=None):
    """Top of a chip, w x ln mm, pin 1 up; the text reads downwards as on the board."""
    k = PPM * 2
    im = art.Image.new("RGB", (round(ln * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = (1.5 if w > 8 else 0.9) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg))
    big = w > 8
    if big and not white:  # ejector marks of the moulded packages
        for x in (0.24, 0.8):
            if ln > 38:
                d.ellipse(
                    (im.width * x - 1.7 * k, im.height / 2 - 1.7 * k, im.width * x + 1.7 * k, im.height / 2 + 1.7 * k),
                    outline=tuple(c - 10 for c in bg),
                    width=6,
                )
    if white:
        d.rectangle((im.width * 0.3, im.height * 0.16, im.width * 0.78, im.height * 0.84), fill=(232, 230, 222))
        psu.put_text(im, im.width * 0.54, im.height * 0.5, white, 3.0 * k, (44, 44, 60), 180)
        return im.rotate(-90, expand=True).resize((round(w * PPM), round(ln * PPM)), art.Image.LANCZOS)
    for i, s in enumerate(lines):
        px = min((2.1 if big else 1.45) * k, im.width * 0.82 / max(1, len(s)) / 0.8)
        psu.put_text(im, im.width * 0.52, im.height * (i + 1) / (len(lines) + 1), s, px, ink, name="helv")
    return im.rotate(-90, expand=True).resize((round(w * PPM), round(ln * PPM)), art.Image.LANCZOS)


def bands(cols, bg, w=72, h=16):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        x = 0.18 + 0.16 * i + (0.06 if i == len(cols) - 1 else 0)
        d.rectangle((x * w, 0, (x + 0.09) * w, h), fill=c)
    return im


def arrows(bg, ink):
    im = art.Image.new("RGB", (150, 120), bg)
    d = art.ImageDraw.Draw(im)
    for y in (30, 90):
        d.polygon([(30, y - 16), (70, y), (30, y + 16)], fill=ink)
        d.rectangle((70, y - 5, 130, y + 5), fill=ink)
    return im


def modulator_label(k=12):
    im = art.Image.new("RGB", (30 * k, 17 * k), (232, 230, 224))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 30 * k, 4.6 * k), fill=(214, 56, 40))
    d.rectangle((0, 4.6 * k, 30 * k, 8.4 * k), fill=(26, 24, 26))
    for i in range(5):
        x = (2.6 + i * 1.5) * k
        d.polygon(
            [(x, 1.6 * k), (x + 0.7 * k, 2.6 * k), (x, 3.6 * k), (x - 0.7 * k, 2.6 * k)],
            outline=(236, 234, 228),
            width=3,
        )
    psu.put_text(im, 2 * k, 6.5 * k, "ASTEC", 1.8 * k, (236, 234, 228), anchor="lm", wide=1.1)
    psu.put_text(im, 12 * k, 6.6 * k, "INTERNATIONAL", 1.0 * k, (236, 234, 228), anchor="lm", wide=1.2)
    psu.put_text(im, 13 * k, 11 * k, "UM 1233 E36", 1.7 * k, (70, 70, 74), name="helv", wide=1.1)
    psu.put_text(im, 10 * k, 14.6 * k, "MALAYSIA", 1.4 * k, (70, 70, 74), name="helv", wide=1.1)
    return im


def artwork(a, keys, u, esc, edge):
    board(f"{a}/bbc_board")
    keyboard(f"{a}/bbc_kb.png", keys, u, esc, edge)
    psu.passivated(f"{a}/bbc_steel.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects, seen = {}, {}, {}
    pics = []

    def put(name, im):
        pics.append((name, im))

    chip, grey = bits.PATCHES["chip"], (166, 166, 162)
    for _, ref, _, _, pins, wide, _, text in lay.CHIPS:
        key = (text, pins)
        if key in seen:
            seen[key].append(ref)
            continue
        seen[key] = [ref]
        w, bg = (15.24 if wide else 7.62) - 2.0, chip
        ink = (190, 190, 186) if text[0] in ("R6502AP", "VTI  8347", "FERRANTI", "SAA 5050") else grey
        if text[0] == "P8271":
            ink = (206, 206, 202)
        dnfs = text[0] == "DNFS"
        put(
            ref,
            chip_face(w, pins / 2 * 2.54 + 0.3, text, EXTRA["ceramic"] if dnfs else bg, ink, "DNFS" if dnfs else None),
        )
    for ref, _, _, pins, text in [*lay.ACROSS, *lay.KB_CHIPS]:
        put(ref, chip_face(5.62, pins / 2 * 2.54 + 0.3, text, chip, grey))
    tan, blue = (192, 158, 112), (120, 160, 190)
    k, br, r, o, y, v, g, gold = (
        (24, 22, 22),
        (92, 54, 30),
        (170, 36, 30),
        (206, 106, 36),
        (222, 186, 50),
        (110, 66, 130),
        (50, 120, 66),
        (186, 150, 70),
    )
    for i, (cols, bg) in enumerate(
        (((br, k, r, gold), tan), ((r, r, o, gold), tan), ((y, v, r, gold), tan), ((o, o, br, gold), tan))
    ):
        put(f"res{i}", bands(cols, bg))
    put("rese", bands((g, br, k, br), blue))
    put("diode", bands((), (160, 74, 48)))
    put("can", bands((), (24, 34, 62)))
    put("lying", arrows((30, 58, 112), (222, 226, 230)))
    put("supply", psu.supply_label())
    put("danger", psu.danger())
    put("psuboard", psu.supply_board())
    put("psusolder", psu.supply_solder())
    for name, im in zip(("window", "winding"), psu.choke_faces(), strict=True):
        put(name, im)
    put("um1233", modulator_label())
    for name, im in sorted(pics, key=lambda p: -p[1].height):
        rects[name] = (at.add(im), im.width / im.height)
    for (_, _), refs in seen.items():
        for q in refs[1:]:
            rects[q] = rects[refs[0]]
    for n, c in {**bits.PATCHES, **EXTRA}.items():
        q = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/bbc_inside.png")
    return {"in_uv": uv, "in": rects}
