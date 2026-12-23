"""Artwork for the inside of the Dragon 32: both sides of the main board and of the power board, the back of the keyboard and the
print on small parts. Everything is drawn from dragon32_layout.py; no photo goes in."""

import math
import random

import art
import bits
from c64_art import face
from machines import dragon32_layout as lay
from machines import dragon32_tracks as route
from machines.dragon32_keyback import GREEN, KB, KEYSCREWS, PEGS, keyboard_back, keyboard_front

FONT = "BarlowSemi-Medium.ttf"
SILK = (216, 226, 220)
MASK, COPPER, POUR = (13, 88, 70), (28, 142, 112), (24, 150, 116)
BMASK, BCOPPER, BPOUR = (13, 76, 60), (120, 212, 180), (66, 188, 148)
PAD, HOLE = (186, 190, 186), (22, 26, 24)
BLUE, BLUELINE = (20, 76, 146), (30, 94, 170)
PPM = 9.0
WPPM = 8.0

EXTRA = {
    "disc": (142, 60, 38), "cantop": (168, 168, 164),     "coral": (222, 92, 56), "ochre": (206, 128, 54), "tantalum": (186, 34, 28), "sky": (112, 170, 214), "royal": (54, 92, 172), "tan": (205, 172, 116),
    "beige": (196, 160, 112), "cream": (222, 214, 186), "ribbon": (164, 164, 172), "ribbon2": (142, 142, 152), "trimmer": (124, 196, 112),
    "yellow": (232, 184, 38), "alu": (190, 192, 194), "tin": (158, 156, 150), "tindark": (92, 90, 86), "lilac": (150, 120, 206), "film": (46, 80, 178),
    "switchred": (176, 36, 52), "switchblue": (24, 74, 140), "stem": (58, 56, 54), "bluepcb": BLUE, "tanedge": (186, 150, 92), "keygreen": GREEN,
    "legend": (36, 38, 40), "choke": (196, 28, 58), "boardedge": (32, 88, 68), "relay": (40, 42, 42),
    "headerblue": (42, 90, 162), "headerdark": (12, 22, 48), "gold5": (200, 128, 52), "magenta": (176, 34, 88),
}  # fmt: skip


def offset(pts, d):
    """The polyline moved `d` to the right of its travel (y runs down), with mitred corners."""
    out = []
    for i, p in enumerate(pts):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(pts):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                ln = math.hypot(dx, dy) or 1
                n.append((-dy / ln, dx / ln))
        mx, my = sum(q[0] for q in n) / len(n), sum(q[1] for q in n) / len(n)
        k = d / max(0.35, mx * mx + my * my)
        out.append((p[0] + mx * k, p[1] + my * k))
    return out


