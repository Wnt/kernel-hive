"""Colours, labels and small prints for the inside of the DL380 Gen9, all drawn. Wording as far as it can be read in the photos; serial
numbers, bar codes with content and dates are left out. The boards are in dl380g9_inart.py."""

import math
import random

from machines import dl380g9_layout as lay
from machines.dc5800_labels import COLOURS as COMMON
from machines.dc5800_labels import Image, ImageDraw, bars, hplogo, put
from machines.ibm5160_open_art import mix

GREEN, DEEP, SILK = (12, 84, 60), (12, 66, 48), (204, 214, 206)
COLOURS = COMMON | {
    "chip": (42, 43, 46), "tan": (156, 128, 96), "white": (228, 226, 214), "sblack": (30, 30, 32), "sblue": (38, 76, 168), "hpblue": (52, 88, 172), "maroon": (112, 24, 40), "maroond": (78, 17, 28), "fan": (30, 31, 33),
    "blade": (40, 41, 44), "steel": (150, 153, 156), "steeld": (100, 103, 106), "sheet": (166, 169, 169), "edge": (96, 122, 70), "edgeo": (176, 122, 62), "gilt": (212, 174, 84), "teal": (44, 122, 138), "sleeve": (24, 24, 26), "fin": (168, 171, 173),
    "find": (108, 111, 114), "grey": (112, 118, 124), "tag": (232, 232, 228), "capgreen": (24, 104, 86), "coil": (92, 96, 100), "gold": (206, 170, 96), "pushb": (24, 24, 26), "psu": (176, 179, 179), "wred": (188, 36, 34), "wblack": (26, 26, 28),
    "wyellow": (226, 190, 40), "wwhite": (222, 222, 216), "cream": (214, 206, 180), "ilm": (156, 158, 161), "ilmd": (118, 120, 123), "pcbg": (28, 100, 70), "wood": (174, 104, 48), "amber": (196, 172, 70), "tin": (152, 155, 158), "alu": (166, 169, 172), "dark": (16, 16, 17), "foam": (44, 45, 48), "black": (24, 25, 27),
}  # fmt: skip
P, PB = "Nimbus Sans", "Nimbus Sans:bold"
INK = (44, 46, 50)


