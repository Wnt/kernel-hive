"""Printed matter inside the ProFile: three circuit boards, labels and plain colours on one sheet.

Boards from the tables in `lisapro_layout`; labels redrawn in type after photographs, serial numbers left blank.
"""

import art
from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, mix, SILK
from machines.lisa import board_art as lb, inside_art as li
from machines.lisapro import layout as lay

SIZE = (3072, 2560)
TOP, UNDER = 6.6, 3.2
MASKS = {"pf_ctrl": (40, 104, 58), "pf_analog": (36, 140, 98), "pf_motor": (166, 132, 78)}
ib.MASK.update(MASKS)
ib.RIM.update({k: mix(v, (90, 170, 100), 0.3) for k, v in MASKS.items()})
lb.AXIAL.update(lay.AX)
PLANE = {"pf_ctrl": (112, 164, 104), "pf_analog": (24, 92, 70), "pf_motor": (40, 104, 74)}
GREEN, STICKER = (30, 140, 72), (212, 220, 216)
COLOURS = dict(li.COLOURS) | {
    "clip": ((150, 74, 36), 0), "plug": ((214, 86, 34), 0), "nylon": ((224, 222, 208), 0), "mica": ((62, 30, 24), 0),
    "yellowmet": ((184, 158, 96), 190), "stepper": ((96, 94, 90), 120), "braid": ((150, 152, 150), 160), "bluemark": ((36, 110, 190), 0),
}  # fmt: skip


class Board(lb.Lisa):
    def bus(self, y, x0, x1, n, step=1.05, bend=True):
        """Bundle of tracks that runs along the board with a small shift half way."""
        col = mix(self.mask, PLANE[self.name], 0.8)
        for i in range(n):
            a, b = y + i * step, y + i * step + (3.0 if bend else 0)
            m = x0 + (x1 - x0) * (0.42 + 0.03 * i)
            self.line([(x0 + i * 1.2, a), (m, a), (m + abs(b - a), b), (x1 - i * 1.6, b)], col, 0.42)

    def plane(self, pts, w):
        self.line(pts, PLANE[self.name], w)
        for x, y in (pts[0], pts[-1]):
            self.disc(x, y, w / 2, PLANE[self.name])

    def fan(self, table):
        """Short tracks from the legs of the chips to vias."""
        r, col = self.rng, mix(self.mask, PLANE[self.name], 0.8)
        for (x, y, w, h, _, kind, *_), _ in table:
            lying = kind.endswith("v")
            n = round(((w if lying else h) + 0.3) / 2.54)
            for s in (-1, 1):
                for i in range(n):
                    if r.random() < 0.35:
                        continue
                    t = (i - (n - 1) / 2) * 2.54
                    ln, up = r.uniform(2.5, 8), r.choice((-1.6, 0, 0, 1.6))
                    a = (x + t, y + s * (h / 2 + 0.6)) if lying else (x + s * (w / 2 + 0.6), y + t)
                    b = (a[0] + up, a[1] + s * ln) if lying else (a[0] + s * ln, a[1] + up)
                    if not (3 < b[0] < self.w - 3 and 3 < b[1] < self.h - 3):
                        continue
                    self.line([a, ((a[0], b[1] - s * abs(up)) if lying else (b[0] - s * abs(up), a[1])), b], col, 0.4)
                    self.disc(*b, 0.75, lb.TIN, 210)


def start(board, name, ppm=TOP, seed=3):
    p = Board(board, name, ppm, None, seed)
    p.name = name
    p.ground()
    return p


