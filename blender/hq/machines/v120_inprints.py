"""Labels and small prints for the inside of the Sun Fire V120, all drawn: memory module, supply, disk, configuration card, connectors.
Wording as far as it can be read on the photos; serial numbers, bar codes and dates are left out. Sources: v120.sources.md, "Inside".
"""

import random

import sun_mark
from machines.dc5800_labels import Image, put
from machines.dl380g9_inlabels import COLOURS as GEN9
from machines.dl380g9_inlabels import P, PB, canvas

GREEN, DEEP, LEAF = (15, 78, 53), (13, 64, 45), (24, 102, 63)
INK, TIN, PALE = (28, 28, 30), (182, 184, 178), (188, 190, 192)
COLOURS = GEN9 | {
    "pcbg": GREEN, "pcbd": DEEP, "leaf": LEAF, "violet": (92, 78, 158), "purple": (74, 74, 104), "purpled": (56, 56, 82), "cream": (232, 226, 204), "tin": (146, 149, 150), "copper": (150, 84, 52), "copperd": (74, 36, 24), "slot": (28, 29, 32),
    "sink": (172, 177, 184), "strap": (122, 112, 98), "ceramic": (72, 44, 108), "cpulid": (178, 174, 166), "ribbon": (176, 176, 178), "bluevga": (34, 54, 150), "nickel": (150, 147, 136), "hdd": (178, 176, 170), "hddd": (112, 110, 106),
    "zinc": (176, 178, 176), "zincd": (118, 120, 120), "ink": (30, 32, 44), "wblue": (36, 84, 178), "worange": (222, 112, 40), "wred": (196, 40, 36), "plastic": (24, 24, 27), "card": (234, 230, 216), "tie": (226, 226, 220), "nvram": (32, 92, 48),
    "sheet": (150, 160, 170),
}  # fmt: skip


def brand(wide, ink):
    """Sun's mark with its name, `wide` pixels wide."""
    return sun_mark.brand(round(wide * 47.0 / sun_mark.SIZE[0]), ink)


def dimm(front=True):
    """133.35 x 43 mm, contacts down: nine chips, two registers, gold."""
    k = 5
    im, d = canvas(133.35, 43.0, k, LEAF)

    def r(x, y, w, h, c):
        d.rectangle((x * k, y * k, (x + w) * k, (y + h) * k), fill=c)

    for i in range(9):
        x = 5.4 + 13.9 * i
        for j in range(22):
            for q in (-0.9, 10.2):
                r(x + q, 4.0 + 0.8 * j, 1.0, 0.4, TIN)
        r(x, 3.4, 10.2, 18.6, (40, 41, 45))
        t = Image.new("RGB", (round(17 * k), 9 * k), (40, 41, 45))
        put(t, t.width / 2, 2.8 * k, "SAMSUNG", 1.8 * k, (150, 152, 156))
        put(t, t.width / 2, 6.0 * k, "K4S560432D-TC75", 1.5 * k, (150, 152, 156))
        t = t.rotate(90, expand=True)
        im.paste(t, (round((x + 0.7) * k), round(4.2 * k)))
    for x, w in ((45, 15), (63, 15), (82, 8)):
        for j in range(int(w / 0.8)):
            r(x + 0.4 + 0.8 * j, 25.0, 0.4, 8.6, TIN)
        r(x, 26.0, w, 6.6, (40, 41, 45))
    rng = random.Random("dimm")
    for i in range(46):
        x = 6 + 2.7 * i
        if rng.random() < 0.7:
            r(x, 35.4, 1.0, 1.7, TIN)
            r(x, 35.8, 1.0, 0.9, (156, 128, 96))
    for i in range(84):
        x = 8.6 + 1.27 * i + 3.0 * (i > 9) + 3.0 * (i > 49)
        r(x, 39.4, 0.95, 3.4, (212, 174, 84))
    if front:
        r(8, 6.4, 27, 11.6, (238, 238, 234))
        for i, t in enumerate(("PC133R-333-542-B2", "M390S6450DT1-C7A", "512MB Sync 133MHz CL3 ECC")):
            put(im, 21.5 * k, (9.4 + 2.8 * i) * k, t, 1.75 * k, INK)
        r(89, 5.6, 33, 13.6, (240, 240, 236))
        put(im, 105.5 * k, 9.0 * k, "370-4281-01", 2.7 * k, INK, PB)
        put(im, 105.5 * k, 13.6 * k, "512MB S05", 2.5 * k, INK, PB)
    return im


