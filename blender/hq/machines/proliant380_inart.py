"""Printed matter for the inside of the first ProLiant DL380: system board, riser, module faces and labels in one opaque atlas,
`pl_inside.png`. Drawn from proliant380_layout.py and from photos of the parts. Serial numbers, bar codes with content and dates are
left out. Sources: proliant380.sources.md, "Inside".
"""

import math
import random

from machines import deskproen_art as dp
from machines import proliant380_layout as lay
from machines.dc5800_labels import Image, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import COLOURS as GEN9
from machines.dl380g9_inlabels import SILK, P, PB, canvas
from machines.ibm5160_open_art import mix, pack

GREEN, DEEP, LEAF = (42, 62, 57), (34, 54, 48), (24, 92, 58)
INK = (28, 28, 30)
COLOURS = GEN9 | {
    "ivory": (222, 208, 178), "ivoryd": (178, 160, 128), "slot": (34, 35, 40), "brown": (64, 48, 42), "browng": (92, 78, 68), "tant": (214, 156, 56), "violet": (92, 78, 158), "cap": (34, 42, 92), "captop": (170, 182, 196),
    "carrier": (30, 84, 58), "spreader": (72, 64, 64), "zinc": (170, 166, 150), "zincd": (120, 117, 106), "sheet": (172, 175, 172), "fin": (168, 172, 175), "find": (150, 156, 160), "ribbon": (150, 152, 156), "pcbd": DEEP, "pcbg": LEAF,
    "copper": (150, 84, 48), "core": (150, 160, 110), "hdd": (164, 166, 168), "worange": (214, 116, 40), "slotted": (88, 92, 92), "pcbe": (112, 124, 80),
}  # fmt: skip


def compaq(im, x, y, w, ink):
    """The wordmark, w pixels wide, its middle at x, y."""
    t = dp.tinted(dp.logo_mask(round(w)), ink).convert("RGBA")
    im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)


def through():
    """Pins that go through the board: x, y, radius."""
    out = []
    for x in lay.DIMMS:
        out += [(x + q, lay.DIMM_Y[0] + 4 + 1.27 * i, 0.4) for q in (-1.9, 1.9) for i in range(98)]
    for x in lay.CPU_X:
        out += [(x + q, lay.CPU_Y[0] + 3 + 2 * i, 0.45) for q in (-3.2, -1.2, 1.2, 3.2) for i in range(63)]
    for x in lay.PPM_X:
        out += [(x + q, lay.PPM_Y[0] + 7 + 3.2 * i, 0.6) for q in (-2, 2) for i in range(20)]
    out += [(lay.RISER_X + q, lay.RISER_Y[0] + 3 + 1.6 * i, 0.42) for q in (-2.4, 2.4) for i in range(88)]
    for px, py, b in lay.HEADERS:
        x, y = lay.spot(px, py)
        n = round(b / lay.K / 2.54) - 2
        out += [(x + (i - (n - 1) / 2) * 2.54, y + q, 0.5) for i in range(n) for q in (-1.27, 1.27)]
    for p in lay.CANS:
        x, y = lay.spot(*p)
        out += [(x, y + q, 0.6) for q in (-2.5, 2.5)]
    return out


BUNDLES = [
    ((57, 345), (130, 300), 20),
    ((-20, 470), (-44, 400), 34),
    ((15, 480), (-8, 420), 30),
    ((125, 420), (170, 430), 26),
    ((122, 345), (126, 400), 24),
    ((95, 360), (118, 350), 18),
    ((165, 480), (125, 440), 18),
    ((-20, 300), (60, 340), 20),
    ((112, 490), (92, 440), 18),
]


