"""Printed matter for the inside of the Apple IIe: circuit boards, chip tops, labels. One opaque atlas,
`a2_inside.png`, serves every inner part. Boards are drawn from apple2e_layout.py: pads under every pin, tracks
between them, the white print. Labels are set anew from the wording in the photos, without serial numbers.
"""

import math
import random

import art
from bits import PATCHES

from machines import apple2e_layout as lay
from machines import apple2e_marks as marks
from machines.ibm5160_open_art import mix, pack, tracks

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = ImageDraw = ImageFilter = None

SILK = (222, 230, 222)
# board: mask, tracks under it, solder side, pixels a millimetre (front, back)
LOOK = {
    "main": ((17, 86, 71), (66, 150, 126), (24, 104, 80), 6.4, 4.0), "disk": ((52, 78, 32), (90, 122, 52), (56, 84, 36), 6.0, 4.0),
    "mouse": ((16, 82, 44), (34, 112, 62), (18, 86, 46), 5.4, 4.0), "memory": ((40, 72, 66), (112, 148, 140), (42, 76, 68), 6.4, 4.0),
}  # fmt: skip
EDGE = {"main": "edgemain", "disk": "edgedisk", "mouse": "edgemouse", "memory": "edgemem"}
COLOURS = {
    **PATCHES, "edgemain": (96, 128, 88), "edgedisk": (128, 140, 74), "edgemouse": (70, 112, 66), "edgemem": (70, 96, 80), "yellow": (218, 160, 64),
    "orange": (216, 108, 34), "discorange": (196, 108, 62), "redbrown": (138, 52, 38), "sip": (212, 134, 28), "mica": (74, 40, 26), "green": (40, 128, 86), "coil": (150, 182, 54),
    "led": (178, 22, 30), "bluecan": (72, 146, 206), "capblack": (24, 25, 30), "powerr": (92, 62, 42), "ferrite": (92, 94, 98), "ivory": (226, 220, 198),
    "conngrey": (150, 152, 152), "wire_o": (214, 92, 42), "wire_b": (38, 74, 150), "wire_y": (222, 206, 70), "wire_g": (42, 122, 82), "wire_k": (24, 24, 26),
    "tie": (222, 220, 206), "cone": (38, 36, 34), "magnet": (176, 164, 128), "frame": (168, 146, 98), "phenol2": (176, 118, 66), "kbblack": (24, 24, 26), "kbgreen": (28, 88, 58),
    "nylon": (20, 20, 22), "sleeve": (44, 44, 48), "goldlit": (178, 140, 84), "holes": (8, 8, 9),
}  # fmt: skip


def words(im, k, h, x, y, s, mm=1.6, ink=SILK, turn=0):
    t = art.text(s.replace("(c)", "\u00a9"), "Nimbus Sans", mm * k * 1.37, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round((h - y) * k - t.height / 2)), t)


def dot(d, k, h, x, y, r, ink):
    d.ellipse(((x - r) * k, (h - y - r) * k, (x + r) * k, (h - y + r) * k), fill=ink)


def rect(d, k, h, x0, y0, x1, y1, **kw):
    d.rectangle((x0 * k, (h - y1) * k, x1 * k, (h - y0) * k), **kw)


def logo(im, k, h, x, y, xh, turn=0, s="apple computer inc", ink=SILK):
    """The one-colour apple and the round letters, middle at x, y."""
    n = Image.new("RGBA", (round(xh * k * 26), round(xh * k * 4)), (*ink, 0))
    marks.lockup(n, xh * k * 0.7, xh * k * 1.5, xh * k, ink, s)
    box = n.getchannel("A").getbbox()
    n = n.crop(box)
    n = n.rotate(turn, expand=True) if turn else n
    im.paste(n, (round(x * k - n.width / 2), round((h - y) * k - n.height / 2)), n)