def turned(x, y, a, b, deg):
    """Point (a, b) of a part, b to the rear, on the picture: the part stands at (x, y) turned `deg` anticlockwise."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x + a * c - b * s, y - (a * s + b * c)


def pins(chip):
    _, _, x, y, n, wide, turn, _ = chip
    half = 76.2 if wide else 38.1
    for i in range(n // 2):
        for s in (-1, 1):
            yield turned(x, y, s * half, (i - (n / 2 - 1) / 2) * 25.4, turn)


class Sheet:
    """A picture; `frame` = left, top, right, bottom in the units of its table."""

    def __init__(self, frame, width, bg, mm):
        x0, y0, x1, y1 = frame
        self.k, self.o, self.mm = width / (x1 - x0), (x0, y0), mm  # mm: units a millimetre
        self.im = art.Image.new("RGB", (width, round((y1 - y0) * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def p(self, x, y):
        return (x - self.o[0]) * self.k, (y - self.o[1]) * self.k

    def rect(self, r, **kw):
        a, b = self.p(*r[:2]), self.p(*r[2:])
        self.d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), **kw)

    def dot(self, x, y, r, c, **kw):
        self.d.ellipse((*self.p(x - r, y - r), *self.p(x + r, y + r)), fill=c, **kw)

    def line(self, pts, w, c):
        q = [self.p(*p) for p in pts]
        self.d.line(q, fill=c, width=max(1, round(w * self.k)), joint="curve")

    def copper(self, table, col):
        for pts, n, pitch, w in table:
            for i in range(n):
                self.line(offset(pts, i * pitch), w * 1.25, col)

    def pour(self, table, col, gap):
        for pts in table:
            q = [self.p(*p) for p in pts]
            self.d.polygon(q, fill=col)
            self.d.line([*q, q[0]], fill=gap, width=max(2, round(5 * self.k)))

    def word(self, x, y, s, mm, col=SILK, turn=0, mirror=False, anchor="mm"):
        f = face(FONT, mm * self.mm * self.k * 1.35)
        x0, y0, x1, y1 = f.getbbox(s)
        t = art.Image.new("L", (x1 - x0 + 6, y1 - y0 + 6), 0)
        art.ImageDraw.Draw(t).text((3 - x0, 3 - y0), s, font=f, fill=255)
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        if turn:
            t = t.rotate(turn, expand=True)
        cx, cy = self.p(x, y)
        self.im.paste(col, (round(cx - (t.width / 2 if anchor == "mm" else 0)), round(cy - t.height / 2)), t)

    def frame(self, x0, y0, x1, y1, w=3.0):
        self.rect((x0, y0, x1, y1), outline=SILK, width=max(2, round(w * self.k)))

    def grain(self, seed):
        """Slightly uneven solder mask."""
        rnd = random.Random(seed)
        n = art.Image.new("L", (24, 16))
        n.putdata([rnd.randrange(104, 150) for _ in range(24 * 16)])
        n = n.resize(self.im.size, art.Image.BICUBIC)
        dark = art.Image.eval(self.im, lambda v: int(v * 0.86))
        self.im = art.Image.composite(self.im, dark, n.point(lambda v: min(255, max(0, (v - 90) * 4))))
        self.d = art.ImageDraw.Draw(self.im)


# --- main board ------------------------------------------------------------------------------------


def pads():
    """(x, y, radius) of every soldered hole."""
    out = [(x, y, 9) for c in lay.CHIPS for x, y in pins(c)]
    for _, x, y, t, _ in lay.SMALL:
        out += [(*turned(x, y, s * 58, 0, t), 9.5) for s in (-1, 1)]
    for x, y, t, *_ in [*lay.DISCS, *lay.FLAT]:
        out += [(*turned(x, y, s * 25, 0, t), 9) for s in (-1, 1)]
    out += [(x + s * 27, y, 9.5) for x, y, _ in lay.EMPTY for s in (-1, 1)]
    out += [(x + s * 13, y + 14, 9) for x, y, _ in lay.BEADS for s in (-1, 1)]
    out += [(x + s * 14, y, 9) for x, y, *_ in lay.CANS for s in (-1, 1)]
    out += [(x + 62, y + s * 13, 9) for x, y, *_ in lay.LYING for s in (-1, 1)]
    out += [(x + i * 14, y + 8 * (i == 0), 8) for x, y in lay.TRANSISTORS for i in (-1, 0, 1)]
    (x, y), (a, b) = lay.GREEN_TRIMMER, lay.POT
    out += [(x + s * 26, y + 20, 9) for s in (-1, 1)] + [(a + s * 25, b + 40, 9) for s in (-1, 0, 1)]
    out += [(455, 178, 10), (510, 178, 10), (1302, 625, 10), (1302, 678, 10)]
    x, y, n = lay.PL6
    out += [(x + (i - (n - 1) / 2) * 39.4, y, 11) for i in range(n)]
    x, y, n = lay.PL1
    out += [(x + (i - (n - 1) / 2) * 25.4, y, 9.5) for i in range(n)]
    x, y, n = lay.PL7
    out += [(x + s * 19 - 10, y + (i - (n - 1) / 2) * 25.4, 9) for i in range(n) for s in (-1, 1)]
    x, y, *_ = lay.RELAY
    out += [(x + a, y + b, 10) for a in (-38, 38) for b in (-60, -10, 50)]
    out += [(x, 1310 + (i - 4.5) * 25.4, 9) for i in range(10) for x in (75, 100)]
    out += [(130 + 18 * (i % 2), y + a, 9) for y in (305, 507, 710) for i, a in enumerate((-48, -24, 0, 24, 48))]
    return out + [(x, y, 9) for x in (150, 195, 240) for y in (30, 72)]


def back_tracks():
    """The tracks of the solder side, from pad to pad."""
    every, chips = [*pads(), *((x, y, 8) for x, y in lay.VIAS)], {}
    n = 0
    for c in lay.CHIPS:  # `pins` runs left, right, left ... from the front; pin 1 is at the notch
        ids = list(range(n, n + c[4]))
        a, b = ids[0::2], ids[1::2]
        chips[c[1]] = [*a[::-1], *b] if c[6] != 180 else [*b, *a[::-1]]
        n += c[4]
    where = {(round(x), round(y)): i for i, (x, y, _) in enumerate(every)}
    x, y, k = lay.PL1
    head = {"PL1": [where[round(x + (i - (k - 1) / 2) * 25.4), round(y)] for i in range(k)]}
    x, y, k = lay.PL7
    head["PL7"] = [
        where[round(x + q * 19 - 10), round(y + (i - (k - 1) / 2) * 25.4)] for i in range(k) for q in (-1, 1)
    ]
    return route.tracks(every, chips, head, lay.POURS_BACK, lay.HOLES, lay.OUTLINE)


def drill(s):
    for x, y in lay.HOLES:
        s.dot(x, y, 27, tuple(int(c * 1.5) for c in MASK))
        s.dot(x, y, 18, HOLE)


def names(s):
    """Outlines and references in white, as far as they show beside the parts."""
    for c in lay.CHIPS:
        _, ref, x, y, n, wide, turn, _ = c
        a, b = (62 if wide else 24), n / 4 * 25.4 + 12
        if turn == -90:
            s.frame(x - b, y - a, x + b, y + a)
            s.word(x - b + 60, y + a + 34, ref, 1.8)
            continue
        s.frame(x - a, y - b, x + a, y + b)
        if ref in ("IC12", "IC9", "IC11", "IC20", "IC10") or c[0] == "ram":
            s.word(x + (a + 38) * (1 if ref == "IC12" else -1), y + 20, ref, 1.7, turn=90)
        else:
            s.word(x, y - b - 18 if y > 1000 and ref != "IC25" else y + b + 20, ref, 1.8)
    for kind, x, y, t, ref in lay.SMALL:
        if kind == "w":
            s.frame(*((x - 5, y - 45, x + 5, y + 45)), 2)
        if len(ref) < 4 and ref not in ("R17", "R18", "R19", "R71", "R33", "R20", "R16"):
            many = ref in {f"R{i}" for i in (*range(46, 56), *range(57, 64))}
            up = -1 if y > 1440 else 1
            if many:
                s.word(x + 2, y + up * 92, ref, 1.6, turn=90)
            else:
                s.word(x + 26 * (t == 90), y - 24 * (t != 90), ref, 1.6, turn=90 * (t == 90))
    s.frame(1405, 935, 1416, 1050, 2)
    s.word(1388, 990, "R74", 1.6, turn=90)
    for x, y, t, ref in lay.FLAT:
        a, b = (17, 30) if t else (30, 17)
        s.frame(x - a, y - b, x + a, y + b)
        s.word(x - (0 if t else 52), y - (48 if t else 0), ref, 1.6)
    for x, y, ref in lay.EMPTY:
        s.word(x, y + 24, ref, 1.6)
    for i, x in enumerate((1255, 1377, 1500, 1750, 1870)):
        s.word(x, 312, f"C{(52, 53, 54, 56, 57)[i]}", 1.6)
    for x, y, d, _, _, ref in lay.CANS:
        s.dot(x, y, d * 5 + 7, None, outline=SILK, width=3)
        s.word(x - d * 5 - 16, y - d * 5, "+", 2.6)
        s.word(x - d * 5 - 40, y + 10, ref, 1.6)
    for x, y, _ in lay.BEADS:
        s.dot(x, y + 12, 34, None, outline=SILK, width=3)
    for x, y in ((398, 1225), (1140, 1562), (930, 212)):
        s.dot(x, y, 38, None, outline=SILK, width=3)
    for r in ((0, 86, 292, 92), (165, 210, 169, 820), (0, 818, 167, 822)):
        s.rect(r, fill=SILK)
    for r in (
        (365, 1620, 762, 1664),
        (680, 4, 1022, 62),
        (1326, 598, 1448, 706),
        (440, 26, 526, 148),
        (880, 72, 990, 168),
        (205, 585, 352, 756),
    ):
        s.frame(*r)
    x, y, n = lay.PL7
    s.line([(x + 40, y - 262), (x - 32, y - 262), (x - 32, y + 262), (x + 40, y + 262)], 3, SILK)
    for t, x, y, mm, turn in (("SW1", 148, 116, 1.8, 0), ("PL5", 140, 196, 1.6, 0), ("PL4", 182, 470, 1.6, 90), ("PL3", 182, 660, 1.6, 90), ("PL2", 158, 1320, 1.8, 0),
                              ("PL1", 552, 1600, 1.9, 0), ("1", 380, 1604, 1.8, 0), ("16", 748, 1604, 1.8, 0), ("PL6", 1062, 14, 1.7, 0), ("PL7", 2152, 600, 1.9, 0),
                              ("XL1", 485, 10, 1.8, 0), ("XL2", 1388, 724, 1.9, 0), ("TR1", 390, 832, 1.8, 0), ("TR3", 612, 222, 1.6, 0), ("TR4", 842, 182, 1.6, 0),
                              ("C10", 896, 268, 1.7, 0), ("C13", 985, 226, 1.6, 0), ("C29", 752, 280, 1.7, 0), ("C28", 448, 568, 1.7, 0), ("C30", 146, 860, 1.6, 0),
                              ("C33", 145, 1018, 1.6, 0), ("C35", 388, 1276, 1.7, 0), ("C44", 350, 1412, 1.6, 90), ("C43", 185, 1642, 1.6, 0), ("C37", 1032, 972, 1.7, 0),
                              ("C72", 1192, 948, 1.6, 0), ("C74", 1692, 985, 1.7, 0), ("C46", 1836, 1467, 1.7, 0), ("C23", 1142, 1618, 1.8, 0), ("C59", 2218, 290, 1.6, 90)):  # fmt: skip
        s.word(x, y, t, mm, turn=turn)
    s.frame(2150, 268, 2200, 322)
    s.word(988, 1664, "DRAGON   DATA  LTD  CPU  UK  32K  MKII  ISSUE 6   (P/N.48127)", 2.1, anchor="lm")
    s.word(2324, 1686, "TCL 8322", 1.6)
    for i, t in enumerate(("SIDE 2", "ISSUE 6")):
        s.word(822, 1575 + 28 * i, t, 2.2, POUR)


def board(top, back):
    s = Sheet((0, 0, lay.W, lay.H), 3072, MASK, 10)
    s.pour(lay.POURS, POUR, (8, 52, 42))
    s.copper(lay.TOP, COPPER)
    rnd = random.Random(32)
    for c in lay.CHIPS:  # short ends that leave the pins
        for x, y in pins(c):
            if c[0] != "ram" and rnd.random() < 0.5:
                sx, ln = (1 if x > c[2] else -1), rnd.randrange(14, 34)
                s.line(
                    [(x, y), (x + sx * ln, y), (x + sx * (ln + 9), y + rnd.choice((-9, 9)))]
                    if c[6] != -90
                    else [(x, y), (x, y + (ln if y > c[3] else -ln))],
                    4,
                    COPPER,
                )
    for c in lay.CHIPS:  # the memory chips are joined pin to pin, one step up
        if c[0] == "ram" and c[2] < 1840 + 260 * (c[3] < 300):
            for i in range(7):
                y = c[3] + (3.5 - i) * 25.4
                s.line([(c[2] + 40, y), (c[2] + 54, y - 4), (c[2] + 72, y - 21), (c[2] + 84, y - 25)], 4, COPPER)
    s.grain(1)
    names(s)
    for x, y, r in [*pads(), *((x, y, 9) for x, y in lay.VIAS)]:
        s.dot(x, y, r, PAD)
        s.dot(x - r * 0.1, y - r * 0.15, r * 0.6, (214, 217, 212))
    drill(s)
    x, y, w, h = lay.RACE
    s.im.paste(race(w, h, s.k * 10), tuple(round(v) for v in s.p(x - w * 5, y - h * 5)))
    s.im.save(top)
    s = Sheet((0, 0, lay.W, lay.H), 2048, BMASK, 10)
    s.pour(lay.POURS_BACK, BPOUR, (8, 48, 38))
    for pts in back_tracks():
        s.line(pts, 4.6, BCOPPER)
    s.grain(2)
    for x, y, r in [*pads(), *((x, y, 8) for x, y in lay.VIAS)]:
        s.dot(x, y, r * 1.05, (124, 132, 126))
        s.dot(x + r * 0.15, y - r * 0.2, r * 0.72, (212, 216, 212))
    s.word(1338, 950, "SIDE 1", 2.8, SILK, mirror=True)
    drill(s)
    s.im.save(back)


def race(w, h, k):
    """Blue printed inspection label; its number is left out."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (214, 216, 212))
    d = art.ImageDraw.Draw(im)
    ink = (44, 82, 150)
    d.rectangle((1.2 * k, 1.4 * k, 10.6 * k, 10.6 * k), outline=ink, width=round(0.3 * k))
    d.polygon([(5.0 * k, 7.6 * k), (8.6 * k, 2.6 * k), (10.0 * k, 4.4 * k), (6.6 * k, 9.4 * k)], fill=ink)
    t = art.Image.new("L", (round(9 * k), round(3 * k)), 0)
    art.ImageDraw.Draw(t).text(
        (t.width / 2, t.height / 2), "RACE", font=face(FONT, 2.3 * k * 1.35), fill=255, anchor="mm"
    )
    t = t.rotate(90, expand=True)
    im.paste(ink, (round(1.6 * k), round(1.6 * k)), t)
    d.text((3.0 * k, 28.6 * k), "M", font=face(FONT, 2.2 * k * 1.35), fill=ink, anchor="mm")
    return im


