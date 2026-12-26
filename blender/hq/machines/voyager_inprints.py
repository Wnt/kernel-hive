"""Chip tops, labels and other small prints for the inside of the SPARCstation Voyager, all drawn. Wording as far as it can be read on the
photos; serial numbers, bar codes with content and dates are left out. Sources: voyager.sources.md, "Inside".
"""

import math
import random

import sun_mark
from machines.dc5800_labels import Image, ImageDraw, put
from machines.dl380g9_inlabels import COLOURS as GEN9
from machines.dl380g9_inlabels import SILK, P, PB, canvas
from machines.ibm5160_open_art import mix

GREEN, LIGHT, OLIVE, OLIVEL = (38, 50, 30), (112, 138, 40), (52, 60, 28), (112, 136, 40)
DCDC = (14, 104, 62)
INK, PALE, VIOLET, TEAL = (30, 30, 34), (186, 188, 190), (72, 58, 140), (40, 130, 160)
COLOURS = GEN9 | {
    "chip": (41, 42, 45), "ceramic": (84, 76, 104), "ceramicd": (62, 56, 78), "lid": (17, 17, 20), "tant": (206, 158, 74), "tantd": (150, 118, 66), "relay": (222, 92, 44), "xfmr": (118, 40, 44), "ivory": (222, 214, 184), "tin": (188, 190, 188), "edge": (138, 146, 88),
    "cage": (152, 148, 140), "copper": (206, 134, 92), "copperd": (150, 90, 58), "sock": (24, 24, 26), "nylon": (214, 214, 186), "brown": (74, 54, 40), "flex": (176, 92, 40), "flexd": (112, 62, 36), "mint": (190, 204, 184), "red": (126, 46, 34), "ribbon": (178, 178, 178),
    "alu": (184, 186, 186), "alud": (134, 136, 138), "white": (226, 226, 220), "wblue": (44, 76, 160), "worange": (214, 112, 48), "wyellow": (222, 190, 48), "wgreen": (40, 120, 70), "wred": (170, 36, 40), "wblack": (24, 24, 26), "plastic": (22, 22, 25), "psu": (128, 126, 134),
    "psud": (74, 73, 78), "hole": (12, 12, 13), "led": (150, 176, 190), "crystal": (176, 170, 158), "dcdc": DCDC, "dcedge": (40, 128, 84), "coil": (28, 28, 32), "gold": (206, 172, 92), "card": (206, 198, 180), "floppy": (196, 198, 200), "disk": (142, 138, 130), "carrier": (62, 52, 46), "cap2": (122, 116, 112),
}  # fmt: skip


def mark(px, ink, turn=0, diamond=False):
    """Sun's mark, `px` pixels wide before it is turned."""
    size = 47.4 if diamond else sun_mark.SIZE[0]
    t = sun_mark.brand(round(px * 47.0 / size), ink, sub=False, part="diamond" if diamond else None)
    return t.rotate(turn, expand=True) if turn else t


def stamp(im, t, x, y):
    im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)


