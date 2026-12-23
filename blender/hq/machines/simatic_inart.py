"""Printed matter for the inside of the SIMATIC IPC427C: both faces of the main board, the supply's board, chip tops,
labels. One opaque atlas, `si_inside.png`, serves every inner part. All of it is drawn from simatic_layout.py. Pictures of
things that lie flat are drawn as the manual's photo shows them and then turned half round, so that their right is the case's +x.
Labels carry type numbers that the photo shows; serial numbers and dates are left out.
"""

import math
import random

import art
import bits

from machines import simatic_art as outer
from machines import simatic_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 10  # px a millimetre on the main board
MASK, COPPER, SILK = (18, 50, 36), (38, 84, 62), (206, 212, 204)
TIN, HOLE = (178, 181, 177), (92, 122, 102)
COLOURS = {
    "case": (43, 41, 46), "case2": (56, 55, 60), "leg": (176, 178, 178), "tin": TIN, "orange": (214, 142, 54), "orangeend": (206, 200, 186), "indigo": (44, 42, 66),
    "ferrite": (92, 90, 96), "sintered": (108, 104, 108), "redwire": (196, 62, 28), "pin": (206, 176, 104), "ivory": (214, 206, 190), "arm": (222, 218, 208),
    "pink": (206, 138, 150), "greypad": (138, 142, 146), "alu": (176, 178, 178), "die": (96, 102, 112), "bga": (30, 78, 62), "tan": (188, 152, 116),
    "chromate": (168, 172, 96), "spring": (132, 134, 137), "yellowcoil": (188, 152, 62), "greendisc": (66, 122, 76), "limb": (40, 41, 45), "redpart": (186, 26, 46),
    "darkred": (92, 22, 32), "tealcore": (22, 82, 74), "redcoil": (188, 28, 40), "bobbin": (202, 178, 140), "white": (228, 228, 230), "bracketzinc": (150, 154, 160),
    "leg2": (140, 142, 142), "ejector": (136, 130, 134), "dvibody": (172, 160, 138), "holder": (30, 30, 32), "lead": (26, 26, 29), "module": (24, 108, 66), "canwall": (142, 138, 128), "psugreen": (18, 76, 46),
}  # fmt: skip


class Photo:
    """A picture whose places are given in the pixels of the manual's photo."""

    def __init__(self, box, k, bg):
        self.x0, self.y0, x1, y1 = box
        self.s = k / lay.SCALE
        self.im = Image.new("RGB", (round((x1 - self.x0) * self.s), round((y1 - self.y0) * self.s)), bg)
        self.d = ImageDraw.Draw(self.im)

    def at(self, x, y):
        return (x - self.x0) * self.s, (y - self.y0) * self.s

    def rect(self, x, y, w, h, c, r=0.0):
        a, b = self.at(x - w / 2, y - h / 2)
        self.d.rounded_rectangle((a, b, a + w * self.s, b + h * self.s), r * self.s, fill=c)

    def box(self, b, c, r=0.0):
        self.rect((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1], c, r)

    def dot(self, x, y, r, c):
        a, b = self.at(x, y)
        r *= self.s
        self.d.ellipse((a - r, b - r, a + r, b + r), fill=c)

    def line(self, pts, w, c):
        self.d.line([self.at(*p) for p in pts], fill=c, width=max(1, round(w * self.s)), joint="curve")

    def text(self, s, x, y, cap, c, turn=0, wide=None, spec="Nimbus Sans"):
        """Middle at (x, y), capitals `cap` px of the photo high."""
        t = art.text(s, spec, cap * self.s / 0.72, c, 0)
        if wide:
            t = t.resize((max(1, round(wide * self.s)), t.height), Image.LANCZOS)
        t = t.rotate(turn, expand=True) if turn else t
        a, b = self.at(x, y)
        self.im.paste(t, (round(a - t.width / 2), round(b - t.height / 2)), t)

    def done(self):
        return self.im.rotate(180)


def bundle(p, pts, n, gap, c, w=1.0):
    """Parallel tracks along a path."""
    for i in range(n):
        o = (i - (n - 1) / 2) * gap
        q = []
        for j, (x, y) in enumerate(pts):
            a, b = pts[max(j - 1, 0)], pts[min(j + 1, len(pts) - 1)]
            ln = math.dist(a, b) or 1
            q.append((x - (b[1] - a[1]) / ln * o, y + (b[0] - a[0]) / ln * o))
        p.line(q, w, c)