def controller():
    p = start(lay.CTRL, "pf_ctrl")
    c = lay._c
    P = [[(105, 480), (105, 1090), (105, 1500), (150, 1585), (640, 1585), (680, 1545), (1080, 1545), (1130, 1590), (1240, 1590)], [(105, 580), (1560, 580)], [(170, 455), (240, 535), (1690, 535), (1790, 440), (1790, 560)],
         [(145, 680), (245, 800), (1560, 780), (1690, 760), (1730, 590), (1790, 560)], [(105, 885), (180, 885), (210, 855), (1540, 855)], [(145, 985), (200, 1030), (640, 1030), (700, 1050), (1080, 1050), (1110, 1030), (1560, 1030), (1655, 955)],
         [(105, 1105), (1690, 1105), (1760, 1140)], [(530, 1290), (690, 1330), (1130, 1300), (1760, 1300), (1755, 1540), (1700, 1590)], [(600, 320), (1070, 320), (1110, 290), (1700, 290)], [(1100, 490), (1620, 490)]]  # fmt: skip
    for run in P:
        p.plane([c(*q) for q in run], 2.3)
    for y, n in ((545, 5), (800, 8), (1062, 7), (1340, 5)):
        p.bus(c(0, y)[1], 18, 205, n)
    for i in range(10):
        p.line(
            [c(1560 + 8 * i, 800 + 30 * i), c(1760, 800 + 30 * i), c(1850, 770 + 30 * i)],
            mix(p.mask, PLANE["pf_ctrl"], 0.8),
            0.42,
        )
    p.line([c(190, 1620), c(1400, 1620)], PLANE["pf_ctrl"], 0.5)
    p.fan(lay.CTRL_CHIPS)
    for x, y in ((670, 0), (730, 0)):  # unused pads
        for y0 in (600, 866):
            for i in range(9):
                p.rect(*c(x, y0 + 20.5 * i), 2.6, 1.0, lb.TIN, 0.4, 210)
    a, b = c(1845, 755)
    d, e = c(1930, 1100)
    p.rect((a + d) / 2, (b + e) / 2, d - a, e - b, (128, 118, 60))
    for i in range(17):
        if i != 11:
            p.rect((a + d) / 2, b + (i + 0.5) * (e - b) / 17, d - a - 0.3, 1.7, GOLD, 0, 235)
    p.rect(*c(1905, 215), 12, 6, p.mask)
    for x, y in lay.CTRL_HOLES:
        p.ring(x, y, 3.1, 1.9)
    p.rect(*c(583, 215), 51.5, 9.4, (168, 104, 62), 0.4)
    lb._fill(p, lay.CTRL_CHIPS, lay.CTRL_AXIAL, (), ())
    for x, y, s in lay.CTRL_NAMES:
        p.text(x, y, s, 1.5, 90)
    for x, y, w, h in lay.CTRL_SIPS:
        p.rect(x, y, w, h, (30, 30, 32), 0.2)
    p.apple(*c(1495, 220), 2.6)
    p.text(*c(1485, 253), "656-0102-", 1.9)
    p.rect(*c(1578, 253), 5.4, 3.6, STICKER)
    p.text(*c(1510, 288), "\u00a9 APPLE  1981", 2.0)
    p.text(*c(662, 1655), "\u00a9 APPLE  1981", 2.2)
    p.text(*c(927, 1657), "820-0055-B", 2.1)
    for s, x, y in (
        ("P1", 583, 285),
        ("P2", 1812, 748),
        ("P3", 1793, 280),
        ("P4", 1767, 1563),
        ("P5", 1396, 1605),
        ("XTAL", 1697, 1660),
        ("TP1", 1792, 1047),
    ):
        p.text(*c(x, y), s, 1.6, 90 if s == "XTAL" else 0)
    x, y = c(1478, 1618)
    p.d.rectangle(p.box(x, y, 13, 8.2), outline=SILK, width=3)
    p.pins(x, y, 5, 2, 2.54, 2.54)
    p.rect(*c(1642, 1622), 10.4, 15, (176, 176, 170), 1, 120)
    for i, s in enumerate(("1970017", "10.000", "N D K")):
        p.text(c(1642, 0)[0] + (i - 1) * 2.7, c(0, 1622)[1], s, 1.7, 90, (50, 50, 52))
    return p.done()