def bundle(road, pts, n, pitch, ink):
    """n tracks side by side along a path of straight pieces."""
    for i in range(n):
        o = i * pitch
        q = []
        for j, (x, y) in enumerate(pts):
            a, b = pts[max(j - 1, 0)], pts[min(j + 1, len(pts) - 1)]
            run = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            q.append((x - (b[1] - a[1]) / run * o, y + (b[0] - a[0]) / run * o))
        road.track(q, ink, 0.36)


class Router:
    """Tracks that never cross: a track is drawn only where its strip of board is still free."""

    def __init__(self, d, k, w, h, pads):
        self.d, self.k, self.h = d, k, h
        self.used = Image.new("1", (round(w * k), round(h * k)))
        self.mark = ImageDraw.Draw(self.used)
        for x, y in pads:
            dot(self.mark, k, h, x, y, 1.25, 1)

    def _walk(self, pts):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 0.25))
            out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        return [*out, pts[-1]]

    def _free(self, p):
        q = (int(p[0] * self.k), int((self.h - p[1]) * self.k))
        return 0 <= q[0] < self.used.width and 0 <= q[1] < self.used.height and not self.used.getpixel(q)

    def lay(self, runs, ink, wide):
        for run in runs:
            q = [(x * self.k, (self.h - y) * self.k) for x, y in run]
            self.d.line(q, fill=ink, width=max(1, round(wide * self.k)))
        for run in runs:
            q = [(x * self.k, (self.h - y) * self.k) for x, y in run]
            self.mark.line(q, fill=1, width=round((wide + 0.9) * self.k))

    def track(self, pts, ink, wide=0.34, whole=False):
        """whole: all or nothing, but for the pads at both ends. Else every free stretch is drawn, with a hole at a cut end."""
        path = self._walk(pts)
        free = [self._free(p) for p in path]
        if whole:
            if all(free[7:-7]) and len(path) > 24:
                self.lay([pts], ink, wide)
            return
        runs, run = [], []
        for p, f in zip([*path, None], [*free, False], strict=True):
            if f:
                run.append(p)
            else:
                if len(run) > 20:
                    runs.append(run)
                run = []
        self.lay([[run[0], *(p for p in run[1:-1] if p in pts), run[-1]] for run in runs], ink, wide)
        for run in runs:
            for p in (run[0], run[-1]):
                dot(self.d, self.k, self.h, *p, 0.45, ink)