def top(w, h, rows=(), turn=0, k=8, bg=None, logo=None):
    """Top of a chip as it lies on the board, w x h mm; its print is turned `turn` degrees to the left. Rows: (y, text, size)."""
    a, b = (h, w) if turn % 180 else (w, h)
    im, d = canvas(a, b, k, bg or COLOURS["chip"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=mix(bg or COLOURS["chip"], (0, 0, 0), 0.4), width=2)
    r = 0.045 * min(a, b)
    d.ellipse(
        ((0.09 * min(a, b) - r) * k, (b * 0.9 - r) * k, (0.09 * min(a, b) + r) * k, (b * 0.9 + r) * k),
        fill=mix(bg or COLOURS["chip"], (0, 0, 0), 0.35),
    )
    ink = mix(bg or COLOURS["chip"], (232, 232, 230), 0.72)
    for y, t, mm, *o in rows:
        put(im, (o[0] if o else 0.5) * im.width, y * im.height, t, mm * k, ink, o[1] if len(o) > 1 else P)
    if logo == "att":
        x, y, r = 0.34 * a * k, 0.32 * b * k, 0.11 * a * k
        for i in range(9):
            q = (i - 4) / 4.6
            c = r * math.sqrt(1 - q * q)
            d.line((x - c, y + q * r, x + c, y + q * r), fill=(216, 216, 214), width=max(2, round(r / 9)))
        put(im, 0.62 * a * k, y, "AT&T", 0.115 * a * k, (216, 216, 214), PB)
    if logo == "sun":
        stamp(im, mark(0.56 * a * k, (190, 190, 192)), 0.5 * a * k, 0.74 * b * k)
    if logo == "lsi":
        x, y, s = 0.5 * a * k, 0.26 * b * k, 0.13 * a * k
        d.rectangle((x - 1.35 * s, y - 0.75 * s, x + 1.35 * s, y + 0.75 * s), outline=ink, width=2)
        put(im, x, y, "LSI", 1.3 * s, ink, "Liberation Serif:bold")
    if turn:
        im = im.rotate(turn, expand=True)
    return im


def sticker(s, name, x, y, w, h, turn=0):
    """White label on a board."""
    s.rect(x, y, w, h, (232, 232, 228))
    if name == "uk":
        q = 1 if not turn else -1
        s.text(x + q * w * 0.14, y, "ASSEMBLED IN UK", h * 0.52, TEAL, PB, turn)
        s.text(x - q * w * 0.27, y, "sun", h * 0.66, TEAL, PB, turn)
        a, b = s.p(x - q * w * 0.4, y)
        r = h * 0.36 * s.k
        s.d.polygon([(a, b - r), (a + r, b), (a, b + r), (a - r, b)], fill=TEAL)
    else:
        s.text(
            x, y, {"dev": "DEV-03494", "dash": "DASH02 REV50"}[name], w * (0.5 if name == "dev" else 0.36), INK, PB, 90
        )


def pga():
    """Processor: violet ceramic with gold marks, its round black lid drawn apart."""
    k = 9
    im, d = canvas(43.8, 44.5, k, COLOURS["ceramic"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(58, 52, 72), width=4)
    for x, y in (
        (5.6, 5.6),
        (5.6, 9.0),
        (38, 5.4),
        (38, 8.8),
        (6.3, 35),
        (6.6, 38.6),
        (38.4, 34.8),
        (38.4, 38.2),
        (41.2, 41),
    ):
        d.rectangle(((x - 0.75) * k, (y - 0.75) * k, (x + 0.75) * k, (y + 0.75) * k), fill=(222, 190, 104))
    return im


def lid():
    k = 9
    im, d = canvas(38, 38, k, COLOURS["lid"])
    t = Image.new("RGB", (38 * k, 38 * k), COLOURS["lid"])
    for y, s, mm in ((13.0, "SUN", 3.3), (16.4, "STP1012PGA", 2.3), (19.4, "MB86904", 2.3), (23.2, "JAPAN", 2.3)):
        put(t, 17 * k, y * k, s, mm * k, (196, 196, 194), P)
    q = ImageDraw.Draw(t)
    for i, w in enumerate((3.0, 1.8, 3.0)):  # Fujitsu's sign
        q.line(
            ((8 - w / 2) * k, (22 + i * 1.2) * k, (8 + w / 2) * k, (22 + i * 1.2) * k), fill=(196, 196, 194), width=3
        )
    q.rounded_rectangle((13.6 * k, 28.6 * k, 24.6 * k, 34 * k), 0.8 * k, fill=(232, 164, 40))
    put(t, 19.1 * k, 31.3 * k, "-70A", 3.6 * k, INK, PB)
    im.paste(t.rotate(90), (0, 0))
    d.ellipse((2, 2, im.width - 3, im.height - 3), outline=(58, 58, 64), width=5)
    return im


def memory(k=9):
    """Face of the 16 MB memory card."""
    im, d = canvas(85.6, 53.6, k, COLOURS["card"])
    d.rounded_rectangle((2 * k, 2 * k, 83.6 * k, 50 * k), 2 * k, outline=(176, 168, 150), width=4)
    d.rounded_rectangle((2.5 * k, 2.5 * k, 83.1 * k, 49.5 * k), 2 * k, outline=(222, 215, 200), width=3)
    t = mark(32 * k, VIOLET)
    stamp(im, t, 24.4 * k, 13.4 * k)
    put(im, 61.4 * k, 21.4 * k, "16", 14 * k, VIOLET, "Liberation Serif:bold:italic")
    put(im, 74.2 * k, 24.0 * k, "MB", 6.8 * k, VIOLET, "Liberation Serif:bold:italic")
    put(im, 65.6 * k, 31.2 * k, "Memory Card", 4.6 * k, VIOLET, "Liberation Serif:bold:italic")
    d.polygon([(46.6 * k, 39 * k), (51.4 * k, 39 * k), (49 * k, 43.6 * k)], fill=VIOLET)
    return im


def converter(k=8):
    """Solder side of the DC/DC converter, which looks to the rear and carries small parts."""
    im, d = canvas(90, 46.4, k, DCDC)
    rng = random.Random("jci")
    for _ in range(90):
        x, y = rng.uniform(10, 82), rng.uniform(3, 43)
        d.line((x * k, y * k, (x + rng.uniform(-9, 9)) * k, y * k), fill=(24, 124, 78), width=5)
    for i in range(22):  # soldered pins of the parts on the other side
        for x in (6.8, 13.4, 86.4):
            if rng.random() < 0.72:
                r, y = 0.85, 3.5 + i * 1.85
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(196, 200, 198))
    for x, y in ((17.6, 2.2), (87, 2.2), (17.6, 43), (87, 43)):
        d.ellipse(((x - 3) * k, (y - 3) * k, (x + 3) * k, (y + 3) * k), fill=(168, 176, 172))
    taken = [(18, 0, 84, 8), (30, 40, 76, 46)]
    for x, y, w, h, c in CONV:
        taken.append((x - w / 2 - 1, y - h / 2 - 1, x + w / 2 + 1, y + h / 2 + 1))
        d.rectangle(
            ((x - w / 2 - 0.7) * k, (y - h / 2 - 0.7) * k, (x + w / 2 + 0.7) * k, (y + h / 2 + 0.7) * k),
            outline=(232, 236, 230),
            width=2,
        )
        d.rectangle(
            ((x - w / 2 - 0.4) * k, (y - h / 2) * k, (x + w / 2 + 0.4) * k, (y + h / 2) * k), fill=(196, 198, 194)
        )
        d.rectangle(((x - w / 2 + 0.3) * k, (y - h / 2) * k, (x + w / 2 - 0.3) * k, (y + h / 2) * k), fill=COLOURS[c])
    for _ in range(420):
        x, y, up = rng.uniform(17, 83), rng.uniform(9, 39), rng.random() < 0.5
        w, h = (1.1, 2.3) if up else (2.3, 1.1)
        if any(a - w < x < c + w and b - h < y < e + h for a, b, c, e in taken):
            continue
        taken.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        d.rectangle(
            ((x - w / 2 - 0.4) * k, (y - h / 2 - 0.4) * k, (x + w / 2 + 0.4) * k, (y + h / 2 + 0.4) * k),
            outline=(220, 228, 220),
            width=1,
        )
        d.rectangle(((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k), fill=(198, 200, 196))
        m = 0.28
        d.rectangle(
            (
                (x - w / 2 + (0 if up else m * w)) * k,
                (y - h / 2 + (m * h if up else 0)) * k,
                (x + w / 2 - (0 if up else m * w)) * k,
                (y + h / 2 - (m * h if up else 0)) * k,
            ),
            fill=COLOURS[rng.choice(("tan", "chip", "chip", "tan"))],
        )
    put(im, 54 * k, 42.6 * k, "AT22828 Rev.02", 2.5 * k, (232, 236, 230), P, 180)
    put(im, 33 * k, 42.6 * k, "JCI-D1S", 1.8 * k, (232, 236, 230), P, 180)
    put(im, 13 * k, 3.2 * k, "02", 2.2 * k, (232, 236, 230), P, 180)
    return im


CONV = [
    (20, 22, 5.6, 7.6, "tan"),
    (72, 11.6, 10, 5.4, "chip"),
    (77.6, 19.6, 5, 6.6, "chip"),
    (82.4, 23, 3.4, 8, "tan"),
    (66.4, 36, 5.4, 5, "chip"),
    (54, 26, 3, 5, "chip"),
    (36.6, 28, 4, 5, "chip"),
    (37, 38, 3.6, 3.6, "chip"),
    (34, 18, 3.6, 4, "chip"),
    (41, 17.4, 2.4, 5, "tin"),
    (60, 21, 3, 6, "tan"),
    (76, 31, 4, 3.4, "chip"),
    (45, 12, 3.4, 6, "white"),
]


def supply_label(k=8):
    """Label on the underside of the power supply, without its bar codes and numbers of one unit."""
    im, d = canvas(74, 46, k, (222, 222, 220))
    stamp(im, mark(19 * k, INK), 13 * k, 8 * k)
    rows = (
        ("AC POWER SUPPLY", 3.2, 27, 6.4),
        ("Model Number: APS-52", 2.7, 27, 11.2),
        ("AC INPUT:", 2.5, 4, 20),
        ("100-240V", 2.5, 28, 20),
        ("50-60Hz, 1.0-0.4A", 2.5, 28, 24.4),
        ("DC OUTPUT:", 2.5, 4, 31),
        ("+16.8V", 2.5, 28, 31),
        ("3.5A", 2.5, 46, 31),
    )
    for t, mm, x, y in rows:
        put(im, x * k, y * k, t, mm * k, INK, PB if mm > 3 else P, 0, "lm")
    d.line((3 * k, 15.4 * k, 71 * k, 15.4 * k), fill=INK, width=3)
    return im


def supply_side(k=6):
    """Upper face of the supply: brushed sleeve with 19 x 13 round holes, four more columns of them in the plastic end."""
    im, d = canvas(240, 60, k, COLOURS["psu"])
    d.rectangle((42 * k, 0, 216 * k, 60 * k), fill=(176, 178, 180))
    rng = random.Random("brushed")
    for _ in range(2600):
        x, y, g = rng.uniform(42, 204), rng.uniform(0, 60), rng.randint(160, 196)
        d.line((x * k, y * k, (x + 12) * k, y * k), fill=(g, g + 1, g + 3), width=1)
    d.line((42 * k, 0, 42 * k, 60 * k), fill=(90, 90, 94), width=4)
    d.line((216 * k, 0, 216 * k, 60 * k), fill=(90, 90, 94), width=4)
    for i in range(23):
        for j in range(13):
            x, y, r = 101 + i * 5.0 + (3 if i > 18 else 0) + 6, 5.5 + j * 4.1, 1.25
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 26, 28))
    stamp(im, mark(11 * k, (92, 90, 98), 0, True), 13 * k, 14 * k)
    put(im, 22 * k, 46 * k, "AC POWER SUPPLY", 3.4 * k, (92, 90, 98), PB)
    return im


