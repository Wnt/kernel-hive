"""Artwork for the inside of the Atari 1040STF: both sides of the main board, the back of the keyboard, the board of the power
supply, and an atlas with chip faces, labels and bands. All drawn from atarist_layout.py; no photo is used."""

import math
import random

import art
import bits
from machines import atarist_layout as lay
from machines.zx81_art import face

K = 2048 / lay.W
PPM = 10.0
SILK, PAD, PAD_HI = (214, 222, 212), (146, 156, 146), (206, 212, 204)
MASK, TRACK, EDGE = (22, 66, 50), (38, 96, 70), (176, 180, 174)
COLOURS = {
    **bits.PATCHES, "resistor": (206, 170, 128), "green": (52, 170, 146), "lime": (152, 190, 84), "earth": (96, 172, 62), "bluecan": (54, 138, 214), "navy": (30, 34, 62), "ferrite": (168, 146, 116),
    "rpack": (186, 34, 44), "coilorange": (184, 96, 40), "diode": (176, 60, 36), "wirered": (206, 48, 62), "wireblue": (44, 128, 196), "ribbon": (206, 208, 208), "glue": (212, 218, 222),
    "header": (228, 226, 212), "pcbedge": (70, 100, 74), "pcbbrown": (146, 96, 40), "orange": (214, 98, 32), "sleeve": (92, 30, 36), "yellow": (214, 176, 60), "cream": (222, 218, 204), "copper": (176, 104, 56),
    "din": (30, 30, 32), "tin": (170, 170, 162), "screwdark": (120, 122, 122), "heatsink": (196, 200, 200), "void": (10, 10, 11), "bead": (62, 64, 70), "cap": (26, 26, 34),
}  # fmt: skip
BANDS = {"k": (28, 24, 22), "b": (104, 58, 32), "r": (186, 40, 34), "o": (214, 100, 34), "y": (222, 180, 40), "g": (52, 118, 60), "u": (50, 74, 140), "v": (120, 70, 140), "n": (110, 72, 50), "w": (226, 224, 214)}  # fmt: skip


class Sheet:
    """A drawing at twice its size; k = pixels a unit."""

    def __init__(self, w, h, k, bg):
        self.k = k * 2
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def line(self, pts, w, col):
        q = [(x * self.k, y * self.k) for x, y in pts]
        self.d.line(q, fill=col, width=max(1, round(w * self.k)), joint="curve")

    def dot(self, x, y, r, col, ry=None):
        k, ry = self.k, ry or r
        self.d.ellipse(((x - r) * k, (y - ry) * k, (x + r) * k, (y + ry) * k), fill=col)

    def box(self, x0, y0, x1, y1, fill=None, line=None, w=1.6):
        k = self.k
        self.d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=fill, outline=line, width=max(1, round(w * k)))

    def poly(self, pts, col):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=col)

    def word(self, x, y, s, size, col=SILK, turn=0, kind="bold", mirror=False):
        """`size` is the height of the capitals; x, y the middle; turn 90 reads downwards."""
        f = face(kind, size * self.k / 0.72)
        t = art.Image.new("L", (round(f.getlength(s)) + 8, round(f.size * 1.5)), 0)
        art.ImageDraw.Draw(t).text((4, t.height / 2), s, font=f, fill=255, anchor="lm")
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        t = t.rotate(-turn, expand=True)
        self.im.paste(col, (round(x * self.k - t.width / 2), round(y * self.k - t.height / 2)), t)

    def save(self, path, part=0.5):
        self.im.resize((round(self.im.width * part), round(self.im.height * part)), art.Image.LANCZOS).save(path)


def all_chips():
    """Every two-row chip as (ref, x, y, pins, width, turned, socket, lines), the memory included."""
    ram = [
        (r, lay.RAM_X[i] + dx, y, 16, 7.62, 0, 0, (lay.MOT, "YQQ8714" if i < 5 else "YQQ8709"))
        for refs, dx, y in lay.RAM_ROWS
        for i, r in enumerate(refs.split())
    ]
    return [*lay.CHIPS, *ram]


