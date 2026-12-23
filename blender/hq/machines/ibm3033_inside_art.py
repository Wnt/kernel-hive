"""Drawn labels, boards, cloth and plating inside the IBM 3278 (art stage, no Blender).

Places come from ibm3033_layout.py; photos were only looked at.  `ibm3033_inside.png`: labels, chip tops and flat colours
for bits.Kit; `ibm3033_boards.png`: the circuit boards; `ibm3033_gilt.png`: yellow-chromated steel; `ibm3033_zinc.png`:
bright zinc; `ibm3033_cloth.png`: the coating on the picture tube.  Serial numbers are left out.
"""

import math
import random

import art
import inside_art as ia
from inside_art import PAD, Board, grey_text, lines, mix, pack, sheet
from machines import ibm3033_layout as lay

YELLOW, INK = (236, 200, 44), (28, 26, 24)
EXTRA = {
    "bluecap": (40, 84, 176), "teal": (72, 160, 170), "diode": (196, 92, 58), "nylon": (220, 214, 194), "ivory": (226, 220, 200),
    "anode": (84, 56, 46), "flat": (222, 176, 32), "flat2": (192, 146, 24), "flatedge": (206, 92, 40), "topconn": (232, 184, 34), "gilt": (190, 170, 104),
    "castgrey": (142, 144, 142), "brown": (126, 50, 36), "redwire": (190, 44, 40), "slot": (14, 14, 15), "epoxy": (172, 156, 92),
    "tan": (166, 146, 112), "braid": (148, 150, 148), "fuse": (196, 200, 196), "worange": (222, 108, 40), "wwhite": (226, 222, 210), "wbrown": (104, 62, 40),
    "ferro": (38, 38, 40), "alu": (166, 168, 168), "zincflat": (188, 194, 198), "pinkcoat": (92, 44, 48),
}  # fmt: skip


def waves(size, n, seed, k):
    """A soft field that repeats: size x size values around 0."""
    r = random.Random(seed)
    w = [(r.randint(-k, k), r.randint(-k, k), r.uniform(0, 6.3), r.uniform(0.4, 1)) for _ in range(n)]
    q = 2 * math.pi / size
    return [
        sum(a * math.sin((i * x + j * y) * q + p) for i, j, p, a in w) / n * 2 for y in range(size) for x in range(size)
    ]


def gilt(path):
    """Yellow chromate: gold that drifts to green and pink."""
    s, t = waves(128, 7, 5, 3), waves(128, 7, 9, 4)
    px = []
    for a, b in zip(s, t, strict=True):
        c = mix((190, 170, 112), (138, 166, 104) if a > 0 else (182, 132, 116), min(1, abs(a)) * 0.62)
        px.append(mix(c, (212, 190, 128) if b > 0 else (142, 122, 78), min(1, abs(b)) * 0.4))
    im = art.Image.new("RGB", (128, 128))
    im.putdata(px)
    im.resize((512, 512), art.Image.BICUBIC).save(path)


