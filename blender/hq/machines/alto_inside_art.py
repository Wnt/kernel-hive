"""Pictures for the inside of the Alto II cabinet, all drawn: cards, backplane, labels, fan, supply faces, flat cable.
Places come from alto_layout.py; what was traced or read is in alto.sources.md, "Inside"."""

import math
import random

import art
import inside_art as ia
from machines import alto_layout as lay

GREEN, SILK, GILT = (30, 58, 42), (176, 188, 172), (150, 138, 92)
TEAL, RED, CHIP = (42, 168, 164), (192, 36, 42), (36, 35, 37)
YELLOW = (138, 120, 66)
RAY, LHR = (70, 124, 160), (28, 84, 150)
EXTRA = {
    "pinrow": (112, 112, 108),
    "teal": TEAL, "sred": RED, "net": (150, 208, 178), "ram": (78, 62, 92), "card": GREEN, "cardedge": (112, 108, 70), "gilt": YELLOW, "giltdark": (120, 106, 66),
    "ray": RAY, "lhr": LHR, "lhrdark": (24, 52, 88), "lugy": (214, 178, 30), "lugb": (28, 78, 170), "loomo": (222, 126, 88), "loomr": (198, 74, 104), "loomw": (214, 210, 200),
    "wrap": (48, 104, 182), "wrapdark": (34, 76, 146), "wrapl": (120, 176, 214), "pinhead": (176, 146, 78), "nylon": (222, 220, 206), "grey": (160, 163, 160), "greydark": (118, 121, 119),
    "led": (132, 12, 18), "zincs": (168, 173, 174), "zincd": (118, 124, 126), "flat": (134, 153, 167), "tape": (186, 166, 122), "disc": (62, 156, 142), "well": (24, 24, 26), "purple": (92, 62, 124), "hub": (92, 104, 98), "ceramic": (176, 172, 158),
}  # fmt: skip


def canvas(w, h, bg, k):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def words(im, s, x, y, cap, k, ink, spec="Helvetica", turn=0, anchor="c"):
    """One line of type, capitals `cap` mm high, its middle (or left end) at x, y."""
    if not s:
        return
    px = cap * k / 0.715
    big = max(1.0, 30 / px)  # small type is set large and shrunk: the font cannot be cut that small
    t = art.text(s, spec, px * big, ink, 1)
    t = t.resize((max(1, round(t.width / big)), max(1, round(t.height / big))), art.Image.LANCZOS)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - (t.width / 2 if anchor == "c" else 0)), round(y * k - t.height / 2)), t)


# --- cards --------------------------------------------------------------------


def span(kind):
    """(across, along) in mm of a part's outline on the board."""
    if kind in ("net", "ram", "x14", "x16"):
        return {"net": 20.6, "ram": 20.6, "x14": 18.2, "x16": 20.6}[kind], 9.4
    if isinstance(kind, str) and kind[0] in "ep":
        kind = int(kind[1:])
    if isinstance(kind, str):
        return (2.6, float(kind[1:])) if kind[0] == "s" else (float(kind[1:]), 2.6)
    return (17.0 if kind == 24 else 9.4), kind / 2 * 2.54 + 1.6


