"""Printed matter of the Commodore 4022: badge strip, panel with its button, label of the ribbon cartridge, name plate.

Drawn after the photographs of the brochure, the manual's cover and zimmers.net (sources.md), millimetres from the upper left corner.
"""

import art
from machines.c64.art import chicken, done, plate
from machines.mps803.art import word

WHITE, NIGHT, INK = (236, 237, 234), (27, 26, 28), (50, 48, 46)

# colour patches of the print sheet; a material of one of these names is folded into it
FLAT = {
    "black": (30, 30, 32), "void": (9, 9, 10), "rubber": (34, 34, 37), "hood": (27, 27, 29), "white": (226, 223, 212), "ivory": (214, 204, 176), "metal": (150, 152, 150),
    "zinc": (172, 174, 172), "tray": (44, 43, 43), "finned": (58, 58, 60), "alu": (186, 186, 182), "ribbon": (22, 22, 25), "brass": (176, 150, 92), "tooth": (46, 46, 48),
    "knob": (32, 32, 34), "belt": (24, 24, 25), "gear": (222, 214, 192), "green": (38, 92, 62), "flex": (188, 126, 62), "steel2": (196, 197, 194), "red": (150, 40, 34),
    "gold": (190, 164, 98), "beige": (196, 188, 170), "dark": (18, 18, 20), "motor": (176, 172, 158), "button": (222, 218, 204), "solder": (196, 197, 194), "wire": (112, 112, 114),
}  # fmt: skip


def strip(w, h):
    """Badge strip: maker's mark, the kind of printer in the middle, the model at the right."""
    im, d, k = plate(w, h, NIGHT, 9)
    chicken(d, 10.2 * k, 1.75 * k, 9.0 * k, WHITE)
    word(d, 25.2 * k, 3.5 * k, 76.4 * k, 5.6 * k, "commodore", WHITE)
    word(d, 132.6 * k, 3.1 * k, 105.4 * k, 6.1 * k, "Tractor Printer", WHITE, gap=0.05)
    word(d, 266.6 * k, 3.2 * k, 30.2 * k, 6.0 * k, "4022", WHITE, fat=0.035, gap=0.02)
    return done(im)


def panel(w, h):
    im, d, k = plate(w, h, NIGHT, 12)
    word(d, (w / 2 - 9.6) * k, (h - 29.4) * k, 19.2 * k, 1.9 * k, "PAPER FEED", WHITE, fat=0.01, gap=0.1, broad=0.02)
    return done(im)


def cartridge(w, h):
    """Label of the ribbon cartridge. The photograph in the manual shows five lines too small to read; only the part number is known."""
    im, d, k = plate(w, h, (226, 224, 216), 10)
    chicken(d, 5 * k, 3 * k, 5 * k, INK)
    word(d, 12.5 * k, 3.9 * k, 30 * k, 3.1 * k, "commodore", INK)
    for y, s, q in ((12.4, "RIBBON CARTRIDGE", 2.7), (18.2, "P/N 905242-01", 2.5)):
        d.text((w / 2 * k, y * k), s, font=art.font("Helvetica:bold", q * k), fill=INK, anchor="mm")
    return done(im)


def name_plate(w, h):
    im, d, k = plate(w, h, (200, 201, 198), 14)
    chicken(d, 3 * k, 2.2 * k, 4.4 * k, INK)
    word(d, 9.4 * k, 3.1 * k, 27 * k, 2.6 * k, "commodore", INK)
    f = art.font("Helvetica", 2.5 * k)
    for x, y, s in ((3, 9.2, "MODEL"), (18, 9.2, "4022"), (3, 13.2, "240 VAC"), (18, 13.2, "50 Hz"), (30, 13.2, "100 W")):
        d.text((x * k, y * k), s, font=f, fill=INK)
    return done(im)


def artwork(a, lay):
    out = {}
    sheet = art.Atlas(3000, 760, bg=(30, 30, 32, 255))
    x0, x1, z0, z1 = lay.BADGE
    p0, p1, p2, p3 = lay.PANEL
    l0, l1, l2, l3 = lay.LABEL
    pics = (("strip", strip(x1 - x0, z1 - z0)), ("panel", panel(p1 - p0, p3 - p2).rotate(90, expand=True)), ("cart", cartridge(l1 - l0, l3 - l2)), ("plate", name_plate(*lay.PLATE_AT[2:])))
    for n, im in pics:
        out[n] = [sheet.add(im), im.width / im.height]
    patch = {}
    for n, c in FLAT.items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    out["flat"] = patch
    sheet.im.convert("RGB").save(f"{a}/cbm4022_print.png")
    return out
