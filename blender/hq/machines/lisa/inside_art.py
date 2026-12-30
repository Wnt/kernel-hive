"""Printed matter inside the Lisa: circuit boards, warning labels, rating plates and plain colours on one sheet.

Labels follow seller photos of a bare chassis, video stills and a photo of the open supply, redrawn in type;
serial numbers and dates are left blank.
"""

import apple_art
import art
from machines.indy.inside_art import galvanised
from machines.lisa import board_art as lisa_board_art

SIZE = (4096, 4096)
MARKS = (1024, 512)
INK = (40, 38, 38)
RED = (206, 40, 70)
# name: colour, shine 0..255
COLOURS = {
    "chip": ((40, 40, 43), 0), "silver": ((190, 192, 190), 225), "captop": ((186, 188, 190), 90), "psutop": ((92, 78, 78), 40), "gold": ((206, 168, 88), 235), "green": ((24, 92, 60), 0),
    "white": ((222, 220, 210), 0), "cream": ((214, 204, 172), 0), "yellow": ((238, 206, 36), 0), "red": ((186, 28, 36), 0), "blue": ((24, 108, 196), 0), "brown": ((72, 44, 36), 0),
    "capblue": ((58, 66, 92), 0), "orange": ((222, 118, 40), 0), "tape": ((206, 176, 120), 0), "copper": ((196, 110, 44), 200), "lam": ((96, 84, 52), 60), "winding": ((170, 30, 44), 0),
    "rwire": ((196, 34, 48), 0), "kwire": ((32, 32, 34), 0), "ywire": ((230, 180, 40), 0), "gwire": ((34, 140, 76), 0), "bwire": ((40, 96, 180), 0), "wwire": ((218, 212, 200), 0), "nwire": ((120, 74, 50), 0),
    "ribbongrey": ((150, 150, 156), 0), "socket": ((26, 26, 28), 0), "clear": ((186, 180, 184), 0), "battery": ((226, 224, 216), 0), "sigma": ((44, 42, 42), 0), "blueres": ((130, 180, 200), 0),
}  # fmt: skip


def _font(px, bold=True):
    return art.font("Nimbus Sans" + (":bold" if bold else ""), px)


def bolt(d, x, y, s):
    """Red triangle with the high-voltage flash, `s` wide, middle at (x, y)."""
    h = s * 0.87
    tri = [(x, y - h * 0.6), (x + s / 2, y + h * 0.4), (x - s / 2, y + h * 0.4)]
    d.polygon(tri, fill=RED)
    d.polygon([(x + (a - x) * 0.66, y + (b - y) * 0.66) for a, b in tri], fill=(236, 226, 214))
    k = s / 100
    d.polygon(
        [
            (x + a * k, y + b * k)
            for a, b in (
                (4, -24),
                (-9, 0),
                (0, -2),
                (-6, 12),
                (-11, 9),
                (-7, 23),
                (5, 12),
                (0, 12),
                (9, -9),
                (0, -7),
                (10, -22),
            )
        ],
        fill=INK,
    )


def tube_label():
    """The tube maker's label, 74 x 46 mm."""
    im = art.Image.new("RGB", (740, 440), (226, 196, 168))
    d = art.ImageDraw.Draw(im)
    d.text((24, 20), "WARNING:", font=_font(40), fill=(196, 60, 50))
    d.multiline_text(
        (250, 18),
        "IMPLOSION PROTECTED PICTURE TUBE\nREPLACE WITH A TUBE OF THE SAME\nTYPE NUMBER FOR CONTINUED SAFETY",
        font=_font(18, False),
        fill=(196, 60, 50),
        spacing=5,
    )
    d.text((24, 100), "CLINTON ELECTRONICS CORP.", font=_font(29), fill=(46, 92, 150))
    d.multiline_text(
        (24, 146),
        "WARNING: HANDLE WITH CARE. This tube\ncontains a high vacuum. X-ray warning:\ndo not exceed the ratings of this tube.",
        font=_font(17, False),
        fill=(46, 92, 150),
        spacing=5,
    )
    d.text((440, 160), "CE727M12C104GR", font=_font(27, False), fill=INK)
    d.text((440, 216), "CEULC99F1ATE", font=_font(27, False), fill=INK)
    d.text((40, 330), "UL", font=_font(56), fill=(46, 92, 150))
    d.text((150, 330), "SA", font=_font(56), fill=(46, 92, 150))
    return im


def tube_number():
    im = art.Image.new("RGB", (220, 140), (226, 212, 178))
    art.ImageDraw.Draw(im).text((110, 70), "19", font=_font(64), fill=INK, anchor="mm")
    return im


def supply_rear():
    """Label on the rear of the supply: black strip with the word mark, triangle, part number."""
    im = art.Image.new("RGB", (560, 420), (226, 218, 204))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 560, 74), fill=(24, 22, 24))
    im.paste((226, 224, 216), (96, 10), apple_art.apple_mask(50))
    d.text((160, 52), "apple computer", font=_font(44), fill=(226, 224, 216), anchor="ls")
    d.text((290, 118), "POWER SUPPLY", font=_font(30), fill=INK, anchor="mm")
    d.text((290, 156), "PART NO. 699-0189", font=_font(28), fill=INK, anchor="mm")
    bolt(d, 180, 300, 230)
    d.text((440, 380), "825-0420-A", font=_font(18, False), fill=INK, anchor="mm")
    return im


