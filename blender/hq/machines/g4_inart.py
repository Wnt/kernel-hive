"""Printed matter for the inside of the graphite Power Mac G4: main board, cards, chip tops, labels. One opaque atlas,
`g4_inside.png`. The board is drawn from g4_layout.py, seen from its component side with the hinge on top. Labels are set
anew from the wording in the photos; serial numbers and dates of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import g4_layout as lay

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 4.6  # pixels a millimetre
Y0, Z0, Y1, Z1 = -72.0, 76.0, 174.5, 364.7
SILK = (214, 220, 212)
SANS, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
COLOURS = {
    **PATCHES, "socket": (34, 38, 44), "ivory": (222, 208, 172), "pci": (226, 216, 190), "agp": (74, 48, 38), "cream": (232, 228, 212), "fuse": (206, 206, 200), "redcoil": (120, 40, 40),
    "tant": (206, 150, 52), "mlcc": (166, 136, 112), "can": (196, 199, 202), "die": (62, 66, 78), "ceramic": (120, 92, 74), "cpug": (32, 84, 48), "ramg": (34, 120, 92),
    "cardg": (54, 110, 78), "modemg": (20, 96, 64), "ribbon": (170, 166, 160), "ribred": (176, 60, 56), "ideblue": (28, 84, 196), "idegrey": (190, 192, 192), "plug": (222, 220, 206),
    "wred": (196, 34, 30), "wblack": (26, 26, 28), "wyellow": (232, 196, 40), "worange": (232, 112, 48), "wteal": (28, 150, 128), "wblue": (44, 66, 140), "wbrown": (112, 70, 50),
    "wwhite": (218, 216, 208), "psu": (166, 168, 167), "psuin": (92, 94, 95), "cage": (170, 172, 172), "emi": (118, 108, 94), "bezel": (204, 198, 178), "bezeldark": (92, 90, 84),
    "fan": (24, 24, 26), "fanhub": (30, 30, 32), "hd": (150, 153, 155), "hdblack": (28, 29, 32), "foil": (206, 208, 210), "batt": (92, 146, 186), "foam": (34, 34, 36), "nylon": (228, 226, 214),
    "tape": (214, 204, 160), "boardgreen": (20, 74, 56), "steelgrey": (158, 162, 165), "shade": (70, 73, 76), "amber": (190, 120, 40),
}  # fmt: skip


def _t(im, s, x, y, mm, k=K, ink=SILK, turn=0, spec=SANS, squeeze=1.0, left=False):
    """Text of cap height mm with its middle (or left end) at x, y pixels."""
    t = art.text(s, spec, mm * k * 1.37, ink, 1, squeeze)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x if left else x - t.width / 2), round(y - t.height / 2)), t)


def _mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b, strict=True))


def board(back=False):
    k = 2.4 if back else K
    base, pour, copper = (
        ((22, 78, 60), (34, 112, 78), (36, 104, 80)) if back else ((15, 42, 40), (22, 118, 74), (22, 74, 62))
    )
    im = Image.new("RGB", (round((Y1 - Y0) * k), round((Z1 - Z0) * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(5 + back)

    def p(y, z):
        return ((y - Y0) * k, (z - Z0) * k)

    # ground frame along the edge, the light areas, the dark plane between processor and memory
    d.line([p(*q) for q in [*lay.OUTLINE, lay.OUTLINE[0]]], fill=pour, width=round(1.7 * k))
    for a in lay.POURS:
        d.polygon([p(*q) for q in a], fill=pour)
    fan = [(-34, 266), (34, 266), (40, 306), (-6, 306), (-20, 296), (-32, 284)]
    d.polygon([p(*q) for q in fan], fill=_mix(base, copper, 0.45))
    for _ in range(420 if not back else 260):  # tracks: along, 45 degrees, across, in bundles
        y, z = rng.uniform(-66, 165), rng.uniform(82, 356)
        ln, n = rng.uniform(8, 46), rng.choice((1, 1, 2, 3, 6))
        s, t = rng.choice((-1, 1)), rng.choice((-1, 1))
        c = rng.uniform(1, 7)
        tint = _mix(base, copper, rng.uniform(0.3, 1))
        for i in range(n):
            o = i * 0.75
            q = [(y, z + o), (y + s * ln, z + o), (y + s * (ln + c), z + o + t * c)]
            if rng.random() < 0.5:
                q = [(y + o, z), (y + o, z + t * ln * 0.7), (y + o + s * c, z + t * (ln * 0.7 + c))]
            d.line([p(*e) for e in q], fill=tint, width=max(1, round(0.3 * k)))
    if not back:
        for i in range(34):  # memory bus fanning out from the processor bridge
            y = -30 + 1.9 * i
            d.line(
                [p(y, 266), p(y + rng.uniform(-1, 1), 286), p(-48 + 3.8 * i, 318)],
                fill=_mix(base, (110, 122, 70), 0.42),
                width=1,
            )
    for _ in range(900):  # vias
        x, y = p(rng.uniform(-68, 170), rng.uniform(80, 360))
        r = 0.24 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(116, 146, 122))
    for sy, sz in (
        [(lay.PCI_Y, z) for z in lay.PCI_Z] + [(lay.AGP_Y, lay.AGP_Z)] + [(lay.DIMM_Y, z) for z in lay.DIMM_Z]
    ):  # soldered pins
        long = 128 if sy == lay.PCI_Y else 72 if sy == lay.AGP_Y else 130
        for i in range(int(long / 1.9)):
            for q in (-3.2, -1.3, 1.3, 3.2):
                x, y = p(sy - long / 2 + 1.9 * i + (0.6 if abs(q) > 2 else 0), sz + q)
                r = 0.42 * k
                d.ellipse((x - r, y - r, x + r, y + r), fill=(186, 190, 184))
    for y, z, r in lay.HOLES:
        x, v = p(y, z)
        for q, c in ((r * 1.85, (196, 200, 192)), (r, (120, 124, 122) if back else (9, 12, 13))):
            d.ellipse((x - q * k, v - q * k, x + q * k, v + q * k), fill=c)
    if back:
        for y0, y1, z0, z1, n in lay.FIELDS:
            _small(d, rng, p, k, y0, y1, z0, z1, n // 3)
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for y0, y1, z0, z1, n in lay.FIELDS:
        _small(d, rng, p, k, y0, y1, z0, z1, n)
    for y, z, w, ln, n in lay.PADS:
        for i in range(n):
            for s in (-1, 1):
                if ln > w:
                    a, b = (y + s * w / 2, z - ln / 2 + ln * i / n), (0.95, ln / n * 0.3)
                else:
                    a, b = (y - w / 2 + w * i / n, z + s * ln / 2), (w / n * 0.3, 1.15)
                d.rectangle([*p(a[0] - b[0], a[1] - b[1]), *p(a[0] + b[0], a[1] + b[1])], fill=(168, 172, 166))
    for y, z, w, dd, *_ in (
        lay.DUALS
        + [(*q[:2], q[2] + 3, q[2] + 3) for q in lay.QUADS]
        + [(*c[:2], c[2] + 1.6, c[2] + 1.6) for c in lay.CANS]
    ):
        d.rectangle(
            [*p(y - w / 2 - 1.2, z - dd / 2 - 1.2), *p(y + w / 2 + 1.2, z + dd / 2 + 1.2)],
            outline=_mix(base, SILK, 0.75),
        )
    for s, y, z, mm, turn in (
        ("COMPUTER INC.", -51.5, 270, 1.7, -90), ("820-1153-A", -54.6, 270, 1.7, -90), ("\u00a9 2000", -54.4, 279.5, 1.5, -90), ("B16A", 97, 289.5, 2.6, 90),
        ("USB PORT 1", 164.5, 257, 1.1, 0), ("10/100/1000", 158, 273.5, 1.1, 0), ("33 MHZ", 146, 147, 1.5, 90), ("33 MHZ", 146, 127, 1.5, 90), ("33 MHZ", 146, 106, 1.5, 90),
        ("J20", 91, 324, 1.3, 90), ("J21", 91, 339, 1.3, 90), ("J22", 91, 346, 1.3, 90), ("J23", 92, 358, 1.3, 90), ("J14", 135, 341, 1.3, -90), ("J27", -8, 104, 1.3, 0),
    ):  # fmt: skip
        _t(im, s, *p(y, z), mm, turn=turn)
    for _ in range(150):  # part numbers beside the small parts
        f = rng.choice(lay.FIELDS[:14])
        _t(
            im,
            rng.choice("CRL") + str(rng.randint(10, 999)),
            *p(rng.uniform(f[0], f[1]), rng.uniform(f[2], f[3])),
            0.7,
            turn=rng.choice((0, 90)),
            ink=(170, 182, 172),
        )
    return im


def _small(d, rng, p, k, y0, y1, z0, z1, n):
    """Rows of chip resistors and capacitors with bright ends."""
    for _ in range(n):
        y, z = round(rng.uniform(y0, y1) / 1.3) * 1.3, round(rng.uniform(z0, z1) / 2.0) * 2.0
        w, h = (0.95, 0.5) if rng.random() < 0.45 else (0.5, 0.95)
        c = rng.choice(((22, 22, 24), (60, 78, 104), (150, 120, 96), (130, 104, 84), (24, 24, 26)))
        d.rectangle([*p(y - w, z - h), *p(y + w, z + h)], fill=(190, 194, 190))
        i = 0.52
        d.rectangle(
            [
                *p(y - (w * i if w > h else w), z - (h * i if h > w else h)),
                *p(y + (w * i if w > h else w), z + (h * i if h > w else h)),
            ],
            fill=c,
        )
        if k > 3 and rng.random() < 0.3:
            d.rectangle([*p(y - 1.4, z - 1.4), *p(y + 1.4, z + 1.4)], outline=(120, 138, 128))


def chip(w, h, lines, k=11, ink=(150, 152, 156), bg=(33, 33, 36), dot=True, spec=SANS):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    if dot:
        d.ellipse((0.8 * k, (h - 1.9) * k, 1.8 * k, (h - 0.9) * k), fill=(22, 22, 24))
    for s, x, y, mm in lines:
        _t(im, s, x * k, y * k, mm, k, ink, spec=spec)
    return im


def strip(w, h, kind, k=6):
    """Upper face of a socket: the slot with a row of contact openings either side, keys across."""
    bg, hole = {
        "dimm": ((34, 38, 44), (12, 13, 16)),
        "pci": ((228, 219, 194), (96, 82, 58)),
        "agp": ((76, 50, 40), (24, 14, 10)),
    }[kind]
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    a, b = (3.4, w - 3.4)
    d.rectangle((a * k, (h / 2 - 1.0) * k, b * k, (h / 2 + 1.0) * k), fill=hole)
    x = a + 0.6
    while x < b - 0.6:
        for s in (-1, 1):
            c = h / 2 + s * h * 0.29
            d.rectangle(
                (x * k, (c - 0.62) * k, (x + 0.62) * k, (c + 0.62) * k), fill=hole if kind != "agp" else (120, 96, 60)
            )
            if kind != "agp":
                d.point((round((x + 0.3) * k), round(c * k)), fill=(206, 176, 104))
        x += 1.27
    for q in {"dimm": (0.265, 0.545), "pci": (0.37, 0.62), "agp": (0.37, 0.66)}[kind]:
        d.rectangle(((w * q - 1.2) * k, 0.3 * k, (w * q + 1.2) * k, (h - 0.3) * k), fill=bg)
    return im


def barcode(d, x, y, w, h, rng, k, ink=(24, 24, 26)):
    q = x
    while q < x + w - 0.6:
        t = rng.choice((0.25, 0.25, 0.5, 0.75))
        d.rectangle((q * k, y * k, (q + t) * k, (y + h) * k), fill=ink)
        q += t + rng.choice((0.25, 0.35, 0.6))


def card_back(k=4.8):
    """Solder side of the ATI Rage 128 Pro as in the frame of the board; the bracket is on the right."""
    y0, y1, x0, x1 = lay.CARD
    w, h = y1 - y0, x1 - x0
    base = (54, 112, 78)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(12)
    for _ in range(170):
        x, y, ln, s = rng.uniform(2, w), rng.uniform(3, h), rng.uniform(5, 24), rng.choice((-1, 1))
        d.line(
            [(x * k, y * k), ((x + ln) * k, y * k), ((x + ln + 4) * k, (y + 4 * s) * k)],
            fill=_mix(base, (92, 150, 112), rng.random()),
            width=1,
        )
    for _ in range(420):
        x, y = rng.uniform(2, w - 2) * k, rng.uniform(3, h - 2) * k
        d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(150, 176, 140))
    d.rectangle((0, 0, w * k, 0.9 * k), fill=(150, 150, 112))
    d.rectangle((0.4 * k, 1.2 * k, 8 * k, 8.4 * k), fill=(158, 166, 156))
    d.ellipse((2.4 * k, 2.6 * k, 6.4 * k, 6.6 * k), fill=(20, 22, 22))
    ink = (226, 236, 224)
    d.rectangle((9 * k, 13 * k, 13.4 * k, 32 * k), outline=ink, width=2)
    _t(im, "N625", 11.2 * k, 19 * k, 2.2, k, ink, 90, BOLD)
    d.rectangle((41 * k, 3.6 * k, 97 * k, 17.6 * k), outline=ink, width=2)
    for i, (s, mm) in enumerate((("DECLARATION OF CONFORMITY", 1.5), ("WE, THE RESPONSIBLE PARTY, ATI RESEARCH INC.", 0.95), ("DECLARE THAT THE PRODUCT IS IN CONFORMITY WITH PART 15 OF", 0.95),
                                 ("THE FCC RULES. OPERATION OF THIS PRODUCT IS SUBJECT TO", 0.95), ("THE FOLLOWING TWO CONDITIONS: (1) THIS DEVICE MAY NOT CAUSE", 0.95), ("HARMFUL INTERFERENCE, AND (2) THIS DEVICE MUST ACCEPT ANY", 0.95),
                                 ("INTERFERENCE RECEIVED", 0.95))):  # fmt: skip
        _t(im, s, 69 * k, (5.4 + 1.75 * i) * k, mm, k, ink, squeeze=0.92)
    d.rectangle((27 * k, 25.5 * k, 77 * k, 31 * k), fill=(236, 236, 230))
    barcode(d, 30, 26.2, 44, 3.2, rng, k)
    d.rectangle((99 * k, 10 * k, 124 * k, 48 * k), fill=(238, 238, 232))
    for x in (102, 112.5):
        for i in range(46):
            if rng.random() < 0.62:
                d.rectangle((x * k, (13 + 0.68 * i) * k, (x + 5.4) * k, (13.4 + 0.68 * i) * k), fill=(26, 26, 28))
    d.rectangle((92 * k, 29 * k, 98 * k, 54 * k), outline=ink, width=2)
    _t(im, "FC", 95 * k, 50 * k, 2.4, k, ink, 90, BOLD)
    _t(im, "TESTED TO COMPLY", 94 * k, 38 * k, 0.9, k, ink, 90)
    _t(im, "WITH FCC STANDARDS", 96 * k, 38 * k, 0.9, k, ink, 90)
    d.ellipse((117 * k, 50 * k, 146 * k, 59 * k), outline=ink, width=3)
    d.ellipse((120 * k, 51.4 * k, 139 * k, 57.6 * k), fill=ink)
    _t(im, "rage", 129 * k, 54.4 * k, 2.9, k, base, 0, "Nimbus Sans:bold:italic")
    _t(im, "128 PRO", 133 * k, 60.9 * k, 2.0, k, ink, 0, "Nimbus Sans:bold:italic")
    _t(im, "ATI", 142.4 * k, 53.4 * k, 2.4, k, ink, 0, "Nimbus Sans:bold:italic")
    for x, y, r in ((139, 12, 2.0), (139, 30, 2.0), (144, 38, 0.8), (144, 56, 0.8)):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(196, 200, 194))
    _small(d, rng, lambda a, b: (a * k, b * k), k, 124, 138, 14, 38, 34)
    _small(d, rng, lambda a, b: (a * k, b * k), k, 20, 88, 20, 24, 20)
    return im


def card_front(k=4.0):
    y0, y1, x0, x1 = lay.CARD
    w, h = y1 - y0, x1 - x0
    base = (54, 108, 78)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(21)
    for _ in range(260):
        x, y, ln, s = rng.uniform(2, w), rng.uniform(3, h), rng.uniform(5, 24), rng.choice((-1, 1))
        d.line(
            [(x * k, y * k), ((x + ln) * k, y * k), ((x + ln + 4) * k, (y + 4 * s) * k)],
            fill=_mix(base, (92, 150, 112), rng.random()),
            width=1,
        )
    _small(d, rng, lambda a, b: (a * k, b * k), k, 8, 140, 6, 80, 150)
    return im


def label(w, h, k, lines, bg=(238, 238, 234), ink=(38, 38, 42), extra=None, r=0.0):
    im = Image.new("RGB", (round(w * k), round(h * k)), COLOURS["psu"] if r else bg)
    d = ImageDraw.Draw(im)
    if r:
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r * k, fill=bg)
    if extra:
        extra(im, d, k)
    for s, x, y, mm, *o in lines:
        _t(im, s, x * k, y * k, mm, k, ink, spec=o[0] if o else SANS, left=True)
    return im


def psu_label():
    def draw(im, d, k):
        rng = random.Random(3)
        d.rectangle((0, 0, 100 * k, 9 * k), fill=(240, 240, 238))
        barcode(d, 7, 1, 46, 5.4, rng, k)
        d.rectangle((60 * k, 0, 88 * k, 9 * k), fill=(214, 196, 28))
        d.polygon([(66 * k, 7.6 * k), (74 * k, 7.6 * k), (70 * k, 0.9 * k)], fill=(60, 40, 14))
        d.ellipse((77 * k, 1 * k, 84 * k, 8 * k), outline=(60, 40, 14), width=4)
        d.rectangle((6 * k, 12 * k, 27 * k, 21.6 * k), outline=(60, 62, 66), width=3)
        d.rectangle((16.4 * k, 12 * k, 27 * k, 21.6 * k), fill=(60, 62, 66))
        for x, y, s in ((13, 60, "HIPOT"), (13, 72.6, "OK")):
            d.ellipse(((x - 6.2) * k, (y - 5.2) * k, (x + 6.2) * k, (y + 5.2) * k), outline=(70, 70, 74), width=2)
            _t(im, s, x * k, y * k, 1.9, k, (60, 60, 64))
        _t(im, "Bel", 21.8 * k, 17 * k, 4.0, k, (240, 240, 240), spec=BOLD)

    rows = [("Ac", 7.4, 16.4, 4.0, BOLD), ("API-9841-291", 3.6, 26.4, 2.0), ("REV: B", 38, 33.4, 1.9), ("AC INPUT:", 3.6, 37.4, 1.9), ("100-120V~, 47-63Hz  10.0A", 11, 42, 1.9),
            ("200-240V~, 47-63Hz   5.0A", 11, 46.2, 1.9), ("DC OUTPUT:", 3.6, 50.8, 1.9), ("cURus", 38, 16, 3.4, BOLD), ("LEVEL 3", 40, 22, 1.6), ("MADE IN CHINA", 28, 82, 2.0)]  # fmt: skip
    for i, (v, a) in enumerate(
        (("+ 5.0V", "20.0A"), ("+ 3.3V", "24.0A"), ("+12.0V", "8.0A"), ("-12.0V", "0.25A"), ("+28.0VS", "4.04A"))
    ):
        rows += [(v, 22, 55.6 + 4.6 * i, 1.9), (a, 46, 55.6 + 4.6 * i, 1.9)]
    return label(70, 86, 5.2, rows, extra=draw)


def drive_label(k=6.0):
    """Four white discs with the shut-down advice in seven languages."""
    im = Image.new("RGB", (round(92 * k), round(31 * k)), COLOURS["cage"])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 15.4 * k, fill=(214, 217, 219))
    d.rounded_rectangle((0.5 * k, 0.5 * k, im.width - 0.5 * k, im.height - 0.5 * k), 15 * k, fill=(232, 233, 232))
    say = [["Follow proper", "shutdown procedure", "when computer", "is open."], ["Eteignez", "l'ordinateur selon la", "proc\u00e9dure correcte.", "", "Schalten Sie den", "Computer aus, wenn", "das Geh\u00e4use", "ge\u00f6ffnet ist."],
           ["Seguire la procedura", "di spegnimento", "appropriata quando il", "computer \u00e8 aperto.", "", "F\u00f6lj anvisningarna", "f\u00f6r avst\u00e4ngning n\u00e4r", "datorn \u00e4r \u00f6ppen."],
           ["Siga el proced-", "imiento adecuado para", "apagar el ordenador."]]  # fmt: skip
    for i, rows in enumerate(say):
        x = 13.2 + 21.8 * i
        d.ellipse(((x - 11) * k, 4.6 * k, (x + 11) * k, 26.6 * k), fill=(243, 243, 240))
        for j, s in enumerate(rows):
            if s:
                _t(
                    im,
                    s,
                    x * k,
                    (15.6 + (j - (len(rows) - 1) / 2) * 2.0) * k,
                    1.15,
                    k,
                    (70, 72, 76),
                    spec="Nimbus Sans Narrow",
                )
    return im


def door_label(k=4.6):
    """Oval label on the door's plastic sheet: CLASS 1 LASER PRODUCT, agency marks, small print."""
    im = Image.new("RGB", (round(40 * k), round(118 * k)), (201, 206, 208))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 19.6 * k, fill=(214, 217, 222))
    for i in range(19):  # pale blue waves along its length, clipped by the oval
        x, r = 1.6 + 2.05 * i, 19.0
        e = 118 / 2 - 20 + math.sqrt(max(0.0, r * r - (x - 20) ** 2)) - 1
        ys = [59 - e + 2 * e * j / 60 for j in range(61)]
        d.line([((x + 0.75 * math.sin(y * 0.42 + i * 0.35)) * k, y * k) for y in ys], fill=(158, 178, 212), width=4)
    d.rounded_rectangle((6 * k, 12 * k, 34 * k, 50 * k), 4 * k, outline=(62, 54, 60), width=round(1.8 * k))
    _t(im, "CLASS 1 LASER PRODUCT", 20 * k, 31 * k, 1.9, k, (60, 60, 66), -90)
    _t(im, "CE", 24 * k, 58 * k, 3.4, k, (50, 50, 56), -90, BOLD)
    _t(im, "VCI", 24 * k, 69 * k, 2.6, k, (50, 50, 56), -90, BOLD)
    _t(im, "C", 24 * k, 80 * k, 4.0, k, (50, 50, 56), -90, BOLD)
    for i in range(6):
        _t(
            im,
            "This device complies with Part 15 of the FCC rules.",
            (8.4 + 1.9 * i) * k,
            80 * k,
            0.95,
            k,
            (96, 98, 106),
            -90,
            squeeze=0.95,
        )
    return im