def tunnel_top(k=5):
    """Air slots in the top of the tunnel, seen from above; front at the lower edge."""
    im, d = canvas(238, 64, k, COLOURS["alu"])
    rng = random.Random("tunnel")
    for _ in range(900):
        x, y, g = rng.uniform(0, 238), rng.uniform(0, 64), rng.randint(176, 192)
        d.line((x * k, y * k, (x + 18) * k, y * k), fill=(g, g + 1, g + 1), width=1)
    for i in range(26):
        for j in range(4):
            x, y = 58 + i * 6.6, 13 + j * 9.4
            d.rounded_rectangle(((x - 1.1) * k, y * k, (x + 1.1) * k, (y + 7) * k), 0.8 * k, fill=(92, 94, 96))
    return im


def disk_label(k=8):
    im, d = canvas(50, 46, k, (232, 232, 230))
    d.rectangle((2 * k, 2 * k, 12 * k, 8 * k), fill=INK)
    d.line((3 * k, 7 * k, 11 * k, 3 * k), fill=(232, 232, 230), width=6)
    for t, x, y, mm, f in (
        ("DISK DRIVE", 15, 3.6, 2.6, P),
        ("MK2326FB", 32, 3.6, 2.6, PB),
        ("HDD2422", 15, 7.6, 2.6, P),
        ("DC+5V 0.7A", 15, 11.6, 2.2, P),
        ("TOSHIBA CORPORATION", 4, 27, 2.3, PB),
    ):
        put(im, x * k, y * k, t, mm * k, INK, f, 0, "lm")
    d.rectangle((2 * k, 39 * k, 48 * k, 44.6 * k), outline=(188, 60, 56), width=3)
    put(im, 25 * k, 41.8 * k, "CAUTION!", 2.8 * k, (188, 60, 56), P)
    return im