def board(back=False):
    k = 2.4 if back else 4.6
    bg = DEEP if back else GREEN
    s = Sheet(lay.BOX, k, bg)
    rng, area = random.Random("dl380" + str(back)), (-63, 250, 210, 540)
    s.tracks(area, 700, (84, 112, 100), rng, BUNDLES)
    s.vias(area, 1500, rng, (150, 160, 140))
    for x, y, r in through():
        s.ring(x, y, r + 0.25, (158, 160, 146))
    if back:
        s.parts(lay.scatter("solder", 14.0), rng, 0.0, bg)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts(lay.scatter(), rng, 0.16, bg)
    for px, py, a, b, *_ in lay.CHIPS:
        x, y = lay.spot(px, py)
        w, h, n = b / lay.K, a / lay.K, lay.LEADED.get((px, py), 0)
        tin = (170, 172, 168)
        if n == 25:  # memory: legs on its two short edges
            for i in range(n):
                q = (i - (n - 1) / 2) * (w - 1) / n
                s.rect(x + q, y, 0.4, h + 2.6, tin)
        elif n:
            for i in range(n):
                for side, u in ((w, h), (h, w)):
                    q = (i - (n - 1) / 2) * (u - 1.4) / n
                    s.rect(*((x, y + q, w + 2.8, 0.36) if side == w else (x + q, y, 0.36, h + 2.8)), tin)
        elif a < 90 and b < 70:
            m = max(4, int(max(w, h) / 1.27))
            for i in range(m):
                q = (i - (m - 1) / 2) * max(w, h) / m
                s.rect(*((x, y + q, w + 2.4, 0.6) if h >= w else (x + q, y, 0.6, h + 2.4)), tin)
    for px, py, a, b in lay.CARRIERS:
        s.rect(*lay.spot(px, py), b / lay.K, a / lay.K, (30, 92, 62), (180, 184, 160), 2)
    for q in lay.KEYHOLES:
        s.ring(*q, 4.6, (186, 186, 176))
        s.ring(*q, 2.4, (40, 40, 38))
    s.rect(36, 424, 6.4, 34, (232, 232, 226))  # white label between the processors, left blank
    s.rect(33.5, 397, 5, 5, (222, 222, 216))
    for x, y, t in (
        (94, 390, "U23"),
        (*lay.spot(1040, 1320), "U22"),
        (*lay.spot(1050, 1405), "SCSI PORT 2"),
        (*lay.spot(1295, 1405), "SCSI PORT 1"),
        (*lay.spot(535, 1597), "XBT1"),
    ):
        s.text(x, y, t, 2.0, SILK, P, 90)
    return s.im


