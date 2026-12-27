"""Pictures for the inside of the hp workstation c3700: system board, graphics card, memory, labels, perforated sheets, all in one
opaque atlas `c37_inside.png`. Drawn from c3700_inlayout.py and photos of a c3700 and its board. Serial numbers, bar codes with
content and dates are left out. Sources: c3700.sources.md, "Inside".
"""

import math
import random

from machines import c3700_inlayout as ly
from machines.dc5800_labels import Image, put
from machines.dl380g9_art import hp_mark
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import SILK, P, PB, canvas
from machines.ibm5160_open_art import mix, pack
from machines.proliant380_inart import COLOURS as OLD
from machines.proliant380_inart import dimm, gold, pcislot, slot, small

GREEN, DEEP, MASK = (28, 106, 86), (24, 90, 72), (84, 176, 92)
INK, BLUEISH = (30, 34, 52), (132, 156, 204)
COLOURS = OLD | {
    "ivory": (226, 218, 194), "ivoryd": (176, 164, 134), "tant": (214, 160, 62), "pcbe": (92, 124, 78), "blueal": (22, 96, 176), "bluedk": (12, 62, 124), "goldal": (206, 158, 52), "golddk": (156, 112, 32),
    "plast": BLUEISH, "plastd": (104, 126, 176), "sheet": (196, 200, 196), "sheetd": (150, 154, 152), "turbine": (150, 146, 136), "turbined": (92, 88, 82), "ribbon": (150, 150, 148), "brown": (92, 72, 58), "lcdgold": (190, 166, 60),
    "lcdglass": (52, 60, 34), "shade": (58, 60, 62), "hdd": (150, 130, 104), "alu": (176, 172, 164), "copper": (170, 92, 44), "woven": (170, 172, 176), "cone": (30, 30, 32), "wblue": (52, 84, 176), "worange": (222, 124, 40), "beige": (200, 190, 164),
}  # fmt: skip
YELLOW = (222, 186, 70)


def through():
    out = []
    for px, y0, y1 in ly.PCI:
        a0, h = ly.spot(px, y0)
        a1, _ = ly.spot(px, y1)
        out += [(a0 + 4 + 2.0 * i, h + q, 0.4) for q in (-3, -1, 1, 3) for i in range(int((a1 - a0 - 8) / 2))]
    for px in ly.DIMMS:
        a0, h = ly.spot(px, ly.DIMM_PY[0])
        out += [(a0 + 14 + 2.0 * i, h + q, 0.4) for q in (-3, -1, 1, 3) for i in range(80)]
    return out


BUNDLES = [
    ((60, 330), (110, 300), 16),
    ((150, 200), (120, 130), 40),
    ((190, 210), (230, 130), 30),
    ((70, 180), (110, 200), 26),
    ((230, 260), (250, 330), 30),
    ((200, 300), (230, 390), 24),
    ((30, 80), (60, 130), 30),
    ((60, 90), (90, 60), 20),
]