def card(name, legend, k=3.7):
    """Component side as in the assembly drawing: lever edge at the top."""
    im, d = canvas(lay.WIDE, lay.LONG, GREEN, k)
    r = random.Random(name)
    dark, pale = ia.mix(GREEN, (0, 0, 0), 0.22), ia.mix(GREEN, (130, 170, 140), 0.24)
    rows = lay.chips(name)
    for _ in range(420):  # tracks between the rows
        x, y, n = r.uniform(6, lay.WIDE - 6), r.uniform(12, lay.LONG - 14), r.randint(1, 5)
        ln, up = r.uniform(12, 60), r.random() < 0.7
        for i in range(n):
            a, b = (x + i * 1.27) * k, (y + i * 1.27) * k
            d.line(
                (a, y * k, a, (y + ln) * k) if up else (x * k, b, (x + ln) * k, b),
                fill=pale if (i + n) % 3 else dark,
                width=2,
            )
    for _ in range(900):
        x, y = r.randint(3, 70) * 2.54, r.randint(5, 97) * 2.54
        d.ellipse((x * k - 2, y * k - 2, x * k + 2, y * k + 2), fill=(142, 146, 128))
    if name == "terminator":  # mostly empty: rows of open holes
        for u in range(10):
            for v in range(8):
                for s in (-3.81, 3.81):
                    for i in range(8):
                        x, y = 19.5 + u * 16.4 + s, 26 + v * 25.6 + i * 2.54
                        d.ellipse((x * k - 3, y * k - 3, x * k + 3, y * k + 3), fill=(158, 160, 146))
    n = 0
    for t, kind, us in rows:
        w, h = span(kind)
        for u in us:
            n += 1
            d.rectangle(
                [v * k for v in (u - w / 2 - 0.6, t - h / 2 - 0.6, u + w / 2 + 0.6, t + h / 2 + 0.6)],
                outline=ia.mix(GREEN, SILK, 0.35),
            )
            if name == "control" and kind != "s15" and str(kind)[0] != "h":
                capacitor(d, k, *((u - 7.6, t) if t < 120 else (u + 1, t - h / 2 - 3.0)), t < 120)
            elif isinstance(kind, int):
                words(im, f"A{n}", u, t - h / 2 - 2.0, 1.2, k, SILK)
                y = (t + h / 2 + 2.6) * k
                d.ellipse((u * k - 9, y - 4, u * k + 9, y + 4), fill=(186, 140, 62))
                for s in (-1, 1):
                    d.line((u * k + s * 9, y, u * k + s * 15, y), fill=(190, 190, 184), width=2)
    if name == "control":  # the one card with a straight photo: its legend runs along the side
        words(im, legend, lay.WIDE - 5.4, 108, 3.4, k, SILK, turn=270)
        for x, y in ((112, 10.4), (112, 15.8), (134, 10.4), (134, 15.8), (156, 10.4), (18, 145), (45, 145), (68, 145), (127, 114), (147, 114), (171, 114)):  # fmt: skip
            d.line((x * k - 22, y * k, x * k + 22, y * k), fill=(190, 190, 184), width=2)
            d.rectangle((x * k - 11, y * k - 4, x * k + 11, y * k + 4), fill=(206, 184, 148))
            for i, c in enumerate(((150, 60, 40), (40, 36, 34), (176, 44, 40))):
                d.rectangle((x * k - 7 + 5 * i, y * k - 4, x * k - 5 + 5 * i, y * k + 4), fill=c)
        for y in (232.5, 237.5):
            d.rectangle((161 * k, y * k - 7, 173 * k, y * k + 7), fill=(186, 186, 176))
    elif legend:
        words(im, legend, lay.WIDE * 0.5, 5.6, 2.6, k, SILK, turn=180)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=ia.mix(GREEN, GILT, 0.5), width=2)
    return im


def capacitor(d, k, x, y, up):
    """Red dipped capacitor lying on the board, with its two wires."""
    a, b, c = (4, 9, 15) if up else (9, 4, 15)
    x, y = x * k, y * k
    d.line((x, y - c, x, y + c) if up else (x - c, y, x + c, y), fill=(190, 190, 184), width=2)
    d.rounded_rectangle((x - a - 1, y - b, x + a + 1, y + b), 4, fill=(176, 26, 38))


def under(k=3):
    """Solder side, the same for every card."""
    im, d = canvas(lay.WIDE, lay.LONG, ia.mix(GREEN, (0, 0, 0), 0.1), k)
    for u in range(10):
        for v in range(8):
            for s in (-3.81, 3.81):
                for i in range(8):
                    x, y = 12.6 + u * 17.78 + s, 14 + v * 29.8 + i * 2.54
                    d.ellipse((x * k - 2.5, y * k - 2.5, x * k + 2.5, y * k + 2.5), fill=(166, 168, 158))
    return im