def ways(rng, pins, n):
    """Bundles from pad to pad: along, 45 degrees, across."""
    for _ in range(n):
        x0, y0 = rng.choice(pins)
        near = [p for p in rng.sample(pins, min(60, len(pins))) if 6 < abs(p[0] - x0) + abs(p[1] - y0) < 95]
        if not near:
            continue
        x1, y1 = rng.choice(near)
        dx, dy = x1 - x0, y1 - y0
        c, sx, sy = min(abs(dx), abs(dy), 6.0), (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        flat = rng.random() < 0.6
        for i in range(rng.choice((1, 1, 2, 3, 5, 8))):
            o = i * 1.27
            if flat:
                yield [(x0, y0 + o), (x1 - sx * c, y0 + o), (x1, y0 + o + sy * c), (x1, y1 + o)]
            else:
                yield [(x0 + o, y0), (x0 + o, y1 - sy * c), (x0 + o + sx * c, y1), (x1 + o, y1)]


def main_copper(im, d, k, h, base, copper, road):
    """Ground areas and bundles that can be told apart on the photo."""
    lit = mix(base, copper, 0.62)
    pale = mix(base, copper, 0.95)
    d.polygon(
        [
            (x * k, (h - y) * k)
            for x, y in ((3, 2.5), (3, 60), (38, 60), (44, 50), (58, 42), (58, 5), (228, 5), (233, 11), (233, 2.5))
        ],
        fill=lit,
    )
    for x0, y0, x1, y1 in (
        (84, 40, 214, 64),
        (3, 205, 9, 289),
        (180, 180, 233, 196),
        (206, 24, 233, 60),
        (38, 279, 180, 290),
        (170, 272, 233, 290),
    ):
        rect(d, k, h, x0, y0, x1, y1, fill=mix(base, copper, 0.3))
    for i in range(6):  # wide supply tracks and fine lines between the slots
        x = lay.slot_a(i + 1)
        for u in (6.2, 12.9):
            road.track([(x + u, 203), (x + u, 275)], lit, 1.4)
        for j in range(4):
            road.track([(x + 8.0 + 1.1 * j, 206), (x + 8.0 + 1.1 * j, 270)], mix(base, copper, 0.6), 0.3)
    bundle(road, [(46, 196), (150, 196), (160, 186), (214, 186), (222, 178), (222, 160)], 9, 1.27, lit)
    bundle(road, [(20, 194), (40, 194), (52, 182), (74, 182), (74, 170)], 7, 1.27, lit)
    bundle(road, [(62, 176), (62, 128), (70, 120), (100, 120)], 8, 1.27, lit)
    bundle(road, [(92, 176), (100, 168), (130, 168), (130, 122), (212, 122)], 6, 1.27, lit)
    bundle(road, [(36, 140), (60, 116), (60, 72), (48, 60)], 9, 1.27, lit)
    bundle(road, [(92, 114), (100, 106), (100, 72), (122, 50)], 8, 1.27, lit)
    for x0, x1 in ((122, 129), (148, 159), (178, 186), (205, 214)):  # address and data lines from ROM to ROM
        for j in range(13):
            road.track([(x0, 68 + 2.54 * j), (x1, 68 + 2.54 * j)], lit, 0.4)
    bundle(road, [(66, 12), (66, 44), (76, 54), (150, 54)], 5, 1.27, pale)
    for i in range(8):
        road.track([(114, 33.2 + 1.27 * i), (210, 33.2 + 1.27 * i)], lit, 0.36)


def board(b, back=False):
    front, copper, rear, kf, kb = LOOK[b.name]
    base, k = (rear, kb) if back else (front, kf)
    if back:
        copper = mix(base, (150, 200, 160), 0.5)
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    pins = list(b.pins())
    if b.name == "main":
        for n in range(1, 8):
            pins += [(lay.slot_a(n) + s * 2.54, lay.SLOT_H - 30.48 + 2.54 * i) for i in range(25) for s in (-1, 1)]
        pins += [(lay.AUX[0] + s * 2.54, lay.AUX[1] - 36.83 + 2.54 * i) for i in range(30) for s in (-1, 1)]
    if b.name == "main" and not back:
        road = Router(d, k, b.w, b.h, pins)
        main_copper(im, d, k, b.h, base, copper, road)
        for pts in ways(rng, pins, 5000):
            road.track(pts, mix(base, copper, rng.uniform(0.4, 0.85)), 0.34, True)
    else:
        tracks(
            d, rng, pins, b.w, b.h, k, base, mix(base, copper, 0.8), int(b.w * b.h / (190 if b.name == "main" else 110))
        )
    full = near_print(b, k) if not back else None
    for _ in range(int(b.w * b.h / 75)):  # plated holes, none on the print
        x, y = rng.uniform(3, b.w - 3), rng.uniform(10, b.h - 3)
        if not full or not full.getpixel((int(x * k), int((b.h - y) * k))):
            dot(d, k, b.h, x, y, 0.5, mix(copper, (206, 212, 204), 0.7))
    solder = (200, 204, 198)
    for x, y in pins:
        dot(d, k, b.h, x, y, 0.85 if back else 0.95, solder if back else mix(copper, solder, 0.7))
    for kind, x, y, turn, _kw in b.bits:
        if kind in ("header", "keys", "plug", "game", "speaker", "drive", "plug10"):
            continue
        s = {"resistor": 5.1, "yellow": 4.0, "black": 8.5, "power": 11.0, "bluecan": 13.0, "green": 4.0}.get(kind, 2.5)
        for t in (-1, 1):
            p = (x, y + t * s) if turn else (x + t * s, y)
            dot(d, k, b.h, *p, 1.0, solder)
    if b.name == "main":
        for x, y in lay.HOLES[:4]:
            rect(d, k, b.h, x - 5, y - 5, x + 5, y + 5, fill=(190, 192, 184))
        for x, y in lay.HOLES:
            dot(d, k, b.h, x, y, 2.2, (26, 30, 28))
        for x0, x1 in ((3.4, 8.2), (10.6, 15.6), (18.2, 23), (26, 37)):  # tinned contacts nobody uses
            y0 = 1.2
            d.rounded_rectangle((x0 * k, (b.h - y0 - 10) * k, x1 * k, (b.h - y0) * k), 1.2 * k, fill=(206, 204, 190))
    else:
        a1, n, _low = b.edge
        for i in range(n):
            x = a1 - 1.27 - 2.54 * i
            rect(d, k, b.h, x - 0.84, 0, x + 0.84, 7.8, fill=(212, 176, 92))
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for a, h, n, wide, turn, *_ in b.dips:  # frames round the chips
        u, v = (n * 0.635 + 1.4, wide / 2 + 1.5) if turn == 90 else (wide / 2 + 1.5, n * 0.635 + 1.4)
        rect(d, k, b.h, a - u, h - v, a + u, h + v, outline=mix(base, SILK, 0.45))
    if b.name == "main":
        silk_main(im, d, k, b)
    else:
        silk_card(im, d, k, b)
    return im


def near_print(b, k):
    """Where the white print is, with 1.5 mm round it."""
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)))
    (silk_main if b.name == "main" else silk_card)(im, ImageDraw.Draw(im), k, b)
    im = im.convert("L").point(lambda v: 255 if v > 50 else 0)
    return im.filter(ImageFilter.MaxFilter(2 * round(1.5 * k) + 1))


