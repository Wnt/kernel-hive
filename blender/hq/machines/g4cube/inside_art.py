"""Printed matter inside the Power Mac G4 Cube on one sheet, redrawn from photos. No serial numbers; bars are random."""

import random

import art
from machines.indy.inside_art import galvanised
from machines.g4cube import board_art as bb
from machines.g5 import inside_art as g5
from machines.lisa import inside_art as li
from machines.next import inside_art as ni

SIZE = (4096, 2048)
COLOURS = g5.COLOURS | {
    "cubemain": (bb.MAIN, 0), "cubecard": (bb.CARD, 0), "cubeconv": (bb.CONV, 0), "cubedimm": ((22, 84, 58), 0), "modemgreen": ((32, 132, 92), 0), "ivory": (bb.IVORY, 0), "clipgreen2": ((44, 200, 98), 0), "jred": ((178, 74, 44), 0),
    "slate": ((44, 48, 62), 0), "spreader": ((104, 106, 110), 90), "flex": ((206, 104, 24), 40), "gasket": ((134, 124, 112), 0), "polyfuse": ((240, 176, 44), 20), "golden": ((196, 190, 84), 160), "antenna": ((206, 211, 215), 0), "antennaw": ((190, 194, 198), 0),
    "lead": ((58, 62, 72), 20), "coax": ((206, 204, 192), 60), "casting": ((24, 25, 28), 30), "drive": ((150, 166, 176), 70), "ledwhite": ((236, 236, 230), 0), "chokecore": ((46, 47, 52), 0), "saft": ((22, 146, 92), 30),
}  # fmt: skip
INK, PAPER = (30, 30, 32), (236, 236, 230)


def modem():
    """Modem from its open side, 54.4 x 55.6 mm: black sheet with approvals, bar code, then the bare board."""
    k = 9
    w, h = 54.4, 55.6
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (32, 132, 92))
    d = art.ImageDraw.Draw(im)
    r = random.Random(5)
    f = li._font

    def rect(x, y, a, b, fill, **kw):
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=fill, **kw)

    def turned(x, y, s, mm, bold=False):
        """Words that stand on their head in the machine."""
        g = f(round(mm * k), bold)
        a, b, c, e = g.getbbox(s)
        t = art.Image.new("L", (c - a + 4, e - b + 4), 0)
        art.ImageDraw.Draw(t).text((2 - a, 2 - b), s, font=g, fill=255)
        t = t.rotate(180)
        im.paste(INK, (round(x * k - t.width), round(y * k)), t)

    rect(0, 0, w, 29.6, (28, 28, 30))
    rect(0.6, 0, 41.6, 19.6, PAPER)
    for q in ((0.8, -1, 20.6, 7.4), (22, -1, 20, 7.4), (1.6, 8.6, 8, 10.4), (12, 8.4, 29.4, 10.6)):
        d.rounded_rectangle([v * k for v in (q[0], q[1], q[0] + q[2], q[1] + q[3])], 3, outline=INK, width=3)
    for i, (s, mm) in enumerate(
        (("Apple Computer, Inc.", 2), ("Model No. : U01.029.C.00", 1.5), ("Trade Name : APPLE", 1.5))
    ):
        turned(20.4, 4.4 - i * 2, s, mm, i == 0)
    for i, s in enumerate(("DC5V = 300mA", "INPUT:")):
        turned(33, 4.2 - i * 2.4, s, 1.7)
    ni.marks(d, 34 * k, 0.6 * k, 4.6 * k, INK, ("ur", "tuv"))
    turned(39, 15.8, "Hongkong Telecom", 2.2)
    turned(25, 11, "Checked", 3.2, True)
    d.polygon(
        [(v * k, u * k) for v, u in ((40, 15), (36, 10), (33, 10), (35.6, 13), (31, 10), (28.6, 10), (33, 15))],
        fill=(206, 62, 40),
    )
    for i, s in enumerate(("Complies with", "IDA Standards", "DB00063")):
        turned(9.4, 14.6 - i * 2.2, s, 1.2)
    rect(3.6, 20.6, 45, 8, (240, 240, 236))
    x = 16.0
    while x < 47:
        t = r.choice((0.25, 0.25, 0.5))
        rect(x, 21.6, t, 3.2, INK)
        x += t + r.choice((0.25, 0.3, 0.55))
    p = r.uniform
    for _ in range(150):  # small parts and points
        x, y = p(1, 53), p(31, 54.6)
        a, b = r.choice(((1.6, 0.8), (0.8, 1.6)))
        rect(x, y, a, b, (186, 186, 180))
        rect(
            x + 0.2,
            y + 0.2,
            max(0.3, a - 0.4),
            max(0.3, b - 0.4),
            r.choice(((40, 40, 42), (132, 98, 66), (52, 54, 60))),
        )
    for i in range(4):
        for a, b in (
            ((1.6 + i * 1.7, 30.4), (1.6 + i * 1.7, 37 + i * 1.4)),
            ((1.6 + i * 1.7, 37 + i * 1.4), (9, 41 + i * 1.3)),
        ):
            d.line([(v[0] * k, v[1] * k) for v in (a, b)], fill=(226, 240, 230), width=4)
    q = (24, 30.2, 24, 11.8)
    for i in range(40):  # the large chip
        rect(q[0] + i * 0.6, q[1] - 1.2, 0.3, 14.2, (190, 192, 188))
    rect(*q, (42, 42, 46))
    d.rounded_rectangle([v * k for v in (26, 30.6, 46, 39.6)], 10, fill=(240, 240, 236))
    for i in range(24):
        rect(29 + i * 0.56, 36, r.choice((0.2, 0.36)), 2.6, INK)
    turned(43, 32.6, "U01M027.02", 1.6)
    for x, y, c, e in ((12.8, 37.6, (226, 240, 234), 3), (28.6, 47, (232, 214, 74), 1.4), (7.4, 48.4, (40, 140, 214), 1.2), (21.6, 38.6, (26, 60, 48), 1.1)):  # fmt: skip
        d.ellipse([v * k for v in (x - e, y - e, x + e, y + e)], fill=c)
    turned(15.2, 36.2, "206", 2.6)
    return im


