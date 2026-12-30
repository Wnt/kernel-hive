"""Printed matter inside the Silicon Graphics 540 on one sheet, drawn from the tables in `sgi540_layout` and after the photo of an open machine.
No serial numbers; bars are random."""

import art
from machines.indy import board_art as ib
from machines.indy.board_art import CHIP, LEG, mix, Painter, SILK
from machines.indy.inside_art import galvanised

from machines.fuel import inside_art as fia
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import inside_art as o2
from machines.sgi540 import layout as lay
from machines.o2.board_art import Board

SIZE = (4096, 3072)
GREEN, OLIVE = (26, 64, 56), (58, 78, 54)
PURPLE, CAN = (104, 82, 178), (204, 206, 208)
COLOURS = fia.COLOURS | {
    "pcb": (GREEN, 0), "olive": (OLIVE, 0), "dimmgreen": ((46, 88, 52), 0), "capdeep": ((36, 40, 146), 70), "capnight": ((22, 24, 40), 80), "bone": ((222, 214, 190), 0), "bright": ((216, 218, 216), 150),
    "shell": ((26, 26, 28), 90), "goldpin": ((198, 160, 106), 120), "wire_o": ((230, 104, 36), 0), "supply": ((186, 192, 194), 40), "pinkedge": ((196, 70, 92), 0),
}  # fmt: skip
INK = (34, 36, 40)

ib.POINTS.update(lay.points())
for _n, _c in (
    ("sgi540_main", GREEN),
    ("sgi540_video", OLIVE),
    ("sgi540_vrm", (30, 74, 52)),
    ("sgi540_dimm", (46, 88, 52)),
):
    ib.MASK[_n], ib.RIM[_n] = _c, mix(_c, (150, 170, 100), 0.35)


def can(p, x, y, polymer):
    r = lay.CAN
    p.rect(x, y, 2 * r + 0.5, 2 * r + 0.5, (34, 34, 36), 0.5)
    p.disc(x, y, r, CAN, 200)
    k = p.k
    q = ((x - r * 0.95) * k, (y - r * 0.95) * k, (x + r * 0.95) * k, (y + r * 0.95) * k)
    p.d.chord(q, 22, 158, fill=PURPLE if polymer else (38, 38, 42))
    for i, s in enumerate(("470", "4")):
        p.text(x, y - 2.2 + i * 2.2, s, 1.5, 0, (112, 108, 130), False)


def main_board():
    p = Board(lay.MAIN, "sgi540_main", 5.0, "sgi540_main", 540)
    p.ground()
    for x, y, n, m in lay.FIELDS:
        cx, cy = lay.ph(x, y)
        for i in range(n):
            for j in range(m):
                p.rect(
                    cx + (i - (n - 1) / 2) * 3.0,
                    cy + (j - (m - 1) / 2) * 3.2,
                    2.1,
                    2.1,
                    mix(GREEN, (60, 170, 120), 0.6),
                )
    for x, y in lay.SOCKETS:
        p.shadow(x - lay.SIDE, lay.TOP - y, 64, 7, 0.6)
    for y in lay.PCI:
        p.shadow(112, lay.TOP - y, 133, 10, 0.5)
    for y in lay.CPU:
        p.shadow(332, lay.TOP - y - 11, 160, 14, 0.5)
    p.smalls()
    for q in lay.PARTS:
        p.chip(q)
    for x, y, c in lay.CANS:
        can(p, *lay.ph(x, y), c)
    for x, y in lay.FREE:
        a, b = lay.ph(x, y)
        p.d.ellipse([v * p.k for v in (a - 5.2, b - 5.2, a + 5.2, b + 5.2)], outline=SILK, width=3)
        p.rect(a - 1.2, b + 2.4, 2, 3.4, LEG, 0, 160)
        p.rect(a + 1.6, b + 2.4, 1.6, 3.4, LEG, 0, 160)
    a, b = lay.ph(922, 1948)
    p.outline(a, b, 38, 38, 0, SILK, 0.35)
    p.d.polygon(
        [
            (v[0] * p.k, v[1] * p.k)
            for v in ((a + 13, b - 17), (a + 16, b - 18), (a + 15.6, b - 14.4), (a + 12, b - 13.4))
        ],
        fill=(230, 180, 50),
    )
    for s, x, y in (("PASSWD", 1030, 676), ("JMPR", 1030, 686), ("CDROM", 985, 703), ("J63", 975, 692), ("J65", 1036, 664), ("J69", 1127, 672), ("J66", 1074, 757), ("J67", 1063, 826), ("J76", 1361, 826),
                    ("J70", 1206, 912), ("J64", 948, 919), ("J44", 778, 1465), ("J71", 1210, 975), ("J72", 1206, 1136), ("J28", 480, 1866), ("J29", 480, 1933), ("J30", 432, 2004), ("J31", 480, 2067),
                    ("U55", 858, 2082), ("U62", 985, 2084), ("U59", 921, 2090), ("U66", 1053, 2020), ("U58", 978, 1872)):  # fmt: skip
        p.text(*lay.ph(x, y), s, 1.9, bold=False)
    r = p.rng
    for x, y, _ in lay.CANS:
        a, b = lay.ph(x, y)
        p.text(a + 6, b - 5.6, f"C{r.randint(220, 330)}", 1.3, bold=False)
    for q in lay.PARTS:
        if q[2] * q[3] > 40:
            p.text(q[0] - q[2] / 2, q[1] + q[3] / 2 + 2.6, f"U{r.randint(11, 72)}", 1.4, bold=False)
    for q in ((6, 6), (424, 6), (12, 432), (208, 432), (246, 100), (424, 244), (6, 250)):
        p.ring(*q, 4.0, 1.8)
    return p.done()


