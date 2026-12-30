"""Artwork for the inside of the TRS-80 Model III: one sheet with all boards (tr_boards) and one with chip labels, stickers and
flat colours (tr_inside). Everything is drawn from the tables of layout.py; no photograph is used."""

import art
import bits
from machines.c64.art import face
from machines.c64.inside_art import rotated, strip

from machines.kaypro import inart as ki
from machines.kaypro import inart2 as units
from machines.trs80m3 import art as closed_art
from machines.trs80m3 import layout as lay

MED = "BarlowSemi-Medium.ttf"
SHEET = 2048
# board: left upper corner on the sheet and pixels a millimetre
PLACES = {"b_cpu": (0, 0, 4.2), "b_logic": (1444, 0, 4.1), "b_rs": (0, 990, 4.4), "b_video": (736, 990, 3.4), "b_fdc": (1350, 990, 4.4), "b_psu": (1220, 1480, 3.4), "b_solder": (1604, 1480, 2.0),
          "b_keys": (0, 1620, 2.6)}  # fmt: skip
GREEN, LINE = (20, 78, 56), (38, 112, 80)
EXTRA = {
    **ki.EXTRA, "molex": (118, 44, 34), "flat": (222, 218, 212), "galv": (168, 172, 172), "galvdark": (120, 124, 124), "yellowsheet": (206, 190, 122), "blackpaint": (34, 34, 36), "greenblue": (34, 104, 96),
    "epoxy": (52, 40, 36), "amber": (128, 58, 30), "greencap": (36, 82, 40), "wblack": (28, 28, 30), "steelgrey": (140, 143, 144), "tape": (200, 170, 110), "blueres": (36, 84, 190), "glow": (150, 26, 22),
    "greycase": (119, 121, 118), "wviolet": (110, 70, 130), "navyblue": (34, 38, 58),
}  # fmt: skip