def fingers(k=8):
    im, d = canvas(60, 10, GREEN, k)
    for i in range(23):
        d.rectangle([v * k for v in (1.0 + i * 2.54, 0.6, 2.7 + i * 2.54, 10)], fill=(158, 134, 82))
    return im


def socket(pins, colour, k=12):
    """Top of a coloured socket round its chip: pins along the picture's height."""
    ln = pins / 2 * 2.54 + 1.6
    im, d = canvas(9.4, ln, ia.mix(colour, (0, 0, 0), 0.15), k)
    d.rectangle([v * k for v in (0.9, 2.0, 8.5, ln - 2.0)], fill=ia.mix(CHIP, GREEN, 0.4))
    for s in (0.9, 7.3):
        for i in range(pins // 2):
            y = (ln - (pins / 2 - 1) * 2.54) / 2 + i * 2.54
            d.rectangle([v * k for v in (s, y - 0.5, s + 1.2, y + 0.5)], fill=(176, 176, 168))
    return im


def open_socket(pins, colour, k=12):
    """Empty socket: gilt mouths of the contacts, two round holes in the web between them."""
    ln = pins / 2 * 2.54 + 1.6
    im, d = canvas(9.4, ln, colour, k)
    for s in (0.9, 8.5):
        for i in range(pins // 2):
            y = (ln - (pins / 2 - 1) * 2.54) / 2 + i * 2.54
            d.ellipse([v * k for v in (s - 0.75, y - 0.75, s + 0.75, y + 0.75)], fill=(196, 172, 112))
            d.ellipse([v * k for v in (s - 0.35, y - 0.35, s + 0.35, y + 0.35)], fill=(30, 28, 26))
    for y in (4.2, ln - 4.2):
        d.ellipse([v * k for v in (3.5, y - 1.2, 5.9, y + 1.2)], fill=ia.mix(colour, (0, 0, 0), 0.6))
    return im


def paper(k=10):
    """Chip with a blank paper label stuck on it: the version numbers written there are left out."""
    im = chip(6.4, 19.4, CHIP, k)
    art.ImageDraw.Draw(im).rounded_rectangle([v * k for v in (0.5, 4.2, 5.9, 15.4)], 8, fill=(222, 214, 184))
    return im


def chip(w, h, colour, k=10):
    im, d = canvas(w, h, colour, k)
    d.ellipse([v * k for v in (w / 2 - 0.8, 0.2, w / 2 + 0.8, 1.6)], fill=ia.mix(colour, (0, 0, 0), 0.4))
    for i, s in enumerate((0.62, 0.4)):
        x = w * (0.42 + 0.2 * i) * k
        d.line(
            (x, h * (0.5 - s / 2) * k, x, h * (0.5 + s / 2) * k), fill=ia.mix(colour, (200, 200, 196), 0.24), width=5
        )
    return im


# --- backplane ----------------------------------------------------------------


def backplane(k=4):
    """Seen from the left side of the cabinet: the rear edge is at the left, the first slot at the top."""
    (y0, y1), (z0, z1) = lay.BACK_Y, lay.BACK_Z
    im, d = canvas(y1 - y0, z1 - z0, (172, 176, 174), k)
    r = random.Random(7)

    def at(y, z):
        return (y1 - y) * k, (z1 - z) * k

    for _ in range(5200):  # tinned: mottled
        x, y, s = r.uniform(0, im.width), r.uniform(0, im.height), r.uniform(3, 12)
        c = r.choice(((178, 182, 180), (166, 170, 168), (174, 177, 174)))
        d.ellipse((x, y, x + s, y + s * 0.6), fill=c)
    a, b = at(lay.PIN_Y[1] + 4, 0)[0], at(lay.PIN_Y[0] - 4, 0)[0]
    for n in range(1, lay.SLOTS + 1):
        z = lay.slot(n)
        for dz in (-3.2, 3.2):
            y = at(0, z + dz)[1]
            d.rectangle((a, y - 9, b, y + 9), fill=(142, 132, 100) if n > 4 else (160, 160, 150))
            for i in range(lay.PINS):
                x = at(lay.PIN_Y[1] - 2.0 - i * 2.54, 0)[0]
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(58, 48, 30))
        words(im, f"J{n}", (y1 - 104), (z1 - z), 2.4, k, (52, 56, 58))
    for i in range(900):  # the lowest layers of wrapped wire: along a row, then down a column
        n = r.choices(range(1, 22), [4 if 3 < q < 13 else 1 for q in range(21)])[0]
        m = min(21, max(1, n + r.choice((-4, -3, -2, -1, -1, 1, 1, 2, 3, 5))))
        y = r.uniform(*lay.PIN_Y)
        q = min(lay.PIN_Y[1], max(lay.PIN_Y[0], y + r.gauss(0, 30)))
        p, e = at(y, lay.slot(n) + r.choice((-3.2, 3.2)) + 3), at(q, lay.slot(m) + r.choice((-3.2, 3.2)))
        c = r.choices(
            ((46, 98, 178), (34, 74, 146), (74, 128, 196), (196, 196, 190), (196, 160, 50)), (10, 7, 5, 0.8, 0.4)
        )[0]
        d.line((*p, e[0], p[1] + r.uniform(-5, 5), *e), fill=c, width=2, joint="curve")
    words(im, "ALTO II  PWB NO. 216288", y1 - 91, 112, 3.4, k, (48, 52, 54), turn=-90)
    for s, y in lay.LEDS:
        words(im, s, y1 - y, 3.4, 2.0, k, (48, 52, 54))
    words(im, "NORM", y1 - lay.SWITCH[0], 14, 1.9, k, (48, 52, 54))
    words(im, "ALT", y1 - lay.SWITCH[0], 33, 1.9, k, (48, 52, 54))
    for (y, _), s in zip(((290.5, 0), (309.0, 0)), ("+5V", "GND"), strict=True):
        words(im, s, y1 - y, z1 - lay.BAR_Z[1] - 4, 2.4, k, (48, 52, 54))
    return im


# --- labels ---------------------------------------------------------------------


def label(w, h, rows, k=8, frame=2.0, ink=(172, 40, 44)):
    im, d = canvas(w, h, (228, 228, 222), k)
    if frame:
        d.rectangle([v * k for v in (0.8, 0.8, w - 0.8, h - 0.8)], outline=(186, 34, 40), width=round(frame * k))
    for s, y, cap in rows:
        words(im, s, w / 2, y, cap, k, ink, "Helvetica:bold" if cap > 3 else "Helvetica")
    return im


def numbers(k=3.5):
    """Slot numbers on a card post, 1 at the top."""
    im, _ = canvas(26, lay.TOP - lay.BASE, YELLOW, k)
    for n in range(1, lay.SLOTS + 1):
        words(im, str(n), 13, lay.TOP - lay.slot(n) + 1, 3.4, k, (40, 34, 22))
    return im


def breaker(k=6):
    im, _ = canvas(62, 30, YELLOW, k)
    words(im, "OFF", 50, 15, 2.4, k, (40, 34, 22), turn=90)
    words(im, "ON", 13, 15, 2.4, k, (40, 34, 22), turn=90)
    words(im, "POWER", 31, 26.5, 2.4, k, (40, 34, 22))
    return im


def tape(s, k=12):
    """Embossed plastic label."""
    im, _ = canvas(34, 9, (22, 22, 24), k)
    words(im, s, 17, 4.5, 4.2, k, (226, 226, 220))
    return im


def nameplate(k=8):
    """Raytheon plate; the box for the serial number stays empty."""
    im, d = canvas(48, 40, (24, 25, 27), k)
    pale = (198, 200, 198)
    words(im, "RAYTHEON COMPANY", 24, 5, 2.5, k, pale)
    for i, (s, v) in enumerate((("SERIAL", ""), ("OUTPUT", "12 V   15 A"), ("INPUT", "115 V   60 HZ"))):
        y = 13 + i * 9.4
        words(im, s, 3, y, 2.2, k, pale, anchor="l")
        d.rectangle([q * k for q in (20, y - 3.4, 45, y + 3.4)], fill=(150, 152, 152))
        words(im, v, 32.5, y, 2.0, k, (30, 30, 32))
    return im


# --- sheet metal faces -----------------------------------------------------------


def dots(d, k, x, y, w, h, fill, r=None):
    if r is None:
        d.rectangle([v * k for v in (x - w / 2, y - h / 2, x + w / 2, y + h / 2)], fill=fill)
    else:
        d.rounded_rectangle([v * k for v in (x - w / 2, y - h / 2, x + w / 2, y + h / 2)], radius=r * k, fill=fill)


def inner(r):
    """What shows through a hole: mostly dark, some wires and parts."""
    return r.choice(((22, 26, 28),) * 12 + ((92, 96, 92), (132, 92, 48), (104, 40, 38), (56, 88, 72), (150, 150, 142)))


def ray_rear(k=3.5):
    """Square holes in rows of twelve; round the plate, which hangs upside down, three at each side."""
    w, h = 130.0, 298.0
    im, d = canvas(w, h, RAY, k)
    r = random.Random(3)
    for j in range(27):
        for i in range(12):
            if 11 <= j <= 16 and 3 <= i <= 8:
                continue
            dots(d, k, 13.5 + i * 9.36, 24 + j * 9.36, 5.6, 5.6, inner(r))
    p = nameplate(6).rotate(180).resize((round(50 * k), round(41 * k)), art.Image.LANCZOS)
    im.paste(p, (round((w / 2 - 25) * k), round((24 + 13.4 * 9.36 - 20) * k)))
    dots(d, k, w / 2, 8, 5, 5, (180, 182, 180), 2.5)
    return im


def ray_side(k=4):
    """Broad side towards the middle: two fields of round holes, a few screws, a seam with a row of slots."""
    w, h = 80.0, 298.0
    im, d = canvas(w, h, RAY, k)
    r = random.Random(4)
    for y0, n in ((92, 9), (238, 6)):
        for j in range(n):
            for i in range(8):
                dots(d, k, 14 + i * 7.4, y0 + j * 7.4, 4.6, 4.6, inner(r), 2.3)
    for j in range(34):
        dots(d, k, w - 3, 26 + j * 7.8, 2.2, 4.4, (20, 30, 38))
    for x, y in ((12, 52), (52, 66), (12, 214), (62, 214), (34, 14)):
        dots(d, k, x, y, 5, 5, (186, 188, 186), 2.5)
        dots(d, k, x, y, 3.4, 0.7, (40, 42, 44))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=ia.mix(RAY, (0, 0, 0), 0.3), width=2)
    return im