def unit_label(k=8):
    """Rating plate under the display's connector."""
    im, d = canvas(58, 20, k, (226, 226, 222))
    put(im, 8 * k, 5 * k, "Sun", 4 * k, INK, PB)
    for i, t in enumerate(
        (
            "ELEC RATINGS:  5V 0.45A   12V 0.3A   10.8-18V 1.5A",
            "See User's Manual for suitable equipment.",
            "Made in Japan",
        )
    ):
        put(im, 3 * k, (10.4 + 3.4 * i) * k, t, 1.9 * k, INK, P, 0, "lm")
    return im


def rows_of(n, ln, wide, body, pin, r=0.24, rows=2, k=6):
    """Mouth of a connector with `rows` rows of contacts."""
    im, d = canvas(ln, wide, k, body)
    d.rectangle((1.4 * k, wide * 0.24 * k, (ln - 1.4) * k, wide * 0.76 * k), fill=(12, 12, 13))
    for i in range(n):
        for j in range(rows):
            x, y = 2 + (i + 0.5) * (ln - 4) / n, wide * (0.5 + (j - (rows - 1) / 2) * 0.62 / rows)
            d.rectangle(((x - r) * k, (y - r * 1.6) * k, (x + r) * k, (y + r * 1.6) * k), fill=pin)
    return im


