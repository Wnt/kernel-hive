"""Printed matter inside the Power Mac G5 on one sheet, redrawn from photos. No serial numbers; bars are random."""

import art
from machines.indy.inside_art import galvanised
from machines.fuel import inside_art as fi
from machines.g5 import board_art as bb, guide_art as g5_guide_art
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import inside_art as o2

SIZE = (4096, 2560)
COLOURS = fi.COLOURS | {
    "g5blue": (bb.BLUE, 0), "cardred": ((92, 34, 38), 0), "g5green": (bb.GREEN, 0), "contact": (bb.TAN, 0), "coilyellow": (bb.YELLOW, 20), "coppery": ((176, 92, 48), 170), "fanblue": ((150, 158, 170), 0),
    "tant": ((150, 122, 92), 20), "slotbrown": ((58, 50, 42), 0), "cellgreen": ((38, 132, 104), 30), "finalu": ((178, 180, 182), 190), "sleeve": ((34, 34, 37), 0), "plug": ((206, 200, 184), 0),
}  # fmt: skip
INK, ALU = (30, 30, 32), (212, 212, 211)


def cap():
    """Cover of the two heat sinks from the open side, 150.6 x 178 mm: two brushed halves, "G5" polished on each."""
    k = 4.6
    w, h = round(150.6 * k), round(178 * k)
    im, gl = art.Image.new("RGB", (w, h), ALU), art.Image.new("L", (w, h), 120)
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:heavy", 47 * k)
    a, b, c, e = f.getbbox("G5")
    mark = art.Image.new("L", (c - a, e - b), 0)
    art.ImageDraw.Draw(mark).text((-a, -b), "G5", font=f, fill=255)
    mark = mark.resize((round(56.4 * k), round(34.6 * k)), art.Image.LANCZOS)
    for i in range(2):
        # the letters stand in the middle, 56.4 x 34.6 mm, polished like a mirror
        at = (round(w / 2 - mark.width / 2), round((44.5 + 89 * i) * k - mark.height / 2))
        im.paste((222, 224, 228), at, mark)
        gl.paste(222, at, mark)
    d.rectangle((0, h / 2 - 1.4, w, h / 2 + 1.4), fill=(84, 85, 86))
    return im, gl


def laser():
    """Words on the side of the optical drive, 58 x 31 mm."""
    k = 7
    im = art.Image.new("RGB", (58 * k, 31 * k), (150, 154, 162))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, 58 * k - 2, 31 * k - 2), 5 * k, outline=(226, 228, 232), width=round(3.4 * k))
    d.text((29 * k, 15.5 * k), "CLASS 1 LASER PRODUCT", font=art.font("Nimbus Sans Narrow:bold", 4.6 * k), fill=(226, 228, 232), anchor="mm")  # fmt: skip
    return im


def disk_label():
    """Top of a 3.5 inch Serial ATA disk, 92 x 74 mm."""
    k = 6
    im, d = fi._blank(92, 74, k)
    d.text((4 * k, 3 * k), "Seagate", font=li._font(8 * k), fill=(20, 90, 60))
    for i, s in enumerate(("Barracuda 7200.7", "ST3160023AS", "160 Gbytes  7200 RPM  SATA", "+5V 0.72A  +12V 0.35A", "Product of China")):  # fmt: skip
        d.text((4 * k, (14 + i * 4.6) * k), s, font=li._font(round(3.4 * k), False), fill=INK)
    ni.marks(d, 52 * k, 6 * k, 8 * k, INK, ("ur", "tuv", "sa"))
    for i in range(3):
        ni.bars(d, 4 * k, (43 + i * 9) * k, 60 * k, 6 * k, 91 + i, INK)
    return im


def supply_label():
    """600 watt supply, 66 x 46 mm."""
    k = 8
    im, d = fi._blank(66, 46, k)
    d.text((3 * k, 2 * k), "Apple Computer, Inc.", font=li._font(round(3 * k)), fill=INK)
    rows = (
        "MODEL: API1PC36   600W",
        "INPUT: 100-240V~ 10A  50/60Hz",
        "+12V 30A   +5V 28A   +3.3V 30A",
        "-12V 0.8A   +25V 2.5A   +5VSB 3A",
        "Made in China",
    )
    for i, s in enumerate(rows):
        d.text((3 * k, (7 + i * 3.6) * k), s, font=li._font(round(2.5 * k), False), fill=INK)
    ni.bars(d, 3 * k, 27 * k, 44 * k, 5 * k, 97, INK)
    ni.marks(d, 24 * k, 36 * k, 7 * k, INK, ("tuv", "ur", "sa"))
    return im


def digits():
    """1 to 4 in white rounds, for the guide that holds long cards: 8 mm each."""
    k = 10
    im = art.Image.new("RGB", (8 * k, 32 * k), (150, 158, 170))
    d = art.ImageDraw.Draw(im)
    for i in range(4):
        c = (4 + 8 * i) * k
        d.ellipse((1.2 * k, c - 2.8 * k, 6.8 * k, c + 2.8 * k), fill=(232, 234, 236))
        d.text((4 * k, c), str(4 - i), font=li._font(4 * k), fill=(140, 146, 156), anchor="mm")
    return im


def warning():
    """Hot surface sign and the round blue sticker on top of a heat sink, 40 x 18 mm."""
    k = 7
    im = art.Image.new("RGB", (40 * k, 18 * k), (178, 180, 182))
    d = art.ImageDraw.Draw(im)
    li.bolt(d, 10 * k, 9 * k, 16 * k)
    d.ellipse((24 * k, 2 * k, 38 * k, 16 * k), fill=(150, 196, 220))
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    g5_guide_art.artwork().save(f"{a}/g5_guide.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"main": bb.main_board(), "card": bb.graphics_card(), "cpu": bb.processor_board(), "dimm": bb.dimm(), "modem": bb.modem(), "contacts": bb.contacts(), "cap": cap(), "laser": laser(),
            "disk": disk_label(), "supply": supply_label(), "digits": digits(), "warning": warning(), "perf": o2.perforated()}  # fmt: skip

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
    at.im.convert("RGB").save(f"{a}/g5_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/g5_inside_mr.png")
    return {"inside": out}