def silk_main(im, d, k, b):
    for x, y, s, mm, turn in lay.PRINT:
        words(im, k, b.h, *b.mm(x, y), s, mm, turn=turn)
    for i in range(7):
        words(im, k, b.h, lay.slot_a(i + 1) - 1.6, lay.SLOT_H - 45.4, str(i + 1), 2.8)
        words(im, k, b.h, lay.slot_a(i + 1) + 6.4, lay.SLOT_H - 45, f"C4{i + 1}", 1.5)
    for i, s in enumerate("ABCDEF"):
        words(im, k, b.h, 2.4, 205 - 32 * i, s, 2.4, turn=90)
    for i, x in enumerate((49, 79.5, 102, 119, 132, 144.6, 157, 169.6, 182, 194.6, 207, 224)):
        words(im, k, b.h, b.mm(x, 278)[0], 2.0, str(i + 3), 2.2)
    logo(im, k, b.h, *b.mm(163, 233), 2.5)
    for i, x in enumerate((206.7, 212, 217.4, 222.7, 228)):  # solder bridges: X2 and X5 closed the other way round
        a, h = b.mm(x, 106.3)
        jumper(d, k, b.h, a, h, i in (1, 4))
    a, h = b.mm(26, 235)  # outline of an oscillator that was never fitted
    d.ellipse(((a - 9) * k, (b.h - h - 6) * k, (a + 9) * k, (b.h - h + 6) * k), outline=SILK, width=2)
    a, h = b.mm(58.5, 9)
    dot(d, k, b.h, a, h, 3.0, (226, 92, 46))  # inspector's mark, left without its letter


def jumper(d, k, h, a, y, waist, r=2.4, turn=False):
    """Two bare triangles, base to base (a diamond) or tip to tip (waist)."""
    for s in (-1, 1):
        u, v = (r, 0.3) if waist else (0.3, r)
        tri = [(-1.9, s * u), (1.9, s * u), (0, s * v)]
        d.polygon(
            [((a + (q if turn else p)) * k, (h - y - (p if turn else q)) * k) for p, q in tri], fill=(206, 208, 200)
        )