def board(back=False):
    k = 1.6 if back else 4.7
    bg = DEEP if back else GREEN
    s = Sheet(ly.BOX, k, bg)
    rng = random.Random("c3700" + str(back))
    a0, h0, a1, h1 = ly.BOX
    s.tracks((a0 + 6, h0 + 6, a1 - 6, h1 - 6), 800, (62, 140, 108), rng, BUNDLES)
    s.vias((a0 + 4, h0 + 4, a1 - 4, h1 - 4), 1900, rng, (176, 170, 110))
    for x, y, r in through():
        s.ring(x, y, r + 0.2, (176, 172, 136))
    # broad supply track, lighter green
    way = [ly.spot(*q) for q in ((1290, 430), (1210, 480), (1205, 560), (1440, 640), (1440, 780), (1290, 800))]
    s.line(way, MASK, round(2.2 * k))
    s.line([ly.spot(*q) for q in ((1510, 1040), (1610, 1045))], MASK, round(3 * k))
    s.line([ly.spot(*q) for q in ((850, 1510), (850, 1440), (930, 1370), (1000, 1360))], MASK, round(1.6 * k))
    for q in ly.RINGS:
        x, y = ly.spot(*q)
        s.ring(x, y, 3.6, (206, 176, 74))
        s.ring(x, y, 2.0, (40, 44, 44))
    for q in ly.KEYHOLES:
        x, y = ly.spot(*q)
        s.ring(x, y, 2.6, (18, 30, 28))
        s.ring(x + 3.4, y, 1.6, (18, 30, 28))
    if back:
        s.parts(small(((30, 30, 280, 400, 0.2),), [], "c37b", 8.0), rng, 0.0, bg)
        for q in (ly.CPU, ly.BLUE):  # steel plates of the two coolers
            s.rect(*ly.spot(*q[:2]), *ly.size(q[2] * 0.9, q[3] * 0.9), (196, 198, 196), (120, 122, 120), 3)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts(ly.scatter(), rng, 0.12, bg)
    for px, py, w, h, name in ly.CHIPS:
        x, y = ly.spot(px, py)
        da, dh = ly.size(w, h)
        if name == "bga":
            s.rect(x, y, da * 1.14, dh * 1.14, (26, 106, 84), SILK, 2)
            continue
        n = max(4, int(max(da, dh) / (0.65 if da * dh > 200 else 1.27)))
        for i in range(n):
            q = (i - (n - 1) / 2) / n
            if da * dh > 200 and name != "ram":
                s.rect(x + q * da, y, 0.36, dh + 2.6, (176, 178, 172))
            s.rect(x, y + q * dh, da + 2.6, 0.4, (176, 178, 172)) if name != "ram" else s.rect(
                x, y + q * dh, da + 0.1, 0.4, (176, 178, 172)
            )
        if name == "ram":
            for i in range(27):
                s.rect(x + ((i - 13) / 27) * da, y, 0.34, dh + 2.4, (176, 178, 172))
    for px, t in ly.SLOTNAMES:
        s.text(*ly.spot(px, 1504), t, 2.2, SILK, P, 0)
    for px, py, t in ly.WORDS:
        s.text(*ly.spot(px, py), t, 2.2, SILK, P, 0)
    # yellow stickers: the board's part number is on its photo; the numbers of the single board are left out
    s.rect(*ly.spot(1662, 330), *ly.size(22, 120), YELLOW)
    s.text(*ly.spot(1662, 330), "A6057-66515", 3.0, INK, P, 0)
    s.rect(*ly.spot(1658, 256), *ly.size(206, 36), YELLOW)
    s.text(*ly.spot(1704, 256), "Made in THA", 2.4, INK, P, 90)
    return s.im