def disk_end():
    """Label on the end of the hard disk, 10.6 x 49 mm as it stands in the photo."""
    k = 9
    im = art.Image.new("RGB", (round(10.6 * k), 49 * k), PAPER)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 11 * k, 4 * k), fill=(168, 206, 230))
    d.rectangle((0, 39.4 * k, 11 * k, 49 * k), fill=(250, 224, 24))
    r = random.Random(8)
    y = 7.4
    while y < 36:
        t = r.choice((0.2, 0.2, 0.45))
        d.rectangle((0.3 * k, y * k, 6.4 * k, (y + t) * k), fill=INK)
        y += t + r.choice((0.25, 0.35, 0.6))
    c = (5.2 * k, 44.2 * k)
    d.ellipse((c[0] - 3.7 * k, c[1] - 3.7 * k, c[0] + 3.7 * k, c[1] + 3.7 * k), outline=INK, width=4)
    d.text(c, "MR", font=li._font(round(3 * k)), fill=INK, anchor="mm")
    return im


def optical_label():
    """The two labels on the front of the optical drive, 92 x 40 mm, on its grey sheet."""
    k = 7
    im = art.Image.new("RGB", (92 * k, 40 * k), (150, 166, 176))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 22 * k, 40 * k), fill=(232, 222, 110))
    for i in range(16):
        d.line(
            (2 * k, (3 + i * 2.2) * k, (12 + 7 * ((i * 7) % 5) / 5) * k, (3 + i * 2.2) * k), fill=(90, 86, 50), width=3
        )
    d.rectangle((26 * k, 0, 91 * k, 36 * k), fill=PAPER)
    d.rectangle((26 * k, 0, 91 * k, 6 * k), fill=INK)
    d.text((29 * k, 1 * k), "Apple Computer, Inc.", font=li._font(3 * k), fill=PAPER)
    for i, s in enumerate(("DVD-ROM Drive", "MODEL SR-8186-B", "DC +5V 1.2A  +12V 0.8A", "MADE IN JAPAN")):
        d.text((29 * k, (8 + i * 3.4) * k), s, font=li._font(round(2.4 * k), False), fill=INK)
    d.rectangle((62 * k, 24 * k, 88 * k, 33 * k), fill=INK)
    d.text((75 * k, 28.5 * k), "CLASS 1 LASER PRODUCT", font=li._font(round(1.7 * k)), fill=PAPER, anchor="mm")
    ni.marks(d, 30 * k, 26 * k, 6 * k, INK, ("ur", "tuv", "sa"))
    return im


def ribbon():
    """Grey flat cable, 48 mm across: 80 fine wires."""
    im = art.Image.new("RGB", (16, 480), (52, 55, 62))
    d = art.ImageDraw.Draw(im)
    for i in range(80):
        d.line((0, i * 6, 16, i * 6), fill=(24, 25, 29), width=2)
        d.line((0, i * 6 + 3, 16, i * 6 + 3), fill=(76, 80, 90), width=1)
    return im


def flex():
    """Orange flexible circuit of the wireless card, 40 x 26 mm."""
    k = 10
    im = art.Image.new("RGB", (40 * k, 26 * k), (204, 100, 24))
    d = art.ImageDraw.Draw(im)
    for i in range(52):
        d.line((0, i * 5 + 2, 400, i * 5 + 2), fill=(176, 78, 14), width=2)
    d.rectangle((0, 12 * k, 400, 14.4 * k), fill=(232, 138, 30))
    d.text((40, 20), "© 1999 Apple Computer, Inc.", font=li._font(20, False), fill=(70, 34, 12))
    d.text((40, 46), "632-0135-A   821-0222-A", font=li._font(20, False), fill=(70, 34, 12))
    return im


def cell():
    """Wrapper of the half-size lithium cell; it is wound round it, foot to the left."""
    im = art.Image.new("RGB", (250, 460), (22, 146, 92))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 70, 460), fill=(232, 234, 230))
    for i in range(2):
        t = art.Image.new("RGB", (200, 150), (22, 146, 92))
        e = art.ImageDraw.Draw(t)
        e.rectangle((6, 6, 120, 44), fill=(40, 60, 54))
        e.text((63, 25), "SAFT", font=li._font(34), fill=(236, 238, 232), anchor="mm")
        e.text((6, 52), "LITHIUM", font=li._font(30), fill=(236, 238, 232))
        e.text((6, 90), "3.6 V  LS 14250", font=li._font(22, False), fill=(236, 238, 232))
        im.paste(t.rotate(90, expand=True), (90, 20 + i * 230))
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"main": bb.main_board(), "mainb": bb.main_under(), "gfx": bb.graphics_card(), "gfxb": bb.card_under(), "dc": bb.converter(), "dcb": bb.converter_under(), "riser": bb.riser(), "dimm": bb.dimm(), "cpu": bb.processor(),
            "modem": modem(), "disk": disk_end(), "optical": optical_label(), "ribbon": ribbon(), "flex": flex(), "cell": cell()}  # fmt: skip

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
    print("[art] inside filled to", at.y + at.shelf, "of", H)
    at.im.convert("RGB").save(f"{a}/g4cube_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/g4cube_inside_mr.png")
    return {"inside": out}