# --- power board ------------------------------------------------------------------------------------


def power_pads():
    out = [(x, y) for y, _ in lay.DIODES for x in (-33.4, -20.2)]
    out += [(lay.PL10[0] + (i - 4) * 3.96, lay.PL10[1]) for i in range(9)]
    out += [(lay.DE9_X + (i - 2) * 2.77, 352.0) for i in range(5)] + [
        (lay.DE9_X + (i - 1.5) * 2.77, 349.4) for i in range(4)
    ]
    out += [(lay.SWITCH_X + a, 316.0 + 5.2 * i) for i in range(7) for a in (-2.4, 2.4)]
    out += [(lay.MONITOR_X + a, b) for a, b in ((-7, 350), (-3.6, 347.4), (0, 350.6), (3.6, 347.4), (7, 350))]
    out += [(x + s * 23.2, y) for x, y in lay.BIGCAPS for s in (-1, 1)] + [
        (-14.9, 341.4),
        (-14.9, 311.0),
        (-5.9, 334),
        (-5.9, 314),
        (105.2, 337.4),
        (105.2, 306),
    ]
    out += [
        (-52.6, 305.3),
        (-38, 305.3),
        (-50, 299.7),
        (-37, 299.7),
        (-17.2, 284),
        (-17.2, 297),
        (-3.6, 284),
        (-3.6, 297),
        (-13.3, 284),
        (-13.3, 297),
        (-9.8, 284),
        (-9.8, 297),
    ]
    out += [
        (-90.9, 294),
        (-90.9, 306.5),
        (18, 312),
        (27.6, 312),
        *((93.8, 302 + 2.54 * i) for i in range(3)),
        *((96.6, 319 + 2.54 * i) for i in range(3)),
        (95.7, 329.6),
        (95.7, 334.4),
    ]
    return out + [(x, 291.6 - 1.2) for x in (-124, -118, -111, -104)]


