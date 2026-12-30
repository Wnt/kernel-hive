"""Printed matter inside the SGI Octane on one sheet. Labels are redrawn from photos; serial numbers and the bars that
would spell them are left out or drawn at random."""

import random

import art
from machines.indy.inside_art import galvanised
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import inside_art as o2
from machines.octane import board_art as bb

SIZE = (4096, 2816)
COLOURS = o2.COLOURS | {
    "pcb": (bb.GREEN, 0), "sea": (bb.SEA, 0), "deep": (bb.DEEP, 0), "scsigreen": ((44, 122, 62), 0), "copperframe": (bb.COPPER, 190), "bluetant": ((74, 116, 160), 0),
    "fin": ((158, 160, 160), 190), "amber": ((206, 142, 66), 0), "pale": (bb.PALE, 120), "teal": ((0, 104, 108), 0), "leafgreen": ((60, 150, 60), 0),
}  # fmt: skip
INK, TEAL = (24, 24, 26), (22, 98, 104)


def lever_words(a, b):
    """Plate on the carrier of the XIO boards, 230 x 26 mm: which slot is which."""
    k = 6
    im = art.Image.new("RGB", (230 * k, 26 * k), (178, 184, 186))
    d = art.ImageDraw.Draw(im)
    f = li._font(20 * k)
    d.text((12 * k, 13 * k), a, font=f, fill=TEAL, anchor="mm")
    d.text((218 * k, 13 * k), b, font=f, fill=TEAL, anchor="mm")
    return im


def caution():
    """Yellow notice on the power supply, 92 x 60 mm, in five languages: only the headings can be read in the photos."""
    k = 8
    im = art.Image.new("RGB", (92 * k, 60 * k), (238, 218, 40))
    d = art.ImageDraw.Draw(im)
    rng = random.Random(5)
    for i, s in enumerate(("CAUTION", "ATTENTION", "ACHTUNG", "PELIGRO", "ATTENZIONE")):
        y = (4 + i * 11.2) * k
        d.text((46 * k, y), s, font=li._font(round(3.4 * k)), fill=INK, anchor="mm")
        for j in range(3):
            x = 6 * k
            while x < 84 * k:
                w = rng.uniform(1.2, 5) * k
                d.rectangle((x, y + (2.6 + j * 2.2) * k, x + w, y + (3.7 + j * 2.2) * k), fill=(70, 66, 30))
                x += w + 0.9 * k
    return im


def rating():
    """Plate on the side of the power supply, 84 x 56 mm."""
    k = 8
    im = art.Image.new("RGB", (84 * k, 56 * k), (222, 222, 218))
    d = art.ImageDraw.Draw(im)
    f = li._font
    d.text((4 * k, 3 * k), "SiliconGraphics", font=f(round(6 * k)), fill=INK)
    d.text((4 * k, 10.4 * k), "Computer Systems", font=f(round(3.2 * k), False), fill=INK)
    for i, s in enumerate(("POWER SUPPLY", "100-120 / 200-240 V~", "50/60 Hz")):
        d.text((4 * k, (17 + i * 4.6) * k), s, font=f(round(3 * k), False), fill=INK)
    ni.marks(d, 5 * k, 33 * k, 7 * k, INK, ("ur", "sa", "tuv"))
    d.text((60 * k, 33 * k), "CE", font=f(round(7 * k)), fill=INK)
    ni.bars(d, 5 * k, 46 * k, 60 * k, 5 * k, 12, INK)
    return im