def analog():
    p = start(lay.ANALOG, "pf_analog", TOP, 8)
    a = lay._a
    # darker fields between the copper planes
    for x, y, w, h in (
        (300, 440, 270, 720),
        (560, 300, 170, 330),
        (920, 480, 560, 760),
        (1370, 480, 300, 620),
        (560, 1090, 720, 330),
        (1260, 1100, 640, 260),
        (1100, 150, 420, 130),
    ):
        p.rect(*a(x, y), w / 8.7, h / 8.7, PLANE["pf_analog"], 3)
    p.fan(lay.ANALOG_CHIPS)
    lb._fill(p, lay.ANALOG_CHIPS, lay.ANALOG_AXIAL, (), ())
    for x, y, w, h in lay.ANALOG_SIPS:
        p.rect(x, y, w, h, (34, 108, 190), 0.2)
    p.rect(*a(1210, 990), 21, 2.4, (222, 220, 210), 0.2)
    for x, y, w, h in lay.ANALOG_MICA:
        p.rect(x, y, w, h, (62, 30, 24), 1.6)
    p.disc(*a(1190, 312), 4.6, (52, 52, 50))
    p.rect(*a(1190, 325), 6, 4.4, (236, 190, 30), 1.6)
    p.rect(*a(1212, 300), 3, 4, (36, 80, 180), 1)
    for x, y in ((483, 1062), (1628, 1088)):
        p.disc(*a(x, y), 2.6, (206, 204, 194), 150)
    for x, y in lay.ANALOG_SCREWS:
        p.ring(x, y, 4.2, 1.6)
    x0, x1 = lay.J2
    p.d.rectangle(p.box((x0 + x1) / 2, 5.2, x1 - x0 + 8, 13), outline=SILK, width=3)
    p.disc(*a(1793, 283), 3, (40, 150, 96))
    word = Board(lay.Board((70, 26), (0, 0, 0)), "pf_analog", TOP, None, 1)
    word.d.rectangle((0, 0, word.im.width, word.im.height), fill=(0, 0, 0))
    word.apple(38, 5, 2.2)
    word.text(38, 11.5, "656-0101-", 2.1)
    word.text(36, 17, "\u00a9 APPLE  1981", 2.1)
    t = word.im.rotate(180).convert("L").point(lambda v: 255 if v > 120 else 0)
    p.im.paste(SILK, (round(a(610, 0)[0] * p.k), round(a(0, 830)[1] * p.k)), t)
    p.text(*a(1625, 118), "PROFILE ANALOG BOARD", 2.2, 180)
    p.text(*a(170, 540), "MADE IN SINGAPORE", 2.4, 270, (20, 60, 46))
    return p.done()


def motor():
    p = start(lay.MOTOR, "pf_motor", TOP, 5)
    r = p.rng
    for _ in range(46):
        x, y = r.uniform(4, 150), r.uniform(3, 39)
        p.line(
            [(x, y), (x + r.uniform(4, 16), y), (x + r.uniform(8, 18), y + r.uniform(-5, 5))], PLANE["pf_motor"], 0.8
        )
    for _ in range(70):
        p.disc(r.uniform(4, 152), r.uniform(3, 39), 0.8, lb.TIN, 210)
    lb._fill(p, lay.MOTOR_CHIPS, lay.MOTOR_AXIAL, (), ())
    p.text(84, 2.6, "SEAGATE TECHNOLOGY", 1.7, 0, (230, 200, 120))
    p.rect(14, 5, 3.6, 8, (176, 174, 166), 0.4)
    p.rect(74, 30, 6, 11, (222, 222, 212), 0.4)
    return p.done()


def back(board, name, chips, axial):
    """Solder side: the legs of every part, mirrored."""
    r = Board(board, name, UNDER, None, 14)
    r.name = name
    r.ground()
    w = board.size[0]
    for (x, y, cw, ch, _, kind, *_), _ in chips:
        lying = kind.endswith("v")
        n = round(((cw if lying else ch) + 0.3) / 2.54)
        for s in (-1, 1):
            for i in range(n):
                t = (i - (n - 1) / 2) * 2.54
                q = (x + t, y + s * (ch + 1.2) / 2) if lying else (x + s * (cw + 1.2) / 2, y + t)
                if r.rng.random() < 0.7:
                    r.line(
                        [(w - q[0], q[1]), (w - q[0] + r.rng.uniform(-14, 14), q[1] + r.rng.uniform(-6, 6))],
                        mix(r.mask, PLANE[name], 0.7),
                        0.6,
                    )
                r.disc(w - q[0], q[1], 0.86, lb.TIN, 215)
    for kind, x, y, up in axial:
        o = lb.AXIAL[kind][3] / 2
        for s in (-1, 1):
            r.disc(w - x + (0 if up else s * o), y + (s * o if up else 0), 0.86, lb.TIN, 215)
    return r.done()