def chip(name, w, h, k=7):
    """Upper face of a chip, w along the machine's x."""
    im, d = canvas(w, h, k, COLOURS["chip"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(66, 67, 70), width=2)
    if name == "ati":
        put(im, im.width * 0.42, im.height * 0.5, "ATI", 7 * k, (196, 196, 194), PB, 90)
    elif name == "asic":
        t = Image.new("RGB", (round(16 * k), round(6 * k)), COLOURS["chip"])
        compaq(t, t.width / 2, t.height / 2, 15 * k, (112, 92, 70))
        t = t.rotate(90, expand=True)
        im.paste(t, (round(w * k * 0.36), round((h * k - t.height) / 2)))
    elif name == "bridge":
        d.rectangle((0, 0, im.width, im.height), fill=COLOURS["spreader"])
        for a, b in ((0.22, 0.24), (0.22, 0.72), (0.76, 0.24), (0.76, 0.72)):
            d.rectangle((a * w * k - 5, b * h * k - 5, a * w * k + 5, b * h * k + 5), fill=(40, 36, 36))
    elif name == "rom":
        d.rectangle((2.4 * k, 2.4 * k, (w - 2.4) * k, (h - 2.4) * k), fill=(226, 226, 222))
    else:
        for i in range(3):  # print too small to read
            y = h * k * (0.38 + 0.12 * i)
            d.line((w * k * 0.25, y, w * k * (0.62 + 0.06 * i), y), fill=(92, 93, 95), width=max(1, k // 5))
    return im


# --- riser and cards ------------------------------------------------------------------------------------------

RBOX = (326.0, 11.0, 514.0, 120.0)
PPM, DIMM = (82.0, 41.0), (133.35, 38.1)


def gold(s, y0, y1, z0, z1, pitch=1.27):
    for i in range(int((y1 - y0) / pitch)):
        s.rect(y0 + (i + 0.5) * pitch, (z0 + z1) / 2, pitch * 0.62, z1 - z0, (206, 172, 92))


def riser(back=False):
    s = Sheet(RBOX, 3.0 if back else 4.6, LEAF)
    rng = random.Random("riser")
    s.tracks((328, 30, 512, 118), 260, (54, 132, 88), rng)
    s.vias((328, 27, 512, 118), 340, rng, (140, 176, 140))
    for a, b in ((360, 420), (422.5, 487)):
        gold(s, a, b, 12, 20)
    if not back:
        for i, z in enumerate(lay.SLOT_Z):
            t = "PRIMARY SLOT 1" if i == 0 else f"SECONDARY SLOT {i}"
            s.text(374 if i else 402, z - 7.2, t, 2.0)
        compaq(s.im, *s.p(357, 115.4), 14 * s.k, SILK)
        s.text(396, 116.2, "4 SLOT RISER", 2.2)
        s.text(345, 38, "WAKE ON LAN", 2.0)
        s.text(345, 106, "AUX PWR", 2.0)
        taken = [(355, z - 5.5, 488, z + 5.5) for z in lay.SLOT_Z] + [(355, 11, 490, 25)]
        s.parts(
            small(
                ((330, 30, 354, 104, 0.9), (489, 30, 510, 112, 0.6), (358, 50, 486, 100, 0.5), (360, 27, 486, 38, 0.8)),
                taken,
                "riser",
            ),
            rng,
            0.1,
            LEAF,
        )
    for y, z in ((336, 108), (507, 106), (334, 44), (507, 36)):
        s.ring(y, z, 4.2, (186, 190, 184))
        s.ring(y, z, 2.2, (60, 62, 60))
    return s.im.transpose(Image.FLIP_LEFT_RIGHT) if back else s.im


def small(fields, taken, seed, per=5.0):
    from machines import dl380g9_layout as gen9

    big = [(-999, -999), (999, -999), (999, 999), (-999, 999)]
    return gen9.small(fields, big, taken, seed, per)


def ppm(back=False):
    """Power module, its gold edge below. 82 x 41 mm, plate up to 41."""
    w, h = PPM
    s = Sheet((-w / 2, 0, w / 2, h), 6 if not back else 4, LEAF)
    rng = random.Random("ppm")
    s.tracks((-40, 6, 40, h), 90, (70, 140, 84), rng)
    gold(s, -30, 30, 0, 5, 2.54)
    s.parts(small(((-14, 10, 22, 38, 0.8),), [(5, 8, 17, 26)], "ppm" + str(back)), rng, 0.2, LEAF)
    return s.im


def dimm(front=True):
    w, h = DIMM
    s = Sheet((-w / 2, 0, w / 2, h), 5, LEAF)
    rng = random.Random("dimm")
    s.tracks((-65, 5, 65, h), 160, (54, 132, 88), rng)
    for a, b in ((-64, -52), (-49, -8), (-5, 64)):
        gold(s, a, b, 0, 3.4)
    s.parts(small(((-62, 5, 62, 9, 0.9), (-62, 30, 62, 37, 0.4)), [], "dimm" + str(front)), rng, 0.0, LEAF)
    return s.im


def array_card():
    """Memory card of the Smart Array controller, seen from above: 36 mm (x) by 73 mm (y)."""
    w, h = lay.CARD[2] - lay.CARD[0], lay.CARD[1] - lay.CARD[3]
    s = Sheet((0, 0, w, h), 6, LEAF)
    rng = random.Random("array")
    s.tracks((1, 1, w - 1, h - 1), 150, (60, 140, 90), rng)
    s.parts(
        small(
            ((6, 2, w - 2, h - 2, 0.9),),
            [(12, 6, 32, 20), (8, 40, 28, 62), (12, 26, 20, 36), (28, 34, 36, 73)],
            "array",
        ),
        rng,
        0.2,
        LEAF,
    )
    s.rect(31, 53, 7, 35, (232, 233, 228))
    t = Image.new("RGB", (round(20 * s.k), round(4 * s.k)), LEAF)
    compaq(t, t.width / 2, t.height / 2, 16 * s.k, SILK)
    s.im.paste(t.rotate(90, expand=True), (round(31 * s.k), round((h - 24) * s.k)))
    return s.im


def bpb():
    """Rear face of the drive backplane, 128 x 114 mm: ESTIMATE."""
    s = Sheet((0, 0, 128, 114), 3.6, LEAF)
    rng = random.Random("bp")
    s.tracks((2, 2, 126, 112), 300, (54, 132, 88), rng)
    s.vias((2, 2, 126, 112), 300, rng, (140, 176, 140))
    s.parts(small(((4, 4, 124, 110, 0.35),), [(30, 48, 100, 66)], "bp"), rng, 0.1, LEAF)
    return s.im


# --- labels ---------------------------------------------------------------------------------------------------


def supply():
    """Yellow-green rating label of the supply, read from its photo; the serial number is left out. 88 x 80 mm."""
    k = 9
    im, d = canvas(88, 80, k, (158, 226, 44))
    d.line((45 * k, 0, 45 * k, 80 * k), fill=INK, width=4)
    d.line((0, 37 * k, 45 * k, 37 * k), fill=INK, width=4)
    compaq(im, 23 * k, 5.4 * k, 36 * k, INK)

    def t(x, y, s, mm, spec=P, anchor="mm"):
        put(im, x * k, y * k, s, mm * k, INK, spec, 0, anchor)

    t(23, 9.6, "Product of CHINA", 2.2)
    t(23, 12.0, "Series ESP105", 2.2)
    d.line([(7 * k, 13.6 * k), (10 * k, 18 * k), (4 * k, 18 * k), (7 * k, 13.6 * k)], fill=INK, width=5)
    t(7, 19.6, "TÜV Rheinland", 1.2)
    t(23, 17, "C E", 6.0)
    t(37, 16.4, "UL", 4.6, PB)
    d.ellipse((9 * k, 22 * k, 15 * k, 28 * k), outline=INK, width=5)
    t(12, 25, "N", 4.4, PB)
    d.rectangle((20 * k, 22.4 * k, 27 * k, 27.6 * k), outline=INK, width=4)
    t(23.5, 25, "NOM", 3.0, PB)
    t(37, 25.5, "NYCE", 2.4, PB)
    t(7, 32, "FC", 5.0, PB)
    for i, q in enumerate(("COMPAQ ESP105", "Tested To Comply", "With FCC Standards")):
        t(13, 30 + 1.9 * i, q, 1.6, P, "lm")
    t(22, 35.6, "FOR HOME OR OFFICE USE", 1.5)
    rows = [
        "Model:  PS-6301-1",
        "Part No.:  108859-001",
        "ASSY, PS, 275W,  PFC",
        "Replace with COMPAQ",
        "Spare No.:  159125-001",
        "KIT, SPARES, PS, 275W,  PFC",
    ]
    for i, q in enumerate(rows):
        t(4, 39.6 + 2.5 * i, q, 2.1, P, "lm")
    t(22, 54.8, "INPUT/ENTRADA:", 2.0)
    t(22, 57.4, "100-240 VAC   4.6A   50-60Hz", 1.9)
    t(22, 60.4, "OUTPUT/SAIDA/SALIDA:", 2.0)
    for i, (a, b) in enumerate(
        (
            ("+5.125V", "20A"),
            ("+3.49V", "14A"),
            ("+12.05V", "14A"),
            ("-5V", "0.2A"),
            ("-12V", "0.2A"),
            ("+5V AUX", "2A"),
        )
    ):
        t(18, 63.2 + 2.4 * i, a, 2.0, P, "rm")
        d.line((21 * k, (63.2 + 2.4 * i) * k, 26 * k, (63.2 + 2.4 * i) * k), fill=INK, width=3)
        t(36, 63.2 + 2.4 * i, b, 2.0, P, "rm")
    for i, q in enumerate(("WARNING!", "ATTENTION!", "VORSICHT!", "ATTENZIONE!", "¡PRECAUCIÓN!", "ATENÇÃO!")):
        y = 10 + 11.6 * i
        d.line(
            [(50 * k, (y - 2) * k), (53 * k, (y + 3) * k), (47 * k, (y + 3) * k), (50 * k, (y - 2) * k)],
            fill=INK,
            width=5,
        )
        t(50, y + 1.3, "!", 3.0, PB)
        t(55, y - 0.6, q, 2.2, P, "lm")
        for j in range(3):  # small print, not readable at this size
            d.line(
                (55 * k, (y + 2 + 1.8 * j) * k, (84 - 5 * (j == 2)) * k, (y + 2 + 1.8 * j) * k),
                fill=(70, 100, 30),
                width=4,
            )
    return im


def disk_label():
    """White label on a disk: only what its photo shows clearly. 62 x 74 mm, the wordmark at the rear end."""
    k = 6
    im, d = canvas(74, 62, k, (232, 232, 228))
    d.ellipse((3 * k, 23 * k, 17 * k, 39 * k), fill=(168, 176, 192))
    t = Image.new("RGB", (round(40 * k), round(9 * k)), (232, 232, 228))
    compaq(t, t.width / 2, t.height / 2, 38 * k, INK)
    im.paste(t.rotate(90, expand=True), (19 * k, 11 * k))
    for i, q in enumerate(("18.2 GB  7200 RPM  Wide Ultra 2 SCSI", "+5V  +12V")):
        put(im, (33 + 4 * i) * k, 31 * k, q, 2.4 * k, INK, PB, 90)
    rng = random.Random("label")
    for i in range(9):
        x = (42 + 3.4 * i) * k
        d.line((x, 8 * k, x, rng.uniform(30, 56) * k), fill=(120, 120, 122), width=5)
    return im.transpose(Image.ROTATE_90)


def end_grille():
    """Inner end of the supply: two columns of slots. 60 x 94 mm."""
    k = 5
    im, d = canvas(60, 94, k, COLOURS["sheet"])
    for i in range(13):
        for x in (6, 33):
            d.rounded_rectangle(
                (x * k, (6 + 6.6 * i) * k, (x + 22) * k, (9.4 + 6.6 * i) * k), 1.6 * k, fill=(26, 27, 28)
            )
    return im


def slots68(w=52.0, h=9.0):
    im, d = canvas(w, h, 8, COLOURS["black"])
    for i in range(34):
        x = (w / 2 + (i - 16.5) * 1.3) * 8
        d.line((x, 1.2 * 8, x, (h - 1.4) * 8), fill=(176, 174, 160), width=4)
    return im


def pcislot(w=128.0, short=False):
    """Upper face of a PCI slot, 8.4 mm wide, its rear end to the right."""
    im, d = canvas(w, 8.4, 7, COLOURS["ivory"])
    d.rectangle((1.6 * 7, 3.0 * 7, (w - 1.6) * 7, 5.4 * 7), fill=(120, 106, 84))
    n = int((w - 5) / 1.27)
    for i in range(n):
        x = (2.6 + 1.27 * i) * 7
        for y in (1.5, 6.9):
            d.ellipse((x - 2, y * 7 - 3, x + 3, y * 7 + 3), fill=(96, 84, 66))
    for x in (w - 66, w - 84):
        if x > 2:
            d.rectangle((x * 7, 0, (x + 2) * 7, 8.4 * 7), fill=COLOURS["ivory"])
    return im


def slot(w, h, col, edge, key):
    """Upper face of a black or brown card slot."""
    im, d = canvas(w, h, 5, COLOURS[col])
    d.rectangle((1.5 * 5, (h / 2 - 1.1) * 5, (w - 1.5) * 5, (h / 2 + 1.1) * 5), fill=(12, 12, 13))
    for i in range(int((w - 6) / 1.27)):
        x = (3 + 1.27 * i) * 5
        for y in (h / 2 - 2.2, h / 2 + 2.2):
            d.line((x, (y - 0.7) * 5, x, (y + 0.7) * 5), fill=COLOURS[edge], width=2)
    d.rectangle((key * w * 5 - 5, 0, key * w * 5 + 5, h * 5), fill=mix(COLOURS[col], (255, 255, 255), 0.08))
    return im


def artwork(a):
    pics = {"board": board(), "board_b": board(True), "riser": riser(), "riser_b": riser(True), "ppm": ppm(), "ppm_b": ppm(True), "dimm": dimm(), "dimm_b": dimm(False), "card": array_card(), "bp": bpb(), "supply": supply(), "disk": disk_label(),
            "grille": end_grille(), "scsi": slots68(), "pci64": pcislot(), "pci32": pcislot(85.0), "slot1": slot(133, 10, "slot", "browng", 0.42), "riserslot": slot(146, 9.4, "brown", "browng", 0.48), "dimmslot": slot(133, 6.6, "slot", "grey", 0.5)}  # fmt: skip
    for px, py, w, h, _, name in lay.CHIPS:
        key = name if name != "blankchip" else f"chip{round(h / 40)}{round(w / 40)}"
        if key not in pics:
            pics[key] = chip(name, h / lay.K, w / lay.K)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 2048
    at, used = pack(pics, w, 5000)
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
    im.save(f"{a}/pl_inside.png")
    print("[hq] pl_inside", w, h)
    return {"rects": rects, "patch": patch}
