"""Printed matter for the inside of the Sun Fire V120: system board, chips, graphics card, small boards and labels in one opaque atlas,
`v120_inside.png`. Drawn from v120_inlayout.py and from the photos of the open server. Serial numbers, bar codes with content and dates
are left out. The service label under the lid is in v120_inlabel.py. Sources: v120.sources.md, "Inside".
"""

import math
import random

from machines import v120_inlabel as inlabel
from machines import v120_inlayout as lay
from machines.dc5800_labels import Image, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import SILK, P, PB, canvas, chip
from machines.ibm5160_open_art import pack
from machines.v120_inprints import COLOURS, DEEP, GREEN, INK, LEAF, PALE, TIN, brand, cpu, danger, dimm, disk_label, fins, grille, pins, psu_label, ribbon, scc_card, strip
from machines.v120_layout import tx, ty

def mark(s, x, y, w, ink=SILK):
    """Sun's mark, w mm wide."""
    t = brand(w * s.k, ink)
    s.im.paste(t, tuple(round(q - d / 2) for q, d in zip(s.p(x, y), t.size, strict=True)), t)


def table(s, x, y, w, rows, mm=1.5, ink=SILK):
    """Framed table of settings; x, y is its upper left corner."""
    n, h = len(rows), 2.5
    s.rect(x + w / 2, y - n * h / 2, w, n * h, None, ink, 1)
    for i, (a, b) in enumerate(rows):
        s.text(x + w * 0.3, y - (i + 0.5) * h, a, mm, ink)
        s.text(x + w * 0.79, y - (i + 0.5) * h, b, mm, ink)
        s.line([(x, y - i * h), (x + w, y - i * h)], ink)


def legs(s, x, y, w, h, n):
    """Solder and legs along the two long sides of a small chip."""
    for i in range(n):
        if h > w:
            s.rect(x, y + (i - (n - 1) / 2) * (h - 1) / n, w + 2.8, 0.42, TIN)
        else:
            s.rect(x + (i - (n - 1) / 2) * (w - 1) / n, y, 0.42, h + 2.8, TIN)


def board(back=False):
    k, bg = (2.0, DEEP) if back else (4.4, GREEN)
    s = Sheet(lay.BOX, k, bg)
    rng = random.Random("flapjack" + str(back))
    area = (-206, 181, 90, 457)
    s.tracks(area, 620, (44, 132, 88), rng, (((-150, 380), (-60, 345), 22), ((-60, 370), (20, 330), 26), ((-130, 300), (-66, 380), 18), ((-150, 215), (-150, 290), 20), ((0, 235), (60, 210), 18)))
    s.tracks((95, 189, 200, 218), 60, (44, 132, 88), rng)
    s.vias(area, 1500, rng, (130, 160, 128))
    through = [(x + q, lay.DIMM_Y[0] + 1 + 1.27 * i, 0.4) for x in lay.DIMM_X for q in (-1.9, 1.9) for i in range(105)]
    through += [(-196 + 2 * q, lay.PCI[2] + 4 + 1.27 * i, 0.42) for q in range(2) for i in range(67)]
    through += [(a + 2 + i * 1.6, y, 0.4) for a, _ in lay.SCA for i in range(41) for y in (201.5, 203.5)]
    for i in range(20):
        for j in range(20):
            if max(abs(i - 9.5), abs(j - 9.5)) > 5:
                through.append((lay.CPU[0] + (i - 9.5) * 2.4, lay.CPU[1] + (j - 9.5) * 2.4, 0.5))
    for x, y, r in through:
        s.ring(x, y, r + 0.25, (170, 172, 160))
    for x, y in lay.SCREWS:
        s.ring(x, y, 5.2, TIN, SILK, 1)
    if back:
        s.parts(lay.scatter("solder", 12.0), rng, 0.0, bg)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts(lay.scatter(), rng, 0.14, bg)
    for *q, _, _, n in lay.CHIPS:
        x, y, w, h = lay.field(*q)
        if abs(w - h) < 2 and n >= 16:
            legs(s, x, y, w, h + 0.1, n)
            legs(s, x, y, w + 0.1, h, n)
        else:
            legs(s, x, y, w, h, n)
    x, y, w, h = lay.field(*lay.CHIPS[0][:4])
    legs(s, x, y, w + 9, h, 0)
    for _, px, py in lay.BGA:
        s.rect(*lay.spot(px, py), 37, 37, None, SILK, 2)
        x, y = lay.spot(px, py)
        s.d.polygon([s.p(x - 18.5, y - 18.5), s.p(x - 14, y - 18.5), s.p(x - 18.5, y - 14)], fill=(212, 178, 84))
    for x0, y0, a, b in ((-196, 322, 46, 34), (-118, 296, 30, 20), (-190, 268, 26, 16)):  # rows of large vias over the copper
        for i in range(int(a / 3)):
            for j in range(int(b / 3)):
                if rng.random() < 0.5:
                    s.ring(x0 + i * 3 + 1.5 * (j % 2), y0 - j * 2.6, 0.95, (30, 140, 88))
    x, y = lay.spot(70, 850)  # footprint of the second IDE header
    s.rect(-197.6, 274.0, 10.5, 64, None, SILK, 2)
    for i in range(22):
        for q in (-2, 2):
            s.ring(-197.6 + q, 274 + (i - 10.5) * 2.7, 0.75, (24, 30, 26), TIN, 2)
    s.text(-204.6, 274, "SECONDARY IDE CON", 1.9, SILK, P, 90)
    table(s, -166.0, 306.0, 30, (("JP2", "JTAG SETTING"), ("1-2 3-4", "JTAG WITH CPU"), ("5-6", "JTAG WITHOUT CPU")), 1.35)
    table(s, -170.0, 296.0, 34, (("", "CPU SPEED DETECT"), ("1-2 3-4 5-6", "400MHZ"), ("3-4 5-6", "450MHZ"), ("1-2 5-6", "500MHZ"), ("5-6", "550MHZ"), ("1-2 3-4", "600MHZ"), ("3-4", "650MHZ"), ("1-2", "700MHZ"), ("ALL OPEN", "750MHZ")), 1.5)
    mark(s, -157.0, 205.0, 33)
    s.text(-140, 192.6, "PWA-FLAPJACK2_M_BD", 3.0, SILK, PB)
    s.text(-124, 440.0, "SCSI CON", 1.8)
    s.text(-92, 436.6, "USB CON", 1.8)
    s.text(33, 203.4, "SCA2 CON1", 1.7)
    s.text(146, 203.0, "SCA2 CON2", 1.7)
    s.text(62, 402.6, "ROMBO CON", 1.5)
    s.rect(*lay.field(1060, 1142, 200, 26), (226, 226, 220))  # white label, its text left out
    s.rect(*lay.field(467, 878, 110, 46), (232, 232, 228))
    s.rect(*lay.field(535, 1208, 135, 66), (232, 232, 228))
    x, y = lay.spot(500, 1208)
    s.text(x - 1, y + 3.4, "MB 03-50", 2.6, INK)
    s.text(x - 1, y - 3.4, "650 R1.30", 2.6, INK)
    return s.im