def video_board():
    """One of the two boards of the serial digital video option. Its chips are ESTIMATED: the photo shows only the front third."""
    p = Board(lay.VIDEOB, "sgi540_video", 4.0, "sgi540_video", 541)
    p.ground()
    p.smalls()
    for q in ((30, 30, 28, 28, 0, "qfp", 0, ("?",)), (70, 36, 20, 14, 0, "qfp", 0, ("?",)), (60, 80, 28, 28, 0, "qfp", 0, ("?",)), (26, 76, 12, 9, 0, "so:v", 0, ("?",)), (26, 96, 12, 9, 0, "so:v", 0, ("?",)),
              (30, 122, 13, 9, 0, "so:v", 0, ("?",)), (60, 122, 12, 10, 0, "so:v", 0, ("?",)), (80, 118, 9, 9, 0, "so:v", 0, ("?",))):  # fmt: skip
        p.chip(q)
    for i in range(5):
        p.rect(78 - i * 2.6, 128 + i * 4, 7, 4.4, ib.PLAIN["cap"], 0.3)
    p.line([(92, 118), (72, 146)], (222, 224, 220), 0.7)
    p.rect(30, 151, 60, 2, (52, 122, 70))
    p.rect(74, 151, 16, 2, (196, 70, 92))
    return p.done()


def regulator():
    p = Board(lay.VRMB, "sgi540_vrm", 5.0, "sgi540_vrm", 542)
    p.ground()
    p.smalls()
    p.fingers(6, 72, 55.6, 4.6, 2.54)
    for x in (14, 30, 46, 62):
        p.chip((x, 40, 10, 9, 0, "so:v", 0, ("?",)))
    for i in range(24):
        p.disc(8 + i * 2.7, 14 + (i % 3) * 5, 0.7, (190, 192, 186), 160)
    return p.done()


def dimm():
    class Size:
        size = lay.DIMM

    p = Painter(Size, "sgi540_dimm", 9.0, None, 54)
    p.ground()
    w, h = lay.DIMM
    n = 46
    for i in range(n):
        p.rect(3 + i * (w - 6) / (n - 1), h - 1.4, 0.8, 2.6, ib.GOLD, 0.1, 235)
    for x in (10, 29.5, 49):
        p.legs(x, 11, 9.4, 14, "h", 0.8, 1.3, 0.36)
        p.rect(x, 11, 9.4, 14.6, CHIP, 0.2)
        for v in (-2, 0.6):
            for j in range(7):
                p.rect(x + v, 11 + (j - 3) * 1.3, 0.9, p.rng.uniform(0.5, 1.0), (112, 114, 112))
    for x in (19.8, 39.2):
        for y in (5, 9, 13, 17):
            p.rect(x, y, 1.8, 1.0, LEG, 0, 160)
    return p.done()