def legs(p, box, n, c=TIN, long=9.0):
    """Feet of a chip: n = (top, right, bottom, left)."""
    x0, y0, x1, y1 = box
    for side, k in enumerate(n):
        for i in range(k):
            t = (i + 0.5) / k
            if side % 2 == 0:
                x, y = x0 + (x1 - x0) * (0.03 + 0.94 * t), (y0 - long * 0.6 if side == 0 else y1 + long * 0.6)
                p.rect(x, y, min(3.0, (x1 - x0) / k * 0.55), long, c)
            else:
                x, y = (x1 + long * 0.6 if side == 1 else x0 - long * 0.6), y0 + (y1 - y0) * (0.03 + 0.94 * t)
                p.rect(x, y, long, min(3.0, (y1 - y0) / k * 0.55), c)


def frame():
    s = lay.SCALE
    return lay.PX0, lay.PY0, lay.PX0 + lay.W * s, lay.PY0 + lay.D * s


def main_board():
    p, rng = Photo(frame(), K, MASK), random.Random(427)
    tones = (mix(MASK, (10, 34, 26), 0.35), mix(MASK, (38, 92, 60), 0.35), mix(MASK, COPPER, 0.35))
    for b, t in lay.POURS:
        p.box(b, tones[t], 3)
    for pts, n, gap in lay.TRACKS:
        bundle(p, pts, n, gap, mix(MASK, COPPER, 0.7))
    # under the top frame, which no photo sees into: a few tracks from the sockets inwards. ESTIMATE
    for x0, n in ((470, 6), (640, 8), (760, 8), (890, 4), (1010, 4), (1150, 10), (1290, 5)):
        bundle(p, [(x0, 215), (x0, 262), (x0 + 24, 286), (x0 + 24, 318)], n, 3.6, mix(MASK, COPPER, 0.6))
        for i in range(n):
            p.rect(x0 + (i - (n - 1) / 2) * 7.4, 206, 3.4, 8, TIN)
    for x, y in lay.VIAS:
        p.dot(x, y, 1.6, HOLE)
    for x0, y0, x1, y1 in lay.BGA_VIAS:
        for i in range(int((x1 - x0) / 5.9) + 1):
            for j in range(int((y1 - y0) / 5.9) + 1):
                if rng.random() < 0.86:
                    p.dot(x0 + i * 5.9, y0 + j * 5.9, 1.2, HOLE)
    for box, _h, n in lay.CHIPS.values():
        legs(p, box, n)
        if not any(n):  # leadless: a row of short joints round the body
            legs(p, box, (int((box[2] - box[0]) / 4),) * 2 + (int((box[2] - box[0]) / 4),) * 2, (118, 128, 122), 4.0)
    for x, y, w, h in lay.PADS:
        p.rect(x, y, max(2.4, w - 0.8), max(2.4, h - 0.8), (154, 156, 152), 0.8)
    for x, y, gap, flat, tone in lay.SMALL:
        a, b = gap * 0.62, min(6.0, gap * 0.62)
        p.rect(x, y, *((a, b) if flat else (b, a)), ((38, 36, 40), (112, 108, 104), (146, 104, 78))[tone])
    for x, y, w, h in lay.BIG_PADS:
        p.rect(x, y, w, h, (206, 208, 204), 1)
    for x, y in lay.GRIDS:
        for i in range(-1, 2):
            for j in range(-1, 2):
                p.rect(x + i * 8.6, y + j * 8.6, 7, 7, (208, 210, 206), 0.6)
    for y in (398, 433):  # places for connectors that this version does not carry
        for i in range(15):
            p.rect(652 + i * 7.2, y, 3.8, 9.5, (204, 206, 202))
    for x in (644, 760):
        p.dot(x, 428, 2.4, (10, 14, 13))
    for x in (1346, 1381):
        for i in range(34):
            p.rect(x, 366 + i * 2.6, 13, 1.4, TIN)
    for y, h in ((361, 16), (389, 28), (427, 28), (456, 14)):
        p.rect(1364, y, 3.4, h, SILK)
    for i in range(9):
        p.rect(1311 + 3.4 * i, 335, 1.8, 8, TIN)
    for i in range(16):
        p.rect(551 + 3.2 * i, 330, 1.7, 7, TIN)
    for i in range(8):
        p.rect(504 + 3.2 * i, 347, 1.7, 7, TIN)
    x0, y0, x1, y1 = lay.HEADER
    for i in range(5):
        for y in (y0 - 5, y1 + 4):
            p.rect(x0 + 19 + 14.7 * i, y, 5, 6, TIN)
    for box in lay.TANTALS:
        p.box(
            (box[0] - 3, box[1] - 1, box[2] + 3, box[3] + 1)
            if box[2] - box[0] > box[3] - box[1]
            else (box[0] + 1, box[1] - 3, box[2] - 1, box[3] + 3),
            TIN,
        )
    for box, _t in lay.COILS:
        for y in (box[1] + 12, box[3] - 12):
            p.rect(box[0] - 2, y, 8, 16, TIN)
        p.rect(box[2] + 2, (box[1] + box[3]) / 2, 8, 12, TIN)
    a, b, c, d = lay.CF_PINS
    for i in range(50):  # contacts of the memory card socket
        p.rect(a + (i + 0.5) * (c - a) / 50, b - 2, 2.0, 11, TIN)
    for y in lay.POWER_PINS:
        p.rect(1307, y, 15, 5.6, (206, 208, 204), 0.6)
    a, b, c, d = lay.SOCKET
    for i in range(100):
        p.rect(a + 12 + i * 3.85, d + 3, 1.8, 6, TIN)
    for x, y in ((1263, 886), (1278, 886)):
        p.dot(x, y, 5, SILK)
        p.dot(x, y, 3, (12, 16, 15))
    for x, y in lay.SPACERS + lay.SPRINGS + lay.EDGE_SCREWS:
        p.dot(x, y, 21, mix(MASK, (0, 0, 0), 0.25))
        p.dot(x, y, 18, TIN)
    for x, y in ((411, 320), (1146, 863)):
        p.line([(x - 5, y), (x + 5, y)], 1.3, SILK)
        p.line([(x, y - 5), (x, y + 5)], 1.3, SILK)
    p.line([(1365, 732), (1385, 732), (1385, 752), (1365, 752), (1365, 732)], 1.1, SILK)
    p.text("A", 1375, 742, 11, SILK, 180)
    # sticker with a square code; the code is a pattern that says nothing
    b = lay.STICKER
    p.box(b, (226, 228, 230), 5)
    for i in range(12):
        for j in range(12):
            if i == 0 or j == 11 or (i * 7 + j * 5 + i * j) % 3 == 0:
                p.rect(652 + i * 2.1, 519 + j * 2.1, 2.2, 2.2, (24, 24, 26))
    p.rect(652, 551, 40, 3, (140, 140, 144))
    return p.done()


