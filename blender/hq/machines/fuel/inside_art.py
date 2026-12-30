"""Printed matter inside the SGI Fuel on one sheet, redrawn from photos. No serial numbers; bars are random."""

import art
from machines.indy.inside_art import galvanised
from machines.fuel import board_art as bb, case
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import inside_art as o2

SIZE = (4096, 3072)
COLOURS = o2.COLOURS | {
    "pcb": (bb.GREEN, 0), "pimm": (bb.PIMM, 0), "gfxgreen": ((26, 82, 58), 0), "fin": ((150, 152, 152), 190), "relayyellow": ((226, 188, 48), 0), "purple": (bb.PURPLE, 60), "slot": ((62, 46, 42), 0),
    "clipgreen": ((58, 156, 120), 0), "wviolet": ((110, 74, 170), 0), "iron": ((62, 62, 66), 60), "amber": ((206, 142, 66), 0), "pale": (bb.ib.PLAIN["pale"], 100), "railblue": ((28, 84, 178), 0), "tin": ((196, 196, 192), 180), "carrier": ((117, 118, 125), 0),
}  # fmt: skip
INK = (28, 28, 30)


def _blank(w, h, k, tone=(234, 235, 233)):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), tone)
    return im, art.ImageDraw.Draw(im)


def supply_label():
    """NMB power supply, 78 x 60 mm; upside down in the machine, as in the photo."""
    k = 9
    im, d = _blank(78, 60, k)
    f = li._font
    d.text((3 * k, 2 * k), "CE", font=f(6 * k), fill=INK)
    for i, s in enumerate(("NMB TECHNOLOGIES CORP", "Power Supply Division", "Made in Thailand")):
        d.text((22 * k, (2 + i * 2.8) * k), s, font=f(round(2.1 * k), i == 0), fill=INK)
    rows = (
        "MODEL No.  GM430WTXW01SSV",
        "PART No.  SG002A430WSW",
        "AC INPUT  100-240V ~ 8.0A  47/63Hz",
        "MAIN OUTPUT",
        "+5V  27.0A MAX    +3V3  45.0A MAX",
        "+12Vio 18.0A MAX   +12Vdig 18.0A MAX",
        "+5Vsb 3.0A MAX    -12V 0.8A MAX",
        "MAX POWER 430W",
    )
    for i, s in enumerate(rows):
        d.text((3 * k, (12 + i * 3.4) * k), s, font=f(round(2.3 * k), False), fill=INK)
    for y in (11.4, 21.8, 39.6):
        d.line([(2 * k, y * k), (76 * k, y * k)], fill=INK, width=2)
    d.text((3 * k, 40.6 * k), "SGI P/N: 060-0140-004", font=f(round(2.5 * k)), fill=INK)
    ni.bars(d, 3 * k, 44.4 * k, 44 * k, 4.4 * k, 71, INK)
    ni.marks(d, 24 * k, 51 * k, 7 * k, INK, ("tuv", "ur", "sa"))
    return im.rotate(180)


def duct_label(pn, w=24, h=36):
    k = 9
    im, d = _blank(h, w, k)
    f = li._font(round(3 * k), False)
    for i, (a, b) in enumerate((("P/N", "REV."), (pn, "A"), ("VENDOR ID:", "1628"), ("DATE CODE:", "07/29/02"))):
        d.text((3 * k, (2.6 + i * 5) * k), a, font=f, fill=INK)
        d.text(((22 if i != 3 else 20) * k, (2.6 + i * 5) * k), b, font=f, fill=INK)
    return im.transpose(art.Image.ROTATE_90)


def disk_label():
    """Top of a 3.5 inch SCSI disk, 90 x 70 mm."""
    k = 7
    im, d = _blank(90, 70, k)
    f = li._font
    d.text((4 * k, 3 * k), "IBM", font=f(8 * k), fill=INK)
    for i, s in enumerate(
        ("Ultrastar 36LZX", "36.7 GB  10000 RPM", "Ultra160 SCSI LVD/SE", "+5V 0.9A  +12V 0.9A", "Made in Hungary")
    ):
        d.text((4 * k, (14 + i * 4.6) * k), s, font=f(round(3.4 * k), False), fill=INK)
    ni.marks(d, 50 * k, 6 * k, 8 * k, INK, ("ur", "tuv", "sa"))
    for i in range(3):
        ni.bars(d, 4 * k, (42 + i * 8) * k, 60 * k, 5 * k, 81 + i, INK)
    return im


def cable_words():
    """Ribbon with the white part number tag, 60 mm across the 68 leads, 150 long."""
    im = ni.flat_cable(68, (142, 143, 148), (150, 40, 52))
    return im


def tag():
    k = 8
    im, d = _blank(46, 30, k, (216, 218, 220))
    for i, s in enumerate(("018-1005-002", "REV.A   790 0232", "249")):
        d.text((3 * k, (4 + i * 8) * k), s, font=li._font(round(4.4 * k)), fill=INK)
    return im


def dimples():
    """Air slots of the module's cover: two times six, 24 x 32 mm."""
    k = 6
    im, d = _blank(24, 32, k, (150, 158, 158))
    for i in range(2):
        for j in range(9):
            d.rectangle(
                ((2 + i * 12) * k, (1.4 + j * 3.4) * k, (10.4 + i * 12) * k, (3.4 + j * 3.4) * k), fill=(12, 12, 14)
            )
    return im


def openings(shift):
    """The front wall with its openings, 211 x 476 mm."""
    k = 4
    im, d = _blank(211, 476, k, (150, 160, 159))
    squares, rounds, odd = case.drawing(shift)
    dark = (17, 18, 20)
    for x, y, w, h in squares:
        d.rectangle([q * k for q in (x - w / 2, y - h / 2, x + w / 2, y + h / 2)], fill=dark)
    for x, y, r in rounds:
        d.ellipse([q * k for q in (x - r, y - r, x + r, y + r)], fill=dark)
    for p in odd:
        d.polygon([(x * k, y * k) for x, y in p], fill=dark)
    return im.resize((211 * 3, 476 * 3), art.Image.LANCZOS)


def artwork(a):
    galvanised(f"{a}/galv.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"main": bb.main_board(), "pimm_board": bb.processor_board(), "graphics": bb.graphics_board(), "dimm": bb.dimm(), "supply": supply_label(), "duct": duct_label("013-3472-002"), "shroud": duct_label("013-3473-001"),
            "disk": disk_label(), "ribbon": cable_words(), "tag": tag(), "slots": dimples(), "perf": o2.perforated(), "code": o2.code(8), "wall": openings(False), "field": openings(True)}  # fmt: skip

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
    at.im.convert("RGB").save(f"{a}/fuel_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/fuel_shine.png")
    return {"inside": out}