def chip_pads(x, y, pins, wide, turned):
    n = pins // 2
    out = [(s * wide / 2, (i - (n - 1) / 2) * 2.54) for s in (-1, 1) for i in range(n)]
    return [(x + b * lay.KX, y + a * lay.KY) if turned else (x + a * lay.KX, y + b * lay.KY) for a, b in out]


def plcc_pads(x, y):
    out = []
    for i in range(17):
        a = (i - 8) * 2.54 * 0.5
        for r in (9.6, 11.6) if i % 2 else (10.6, 12.6):
            out += [(x + a * lay.KX, y + s * r * lay.KY) for s in (-1, 1)] + [
                (x + s * r * lay.KX, y + a * lay.KY) for s in (-1, 1)
            ]
    return out


def pads():
    out = []
    for _, x, y, pins, wide, turned, _, _ in all_chips():
        out += chip_pads(x, y, pins, wide, turned)
    for _, x, y, _ in lay.PLCC:
        out += plcc_pads(x, y)
    for x, y, span, along, *_ in lay.AXIAL:
        out += [(x + s * span / 2 * (1 - along), y + s * span / 2 * along) for s in (-1, 1)]
    for x, y, ln, along in lay.PACKS:
        n = round(ln / 2.54)
        out += [(x + (i - (n - 1) / 2) * 10.5 * (1 - along), y + (i - (n - 1) / 2) * 10.5 * along) for i in range(n)]
    for x, y, ln, _, turn, _ in lay.CANS:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        out += [(x + q * (ln / 2 + 4) * c * lay.KX, y - q * (ln / 2 + 4) * s * lay.KY) for q in (-1, 1)]
    return out


BUNDLES = [  # tracks: count, first line, last line, as seen on the photo between the parts
    (8, [(60, 648), (60, 560), (200, 400), (200, 200)], [(110, 648), (110, 600), (268, 440), (268, 200)]), (9, [(120, 790), (440, 790), (560, 670), (560, 560)], [(120, 765), (400, 765), (500, 665), (500, 560)]),
    (10, [(150, 640), (260, 560), (900, 560), (1190, 700)], [(150, 590), (240, 530), (900, 590), (1190, 745)]), (12, [(900, 780), (1060, 780), (1100, 740), (1100, 690)], [(900, 812), (1090, 812), (1145, 757), (1145, 690)]),
    (12, [(700, 700), (780, 780), (900, 780)], [(760, 700), (860, 812), (900, 812)]), (14, [(1160, 540), (1160, 350), (1240, 270)], [(1235, 600), (1235, 470), (1300, 405)]),
    (16, [(1320, 500), (1370, 560), (1370, 900)], [(1395, 480), (1455, 540), (1455, 700)]), (16, [(1420, 516), (1640, 516), (1660, 500)], [(1400, 498), (1640, 480), (1660, 470)]),
    (10, [(1290, 420), (1290, 520), (1220, 600)], [(1345, 420), (1345, 530), (1300, 600)]), (10, [(1540, 200), (1540, 470)], [(1570, 200), (1570, 470)]), (12, [(1660, 470), (1660, 540)], [(1730, 470), (1730, 540)]),
    (8, [(400, 690), (480, 690), (600, 820)], [(400, 640), (510, 640), (680, 820)]), (10, [(1060, 830), (1060, 1000)], [(1085, 830), (1085, 1000)]), (12, [(1180, 760), (1330, 760)], [(1180, 820), (1330, 820)]),
    (9, [(700, 100), (700, 300), (560, 440)], [(655, 170), (655, 290), (520, 425)]), (7, [(330, 170), (330, 200)], [(420, 170), (420, 200)]), (12, [(1180, 1010), (1330, 1010)], [(1180, 990), (1330, 990)]),
]  # fmt: skip