def lhr_end(k=3.5):
    """Rear end of the 5 V supply: upright rounded slots in staggered columns."""
    w, h = 74.0, 298.0
    im, d = canvas(w, h, LHR, k)
    r = random.Random(5)
    for i in range(5):
        for j in range(11):
            y = 38 + j * 23 + (i % 2) * 11.5
            if y < h - 20:
                dots(d, k, 12 + i * 9.4, y, 4.4, 18, inner(r) if r.random() < 0.6 else (190, 196, 196), 2.2)
    d.rectangle([v * k for v in (57, 0, 57.8, h)], fill=(18, 58, 108))
    dots(d, k, 26, 9, 5.4, 5.4, (184, 186, 186), 2.7)
    return im


def lhr_side(k=3.5):
    """Broad side: lying slots in staggered rows over the whole height."""
    w, h = 234.0, 298.0
    im, d = canvas(w, h, (26, 72, 132), k)
    r = random.Random(6)
    for j in range(26):
        for i in range(10):
            x = 22 + i * 20.6 + (j % 2) * 10.3
            if x < w - 12:
                dots(d, k, x, 34 + j * 9.6, 16, 3.6, inner(r) if r.random() < 0.3 else (12, 20, 30), 1.8)
    for x in (30, 118, 206):
        dots(d, k, x, 10, 5.4, 5.4, (184, 186, 186), 2.7)
    return im


