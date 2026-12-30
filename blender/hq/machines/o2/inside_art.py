"""Printed matter inside the SGI O2 on one sheet. Labels are redrawn from photos; serial numbers and the bars that would
spell them are left out or drawn at random."""

import art
from machines.indy.inside_art import galvanised
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import board_art as bb

SIZE = (4096, 2880)
COLOURS = ni.COLOURS | {
    "pcb": (bb.OLIVE, 0), "cpugreen": (bb.TEAL, 0), "dimmgreen": ((20, 70, 48), 0), "plum": (bb.PLUM, 70), "finblack": ((26, 26, 30), 60), "lavender": (bb.LAVENDER, 20),
    "cream": (bb.CREAM, 0), "contact": ((112, 66, 44), 90), "film": ((206, 128, 36), 40), "spring": ((168, 150, 134), 210), "blackp": ((24, 25, 28), 0), "taupe": ((150, 142, 130), 60),
    "steelblue": ((128, 146, 152), 60), "tan": ((176, 142, 88), 0), "hddblack": ((22, 22, 25), 60), "beige": ((214, 208, 194), 0), "psugrey": ((176, 182, 184), 50), "o2blue": ((40, 62, 86), 0), "planegreen": (bb.OLIVE, 0), "leafgreen": ((60, 150, 60), 0), "red": ((176, 40, 36), 0), "foam": ((206, 196, 40), 0),
}  # fmt: skip
INK = (24, 24, 26)


def _triangle(d, x, y, s, ink=INK):
    w = max(3, round(s * 0.08))
    pts = [(x + s / 2, y), (x + s, y + s * 0.88), (x, y + s * 0.88)]
    d.line([*pts, pts[0], pts[1]], fill=ink, width=w, joint="curve")
    d.text((x + s / 2, y + s * 0.58), "!", font=li._font(round(s * 0.6)), fill=ink, anchor="mm")


def module_label():
    """Yellow strip on the edge of the system module, 82 x 22 mm."""
    k = 10
    im = art.Image.new("RGB", (82 * k, 22 * k), (226, 196, 52))
    d = art.ImageDraw.Draw(im)
    _triangle(d, 5 * k, 5 * k, 13 * k)
    for i, s in enumerate(("Remove power cord", "before installing", "System Module")):
        d.text((50 * k, (5 + i * 6) * k), s, font=li._font(round(5 * k), False), fill=INK, anchor="mm")
    return im


def riser_label():
    """Yellow strip and bar code on the socket of the card tray, 76 x 7 and 36 x 8 mm."""
    k = 9
    a = art.Image.new("RGB", (76 * k, 7 * k), (244, 216, 30))
    d = art.ImageDraw.Draw(a)
    _triangle(d, 1.6 * k, 1.4 * k, 4.6 * k)
    for i, s in enumerate(
        ("This PCI tray is required for normal operation.", "If removed, it must be re-installed before restart.")
    ):
        d.text((8 * k, (2 + i * 2.8) * k), s, font=li._font(round(2.5 * k), False), fill=INK, anchor="lm")
    b = art.Image.new("RGB", (36 * k, 8 * k), (232, 232, 228))
    ni.bars(art.ImageDraw.Draw(b), 5 * k, 1 * k, 26 * k, 4.2 * k, 4)
    return a, b