def cloth(path):
    """Woven black coating: a fine grid with worn grey spots."""
    n, r = 256, random.Random(4)
    s = waves(n, 9, 3, 5)
    px = []
    for y in range(n):
        for x in range(n):
            v = 52 + (9 if (x // 2 + y // 2) % 2 else -7) + 3 * s[y * n + x] + r.uniform(-6, 6)
            px.append((round(v), round(v), round(v + 1)))
    im = art.Image.new("RGB", (n, n))
    im.putdata(px)
    im.save(path)


# --- labels ----------------------------------------------------------------------------


def label(w, h, rows, bg=YELLOW, ink=INK, k=12, px=0.0, x=0.06, y=0.1, spec="Helvetica:bold", step=1.3):
    im, _ = sheet(w, h, k, bg)
    px = px or h * k * 0.8 / (len(rows) * step)
    lines(im, w * k * x, h * k * y, rows, px, ink, w * k * (1 - 2 * x), step, spec)
    return im


def danger(w, h, small, k=14):
    """Black DANGER bar over a yellow field."""
    im, d = sheet(w, h, k, YELLOW)
    d.rectangle((w * k * 0.05, h * k * 0.1, w * k * 0.95, h * k * 0.52), fill=INK)
    t = ia.tight("DANGER", h * k * 0.42, YELLOW, "Helvetica:bold", w * k * 0.84)
    im.paste(t, (round(w * k * 0.08), round(h * k * 0.12)), t)
    lines(im, w * k * 0.08, h * k * 0.6, [small], h * k * 0.28, INK, w * k * 0.84, spec="Helvetica:bold")
    return im


def line_voltage():
    im, d = sheet(50, 48, 13, YELLOW)
    c = im.width
    y = 14
    for s, px in (("LINE VOLTAGE PRESENT", 32), ("WITHIN ENCLOSURE WITH", 32), ("MACHINE POWER OFF", 32)):
        t = ia.tight(s, px, INK, "Helvetica:bold", c * 0.8)
        im.paste(t, (round((c - t.width) / 2), y), t)
        y += 40
    d.rectangle((c * 0.12, y + 4, c * 0.88, y + 82), fill=INK)
    t = ia.tight("DANGER", 74, YELLOW, "Helvetica:bold")
    im.paste(t, (round((c - t.width) / 2), y + 4), t)
    y += 98
    for s in ("TENSION DE SECTEUR", "A L'INTERIEUR, MEME", "QUAND LA MACHINE", "EST HORS TENSION"):
        t = ia.tight(s, 30, INK, "Helvetica:bold", c * 0.8)
        im.paste(t, (round((c - t.width) / 2), y), t)
        y += 40
    d.polygon(
        [
            (c * 0.08, y + 70),
            (c * 0.2, y + 10),
            (c * 0.92, y + 10),
            (c * 0.84, y + 70),
            (c * 0.92, y + 130),
            (c * 0.2, y + 130),
        ],
        outline=INK,
        width=5,
    )
    for s in ("CAPACITOR", "550 VOLTS", "CONDENSATEUR"):
        t = ia.tight(s, 28, INK, "Helvetica:bold", c * 0.55)
        im.paste(t, (round((c * 1.04 - t.width) / 2), y + 18), t)
        y += 36
    return im


def tube_label():
    """Notice on the bulb; the number of the tube is left out."""
    im, d = sheet(90, 24, 11, (232, 226, 196))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=YELLOW, width=14)
    lines(im, 170, 22, ["WARNING:"], 34, INK, spec="Helvetica:bold")
    grey_text(d, 30, 78, 480, 7, 16, INK, 3)
    lines(im, 560, 26, ["Philips ECG, Inc."], 34, INK, spec="Helvetica:bold")
    lines(im, 540, 86, ["TYPE 15SC5819P0ZF"], 30, INK)
    grey_text(d, 540, 190, 400, 2, 20, INK, 8)
    return im


def notice(w, h, rows, seed, k=9):
    im, d = sheet(w, h, k, (222, 216, 196))
    if rows:
        lines(
            im,
            0.05 * w * k,
            0.1 * h * k,
            rows,
            h * k * 0.8 / (len(rows) * 1.32),
            INK,
            w * k * 0.9,
            1.32,
            "Helvetica:bold",
        )
    else:
        grey_text(d, 0.05 * w * k, 0.16 * h * k, w * k * 0.9, round(h * k / 32), 21, INK, seed)
    return im


def hazard():
    im, _ = sheet(24, 128, 6, YELLOW)
    t = art.Image.new("RGB", (im.height, im.width), YELLOW)
    lines(
        t,
        18,
        12,
        [
            "HAZARDOUS AREA TRAINED SERVICE PERSONNEL ONLY",
            "ZONE DANGEREUSE RESERVEE AU PERSONNEL",
            "GEFAHRLICHER BEREICH NUR FUR FACHPERSONAL",
        ],
        28,
        INK,
        t.width - 52,
        1.4,
        "Helvetica:bold",
    )
    return t.rotate(90, expand=True)


def maker_plate(dark):
    bg, ink = ((34, 34, 34), (196, 178, 120)) if dark else ((150, 154, 158), (40, 42, 44))
    im, d = sheet(20, 52, 11, bg)
    t = art.Image.new("RGB", (im.height, im.width), bg)
    e = art.ImageDraw.Draw(t)
    x = 20
    for w_ in (22, 44, 60):  # eight-bar letters, simplified to their blocks of stripes
        for i in range(8):
            e.rectangle((x, 34 + i * 17, x + w_, 34 + i * 17 + 10), fill=ink)
        x += w_ + 12
    grey_text(e, 210, 40, t.width - 230, 5, 20, ink, 6 if dark else 7)
    return t.rotate(90, expand=True)


# --- moulded parts ------------------------------------------------------------------------


def edge24(rows=12, k=14):
    """Face of a card's top connector: two rows of square holes."""
    im, d = sheet(8, 45, k, (40, 40, 42))
    for i in range(rows):
        for s in (-1, 1):
            x, y = (4 + s * 1.7) * k, (45 / rows * (i + 0.5)) * k
            d.rectangle((x - 9, y - 11, x + 9, y + 11), fill=(10, 10, 11), outline=(70, 70, 72))
    return im


def card_face(k=4):
    """Black punched cover of a logic card."""
    im, d = sheet(92, 212, k, (40, 40, 42))
    y = 5.0
    while y < 207:
        x = 5.0
        while x < 87:
            if not (abs(y - 106) < 4 or abs(x - 46) < 1.5):
                d.rectangle((x * k, y * k, (x + 2.7) * k, (y + 2.7) * k), fill=(13, 13, 14))
            x += 4.4
        y += 4.4
    return im


def segments(k=4):
    """Inner side of the gate: black stiffeners over the pins of the board, four rows by eight places."""
    im, d = sheet(122, 212, k, (30, 30, 32))
    r = random.Random(8)
    for c in range(7):
        x = 2 + c * 17
        d.rectangle((x * k, 3 * k, (x + 13) * k, 209 * k), fill=(20, 20, 21), outline=(58, 58, 60), width=3)
        for q in range(4):
            y0 = 6 + q * 51
            for i in range(17):
                for j in range(4):
                    a, b = (x + 2.2 + j * 2.9) * k, (y0 + 2 + i * 2.75) * k
                    lit = r.random() < (0.3 if c > 2 else 0.08)
                    d.rectangle((a - 3, b - 3, a + 3, b + 3), fill=(150, 132, 84) if lit else (48, 48, 50))
    return im


def perf(k=6):
    """Punched field in the lower frame: gold with dark holes in a staggered pattern."""
    im, d = sheet(96, 62, k, (176, 158, 98))
    y, odd = 2.0, 0
    while y < 61:
        x = 2.0 + odd * 1.9
        while x < 95:
            d.ellipse((x * k - 1.2 * k, y * k - 1.2 * k, x * k + 1.2 * k, y * k + 1.2 * k), fill=(22, 20, 14))
            x += 3.8
        y, odd = y + 3.3, 1 - odd
    return im


def capacitor(name, w, col, ink, rows):
    im, _ = sheet(w, 40, 5, col)
    lines(im, 25, 38, rows, 21, ink, w * 5 * 0.7)
    return name, im


def chip_top(rows, w=20.6, h=6.2, k=14):
    """Chip read along its pins, turned for Kit.dip."""
    im, d = sheet(w, h, k, (36, 36, 38))
    for i, s in enumerate(rows):
        t = ia.tight(s, h * k * 0.4, (206, 206, 200), "Helvetica:bold", w * k * 0.72)
        im.paste(t, (round(w * k * 0.14), round(h * k * (0.08 + 0.46 * i))), t)
    d.ellipse((8, h * k - 26, 26, h * k - 8), fill=(150, 150, 146))
    return im.rotate(90, expand=True)


# --- boards ----------------------------------------------------------------------------------


def hv_board():
    """Control board of the high-voltage unit, from the square-on photo: straw epoxy, few copper tracks."""
    k = 14
    b = Board(lay.HVW, lay.HVH, (102, 86, 58), lambda x, y: (x * k, y * k), 3, (184, 104, 52), k)
    cu = (184, 108, 58)
    r = random.Random(6)
    for x, y0, y1 in ((2.2, 10, 45), (4.6, 12, 30), (8.8, 28, 60), (14, 20, 46), (19, 14, 40), (24.5, 30, 52), (28.6, 5, 30), (31, 26, 44),
                      (36, 5, 22), (46.6, 30, 58), (52, 38, 62), (58, 36, 50), (63, 22, 60), (66, 10, 68)):  # fmt: skip
        b.d.line((x * k, y0 * k, x * k, y1 * k), fill=cu, width=7)
        b.d.line((x * k, y1 * k, (x + r.choice((-5, 5, 8))) * k, y1 * k), fill=cu, width=7)
    for x, y, span, *_ in lay.HV_AXIAL:
        for s in (-1, 1):
            b.dot(x + s * span / 2, y, 0.95, PAD)
    for x, y, *_ in lay.HV_DIP:
        for i in range(8):
            for s in (-1, 1):
                b.rect(x + (i - 3.5) * 2.54, y + s * 3.9, 1.5, 1.7, fill=PAD)
    for i in range(22):
        b.rect(69, 10.5 + i * 2.54, 1.3, 1.5, fill=PAD)
    b.word(3.6, 1.8, "J1", 2.2, 0, cu)
    b.word(39.5, 28, "45E", 2.4, 0, cu)
    b.word(1.2, 48, "F  4402218 - 00", 1.7, 90, cu)
    b.word(25, 69.4, "J2", 2.0, 0, cu)
    b.dot(35.4, 36, 3.2, (40, 38, 30))
    return b.im


def lv_board():
    """Front of the low-voltage board after fig. 4-11: lettering and outlines are the figure's, tracks are plain."""
    k = 8
    b = Board(lay.LVW, lay.LVH, (150, 136, 84), lambda x, y: (x * k, y * k), 11, (188, 120, 62), k)
    b.fabric(46, dots=0.0)
    ink = (236, 230, 206)
    b.word(98, 3.5, "01D - PS1 Top", 3.2, 0, ink)
    for x, y, s in lay.LV_PLUG:
        b.rect(x, y, 19, 15.5, outline=ink, width=3)
        b.word(x - 12.5, y - 5, s, 2.4, 0, ink)
    for x, y, s in lay.LV_FUSE:
        b.rect(x, y, 6.6, 26, outline=ink, width=3)
        b.word(x, y + 15.5, s, 2.6, 0, ink)
    for x, y, s in lay.LV_TAB:
        b.word(x + 6, y, s, 2.2, 0, ink)
    for x, y, r, _, s, _ in lay.LV_CAN:
        b.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=ink, width=3)
        b.word(x, y - r * 0.45, s, 2.8, 0, ink)
        for q in (-1, 1):
            b.dot(x + q * r * 0.45, y + 2, 3.0, PAD, (90, 88, 80))
    return b.im