def fan(k=3.5):
    """Front of a 119 mm fan: five broad blades behind a wire guard."""
    s = lay.FAN
    im, d = canvas(s, s, (26, 26, 27), k)
    c = s / 2
    d.ellipse([v * k for v in (2.5, 2.5, s - 2.5, s - 2.5)], fill=(12, 12, 13))
    for i in range(5):
        a = math.radians(72 * i + 12)
        p = [
            (c + q * math.cos(a + t), c + q * math.sin(a + t))
            for q, t in ((21, 0), (40, 0.12), (55, 0.34), (55, 0.98), (40, 0.86), (21, 0.8))
        ]
        d.polygon([v * k for xy in p for v in xy], fill=(35, 36, 37))
        d.line([v * k for xy in p[:3] for v in xy], fill=(58, 60, 60), width=4)
    d.ellipse([v * k for v in (c - 22, c - 22, c + 22, c + 22)], fill=(84, 96, 90), outline=(40, 42, 42), width=6)
    for x in (8, s - 8):
        for y in (8, s - 8):
            dots(d, k, x, y, 6, 6, (112, 114, 112), 3)
    return im


def mesh(k=5):
    """Expanded metal of the filter, diamonds 13 x 5.6 mm as behind the front slots."""
    im, d = canvas(78, 56, (30, 30, 29), k)
    a, b = 13.0, 5.6
    for j in range(-1, 21):
        for i in range(-1, 7):
            x, y = i * a + (j % 2) * a / 2, j * b / 2
            q = [
                (x * k, y * k),
                ((x + a / 2) * k, (y + b / 2) * k),
                (x * k, (y + b) * k),
                ((x - a / 2) * k, (y + b / 2) * k),
            ]
            d.line([*q, q[0]], fill=(168, 170, 166), width=5)
    return im