def _blank(w, h, k, tone=(234, 236, 236)):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), tone)
    return im, art.ImageDraw.Draw(im)


def supply_label():
    """Label of the power supply, 66 x 134 mm, upside down in the machine; the serial number is left out."""
    k = 7
    im, d = _blank(66, 134, k)
    f = li._font

    def t(x, y, s, mm, bold=False):
        d.text((x * k, y * k), s, font=f(round(mm * k), bold), fill=INK)

    t(3, 2, "A20020", 4.4)
    t(38, 7.4, "MADE IN PHILIPPINES", 2.2)
    t(3, 10, "MAX CONTINUOUS OUTPUT POWER IS 587W", 2.4)
    t(36, 14, "OUTPUT:", 2.6)
    for i, (a, b) in enumerate(
        (("+3.43V", "44A MAX"), ("+5.1V", "37A MAX"), ("+12V", "32A MAX"), ("-12V", "0.55A MAX"), ("+5VSB", "1A MAX"))
    ):
        t(36, 17.6 + i * 3.4, a, 2.6)
        t(49, 17.6 + i * 3.4, b, 2.6)
    ni.marks(d, 5 * k, 38 * k, 8 * k, INK, ("sa", "ur", "tuv"))
    t(44, 37, "CE", 8, True)
    t(6, 50, "NOTE: TOTAL COMBINED POWER ON +3.43V", 2.3)
    t(6, 53.4, "AND +5.1V OUTPUT IS 238W MAX", 2.3)
    d.line([(0, 59 * k), (66 * k, 59 * k)], fill=(190, 192, 192), width=3)
    for y, name, text, wide in (
        (61, "SGI PART NO.", "060-0048-001", 50),
        (79, "DATE CODE", "9942", 20),
        (96, "REVISION NO.", "3", 10),
    ):
        t(5, y, name, 2.8)
        t(24, y + 3.6, text, 2.8)
        ni.bars(d, 5 * k, (y + 8) * k, wide * k, 7.4 * k, 20 + y, INK)
    for x in (12.6, 34, 57):
        d.line([(0, x * k), (66 * k, x * k)], fill=INK, width=2)
    return im.rotate(180)


def caution():
    """Yellow strip beside it, 22 x 66 mm."""
    k = 7
    im, d = _blank(22, 66, k, (244, 208, 28))
    f = li._font
    d.polygon([(11 * k, 1.6 * k), (17 * k, 11 * k), (5 * k, 11 * k)], fill=INK)
    d.text((11 * k, 7.8 * k), "!", font=f(6 * k), fill=(244, 208, 28), anchor="mm")
    for i, (a, rows) in enumerate((("CAUTION !", 5), ("ATTENTION !", 5), ("VORSICHT !", 6))):
        y = 13 + i * 17
        d.text((1.6 * k, y * k), a, font=f(round(2.7 * k)), fill=INK)
        for j in range(rows):
            d.line(
                [(1.6 * k, (y + 4.6 + j * 1.9) * k), ((19 - (j * 5) % 4) * k, (y + 4.6 + j * 1.9) * k)],
                fill=mix(INK, (244, 208, 28), 0.35),
                width=round(0.75 * k),
            )
    return im.rotate(180)


def hub():
    """Round label of the fan on the shelf, 40 mm."""
    k = 12
    im, d = _blank(40, 40, k, (33, 33, 35))
    d.ellipse((0, 0, 40 * k - 1, 40 * k - 1), fill=(222, 224, 228))
    d.ellipse((8 * k, 8 * k, 32 * k, 32 * k), fill=(40, 58, 120))
    for y in (17, 20, 23):
        d.rectangle((13 * k, (y - 0.8) * k, 27 * k, (y + 0.8) * k), fill=(222, 224, 228))
    for i in range(3):
        d.arc(
            [(2.4 + i * 1.7) * k, (2.4 + i * 1.7) * k, (37.6 - i * 1.7) * k, (37.6 - i * 1.7) * k],
            200,
            340,
            fill=(120, 124, 134),
            width=5,
        )
    return im