def tracks(s, col, dark, flip):
    rnd = random.Random(1040 + flip)
    for n, a, b in BUNDLES:
        for i in range(n):
            t = i / (n - 1)
            m = max(len(a), len(b))
            q = [
                tuple(a[min(j, len(a) - 1)][c] * (1 - t) + b[min(j, len(b) - 1)][c] * t for c in (0, 1))
                for j in range(m)
            ]
            q = [(x + 14 * flip, y + 9 * flip) for x, y in q]
            s.line(q, 3.4, dark)
            s.line(q, 1.7, col)
    for y0 in (906, 1012):  # address lines along the memory
        for i in range(7):
            s.line([(50, y0 + i * 3.4), (1100, y0 + i * 3.4)], 1.5, col)
    for i, x in enumerate(lay.RAM_X):
        for d in (-6, 0, 6):
            s.line([(x + d, 1006), (x + d, 816), (x + d + (i % 3 - 1) * 14, 798)], 1.5, col)
    for x, y in pads()[:: 3 if not flip else 2]:
        dx, dy = rnd.choice(((0, 26), (0, -26), (18, 18), (-18, 18), (18, -18), (-18, -18)))
        s.line([(x, y), (x + dx * 0.6, y + dy * 0.6), (x + dx * 0.6 + (dx and 0), y + dy * 1.7)], 1.5, col)
    vias = []
    near = [*pads(), *((c[1], c[2] - c[3] / 4 * 2.54 * lay.KY - 12) for c in all_chips() if c[3] <= 20)]
    while len(vias) < 420:
        x, y = rnd.uniform(20, 1780), rnd.uniform(60, 1020)
        if x > 1440 and y > 700 or lay.BOX[0] - 8 < x < lay.BOX[1] + 8 and lay.BOX[2] < y < lay.BOX[3]:
            continue
        if any(
            abs(x - a) < 6 + size * len(t) * 0.42 and abs(y - b) < size + 6
            for t, a, b, size, turn in lay.WORDS
            if not turn
        ) or any(math.dist((x, y), p) < 9 for p in near):
            continue
        vias.append((x, y))
    return vias


def board(path, under):
    s = Sheet(lay.W, lay.H, K, (24, 82, 56) if under else MASK)
    o = -lay.LEFT  # the picture starts left of PX 0

    class Shifted:
        k, d = s.k, s.d

        def __getattr__(self, n):
            f = getattr(s, n)
            if n in ("line", "poly"):
                return lambda pts, *a, **k: f([(x + o, y) for x, y in pts], *a, **k)
            if n == "box":
                return lambda x0, y0, x1, y1, *a, **k: f(x0 + o, y0, x1 + o, y1, *a, **k)
            return lambda x, *a, **k: f(x + o, *a, **k)

    b = Shifted()
    vias = tracks(b, (46, 118, 82) if under else TRACK, (18, 66, 46) if under else (18, 56, 43), under)
    for x, y in vias:
        b.dot(x, y, 4.4, PAD)
        b.dot(x, y, 1.7, (60, 74, 64))
    # bare tinned border round the edge, with its row of small holes
    edge = [
        ((-18, 505), (-18, 1064)),
        ((-18, 1046), (1480, 1046)),
        ((1462, 724), (1462, 1064)),
        ((1462, 728), (1796, 728)),
        ((1779, 0), (1779, 742)),
        ((0, 505), (0, 1046)),
        ((40, 9), (1793, 9)),
    ]
    for (x0, y0), (x1, y1) in edge:
        b.line([(x0, y0), (x1, y1)], 30 if y0 > 20 else 18, EDGE)
        n = int(math.dist((x0, y0), (x1, y1)) // 42)
        for i in range(1, n):
            b.dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, 1.8, (70, 74, 70))
    x0, x1, y0, y1 = lay.BARE
    b.box(x0, y0, x1, y1, None, EDGE, 7)
    x0, x1, y0, y1, _ = lay.BOX
    b.box(x0, y0, x1, y1, None, EDGE, 9)
    if not under:
        silk(b)
    for x, y in pads():
        b.dot(x, y, 4.6, PAD)
        b.dot(x - 0.6, y - 0.6, 3.0, PAD_HI)
    for x, y, r, ring in lay.HOLES:
        b.dot(x, y, ring * lay.KX, (186, 190, 184))
        b.dot(x, y, ring * lay.KX * 0.86, (158, 162, 156))
        b.dot(x, y, r * lay.KX + 0.8, (16, 18, 17))
    x, y, w, h = lay.OVAL
    for q, c in ((9, (206, 212, 206)), (5, MASK), (0, (16, 18, 17))):
        s.d.rounded_rectangle(
            [v * s.k for v in (x + o - w / 2 - q, y - h / 2 - q, x + o + w / 2 + q, y + h / 2 + q)],
            (w / 2 + q) * s.k,
            fill=c,
        )
    s.save(path, 0.36 if under else 0.5)