def tab(k=7):
    im = Image.new("RGB", (round(34 * k), round(22 * k)), (232, 226, 206))
    _t(im, "FOXCONN", 17 * k, 13 * k, 3.6, k, (24, 24, 26), spec=BOLD)
    _t(im, "080-0003-192", 17 * k, 6.4 * k, 2.0, k, (44, 44, 48))
    return im


def disk_label(k=5.0):
    def draw(im, d, kk):
        rng = random.Random(9)
        d.rectangle((0, 0, 80 * kk, 12 * kk), fill=(28, 74, 60))
        barcode(d, 6, 46, 50, 5, rng, kk)
        d.rectangle((3 * kk, 15 * kk, 77 * kk, 42 * kk), outline=(90, 92, 96), width=2)

    im = label(
        80,
        56,
        k,
        [
            ("20.0 GB", 6, 20, 3.2, BOLD),
            ("Cylinders 16383   Heads 16   Sectors 63", 6, 26.4, 1.5),
            ("5 V 0.60 A    12 V 0.90 A", 6, 30.4, 1.5),
            ("Master / Slave / Cable select: see jumpers", 6, 34.4, 1.5),
        ],
        extra=draw,
    )
    _t(im, "Ultra ATA/66 hard disk drive", 40 * k, 6 * k, 3.0, k, (236, 240, 236), spec=BOLD)
    return im