def power(back=False):
    x0, x1, y0, y1 = lay.PWR
    s = Sheet((x0, -y1, x1, -y0), round((x1 - x0) * WPPM), BLUE, 1)
    rnd = random.Random(7)
    if back:  # no picture shows this side: broad plain tracks between the pads that are known
        t = 2.6
        for pts in ([(-20, 340), (7, 355)], [(53.6, 355), (57, 355)], [(103.4, 355), (105, 337)], [(18, 312), (18, 296), (-3.6, 296)], [(27.6, 312), (60, 300), (93.8, 302)],
                    [(-33.4, 340), (-43, 347)], [(-33.4, 334), (-43, 336)], [(-33.4, 320), (-43, 322)], [(-33.4, 315), (-43, 316)], [(-20.2, 340), (-20.2, 306)], [(-59, 286), (-80, 292), (-104, 290)],
                    [(-55, 286), (-73.7, 347)], [(-51, 286), (-51, 299)], [(-47, 286), (-37, 299)], [(-43, 286), (-17, 284)], [(-39, 286), (-3.6, 284), (90, 288), (96, 319)], [(-31, 286), (-14.9, 311)], [(-35.5, 286), (-13.3, 297)]):  # fmt: skip
            s.line([(x, -y) for x, y in pts], t + rnd.random() * 1.6, BLUELINE)
        s.rect((x0 + 2, -y0 - 2, x1 - 2, -y0 - 4.6), fill=BLUELINE)
        s.rect((x0 + 2, -y1 + 2, -40, -y1 + 5), fill=BLUELINE)
    s.grain(3)
    if not back:
        a, b, c, d = lay.SINK
        for r in ((a - 1, c - 1, b + 1, d + 0.6), (lay.MOD[0] + 0.4, lay.MOD[2] - 3, lay.MOD[1] + 2.4, lay.MOD[3] - 2), (-62.6, 283.4, -24.6, 291.4), (-51.2, 311.4, -39.6, 361.6),
                  (-29.6, 344.6, 0.2, 362), (-91.6, 346, -69.8, 362)):  # fmt: skip
            s.frame(r[0], -r[1], r[2], -r[3], 0.3)
        for i, (y, _) in enumerate(lay.DIODES):
            s.word(-37.4, -y - 1.2, f"D{i + 1}", 1.7)
        for t, x, y, mm in (("MODULATOR", -112, 281.8, 1.8), ("PL11", -89, 343.4, 1.8), ("SW1", -36.6, 347.4, 1.8), ("PL9", -4.6, 342.6, 1.8), ("PL10", -33, 293.4, 1.7),
                            ("C1", -56, 304.6, 1.8), ("C2", -55, 309.4, 1.7), ("R2", -34, 299.6, 1.7), ("C5", -14.9, 306.4, 1.8), ("R5", -5.9, 311, 1.7), ("REG 1", -4.4, 306.8, 1.7),
                            ("C3", -19, 299.6, 1.7), ("R3 R4", -11.6, 299.6, 1.6), ("C4", -3.6, 299.6, 1.7), ("REG 3", 98.8, 327.6, 1.6), ("REG 2", 98.4, 310.6, 1.6), ("C7", 96.6, 338.8, 1.7),
                            ("C8", 105.4, 340.2, 1.7), ("R1", -90.6, 310, 1.7), ("+", 105.2, 303, 2.4)):  # fmt: skip
            s.word(x, -y, t, mm)
        s.dot(-87.6, -327.4, 1.5, None, outline=SILK, width=2)
        s.word(-87.6, -327.4, "C", 1.5)
        s.word(-85.0, -327.4, "Dragon Data Ltd", 1.9, anchor="lm")
        s.word(-85.0, -323.4, "Iss. 3", 1.9, anchor="lm")
    for x, y in power_pads():
        s.dot(x, -y, 1.15, (150, 154, 152))
        s.dot(x - 0.15, -y - 0.15, 0.75, (208, 210, 206))
    for x, y in lay.PWR_SCREWS:
        s.dot(x, -y, 1.9, HOLE)
    return s.im