# --- labels -------------------------------------------------------------------------


def lines(d, x, y, step, words, size, ink, anchor="ms", bold=True):
    for i, s in enumerate(words):
        d.text((x, y + i * step), s, font=li._font(size, bold), fill=ink, anchor=anchor)


def fragile():
    """Glass label, 60 x 95 mm."""
    im = art.Image.new("RGB", (480, 760), STICKER)
    d = art.ImageDraw.Draw(im)
    ink = (34, 40, 50)
    lines(d, 240, 66, 62, ("FRAGILE", "ZERBRECHLICH"), 52, ink)
    d.rectangle((32, 144, 448, 590), outline=ink, width=20)
    d.pieslice((150, 60, 330, 420), 0, 180, fill=ink)
    d.rectangle((150, 190, 330, 242), fill=ink)
    d.polygon([(262, 190), (300, 262), (262, 290), (292, 338), (318, 300), (318, 250), (300, 190)], fill=STICKER)
    d.polygon([(228, 400), (252, 400), (250, 520), (230, 520)], fill=ink)
    d.polygon([(230, 505), (250, 505), (322, 552), (158, 552)], fill=ink)
    lines(d, 240, 660, 60, ("FR\u00c1GIL",), 52, ink)
    return im


def seagate_mark(d, x, y, s, ink):
    for k in (-0.3, 0.3):
        d.arc(
            (x + k * s - s * 0.42, y - s * 0.5, x + k * s + s * 0.3, y + s * 0.05),
            60,
            330,
            fill=ink,
            width=max(2, round(s * 0.12)),
        )
        d.arc(
            (x + k * s - s * 0.3, y - s * 0.05, x + k * s + s * 0.42, y + s * 0.5),
            240,
            510,
            fill=ink,
            width=max(2, round(s * 0.12)),
        )


def warning():
    """Green warning on the lid, 62 x 58 mm."""
    im = art.Image.new("RGB", (620, 580), STICKER)
    d = art.ImageDraw.Draw(im)
    lines(d, 310, 58, 42, ("DELICATE EQUIPMENT", "HANDLE WITH CARE", "HEAD/DISC DAMAGE", "MAY OCCUR"), 38, GREEN)
    d.text((310, 274), "WARNING", font=li._font(62), fill=GREEN, anchor="ms")
    for x in (80, 540):
        seagate_mark(d, x, 252, 54, GREEN)
    lines(
        d,
        310,
        336,
        41,
        (
            "PRODUCT WARRANTY",
            "WILL BE VOID IF THE",
            "DISC COVER IS REMOVED",
            "OR IF THE DRIVE",
            "EXPERIENCES SHOCKS",
            "IN EXCESS OF 20 G'S.",
        ),
        37,
        GREEN,
    )
    return im


def interrupter():
    im = art.Image.new("RGB", (260, 400), STICKER)
    d = art.ImageDraw.Draw(im)
    lines(d, 130, 62, 0, ("WARNING",), 40, GREEN)
    d.line((40, 78, 220, 78), fill=GREEN, width=4)
    lines(d, 130, 130, 38, ("DO NOT", "ROTATE", "INTERRUPTER"), 32, GREEN)
    d.polygon([(40, 238), (80, 220), (80, 232), (216, 232), (216, 246), (80, 246), (80, 256)], fill=GREEN)
    lines(d, 130, 296, 38, ("HEAD/DISC", "DAMAGE MAY", "RESULT"), 32, GREEN)
    return im