def fan_label(k=6):
    im = Image.new("RGB", (round(42 * k),) * 2, COLOURS["fanhub"])
    d = ImageDraw.Draw(im)
    d.ellipse((1 * k, 1 * k, 41 * k, 41 * k), fill=(170, 200, 214))
    d.pieslice((1 * k, 1 * k, 41 * k, 41 * k), 100, 180, fill=(232, 236, 236))
    _t(im, "NMB", 21 * k, 33 * k, 4.4, k, (40, 140, 190), spec=BOLD)
    _t(im, "DC BRUSHLESS MOTOR", 21 * k, 10.4 * k, 1.7, k, (50, 56, 62))
    _t(im, "MODEL 4715   12V", 21 * k, 28 * k, 1.8, k, (50, 56, 62))
    return im


def holes(w, h, k, pitch, r, bg, ink=(20, 21, 23)):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    j, y = 0, pitch * 0.6
    while y < h - r:
        x = pitch * (0.6 if j % 2 else 1.1)
        while x < w - r:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=ink)
            x += pitch
        y += pitch * 0.87
        j += 1
    return im


def bezel(k=6.0):
    """Front of the DVD-ROM drive: tray, logos, headphone jack, volume wheel, lamp and eject button."""
    w, h = 146, 41
    im = Image.new("RGB", (round(w * k), round(h * k)), (206, 201, 182))
    d = ImageDraw.Draw(im)
    lo, hi, dark = (150, 145, 126), (224, 220, 204), (54, 52, 46)

    def box(x0, y0, x1, y1, fill, r=0.8):
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=fill)

    box(3, 3, 140.6, 24.4, dark)
    box(3.6, 4.2, 139.4, 24.0, (212, 207, 189))
    d.line((3.6 * k, 4.6 * k, 139.4 * k, 4.6 * k), fill=hi, width=2)
    _t(im, "DVD", 70 * k, 12.4 * k, 4.0, k, lo, spec="Nimbus Sans:bold:italic", squeeze=1.25)
    d.ellipse((63 * k, 16 * k, 77 * k, 19 * k), outline=lo, width=3)
    _t(im, "disc", 122 * k, 15.4 * k, 4.6, k, lo, spec=BOLD)
    _t(im, "COMPACT", 124 * k, 10.4 * k, 1.5, k, lo, spec=BOLD)
    _t(im, "PHONES", 16 * k, 27 * k, 1.4, k, lo)
    d.ellipse((13 * k, 29.4 * k, 19 * k, 35.4 * k), fill=dark)
    d.ellipse((14.4 * k, 30.8 * k, 17.6 * k, 34 * k), fill=(12, 12, 12))
    box(28, 29, 41, 36, (180, 175, 156))
    box(30, 30, 39.4, 35, (122, 121, 114), 1.6)
    _t(im, "BUSY", 92 * k, 28 * k, 1.4, k, lo)
    d.ellipse((90.8 * k, 30.8 * k, 93.2 * k, 33.2 * k), fill=dark)
    d.ellipse((109 * k, 27.4 * k, 110.8 * k, 29.2 * k), fill=dark)
    box(106, 30.4, 130, 37.6, lo)
    box(106.6, 30.9, 129.4, 37.0, (214, 209, 191))
    d.polygon([(118 * k, 32 * k), (115.4 * k, 34.4 * k), (120.6 * k, 34.4 * k)], outline=lo)
    d.line((115.4 * k, 35.4 * k, 120.6 * k, 35.4 * k), fill=lo, width=2)
    return im