def plate_holes(ln, wide, body, k=7):
    """Head of the flex cable: four staggered rows of holes in a stiff plate."""
    im, d = canvas(ln, wide, k, body)
    n = int((ln - 12) / 2.5)
    for i in range(n):
        for j in range(4):
            x, y, r = 6 + i * 2.5 + (1.25 if j % 2 else 0), wide * (0.2 + 0.2 * j), 0.62
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=mix(body, (60, 70, 60), 0.6))
    for x in (2.6, ln - 2.6):
        d.ellipse(((x - 1) * k, (wide / 2 - 1) * k, (x + 1) * k, (wide / 2 + 1) * k), fill=(110, 80, 50))
    return im


def flex(k=6):
    """Orange-brown film with its dark conductors: along from the video board, then round the bend and down. 122 x 57 mm."""
    im, d = canvas(122, 57, k, COLOURS["flex"])
    n = 34
    for i in range(n):  # from the outer conductor inwards
        o = 3 + i * 1.1
        r = max(2.0, 24 - i * 0.7)
        x1 = 119 - o * 0.95
        pts = (
            [(18, o), (x1 - r, o)]
            + [(x1 - r + r * math.sin(q * math.pi / 16), o + r - r * math.cos(q * math.pi / 16)) for q in range(1, 9)]
            + [(x1, 57)]
        )
        d.line([(x * k, y * k) for x, y in pts], fill=COLOURS["flexd"], width=round(0.62 * k), joint="curve")
    return im