def psu_label():
    """Sony's label on the power supply, 56 x 50 mm; the line of the serial number is on another sticker and left out."""
    k = 9
    im = art.Image.new("RGB", (56 * k, 50 * k), (222, 224, 224))
    d, f = art.ImageDraw.Draw(im), li._font
    d.text((3 * k, 2 * k), "SONY", font=f(round(5.4 * k)), fill=INK)
    d.text((53 * k, 2.6 * k), "MADE IN JAPAN", font=f(round(1.9 * k), False), fill=INK, anchor="ra")
    for i, s in enumerate(
        (
            "MODEL NO.  APS-90",
            "PART NO.  8-68-1189-42",
            "OUT PUT (TOTAL 170W)",
            "+3.43VDC/31A    +5.1VDC/10A",
            "+12VDC/3.2A    -12VDC/0.25A",
            "+3.3V AUX/10mA",
        )
    ):
        d.text((3 * k, (8.4 + i * 3) * k), s, font=f(round(2.5 * k), False), fill=INK)
    d.text((3 * k, 27 * k), "SGI  P/N", font=f(round(3.4 * k), False), fill=INK)
    ni.bars(d, 8 * k, 31.4 * k, 38 * k, 5.4 * k, 12)
    d.text((27 * k, 39.4 * k), "* 0 6 0 - 0 0 3 2 - 0 0 1 *", font=f(round(2.3 * k), False), fill=INK, anchor="mm")
    ni.marks(d, 4 * k, 42 * k, 5 * k, INK, ("ur", "sa", "tuv"))
    d.text((44 * k, 42 * k), "CE", font=f(round(5 * k)), fill=INK)
    return im


def psu_caution():
    """Yellow warning over the open part of the supply, 76 x 96 mm: the headings as read, the small print as grey lines."""
    k = 8
    im = art.Image.new("RGB", (76 * k, 96 * k), (24, 24, 26))
    d, f = art.ImageDraw.Draw(im), li._font
    d.rectangle((1.6 * k, 1.6 * k, 74.4 * k, 94.4 * k), fill=(226, 206, 96))
    for i, s in enumerate(
        ("HAZARDOUS   AREA", "ZONE   DANGEREUSE", "GEFAHRENZONE", "AREA   PELIGROSA", "AREA   PERICOLO")
    ):
        d.text((38 * k, (6 + i * 4.4) * k), s, font=f(round(3.3 * k)), fill=INK, anchor="mm")
    y = 28.0
    for i, s in enumerate(("CAUTION!", "ATTENTION!", "VORSICHT!", "ATENCION!", "PRECAUCION!")):
        d.text((5 * k, y * k), s, font=f(round(2.6 * k)), fill=INK, anchor="lm")
        for j in range(3):
            e = 71 if j < 2 else 34 + 7 * i
            d.line(
                (5 * k, (y + 2.8 + j * 2.4) * k, e * k, (y + 2.8 + j * 2.4) * k),
                fill=(110, 102, 58),
                width=round(0.9 * k),
            )
        y += 12.6
    return im


def fragile():
    """Yellow strip on the disk, 82 x 13 mm."""
    k = 9
    im = art.Image.new("RGB", (84 * k, 13 * k), (240, 220, 30))
    d = art.ImageDraw.Draw(im)
    x = 3 * k
    d.polygon(
        [
            (x, 1.6 * k),
            (x + 5 * k, 1.6 * k),
            (x + 3 * k, 6 * k),
            (x + 3 * k, 9.6 * k),
            (x + 4.6 * k, 11 * k),
            (x + 0.4 * k, 11 * k),
            (x + 2 * k, 9.6 * k),
            (x + 2 * k, 6 * k),
        ],
        fill=INK,
    )
    d.text((10 * k, 6.5 * k), "FRAGILE", font=li._font(round(9.4 * k)), fill=INK, anchor="lm")
    for i, s in enumerate(("DO NOT DROP", "HANDLE WITH CARE")):
        d.text((52 * k, (4 + i * 4.6) * k), s, font=li._font(round(3.0 * k)), fill=INK, anchor="lm")
    return im