def seagate():
    """Rating label on the side of the drive, 84 x 30 mm."""
    im = art.Image.new("RGB", (840, 300), (200, 214, 208))
    d = art.ImageDraw.Draw(im)
    seagate_mark(d, 70, 60, 62, GREEN)
    d.text((500, 78), "Seagate Technology", font=li._font(62), fill=GREEN, anchor="ms")
    d.text((500, 150), "MODEL ST - 506", font=li._font(40), fill=GREEN, anchor="ms")
    d.text((300, 212), "SERIAL NO.", font=li._font(34), fill=GREEN, anchor="ms")
    d.line((410, 214, 640, 214), fill=GREEN, width=3)
    d.text((720, 212), "MLC", font=li._font(38), fill=GREEN, anchor="ms")
    d.text((430, 270), "ASSEMBLED IN U.S.A., SCOTTS VALLEY, CA.", font=li._font(33), fill=GREEN, anchor="ms")
    return im


def volts():
    im = art.Image.new("RGB", (420, 100), (206, 58, 36))
    art.ImageDraw.Draw(im).text((210, 76), "115 VOLTS", font=li._font(66), fill=(238, 232, 220), anchor="ms")
    return im


def astec():
    im = art.Image.new("RGB", (360, 120), (228, 226, 216))
    d = art.ImageDraw.Draw(im)
    d.text((30, 78), "ASTEC", font=li._font(34), fill=li.INK, anchor="ls")
    for i in range(6):
        d.line((34 + i * 18, 42, 46 + i * 18, 18), fill=(200, 40, 50), width=9)
    lines(d, 176, 32, 25, ("AA11771B", "MADE IN HONG KONG", "115V-1.0A  50/60 HZ"), 15, li.INK, "ls")
    return im


def supply_warning():
    im = art.Image.new("RGB", (560, 300), (196, 40, 38))
    d = art.ImageDraw.Draw(im)
    ink = (240, 226, 216)
    lines(d, 280, 62, 0, ("WARNING",), 34, ink, "ms", False)
    lines(d, 30, 116, 30, ("UNDER NO CIRCUMSTANCES IS THIS CASE TO", "BE OPENED. THIS POWER SUPPLY IS NOT", "USER-SERVICEABLE AND THERE ARE DAN-",
                           "GEROUS HIGH VOLTAGES INSIDE THE POWER", "SUPPLY CASE."), 23, ink, "ls", False)  # fmt: skip
    return im


def artwork(a):
    li.galvanised(f"{a}/galv.png")
    at, shine, out = art.Atlas(*SIZE, (40, 40, 40, 255), 8), art.Image.new("L", SIZE, 0), {}
    pics = {
        "ctrl": controller(), "analog": analog(), "motor": motor(), "analog_under": back(lay.ANALOG, "pf_analog", lay.ANALOG_CHIPS, lay.ANALOG_AXIAL),
        "ctrl_under": back(lay.CTRL, "pf_ctrl", lay.CTRL_CHIPS, lay.CTRL_AXIAL), "motor_under": back(lay.MOTOR, "pf_motor", lay.MOTOR_CHIPS, lay.MOTOR_AXIAL),
        "fragile": fragile(), "warning": warning(), "interrupter": interrupter(), "seagate": seagate(), "volts": volts(), "astec": astec(), "supply_warning": supply_warning(),
        "ribbon": li.ribbon(34),
    }  # fmt: skip
    size = {}
    # shelf by shelf, tallest first
    for name in (
        "ctrl",
        "analog",
        "fragile",
        "ctrl_under",
        "warning",
        "analog_under",
        "interrupter",
        "seagate",
        "supply_warning",
        "motor",
        "volts",
        "motor_under",
        "astec",
        "ribbon",
    ):
        pic = pics[name]
        pic, metal = pic if isinstance(pic, tuple) else (pic, None)
        size[name] = pic.width / pic.height
        out[name] = r = at.add(pic.convert("RGBA"))
        if metal:
            shine.paste(metal, (round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])))
    for name, (c, gloss) in COLOURS.items():
        r = at.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        x, y = round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / SIZE[0], 6 / SIZE[1]
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/lisapro_boards.png")
    half = shine.resize((SIZE[0] // 2, SIZE[1] // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/lisapro_shine.png")
    return {"insides": out, "aspect": size}