# --- small print --------------------------------------------------------------------------------------


def label(w, h, lines, bg, ink, size, notch=True):
    """Chip face, w x h mm with h along the pins; it reads along the pins, the notch at the left."""
    k = PPM * 2
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    mid = im.height / 2
    if notch:
        r = 1.0 * k
        d.ellipse((-r, mid - r, r, mid + r), fill=tuple(c // 2 for c in bg))
    if h > 45:  # round marks of the mould near both ends
        for x in (0.13, 0.87):
            d.ellipse(
                (im.width * x - 1.5 * k, mid - 1.5 * k, im.width * x + 1.5 * k, mid + 1.5 * k),
                fill=tuple(int(c * 0.72) for c in bg),
            )
    f = face(FONT, size * k * 1.35)
    wide = max(d.textlength(s, font=f) for s in lines)
    if wide > im.width * 0.82:
        f = face(FONT, size * k * 1.35 * im.width * 0.82 / wide)
        wide = im.width * 0.82
    for i, s in enumerate(lines):
        d.text(
            ((im.width - wide) / 2 + 0.4 * k, mid + (i - (len(lines) - 1) / 2) * size * 1.35 * k),
            s,
            font=f,
            fill=ink,
            anchor="lm",
        )
    return im.rotate(-90, expand=True).resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def strip(bg, bands, w=72, h=16):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in bands:
        d.rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def sticker(w, h, ppm, bg, rows, boxes=()):
    """Flat label: boxes of (x0, y0, x1, y1, colour), rows of (text, x, y, size mm, colour)."""
    k = ppm * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1, c in boxes:
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=c)
    for s, x, y, mm, c in rows:
        d.text((x * k, y * k), s, font=face(FONT, mm * k * 1.35), fill=c, anchor="mm")
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def capital(rows, bg, ink, w=60, h=54):
    """Sleeve of a lying capacitor, along x and once round: print on the side that looks up."""
    im = art.Image.new("RGB", (round(w * 6), round(h * 6)), bg)
    d = art.ImageDraw.Draw(im)
    for s, x, y, mm in rows:
        d.text((x * 6, y * 6), s, font=face(FONT, mm * 6 * 1.35), fill=ink, anchor="mm")
    return im


def artwork(a):
    board(f"{a}/dragon32_board.png", f"{a}/dragon32_back.png")
    at = art.Atlas(2048, 3328, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in (bits.PATCHES | EXTRA).items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {
        "power": power(),
        "powerback": power(True).transpose(art.Image.FLIP_LEFT_RIGHT),
        "keyback": keyboard_back(),
        "keyfront": keyboard_front(),
    }
    chip, faint = bits.PATCHES["chip"], {"IC26": (108, 104, 96), "IC35": (108, 104, 96), "IC15": (104, 104, 104)}
    for c in lay.CHIPS:
        pic = "ram" if c[0] == "ram" else c[1]
        if pic not in pics:
            wide = 15.24 if c[5] else 7.62
            pics[pic] = label(
                wide - 2.0,
                c[4] / 2 * 2.54 + 0.3,
                c[7],
                chip,
                faint.get(c[1], (160, 160, 158)),
                1.7 if len(c[7]) > 2 else 2.0 if c[5] else 1.6,
            )
    red, brown, black, org, yel, vio, blu = (
        (170, 40, 30),
        (92, 52, 32),
        (30, 26, 26),
        (214, 104, 40),
        (226, 188, 44),
        (104, 62, 120),
        (50, 76, 140),
    )
    gold, body = (180, 146, 66), (208, 170, 126)
    sets = {
        "n": (brown, black, org),
        "r": (red, red, brown),
        "o": (org, org, red),
        "y": (yel, vio, org),
        "b": (blu, red, red),
    }
    for n, s in sets.items():
        pics[f"s_{n}"] = strip(
            body, [(0.16 + j * 0.15, 0.25 + j * 0.15, c) for j, c in enumerate(s)] + [(0.74, 0.83, gold)]
        )
    pics["s_d"] = strip((206, 112, 40), [(0.12, 0.28, black)])
    pics["s_g"] = strip((150, 156, 164), [(0.12, 0.24, black), (0.44, 0.56, (222, 224, 224))])
    pics["s_w"] = strip((196, 198, 194), [])
    pics["s_big"] = strip((28, 28, 30), [(0.82, 0.92, (214, 214, 210))])
    pics["s_r5"] = strip(
        EXTRA["magenta"], [(0.2, 0.28, brown), (0.36, 0.44, black), (0.52, 0.6, black), (0.74, 0.82, gold)]
    )
    ink = (58, 44, 104)
    pics["lilac"] = capital([(t, x, y, 3.0) for y in (15, 33, 51) for t, x in (("4700µF 16V", 20, ), ("4700µF 16V", 46))], EXTRA["lilac"], ink)  # fmt: skip
    pics["cap5"] = capital(
        [(t, x, y, 5.0) for y in (9, 27, 45) for t, x in (("220µF", 18), ("25V", 44))], EXTRA["gold5"], (84, 48, 24)
    )
    pics["cap8"] = capital(
        [(t, x, y, 4.4) for y in (9, 27, 45) for t, x in (("470µF", 18), ("35V", 44))], (26, 26, 30), (190, 192, 196)
    )
    pics["xl1"] = sticker(8.4, 12.2, 12, (176, 172, 156), [])
    pics["xl1"].paste(
        label(8.4, 12.2, lay.CRYSTALS[0][6], (176, 172, 156), (92, 84, 70), 1.7, False).resize(pics["xl1"].size)
    )
    pics["xl2"] = sticker(
        11.4,
        9.4,
        12,
        (176, 172, 156),
        [("14.2180", 5.7, 3.4, 1.9, (92, 84, 70)), ("IQDD", 5.7, 6.4, 1.9, (92, 84, 70))],
    )
    pics["astec"] = sticker(
        15.0,
        30.0,
        10,
        (214, 214, 210),
        [("UM1286", 0, 0, 0.1, black)],
        [(9.0, 0, 15.0, 30, (190, 40, 34)), (9.0, 13, 11.6, 30, (24, 24, 26))],
    )
    t = art.Image.new("RGB", (240, 40), (214, 214, 210))
    art.ImageDraw.Draw(t).text((120, 20), "U M 1 2 8 6", font=face(FONT, 30), fill=(60, 60, 62), anchor="mm")
    pics["astec"].paste(t.rotate(-90, expand=True), (40, 30))
    pics["relay"] = label(10.8, 15.8, ("OMRON  JAPAN", "G2E", "12VDC"), EXTRA["relay"], (190, 192, 190), 1.8, False)
    pics["lm309"] = sticker(
        16.0, 16.0, 10, (168, 168, 164), [("LM309K", 8, 6.2, 2.2, (70, 70, 70)), ("P8236", 8, 9.6, 2.0, (70, 70, 70))]
    )
    pics["reg"] = sticker(
        10.0, 9.0, 12, chip, [("LM340T", 5, 3.2, 1.6, (150, 150, 150)), ("7812", 5, 6.0, 1.6, (150, 150, 150))]
    )
    pics["film"] = sticker(
        10.4, 5.2, 12, EXTRA["yellow"], [("220nK", 5.2, 1.7, 1.6, black), ("63", 5.2, 3.8, 1.6, black)]
    )
    pics["dot13"] = sticker(11.2, 11.2, 12, (226, 208, 178), [("13", 5.6, 5.6, 3.4, (120, 90, 70))]).rotate(
        160, fillcolor=(226, 208, 178)
    )
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        r, e = at.add(im), 0.03 if n == "lm309" else 0  # no dark rim round a label that must melt into its can
        w, h = (r[2] - r[0]) * e, (r[3] - r[1]) * e
        rects[n] = ((r[0] + w, r[1] + h, r[2] - w, r[3] - h), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/dragon32_inside.png")
    return {"in_uv": uv, "in": rects}


__all__ = ["KB", "KEYSCREWS", "PEGS", "artwork"]