def silk_card(im, d, k, b):
    say = lambda x, y, s, mm, turn=0: words(im, k, b.h, x, y, s, mm, turn=turn)  # noqa: E731
    if b.name == "disk":
        say(24, 78.0, "DISK II INTERFACE CARD", 2.4)
        say(14, 74.8, "650-X104-", 2.2)
        for x, s in ((24.5, "4"), (40, "3"), (68, "2"), (97, "1")):
            say(x, 74.6, s, 2.4)
        for y, s in ((67, "A"), (51, "B"), (35, "C"), (20, "D")):
            say(8.2, y, s, 2.4)
        logo(im, k, b.h, 3.0, 36, 1.9, 90)
        say(3.0, 60, "(c) 1978", 2.2, 90)
        for y, s in ((59.2, "74LS174"), (43.4, "PROM P6"), (27.6, "74LS323"), (12.0, "PROM P5")):
            say(43, y, s, 1.8)
        say(89, 55, "DRIVE 1", 3.3)
        say(89, 45.5, "DRIVE 2", 3.3)
    elif b.name == "mouse":
        logo(im, k, b.h, 7.5, 40, 2.5, 90, "apple computer")
        say(15, 42, "MOUSE INTERFACE", 2.6, 90)
        say(20.5, 37, "670-0030-   (c) 1983", 2.4, 90)
        d.rectangle((6 * k, (b.h - 14.6) * k, 62 * k, (b.h - 9.6) * k), outline=SILK, width=2)
        say(34, 12.1, "FCC ID: BCG5K5A2M2050", 2.6)
        for x, y, s in (
            (55, 70, "1"),
            (88, 71.5, "2"),
            (127, 71.5, "3"),
            (156, 71.5, "4"),
            (43, 57, "A"),
            (43, 25, "B"),
        ):
            say(x, y, s, 2.6)
        for x, y, s in ((95, 56.6, "(c) APPLE 1983"), (95, 53.2, "342-0268"), (86, 43.6, "341-0269"), (86, 40.2, "OR 342-0285"), (147, 48.8, "6520"), (124, 25, "74C245"),
                        (158, 17, "(c) APPLE 1983 342-0270"), (51, 18, "LS74"), (46.3, 55.2, "J1"), (78, 11.6, "X1"), (89, 11.6, "X2")):  # fmt: skip
            say(x, y, s, 2.0)
        for x in (78, 89):
            jumper(d, k, b.h, x, 15.6, True, 2.6, True)
        d.rounded_rectangle((22.6 * k, (b.h - 49) * k, 28.6 * k, (b.h - 38) * k), 1.4 * k, fill=(236, 236, 230))
        d.line(
            [(x * k, (b.h - y) * k) for x, y in ((52, 53.4), (40.6, 53.4), (40.6, 33.6), (52, 33.6))],
            fill=SILK,
            width=2,
        )
        for x, y in ((3.4, 71.2), (3.4, 11.8), (176.6, 71.2)):
            dot(d, k, b.h, x, y, 1.9, (150, 170, 150))
            dot(d, k, b.h, x, y, 1.4, (20, 22, 22))
    else:
        logo(im, k, b.h, 122, 52, 2.0, -90, "apple computer")
        say(116.6, 52, "607-0103-", 2.0, -90)
        say(110, 19, "IIe 80 COL./64K", 2.0)
        say(110, 15.6, "MEMORY EXPANSION", 2.0)
        say(3.2, 42, "< KEYBOARD END", 2.0, 90)
        for i in range(8):
            say(b.dips[i][0], 69.5, str(i + 1), 2.0)
        say(66, 72, "RAM", 1.8)


