"""The boards of the O2's system module drawn from the tables in `o2_layout`: main board, processor board, memory module."""

import json
import math
import os

import art
from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, LEG, mix, Painter, SILK
from machines.o2 import layout as lay

TOP, UNDER, CPU, DIMM = 8.0, 2.6, 8.0, 7.0  # pixels a millimetre
OLIVE, DARK, TEAL = (72, 98, 48), (48, 72, 37), (22, 74, 62)
PLUM, CREAM, LAVENDER = (44, 32, 40), (226, 214, 184), (128, 112, 132)
BARE = (190, 194, 188)

ib.POINTS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json"))))
ib.MASK["o2"], ib.RIM["o2"] = OLIVE, mix(OLIVE, (150, 150, 90), 0.4)
ib.MASK["o2cpu"], ib.RIM["o2cpu"] = TEAL, (96, 108, 50)
ib.MASK["o2dimm"], ib.RIM["o2dimm"] = (20, 70, 48), (44, 104, 66)
ib.PLAIN.setdefault("tant", (52, 54, 58))


class Board(Painter):
    def shadow(self, x, y, w, h, t=0.55):
        self.rect(x, y, w, h, mix(self.mask, (0, 0, 0), t), 0.6)

    def outline(self, x, y, w, h, cut=0.0, ink=SILK, mm=0.25):
        a, b, c, d = x - w / 2, y - h / 2, x + w / 2, y + h / 2
        pts = [
            (a + cut, b),
            (c - cut, b),
            (c, b + cut),
            (c, d - cut),
            (c - cut, d),
            (a + cut, d),
            (a, d - cut),
            (a, b + cut),
        ]
        self.line([*pts, pts[0]], ink, mm)

    def slanted(self, x, y, w, h, deg):
        """A chip that stands askew: drawn straight on a tile and turned."""
        k = self.k
        side = round((max(w, h) + 5) * k)
        body, mask = art.Image.new("RGB", (side, side), self.mask), art.Image.new("L", (side, side), 0)
        d, m = art.ImageDraw.Draw(body), art.ImageDraw.Draw(mask)
        c = side / 2
        n = int((w - 1) / 1.27) + 1
        for i in range(n):
            t = c + (i - (n - 1) / 2) * 1.27 * k
            q = (t - 0.22 * k, c - (h / 2 + 1.3) * k, t + 0.22 * k, c + (h / 2 + 1.3) * k)
            d.rectangle(q, fill=LEG)
            m.rectangle(q, fill=255)
        q = (c - w / 2 * k, c - h / 2 * k, c + w / 2 * k, c + h / 2 * k)
        d.rectangle(q, fill=ib.CHIP)
        m.rectangle(q, fill=255)
        for i in range(2):
            u = -4.6
            while u < 4.4 - i * 2:
                t = self.rng.uniform(0.35, 0.8)
                v = c + (i - 0.6) * 1.8 * k
                d.rectangle((c + u * k, v, c + (u + t) * k, v + 0.9 * k), fill=(108, 110, 108))
                u += t + self.rng.choice((0.25, 0.25, 0.7))
        body, mask = body.rotate(deg, art.Image.BICUBIC), mask.rotate(deg, art.Image.BICUBIC)
        self.im.paste(body, (round(x * k - side / 2), round(y * k - side / 2)), mask)

    def strokes(self, x, y, w, h, rot, rows=2):
        """Words too small to read in the photos: strokes that spell nothing."""
        a, b = (w, h) if rot % 180 == 0 else (h, w)
        for j in range(rows):
            u, v = -a * 0.32, (j - (rows - 1) / 2) * min(2.0, b * 0.26)
            while u < a * (0.3 if j else 0.36):
                t = self.rng.uniform(0.35, 0.8)
                q = (u + t / 2, v, t, 0.9) if rot % 180 == 0 else (v, u + t / 2, 0.9, t)
                self.rect(x + q[0], y + q[1], q[2], q[3], (108, 110, 108))
                u += t + self.rng.choice((0.25, 0.25, 0.7))

    def chip(self, p):
        if "?" in p[7]:
            self.part((*p[:7], ()))
            self.strokes(*p[:4], p[6], 2 if min(p[2:4]) < 9 else 3)
        else:
            self.part(p)

    def turned(self, x, y, s, mm, ink=SILK, bold=True):
        self.text(x, y, s, mm, 180, ink, bold)

    def fingers(self, x0, x1, y, h, pitch=1.0):
        n = int((x1 - x0 - 1) / pitch)
        for i in range(n):
            self.rect(x0 + 0.8 + (i + 0.5) * (x1 - x0 - 1.6) / n, y, pitch * 0.62, h, GOLD, 0.1, 235)