def solder_side():
    """Lower face of the main board. ESTIMATE but for the pins, which come through where the parts above stand."""
    base = (28, 72, 52)
    p, rng = Photo(frame(), K, base), random.Random(116)
    for pts, n, gap in lay.TRACKS[::2]:
        bundle(p, [(x + 20, y + 16) for x, y in pts], n, gap, mix(base, COPPER, 0.6))
    for name, (at, size, _h) in lay.BELOW.items():
        s = size * lay.SCALE
        p.rect(*at, s + 12, s + 12, mix(base, (8, 30, 24), 0.4), 2)
        for _ in range(26 if name != "cpu" else 34):
            a, o = rng.choice((0, 1)), rng.choice((-1, 1)) * (s / 2 + rng.uniform(12, 30))
            q = rng.uniform(-s / 2, s / 2)
            x, y = (at[0] + q, at[1] + o) if a else (at[0] + o, at[1] + q)
            p.rect(x, y, 9, 4.6, TIN)
            p.rect(x, y, 4.8, 4.6, (142, 104, 80))
    for x, y in lay.VIAS:
        p.dot(x, y, 1.6, HOLE)
    x0, y0, x1, y1 = lay.PC104
    for i in range(30):
        for j in range(4):
            p.dot(x0 + (i + 0.5) * (x1 - x0) / 30, y0 + 8 + j * 11.7, 4.0, TIN)
    for y in lay.POWER_PINS:
        for x in (1361, 1378):
            p.dot(x, y, 5, TIN)
    for cx, n in ((400, 9), (590, 9), (770, 8), (890, 8), (990, 8), (1290, 14)):  # the sockets' own pins
        for i in range(n):
            p.dot(cx + (i - n / 2) * 11.6, 218 + 14 * (i % 2), 4.0, TIN)
    for x, y in lay.SPACERS + lay.SPRINGS + lay.EDGE_SCREWS:
        p.dot(x, y, 19, TIN)
    return p.im.transpose(Image.FLIP_TOP_BOTTOM)  # seen from below, front edge at the lower side