def pictures():
    c = COLOURS
    att = (0.56, 0.68, 0.8)
    pics = {
        "doright": top(26.5, 26.3, ((att[0], "DORIGHT", 2.4), (att[1], "1129M", 2.2)), 180, logo="att"), "pmc": top(27.8, 27.8, ((0.52, "PMC", 2.4), (0.62, "1028CP", 2.2)), logo="att"), "dbri": top(22.4, 22.4, ((0.6, "SMCC, DBRI'e'", 2.2), (0.76, "T 5900 FC2", 1.9)), logo="att"),
        "stp2001": top(26.5, 26.5, ((0.16, "STP2001QFP", 3.0, 0.5, PB), (0.27, "100-3024-05", 1.8), (0.36, "609-0391391", 1.8)), 90, logo="sun"), "stp2000": top(26.9, 25.6, ((0.14, "STP2000QFP", 3.0, 0.5, PB), (0.26, "100-3023-05", 1.8), (0.35, "609-0391342", 1.8)), 270, logo="sun"),
        "lsi": top(20.4, 13.0, ((0.56, "L1A7562PBFLA", 1.7), (0.74, "HONG KONG", 1.5)), 180, logo="lsi"), "adc": top(10.8, 10.2, ((0.4, "ADC0808FN", 1.4),), 90), "level": top(15.2, 15, ((0.28, "LEVEL ONE", 2.0, 0.5, PB), (0.6, "LXT901PC", 1.9)), 90), "crystal": top(16, 15.4, ((0.3, "CRYSTAL", 2.4, 0.5, PB), (0.52, "CS4215-KL", 2.0)), 90),
        "fct": top(7, 15.6, ((0.5, "74FCT 16244ATPV", 1.3),), 90), "osc": top(8, 12.6, ((0.36, "SG-615PT C", 1.7), (0.62, "30.0000M", 1.7)), 90, bg=(36, 36, 37)), "dram": top(7.2, 16.5, ((0.5, "", 1.2),), 90), "fct240": top(13, 7.6, ((0.5, "74FCT240AT", 1.5),)), "so8": top(5.4, 5, ()), "so14": top(8, 4.6, ()), "tiny": top(4.4, 7, ()), "reg": top(5.8, 4, ()), "vcr": top(4.4, 8.2, ()),
        "lm": top(7.2, 9.4, ((0.45, "LM317M", 1.4),), 90), "bel": top(10.9, 7, ((0.35, "HIPOTTED", 1.2), (0.65, "bel", 1.8, 0.5, PB)), 180), "tmr": top(22, 13.6, ((0.27, "PE-65498", 2.6, 0.5, PB), (0.62, "CHINA", 1.6), (0.82, "CR", 2.0)), bg=(33, 33, 36)), "relay": top(14.3, 7.2, ((0.4, "", 1.5),), bg=c["relay"]), "xfmr": top(14, 7.4, ((0.5, "X034-80", 2.0),), 180, bg=c["xfmr"]),
        "coil": top(12.6, 12.2, ((0.42, "COILTRONICS", 1.2), (0.6, "CTX 20-4", 1.5)), 180, bg=c["coil"]), "rnet": top(10, 5.6, (), bg=c["tant"]), "r68": top(6.2, 3.2, ((0.5, "R68M", 1.6),)), "vram": top(26, 9.6, ((0.34, "M5M482128AJ", 2.0), (0.68, "-8", 1.8)), 180), "colorbuf": top(15.8, 15.8, ((0.6, "COLORBUF", 1.6), (0.72, "1055AE", 1.5)), 180, logo="att"),
        "bt445": top(26.1, 24.6, ((0.3, "Bt445", 7.0, 0.42, "Liberation Serif"), (0.58, "Bt445KHF", 2.6, 0.36, "Liberation Serif"), (0.72, "RAMDAC", 2.4, 0.33, "Liberation Serif")), 90), "ls244": top(14, 7.2, ((0.34, "74FCT", 1.5), (0.62, "244TSO", 1.5))), "mot": top(8.3, 7.5, ((0.55, "10H350", 1.4),)),
        "pga": pga(), "lid": lid(), "vpga": top(45.5, 44, ((0.4, "L1A7625  FS DBA", 2.6),), 270, bg=c["ceramic"], logo="lsi"), "boot": top(8, 9, ((0.24, "525-", 2.1), (0.5, "1372", 2.1), (0.76, "-04", 2.1)), 90, bg=(232, 232, 228)), "vboot": top(7.2, 7, ((0.22, "525-", 2.2), (0.5, "1329", 2.2), (0.78, "-04", 2.2)), 0, bg=(228, 222, 184)),
        "clock": top(13.4, 35, (), bg=(28, 28, 31)), "clocktag": top(5.4, 24, (), bg=(226, 170, 44)), "memory": memory(), "converter": converter(), "supply": supply_side(), "supplylabel": supply_label(), "tunnel": tunnel_top(), "disklabel": disk_label(), "unitlabel": unit_label(), "flex": flex(),
        "contacts": rows_of(80, 102, 6.2, c["brown"], (206, 172, 92), 0.3), "conn68": rows_of(34, 52, 6, (28, 28, 30), (206, 208, 206), 0.3), "flexsock": rows_of(26, 52, 6.6, c["brown"], (190, 180, 150), 0.4), "head": plate_holes(47, 7.2, c["mint"]), "headm": plate_holes(91, 9.4, (178, 180, 168)),
        "ribbon": wires(), "legs": comb(GREEN), "legsv": comb(OLIVE), "drivetag": top(66, 25, (), bg=(230, 230, 230)), "pins68": rows_of(68, 78, 5, (26, 26, 28), (190, 176, 130), 0.24),
    }  # fmt: skip
    return pics