def _tracks(p):
    """Bundles of parallel tracks from the graphics chips to the memory, as wide as the photo shows them."""
    tone = mix(OLIVE, (150, 158, 96), 0.5)
    runs = (((146, 98), (166, 98), 10), ((143, 70), (143, 56), 8), ((128, 60), (132, 60), 9), ((22, 98), (90, 98), 6), ((90, 60), (90, 40), 6),
            ((64, 56), (64, 80), 6), ((104, 134), (160, 134), 8), ((18, 136), (18, 170), 4))  # fmt: skip
    for (x0, y0), (x1, y1), n in runs:
        (a, b), (c, d) = lay.on(x0, y0), lay.on(x1, y1)
        for i in range(n):
            o = i * 0.72
            q = [(a + o, b), (c + o, d)] if x0 == x1 else [(a, b + o), (c, d + o)]
            q.append((q[-1][0] + 1.6 + 0.3 * i, q[-1][1] + 1.6 + 0.3 * i))
            p.line(q, tone, 0.24)


def board():
    p = Board(lay.BOARD, "o2", TOP, "o2", 31)
    p.ground()
    _tracks(p)
    for x0, x1 in lay.FINGERS:
        (a, y), (b, _) = lay.on(x0, 196.4), lay.on(x1, 0)
        p.rect((a + b) / 2, y, b - a, 7.4, (104, 88, 44))
        p.fingers(a, b, y, 7)
    x, y, w, h = lay.PCI[:4]
    p.shadow(x, y, w + 2, h + 2)
    p.outline(x, y, w + 3, h + 6)
    for x in lay.SLOTS:
        a, b = lay.on(x, sum(lay.SLOT_Y) / 2)
        p.shadow(a, b, 6.6, 166, 0.7)
    p.smalls()
    for q in lay.PARTS:
        p.chip(q)
    for x, y, w, h, _, deg in lay.SLANT:
        p.slanted(x, y, w, h, deg)
    # sinks: the frame of the chip below shows round them
    for x, y, w, h, *_, tone in lay.SINKS:
        p.shadow(x, y, w + 3, h + 3)
        p.rect(
            x,
            y,
            w,
            h,
            {"grey": (132, 126, 116), "gold": (212, 168, 74)}.get(tone, (62, 50, 56)),
            0.4,
            200 if tone == "gold" else 60,
        )
        if tone == "grey":
            p.text(x - w / 2 - 2.6, y, "COPYRIGHT SGI 1996", 1.0, 90)
        for sx, sy in ((-1, -1), (1, 1), (-1, 1)):
            p.hole(x + sx * (w / 2 + 2.4), y + sy * (h / 2 + 1.4), 1.0)
    for x, y, w, h in lay.CPU_SOCKETS:
        p.shadow(x, y, w + 1, h + 2)
        p.pins(x, y, 60, 2, 0.66, h + 1)
    for (x, y), rot in ((lay.on(39.4, 113), 180), (lay.on(49.4, 152.8), 90)):
        s = 1 if rot == 90 else -1
        for i, (t, mm) in enumerate((("adaptec", 3.6), ("AIC-7880P", 1.7), ("", 1.7), ("", 1.7), ("HONG KONG", 1.7))):
            u = -8 + (0 if not i else 2.4 + i * 2.7)
            p.text(*((x + u, y) if rot == 90 else (x, y + s * u)), t, mm, rot, (196, 198, 194)) if t else p.strokes(
                *((x + u, y, 2, 12, 90) if rot == 90 else (x, y + s * u, 12, 2, 0)), 1
            )
    x, y, w, h, _ = lay.MEZZ
    p.shadow(x, y, w + 2, h + 3)
    # words
    p.text(*lay.on(2.7, 138), "COPYRIGHT SILICON GRAPHICS, INC 1996", 1.7, 270, fit=62)
    for x, y, r, mm, s in ((38, 90, 0, 1.2, "BT1"), (66, 53, 0, 1.1, "U12"), (143, 98, 0, 1.1, "U84"), (147, 50, 0, 1.2, "U53"), (163, 55, 90, 1.1, "C271"), (110, 88, 0, 1.0, "U33"),
                           (160, 190, 0, 1.3, "FLASH Clear"), (160, 193.4, 0, 1.3, "Big Endian"), (163, 181, 90, 1.2, "J34"), (100, 15, 0, 1.0, "L12 L13"), (19, 150, 90, 1.0, "C540 C541 C542")):  # fmt: skip
        p.text(*lay.on(x, y), s, mm, r, bold=False)
    for i, x in enumerate(lay.SLOTS):
        p.text(*lay.on(x - 2.8, 199), f"J{i + 1}", 1.2)
    for q in lay.SCREWS:
        p.ring(*q)
    return p.done()