def base(b, k, seed, traces, mask=GREEN, line=LINE):
    """Mask, traces, pads and print of a board from its table."""
    p = units.Pcb(b.w, b.h, k, mask, line, seed)
    r = p.rnd
    for _ in range(traces // 6):  # bundles of parallel traces, as the photographs show between the rows
        x, y, n, ln = r.uniform(6, b.w - 50), r.uniform(8, b.h - 12), r.randrange(3, 8), r.uniform(22, 60)
        turn, j = r.random() < 0.5, r.uniform(4, 12)
        for i in range(n):
            q = i * 1.5
            pts = [(0, q), (ln * 0.4 - q * 0.4, q), (ln * 0.4 + j - q * 0.4, q + j), (ln, q + j)]
            p.path([(min(b.w - 3, x + (v if turn else u)), min(b.h - 3, y + (u if turn else v))) for u, v in pts], 0.55)
    p.traces(traces, 0.5)
    return p


def rail(p, x0, y0, x1, y1, c=(44, 132, 90)):
    p.rect(x0, y0, x1, y1, c, False)


def chips(p, b):
    for ref, x, y, pins, along, _ in b.chips:
        x, y = x / b.px, y / b.py
        half, ln = 7.62 if ref in b.wide else 3.81, pins / 4 * 2.54
        w, d = (ln + 0.8, half - 0.9) if along else (half - 0.9, ln + 0.8)
        p.rect(x - w, y - d, x + w, y + d)
        for i in range(pins // 2):
            q = (i - (pins / 2 - 1) / 2) * 2.54
            for s in (-1, 1):
                a, c = (x + q, y + s * half) if along else (x + s * half, y + q)
                p.dot(a, c, 0.85)
        if pins > 8:
            p.word(x + (-w - 2.6 if along else 0), y - (0 if along else d + 1.6), ref, 1.5)


def small(p, b):
    for i, (x, y, up) in enumerate(b.res):
        x, y = x / b.px, y / b.py
        for s in (-1, 1):
            p.dot(x + (0 if up else s * 5.4), y + (s * 5.4 if up else 0), 0.8)
        if i % 3 == 0:
            p.word(x + (0 if up else 8.5), y - (7.4 if up else 0), f"R{i + 1}", 1.4)
    for i, (x, y) in enumerate((*b.blue, *b.brown)):
        x, y = x / b.px, y / b.py
        p.rect(x - 3.6, y - 1.6, x + 3.6, y + 1.6)
        if i % 3 == 0:
            p.word(x, y - 2.9, f"C{i + 1}", 1.4)
    for _ in range(round(b.w * b.h / 130)):
        p.dot(p.rnd.uniform(4, b.w - 4), p.rnd.uniform(4, b.h - 4), 0.6)
    for x, y in b.holes:
        x, y = x / b.px, y / b.py
        p.dot(x, y, 4.0, (168, 172, 166))
        p.dot(x, y, 1.7, (60, 46, 34))


def cpu(k):
    b = lay.CPU
    p = base(b, k, 8709132, 330)
    f = 1 / b.px
    for x0, y0, x1, y1 in ((0, 0, 135, 60), (200, 10, 330, 30), (590, 20, 700, 90), (100, 830, 330, 1000), (290, 800, 600, 1140), (150, 1080, 700, 1140), (400, 640, 520, 720), (195, 230, 235, 620), (640, 520, 660, 780),
                           (1580, 600, 1665, 800), (1130, 340, 1640, 352), (1130, 480, 1640, 492), (1000, 630, 1330, 645)):  # fmt: skip
        rail(p, x0 * f, y0 * f, x1 * f, y1 * f)
    chips(p, b)
    small(p, b)
    p.word(522 * f, 43 * f, "8709132-F", 2.6)
    for s, x, y in (("J7", 255, 50), ("J8", 1025, 50), ("J6", 60, 495), ("J2", 1015, 1136), ("J1", 285, 1140)):
        p.word(x * f, y * f, s, 2.2)
    return p.im


def fdc(k):
    b = lay.FDC
    p = base(b, k, 1793, 120)
    f = 1 / b.px
    for r in (
        (1140, 205, 1230, 280),
        (100, 215, 330, 250),
        (560, 790, 620, 990),
        (1190, 790, 1400, 850),
        (1240, 1000, 1400, 1035),
    ):
        rail(p, *(v * f for v in r))
    chips(p, b)
    small(p, b)
    for s, x, y in (
        ("J1", 18, 268),
        ("TP2", 1262, 430),
        ("TP9", 785, 443),
        ("TP10", 685, 563),
        ("TP14", 590, 575),
        ("TP15", 370, 440),
        ("TP16", 330, 505),
        ("TP17", 340, 760),
        ("Y1", 75, 930),
        ("J3", 1480, 940),
        ("U7", 1080, 545),
    ):
        p.word(x * f, y * f, s, 1.9)
    for i in range(17):
        p.rect(0, 1.6 + 25.4 - 21.6 + i * 2.54 - 0.8, 9, 1.6 + 25.4 - 21.6 + i * 2.54 + 0.8, (206, 176, 96), False)
    return p.im


def serial(k):
    b = lay.SERIAL
    p = base(b, k, 1602, 110)
    f = 1 / b.px
    for r in (
        (1000, 630, 1370, 1030),
        (1185, 800, 1600, 1030),
        (1240, 435, 1370, 640),
        (870, 895, 1060, 990),
        (60, 160, 230, 330),
        (1100, 10, 1280, 40),
        (1290, 20, 1600, 60),
    ):
        rail(p, *(v * f for v in r), (52, 146, 100))
    chips(p, b)
    small(p, b)
    for x, y, s in (
        (1225, 890, "8709134-B"),
        (80, 515, "P2"),
        (80, 142, "P3"),
        (1345, 482, "P1"),
        (1370, 628, "13"),
        (790, 930, "CR1"),
        (795, 1015, "CR2"),
        (590, 870, "C1"),
        (718, 870, "C2"),
    ):
        p.word(x * f, y * f, s, 2.0)
    for x in (588, 718):  # places left empty
        p.d.ellipse([v * f * k for v in (x - 26, 880, x + 26, 936)], outline=p.silk, width=2)
    for x in (634, 670):
        p.rect((x - 12) * f, 875 * f, (x + 12) * f, 942 * f)
    p.rect(745 * f, 950 * f, 808 * f, 996 * f)
    return p.im


def logic(k):
    b = lay.LOGIC
    p = base(b, k, 171, 110, (22, 108, 88), (44, 140, 112))
    f = 1 / b.px
    for r in ((0, 1240, 560, 1500), (20, 560, 110, 1080), (560, 1330, 1460, 1420), (1190, 200, 1330, 320)):
        rail(p, *(v * f for v in r), (40, 140, 108))
    chips(p, b)
    small(p, b)
    for x, y, *_ in lay.LOGIC_CANS:
        p.word(x * f, (y - 50) * f, "C15", 1.6)
    for s, x, y in (
        ("TP5", 625, 525),
        ("TP7", 765, 1100),
        ("TP8", 830, 1100),
        ("TP9", 915, 1330),
        ("TP4", 700, 1340),
        ("TP6", 760, 1340),
        ("J3", 1322, 370),
        ("J2", 1410, 1010),
        ("J1", 40, 1290),
    ):
        p.word(x * f, y * f, s, 1.9)
    for i in range(17):  # contacts of the edge connector at the rear
        y = b.h - 32.0 + (i - 8) * 2.54
        p.rect(b.w - 9, y - 0.8, b.w, y + 0.8, (206, 176, 96), False)
    return p.im


def video(k):
    w, h = lay.VIDEO
    p = units.Pcb(w, h, k, (92, 122, 74), (124, 148, 96), 1422446)
    p.traces(130, 1.3)
    for r in ((2, 2, 12, 34), (2, 40, 11, 120), (110, 110, 134, 176), (112, 2, 134, 20)):
        rail(p, *r, (128, 150, 98))
    for _ in range(160):
        p.dot(p.rnd.uniform(5, w - 5), p.rnd.uniform(5, h - 5), 0.9)
    for s, x, y in (
        ("FOCUS", 12, 128),
        ("FUSE", 17, 153),
        ("WIDTH", 92, 92),
        ("1422446-31", 116, 8),
        ("VERTICAL SIZE", 38, 101),
    ):
        p.word(x, y, s, 2.4)
    for i in range(10):
        p.rect(82 + i * 4.6, h - 10, 85 + i * 4.6, h, (196, 200, 190), False)
    return p.im


def supply(k):
    w, h = lay.PSU
    p = units.Pcb(w, h, k, (212, 204, 170), (200, 190, 152), 1980, (60, 62, 74))
    p.traces(30, 1.5)
    for r in ((20, 60, 70, 104), (4, 104, 60, 140), (75, 24, 98, 60)):
        p.rect(*r)
    p.word(93, 140, "ASTEC", 3.2, False)
    side = art.Image.new("L", (round(h * k), round(5 * k)), 0)  # the line along the edge
    d = art.ImageDraw.Draw(side)
    for x, s in ((20, "HONG KONG"), (92, "© 1980 ASTEC COMPONENTS LTD"), (60, "WARNING")):
        d.text((x * k, 2.4 * k), s, font=face(MED, 3.6 * k), fill=255, anchor="mm")
    side = side.rotate(90, expand=True)
    p.im.paste((58, 60, 96), (round((w - 7) * k), 0), side)
    return p.im


def solder(k):
    p = units.Pcb(200, 270, k, (28, 92, 66), (52, 124, 90), 78)
    p.traces(150, 1.0)
    for _ in range(1500):
        p.dot(p.rnd.uniform(3, 197), p.rnd.uniform(3, 267), 0.75, (182, 190, 178))
    return p.im


def keys(k):
    """Back of the keyboard board: joints two by two under the keys, ALPS name."""
    x0, x1, y0, y1 = lay.KEY_BOARD
    w, h = x1 - x0, y1 - y0
    p = units.Pcb(w, h, k, (16, 92, 58), (36, 122, 78), 12, (190, 214, 190))
    p.traces(110, 0.7)
    for i in range(16):
        p.path(
            [
                (20, 84 + i * 1.6),
                (w - 40 - i * 3, 84 + i * 1.6),
                (w - 30 - i * 3, 74 + i * 1.6),
                (w - 12, 74 + i * 1.6),
            ],
            0.6,
        )
    for x, v, wide, _ in closed_art.layout():
        u = x1 - (x + wide / 2)  # seen from behind
        for s in (-1, 1):
            p.dot(u + s * 2.5, y1 - (v + 9.5) + (s + 1), 1.4, (212, 214, 206))
    p.word(28, h - 25, "ALPS", 5.0)
    p.word(29, h - 18, "JAPAN", 3.6)
    p.word(92, h - 15, "12KC018C", 4.4)
    return p.im


def boards(out):
    sheet = art.Image.new("RGB", (SHEET, SHEET), (26, 70, 52))
    made = {
        "b_cpu": cpu,
        "b_fdc": fdc,
        "b_rs": serial,
        "b_logic": logic,
        "b_video": video,
        "b_psu": supply,
        "b_solder": solder,
        "b_keys": keys,
    }
    rects = {}
    for n, f in made.items():
        x, y, k = PLACES[n]
        im = f(k)
        if x + im.width > SHEET or y + im.height > SHEET:
            raise ValueError(f"{n} falls off the sheet")
        sheet.paste(im, (x, y))
        rects[n] = (
            (x / SHEET, 1 - (y + im.height) / SHEET, (x + im.width) / SHEET, 1 - y / SHEET),
            im.width / im.height,
        )
    sheet.save(out)
    return rects


def danger():
    k = 14
    im = art.Image.new("RGB", (24 * k, 20 * k), (236, 234, 226))
    d = art.ImageDraw.Draw(im)
    d.rectangle((2 * k, 2 * k, 22 * k, 9.5 * k), fill=(26, 26, 28))
    d.rounded_rectangle(
        (3 * k, 3 * k, 21 * k, 8.5 * k), radius=2.6 * k, fill=(196, 32, 32), outline=(236, 234, 226), width=4
    )
    d.text((12 * k, 5.7 * k), "DANGER", font=face(MED, 4.6 * k), fill=(240, 236, 230), anchor="mm")
    d.text((12 * k, 14.5 * k), "HIGH VOLTAGE", font=face(MED, 4.2 * k), fill=(26, 26, 28), anchor="mm")
    return im


def can(bg, ink, words):
    """Sleeve of an upright can: x along it, y once round."""
    im = art.Image.new("RGB", (240, 200), bg)
    d = art.ImageDraw.Draw(im)
    for y in (30, 130):
        for i, s in enumerate(words):
            d.text((120, y + i * 34), s, font=face(MED, 30), fill=ink, anchor="mm")
    return im


def artwork(a):
    rects = boards(f"{a}/tr_boards.png")
    at = art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=5)
    uv, pics, seen = {}, {}, {}
    for n, c in {**bits.PATCHES, **EXTRA}.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    chip, grey = bits.PATCHES["chip"], (150, 151, 150)
    for key, b in (("c", lay.CPU), ("f", lay.FDC), ("s", lay.SERIAL), ("l", lay.LOGIC)):
        for ref, _, _, pins, _, text in b.chips:
            wide = ref in b.wide
            pics[key + ref] = rotated(
                (15.24 if wide else 7.62) - 2.0,
                pins / 2 * 2.54 + 0.3,
                text,
                chip,
                grey,
                2.6 if wide else 1.9 if len(text) == 1 else 1.45,
            )
    tan, gold = (198, 160, 112), (186, 150, 70)
    for i, s in enumerate(
        (
            ((150, 40, 32), (150, 40, 32), (110, 30, 24)),
            ((90, 54, 30), (24, 22, 22), (196, 96, 36)),
            ((212, 172, 50), (110, 60, 130), (150, 40, 32)),
            ((110, 160, 120), (60, 100, 150), (24, 22, 22)),
        )
    ):
        pics[f"res{i}"] = strip(
            72,
            16,
            tan if i < 3 else (96, 140, 180),
            [(0.2 + j * 0.15, 0.28 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.82, gold)],
        )
    pics["diode"] = strip(72, 16, (168, 70, 50), [(0.66, 0.8, (24, 24, 26))])
    pics["xtalc"] = ki.lines_label(
        11, 14, [(5.5, 5, 2.4, "10.1376"), (5.5, 9, 1.9, "KDS JAPAN")], EXTRA["crystalcase"], (70, 66, 62)
    )
    pics["xtalf"] = ki.lines_label(
        10, 12, [(5, 4.4, 2.6, "4.000"), (5, 8, 1.7, "KDS JAPAN")], EXTRA["crystalcase"], (70, 66, 62)
    )
    pics["amp"] = ki.lines_label(40, 14, [(20, 7, 2.8, "AMP  206584-1")], (30, 30, 32), (190, 190, 186), 7)
    pics["film"] = ki.lines_label(
        26, 9, [(13, 3, 2.2, "E-T R733G-1"), (13, 6.2, 1.8, "MEX.")], (36, 92, 176), (222, 226, 232), 9
    )
    for i, s in enumerate(("100K", "50K", "1K")):
        pics[f"trim{i}"] = ki.lines_label(10, 4, [(5, 2, 2.6, s)], (30, 30, 32), (214, 214, 208))
    pics["j100"] = ki.lines_label(17, 6, [(8.5, 3, 3.0, "1J100")], (222, 218, 206), (40, 40, 42))
    pics["l_danger"] = danger()
    pics["can0"], pics["canred"] = (
        can((34, 34, 38), (170, 186, 200), ("25V 1000", "µF")),
        can((172, 40, 34), (232, 214, 204), ("250V 100", "µF CE-US")),
    )
    dark = (40, 40, 42)
    pics["l_tandon"] = units.label(
        27,
        13,
        9,
        (190, 190, 184),
        dark,
        [(13.5, 2.6, 2.6, "Tandon"), (13.5, 6.4, 1.3, "MAGNETICS CORP."), (13.5, 9.6, 1.6, "TM 100-1")],
    )
    pics["p_strobe"] = units.strobe()
    pics["p_ribbon"] = ribbon((168, 172, 176))
    for name, im in sorted(pics.items(), key=lambda q: -q[1].height):  # shelves of like heights
        same = (im.size, im.tobytes())
        seen[same] = seen.get(same) or (at.add(im), im.width / im.height)
        rects[name] = seen[same]
    at.im.convert("RGB").save(f"{a}/tr_inside.png")
    return {"in_uv": uv, "in": rects}


def ribbon(c):
    im = art.Image.new("RGB", (40, 340), c)
    d = art.ImageDraw.Draw(im)
    for i in range(34):
        d.line((0, i * 10, 40, i * 10), fill=tuple(round(v * 0.72) for v in c), width=2)
    d.rectangle((0, 1, 40, 9), fill=(176, 44, 48))
    return im