def top(label, n, wide, kind):
    """Upper face of a chip, notch at the top of the picture, its print running down in up to three lines."""
    k = 9
    body = {"grey": (92, 90, 92), "tan": (212, 176, 118)}.get(kind, (46, 45, 47))
    w, ln = round((wide - 2.0) * k), round((n * 1.27 + 1.0) * k)
    im = Image.new("RGB", (ln, w), body)
    d = ImageDraw.Draw(im)
    dark = mix(body, (0, 0, 0), 0.4)
    r = 0.14 * w if n < 24 else 0.075 * w
    d.pieslice((-1.4 * r, w / 2 - 1.4 * r, 1.4 * r, w / 2 + 1.4 * r), -90, 90, fill=dark)
    if n >= 28:
        for x in (0.2, 0.8):
            d.ellipse((ln * x - 9, w / 2 - 9, ln * x + 9, w / 2 + 9), fill=dark)
    ink = (56, 46, 34) if kind == "tan" else (178, 179, 176)
    if kind == "tag":
        d.rectangle((0.1 * ln, 0.14 * w, 0.93 * ln, 0.86 * w), fill=(224, 222, 210))
        ink = (40, 40, 44)
    rows = label.replace("(c)", "\u00a9").split("|")
    x0 = ln * 0.55
    if label.startswith("@"):  # Apple's own print on the memory: the apple before the number
        rows = [label[1:]]
        marks.paste_apple(im, 0.2 * ln, 0.13 * w, 0.72 * w, ink)
        x0 = ln * 0.66
    long = max(len(s) for s in rows)
    px = min(w * (0.36 if n < 24 else 0.16), 1.62 * ln * (0.5 if label.startswith("@") else 0.76) / max(long, 1))
    for i, s in enumerate(rows):
        t = art.text(s, "Nimbus Sans", px, ink, 1)
        im.paste(t, (round(x0 - t.width / 2), round(w * 0.5 + (i - (len(rows) - 1) / 2) * px * 1.12 - t.height / 2)), t)
    return im.rotate(-90, expand=True)


def slot_top(n, ln, wide=9.0):
    k = 9
    im = Image.new("RGB", (round(wide * k), round(ln * k)), (24, 24, 26))
    d = ImageDraw.Draw(im)
    d.rectangle((2.0 * k, (ln / 2 - n * 1.27 - 1.6) * k, 7.0 * k, (ln / 2 + n * 1.27 + 1.6) * k), fill=(12, 12, 13))
    d.rectangle((3.75 * k, (ln / 2 - n * 1.27 - 1.6) * k, 5.25 * k, (ln / 2 + n * 1.27 + 1.6) * k), fill=(2, 2, 3))
    for i in range(n):  # a pair of bent springs between black ribs
        y = (ln / 2 + (i - (n - 1) / 2) * 2.54) * k
        for s in (-1, 1):
            a, b = sorted((4.5 + s * 0.85, 4.5 + s * 2.3))
            d.rectangle((a * k, y - 0.38 * k, b * k, y + 0.38 * k), fill=(104, 103, 98))
            a, b = sorted((4.5 + s * 1.2, 4.5 + s * 1.75))
            d.rectangle((a * k, y - 0.38 * k, b * k, y + 0.38 * k), fill=(172, 170, 160))
    return im