def adapter():
    """Black-covered card with green ends, "O2/LVD FP ADAPTER"."""
    p = Board(lay.ADAPTER, "o2", CPU, None, 41)
    p.ground()
    p.rect(38, 23, 76, 42, (34, 42, 36), 0.4)
    for i in range(36):
        for j in range(4):
            p.disc(6 + i * 1.6, 38 + j * 1.8, 0.35, (150, 150, 120), 120)
    for i in range(8):
        p.rect(19 + i * 4, 14.4, 2.2, 1.6, (140, 40, 34), 0.3)
    for q in lay.ADAPTER_PARTS:
        p.chip(q)
    p.text(12, 3, "O2/LVD FP ADAPTER", 1.3)
    p.cube(56, 4.4, 4.6)
    p.text(66, 4, "SiliconGraphics", 1.8, fit=15)
    p.rect(52, 36, 15, 5, (232, 232, 226), 0.3)
    p.text(52, 36, "SO 9904", 2.3, 0, (30, 30, 32))
    p.rect(54, 42.4, 26, 5, (226, 150, 40), 0.6)
    for x, y in ((4, 42), (78, 26), (78, 42)):
        p.hole(x, y, 1.6)
    return p.done()


def plain_under(b, seed):
    p = Board(b, "o2", UNDER, None, seed)
    p.ground()
    r = p.rng
    for _ in range(int(b.size[0] * b.size[1] / 28)):
        p.disc(r.uniform(2, b.size[0] - 2), r.uniform(2, b.size[1] - 2), 0.45, (170, 172, 130), 120)
    return p.done()


FRONT = type("Front", (), {"size": (168.0, 164.0)})  # x from the module's side, y down from the top