def disk_label():
    """IBM 4 GB disk with its SGI part number, 58 x 42 mm."""
    k = 9
    im = art.Image.new("RGB", (60 * k, 40 * k), (228, 229, 227))
    d = art.ImageDraw.Draw(im)
    f = li._font
    d.rectangle((1.4 * k, 3 * k, 5 * k, 33 * k), outline=INK, width=3)
    for i in range(14):
        for j in range(2):
            d.ellipse(((2 + j * 1.5) * k, (4 + i * 2.05) * k, (2.7 + j * 1.5) * k, (4.7 + i * 2.05) * k), fill=INK)
    for i, s in enumerate(
        (
            "ID 3  (ONLY 68 & 80 PIN)",
            "ID 2",
            "ID 1",
            "ID 0",
            "AUTOSTART",
            "LED",
            "WRITE PROT",
            "DEL START",
            "OPT BLOCK",
            "DIS PAR",
            "DIS UN A",
            "TERM PWR EN",
        )
    ):
        d.text((6.4 * k, (3 + i * 2.45) * k), s, font=f(round(1.6 * k), False), fill=INK)
    d.text((29 * k, 2 * k), "Fragile: Warranty void if any seal broken.", font=f(round(1.5 * k), False), fill=INK)
    d.text((29 * k, 4.4 * k), "\u00a9 IBM Corp. 1995   OEM", font=f(round(1.8 * k), False), fill=INK)
    for i in range(5):
        ni.bars(d, 29 * k, (8 + i * 5.6) * k, 27 * k, 2.6 * k, 40 + i, INK)
    d.text((29 * k, 34 * k), "SGI PN 013-1578-001", font=f(round(2.1 * k), False), fill=INK)
    return im


def disk_rating():
    k = 9
    im = art.Image.new("RGB", (38 * k, 21 * k), (226, 227, 226))
    d = art.ImageDraw.Draw(im)
    f = li._font
    d.text((2 * k, 1.4 * k), "IBM", font=f(round(4 * k)), fill=INK)
    d.text((2 * k, 6 * k), "Type : DCHS", font=f(round(3.4 * k)), fill=INK)
    ni.marks(d, 2 * k, 10.6 * k, 4.6 * k, INK, ("ur", "sa"))
    d.text((15 * k, 10.2 * k), "CE", font=f(round(5 * k)), fill=INK)
    d.text((2 * k, 16.4 * k), "Manufactured in Singapore", font=f(round(1.6 * k), False), fill=INK)
    d.text((25 * k, 2 * k), "+12V  0.75A", font=f(round(1.7 * k), False), fill=INK)
    d.text((25 * k, 4.2 * k), "+ 5V  1.1A", font=f(round(1.7 * k), False), fill=INK)
    ni.marks(d, 27 * k, 9 * k, 8 * k, INK, ("tuv",))
    return im


def code(seed, w=44, h=10):
    k = 8
    im = art.Image.new("RGB", (w * k, h * k), (224, 224, 220))
    ni.bars(art.ImageDraw.Draw(im), 3 * k, h * 0.4 * k, (w - 6) * k, h * 0.44 * k, seed)
    return im


def tray_words():
    """Ink on the metal of the card tray."""
    im = art.Image.new("RGB", (560, 60), (134, 152, 158))
    art.ImageDraw.Draw(im).text(
        (280, 30), "P/N  013-1784-001   REV. C", font=li._font(38, False), fill=(40, 44, 48), anchor="mm"
    )
    return im


def perforated():
    """Bright sheet with staggered round holes, a tile 32 x 28 mm."""
    k = 8
    im = art.Image.new("RGB", (32 * k, 28 * k), (176, 182, 184))
    d = art.ImageDraw.Draw(im)
    for j in range(8):
        for i in range(-1, 6):
            x, y = (i * 6.4 + (3.2 if j % 2 else 0) + 1.6) * k, (j * 3.5 + 1.75) * k
            d.ellipse((x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k), fill=(20, 21, 23))
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    yellow, bar = riser_label()
    pics = {"board": bb.board(), "cpu": bb.cpu_board(), "adapter": bb.adapter(), "adapter_under": bb.plain_under(bb.lay.ADAPTER, 44), "front_plane": bb.front_plane(), "psu_label": psu_label(), "psu_caution": psu_caution(), "dimm": bb.dimm(), "dimm_teal": bb.dimm(True), "board_under": bb.under(), "riser": bb.riser(), "warning": module_label(), "riser_label": yellow,
            "riser_code": bar, "fragile": fragile(), "disk": disk_label(), "disk_rating": disk_rating(), "code_cd": code(5), "code_psu": code(6, 40, 9), "tray_words": tray_words(), "perf": perforated()}  # fmt: skip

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
    at.im.convert("RGB").save(f"{a}/o2_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/o2_shine.png")
    return {"inside": out}