def canvas(w, h, k, bg):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def chip(w, h, rows, k=9, bg=None):
    im, d = canvas(w, h, k, bg or COLOURS["chip"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(30, 31, 33), width=2)
    d.ellipse((0.8 * k, (h - 2) * k, 1.8 * k, (h - 1) * k), fill=(28, 29, 31))
    for x, y, t, mm, spec in rows:
        put(im, x * w * k, y * h * k, t, mm * k, (178, 180, 182), spec)
    return im


def tag(w, h, rows, k=8, bg=(236, 237, 233), ink=INK, bar=None):
    im, d = canvas(w, h, k, bg)
    for x, y, t, mm, *o in rows:
        put(im, x * k, y * k, t, mm * k, ink, o[0] if o else P, 0, o[1] if len(o) > 1 else "mm")
    if bar:
        bars(d, *(q * k for q in bar), "dl380")
    return im


def slot(ln, wide, body, pitch, gap, k=5):
    """Mouth of a slot with its contacts."""
    im, d = canvas(ln, wide, k, body)
    d.rectangle((3 * k, (wide / 2 - 0.9) * k, (ln - 3) * k, (wide / 2 + 0.9) * k), fill=(12, 12, 13))
    dark = mix(body, (0, 0, 0), 0.45)
    for i in range(int((ln - 8) / pitch)):
        x = 4 + i * pitch
        for s in (-1, 1):
            y = wide / 2 + s * 1.9
            d.rectangle((x * k, (y - 0.7) * k, (x + pitch * 0.5) * k, (y + 0.7) * k), fill=dark)
            y = wide / 2 + s * 0.8
            d.rectangle((x * k, (y - 0.2) * k, (x + pitch * 0.5) * k, (y + 0.2) * k), fill=(118, 100, 60))
    d.rectangle(((gap - 1.2) * k, (wide / 2 - 1.2) * k, (gap + 1.2) * k, (wide / 2 + 1.2) * k), fill=body)
    return im


def cells(n, m, pitch, body, hole=0.6, k=7):
    """Mouth of a plug or header with n x m contacts."""
    im, d = canvas(n * pitch + 1.6, m * pitch + 1.6, k, body)
    for i in range(n):
        for j in range(m):
            x, y, r = 0.8 + (i + 0.5) * pitch, 0.8 + (j + 0.5) * pitch, pitch * hole / 2
            d.rectangle(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(12, 12, 14))
            d.rectangle(((x - 0.3) * k, (y - 0.3) * k, (x + 0.3) * k, (y + 0.3) * k), fill=(196, 166, 92))
    return im


def ribbon(k=6):
    """Teal SAS cable: round conductors side by side."""
    im, d = canvas(6, 12, k, COLOURS["teal"])
    for i in range(8):
        y = (0.75 + 1.5 * i) * k
        d.line((0, y - 2, 6 * k, y - 2), fill=(92, 172, 184), width=3)
        d.line((0, y + 4, 6 * k, y + 4), fill=(18, 74, 88), width=2)
    return im


def fan_label(k=9):
    im, d = canvas(34, 34, k, COLOURS["blade"])
    d.ellipse((0.3 * k, 0.3 * k, 33.7 * k, 33.7 * k), fill=(228, 230, 228))
    d.polygon([(17 * k, 2.4 * k), (12.8 * k, 9 * k), (21.2 * k, 9 * k)], fill=INK)
    d.ellipse((15.4 * k, 5 * k, 18.6 * k, 8.2 * k), outline=(228, 230, 228), width=4)
    for y, t, mm, spec in ((11.4, "DC BRUSHLESS", 2.4, P), (14.6, "MODEL PFR0612XHE", 2.7, PB), (17.6, "DC12V   3.30A", 2.0, P), (21.6, "CE   UL   TUV", 3.0, PB), (26, "DELTA ELECTRONICS, INC.", 1.7, P), (28.4, "MADE IN CHINA", 1.7, P)):  # fmt: skip
        put(im, 17 * k, y * k, t, mm * k, INK, spec)
    return im


def fan_top(k=8):
    """Black top of a fan with the three pressed waves."""
    im, d = canvas(64, 54, k, COLOURS["fan"])
    for i in range(3):
        pts = [((26 + i * 5 + 1.6 * math.sin(t / 6 * math.pi) + t * 0.25) * k, (20 + t * 1.2) * k) for t in range(12)]
        d.line([(x + 3, y + 3) for x, y in pts], fill=(66, 68, 71), width=4)
        d.line(pts, fill=(12, 12, 13), width=6)
    return im


def cage_strip(k=5):
    """Strip along the rear edge of the fan cage: fan numbers and warning signs."""
    im, d = canvas(400, 7.6, k, COLOURS["black"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(176, 179, 180), width=5)
    for i, x in enumerate(lay.FANS):
        u, v = (200 + x) * k, 3.8 * k
        for q in range(4):
            a = math.tau * q / 4
            p = (u - 2.2 * k + 1.1 * k * math.cos(a), v + 1.1 * k * math.sin(a))
            d.ellipse((p[0] - 0.7 * k, p[1] - 0.7 * k, p[0] + 0.7 * k, p[1] + 0.7 * k), fill=(232, 232, 228))
        put(im, u + 1.8 * k, v, str(i + 1), 4.2 * k, (232, 232, 228), PB)
    for q in (196, 204):
        d.polygon([(q * k, 1.6 * k), ((q - 3) * k, 6.2 * k), ((q + 3) * k, 6.2 * k)], fill=(232, 196, 40))
        d.line((q * k, 3.4 * k, q * k, 5.4 * k), fill=(30, 30, 30), width=3)
    return im


def baffle_letters(first, k=5):
    """Slot numbers, letters and channels printed on the baffle: twelve or six slots in a row."""
    n = 6
    im, d = canvas(60, 20, k, COLOURS["black"])
    names = ("1C", "2G", "3K", "4D", "5H", "6L") if first else ("7J", "8F", "9B", "10I", "11E", "12A")
    for i in range(n):
        x = (5 + i * 10) * k
        put(im, x, 4.6 * k, names[i], 4.0 * k, (236, 236, 232), PB)
        d.polygon([(x - 0.9 * k, 7.6 * k), (x + 0.9 * k, 7.6 * k), (x, 9.4 * k)], fill=(236, 236, 232))
    for i, t in enumerate(("Ch 3", "Ch 4") if first else ("Ch 2", "Ch 1")):
        x0, x1 = (5 + i * 30) * k, (25 + i * 30) * k
        d.line((x0, 10.6 * k, x0, 12.4 * k, x1, 12.4 * k, x1, 10.6 * k), fill=(236, 236, 232), width=3)
        put(im, (x0 + x1) / 2, 15.8 * k, t, 4.0 * k, (236, 236, 232), PB)
    return im


def riser_strip(k=7):
    """Label on the riser's rail: five pictures of a hand turning the module out and in."""
    im, d = canvas(176, 24, k, COLOURS["black"])
    d.polygon([(0, 0), (16 * k, 0), (11 * k, 24 * k), (0, 24 * k)], fill=COLOURS["hpblue"])
    hand(d, 9 * k, 12 * k, k)
    put(im, 62 * k, 4.4 * k, "PCI Module Removal", 3.6 * k, (232, 232, 228), PB)
    put(im, 106 * k, 4.4 * k, "PCI Module Replacement", 3.6 * k, (232, 232, 228), PB)
    for i in range(5):
        x = 47 + i * 18.6
        d.rectangle((x * k, 7.4 * k, (x + 18) * k, 19 * k), fill=(236, 237, 234))
        put(im, (x + 1.8) * k, 9.8 * k, str((1, 2, 1, 2, 3)[i]), 3 * k, INK, PB)
        for q in (-1, 1):
            c = x + 9 + q * 3
            d.polygon(
                [
                    ((c - 2) * k, 17 * k),
                    ((c + 2) * k, 17 * k),
                    ((c + 2 + q * (i % 2)) * k, 11 * k),
                    ((c - 1 + q * (i % 2)) * k, 10 * k),
                ],
                fill=COLOURS["hpblue"],
            )
    return im


def hand(d, x, y, k, ink=(236, 237, 234)):
    """Pointing hand as printed on the riser's corners."""
    pts = [(-4, -3), (-1.6, -4), (4.4, 1.6), (3.4, 3), (0.6, 1.4), (2, 4.2), (-1, 4.6), (-3.6, 1.6)]
    d.polygon([(x + a * k * 0.9, y + b * k * 0.9) for a, b in pts], fill=ink)


def riser_warning(k=7):
    im, d = canvas(48, 8, k, (232, 200, 36))
    for i in range(5):
        d.line((13 * k, (1.5 + i * 1.25) * k, (44 - (i % 2) * 6) * k, (1.5 + i * 1.25) * k), fill=(70, 62, 20), width=2)
    d.ellipse((3 * k, 1.4 * k, 8.2 * k, 6.6 * k), fill=COLOURS["hpblue"])
    return im


def supply_label(k=7):
    """Label of the 500 W Flex Slot supply, wording from the spare part's photos."""
    im, d = canvas(118, 52, k, (108, 190, 222))
    ink = (30, 44, 66)
    put(im, 14 * k, 8 * k, "500W", 8 * k, ink, PB)
    hplogo(im, 110 * k, 8 * k, 9 * k, ink, (108, 190, 222))
    d.rounded_rectangle((4 * k, 15 * k, 26 * k, 25 * k), k, fill=(232, 236, 236), outline=ink, width=3)
    put(im, 10.4 * k, 20 * k, "80", 8 * k, ink, PB)
    put(im, 19.6 * k, 18.4 * k, "PLUS", 3.4 * k, ink, PB)
    put(im, 19.6 * k, 22.4 * k, "PLATINUM", 1.9 * k, ink, PB)
    rows = (
        "MODEL: HSTNS-PL40",
        "SPARE: 754377-001",
        "P/N: 723594-001",
        "OPTION: 720478-B21",
        "INPUT: 100-240V~  50/60Hz",
        "OUTPUT: 12V DC  500W MAX",
    )
    for i, t in enumerate(rows):
        put(im, 34 * k, (8 + i * 5.2) * k, t, 3.0 * k, ink, P, 0, "lm")
    for i, t in enumerate(("CE", "UL", "TUV", "FC", "VI")):
        put(im, (36 + i * 11) * k, 43 * k, t, 6 * k, ink, PB)
    return im


def grille(k=9):
    """Inner end of the supply: four by four openings, green capacitors, a coil and brown foil capacitors behind."""
    im, d = canvas(64, 36, k, (178, 181, 182))
    back, b = canvas(64, 36, k, (14, 14, 15))
    for x, y, a, h, c in ((8, 4, 10, 10, "wood"), (22.5, 5, 9, 31, "capgreen"), (33, 5, 9.4, 31, "capgreen"), (43, 2, 9, 34, "amber"), (52, 2, 7, 6, "steeld")):  # fmt: skip
        b.rectangle((x * k, y * k, (x + a) * k, (y + h) * k), fill=COLOURS[c])
        b.rectangle(
            ((x + a * 0.25) * k, y * k, (x + a * 0.45) * k, (y + h) * k), fill=mix(COLOURS[c], (255, 255, 255), 0.18)
        )
    b.ellipse((40 * k, 10 * k, 54 * k, 32 * k), outline=(146, 150, 84), width=round(3.4 * k))
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    for i in range(4):
        for j in range(4):
            x, y = 4.2 + i * 14.3, 3.2 + j * 7.7
            md.rounded_rectangle((x * k, y * k, (x + 12.9) * k, (y + 6.5) * k), 0.5 * k, fill=255)
    im.paste(back, (0, 0), mask)
    return im


def sas_disk(k=7):
    """Label side of a 2.5 inch SAS disk, 146 GB, 15,000 turns a minute; maker, serial numbers and dates left out."""
    im, d = canvas(100, 70, k, (184, 187, 188))
    d.rounded_rectangle((8 * k, 3 * k, 96 * k, 67 * k), 3 * k, fill=(234, 236, 234))
    hplogo(im, 18 * k, 12 * k, 11 * k, INK, (234, 236, 234))
    rows = (
        (30, 9, "146 GB  15K SAS", 5.4, PB),
        (30, 16, "2.5-INCH  SFF  6G DP", 3.4, P),
        (30, 21, "+12V  +5V", 3.0, P),
        (12, 62, "WARRANTY VOID IF ANY LABEL IS REMOVED", 2.2, P),
    )
    for x, y, t, mm, spec in rows:
        put(im, x * k, y * k, t, mm * k, INK, spec, 0, "lm")
    d.rectangle((12 * k, 30 * k, 92 * k, 35 * k), fill=INK)
    put(im, 52 * k, 32.5 * k, "DO NOT COVER THIS HOLE", 3.2 * k, (234, 236, 234), PB)
    d.ellipse((80 * k, 9 * k, 88 * k, 17 * k), outline=(150, 152, 152), width=6)
    for i, t in enumerate(("CE", "UL", "FC", "TUV")):
        put(im, (18 + i * 14) * k, 45 * k, t, 6 * k, INK, PB)
    return im


def sas_board(k=5):
    """Circuit board on the disk's other side: no photo, so it is plain."""
    im, d = canvas(100, 70, k, (150, 153, 155))
    d.rectangle((4 * k, 6 * k, 60 * k, 64 * k), fill=(24, 78, 58))
    rng = random.Random("sas")
    for _ in range(170):
        x, y = rng.uniform(6, 56), rng.uniform(8, 61)
        d.line((x * k, y * k, min(59, x + rng.uniform(1, 9)) * k, y * k), fill=(40, 106, 80), width=1)
        d.rectangle(
            (x * k, y * k, (x + 1.4) * k, (y + 0.8) * k),
            fill=rng.choice(((190, 190, 184), (40, 40, 42), (150, 122, 92))),
        )
    for x, y, a in ((18, 20, 12), (36, 38, 10), (16, 46, 9)):
        d.rectangle((x * k, y * k, (x + a) * k, (y + a) * k), fill=(38, 39, 42))
    d.ellipse((66 * k, 21 * k, 94 * k, 49 * k), fill=(166, 169, 171), outline=(120, 123, 125), width=3)
    return im


def storage_battery(k=7):
    im, d = canvas(128, 22, k, COLOURS["black"])
    ink = (206, 208, 206)
    d.line((106 * k, 5 * k, 118 * k, 17 * k), fill=ink, width=4)
    d.line((118 * k, 5 * k, 106 * k, 17 * k), fill=ink, width=4)
    d.rectangle((108.6 * k, 7 * k, 115.4 * k, 15 * k), outline=ink, width=4)
    put(im, 95 * k, 11 * k, "CE", 8 * k, ink, PB)
    put(im, 50 * k, 7 * k, "HP Smart Storage Battery", 5 * k, ink, PB)
    put(im, 50 * k, 14.4 * k, "Li-ion   96 W", 4 * k, ink)
    return im


def head(im, d, k, x0, y0, x1, t, bg=(24, 24, 26), h=6.4):
    d.rectangle((x0 * k, y0 * k, x1 * k, (y0 + h) * k), fill=bg)
    put(im, (x0 + x1) / 2 * k, (y0 + h / 2) * k, t, 4.4 * k, (240, 241, 238), PB)


def service(k=4.4):
    """Label inside the cover. Titles, order and drawings follow the photo; the small text is set only where it can be read."""
    w, h = 392, 176
    im, d = canvas(w, h, k, (150, 153, 154))
    paper, line = (240, 241, 238), (70, 72, 76)

    def panel(x0, y0, x1, y1):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=paper, outline=(24, 24, 26), width=3)

    def lines(x, y, rows, mm=2.5, step=3.3, spec=P):
        for i, t in enumerate(rows):
            put(im, x * k, (y + i * step) * k, t, mm * k, INK, spec, 0, "lm")

    put(im, 4 * k, 4.4 * k, "HP ProLiant DL380 Gen9 Server", 5 * k, (250, 250, 248), "Nimbus Sans:bold", 0, "lm")
    panel(2, 8, 196, 126)
    head(im, d, k, 78, 8, 196, "System board components")
    names = ("FlexibleLOM connector", "Primary PCI riser connector", "Optional front VGA/USB", "x4 SATA port 1", "x4 SATA port 2", "Backplane presence detect", "Optical/SATA port 5", "SATA port 4", "Front power/USB connector", "Drive backplane power",
             "HP Smart Storage Battery", "Optional discovery services", "Micro SD card slot", "Dual internal USB", "Smart Array/HBA connector", "Secondary PCI riser", "System battery", "TPM connector", "Optional serial port")  # fmt: skip
    for i, t in enumerate(names):
        x, y = (5, 12 + i * 3.4) if i < 10 else (41, 12 + (i - 10) * 3.4)
        d.ellipse(((x - 1.4) * k, (y - 1.4) * k, (x + 1.4) * k, (y + 1.4) * k), fill=(24, 24, 26))
        put(im, x * k, y * k, str(i + 1), 2.0 * k, paper, PB)
        put(im, (x + 2.4) * k, y * k, t, 2.2 * k, INK, P, 0, "lm")
    head(im, d, k, 5, 49, 74, "System maintenance switch", h=5)
    for i in range(6):
        d.rectangle((5 * k, (54 + i * 4) * k, 74 * k, (58 + i * 4) * k), outline=line, width=1)
        put(im, 9 * k, (56 + i * 4) * k, ("1", "2", "5", "6", "7", "3,4,8")[i], 2.2 * k, INK)
        put(im, 15 * k, (56 + i * 4) * k, ("iLO security", "System configuration", "Password", "Clear CMOS and NVRAM", "Legacy / UEFI boot", "Reserved")[i], 2.2 * k, INK, P, 0, "lm")  # fmt: skip
    head(im, d, k, 5, 80, 74, "DIMM configuration", (20, 112, 58), 5)
    lines(7, 88, ("Install DIMMs only if the corresponding", "processor is installed.", "White: populate first (A, B, C, D)", "Black: populate second (E, F, G, H)", "Blue: populate last (I, J, K, L)", "Balance the DIMMs across the channels",
                  "and the processors."))  # fmt: skip
    # drawing of the board, from the same list of places as the board itself
    u, bx, by = 0.222, 141, 72

    def at(x, y):
        return ((bx + x * u) * k, (by - (y - 85) * u) * k)

    def box(x, y, a, b, fill=None):
        d.rectangle((*at(x - a / 2, y + b / 2), *at(x + a / 2, y - b / 2)), fill=fill, outline=line, width=1)

    d.polygon([at(*q) for q in lay.OUTLINE], outline=line, width=3)
    for x, c in lay.DIMMS:
        box(x, -32, 6.6, 138, {"w": paper, "k": (30, 30, 32), "b": (44, 66, 140)}[c])
    for i, (x, y) in enumerate(lay.CPUS):
        box(x, y, 60, 60)
        put(im, *at(x, y), f"P{i + 1}", 6 * k, INK, PB)
    for x, y, a, b, *_ in (*lay.CHIPS[:4], *lay.HEADERS, lay.SINK):
        box(x, y, a, b)
    for x, y0, y1 in ((-60, 75, 294), (95.5, 135, 285)):
        box(x, (y0 + y1) / 2, 7, y1 - y0)
    box(-147, 112, 126, 52)
    for x in lay.FAN_PLUGS:
        box(x, -146, 5, 14)
    d.ellipse((*at(-42, 207), *at(-22, 187)), outline=line, width=2)
    # below: order of memory and fans
    panel(74, 128, 128, 154)
    head(im, d, k, 74, 128, 128, "DIMM population order", (20, 112, 58), 5)
    for i in range(12):
        c = (paper, (24, 24, 26), (44, 66, 140))[i // 4]
        d.rectangle(((80 + i * 3.8) * k, 137 * k, (83.8 + i * 3.8) * k, 141 * k), fill=c, outline=line, width=1)
        put(im, (81.9 + i * 3.8) * k, 139 * k, "ABCDEFGHIJKL"[i], 2.8 * k, INK if i < 4 else paper, PB)
    for i in range(3):
        d.rectangle((80 * k, (143 + i * 3) * k, (95.2 + 15.2 * i) * k, (145.4 + i * 3) * k), fill=(paper, (24, 24, 26), (44, 66, 140))[i], outline=line)  # fmt: skip
    panel(131, 128, 196, 154)
    head(im, d, k, 131, 128, 196, "Fan locations", h=5)
    for i in range(6):
        d.rectangle(
            ((134 + i * 8.6) * k, 136 * k, (141.4 + i * 8.6) * k, 141 * k), fill=(196, 198, 198), outline=line, width=1
        )
        put(im, (137.7 + i * 8.6) * k, 138.5 * k, str(i + 1), 3.8 * k, INK, PB)
    lines(134, 144.6, ("Single processor: only fans 3, 4, 5, 6", "Dual processors: all fans installed"))
    # right half
    panel(200, 8, 390, 154)
    head(im, d, k, 200, 8, 390, "Front and rear components and LEDs")
    for j, (y, n) in enumerate(((18, 3), (36, 4))):
        d.rectangle((206 * k, y * k, 306 * k, (y + 13) * k), outline=line, width=3)
        for i in range(n):
            q = 100 / n
            d.rectangle(((208 + i * q) * k, (y + 2) * k, (204 + (i + 1) * q) * k, (y + 11) * k), outline=line, width=2)
            for t in range(8 if j == 0 else 3):
                if j or i == 2:
                    a = (208 + i * q + 3.4 * t, y + 2, 208 + i * q + 3.4 * t, y + 11) if j == 0 else (208 + i * q, y + 2 + 3 * t, 204 + (i + 1) * q, y + 2 + 3 * t)  # fmt: skip
                    d.line([v * k for v in a], fill=line, width=1)
        put(im, 206 * k, (y + 15.4) * k, ("SFF model", "LFF model")[j], 2.6 * k, INK, PB, 0, "lm")
    d.rectangle((206 * k, 54 * k, 306 * k, 68 * k), outline=line, width=3)
    for x0, y0, a, b in ((208, 55, 26, 8), (240, 55, 28, 8), (274, 60, 14, 7), (290, 60, 14, 7), (214, 64, 50, 3)):
        d.rectangle((x0 * k, y0 * k, (x0 + a) * k, (y0 + b) * k), outline=line, width=2)
    put(im, 206 * k, 70.6 * k, "Rear view", 2.6 * k, INK, PB, 0, "lm")
    lines(314, 18, ("Bay 1 optional HDD or optical/video/USB", "Bay 2 optional HDD", "Bay 3: fixed, 8 SFF HDD", "Power On/Standby button", "Health LED", "NIC status LED", "UID button/LED", "Serial label pull tab", "Front USB 3.0 connector",
                    "PCIe slots 1-3", "PCIe slots 4-6", "Optional serial port", "Power supply 1 (PS1)", "Power supply 2 (PS2)", "Video connector", "1Gb RJ45 ports 1-4", "iLO connector", "USB 3.0 ports (2)"))  # fmt: skip
    head(im, d, k, 203, 76, 304, "Drive LEDs", h=5)
    lines(206, 85, ("Solid blue: identified by a host application", "Rotating green: drive activity", "Solid green: member of a logical drive", "Flashing green: rebuilding or migrating", "Solid amber: the drive has failed", "Solid white: do not remove the drive"))  # fmt: skip
    head(im, d, k, 312, 80, 388, "Front panel LEDs", h=5)
    lines(315, 89, ("Solid green: system on", "Flashing green: performing power on", "Solid amber: system in standby", "Flashing amber: system degraded", "Flashing red: system critical"))  # fmt: skip
    head(im, d, k, 203, 110, 330, "PCIe slot descriptions", h=5)
    for i, row in enumerate((("", "Primary riser (standard)", "Primary (optional)", "Secondary (optional)"), ("FL/FH", "PCIe3 x16 (8,4,2,1)", "", "PCIe3 x16 (16,8,4,2,1)"), ("HL/FH", "PCIe3 x16 (8,4,2,1)", "PCIe3 x16 (16,8,4,2,1)", "PCIe3 x16 (16,8,4,2,1)"), ("HL/FH", "PCIe3 x8 (8,4,2,1)", "PCIe3 x8 (8,4,2,1)", "PCIe3 x8 (8,4,2,1)"))):  # fmt: skip
        d.line((203 * k, (119.6 + i * 5) * k, 330 * k, (119.6 + i * 5) * k), fill=line, width=1)
        for q, t in zip((205, 217, 255, 293), row, strict=True):
            if t:
                put(im, q * k, (117.4 + i * 5) * k, t, 2.5 * k, INK, P if i else PB, 0, "lm")
    lines(206, 140, ("FL/FH = full length, full height     HL/FH = half length, full height", "The server ships with one PCIe riser cage installed in the primary riser connector."))  # fmt: skip
    d.rounded_rectangle((338 * k, 112 * k, 386 * k, 124 * k), k, outline=line, width=3)
    d.ellipse((364 * k, 114 * k, 372 * k, 122 * k), outline=line, width=3)
    for x0, t, rows in ((2, "Shock hazard", ("To reduce the risk of electric shock, disconnect power from the server by", "disconnecting all power cords before reaching the SD card slot or the USB socket.")),
                        (200, "Overheat caution", ("Do not operate the server for long periods with the access panel open or", "removed. All fans must be installed in a dual processor configuration."))):  # fmt: skip
        panel(x0, 158, x0 + 150, 174)
        d.rectangle((x0 * k, 158 * k, (x0 + 16) * k, 174 * k), fill=(236, 196, 30))
        d.polygon(
            [((x0 + 8) * k, 161 * k), ((x0 + 3) * k, 170 * k), ((x0 + 13) * k, 170 * k)], outline=(24, 24, 26), width=4
        )
        put(im, (x0 + 18) * k, 161.6 * k, t, 4 * k, INK, PB, 0, "lm")
        lines(x0 + 18, 166.4, rows, 2.7, 3.6)
    return im


def pictures():
    C = COLOURS
    return {
        "ilo": chip(25, 25, [(0.3, 0.3, "hp", 4, PB), (0.62, 0.3, "iLO", 5, PB)], 9), "fpga": chip(23, 23, [(0.4, 0.3, "ALTERA", 3.4, PB), (0.42, 0.52, "Cyclone IV", 2.6, P)], 9, (56, 58, 62)),
        "nic": chip(17, 17, [(0.5, 0.42, "BROADCOM", 2.2, PB)], 9), "mag": chip(28, 15, [(0.55, 0.4, "GS5014R", 3.4, PB)], 7), "mem": chip(14, 9, [], 8), "blankchip": chip(8, 8, [], 8),
        "s:b": slot(128, 5.6, C["sblue"], 0.85, 74), "s:k": slot(128, 5.6, C["sblack"], 0.85, 74), "s:w": slot(128, 5.6, C["cream"], 0.85, 74),
        "s:riser1": slot(150, 7.6, C["sblack"], 1.0, 50), "s:riser2": slot(219, 7.6, C["sblack"], 1.0, 90), "s:x16": slot(91, 7.6, C["sblack"], 1.0, 14.5), "s:x8": slot(58, 7.6, C["sblack"], 1.0, 14.5),
        "h2": cells(3, 10, 2.0, C["sblack"]), "fanplug": cells(1, 6, 2.0, C["sblack"]), "p10": cells(5, 2, 4.0, C["grey"]), "p6w": cells(3, 2, 3.4, C["white"]), "psusock": cells(20, 2, 2.6, C["sblack"], 0.7, 4), "sasport": cells(6, 1, 2.0, (40, 90, 70)),
        "mezz": slot(57, 5, C["cream"], 1.0, 28), "ribbon": ribbon(), "fanlabel": fan_label(), "fantop": fan_top(), "cagestrip": cage_strip(), "let0": baffle_letters(True), "let1": baffle_letters(False), "cpu1": tag(6, 6, [(3, 3, "1", 6, PB)], 9, (96, 100, 102), (240, 240, 238)), "cpu2": tag(6, 6, [(3, 3, "2", 6, PB)], 9, (96, 100, 102), (240, 240, 238)),
        "riserstrip": riser_strip(), "riserwarn": riser_warning(), "psulabel": supply_label(), "grille": grille(), "sasdisk": sas_disk(), "sasboard": sas_board(), "sbatt": storage_battery(), "service": service(),
        "coin": tag(20, 20, [(10, 5, "+", 6), (10, 10.6, "CR2032", 3), (10, 14.8, "3V", 2.6)], 8, (196, 198, 198)), "sinklabel": tag(62, 24, [(31, 5, "SPS# 777290-001", 4), (31, 19, "REPLACE WITH HP SPARE", 3)], 7),
        "port1": tag(17, 6, [(8.5, 3, "PORT 1", 3.6, PB)], 8, C["black"], (232, 232, 228)), "port2": tag(17, 6, [(8.5, 3, "PORT 2", 3.6, PB)], 8, C["black"], (232, 232, 228)),
        "ilmt": tag(56, 14, [(28, 7, "Close   lever   1st", 5)], 6, C["ilm"], (70, 72, 74)), "ilmb": tag(56, 14, [(28, 7, "Open   lever   1st", 5)], 6, C["ilm"], (70, 72, 74)).rotate(180),
        "dvd": tag(110, 100, [(55, 16, "DVD-ROM DRIVE", 7, PB), (55, 28, "DC 5V", 4), (55, 44, "CLASS 1 LASER PRODUCT", 4.4), (55, 54, "LASER KLASSE 1", 4)], 4), "fins": fins(), "contacts": contacts(),
    }  # fmt: skip


def contacts(k=5):
    """Contact field of the processor socket round its open middle, where capacitors show."""
    im, d = canvas(50, 43, k, (58, 54, 50))
    for i in range(48):
        for j in range(41):
            x, y = (1.4 + i) * k, (1.4 + j) * k
            d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(112, 104, 92))
    d.rectangle((18 * k, 14 * k, 32 * k, 29 * k), fill=(34, 60, 48))
    for i in range(5):
        for j in range(7):
            d.rectangle(
                ((19 + 2.6 * i) * k, (15 + 2 * j) * k, (21 + 2.6 * i) * k, (16.2 + 2 * j) * k), fill=(196, 168, 104)
            )
    return im


def fins(k=5):
    """Chipset cooler from above: bright fins between two black clips."""
    im, d = canvas(36, 35, k, (70, 73, 76))
    for i in range(17):
        d.rectangle(((1 + i * 2.04) * k, 0, (1.9 + i * 2.04) * k, im.height), fill=(200, 203, 205))
    for y in (0, 27):
        d.rectangle((0, y * k, im.width, (y + 8) * k), fill=(28, 29, 31))
    return im