def psu_label(k=6):
    """Delta's label, 104 x 72 mm; the serial number and its bars are left out."""
    im, d = canvas(104, 72, k, (240, 240, 238))
    d.polygon([(4 * k, 12 * k), (17 * k, 12 * k), (10.5 * k, 2.4 * k)], fill=INK)
    d.polygon([(8.0 * k, 10.4 * k), (13 * k, 10.4 * k), (10.5 * k, 6.4 * k)], fill=(240, 240, 238))
    rows = ((19, 10.0, "DELTA ELECTRONICS, INC.", 3.6, "Nimbus Roman"), (4, 16.0, "MODEL: DPS-129AB-2 A     REV: 02", 3.2, P), (4, 21.0, "INPUT:   100-240V ~ / 2.5A,", 3.2, P), (4, 25.4, "47Hz-63Hz", 3.0, P), (4, 30.0, "OUTPUT: +12V", 3.2, P), (43, 30.0, "/ 6A,", 3.2, P), (62, 30.0, "-12V", 3.2, P),
            (86, 30.0, "/ 0.4A,", 3.2, P), (20.5, 34.4, "+5V", 3.2, P), (43, 34.4, "/ 18A,", 3.2, P), (60, 34.4, "+5VSB", 3.2, P), (86, 34.4, "/ 0.25A,", 3.2, P), (19.4, 38.8, "+3.3V", 3.2, P), (43, 38.8, "/ 16A,", 3.2, P), (4, 43.4, "MAX POWER: 130W", 3.2, P), (4, 47.8, "THE COMBINE POWER ON +3.3V & +5V TOTAL  90W  MAX.", 2.9, P),
            (4, 55.8, "P/N:   3001488-03", 3.2, P), (66, 68.0, "MADE IN THAILAND", 3.0, P))  # fmt: skip
    for x, y, t, mm, spec in rows:
        put(im, x * k, y * k, t, mm * k, INK, spec, 0, "lm")
    for y in (30, 34.4, 38.8):
        for x in (35, 77):
            d.line((x * k, (y - 0.5) * k, (x + 5) * k, (y - 0.5) * k), fill=INK, width=2)
            for q in range(3):
                d.line(((x + 2 * q) * k, (y + 0.6) * k, (x + 1.1 + 2 * q) * k, (y + 0.6) * k), fill=INK, width=2)
    put(im, 78 * k, 56 * k, "CE", 6.6 * k, INK, P)
    return im


def danger(k=6):
    """Yellow warning in eleven languages, 105 x 56 mm."""
    im, d = canvas(105, 56, k, (246, 216, 20))
    lines = ("DANGER  DO NOT OPEN. DANGEROUS VOLTAGES INSIDE.", "DANGER !  NE PAS OUVRIR. TENSIONS DANGEREUSES.", "GEVAAR !  NIET OPENEN GEVAARLIJKE VOLTAGES.", "VORSICHT !  ABDECKUNG NICHT ÖFFEN. GEFÄHRLICHE SPANNUNG !", "ATTENZIONE  NON APRIRE. TENSIONI PERICOLOSE ALL'INTERNO.",
             "FARLIG  SPÆNDING INDENI. LUK IKKE OP.", "FARE  MÅ IKKE ÅPNES. FARLIGE SPENNINGER INNENFOR.", "PELIGRO  NO ABRIR. PELIGRO ALTA TENSION.", "PERIGO  NÃO ABRA. VOLTAGENS PERIGOSAS NO INTERIOR.", "FARA  ÖPPNA EJ. FARLIG SPÄNNING INUTI.", "VAROITUS  VAARALLINEN JÄNNITE. ÄLÄ AVAA.")  # fmt: skip
    for i, t in enumerate(lines):
        y = (6 + 4.4 * i) * k
        d.ellipse((20.4 * k, y - 0.8 * k, 22 * k, y + 0.8 * k), fill=INK)
        put(im, 23.6 * k, y, t, 2.15 * k, INK, PB, 0, "lm")
    for y in (18, 37):
        d.line([(4 * k, (y + 6) * k), (11 * k, (y - 6) * k), (18 * k, (y + 6) * k), (4 * k, (y + 6) * k)], fill=INK, width=round(0.9 * k), joint="curve")
        if y == 18:
            d.line([(12.4 * k, (y - 2) * k), (9.8 * k, (y + 1.6) * k), (12 * k, (y + 1.6) * k), (10 * k, (y + 4.8) * k)], fill=INK, width=round(0.8 * k))
        else:
            d.line((11 * k, (y - 2) * k, 11 * k, (y + 2.4) * k), fill=INK, width=round(1.2 * k))
            d.ellipse((10.3 * k, (y + 3.4) * k, 11.7 * k, (y + 4.8) * k), fill=INK)
    return im