def front_plane():
    """The board that joins the modules, seen from the front: feet of the sockets, small parts, nothing else is known."""
    p = Board(FRONT, "o2", 5, None, 43)
    p.ground()
    r = p.rng
    for x, y, nx, ny in ((9, 105, 2, 88), (95.4, 102.6, 2, 54), (128.6, 102.6, 2, 54), (163, 96, 2, 54)):
        p.pins(x, y, nx, ny, 2.4, 1.27)
    p.pins(114.6, 14, 12, 2, 4.2, 4.6)
    for x, y in ((24, 20), (24, 150), (62, 40), (62, 126), (112, 46), (112, 156), (146, 40), (146, 156)):
        p.ring(x, y, 3.6, 1.8)
    for _ in range(300):
        x, y = r.uniform(18, 150), r.uniform(30, 160)
        p.rect(x, y, *r.choice(((1.8, 0.9), (0.9, 1.8))), r.choice((LEG, (120, 92, 66), (44, 40, 40))), 0, 90)
    tone = mix(OLIVE, (150, 158, 96), 0.4)
    for i in range(22):
        p.line([(14, 60 + i * 2), (60 + i, 60 + i * 2), (72 + i, 72 + i * 2), (90, 72 + i * 2)], tone, 0.3)
    p.cube(20, 6, 9)
    p.text(46, 5, "SiliconGraphics", 3.0)
    p.text(43, 9.4, "Computer Systems", 1.7)
    return p.done()


def under():
    """Solder side. Only what the windows of the tray show is known: solder points and rows of small parts."""
    p = Board(lay.BOARD, "o2", UNDER, "o2", 32)
    p.ground()
    w = lay.BOARD.size[0]
    p.smalls()
    for x in lay.SLOTS:
        a, b = lay.on(x, sum(lay.SLOT_Y) / 2)
        p.pins(w - a, b, 2, 100, 2.2, 1.6)
    x, y, _, h, _ = lay.PCI
    p.pins(w - x, y, 4, int(h / 1.27), 1.6, 1.27)
    for x, y, s, *_ in lay.SINKS:
        p.pins(w - x, y, 18, 18, 1.8, 1.8)
    return p.done()


def cpu_board():
    p = Board(lay.CPU, "o2cpu", CPU, None, 33)
    p.ground()
    r = p.rng
    x1, y1 = lay.CPU_CUT
    for x, y, w, h, framed in lay.CPU_FIELDS:  # places for more cache, never fitted
        cx, cy = x + w / 2, y + h / 2
        if framed:
            p.outline(cx, cy, w, h, 2)
        for i in range(8):
            for j in range(18):
                p.disc(cx + (i - 3.5) * 1.15, cy + (j - 8.5) * 1.2, 0.4, (124, 150, 118), 60)
        for j in range(9):
            for s in (-1, 1):
                p.text(cx + s * (w / 2 + 1.4), cy + (j - 4) * 2.5, "ABCDEFGHJKLMNPRTUV"[2 * j], 0.8)
    for i in range(26):
        x = 8 + i * 2.05
        if i % 7 != 3:
            p.rect(x, 3, 0.9, 1.7, LEG, 0, 180)
            p.rect(x, 3, 0.9, 0.9, (60, 52, 44))
    for x, y in ((23, 4.6), (41.6, 4.8), (5, 8), (5, 34.6), (23.6, 34), (66, 92), (5, 90), (112, 34)):
        p.ring(x, y, 1.3, 0.5)
    x, y, w, h = lay.CHIP
    p.outline(x, y, w + 4, h + 3)
    for i in range(18):
        p.turned(x - 24 + i * 2.8, y + h / 2 + 2.9, str(18 - i), 0.9)
    p.shadow(x, y + 0.6, w + 1.4, h + 1.4)
    p.rect(x, y, w, h, LAVENDER, 0.3, 20)
    x, y, w, h, *_ = lay.CACHE
    p.outline(x, y + 1, w + 4, h + 4)
    p.shadow(x, y + 0.6, w + 1, h + 1)
    p.rect(x, y, w, h, (28, 28, 34), 0.3)
    for _ in range(60):  # small parts round the clock chips
        x, y = r.uniform(108, 122), r.uniform(38, 56)
        p.rect(x, y, *r.choice(((1.6, 0.8), (0.8, 1.6))), r.choice((LEG, (120, 92, 66), (44, 40, 40))), 0, 90)
    for i in range(8):
        p.rect(63, 40 + i * 1.7, 2.2, 0.8, LEG, 0, 160)
    for q in lay.CPU_PARTS:
        p.chip(q)
    x, y, w, h = lay.CPU_CRYSTAL
    p.rect(x, y, w, h, (142, 122, 106), 1.9, 190)
    p.cube(101, 35.4, 8.6, 180)
    p.turned(80, 36.8, "SiliconGraphics", 3.0)
    p.turned(84, 33, "Computer Systems", 1.7)
    p.turned(86, 96.8, "COPYRIGHT SILICON GRAPHICS, INC", 1.4)
    p.text(122.4, 72, "MOTHERHEAD TRITON PCA ASSY NO 030-", 1.1, 270, bold=False, fit=36)
    for x, y, a, b, n in (
        (28.4, 17.4, "QA", "237", 5.6),
        (57.9, 29.6, "S/D", "507", 4.8),
        (112.2, 41, "PCI", "97", 4.8),
    ):  # inspectors' stamps
        t = [(x + n * math.cos(i * math.pi / 18), y + n * math.sin(i * math.pi / 18)) for i in range(37)]
        p.line(t, (16, 22, 22), 0.6)
        p.text(x, y - 1, a, 1.7, 160, (16, 22, 22))
        p.text(x, y + 1.6, b, 1.7, 160, (16, 22, 22))
    p.rect(3.6, 63.4, 5, 17, (232, 232, 228), 1.8)
    p.text(3.6, 63.4, "SO 9715", 2.4, 90, (40, 40, 42))
    for q in lay.CPU_SCREWS:
        p.ring(*q, 3, 1.6)
    p.d.rectangle((x1 * p.k + 0.4 * p.k, 0, p.im.width, y1 * p.k - 0.4 * p.k), fill=TEAL)
    return p.done()