def warning_strip():
    """Yellow strip on the clear cover over the connectors, 82 x 10 mm: take the power cord out, then the module."""
    k = 9
    im = art.Image.new("RGB", (118 * k, 11 * k), (232, 212, 38))
    d = art.ImageDraw.Draw(im)
    x = 4 * k
    d.line([(x + 5 * k, 1.6 * k), (x + 10 * k, 9.6 * k), (x, 9.6 * k), (x + 5 * k, 1.6 * k)], fill=INK, width=5)
    d.text((x + 5 * k, 7 * k), "!", font=li._font(5 * k), fill=INK, anchor="mm")
    for i in range(3):
        x = (20 + i * 33) * k
        d.ellipse((x, 1.4 * k, x + 4 * k, 5.4 * k), outline=INK, width=3)
        d.text((x + 2 * k, 3.4 * k), str(i + 1), font=li._font(3 * k), fill=INK, anchor="mm")
        d.polygon([(x + 6 * k, 5.4 * k), (x + 10 * k, 3 * k), (x + 10 * k, 4.6 * k), (x + 14 * k, 4.6 * k), (x + 14 * k, 6.4 * k), (x + 10 * k, 6.4 * k), (x + 10 * k, 8 * k)], fill=INK)  # fmt: skip
        d.polygon([(x + 17 * k, 9.4 * k), (x + 17 * k, 3 * k), (x + 21 * k, 1.4 * k), (x + 27 * k, 2.4 * k), (x + 27 * k, 9.4 * k)], outline=INK, width=4)  # fmt: skip
        d.line([(x + 21 * k, 1.4 * k), (x + 21 * k, 9.4 * k)], fill=INK, width=3)
    return im


def disk_label():
    """IBM 9 GB disk with its SGI part number, 58 x 50 mm."""
    k = 9
    im = art.Image.new("RGB", (58 * k, 50 * k), (230, 231, 229))
    d = art.ImageDraw.Draw(im)
    f = li._font
    d.text((3 * k, 2 * k), "IBM", font=f(round(6 * k)), fill=INK)
    d.text((40 * k, 2 * k), "CE", font=f(round(7 * k)), fill=INK)
    for i, s in enumerate(("Ultrastar 9ES", "9.1 GB  SCSI", "Made in Hungary", "OEM")):
        d.text((3 * k, (10 + i * 3.6) * k), s, font=f(round(2.8 * k), False), fill=INK)
    for i in range(3):
        ni.bars(d, 3 * k, (26 + i * 6) * k, 44 * k, 3.4 * k, 60 + i, INK)
    ni.marks(d, 34 * k, 12 * k, 6 * k, INK, ("ur", "sa"))
    d.text((3 * k, 45 * k), "SGI P/N 013-2091-001", font=f(round(2.6 * k), False), fill=INK)
    return im


def front_label():
    """Sticker on the front sheet, 65 x 30 mm: part number of the frontplane. Its table is too small to read: grey lines."""
    k = 9
    im = art.Image.new("RGB", (65 * k, 30 * k), (226, 228, 228))
    d = art.ImageDraw.Draw(im)
    d.text((3 * k, 8 * k), "013-1587-021", font=li._font(round(4 * k)), fill=INK, anchor="lm")
    ni.bars(d, 36 * k, 2 * k, 20 * k, 8.4 * k, 17, INK)
    for i in range(3):
        for x, w in ((3, 15), (28, 2), (37, 5), (47, 9)):
            d.line((x * k, (18 + i * 3.4) * k, (x + w) * k, (18 + i * 3.4) * k), fill=(90, 92, 94), width=k)
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"system": bb.system_board(), "graphics": bb.graphics_board(), "dimm": bb.dimm(), "frontplane": bb.frontplane(), "backplane": bb.backplane(), "lever_ad": lever_words("D", "A"),
            "lever_bc": lever_words("B", "C"), "caution": caution(), "rating": rating(), "warning": warning_strip(), "disk": disk_label(), "front_label": front_label(), "perf": o2.perforated(), "code": o2.code(8)}  # fmt: skip

    def add(pic, metal=None):
        r = at.add(pic.convert("RGBA"))
        x, y = round(r[0] * W), round((1 - r[3]) * H)
        if metal:
            shine.paste(metal, (x, y))
        return r, (x, y)

    for name, v in sorted(pics.items(), key=lambda q: -(q[1][0] if isinstance(q[1], tuple) else q[1]).height):
        out[name] = add(*v)[0] if isinstance(v, tuple) else add(v)[0]
    for name, (c, gloss) in COLOURS.items():
        r, (x, y) = add(art.Image.new("RGB", (24, 24), c))
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / W, 6 / H
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/octane_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/octane_shine.png")
    return {"inside": out}