def disk_label(k=6):
    """Seagate's label, 66 x 108 mm, without numbers of the single drive."""
    im, d = canvas(66, 108, k, (240, 240, 238))
    put(im, 3 * k, 8 * k, "Seagate", 5.0 * k, INK, PB, 0, "lm")
    put(im, 9 * k, 18 * k, "Cheetah", 5.2 * k, INK, "Nimbus Roman", 0, "lm")
    put(im, 3 * k, 26.6 * k, "MODEL NUMBER:  ST336607LC", 2.2 * k, INK, P, 0, "lm")
    d.line((2 * k, 34 * k, 64 * k, 34 * k), fill=INK, width=2)
    put(im, 3 * k, 37 * k, "ST336607LC", 3.0 * k, INK, PB, 0, "lm")
    put(im, 40 * k, 37.6 * k, "+5   1.2", 2.0 * k, INK, P, 0, "lm")
    put(im, 40 * k, 40.4 * k, "+12  0.8", 2.0 * k, INK, P, 0, "lm")
    d.rectangle((2 * k, 53 * k, 64 * k, 77 * k), outline=INK, width=2)
    d.rectangle((3.6 * k, 55 * k, 22 * k, 63 * k), fill=INK)
    t = brand(15 * k, (240, 240, 238))
    im.paste(t, (round(5.4 * k), round(59 * k - t.height / 2)), t)
    put(im, 24 * k, 59 * k, "SUN DRIVE TYPE:  SUN 36G", 2.6 * k, INK, P, 0, "lm")
    put(im, 4 * k, 68 * k, "ST336607LSUN36G,  10000 RPM", 3.2 * k, INK, PB, 0, "lm")
    d.rectangle((2 * k, 79 * k, 64 * k, 106 * k), outline=INK, width=2)
    return im


def scc_card(k=9):
    """System configuration card, 54 x 85.6 mm, its front edge down; the address label is left out."""
    im, d = canvas(85.6, 54, k, COLOURS["card"])
    t = brand(30 * k, (72, 66, 120))
    im.paste(t, (round(8 * k), round(7 * k)), t)
    put(im, 23 * k, 47 * k, "www.sun.com", 3.0 * k, (72, 66, 120))
    for x in (68, 76):
        d.polygon([(x * k, 24 * k), (x * k, 30 * k), ((x + 5) * k, 27 * k)], fill=INK)
    return im.transpose(Image.ROTATE_90)


def strip(w, h, n, body, pin=(196, 170, 96), k=6, rows=2):
    """Mouth of a connector with n contacts in each row."""
    im, d = canvas(w, h, k, body)
    d.rectangle((1.2 * k, h * 0.26 * k, (w - 1.2) * k, h * 0.74 * k), fill=(10, 10, 11))
    for i in range(n):
        x = (2.4 + (w - 4.8) * (i + 0.5) / n) * k
        for q in (0.34, 0.66) if rows == 2 else (0.5,):
            d.line((x, (h * q - 0.5) * k, x, (h * q + 0.5) * k), fill=pin, width=2)
    return im


def fins(w=52.0, h=26.0, n=24, k=6):
    """End of the copper fins under the grey hood."""
    im, d = canvas(w, h, k, COLOURS["copperd"])
    for i in range(n):
        x = w * (i + 0.5) / n * k
        d.line((x, 0, x, im.height), fill=(178, 104, 62), width=3)
    d.rectangle((w * 0.46 * k, 0, w * 0.54 * k, im.height), fill=(40, 22, 18))
    return im


def cpu(k=9):
    im, d = canvas(47, 47, k, COLOURS["cpulid"])
    t = brand(15 * k, INK)
    im.paste(t, (round(18 * k), round(7 * k)), t)
    put(im, 25 * k, 17.6 * k, "UltraSPARC IIi", 2.6 * k, INK, PB)
    put(im, 43 * k, 32 * k, "1023-04", 2.6 * k, INK, P, 0, "rm")
    put(im, 43 * k, 35.6 * k, "-650", 2.6 * k, INK, P, 0, "rm")
    return im


def pins(k=6):
    """Underside of the processor."""
    im, d = canvas(49.5, 49.5, k, COLOURS["ceramic"])
    for i in range(20):
        for j in range(20):
            if max(abs(i - 9.5), abs(j - 9.5)) > 5 and (i + j) % 2 == 0:
                x, y = (24.75 + (i - 9.5) * 2.4) * k, (24.75 + (j - 9.5) * 2.4) * k
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(214, 172, 74))
    return im


def ribbon(n=22, k=5):
    im, d = canvas(n * 1.27, 3, k, COLOURS["ribbon"])
    for i in range(1, n):
        d.line((i * 1.27 * k, 0, i * 1.27 * k, im.height), fill=(120, 120, 124), width=1)
    d.rectangle((0, 0, 1.0 * k, im.height), fill=(70, 72, 84))
    return im


def grille(w=108.0, h=33.0, k=6):
    """Perforated nickel door of a disk bay with its arrow."""
    im, d = canvas(w, h, k, COLOURS["nickel"])
    for j in range(8):
        for i in range(29):
            x, y = 10 + 3.05 * i + 1.52 * (j % 2), 8.0 + 2.6 * j
            if abs(x - w / 2) < 3.6 and y < 14:
                continue
            d.ellipse(((x - 1.05) * k, (y - 1.05) * k, (x + 1.05) * k, (y + 1.05) * k), fill=(22, 22, 24))
    x = w / 2 * k
    d.polygon([(x, 8 * k), (x - 2.6 * k, 11 * k), (x + 2.6 * k, 11 * k)], outline=INK)
    d.rectangle((x - 1.2 * k, 11 * k, x + 1.2 * k, 13.4 * k), outline=INK)
    return im
