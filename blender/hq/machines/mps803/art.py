"""Printed matter of the Commodore MPS-803: the badge strip, the push button, the name plate and the marks beside the switches.

Drawn from straight-on photographs (sources.md) as millimetres from the upper left corner of each piece.
"""

import art
from machines.c64.art import chicken, done, face, plate

WHITE = (240, 242, 240)
BROWN, NIGHT = (74, 62, 57), (34, 31, 30)
INK = (52, 50, 48)

# colour patches of the print sheet; a material of one of these names is folded into it
FLAT = {
    "black": (30, 30, 32), "void": (9, 9, 10), "socket": (56, 57, 60), "rubber": (31, 32, 37), "cable": (50, 56, 60), "hood": (27, 27, 29),
    "white": (222, 218, 206), "ivory": (214, 204, 176), "brown": (84, 62, 50), "finned": (186, 183, 176), "blue": (40, 128, 178), "tray": (40, 39, 39),
    "key": (32, 29, 28), "amber": (150, 98, 40), "ribbon": (24, 24, 27), "slider": (232, 229, 218), "brass": (176, 150, 92), "zinc": (166, 168, 166),
    "card": (142, 66, 34), "knob": (34, 34, 36), "lens": (78, 22, 22), "tooth": (46, 46, 48), "label": (205, 206, 204), "groove": (118, 110, 97), "solder": (196, 197, 194),
}  # fmt: skip


def word(d, x, y, w, h, s, ink=WHITE, fat=0.03, gap=0.03, broad=0.07):
    """A word whose ink fills exactly the box x, y, w, h: letters fattened by `fat` of their size, their upright
    strokes by `broad` more, and set `gap` apart."""
    px = 160
    f, st = face("Michroma.ttf", px), round(px * fat)
    boxes, more = [f.getbbox(c, stroke_width=st) for c in s], round(px * broad)
    top, foot = min(b[1] for b in boxes), max(b[3] for b in boxes)
    im = art.Image.new("L", (sum(b[2] - b[0] + more for b in boxes) + round(gap * px) * (len(s) - 1), foot - top), 0)
    at = 0
    for c, b in zip(s, boxes, strict=True):
        for i in range(more + 1):
            art.ImageDraw.Draw(im).text((at + i - b[0], -top), c, font=f, fill=255, stroke_width=st, stroke_fill=255)
        at += b[2] - b[0] + more + round(gap * px)
    im = im.resize((round(w), round(h)), art.Image.LANCZOS)
    d._image.paste(ink, (round(x), round(y)), im)


def strip():
    """The badge strip, 274 x 19.9 mm: brown with the maker's mark and the model, near black round the lamp and the button."""
    im, d, k = plate(274, 19.9, BROWN, 9)
    d.rectangle((215 * k, 0, im.width, im.height), fill=NIGHT)
    chicken(d, 4.7 * k, 3.9 * k, 11.5 * k, WHITE)
    d.polygon([(q * k, (9.65 + y) * k) for q, y in ((12, 0.3), (12, 2.7), (18, 2.7), (15.6, 0.3))], fill=WHITE)
    d.polygon([(q * k, (9.65 - y) * k) for q, y in ((12, 0.3), (12, 2.7), (18, 2.7), (15.6, 0.3))], fill=WHITE)
    word(d, 20.7 * k, 5.8 * k, 72.2 * k, 6.8 * k, "commodore")
    word(d, 156.2 * k, 8.0 * k, 20.3 * k, 4.9 * k, "MPS", gap=0.01, broad=0.1)
    word(d, 179.6 * k, 6.0 * k, 32 * k, 8.8 * k, "803", fat=0.05, gap=0.0, broad=0.11)
    word(d, 222.9 * k, 11.0 * k, 12 * k, 2.2 * k, "Power", fat=0.02, gap=0.05, broad=0.05)
    d.rounded_rectangle((246.3 * k, 3.9 * k, 270.6 * k, 16.6 * k), 1.5 * k, outline=(170, 160, 150), width=round(0.42 * k))
    return done(im)


def key(w, h):
    im, d, k = plate(w, h, NIGHT, 16)
    d.rounded_rectangle((0.5 * k, 0.4 * k, (w - 0.5) * k, (h - 0.4) * k), 1.0 * k, fill=(38, 35, 34))
    word(d, 2.4 * k, 2.4 * k, 11.1 * k, 2.75 * k, "Paper", fat=0.02, gap=0.05, broad=0.05)
    word(d, 2.4 * k, 5.7 * k, 15.8 * k, 2.2 * k, "Advance", fat=0.02, gap=0.05, broad=0.05)
    return done(im)


def name_plate(w=68.0, h=20.0):
    """Label of a 220 volt printer after a photograph; the serial number is left out."""
    im, d, k = plate(w, h, (205, 206, 204), 14)
    chicken(d, 2.4 * k, 1.8 * k, 3.9 * k, INK)
    word(d, 8.2 * k, 2.5 * k, 25 * k, 2.4 * k, "commodore", INK)
    f = art.font("Helvetica", 2.35 * k)
    for x, y, s in ((2.4, 6.4, "Model"), (16.4, 6.4, "MPS-803"), (2.4, 9.3, "Electric"), (14.6, 9.3, "Printer"), (2.4, 12.2, "Power"),
                    (14.6, 12.2, "220V~  200mA  50Hz"), (2.4, 15.1, "Serial No."), (48.6, 15.6, "Made in Japan")):  # fmt: skip
        d.text((x * k, y * k), s, font=f if x != 48.6 else art.font("Helvetica", 2.0 * k), fill=INK)
    return done(im)


def second_plate(w=23.0, h=20.0):
    im, d, k = plate(w, h, (205, 206, 204), 14)
    f = art.font("Helvetica", 2.2 * k)
    for y, s in ((3.4, "Funkentstört"), (8.4, "nach DBP Vfg."), (13.4, "529/1970")):
        d.text((2.2 * k, y * k), s, font=f, fill=INK)
    return done(im)


def bottom_plate(w=70.0, h=30.0):
    im, d, k = plate(w, h, (205, 206, 204), 10)
    f = art.font("Helvetica:bold", 3.0 * k)
    for i, s in enumerate(("CAUTION", "Disconnect the mains plug", "before opening the case.")):
        d.text((w / 2 * k, (6 + 8 * i) * k), s, font=f, fill=INK, anchor="mm")
    return done(im)


def words(s, px=60, ink=(70, 66, 58)):
    return art.text(s, "Helvetica:bold", px, ink)


def wide_rows():
    """Marks moulded round the rear sockets and the mains switch, as shaded edges."""
    out = {n: words(n) for n in ("DEVICE", "LPI", "SERIAL INTERFACE", "POWER", "OPEN")}
    return out | {"n45": words("5    4"), "n68": words("8    6"), "zero": words("O"), "one": words("I")}


def artwork(a, layout):
    out = {}
    sheet = art.Atlas(2560, 640, bg=(30, 30, 32, 255))
    for n, im in (("strip", strip()), ("key", key(*layout.KEY[2:])), ("plate", name_plate()), ("plate2", second_plate()), ("under", bottom_plate())):
        out[n] = [sheet.add(im), im.width / im.height]
    patch = {}
    for n, c in FLAT.items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    out["flat"] = patch
    sheet.im.convert("RGB").save(f"{a}/mps_print.png")
    dec = art.Atlas(1024, 256)
    for n, im in wide_rows().items():
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/mps_decals.png")
    return out