def supply_rating():
    im = art.Image.new("RGB", (260, 420), (176, 172, 164))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("120 VAC", "60 Hz", "1.8 Amp", "150 W")):
        d.text((150, 60 + i * 36), s, font=_font(26, False), fill=INK, anchor="mm")
    d.text((140, 390), "825-4012-A", font=_font(16, False), fill=INK, anchor="mm")
    return im


def supply_model():
    """The maker's label on the front of the supply, 60 x 78 mm."""
    im = art.Image.new("RGB", (780, 600), (232, 230, 222))
    d = art.ImageDraw.Draw(im)
    d.rectangle((6, 6, 773, 300), outline=INK, width=5)
    d.text((30, 60), "MODEL 15A0202-000,001", font=_font(46, False), fill=INK, anchor="ls")
    for i, s in enumerate(
        (
            "115/230V, 50/60HZ, 3/1.5A, INPUT, 5VDC,",
            "10A, 35VDC, 0.7A, 12VDC, 2.3A, -12VDC,",
            "0.2A, -5VDC, 0.2A, OUTPUTS.",
        )
    ):
        d.text((30, 112 + i * 44), s, font=_font(33, False), fill=INK, anchor="ls")
    d.text((60, 270), "LR41848-6", font=_font(32, False), fill=INK, anchor="ls")
    d.text((520, 270), "UR  E50196", font=_font(38), fill=INK, anchor="ls")
    d.rectangle((0, 306, 780, 600), fill=(150, 148, 144))
    d.text((220, 372), "DATAPOWER INC.", font=_font(50), fill=(30, 30, 30), anchor="ls")
    d.text((240, 416), "Orange County California", font=_font(30, False), fill=(30, 30, 30), anchor="ls")
    for i, s in enumerate(("Serial No.", "Datapower P/N", "Customer P/N", "Date")):
        y = 462 + i * 40
        d.text((30, y), s, font=_font(28, False), fill=(30, 30, 30), anchor="ls")
        d.line((250, y + 2, 740, y + 2), fill=(40, 40, 40), width=2)
    return im.rotate(90, expand=True)


def marks(a):
    """What is stamped or stuck on bare metal, on a clear sheet."""
    at, out = art.Atlas(*MARKS), {}
    danger = art.Image.new("RGBA", (440, 440), (0, 0, 0, 0))
    art.ImageDraw.Draw(danger).ellipse((2, 2, 437, 437), fill=(228, 214, 202, 255))
    d = art.ImageDraw.Draw(danger)
    bolt(d, 220, 196, 270)
    for y, s in ((324, "825-4002-A"), (358, "B1")):
        d.text((220, y), s, font=_font(24, False), fill=INK, anchor="mm")
    pics = {"danger": danger, **{n: art.text(s, "Nimbus Sans:bold", 52, (44, 46, 46)) for n, s in (
        ("part_no", "805-4008-E-ACT"), ("part_no2", "805 4054 01  REV-B  BRM"), ("stamp", "75 W   933.12"))}}  # fmt: skip
    for n, im in pics.items():
        out["mark_" + n] = at.add(im)
    at.im.save(f"{a}/lisa_marks.png")
    return out


def legend():
    """Coloured letters and arrows on the guard over the slots: which card goes where."""
    im = art.Image.new("RGB", (130, 1000), (30, 30, 32))
    d = art.ImageDraw.Draw(im)
    for y, s, c in (
        (130, "M", (232, 204, 40)),
        (380, "M", (232, 204, 40)),
        (610, "CPU", (40, 120, 214)),
        (820, "I/O", (214, 50, 44)),
    ):
        d.text((65, y), s, font=_font(56), fill=c, anchor="ms")
        d.polygon([(22, y + 18), (108, y + 18), (65, y + 70)], fill=c)
    return im


def ribbon(n=20):
    im = art.Image.new("RGB", (n * 16, 48), (160, 160, 166))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((i * 16, 0, i * 16 + 3, 48), fill=(112, 112, 120))
    d.rectangle((0, 0, 13, 48), fill=(170, 40, 60))
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    at = art.Atlas(*SIZE, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = lisa_board_art.pictures()
    pics |= {"tube_label": tube_label(), "tube_number": tube_number(), "supply_rear": supply_rear(), "supply_rating": supply_rating(), "supply_model": supply_model(),
             "legend": legend(), "ribbon": ribbon()}  # fmt: skip
    pics["supply_model"] = pics["supply_model"].resize((360, 468), art.Image.LANCZOS)
    # shelf by shelf, so that everything fits
    for name in ("cpu", "io", "video", "psu_board", "mem", "cpu_under", "legend", "mother", "io_under", "mem_under",
                 "supply_model", "tube_label", "supply_rear", "supply_rating", "ribbon", "tube_number"):  # fmt: skip
        pic, metal = pics[name] if isinstance(pics[name], tuple) else (pics[name], None)
        out[name] = r = at.add(pic.convert("RGBA"))
        if metal:
            shine.paste(metal, (round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])))
    for name, (c, gloss) in COLOURS.items():
        r = at.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        x, y = round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / SIZE[0], 6 / SIZE[1]
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/lisa_boards.png")
    half = shine.resize((SIZE[0] // 2, SIZE[1] // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/lisa_shine.png")
    return {"inside": out | marks(a)}