def open_art(a):
    gilt(f"{a}/ibm3033_gilt.png")
    ia.zinc(f"{a}/ibm3033_zinc.png")
    cloth(f"{a}/ibm3033_cloth.png")
    pics = [
        ("danger_t", danger(38, 13, "TEMPERATURE")), ("danger_hv", danger(44, 15, "18000 V")), ("linevolt", line_voltage()), ("tube", tube_label()),
        ("tubesmall", label(24, 16, ["EIA 312"], px=60)), ("hazard", hazard()), ("plate_dark", maker_plate(True)), ("plate_grey", maker_plate(False)),
        ("xray", notice(118, 22, ["CETTE LAMPE PEUT COMPORTER UNE PROTECTION CONTRE LES RAYONS-X", "ET L'IMPLOSION. TOUTEFOIS, MANIPULEE SANS PRECAUTION,", "ELLE PEUT CAUSER DES BLESSURES.", "NE REMPLACER QUE PAR UNE LAMPE DE MEME TYPE."], 1)),
        ("implosion", notice(68, 20, ["CE TUBE CATHODIQUE EST PROTEGE", "CONTRE L'IMPLOSION. PAR MESURE", "DE SECURITE, NE REMPLACER QUE", "PAR UN TUBE PORTANT LE MEME", "NUMERO DE TYPE."], 2)),
        ("mfg_hv", label(24, 13, ["MFG LOC YU", "4402217"], (224, 218, 198))), ("mfg_gate", label(32, 13, ["MFG LOC YU", "1743395"], (218, 212, 190))),
        ("apco", label(33, 13, ["APCO", "1743041"], (222, 168, 40))), ("f3g3", label(6.4, 26, ["F", "3", "G", "3"], (234, 232, 224), k=20)),
        ("p3", label(17, 11, ["P3"], (126, 50, 36), x=0.3)), ("ferrotext", label(60, 17, ["788977A", "ADC"], (38, 38, 40), (190, 190, 186), 9)),
        ("hipot", label(42, 9, ["HI POT TESTED"], (38, 38, 40), (190, 190, 186), 9)), ("edge24", edge24()), ("cardface", card_face()),
        ("segments", segments()), ("perf", perf()),
        *(("ext_" + c, label(9, 9, [c], (208, 178, 172), k=16, x=0.28)) for c in "FGD"),
        *((f"hv_{n}", chip_top((n, s))) for _, _, n, s in lay.HV_DIP),
        capacitor("canblue", 90, (34, 82, 178), (226, 226, 222), ["", "SPRAGUE"]), capacitor("canpaper", 110, (214, 212, 204), (60, 64, 72), ["MALLORY", "CAPACITOR"]),
    ]  # fmt: skip
    uv, rects = pack(pics, f"{a}/ibm3033_inside.png", (2560, 2048), EXTRA)
    at = art.Atlas(1700, 1960, bg=(40, 40, 42, 255), pad=6)
    boards = {"lv": at.add(lv_board()), "hv": at.add(hv_board())}
    for n, c in (("under", (150, 138, 84)), ("edge", (170, 158, 104))):
        q = at.add(art.Image.new("RGB", (24, 24), c))
        boards[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ibm3033_boards.png")
    return {"in_boards": boards, "in_uv": uv, "in_rects": rects}