def bga(rows, mm=35.0, sun=True):
    im, d = canvas(mm, mm, 7, (34, 35, 38))
    n = 5 * 7
    q = im.width
    d.polygon([(n, 0), (q - n, 0), (q, n), (q, q - n), (q - n, q), (n, q), (0, q - n), (0, n)], outline=(62, 63, 66))
    if sun:
        t = brand(15 * 7, PALE)
        im.paste(t, (round(q / 2 - t.width / 2), round(6 * 7)), t)
    for i, t in enumerate(rows):
        put(im, q / 2, (20.5 if sun else 13) * 7 + i * 3.0 * 7, t, 2.1 * 7 if sun else 3.4 * 7, PALE, P)
    return im


def pgx64(back=False):
    """The PGX64 seen from its component side, contacts to the left, bracket up."""
    x0, x1, y0, y1 = lay.CARD
    s = Sheet((lay.GOLD[0], y0, x1, y1), 2.6 if back else 5.0, DEEP if back else LEAF)
    rng = random.Random("guava" + str(back))
    s.tracks((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 150, (62, 150, 96), rng, (((-160, 370), (-110, 320), 20), ((-130, 380), (-95, 400), 12)))
    s.vias((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 260, rng, (120, 170, 130))
    s.rect((lay.GOLD[0] + x0) / 2, (y0 + y1) / 2, x0 - lay.GOLD[0] + 0.2, y1 - y0, (212, 174, 84))
    a, b = lay.GOLD[1:]
    for i in range(int((b - a) / 1.27) + 1):
        s.rect((lay.GOLD[0] + x0) / 2, a + 1.27 * i, x0 - lay.GOLD[0], 0.36, LEAF)
    if back:
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts([q for q in small_card()], rng, 0.25, LEAF)
    mark(s, -146, 299.5, 25)
    s.text(-124, 292.0, "PGX64", 3.0)
    s.text(-150, 290.4, "PWA-GUAVA GRAPHIC CARD", 1.9)
    return s.im


CARD_PARTS = [("rage", -128.0, 385.0, 27.0, 27.0, 2.2), ("guava", -86.0, 384.0, 14.0, 11.4, 3.4), ("sgram", -118.0, 324.0, 20.0, 14.0, 2.4), ("sgram", -90.0, 322.0, 20.0, 14.0, 2.4), ("reg", -157.0, 334.0, 14.0, 12.0, 4.4),
              ("so8", -160.0, 430.0, 10.0, 6.4, 1.8), ("so8", -112.0, 424.0, 9.0, 5.4, 1.6), ("so8", -99.0, 428.0, 9.0, 5.4, 1.6), ("so8", -98.0, 414.0, 9.0, 5.4, 1.6)]  # fmt: skip
CARD_CANS = [(-164, 414), (-157, 413), (-150, 412), (-143, 414), (-142, 408), (-128, 416), (-122, 410), (-106, 398), (-103, 392), (-108, 372), (-163, 377), (-160, 360), (-153, 352), (-150, 356), (-133, 316), (-80, 312), (-78, 335)]


def small_card():
    """Small parts of the graphics card, round its chips."""
    from machines import dl380g9_layout as gen9

    x0, x1, y0, y1 = lay.CARD
    hold = [(x - w / 2 - 3, y - h / 2 - 3, x + w / 2 + 3, y + h / 2 + 3) for _, x, y, w, h, _ in CARD_PARTS]
    hold += [(x - 4.2, y - 4.2, x + 4.2, y + 4.2) for x, y in CARD_CANS] + [(-162, 286, -112, 306), (-124, 438, -88, 462), (-112, 401, -98, 409)]
    pts = [(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x1 - 1, y1 - 1), (x0 + 1, y1 - 1)]
    return gen9.small(((x0 + 2, 340, -100, 432, 0.9),), pts, hold, "guava", 6.0)


def reader(back=False):
    x0, x1, y0, y1, _ = lay.READER
    if back:
        return Sheet((x0, y0, x1, y1), 1.0, DEEP).im
    s = Sheet((x0, y0, x1, y1), 4.4, LEAF)
    rng = random.Random("scc")
    s.tracks((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 60, (58, 146, 92), rng)
    for x, y in ((tx(85), ty(694)), (tx(214), ty(657)), (tx(85), ty(771)), (tx(214), ty(776))):
        s.ring(x, y, 4.4, TIN, SILK, 1)
    s.rect(-202.0, 82, 5.4, 46, (232, 232, 228))
    s.rect(-114.6, 78, 6.0, 25, (232, 232, 228))
    s.parts([(-160 + 3 * i, 117, 1.2, 2.2, "tan") for i in range(9)] + [(-150 + 3 * i, 112.6, 1.2, 2.2, "chip") for i in range(6)], rng, 0.3, LEAF)
    return s.im


def artwork(a):
    pics = {
        "board": board(), "board_b": board(True), "lsi": bga(("LSI LOGIC",), sun=False), "sme2300": bga(("SME2300BGA", "100-6746-03", "AGERE")), "sme2411": bga(("SME2411BGA-66", "100-6628-01", "TAIWAN")),
        "ali": bga(("ALi", "M1535D", "TAIWAN"), sun=False), "sme2212": bga(("SME2212QFP", "100-6695-01"), 28), "nic": chip(12, 12, []), "pulse": chip(14, 28, [(0.5, 0.4, "Pulse", 2.6, PB), (0.5, 0.6, "H1012", 2.2, P)]),
        "lom": chip(15, 15, [(0.5, 0.36, "FJ2+ LOM", 2.2, P), (0.5, 0.62, "3.12", 2.2, P)]), "obp": chip(10, 20, [(0.5, 0.36, "FJ2+ OBP", 1.7, P), (0.5, 0.52, "4.0.12", 1.7, P)]),
        "nvram": chip(36, 17, [(0.5, 0.34, "M48T59Y-70PC1", 2.4, P), (0.5, 0.62, "TIMEKEEPER", 2.0, P)]), "pgx64": pgx64(), "pgx64_b": pgx64(True), "rage": bga(("RAGE XL",), 27, False), "guava": chip(14, 11.4, [(0.5, 0.4, "GUAVA", 2.4, P), (0.5, 0.7, "PGX64", 2.4, P)]),
        "sgram": chip(20, 14, []), "reg": chip(14, 12, []), "so8": chip(10, 6.4, []), "chip": chip(10, 16, []), "chipw": chip(16, 10, []), "dimm": dimm(), "dimm_b": dimm(False), "psu": psu_label(), "danger": danger(), "disk": disk_label(), "scc": scc_card(), "reader": reader(), "reader_b": reader(True),
        "sca": strip(69, 11, 40, COLOURS["slot"]), "pcimouth": strip(94, 10, 60, COLOURS["slot"]), "dimmslot": strip(138, 7, 84, COLOURS["slot"], (150, 130, 80)), "fins": fins(), "cpu": cpu(), "cpu_b": pins(), "ribbon": ribbon(), "grille": grille(),
        "service": inlabel.service(),
    }  # fmt: skip
    for name, w, h in (("lom", 11, 11), ("obp", 8, 14)):  # their tops are white stickers
        old = pics[name]
        t = Image.new("RGB", (round(w * 9), round(h * 9)), (238, 238, 234))
        for i, s in enumerate(("FJ2+", name.upper(), "3.12" if name == "lom" else "4.0.12")):
            put(t, t.width / 2, t.height * (0.24 + 0.26 * i), s, 2.0 * 9, INK)
        old.paste(t, ((old.width - t.width) // 2, (old.height - t.height) // 2))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 3072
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
    im.save(f"{a}/v120_inside.png")
    print("[hq] v120_inside", w, h)
    return {"rects": rects, "patch": patch}


__all__ = ["CARD_CANS", "CARD_PARTS", "artwork"]