def comb(bg, n=52):
    """Fifty-two legs side by side over the board's own colour."""
    im, d = canvas(n, 3, 8, mix(bg, (0, 0, 0), 0.35))
    for i in range(n):
        d.rectangle((i * 8 + 2, 0, i * 8 + 5, 24), fill=(186, 188, 186))
    return im


def wires(n=26, k=5):
    """Flat cable: grey conductors side by side."""
    im, d = canvas(6, n * 1.0, k, COLOURS["ribbon"])
    for i in range(n):
        d.line((0, (i + 0.95) * k, 6 * k, (i + 0.95) * k), fill=(132, 132, 134), width=2)
        d.line((0, (i + 0.4) * k, 6 * k, (i + 0.4) * k), fill=(204, 204, 204), width=2)
    return im


IR_SMALL = (
    [(98 + 9 * i, -50, 3.4, 1.7, "tan") for i in range(5)]
    + [(96 + 5 * i, -44, 1.4, 2.4, "chip" if i % 2 else "tan") for i in range(9)]
    + [(100 + 6 * i, -38, 2.4, 1.4, "tan") for i in range(8)]
    + [(78 + 5 * (i % 3), -22 + 5 * (i // 3), 1.4, 2.4, "tan") for i in range(6)]
)


def io_small():
    rng = random.Random("io small")
    out = []
    for x0, x1, y0, y1 in (
        (-104, -14, 30, 42),
        (-160, -118, 12, 40),
        (12, 56, 10, 20),
        (-100, -20, 9, 18),
        (12, 50, 28, 34),
    ):
        x = x0
        while x < x1:
            for y in (y0 + 1, (y0 + y1) / 2, y1 - 1):
                if rng.random() < 0.55:
                    out.append((x, y, 1.4, 2.6, rng.choice(("tan", "chip", "tin"))))
            x += 4.2
    return out


__all__ = ["SILK", "pictures"]