def silk(b):
    for ref, x, y, pins, wide, turned, _, _ in all_chips():
        ln, w = pins / 4 * 2.54 + 1.0, wide / 2 + 1.6
        a, c = (ln * lay.KX, w * lay.KY) if turned else (w * lay.KX, ln * lay.KY)
        b.box(x - a, y - c, x + a, y + c, None, SILK, 1.4)
        if pins <= 20:
            b.word(x, y - c - 7, ref, 7.5)
        else:
            b.word(x - a - 9, y + c - 14, ref, 8, turn=90)
    for ref, x, y, _ in lay.PLCC:
        b.box(x - 71, y - 71, x + 71, y + 71, None, SILK, 1.8)
        b.word(x + 80, y, ref, 9, turn=90)
    n = 0
    for x, y, span, along, *_ in lay.AXIAL:
        q = span / 2 - 8
        a, c = (5.2, q) if along else (q, 5.2)
        b.box(x - a, y - c, x + a, y + c, None, SILK, 1.0)
        n += 1
    for x, y, ln, along in lay.PACKS:
        q = ln / 2 * 4.2 + 2
        a, c = (6, q) if along else (q, 6)
        b.box(x - a, y - c, x + a, y + c, None, SILK, 1.2)
    for x0, x1, cx in ((1244, 1505, 0), (1572, 1794, 0), (960, 1050, 0), (604, 700, 0)):
        b.line([(x0, 14), (x0, 60 if x0 > 1200 else 86), (x1, 60 if x0 > 1200 else 86), (x1, 14)], 1.6, SILK)
    for y in ((34, 118), (136, 222)):
        b.line([(0, y[0]), (30, y[0]), (30, y[1]), (0, y[1])], 1.6, SILK)
    b.line([(20, 268), (54, 268), (54, 464), (20, 464)], 1.6, SILK)
    x, y, w, h, _ = lay.HEADERS["J9"]
    b.box(x - 11, y - 46, x + 11, y + 46, None, SILK, 1.4)
    for x, y, r in ((565, 572, 29), (1757, 548, 17)):
        b.d.ellipse(
            [q * b.k for q in (x - lay.LEFT - r, y - r, x - lay.LEFT + r, y + r)], outline=SILK, width=round(1.4 * b.k)
        )
    for t, x, y, size, turn in lay.WORDS:
        b.word(x, y, t, size, turn=turn)


def key_back(path):
    """Back of the keyboard as seen from below: 444 x 146 mm, its rear edge up, the machine's right side at the left."""
    s = Sheet(444, 146, 2048 / 444, (24, 96, 70))
    rnd = random.Random(94)
    dark, lite = (20, 84, 62), (40, 122, 90)
    for i in range(26):
        y = 4 + i * 1.5
        s.line([(150, y), (190 + 4 * i, y), (200 + 4 * i, y + 8), (440, y + 8)], 0.5, dark if i % 2 else lite)
    for i in range(18):
        s.line([(84 + i * 1.4, 34), (84 + i * 1.4, 52), (70 + i * 1.1, 62), (70 + i * 1.1, 88)], 0.45, lite)
    # window with the bare tracks under a clear film
    s.poly([(80, 88), (124, 88), (124, 78), (436, 78), (436, 124), (80, 124)], (92, 128, 62))
    for i in range(700):
        x, y = rnd.uniform(81, 434), rnd.uniform(79, 123)
        if y > 88 or x > 126:
            s.line(
                [(x, y), (x + rnd.uniform(-3, 3), y + rnd.uniform(-1, 1))],
                0.25,
                rnd.choice(((136, 160, 84), (74, 108, 54), (118, 148, 78))),
            )
    for i in range(34):
        x = 84 + i * 10.3
        for q in range(3):
            y = 92 + q * 11 + (i % 2) * 3
            s.line([(x, y), (x, y + 7)], 1.1, (120, 88, 54))
    s.line([(80, 124), (80, 86), (94, 86)], 0.5, SILK)
    s.line([(80, 126), (436, 126)], 0.5, SILK)
    s.d.rounded_rectangle([q * s.k for q in (8, 46, 76, 116)], 3 * s.k, fill=(172, 178, 174))
    s.dot(42, 74, 1.7, (90, 94, 92))
    for x, y in ((92, 60), (92, 72), (150, 70), (164, 92), (172, 60)):
        for q in range(rnd.randint(2, 4)):
            s.line([(x + q * 4, y), (x + q * 4, y + 9)], 0.5, (190, 196, 188))
    for x in range(180, 436, 13):
        y = 40 + (x * 7) % 26
        s.line([(x, y), (x, y + 10)], 0.6, (176, 186, 176))
        s.dot(x, y, 1.0, PAD_HI)
        s.dot(x, y + 10, 1.0, PAD_HI)
    s.box(84, 36, 128, 53, None, SILK, 0.35)
    for t, x, y in (("DIODE", 92, 56), ("10KΩ", 116, 56), ("J1", 16, 6), ("HD6301V1", 118, 13)):
        s.word(x, y, t, 1.9)
    s.save(path)