def dimm(teal=False):
    """Memory module of the O2, 278 contacts on 168 mm: nine chips on the face."""

    class Size:
        size = lay.DIMM

    p = Painter(Size, "o2dimm", DIMM, None, 7)
    p.ground()
    w, h = lay.DIMM
    n = 100
    for i in range(n):
        p.rect(5 + i * (w - 10) / (n - 1), h - 1.7, 1.0, 3.0, GOLD, 0.1, 235)
    for i in range(9):
        x = 13 + i * 17.7
        p.legs(x, 13.6, 11, 20.4, "h", 0.8, 1.5, 0.36)
        p.rect(x, 13.6, 10.4, 20.6, ib.CHIP, 0.2)
        p.marking(x, 13.6, 10.4, 20.6, 90, (), (168, 170, 166))
        for v in (-1.6, 0.6):
            for j in range(8):
                p.rect(x + v, 13.6 + (j - 3.5) * 1.3, 0.9, p.rng.uniform(0.5, 1.0), (108, 110, 108))
        p.rect(x + 8.6, 6, 1.4, 2.4, (126, 96, 68), 0, 60)
        p.rect(x + 8.6, 20, 1.4, 2.4, (44, 40, 40), 0, 60)
    p.rect(21.8, 25.4, 9, 2.4, (226, 226, 222), 0.4)
    tone = (34, 160, 128) if teal else (232, 200, 40)
    for x in (22, 146):
        p.rect(x, 0.9, 40, 1.8, tone)
    p.hole(3, 17, 1.4)
    p.hole(w - 3, 17, 1.4)
    return p.done()


def riser():
    """Riser of the card tray, 152 x 38 mm: feet of the long socket and the contacts for the main board."""

    class Size:
        size = (152, 40)

    p = Painter(Size, "o2", 5, None, 9)
    p.ground()
    p.pins(76, 13, 98, 2, 1.27, 2.54)
    for i in range(110):
        p.rect(8 + i * 1.24, 37.4, 0.8, 4.4, GOLD, 0, 235)
    for x in (4, 148):
        p.ring(x, 10, 3, 1.6)
    p.text(40, 24, "SILICON GRAPHICS PCI RISER", 1.6)
    return p.done()
