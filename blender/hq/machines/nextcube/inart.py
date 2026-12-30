"""Pictures for the inside of the NeXTcube on one sheet: both boards from `nextcube_layout`, the backplane, the memory
modules and the labels of supply and disk. Drawn from photographs; serial numbers are left out, bars spell nothing."""

import json
import os

import art
from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, LEG, mix
from machines.next import art as next_art, board_art as nb, inside_art as ni
from machines.nextcube import layout as lay
from machines.next.board_art import BARE, CREAM, PURPLE

SIZE = (4096, 3328)
TOP, UNDER = 7.0, 2.6
MASKS = {"ncube": (56, 50, 45), "ndim": (62, 50, 40)}
CERAMIC = (122, 96, 98)  # the violet brown of Intel's and Brooktree's ceramic
BROWN = (74, 50, 50)
WHITE = (226, 226, 220)
COLOURS = ni.COLOURS | {
    "ncube": (MASKS["ncube"], 0), "ndim": (MASKS["ndim"], 0), "ceramic": (CERAMIC, 0), "brownchip": (BROWN, 0), "creamdark": ((150, 142, 118), 0), "guide": ((25, 25, 27), 40), "steel": ((182, 184, 182), 205),
    "ribbonblack": ((34, 34, 36), 20), "modblack": ((26, 34, 30), 0), "cast": ((118, 119, 123), 60),
}  # fmt: skip

ib.POINTS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json"))))
for _n, _c in MASKS.items():
    ib.MASK[_n], ib.RIM[_n] = _c, mix(_c, (128, 112, 76), 0.45)
ib.MASK["simm30"], ib.RIM["simm30"] = (24, 92, 60), (40, 110, 76)
ib.MASK["simm72"], ib.RIM["simm72"] = (26, 34, 30), (60, 80, 60)
ib.MASK["bus"], ib.RIM["bus"] = (46, 44, 38), (110, 104, 70)


class Board(nb.Next):
    def pga(self, x, y, side, tone=PURPLE, lid=0.0, gold=True, lines=(), ink=(84, 78, 70)):
        """Ceramic pin-grid chip with its metal lid."""
        self.grid(x, y, side, 2.54, tone)
        if lid:
            self.rect(x, y, lid, lid, (206, 176, 110), 0.3, 235)
            self.rect(x, y, lid - 3 * (not gold), lid - 3 * (not gold), (206, 160, 74) if gold else (206, 196, 172), 0.3, 235 if gold else 130)
            self.rect(x - side / 2 + 3, y + side / 2 - 3, 1.8, 1.8, GOLD, 0.5, 235)
            for i, s in enumerate(lines):
                self.text(x, y + (i - (len(lines) - 1) / 2) * 3, s, 1.5, 0, ink, bold=False)

    def stand(self, x, y, w, h, dark=0.55):
        self.rect(x, y, w, h, mix(self.mask, (0, 0, 0), dark), 0.6)

    def rows(self, x, y, n, across, pitch=2.54, gap=2.54):
        """Two staggered rows of soldered legs."""
        for i in range(n):
            for s in (-1, 1):
                u, v = (i - (n - 1) / 2) * pitch, s * gap / 2
                self.disc(*((x + u, y + v) if across else (x + v, y + u)), 0.4, mix(BARE, self.mask, 0.3), 170)

    def tracks(self, runs):
        tone = mix(self.mask, (166, 104, 64), 0.42)
        for x0, y0, x1, y1, n in runs:
            for i in range(n):
                o = i * 0.8
                q = [(x0 + o, y0), (x1 + o, y1)] if x0 == x1 else [(x0, y0 + o), (x1, y1 + o)]
                e = 1.6 + 0.3 * i
                self.line([*q, (q[-1][0] + e, q[-1][1] + e)], tone, 0.24)

    def finish(self, rail, cans, teal=()):
        self.smalls()
        for x, y, d, *_ in cans:
            self.stand(x, y, d + 1.2, d + 1.2, 0.4)
        for x, y in teal:
            self.rect(x, y, 3.4, 4, LEG, 0.2, 200)
            self.rect(x, y, 3.4, 2.6, (40, 150, 140), 0.2)
        for y in lay.RAIL_Y:
            self.rect(rail, y, 5, 10, BARE, 2.4, 220)