def psu_top():
    """Component side of the Mitsumi board, 127 x 85 mm."""
    k = 4
    s = Sheet(127, 85, k, (150, 98, 40))
    ink = (226, 214, 186)
    s.word(48, 5, "MITSUMI ELEC CO", 2.2, ink, 180)
    s.word(86, 80, "TCI-ALS 94V-0", 2.0, ink)
    for x0, y0, x1, y1 in (
        (4, 18, 26, 34),
        (62, 32, 92, 72),
        (30, 6, 44, 60),
        (96, 4, 112, 20),
        (96, 40, 114, 56),
        (16, 66, 34, 78),
        (44, 22, 60, 40),
    ):
        s.box(x0, y0, x1, y1, None, ink, 0.4)
    for i in range(9):
        s.box(46 + (i % 3) * 5, 44 + (i // 3) * 9, 49 + (i % 3) * 5, 51 + (i // 3) * 9, None, ink, 0.3)
    s.line([(40, 2), (40, 83)], 0.5, ink)
    s.im = s.im.resize((s.im.width // 2, s.im.height // 2), art.Image.LANCZOS)
    return s.im


def chip_face(w, h, lines, size=1.7, ink=(150, 150, 146), bg=None):
    """Face of a chip, w x h mm with h along its pins; the lines read along it, from the notch."""
    k = PPM
    bg = bg or COLOURS["chip"]
    im = art.Image.new("RGB", (round(h * k), round(w * k)), bg)
    d = art.ImageDraw.Draw(im)
    r = 1.2 * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=tuple(c // 2 for c in bg))
    size = min(size, w / (len(lines) * 1.75))
    widest = max(face("cond", size * k / 0.72).getlength(t) for t in lines)
    size *= min(1, im.width * 0.84 / widest)
    for i, t in enumerate(lines):
        d.text(
            (im.width * 0.52, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.6 * k),
            t,
            font=face("cond", size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im.rotate(-90, expand=True)


def square_face(lines):
    k = PPM
    im = art.Image.new("RGB", (round(24 * k),) * 2, (38, 38, 40))
    d = art.ImageDraw.Draw(im)
    d.ellipse((11.2 * k, 1.2 * k, 12.8 * k, 2.8 * k), fill=(24, 24, 25))
    for i, t in enumerate(lines):
        d.text((12 * k, (10.4 + 3.4 * i) * k), t, font=face("cond", 2.1 * k / 0.72), fill=(158, 158, 154), anchor="mm")
    return im


def strip(bg, bands):
    im = art.Image.new("RGB", (60, 12), bg)
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate(bands):
        d.rectangle((12 + i * 11, 0, 16 + i * 11, 12), fill=BANDS[c])
    return im


def sleeve(bg, ink, words):
    im = art.Image.new("RGB", (150, 160), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 10, 150, 26), fill=ink)
    d.text((75, 70), words, font=face("bold", 24), fill=ink, anchor="mm")
    d.line((6, 0, 6, 160), fill=tuple(min(255, c + 60) for c in bg), width=5)
    return im


def plate(w, h, bg, ink, lines, k=10):
    """Printed plate or sticker, w x h mm: lines = (x, y, height, text)."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for x, y, size, t in lines:
        d.text((x * k, y * k), t, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    return im


def dark_sheet(path):
    """The power supply's shield: blackened steel with the slanting marks the vents of the case left on it."""
    rnd = random.Random(7)
    base = (52, 49, 47)
    im = art.Image.new("RGB", (640, 520), base)
    d = art.ImageDraw.Draw(im)
    for i in range(-20, 24):
        for _ in range(70):  # each stripe is made of short scratches, denser in places
            t = rnd.random() ** 1.3
            x, y = i * 29 + t * 520 + rnd.gauss(0, 4), 520 - t * 520 + rnd.gauss(0, 4)
            e = rnd.uniform(3, 12)
            d.line((x, y, x + e, y - e), fill=rnd.choice(((60, 56, 53), (64, 60, 56), (57, 53, 50))), width=2)
    for _ in range(900):
        x, y, e = rnd.uniform(0, 640), rnd.uniform(0, 520), rnd.uniform(1, 5)
        d.line(
            (x, y, x + e, y - e * rnd.uniform(-1, 1)),
            fill=rnd.choice(((70, 65, 60), (44, 41, 40), (78, 66, 56))),
            width=1,
        )
    im.save(path)


def artwork(a):
    board(f"{a}/atarist_board.png", 0)
    board(f"{a}/atarist_under.png", 1)
    key_back(f"{a}/atarist_keyback.png")
    dark_sheet(f"{a}/atarist_psushield.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {"psu_top": psu_top()}
    for ref, _, _, pins, wide, _, _, lines in lay.CHIPS:
        if not lines:  # its print was not legible on the photo
            continue
        pics["ic_" + ref] = chip_face(wide - 2.0, pins / 2 * 2.54 + 0.3, lines, 2.2 if pins > 24 else 1.6)
    for d in ("8714", "8709"):
        pics["ram_" + d] = chip_face(5.6, 20.6, (lay.MOT, "YQQ" + d), 1.35)
    for ref, _, _, lines in lay.PLCC:
        pics["ic_" + ref] = square_face(lines)
    for b in {q[4][4:] for q in lay.AXIAL if q[4].startswith("res_")}:
        pics["res_" + b] = strip(COLOURS["resistor"], b)
    for n, ink, words in (
        ("bluecan", (222, 230, 238), ""),
        ("navy", (150, 156, 190), ""),
        ("cap", (170, 170, 176), ""),
        ("sleeve", (206, 180, 170), ""),
    ):
        pics["can_" + n] = sleeve(COLOURS[n], ink, words)
    for *_, t in lay.CRYSTALS:
        pics["y_" + t] = plate(
            13,
            9.4,
            (198, 194, 182),
            (70, 68, 64),
            [(6.5, 3.2, 2.0, t), (6.5, 6.6, 1.7, "NDK" if t[0] == "2" else "NDK JAPAN")],
            12,
        )
    pics["cover"] = plate(41, 125, (170, 171, 158), (120, 121, 110), [], 4)
    lab = art.Image.new("L", (240, 60), 0)
    art.ImageDraw.Draw(lab).text((120, 30), "C070543", font=face("med", 40), fill=255, anchor="mm")
    lab = lab.rotate(90, expand=True)
    pics["cover"].paste((132, 133, 122), (82 - lab.width // 2, 270 - lab.height // 2), lab)
    pics["frame_label"] = plate(
        36, 15, (206, 203, 191), (52, 52, 54), [(18, 5, 2.4, "C070597-011"), (18, 10.4, 1.9, "MADE IN JAPAN")], 9
    )
    pics["ic_hd6301"] = chip_face(13.2, 51.1, ("HD6301V1",), 1.9)
    ribbon = art.Image.new("RGB", (340, 24), COLOURS["ribbon"])
    for i in range(34):
        art.ImageDraw.Draw(ribbon).line(
            (i * 10, 0, i * 10, 24), fill=(160, 162, 162) if i != 33 else (196, 60, 60), width=3
        )
    pics["ribbon"] = ribbon
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/atarist_inside.png")
    return {"in_uv": uv, "in": rects}