def supply_board():
    """The supply's board. What the photo shows between its tall parts is green at the inner edge and dark elsewhere."""
    s, rng = outer.Sheet(71.5, 122, 8, (*COLOURS["psugreen"], 255)), random.Random(24)
    dark = (*mix(COLOURS["psugreen"], (8, 20, 16), 0.72), 255)
    s.rect(18, 0, 53.5, 122, dark, 2)
    s.rect(0, 28, 19, 5, dark, 1)
    for x, y, n in (
        (2, 78, 14),
        (20, 62, 12),
        (20, 84, 18),
        (12, 104, 10),
        (24, 112, 14),
        (48, 100, 10),
        (60, 58, 16),
        (62, 30, 10),
    ):
        for i in range(n):
            a, b = x + rng.uniform(0, 9), y + rng.uniform(0, 11)
            s.rect(a, b, 1.0, 0.55, (*TIN, 255))
            s.rect(a + 0.25, b, 0.5, 0.55, (*rng.choice(((36, 34, 36), (140, 100, 76))), 255))
    for _ in range(60):
        s.disc(rng.uniform(2, 69), rng.uniform(2, 120), 0.35, (*HOLE, 255))
    return s.done().convert("RGB").rotate(180)


def supply_back():
    """ESTIMATE: solder joints under the parts above and two broad copper areas."""
    base = (20, 78, 48)
    s, rng = outer.Sheet(71.5, 122, 6, (*base, 255)), random.Random(5)
    for r in ((4, 6, 24, 40), (30, 6, 36, 30), (6, 52, 58, 28), (8, 86, 40, 30)):
        s.rect(*r, (*mix(base, COPPER, 0.5), 255), 2)
    for _ in range(130):
        s.disc(rng.uniform(3, 68), rng.uniform(3, 119), 0.9, (*TIN, 255))
    return s.done().convert("RGB")


def chip(name):
    box, _h, n = lay.CHIPS[name]
    p = Photo(box, 14, COLOURS["case"])
    x0, y0, x1, y1 = box
    grey = (126, 118, 116)
    if name == "bridge":
        for x, y in ((431, 448), (546, 566)):
            p.dot(x, y, 9, (28, 27, 30))
        p.dot(422, 574, 2, (24, 23, 26))
        p.text("PLX", 457, 529, 17, grey, 90, 52, "Nimbus Sans:italic")
        for i in range(4):
            p.line([(461 + 3 * i, 480), (461 + 3 * i, 555)], 1.0, grey)
        p.text("TECHNOLOGY", 474, 524, 4, grey, 90, 62)
    else:
        p.dot(x0 + 5, y1 - 5, 1.6, (24, 23, 26))
        w, h = x1 - x0, y1 - y0
        for i in range(2 if min(w, h) > 24 else 0):
            p.rect((x0 + x1) / 2, y0 + h * (0.36 + 0.24 * i), w * 0.5, 2.4, mix(COLOURS["case"], grey, 0.2))
    return p.done()


def coil(box, words):
    p = Photo((box[0] + 14, box[1], box[2] - 3, box[3]), 14, COLOURS["case2"])
    x, y = (box[0] + box[2]) / 2 + 6, (box[1] + box[3]) / 2
    p.text(words, x, y, 8, (150, 156, 172), -90, 34)
    return p.done()


def module():
    """The memory module as the photo shows it: Micron, 1 GB. The code and the date on its label are left out."""
    b = (812, 570, 1207, 747)
    p = Photo(b, 12, COLOURS["module"])
    dark = mix(COLOURS["module"], (10, 50, 34), 0.6)
    for x in (838, 884, 962, 1040, 1118, 1170):
        p.line([(x, 588), (x, 610)], 1.2, dark)
        p.line([(x, 690), (x, 706)], 1.2, dark)
    p.line([(946, 602), (946, 578), (1036, 578), (1036, 606)], 1.6, dark)
    for i in range(9):
        p.line([(958 + 7 * i, 580), (958 + 7 * i, 590)], 1.0, dark)

    def part(x, y, up):
        p.rect(x, y, *((4.4, 9) if up else (9, 4.4)), TIN)
        p.rect(x, y, *((4.4, 4) if up else (4, 4.4)), (52, 40, 38))

    for i in range(18):
        part(1084 + 6.0 * i, 582, True)
    for i in range(14):
        part(840 + 8.2 * i, 716, True)
        part(1062 + 8.2 * i, 716, True)
    for y in (605, 633, 643, 662, 676, 693):
        part(833, y, False)
        part(1186, y, False)
    for x in (916, 1000, 1104):
        part(x, 694, True)
    for x, y in ((826, 707), (1196, 709)):
        p.dot(x, y, 4, (12, 14, 13))
    for x, y in ((816, 682), (1203, 588), (1202, 687)):
        p.dot(x, y, 3.6, (196, 132, 70))
    for i in range(102):
        p.rect(823 + i * 3.7, 741, 2.3, 14, (206, 162, 78))
    p.rect(958, 743, 6, 12, (14, 40, 28))
    return p.done()