def empty(n):
    """Open socket seen from above."""
    k, wide = 7, 15.24 if n >= 24 else 7.62
    im = Image.new("RGB", (round((wide + 2.2) * k), round((n * 1.27 + 0.6) * k)), (30, 30, 32))
    d = ImageDraw.Draw(im)
    c = im.width / 2
    d.rectangle((c - (wide / 2 - 2) * k, 2 * k, c + (wide / 2 - 2) * k, im.height - 2 * k), fill=(15, 52, 42))
    for i in range(n // 2):
        y = (0.3 + 1.27 + 2.54 * i) * k
        for s in (-1, 1):
            x = c + s * wide / 2 * k
            d.rectangle((x - 0.45 * k, y - 0.55 * k, x + 0.45 * k, y + 0.55 * k), fill=(168, 160, 136))
    return im


CAUTION = ("CAUTION:|UNDER NO CIRCUMSTANCES IS THIS", "CASE TO BE OPENED. THIS POWER SUPPLY IS NOT", "USER-SERVICEABLE AND THERE ARE DANGEROUS",
           "HIGH VOLTAGES INSIDE THE POWER SUPPLY CASE.", "IN THE EVENT OF DIFFICULTY, NOTIFY APPLE", "COMPUTER, INC. OR YOUR DEALER FOR PROMPT", "SERVICE.")  # fmt: skip


def supply_label(w=102, h=57, k=9):
    im = Image.new("RGB", (w * k, h * k), (196, 40, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 33.5 * k, w * k, h * k), fill=(232, 226, 214))
    for i, s in enumerate(CAUTION):
        x, y = 4 * k, (6.8 + 3.75 * i) * k
        if "|" in s:
            a, s = s.split("|")
            x = marks.txt(d, x, y, a, 2.4 * k, (240, 236, 226), "Nimbus Sans:bold") + 1.5 * k
        marks.txt(d, x, y, s, 2.2 * k, (240, 236, 226), "Nimbus Sans:bold", fit=(97 * k - x if i < 6 else None))
    marks.txt(d, 4 * k, 40.5 * k, "POWER SUPPLY 605-5703  SERIAL #", 2.3 * k, (40, 40, 44), "Nimbus Sans:bold")
    marks.lockup(im, 15 * k, 48 * k, 3.6 * k, (190, 36, 46), "apple computer inc")
    return im.rotate(90, expand=True)


def keyboard_back(w=318, h=100, k=4):
    """Solder side of the keyboard: two joints under every key, tracks along the rows."""
    base = (30, 92, 62)
    im = Image.new("RGB", (w * k, h * k), base)
    d, rng = ImageDraw.Draw(im), random.Random(63)
    lit = mix(base, (110, 176, 130), 0.7)
    for j in range(5):
        for i in range(7):
            y = (6 + 19 * j + 2.1 * i) * k
            x0, x1 = rng.uniform(4, 90), rng.uniform(200, 314)
            d.line((x0 * k, y, x1 * k, y, min(x1 + 6, 316) * k, y + 6 * k), fill=lit, width=2)
        for i in range(15):
            x = 12 + 19.05 * i + 5 * (j % 3)
            for q, r in ((x, 9), (x + 5, 12)):
                y = r + 19 * j
                d.ellipse(((q - 1.3) * k, (y - 1.3) * k, (q + 1.3) * k, (y + 1.3) * k), fill=(200, 202, 194))
    d.rectangle((150 * k, 40 * k, 196 * k, 54 * k), fill=(222, 220, 208))
    return im


def flat(n, ink=(152, 153, 153), red=True):
    """Grey flat cable, its first wire red."""
    im = Image.new("RGB", (16, n * 8), ink)
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=mix(ink, (0, 0, 0), 0.28), width=2)
    if red:
        d.rectangle((0, 0, 16, 7), fill=(176, 42, 46))
    return im


def artwork(a):
    boards, pics = lay.boards(), {}
    for n, b in boards.items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
    for s, n, wide, kind in {(d[5], d[2], d[3], d[6]) for b in boards.values() for d in b.dips}:
        pics[f"ic:{s}:{n}:{kind}"] = top(s, n, wide, kind)
    pics |= {f"empty{n}": empty(n) for n in (16, 20, 24, 28, 40)}
    pics |= {
        "slot": slot_top(25, lay.SLOT_LEN),
        "aux": slot_top(30, 84),
        "supply": supply_label(),
        "kb_b": keyboard_back(),
        "ribbon": flat(26),
        "ribbon10": flat(10),
    }
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 2720, 5200
    at, used = pack(pics, w, h)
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
    im.save(f"{a}/a2_inside.png")
    print("[hq] a2_inside", w, "x", h)
    return {"a2in": {"rects": rects, "patch": patch}}