def atlas(a):
    at = art.Atlas(2048, 2624, (*COLOURS["steelgrey"], 255))
    rects, uv, queue = {}, {}, {}
    put = queue.__setitem__

    put("board", board())
    put("cardback", card_back())
    put("back", board(True))
    put("cardfront", card_front())
    put("bezel", bezel())
    put("dimm", strip(140, 7.6, "dimm"))
    put("pci", strip(128, 9.0, "pci"))
    put("agp", strip(74, 9.0, "agp", 7))
    put("psu", psu_label())
    put("disk", disk_label())
    put("drive", drive_label())
    put("doorlabel", door_label())
    put("fanlabel", fan_label())
    put("tab", tab())
    put("emi", holes(150, 40, 3.4, 9.2, 2.9, COLOURS["emi"]))
    put("ti", chip(14, 14, [("TI", 3.4, 4.0, 1.8), ("PCI bridge", 8, 7.4, 1.1)]))
    put("phy", chip(10, 10, [("BROADCOM", 5, 4, 1.1), ("BCM5400", 5, 6.4, 1.1)], bg=(44, 42, 66)))
    put("lucent", chip(10, 10, [("LUCENT", 5, 3.4, 1.4), ("FW802", 5, 5.8, 1.2)], bg=(42, 38, 50), ink=(206, 206, 208)))
    put("flash", chip(10, 18.6, [("AMD", 5, 6, 1.4)], bg=(40, 36, 36)))
    mag = chip(
        19,
        10.5,
        [("824-00053", 9.5, 4.4, 1.9), ("0028 CN1", 9.5, 7.6, 1.6)],
        bg=(56, 60, 82),
        ink=(196, 200, 204),
        dot=False,
    )
    put("mag", mag.rotate(-90, expand=True))
    put(
        "coil",
        chip(
            13,
            12,
            [("831-00045", 6.5, 7, 1.6), ("0031 CN2", 6.8, 9.6, 1.3)],
            bg=(46, 44, 44),
            ink=(196, 194, 188),
            dot=False,
        ),
    )
    put(
        "sdram",
        chip(10.2, 22.2, [("PC100", 5, 9, 1.3), ("8M x 8", 5, 12, 1.2)], bg=(46, 44, 46), ink=(120, 118, 120)).rotate(
            90, expand=True
        ),
    )
    put(
        "cpu",
        chip(
            25,
            25,
            [("XPC7400RX", 12.5, 3.2, 1.7), ("PowerPC", 12.5, 22, 1.6)],
            bg=(134, 104, 84),
            ink=(226, 222, 212),
            dot=False,
        ),
    )
    put("sram", chip(14, 20, [("SRAM", 7, 8, 1.6)]))
    put(
        "rage",
        chip(27, 27, [("ATI", 13.5, 9, 4.0), ("RAGE 128 PRO", 13.5, 15, 2.0)], 6, bg=(38, 38, 42), ink=(200, 200, 204)),
    )
    put(
        "agere",
        label(
            24,
            12,
            9,
            [("56K V.90", 2, 8.6, 1.4)],
            extra=lambda im, d, k: barcode(d, 2, 1.6, 19, 4.4, random.Random(4), k),
        ),
    )
    put(
        "modembox",
        label(
            28,
            11,
            9,
            [
                ("EE  88-M011-0", 9, 3.2, 1.7),
                ("TEL  approved for connection", 9, 6, 1.0),
                ("to telephone lines", 9, 8, 1.0),
            ],
        ),
    )
    sp = Image.new("RGB", (140, 140), (196, 198, 194))
    ImageDraw.Draw(sp).ellipse((2, 2, 138, 138), fill=(190, 176, 158))
    for s, y in (("REGAL", 42), ("8\u03a9 2W", 72), ("P.R.O.I.", 100)):
        _t(sp, s, 70, y, 2.6, 7, (60, 40, 44), spec=BOLD)
    put("regal", sp)
    bt = chip(
        28, 14, [("3.6 V", 9, 7, 2.6), ("LITHIUM", 20, 7, 1.5)], bg=COLOURS["batt"], ink=(238, 242, 244), dot=False
    )
    put("battery", bt)
    for n, s, v in (("can330", "330", "16V"), ("can220", "220", "16V"), ("can33", "33", "35V")):
        c = Image.new("RGB", (100, 100), COLOURS["can"])
        ImageDraw.Draw(c).chord((0, 0, 100, 100), 20, 160, fill=(70, 72, 118))
        _t(c, s, 50, 30, 2.4, 9, (50, 50, 54), spec=BOLD)
        _t(c, v, 50, 56, 2.2, 9, (50, 50, 54), spec=BOLD)
        put(n, c)
    rb = Image.new("RGB", (16, 240), COLOURS["ribbon"])
    dr = ImageDraw.Draw(rb)
    for i in range(80):
        dr.line((0, i * 3, 16, i * 3), fill=(146, 142, 136))
    dr.rectangle((0, 0, 16, 5), fill=COLOURS["ribred"])
    put("ribbon", rb)
    kp = Image.new("RGB", (11 * 12, 5 * 12), COLOURS["plug"])
    dk = ImageDraw.Draw(kp)
    for i in range(11):
        for j in range(2):
            dk.rounded_rectangle((i * 12 + 2, j * 30 + 4, i * 12 + 9, j * 30 + 24), 2, fill=(150, 144, 124))
    put("powerplug", kp)
    for n, im in sorted(
        queue.items(), key=lambda q: -q[1].height
    ):  # tall ones first, or the shelves waste half the sheet
        rects[n] = [at.add(im.convert("RGBA")), im.width / im.height]
    for n, c in COLOURS.items():
        r = at.add(Image.new("RGBA", (12, 12), (*c, 255)))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    low = at.y + at.shelf + at.pad
    if math.ceil(low / 256) * 256 < at.im.height:
        print("[hq] g4 inside atlas uses", low, "of", at.im.height)
    at.im.convert("RGB").save(f"{a}/g4_inside.png")
    return {"inside": {"rects": rects, "uv": uv}}