def module_label():
    p = Photo((863, 610, 1163, 687), 14, COLOURS["case"])
    p.box((863, 610, 1163, 687), (226, 226, 232), 6)
    ink = (34, 32, 40)
    p.text("M", 888, 634, 15, ink, 0, 20, "Nimbus Sans:bold")
    p.d.arc((*p.at(874, 621), *p.at(910, 650)), 40, 250, fill=ink, width=4)
    for i, (t, w) in enumerate(
        (
            ("MT8JSF12864HY-1G1D1", 116),
            ("LEAD FREE", 56),
            ("1GB 1Rx8 PC3-8500S-7-10-B1", 150),
            ("1GB. DDR3.1066.CL7", 104),
        )
    ):
        p.text(t, 914 + w / 2, 624 + 10 * i, 6.4, ink, 0, w)
    rng, x = random.Random(3), 884.0
    while x < 1064:
        w = rng.choice((0.9, 1.6, 2.4))
        p.rect(x + w / 2, 669, w, 21, ink)
        x += w + rng.choice((1.0, 1.7))
    return p.done()


def supply_label():
    """Label of the supply, 87 x 19.5, upright when read from the outer side; its hidden edge is filled in from the wording."""
    s = outer.Sheet(87, 19.5, 11, (222, 220, 228))
    ink = outer.INK
    s.text("SIEMENS", 5, 1.6, 3.3, ink, "Helvetica:bold", 19)
    s.line([(5, 7.0), (28, 7.0)], 0.16, ink)
    s.text("Ptronic AG", 2, 8.0, 1.9, ink, "Helvetica:bold", 13)
    s.text("Modular Power Supply", 2, 10.9, 1.5, ink, "Helvetica:bold", 22)
    s.text("Modulbau-Stromversorgung", 2, 13.4, 1.5, ink, "Helvetica:bold", 25)
    s.text("SIEMENS P/No.: A5E02083152   Model: 11-05-500092-1", 2, 16.4, 1.5, ink, "Helvetica:bold", 61)
    for x in (41, 47):
        s.arc(x, 4.4, 2.7, 92, 268, 0.6, ink)
    s.rect(44.6, 4.1, 2.0, 0.6, ink)
    for i, (t, w) in enumerate((("INP/EING", 9.5), ("DC 24V      (+/-20%)", 20), ("max 3.9A", 9.5))):
        s.text(t, 50, 2.0 + 2.9 * i, 1.6, ink, "Helvetica:bold", w)
    s.line([(71, 1.2), (71, 14)], 0.16, ink)
    for i, (t, w) in enumerate(
        (
            ("OUTP/AUSG", 11),
            ("+ 3V4 - 5.0A", 12),
            ("+ 5V1 - 8.0A", 12),
            ("+12V0 - 2.5A", 12),
            ("- 12V0 - 0.2A", 12),
            ("Out Pmax = 60W", 14.4),
        )
    ):
        s.text(t, 72, 1.8 + 2.75 * i, 1.55, ink, "Helvetica:bold", w)
    return s.done().convert("RGB").rotate(90, expand=True)


def supply_coil():
    p = Photo((1560, 425, 1645, 550), 12, COLOURS["limb"])
    for t, x in (("500311/A", 1613), ("5208CTW", 1585)):
        p.text(t, x, 492, 11, (214, 214, 220), -90, 98, "Nimbus Mono PS:bold")
    p.dot(1631, 533, 8, (226, 218, 118))
    return p.done()