def cooler():
    k = 14
    im, d = _blank(24, 24, k, (33, 33, 35))
    d.ellipse((0, 0, 24 * k - 1, 24 * k - 1), fill=(24, 92, 160))
    d.arc([2 * k, 2 * k, 22 * k, 22 * k], 190, 350, fill=(200, 214, 226), width=7)
    for y in (10, 13, 16):
        d.rectangle((7 * k, y * k, 17 * k, (y + 1.2) * k), fill=(200, 214, 226))
    return im


def disk_label():
    """Top of a 3.5 inch Ultra2 SCSI disk, 84 x 56 mm. ESTIMATED: only its size and turns are known, so no maker is named."""
    k = 7
    im, d = _blank(84, 56, k)
    f = li._font
    for i, s in enumerate(("18 GB", "10,000 RPM", "Ultra2 SCSI  SCA")):
        d.text((4 * k, (3 + i * 7) * k), s, font=f(round((6 if i == 0 else 4) * k), i == 0), fill=INK)
    ni.marks(d, 54 * k, 5 * k, 7 * k, INK, ("ur", "tuv", "sa"))
    for i in range(2):
        ni.bars(d, 4 * k, (28 + i * 12) * k, 60 * k, 6 * k, 31 + i, INK)
    return im


def comb():
    """Front wall over a fan: round holes in rows, 116 mm across (figure 2-1)."""
    k = 5
    im, d = _blank(116, 116, k, (172, 178, 176))
    step = 7.2
    for j in range(-9, 10):
        for i in range(-9, 10):
            x, y = (i + (0.5 if j % 2 else 0)) * step, j * step * 0.866
            if x * x + y * y < 54**2:
                d.ellipse(
                    [(58 + x - 3.1) * k, (58 + y - 3.1) * k, (58 + x + 3.1) * k, (58 + y + 3.1) * k], fill=(18, 19, 21)
                )
    return im


def pins(nx, ny, tone=(150, 128, 90)):
    """Face of a socket: rows of contacts in bone-coloured plastic."""
    k = 8
    im, d = _blank(nx * 2.54, ny * 2.54, k, (206, 196, 168))
    for i in range(nx):
        for j in range(ny):
            x, y = (i + 0.5) * 2.54, (j + 0.5) * 2.54
            d.rectangle(((x - 0.6) * k, (y - 0.6) * k, (x + 0.6) * k, (y + 0.6) * k), fill=tone)
    return im


def pci_face():
    """PCI socket of 64 bits from above, 130 x 8.4 mm."""
    k = 9
    im, d = _blank(130, 8.4, k, (226, 212, 172))
    for a, b in ((3, 14), (17, 82), (85, 127)):
        d.rectangle((a * k, 3.4 * k, b * k, 5.0 * k), fill=(70, 56, 40))
        x = a + 0.8
        while x < b - 0.4:
            for y in (2.6, 5.8):
                d.rectangle((x * k, (y - 0.7) * k, (x + 0.55) * k, (y + 0.7) * k), fill=(120, 96, 62))
            x += 1.27
    return im


def ribbon(n):
    """Flat cable of n wires, much smoother than its shadow lines alone would make it."""
    im = ni.flat_cable(n, (164, 158, 154), (170, 48, 52))
    plain = art.Image.new("RGB", im.size, (164, 158, 154))
    d = art.ImageDraw.Draw(plain)
    d.rectangle((0, 0, 6, im.height), fill=(170, 48, 52))
    return art.Image.blend(im, plain, 0.72)


def artwork(a):
    galvanised(f"{a}/galv.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"main": main_board(), "video": video_board(), "regulator": regulator(), "dimm": dimm(), "label": supply_label(), "caution": caution(), "hub": hub(), "cooler": cooler(), "disk": disk_label(),
            "comb": comb(), "pins30": pins(30, 2), "pci": pci_face(), "perf": o2.perforated(), "ribbon": ribbon(40), "ribbon34": ribbon(34)}  # fmt: skip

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
    at.im.convert("RGB").save(f"{a}/sgi540_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/sgi540_shine.png")
    return {"inside": out}