def cpu():
    p = Board(lay.CPU, "ncube", TOP, "ncube", 21)
    p.ground()
    p.tracks(((118, 8, 118, 90, 7), (116, 130, 130, 130, 11), (62, 146, 62, 190, 3), (116, 150, 131, 150, 9), (120, 196, 176, 196, 6), (150, 20, 150, 34, 4), (178, 208, 178, 256, 3), (12, 146, 12, 170, 3), (30, 184, 30, 198, 5), (186, 140, 186, 176, 4), (62, 194, 112, 194, 3), (132, 6, 150, 6, 3)))
    for x in lay.SIMM30:
        p.stand(x, lay.SIMM30_Y[0], 7, 97)
    for x, y in lay.ZIPS:
        p.stand(x, y, 35, 4.4)
        p.rows(x, y, 13, True)
    p.finish(lay.RAIL, lay.CANS, lay.TEAL)
    for i in range(6):  # contacts at the front edge
        p.rect(4.6, 134 + i * 4, 7, 1.7, BARE, 0.2, 200)
    for i in range(14):
        for j in range(2):
            p.rect(192 + i * 2.3, 214.6 + j * 2.6, 1.5, 1.5, BARE, 0.2, 200)
    for q in lay.CPU_PARTS:
        p.part(q)
    p.rect(215, 226, 20, 13, (150, 154, 152), 1.6, 200)  # clock of the picture, in its blue can
    p.rect(215, 226, 17, 10, (112, 158, 196), 1.2, 60)
    p.text(215, 226, "100.000 MHz", 1.7, 180, (40, 56, 80), bold=False)
    x, y, n = lay.ROM
    ln = n / 2 * 2.54
    p.rect(x, y, 18, ln + 1.6, (28, 28, 30), 0.3)
    for i in range(n // 2):
        for s in (-1, 1):
            p.rect(x + s * 7.7, y + (i - (n / 2 - 1) / 2) * 2.54, 1.9, 1.2, LEG, 0, 200)
    p.rect(x, y, 13.6, ln + 0.6, (44, 43, 46), 0.4)
    p.rect(x, y - 4, 11.6, 21, WHITE, 1.2)
    for dx, s in ((3.0, "NeXT Computer,"), (0, "Inc. © 1991"), (-3.0, "Rev 2.4 v65")):
        p.text(x + dx, y - 4, s, 1.7, -90, (60, 58, 58), bold=False, fit=18)
    for (x, y, s), lines in zip(lay.GRIDS, (("F  JAPAN", "MB610313", "8910 Q43", "62.AC"), ("F  JAPAN", "MB600310", "8940 Q56", "63.AB")), strict=True):
        p.pga(x, y, s, PURPLE, 24, False, lines)
    p.pga(*lay.DSP, PURPLE, 24, True, ("DSP56001RC20", "2C21T", "DEWF9149"), (96, 66, 30))
    x, y, s = lay.PROC
    p.pga(x, y, s)
    p.rect(x + s / 2 - 4.4, y - s / 2 + 1.8, 4.6, 0.9, GOLD, 0, 235)
    p.rect(x + s / 2 - 6.4, y - s / 2 + 3.4, 0.9, 4.2, GOLD, 0, 235)
    p.text(x + s / 2 - 2.4, y + 2, "XC68040RC25B", 1.6, -90, nb.INK, bold=False)
    x, y, s = lay.BUS_CHIP
    p.grid(x, y, s, 2.54, BROWN)
    p.rect(x, y, 16, 16, mix(BROWN, (255, 255, 255), 0.08), 0.8)
    p.text(x - 4, y, "VLSI", 2.6, 90, (190, 170, 170))
    for i, s in enumerate(("VGC7614-0001", "9121-AO", "KOREA")):
        p.text(x + i * 2.2, y, s, 1.1, 90, (190, 170, 170), bold=False)
    x, y, w, h = lay.SLOT
    p.slot(x, y, w, h, CREAM, 72)
    x, y, w, h, *_ = lay.SINKS[1]
    p.rect(x, y, w + 2, h + 2, PURPLE, 0.4)
    return p.done()


def nd():
    p = Board(lay.ND, "ndim", TOP, "ndim", 33)
    p.ground()
    p.tracks(((86, 10, 86, 130, 6), (112, 40, 112, 120, 4), (64, 134, 64, 178, 5), (30, 184, 100, 184, 4), (125, 116, 125, 214, 7), (166, 214, 182, 214, 5), (112, 228, 125, 228, 8), (156, 14, 156, 104, 4), (186, 46, 186, 78, 3), (70, 219, 110, 219, 4)))
    for x in lay.ND_SIMM:
        p.stand(x, lay.ND_SIMM_Y[0], 9, 118)
    for x, y in lay.VRAM:
        p.stand(x, y, 5, 37)
        p.rows(x, y, 14, False)
    p.finish(lay.ND_RAIL, (*lay.ND_CANS, *((x, y, d) for x, y, d in lay.CHOKES)))
    x, y, s = lay.EMPTY  # holes for a pin-grid chip, tinned, nothing in them: ESTIMATE
    for i in range(15):
        for j in range(15):
            if min(i, j, 14 - i, 14 - j) < 3:
                p.disc(x + (i - 7) * 2.54, y + (j - 7) * 2.54, 0.55, BARE, 190)
    p.d.rectangle(p.box(x, y, s, s), outline=ib.SILK, width=max(1, round(0.16 * p.k)))
    for q in lay.ND_PARTS:
        p.part(q)
    p.pga(*lay.GATE, PURPLE, 25, True)
    x, y, s = lay.I860
    p.grid(x, y, s, 2.54, CERAMIC)
    p.text(x - 11, y - 4, "intel", 4.4, 90, (236, 234, 232))
    p.text(x - 4, y, "i860", 5.4, 90, (236, 234, 232))
    for i, s in enumerate(("A80860XR-33",)):
        p.text(x + 5 + i * 3, y, s, 1.5, 90, (70, 52, 56), bold=False)
    x, y, s = lay.RAMDAC
    p.grid(x, y, s, 2.54, mix(CERAMIC, (150, 140, 140), 0.5))
    p.text(x + 2, y - 3, "Bt", 4.2, 180, (232, 230, 228))
    p.text(x + 2, y + 4, "Bt463", 2.0, 180, (232, 230, 228), bold=False)
    x, y, s = lay.BUS_CHIP
    p.grid(33, 243, s, 2.54, BROWN)
    p.rect(33, 243, 16, 16, mix(BROWN, (255, 255, 255), 0.08), 0.8)
    return p.done()


def under(which):
    """Solder side: only the feet of the known parts. ESTIMATED but for the words, which a photograph of the 040 board shows."""
    board, name = (lay.CPU, "ncube") if which == "cpu" else (lay.ND, "ndim")
    p = Board(board, name, UNDER, None, 22)
    p.ground()
    w = board.size[0]
    copper = mix(p.mask, (176, 104, 60), 0.6)
    for _ in range(420):  # tracks
        x, y, n = p.rng.uniform(5, w - 5), p.rng.uniform(5, board.size[1] - 5), p.rng.uniform(5, 30)
        up = p.rng.random() < 0.5
        p.line([(x, y), (x, min(y + n, 266)) if up else (min(x + n, w - 4), y)], copper, 0.25)
        p.disc(x, y, 0.45, (176, 120, 80), 120)
    grids = (*lay.GRIDS, lay.DSP, lay.PROC, lay.BUS_CHIP) if which == "cpu" else (lay.GATE, lay.I860, lay.RAMDAC, lay.EMPTY, (33, 243, 40))
    for x, y, s in grids:
        n = int(s / 2.54)
        for i in (0, 1, 2, n - 3, n - 2, n - 1):
            o = (i - (n - 1) / 2) * 2.54
            p.pins(w - x + o, y, 1, n, 2.54, 2.54)
            p.pins(w - x, y + o, n, 1, 2.54, 2.54)
    if which == "cpu":
        for x in lay.SIMM30:
            p.pins(w - x, lay.SIMM30_Y[0], 1, 30, 2.54, 2.54)
        for x, y in lay.ZIPS:
            p.pins(w - x, y, 13, 2, 2.54, 2.54)
        for x, y, n in lay.HEADERS:
            p.pins(w - x, y, 2, n, 2.54, 2.54)
        x, y, _ = lay.GRIDS[1]
        cube = next_art.cube_white(round(8 * p.k))
        p.im.paste((214, 128, 84), (round((w - x - 4) * p.k), round((y - 13) * p.k)), cube.getchannel("A"))
        for i, s in enumerate(("© 1990", "NeXT INC", "MADE IN USA", "PN-1698.AE")):
            p.text(w - x, y + i * 3.4, s, 2.2, 0, (214, 128, 84), bold=False)
    else:
        for x in lay.ND_SIMM:
            p.pins(w - x, lay.ND_SIMM_Y[0], 2, 36, 2.54, 2.54)
        for x, y in lay.VRAM:
            p.pins(w - x, y, 2, 14, 2.54, 2.54)
    y0, y1 = lay.BUS
    p.pins(w - 8, (y0 + y1) / 2, 4, 32, 2.0, 2.5)
    return p.done()


def simm30():
    """30-way module of 4 MB, 89 x 20 mm, chips on one face."""

    class Size:
        size = (89.0, 20.0)

    p = ib.Painter(Size, "simm30", 8.0, None, 5)
    p.ground()
    for i in range(30):
        p.rect(7.6 + i * 2.54, 18.6, 1.8, 2.6, GOLD, 0.2, 235)
    for i in range(8):
        x = 7.4 + i * 10.6
        p.legs(x, 8.0, 7.8, 13, "h", 1.27, 0.8, 0.5)
        p.rect(x, 8.0, 7.8, 13, ib.CHIP, 0.2)
        p.marking(x, 8.0, 7.8, 13, 90, ("TC514100", "J-80", "9122"), (170, 172, 168))
    return p.done()


def simm72():
    """72-way module of the NeXTdimension: the face to the rear is bare and carries its type in white."""

    class Size:
        size = (107.95, 25.4)

    p = ib.Painter(Size, "simm72", 8.0, None, 6)
    p.ground()
    for i in range(72):
        p.rect(6.4 + i * 1.27 + (2.2 if i > 35 else 0), 23.8, 0.95, 2.9, GOLD, 0.2, 235)
    for x in (3.2, 104.7):
        p.hole(x, 10.2, 1.6)
    p.text(74, 7, "MH25632BJ-8", 2.0, 0, WHITE)
    p.text(74, 10.6, "JAPAN 9385G03", 2.0, 0, WHITE)
    return p.done()


def backplane():
    """Bare side with its long tracks, four double rows of pins for the sockets and one row for the supply."""
    x0, x1, z0, z1 = lay.BACK

    class Size:
        size = (x1 - x0, z1 - z0)

    p = ib.Painter(Size, "bus", 4.4, None, 7)
    p.d.rectangle((0, 0, p.im.width, p.im.height), fill=p.rim)
    w, h = Size.size
    p.rect(w / 2, h / 2, w - 2.4, h - 2.4, p.mask, 0.8)
    for i in range(32):
        p.line([(22, 16 + i * 1.9), (w - 22, 16 + i * 1.9)], mix(p.mask, (150, 140, 110), 0.42), 0.4)
    for x in lay.PLACES:
        for d in (-4, -1.3, 1.3, 4):
            for i in range(30):
                p.disc(x - x0 + 6 + d, 5 + i * 2.62, 0.5, BARE, 220)
    p.pins(w / 2, h - 9, 28, 2, 2.54, 2.54)
    for x, y in ((w * 0.3, 5.5), (w * 0.64, 5.5), (26, 60), (w - 30, 60), (w / 2, 78)):
        p.ring(x, y, 3.6, 2.2)
    return p.done()


def supply_label():
    """84 x 38 mm: the plate of the supply of a 1991 cube; the strip that carried the number stays blank."""
    k = 9
    im = art.Image.new("RGB", (84 * k, 38 * k), (44, 44, 50))
    d = art.ImageDraw.Draw(im)
    f, pale = ni.li._font, (222, 222, 222)
    rows = ((3, 3, ("INPUT", "AC100-120V, 5A", "AC220-240V, 3A", "50/60Hz"), 2.0), (28, 11.4, ("NeXT Part No: 983", "Sony Model No. CR-61C", "Sony Part No. 68-1079-02", "Made in Japan"), 1.8),
            (66, 3, ("OUTPUT", "+5V 20A", "+12V 6A", "-12V 3A"), 2.0))  # fmt: skip
    for x, y, lines, mm in rows:
        for i, s in enumerate(lines):
            d.text((x * k, (y + i * mm * 1.5) * k), s, font=f(round(mm * 1.36 * k), False), fill=pale)
    cube = next_art.cube_white(round(6.4 * k))
    im.paste(cube, (round(38 * k), round(1.6 * k)), cube)
    ni.marks(d, 4 * k, 17 * k, 6 * k, pale, ("ur", "tuv"))
    ni.marks(d, 67 * k, 15.4 * k, 6 * k, pale, ("sa",))
    d.text((66 * k, 22 * k), "LEVEL 3", font=f(round(1.8 * k), False), fill=pale)
    d.rectangle((14 * k, 25.4 * k, 70 * k, 38 * k), fill=(226, 226, 222))
    ni.bars(d, 20 * k, 31 * k, 44 * k, 5.4 * k, 3)
    return im


def disk_label():
    """Seagate's paper on the hard disk, 96 x 55 mm."""
    k = 8
    im = art.Image.new("RGB", (96 * k, 55 * k), (230, 230, 226))
    d = art.ImageDraw.Draw(im)
    f, ink = ni.li._font, (40, 42, 48)
    d.text((26 * k, 2.4 * k), "Seagate", font=f(round(5 * k)), fill=ink)
    d.text((22 * k, 8 * k), "Seagate Technology, Inc.", font=f(round(2.2 * k), False), fill=ink)
    ni.marks(d, 60 * k, 3 * k, 6 * k, ink, ("ur", "sa"))
    for y, head, s in ((12, "MODEL NUMBERS", "ST41200N"), (18.4, "", "94601-12G")):
        d.text((4 * k, y * k), head, font=f(round(1.6 * k), False), fill=ink)
        d.text((4 * k, (y + 1.8) * k), s, font=f(round(4.6 * k)), fill=ink)
    d.text((4 * k, 25.6 * k), "PART NUMBER", font=f(round(1.6 * k), False), fill=ink)
    ni.bars(d, 4 * k, 28 * k, 42 * k, 5 * k, 4, ink)
    d.text((52 * k, 13 * k), "LOT NUMBER", font=f(round(1.6 * k), False), fill=ink)
    ni.bars(d, 52 * k, 15.4 * k, 34 * k, 4 * k, 5, ink)
    d.text((52 * k, 22 * k), "SERIAL NUMBER", font=f(round(1.6 * k), False), fill=ink)
    d.text((4 * k, 37 * k), "ONE OR MORE PATENTS MAY APPLY", font=f(round(1.8 * k), False), fill=ink)
    d.text((4 * k, 48 * k), "MADE IN SINGAPORE", font=f(round(1.9 * k)), fill=ink)
    return im


def perforated():
    """Lid of the supply over its rear end: bright sheet full of round holes, 143 x 78 mm."""
    k = 8
    im = art.Image.new("RGB", (143 * k, 78 * k), (190, 192, 190))
    d = art.ImageDraw.Draw(im)
    for j in range(13):
        for i in range(24):
            x, y = 7 + i * 5.6 + (j % 2) * 2.8, 5 + j * 5.0
            if x < 137:
                d.ellipse([v * k for v in (x - 1.9, y - 1.9, x + 1.9, y + 1.9)], fill=(26, 27, 28))
    for i in range(6):
        d.rounded_rectangle([v * k for v in (9 + i * 21, 70, 26 + i * 21, 74)], 2 * k, fill=(26, 27, 28))
    return im


def controller():
    """Green board on the rear end of the disk, 140 x 48 mm: dense small parts, placed at random. ESTIMATED."""

    class Size:
        size = (140.0, 48.0)

    ib.MASK["ctl"], ib.RIM["ctl"] = (22, 104, 62), (70, 150, 90)
    p = ib.Painter(Size, "ctl", 7.0, None, 9)
    p.ground()
    r = p.rng
    for _ in range(300):
        x, y = r.uniform(4, 136), r.uniform(4, 44)
        p.disc(x, y, 0.4, (150, 190, 130), 100)
        p.line([(x, y), (min(x + r.uniform(2, 14), 137), y)], (50, 140, 84), 0.3)
    for _ in range(120):
        x, y, up = r.uniform(5, 135), r.uniform(4, 44), r.random() < 0.5
        p.rect(x, y, *((1.4, 2.8) if up else (2.8, 1.4)), LEG, 0.1, 200)
        p.rect(x, y, *((1.4, 1.6) if up else (1.6, 1.4)), r.choice(((40, 40, 42), (130, 98, 66), (60, 90, 150))))
    for x, y, w, h in ((22, 6, 34, 6), (30, 42, 30, 6), (88, 26, 24, 7)):
        p.rect(x, y, w, h, (226, 230, 224), 0.2)
    for x, y in ((104, 6), (116, 12)):
        p.rect(x, y, 26, 4.4, (232, 176, 42), 0.4)
    for x in (6, 134):
        p.ring(x, 40, 2.8, 1.4)
    return p.done()


def artwork(a):
    ni.galvanised(f"{a}/galv.png")
    W, H = SIZE
    sheet, shine = art.Image.new("RGB", SIZE, (40, 40, 40)), art.Image.new("L", SIZE, 0)
    out, x = {}, 8
    for name, (pic, metal) in (("cpu", cpu()), ("nd", nd())):
        sheet.paste(pic, (x, 8))
        shine.paste(metal, (x, 8))
        out[name] = (x / W, 1 - (8 + pic.height) / H, (x + pic.width) / W, 1 - 8 / H)
        x += pic.width + 8
    low = 16 + round(lay.SIZE[1] * TOP)
    at = art.Atlas(W, H - low, (40, 40, 40, 255), 8)

    def add(pic, metal=None):
        r = at.add(pic.convert("RGBA"))
        x, y = round(r[0] * W), low + round((1 - r[3]) * at.im.height)
        if metal:
            shine.paste(metal, (x, y))
        return (r[0], r[1] * at.im.height / H, r[2], r[3] * at.im.height / H), (x, y)

    pics = {"cpu_under": under("cpu"), "nd_under": under("nd"), "backplane": backplane(), "perforated": perforated(), "controller": controller(), "supply": supply_label(), "disk": disk_label(), "cell": ni.cell_wrap(),
            "simm72": simm72(), "simm30": simm30(), "seal": ni.seal(), "ribbon_grey": ni.flat_cable(50, (150, 150, 158), (170, 40, 60)), "ribbon_black": ni.flat_cable(50, (36, 36, 40))}  # fmt: skip
    for name, v in sorted(pics.items(), key=lambda q: -(q[1][0] if isinstance(q[1], tuple) else q[1]).height):
        out[name] = (add(*v) if isinstance(v, tuple) else add(v))[0]
    for name, (c, gloss) in COLOURS.items():
        r, (x, y) = add(art.Image.new("RGB", (24, 24), c))
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / W, 6 / H
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    sheet.paste(at.im.convert("RGB"), (0, low))
    sheet.save(f"{a}/nextcube_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/nextcube_shine.png")
    return {"inside": out}