def chip(name, w, h, k=7):
    """Upper face of a chip; w towards the front of the machine, h upwards."""
    im, d = canvas(w, h, k, COLOURS["chip"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(68, 69, 72), width=2)
    x, y = im.width / 2, im.height / 2
    pale = (188, 188, 184)
    if name == "bga":
        d.polygon([(0, 0), (6 * k, 0), (0, 6 * k)], fill=(52, 53, 56))
        put(im, x, y, "hp", 4 * k, (84, 80, 74), PB, 0)
    elif name == "philips":
        put(im, x - 4 * k, y, "PHILIPS", 4.4 * k, pale, PB, 90)
        put(im, x + 3 * k, y, "P87C552SBAA", 2.4 * k, pale, P, 90)
    elif name == "ami":
        put(im, x - 4 * k, y, "AMI", 5.4 * k, (108, 94, 74), PB, 90)
    elif name == "intel":
        put(im, x, y, "intel", 4.0 * k, pale, PB, 90)
    elif name == "analog":
        put(im, x - 2 * k, y, "ANALOG", 2.4 * k, pale, PB, 90)
        put(im, x + 1.4 * k, y, "DEVICES", 2.4 * k, pale, PB, 90)
    elif name.startswith("rom"):
        d.rectangle((1.4 * k, 1.4 * k, (w - 1.4) * k, (h - 1.4) * k), fill=(228, 226, 218))
        for i in range(3):
            d.line(
                (w * k * (0.32 + 0.16 * i), h * k * 0.3, w * k * (0.32 + 0.16 * i), h * k * 0.72),
                fill=(110, 110, 112),
                width=max(2, k // 4),
            )
    else:
        for i in range(3):  # print too small to read
            q = w * k * (0.34 + 0.13 * i)
            d.line((q, h * k * 0.25, q, h * k * (0.62 + 0.06 * i)), fill=(92, 93, 95), width=max(1, k // 5))
    return im


def clock():
    w, h = ly.size(*ly.CLOCK[2:])
    im, d = canvas(w, h, 9, (34, 35, 38))
    for i, (t, spec) in enumerate((("DALLAS", PB), ("DS1687-5", P), ("REAL TIME", P))):
        put(im, (5 + 3.2 * i) * 9, (h / 2 - 3) * 9, t, (3.0 if i == 0 else 2.4) * 9, (214, 214, 208), spec, 90)
    d.ellipse((4 * 9, (h - 8) * 9, 9 * 9, (h - 3) * 9), outline=(214, 214, 208), width=6)
    return im


def hub():
    """Label on the fan of the processor cooler."""
    k = 9
    im, d = canvas(37, 37, k, (58, 62, 72))
    d.pieslice((0, 0, 37 * k, 37 * k), 180, 360, fill=(26, 27, 30))
    d.rectangle((0, 13 * k, 37 * k, 37 * k), fill=(58, 62, 72))
    pale = (206, 208, 212)
    for y, t, mm, spec in (
        (7.4, "Panaflo", 4.0, PB),
        (11.0, "DC BRUSHLESS", 1.9, P),
        (20.0, "2D258W-2GM", 2.7, P),
        (23.4, "MODEL FBAA6A12H", 2.4, P),
        (26.8, "DC12V 0.22A", 2.7, P),
    ):
        put(im, 18.5 * k, y * k, t, mm * k, pale if y < 12 else (18, 19, 22), spec)
    return im


# --- graphics card ---------------------------------------------------------------------------------------------

CARD = (312.0, 100.0)


def card(back=False):
    """FX10 pro seen from its component side, bracket to the left. Large parts follow the photo in the machine; small ones are by lot."""
    w, h = CARD
    s = Sheet((0, 0, w, h), 1.4 if back else 3.6, (28, 92, 60))
    rng = random.Random("fx" + str(back))
    s.tracks((4, 9, w - 4, h - 3), 380, (66, 142, 90), rng, [((90, 50), (190, 60), 40), ((210, 40), (260, 60), 30)])
    s.vias((4, 9, w - 4, h - 3), 700, rng, (170, 170, 110))
    for x0, x1 in ((40, 88), (91, 104), (107, 168)):
        gold(s, x0, x1, 0, 7)
    taken = [(60, 20, 130, 90), (168, 20, 232, 88), (10, 8, 40, 96)]
    s.parts(small(((40, 12, 300, 96, 0.55),), taken, "fx" + str(back)), rng, 0.05, (28, 92, 60))
    if not back:
        s.rect(w - 8, 50, 16, 100, (186, 190, 186))
    return s.im.transpose(Image.FLIP_LEFT_RIGHT) if back else s.im


# --- labels and sheets --------------------------------------------------------------------------------------------


def sequence():
    """Blue label on the disk cage, as on the photo. 48 x 120 mm."""
    k = 9
    im, d = canvas(48, 120, k, BLUEISH)
    for i, t in enumerate(("MEMORY", "INSTALLATION", "SEQUENCE")):
        put(im, 24 * k, (21 + 11.4 * i) * k, t, 6.4 * k, INK, P)
    rows = [
        ("SL0", "1st"),
        ("SL6", "7th"),
        ("SL2", "3rd"),
        ("SL4", "5th"),
        None,
        ("SL5", "6th"),
        ("SL3", "4th"),
        ("SL7", "8th"),
        ("SL1", "2nd"),
    ]
    for i, q in enumerate(rows):
        if q:
            y = 63 + 4.9 * i
            d.rectangle((3 * k, (y - 2.2) * k, 25 * k, (y + 2.2) * k), outline=INK, width=4)
            put(im, 14 * k, y * k, q[0], 3.6 * k, INK, P)
            put(im, 27 * k, y * k, "Load " + q[1], 3.6 * k, INK, P, 0, "lm")
    return im


def disk_label():
    """Label of the IBM Ultrastar, without its serial number and codes. 76 x 80 mm."""
    k = 8
    im, d = canvas(76, 80, k, (226, 226, 222))

    def t(x, y, s, mm, spec=P):
        put(im, x * k, y * k, s, mm * k, INK, spec, 0, "lm")

    t(2, 5, "IBM", 8.6, PB)
    t(23, 4.6, "Ultrastar", 7.0, "Times New Roman")
    for i, q in enumerate(("MADE IN HUNGARY", "80P ULTRA3 SCSI DRIVE", "RATED: 5V 750mA, 12V 1100mA")):
        t(2, 14 + 3.4 * i, q, 2.7)
    d.rectangle((1.5 * k, 25 * k, 60 * k, 40 * k), outline=INK, width=4)
    for i, q in enumerate(("MODEL   :  DDYS-T18350", "CAPACITY:  18.2 GB     RPM: 10000RPM", "P/N     :  07N3240")):
        t(3, 28.4 + 4.0 * i, q, 2.7)
    d.rectangle((30 * k, 42 * k, 74 * k, 47 * k), fill=INK)
    put(im, 51 * k, 44.6 * k, "DO NOT COVER THIS HOLE", 2.9 * k, (226, 226, 222), PB)
    d.rectangle((1.5 * k, 52 * k, 62 * k, 57 * k), fill=(168, 168, 166))
    return im


def holes(w, h, areas, bg="sheet", p=5.2, r=2.1, k=3.4, plain=()):
    """Sheet with staggered round holes in `areas` (x0, y0, x1, y1 from the lower left)."""
    im, d = canvas(w, h, k, COLOURS[bg])
    for x0, y0, x1, y1 in areas:
        j, y = 0, y0
        while y <= y1:
            x = x0 + (p / 2 if j % 2 else 0)
            while x <= x1:
                if not any(a <= x <= c and b <= y <= e for a, b, c, e in plain):
                    d.ellipse(((x - r) * k, (h - y - r) * k, (x + r) * k, (h - y + r) * k), fill=(34, 35, 37))
                x += p
            y += p * 0.866
            j += 1
    return im


def front_plate():
    """Chassis behind the front panel: x of the machine from -110, z from 15. 220 x 426 mm."""
    w, h = 220.0, 426.0
    im = holes(
        w,
        h,
        [(8, 6, 212, 420)],
        plain=[
            (68, 3, 210, 192),
            (14, 222, 142, 340),
            (18, 283, 176, 340),
            (0, 214, 14, 420),
            (206, 0, 220, 426),
            (0, 0, 8, 426),
            (14, 345, 120, 395),
            (0, 196, 220, 206),
        ],
    )
    return im


def bay_plate():
    """End of a disk bay with its holes, 44 x 176 mm."""
    return holes(43, 176, [(5, 8, 38, 170)], plain=[(12, 6, 40, 78)])


def grid(w, h, n, m, k=3):
    """Square grid at the ends of the power supply; coils show behind."""
    im, d = canvas(w, h, k, (34, 30, 28))
    rng = random.Random("psu")
    for _ in range(14):
        x, y = rng.uniform(6, w - 12), rng.uniform(8, h - 18)
        c = rng.choice(((150, 92, 50), (96, 84, 70), (52, 60, 74), (120, 112, 96)))
        d.rounded_rectangle(
            (x * k, y * k, (x + rng.uniform(6, 14)) * k, (y + rng.uniform(8, 20)) * k),
            2 * k,
            fill=mix(c, (20, 20, 20), 0.45),
        )
    c = (176, 178, 174)
    for i in range(n + 1):
        x = 1.2 + (w - 2.4) * i / n
        d.rectangle(((x - 1) * k, 0, (x + 1) * k, h * k), fill=c)
    for j in range(m + 1):
        y = 1.2 + (h - 2.4) * j / m
        d.rectangle((0, (y - 1) * k, w * k, (y + 1) * k), fill=c)
    return im


def pull():
    k = 9
    im, d = canvas(26, 17, k, BLUEISH)
    d.rounded_rectangle((k, k, 25 * k, 16 * k), 2 * k, outline=(104, 126, 176), width=4)
    put(im, 13 * k + 3, 8.5 * k + 3, "PULL", 7.6 * k, (104, 126, 176), P)
    put(im, 13 * k, 8.5 * k, "PULL", 7.6 * k, (166, 184, 222), P)
    return im


def handle():
    """Front of a disk's brown carrier with the maker's mark."""
    k = 9
    im, d = canvas(20, 80, k, (92, 74, 60))
    d.rounded_rectangle((5 * k, 28 * k, 15 * k, 50 * k), 3 * k, fill=(30, 26, 24))
    m = hp_mark(9 * k, (120, 100, 84), (30, 26, 24)).rotate(90, expand=True)
    im.paste(m, (round(10 * k - m.width / 2), 39 * k - m.height // 2), m)
    return im


def bays():
    k = 9
    im, d = canvas(92, 9, k, BLUEISH)
    for x, t in ((23, "6"), (69, "5")):
        put(im, x * k, 4.5 * k, t, 7 * k, INK, PB, 90)
        for i in (-1, 1):
            d.line(
                ((x + i * 7) * k, 3 * k, (x + i * 7 - 2.4 * i) * k, 4.5 * k, (x + i * 7) * k, 6 * k), fill=INK, width=8
            )
    return im


def ribbon():
    im, d = canvas(60, 12, 8, (152, 152, 148))
    for i in range(50):
        d.line((0, (i + 0.5) * 12 * 8 / 50, 60 * 8, (i + 0.5) * 12 * 8 / 50), fill=(122, 122, 120), width=1)
    d.rectangle((0, 0, 60 * 8, 3), fill=(170, 40, 44))
    return im


def artwork(a):
    pics = {"board": board(), "board_b": board(True), "card": card(), "card_b": card(True), "dimm": dimm(), "dimm_b": dimm(False), "clock": clock(), "hub": hub(), "sequence": sequence(), "disk": disk_label(), "front": front_plate(),
            "bay": bay_plate(), "grid": grid(68, 180, 5, 14), "pull": pull(), "handle": handle(), "bays": bays(), "ribbon": ribbon(), "pci64": pcislot(130.0), "pci32": pcislot(86.0),
            "dimmslot": slot(172, 6.6, "slot", "browng", 0.38), "cagetop": holes(149, 181, [(66, 24, 122, 62), (66, 106, 122, 144)]), "dvdtop": holes(184, 48, [(54, 30, 146, 38)]), "mediatop": holes(139, 54, []),
            "sidevent": holes(149, 135, [(14, 14, 135, 121)]), "psulabel": Image.new("RGB", (60, 60), (124, 148, 200))}  # fmt: skip
    for *_, w, h, name in ly.CHIPS:
        key = f"{name}{w}x{h}"
        if key not in pics:
            pics[key] = chip(name, *ly.size(w, h))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 2048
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
    im.save(f"{a}/c37_inside.png")
    print("[hq] c37_inside", w, h)
    return {"rects": rects, "patch": patch}