def transformer():
    """Tape round the winding, with the maker's folded triangle."""
    p = Photo((1580, 603, 1692, 735), 12, COLOURS["bobbin"])
    p.box((1580, 620, 1692, 714), (178, 52, 70))
    p.box((1610, 630, 1692, 690), (222, 200, 140))
    for i in range(6):
        p.line([(1604, 640 + 9 * i), (1692, 641 + 9 * i)], 1.6, (166, 62, 62))
    p.box((1580, 628, 1604, 700), (218, 206, 112))
    p.box((1580, 662, 1630, 706), (218, 206, 112))
    p.line([(1662, 650), (1636, 622), (1598, 662), (1617, 690)], 2.4, (44, 36, 30))
    return p.done()


def capacitor():
    """Top of the big capacitors: bare aluminium with its three-way score."""
    k = 14
    n = round(15.6 * k)
    im = Image.new("RGB", (n, n), (74, 28, 42))
    d, c = ImageDraw.Draw(im), n / 2
    d.pieslice((1, 1, n - 1, n - 1), 150, 215, fill=(176, 188, 210))
    r = 5.5 * k
    d.ellipse((c - r - 5, c - r - 5, c + r + 5, c + r + 5), fill=(96, 62, 72))
    d.ellipse((c - r, c - r, c + r, c + r), fill=(188, 184, 188))
    for a in (20, 140, 260):
        q = math.radians(a)
        d.line((c, c, c + r * math.cos(q), c + r * math.sin(q)), fill=(228, 226, 230), width=4)
    return im


def common_choke():
    p = Photo((1590, 308, 1648, 365), 12, COLOURS["tealcore"])
    p.dot(1601, 348, 11, (38, 70, 172))
    p.dot(1630, 340, 12, (178, 168, 74))
    p.dot(1628, 352, 6, (204, 200, 160))
    p.dot(1617, 321, 6, (122, 150, 156))
    return p.done()


def fuse():
    p = Photo((1508, 310, 1530, 375), 12, COLOURS["darkred"])
    p.text("7.5", 1520, 343, 9, (206, 160, 176), -90, 32)
    return p.done()


def socket_face():
    p = Photo(lay.PC104, 12, COLOURS["ivory"])
    x0, y0, x1, y1 = lay.PC104
    for i in range(30):
        for j in range(4):
            x, y = x0 + (i + 0.5) * (x1 - x0) / 30, y0 + 8 + j * 11.7
            p.rect(x, y, 6.4, 6.4, (168, 160, 144))
            p.rect(x, y, 5.0, 5.0, (28, 25, 24))
    return p.done()


def header_face():
    p = Photo(lay.HEADER, 12, (186, 34, 42))
    x0, y0, x1, _ = lay.HEADER
    for i in range(10):
        for j in range(2):
            p.rect(x0 + 9 + i * 7.35, y0 + 10 + j * 9.5, 4.6, 5.4, (36, 12, 16))
    return p.done()


def grille_pins(n, bg, w=12):
    """Row of legs for a sloped strip."""
    im = Image.new("RGB", (n * w, 14), bg)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle(((i + 0.24) * w, 0, (i + 0.76) * w, 14), fill=COLOURS["leg"])
    return im


def artwork(a):
    pics = {
        "main": main_board(), "main_b": solder_side(), "psub": supply_board(), "psub_b": supply_back(), "module": module(), "mlabel": module_label(),
        "psu": supply_label(), "pscoil": supply_coil(), "trafo": transformer(), "bigcap": capacitor(), "choke": common_choke(), "fuse": fuse(),
        "pc104": socket_face(), "header": header_face(), "hdd": outer.hdd(), "tested": outer.tested(), "bluetag": outer.bluetag(), "usbcan": outer.usbcan(),
        **{f"coil{i}": coil(*c) for i, c in enumerate(lay.COILS)}, **{f"legs{n}": grille_pins(n, mix(MASK, (0, 0, 0), 0.5)) for n in (4, 8, 12, 16, 52)},
        **{f"ic_{n}": chip(n) for n in lay.CHIPS},
    }  # fmt: skip
    pics = {n: im.convert("RGB") for n, im in pics.items()}
    flat = bits.PATCHES | {k: outer.hexa(v) for k, v in outer.SWATCH.items()} | COLOURS
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in flat.items()}
    w = 3072
    at, used = pack(pics, w, 6000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/si_inside.png")
    print("[hq] si_inside used", used)
    return {"si": {"rects": rects, "patch": patch}}