def ribbon(k=6):
    """Flat grey cable, 51 x 60 mm, repeats along its length; the first wire is red."""
    im, d = canvas(51, 60, (134, 153, 167), k)
    p = im.width / 40
    for i in range(40):
        d.rectangle((i * p, 0, i * p + 2, im.height), fill=(104, 122, 136))
        d.rectangle((i * p + p * 0.45, 0, i * p + p * 0.45 + 2, im.height), fill=(154, 172, 184))
    d.rectangle((0, 0, p, im.height), fill=(156, 40, 66))
    return im


# --- drive ----------------------------------------------------------------------


def drive_card(seed, bg, blue, w=200, h=92, k=3):
    im, d = canvas(w, h, bg, k)
    r = random.Random(seed)
    lead = ia.mix(bg, (210, 210, 200), 0.4)
    for _ in range(90):
        x, y, ln = r.uniform(4, w - 30), r.uniform(4, h - 14), r.uniform(8, 46)
        d.line(
            (x * k, y * k, (x + ln) * k, y * k) if r.random() < 0.6 else (x * k, y * k, x * k, (y + ln * 0.4) * k),
            fill=lead,
            width=3,
        )
    for i in range(int(w // 22)):
        for j in range(4):
            x, y = 14 + i * 22 + r.uniform(-1, 1), 12 + j * 21
            if blue and i % 3 != 1:
                for q in range(4):
                    dots(d, k, x - 6 + q * 3.6, y, 2.4, 11, (62, 150, 184) if q % 4 else (178, 132, 84), 1.1)
            elif r.random() < 0.8:
                dots(d, k, x, y, 17, 7, (32, 32, 34))
            else:
                dots(d, k, x, y, 9, 9, (172, 172, 166), 4.5)
    return im


def motherboard(k=2.5):
    im, d = canvas(400, 110, (22, 66, 58), k)
    r = random.Random(9)
    for _ in range(140):
        x, y, ln = r.uniform(4, 380), r.uniform(4, 104), r.uniform(10, 70)
        d.line((x * k, y * k, min(396, x + ln) * k, y * k), fill=(34, 88, 76), width=4)
    for _ in range(260):
        x, y = r.randint(2, 156) * 2.54, r.randint(2, 41) * 2.54
        dots(d, k, x, y, 1.4, 1.4, (150, 168, 156), 0.7)
    d.rectangle((0, 0, im.width, 5 * k), fill=(150, 130, 74))
    return im


def block(k=10):
    """Mating face of the rectangular connector: five rows of gilt pins in grey."""
    im, d = canvas(46, 18, (140, 142, 140), k)
    for j in range(4):
        for i in range(13):
            dots(d, k, 5 + i * 3 + (j % 2) * 1.0, 4 + j * 3.3, 1.5, 1.5, (196, 164, 92), 0.75)
    return im


def cloud(r, n, size):
    """Soft blotches, n across the tile, that repeat without a seam."""
    c = art.Image.new("L", (n, n))
    c.putdata([r.randrange(256) for _ in range(n * n)])
    t = art.Image.new("L", (3 * n, 3 * n))
    for i in range(9):
        t.paste(c, (i % 3 * n, i // 3 * n))
    return t.resize((3 * size, 3 * size), art.Image.BICUBIC).crop((size, size, 2 * size, 2 * size))


def chromate(path, size=1024):
    """Tile of yellow chromated sheet, 360 mm: dark olive with green, pink and gold clouds and a fine speckle."""
    r = random.Random(11)
    im = art.Image.new("RGB", (size, size), (142, 126, 76))
    for n, low, much, colour in (
        (4, 118, 11, (104, 130, 62)), (3, 122, 11, (172, 112, 92)), (4, 135, 11, (182, 166, 92)), (9, 130, 4, (100, 86, 54)), (23, 140, 5, (158, 144, 84)), (47, 140, 5, (112, 100, 60)),
    ):  # fmt: skip
        mask = cloud(r, n, size).point(lambda v, low=low, much=much: min(150, max(0, v - low) * much // 10))
        im = art.Image.composite(art.Image.new("RGB", im.size, colour), im, mask)
    dust = art.Image.new("L", (size, size))
    dust.putdata([r.randrange(256) for _ in range(size * size)])
    im = art.Image.composite(
        art.Image.new("RGB", im.size, (186, 172, 112)), im, dust.point(lambda v: max(0, v - 150) * 7 // 10)
    )
    im = art.Image.composite(
        art.Image.new("RGB", im.size, (52, 44, 28)), im, dust.point(lambda v: max(0, 100 - v) * 7 // 10)
    )
    d = art.ImageDraw.Draw(im, "RGBA")
    for _ in range(60):  # hair scratches
        x, y, a, ln = r.randrange(size), r.randrange(size), r.random() * math.pi, r.randrange(15, 70)
        d.line((x, y, x + ln * math.cos(a), y + ln * math.sin(a)), fill=(206, 196, 142, 60))
    im.save(path)


def chromedge(path, size=256):
    """Folds and cut edges of the same sheet: bright gold, slightly mottled."""
    r = random.Random(5)
    im = art.Image.new("RGB", (size, size), (204, 176, 98))
    im = art.Image.composite(
        art.Image.new("RGB", im.size, (160, 122, 62)), im, cloud(r, 9, size).point(lambda v: max(0, v - 110))
    )
    im = art.Image.composite(
        art.Image.new("RGB", im.size, (178, 172, 96)), im, cloud(r, 7, size).point(lambda v: max(0, v - 130))
    )
    im.save(path)


def dark(source, path):
    """The two terminal covers: the same finish, much darker in the photos."""
    im = art.Image.open(source).convert("RGB").resize((512, 512), art.Image.LANCZOS)
    im.point([round(v * f) for f in (0.46, 0.45, 0.42) for v in range(256)]).save(path)


def flank(pins, colour, k=12):
    """Long side of a socket: its coloured wall, and the legs of the chip that go in from above."""
    ln = pins / 2 * 2.54 + 1.6
    im, d = canvas(ln, 4.4, colour, k)
    d.rectangle([v * k for v in (0, 0, ln, 1.3)], fill=ia.mix(CHIP, colour, 0.3))
    for i in range(pins // 2):
        x = (ln - (pins / 2 - 1) * 2.54) / 2 + i * 2.54
        d.rectangle([v * k for v in (x - 0.6, 0, x + 0.6, 1.9)], fill=(186, 186, 178))
    return im


def artwork(a):
    chromate(f"{a}/alto_chromate.png")
    chromedge(f"{a}/alto_chromedge.png")
    dark(f"{a}/alto_chromate.png", f"{a}/alto_chromdark.png")
    seen = {}
    for name, legend, _ in lay.CARDS.values():
        seen.setdefault("c_" + name, card(name, legend))
    pics = [*seen.items(), ("under", under()), ("fingers", fingers()), ("back", backplane()), ("ribbon", ribbon()), ("fan", fan()), ("mesh", mesh()),
            ("s14", socket(14, RED)), ("s16", socket(16, TEAL)), ("s18", socket(18, (46, 46, 48))), ("s16o", open_socket(16, TEAL)), ("s18o", open_socket(18, (46, 46, 48))), ("paper", paper()), ("s14e", flank(14, RED)), ("s16e", flank(16, TEAL)), ("s18e", flank(18, (46, 46, 48))), ("chip", chip(6.4, 19.4, CHIP)), ("ram", chip(6.8, 19.6, (78, 62, 92))),
            ("net", chip(7.6, 20.4, (150, 208, 178))), ("rom", chip(13.4, 31, (150, 146, 134))), ("numbers", numbers()), ("breaker", breaker()), ("dsply", tape("DSPLY")),
            ("extended", label(82, 10, [("EXTENDED MEMORY", 5, 4.2)], frame=0, ink=(28, 28, 30))),
            ("warn_disk", label(98, 38, [("WARNING!", 7.5, 3.8), ("DISCONNECT DISK CABLE FROM PM MODULE", 14, 2.2), ("BEFORE PULLING CHASSIS BEYOND FIRST STOP", 18.4, 2.2), ("CAUTION!", 25, 3.4), ("115 VAC EXPOSED IF PULLED BEYOND FIRST STOP", 31.4, 2.1)], frame=1.2)),
            ("warn_slide", label(74, 26, [("WARNING!", 7.4, 3.8), ("DO NOT SLIDE OUT PROCESSOR CHASSIS", 14.4, 2.0), ("WHEN DISK DRIVE UNIT IS EXTENDED", 19.2, 2.0)], frame=1.2)),
            ("ray_rear", ray_rear()), ("ray_side", ray_side()), ("lhr_end", lhr_end()), ("lhr_side", lhr_side()),
            ("drv_a", drive_card(1, (176, 172, 150), False)), ("drv_b", drive_card(2, (40, 96, 74), False)), ("drv_c", drive_card(3, (192, 188, 160), True)), ("drv_mother", motherboard()), ("block", block())]  # fmt: skip
    uv, rects = ia.pack(pics, f"{a}/alto_inside.png", (4096, 4096), EXTRA)
    return {"in_uv": uv, "in": rects}
