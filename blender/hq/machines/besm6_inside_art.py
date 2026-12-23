"""Artwork of the opened cabinet of the BESM-6, one sheet: ends and boards of the cards that are drawn out, the sides one sees in the gaps between
the cards, sockets, the tangle of wires. All drawn here from the table of places; what is lettered on parts is legible in the photos."""

import math
import random

from art import Image, ImageDraw
from machines import besm6_inside_layout as inn
from machines import besm6_layout as lay
from machines.besm6_glyphs import write

SIZE = (4096, 3072)
PATCH = {
    "frame": (80, 80, 79), "frame_hi": (100, 100, 98), "frame_lo": (50, 50, 50), "brown": (124, 56, 34), "brown_lo": (84, 37, 24), "brown_hi": (150, 76, 48), "carrier": (138, 66, 32),
    "carrier_lo": (92, 42, 22), "olive": (138, 112, 56), "boardedge": (196, 164, 112), "board": (128, 80, 32), "orange": (214, 92, 50), "green": (52, 112, 50), "red": (206, 34, 26),
    "grey": (128, 128, 130), "black": (26, 27, 32), "can": (170, 170, 164), "canrim": (196, 196, 188), "canlo": (120, 120, 114), "core": (124, 70, 46), "corefoot": (176, 168, 148),
    "leaf": (96, 176, 92), "tube": (186, 184, 174), "pink": (222, 200, 200), "pin": (188, 188, 182), "solder": (172, 172, 168), "gold": (188, 142, 66), "glass": (206, 200, 196),
    "glass_lo": (122, 112, 108), "jack": (166, 174, 172), "sheet": (138, 142, 146), "sheet_lo": (96, 100, 104), "steel": (176, 178, 176), "brass": (194, 168, 92), "void": (12, 12, 13),
    "white": (204, 200, 186), "cream": (196, 180, 140), "teal": (64, 166, 146), "blue": (74, 130, 196), "yellow": (214, 172, 44), "magenta": (196, 34, 92), "ink": (30, 31, 36),
    "sleeve": (150, 140, 124), "tan": (142, 110, 58), "floor": (70, 70, 70), "loom": (178, 160, 128),
}  # fmt: skip
WIRES = ("white",) * 12 + ("cream",) * 6 + ("ink", "ink", "teal", "blue", "magenta")


class Sheet:
    """Pictures packed under a skyline, each where it ends lowest; the best of many orders is taken."""

    STEP = 16

    def __init__(self):
        self.items, self.rects = {}, {}

    def put(self, name, im):
        self.items[name] = im

    def lay(self, order):
        sky, out = [2] * (SIZE[0] // self.STEP), {}
        for name in order:
            w, h = self.items[name].size
            n = math.ceil((w + 3) / self.STEP)
            y, i = min((max(sky[i : i + n]), i) for i in range(len(sky) - n + 1))
            out[name] = (i * self.STEP, y)
            sky[i : i + n] = [y + h + 3] * n
        return max(sky), out

    def pack(self, inset=1.0):
        r = random.Random(4)
        order = sorted(self.items, key=lambda n: -self.items[n].width * self.items[n].height)
        best = self.lay(order)
        for _ in range(400):
            some = sorted(order, key=lambda n: -self.items[n].width * self.items[n].height * r.uniform(0.2, 1))
            best = min(best, self.lay(some), key=lambda q: q[0])
        print("[hq] inside sheet used to", best[0], "of", SIZE[1])
        assert best[0] < SIZE[1], "inside sheet full"
        im = Image.new("RGB", SIZE, (70, 60, 50))
        for name, (x, y) in best[1].items():
            w, h = self.items[name].size
            im.paste(self.items[name], (x, y))
            self.rects[name] = [
                (
                    (x + inset) / SIZE[0],
                    1 - (y + h - inset) / SIZE[1],
                    (x + w - inset) / SIZE[0],
                    1 - (y + inset) / SIZE[1],
                )
            ]
        return im


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def curve(pts, per=7):
    p = [
        (2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]),
        *pts,
        (2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1]),
    ]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(
                tuple(
                    0.5
                    * (
                        2 * b[n]
                        + (c[n] - a[n]) * t
                        + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t
                        + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t**3
                    )
                    for n in (0, 1)
                )
            )
    return [*out, pts[-1]]


def wire(d, pts, w, col, bright=1.0):
    """A round wire: dark below, light above."""
    q = curve(pts)
    d.line(
        [(x + w * 0.3, y + w * 0.45) for x, y in q],
        fill=shade(col, 0.28 * bright),
        width=max(1, round(w * 1.2)),
        joint="curve",
    )
    d.line(q, fill=shade(col, 0.82 * bright), width=max(1, round(w)), joint="curve")
    d.line(
        [(x - w * 0.12, y - w * 0.2) for x, y in q],
        fill=shade(col, 1.1 * bright),
        width=max(1, round(w * 0.35)),
        joint="curve",
    )


def mottled(w, h, base, seed, amount=0.12):
    """Varnished laminate: slow clouds, fine weave, a few streaks."""
    r = random.Random(seed)
    small = Image.new("RGB", (max(2, w // 60), max(2, h // 60)))
    small.putdata([shade(base, 1 + r.uniform(-amount, amount)) for _ in range(small.width * small.height)])
    im = small.resize((w, h), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    for _ in range(w * h // 900):
        x, y = r.randrange(w), r.randrange(h)
        d.point((x, y), fill=shade(base, 1 + r.uniform(-0.25, 0.3)))
    return im


# --- ends ---------------------------------------------------------------------


def end(kind, k=13):
    """The end of a card that is shown close: cast grey bar, engraved name, holes of the four lamps, seats of the four sockets, screw hole."""
    r = random.Random(77 + len(kind))
    w, h = round(13 * k), round(lay.CARD_H * k)
    im = mottled(w, h, (60, 59, 58), 5, 0.1)
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, t = r.randrange(w), r.randrange(h), r.randint(-12, 14)
        d.line((x, y, x + r.randint(-3, 3), y + r.randint(5, 50)), fill=(60 + t, 59 + t, 58 + t))
    d.line((2, 0, 2, h), fill=(112, 111, 108), width=4)
    d.line((w - 3, 0, w - 3, h), fill=(34, 34, 34), width=4)
    cx = w / 2
    write(d, inn.WORDS[kind], cx, 12.6 * k, 4.6 * k, (214, 212, 206), 0.16, width=(3.2 if kind == "u" else 7.4) * k)

    def disc(y, rad, col):
        d.ellipse((cx - rad * k, (y - rad) * k, cx + rad * k, (y + rad) * k), fill=col)

    for i in range(4):
        y = 22.3 + 31 * i
        disc(y - 0.25, 2.95, (30, 30, 30))
        disc(y + 0.2, 2.75, (128, 126, 122))
        disc(y, 2.6, (22, 22, 22))
        if kind == "u" or i != 1:  # in the photo of this card the second lamp is missing
            disc(y, 2.2, (92, 90, 82))
            d.ellipse((cx - 1.3 * k, (y - 1.5) * k, cx + 0.5 * k, (y - 0.1) * k), fill=(196, 194, 184))
            disc(y + 1.1, 0.5, (140, 134, 112))
    y = 143
    disc(y, 2.9, (36, 36, 36))
    disc(y, 2.6, (150, 149, 146))
    disc(y, 1.4, (64, 63, 62))
    d.arc((cx - 2 * k, (y - 2) * k, cx + 2 * k, (y + 2) * k), 150, 330, fill=(206, 206, 202), width=4)
    return im


def jack(n, k=16):
    """Milky socket: oval rim, three blades across the slot, its name at the left and the numbers of the blades at the right, all turned."""
    w, h = round(11 * k), round(20 * k)
    im = Image.new("RGB", (w, h), (160, 170, 170))
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    for i in range(12):
        t = i / 12
        a, b = (5.5 - 1.6 * t) * k, (10 - 1.6 * t) * k
        d.rounded_rectangle((cx - a, cy - b, cx + a, cy + b), a, fill=shade((158, 170, 172), 0.86 + 0.26 * t))
    a, b = 2.3 * k, 6.2 * k
    d.rounded_rectangle((cx - a - 4, cy - b - 4, cx + a + 4, cy + b + 4), a, fill=(206, 212, 208))
    d.rounded_rectangle((cx - a, cy - b, cx + a, cy + b), a, fill=(122, 124, 112))
    d.rounded_rectangle((cx - a + 8, cy - b + 10, cx + a, cy + b), a - 8, fill=(150, 150, 134))
    for t in (-3.6, 0, 3.6):
        d.line((cx - a * 0.8, cy + t * k, cx + a * 0.9, cy + t * k), fill=(66, 62, 50), width=9)
        d.line((cx - a * 0.8, cy + t * k - 3, cx + a * 0.9, cy + t * k - 3), fill=(232, 226, 204), width=5)

    def turned(s, x, y, cap):
        t = Image.new("L", (80, 80), 0)
        write(ImageDraw.Draw(t), s, 40, 40, cap * k, 255, 0.17)
        im.paste((26, 28, 30), (round(x - 40), round(y - 40)), t.rotate(90))

    turned("П" + str(n), cx - 3.6 * k, cy + 0.6 * k, 1.5)
    for i, t in enumerate((3.6, 0, -3.6)):
        turned(str(i + 1), cx + 3.7 * k, cy + t * k, 1.5)
    return im


# --- the side with the parts --------------------------------------------------


def part(d, at, k, kind, u, v, a, col):
    """One part drawn flat, for the cards that stay in the rack."""
    x, y = at(u, v)
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a))

    def bar(half, wide, fill):
        d.line(
            (x - half * c * k, y - half * s * k, x + half * c * k, y + half * s * k),
            fill=fill,
            width=max(1, round(wide * k)),
        )

    def disc(rad, fill, dx=0.0, dy=0.0):
        d.ellipse((x + (dx - rad) * k, y + (dy - rad) * k, x + (dx + rad) * k, y + (dy + rad) * k), fill=fill)

    if kind == "res":
        bar(5.6, 0.6, (168, 162, 146))
        bar(3.2, 2.7, shade(PATCH[col], 0.45))
        bar(3.1, 2.1, shade(PATCH[col], 0.85))
        y -= 0.5 * k
        bar(2.6, 0.5, shade(PATCH[col], 1.3))
    elif kind in ("can", "black"):
        q = PATCH["can" if kind == "can" else "black"]
        disc(6.1, (52, 32, 14), 0.4, 0.5)
        disc(5.7, shade(q, 0.75))
        disc(4.5, shade(q, 0.92))
        for e, f in ((-0.4, -2), (0.6, 0.2), (-0.4, 2.1)):
            disc(0.7, (24, 24, 24), e, f)
            d.line(
                (x + e * k, y + f * k, x + (e + 4) * k, y + (f * 1.6) * k),
                fill=(190, 188, 176),
                width=max(1, round(0.5 * k)),
            )
    elif kind == "core":
        disc(7.2, (48, 28, 12), 0.5, 0.6)
        disc(6.7, shade(PATCH["core"], 0.7))
        disc(5.9, PATCH["core"])
        write(d, col, x, y - k, 2.6 * k, (214, 200, 184), 0.12)
    elif kind in ("flat", "square"):
        b = 1.2 if kind == "flat" else 3.0
        d.rectangle((x - 3.2 * k, y - b * k, x + 3.2 * k, y + b * k), fill=shade(PATCH["leaf"], 0.8))
    elif kind == "tube":
        d.rectangle((x - 9 * k, y - 3.2 * k, x + 9 * k, y + 3.2 * k), fill=shade(PATCH["tube"], 0.85))


def board(kind, k, parts):
    """The board seen from the side of the parts: varnish, ends of leads, shadows; with `parts` also the parts themselves."""
    u0, u1 = inn.BOARD[kind]
    w, h = round((u1 - u0) * k), round((inn.V1 - inn.V0) * k)
    im = mottled(w, h, PATCH["board"], 3 if kind == "u" else 4)
    s0, s1 = inn.STRIP[kind]
    front = mottled(round((s1 - s0) * k), h, PATCH["olive"] if kind == "u" else shade(PATCH["board"], 0.92), 6)
    im.paste(front, (round((s0 - u0) * k), 0))
    d = ImageDraw.Draw(im)
    d.line(((s1 - u0) * k, 0, (s1 - u0) * k, h), fill=(66, 38, 14), width=round(0.5 * k))
    r = random.Random(41)

    def at(u, v):
        return ((u - u0) * k, (inn.V1 - v) * k)

    for _ in range(150):  # glints in the varnish and stubs of leads
        x, y = r.uniform(0, w), r.uniform(0, h)
        e = r.uniform(-1.6, 1.6) * k
        d.line(
            (x, y, x + e, y + r.uniform(-0.5, 0.5) * k),
            fill=(196, 158, 98) if r.random() < 0.6 else (74, 44, 18),
            width=max(1, round(0.3 * k)),
        )
    for q, u, v, a, col in inn.PARTS[kind]:
        x, y = at(u, v)
        if parts:
            part(d, at, k, q, u, v, a, col)
            continue
        c, s = math.cos(math.radians(a)), -math.sin(math.radians(a))
        if q == "res":  # its shadow and the two joints
            d.line(
                (x - 3 * c * k + 4, y - 3 * s * k + 6, x + 3 * c * k + 4, y + 3 * s * k + 6),
                fill=(76, 45, 17),
                width=round(2.4 * k),
            )
            for t in (-5.4, 5.4):
                d.ellipse(
                    (x + t * c * k - 5, y + t * s * k - 5, x + t * c * k + 5, y + t * s * k + 5), fill=(170, 160, 140)
                )
        else:
            rad = {"core": 7.4, "can": 6.4, "black": 6.4}.get(q, 3.6) * k
            d.ellipse((x - rad + 4, y - rad + 6, x + rad + 4, y + rad + 6), fill=(80, 48, 18))
    if parts and kind == "ur":
        for (a, b), cans in ((inn.UR_CARRIER, range(8)), (inn.UR_REAR, inn.UR_FULL)):
            d.rectangle((*at(a, inn.V1), *at(b, inn.V0)), fill=shade(PATCH["carrier"], 0.85))
            for i, v in enumerate(inn.UR_CANS):
                x, y = at((a + b) / 2, v)
                d.ellipse(
                    (x - 4.8 * k, y - 4.8 * k, x + 4.8 * k, y + 4.8 * k),
                    fill=(170, 170, 164) if i in cans else (40, 20, 10),
                )
    if parts:
        for _ in range(26):
            v = r.uniform(12, 140)
            a = r.uniform(u0, 90)
            wire(
                d,
                [at(a, v), at(a + 20, v + r.uniform(-9, 9)), at(a + r.uniform(35, 60), v + r.uniform(-14, 14))],
                0.9 * k,
                PATCH["pink"],
                0.8,
            )
    for x, y, rad in [(*at(u, v), 5.0 * k) for u, vs in inn.UR_HOLES.items() for v in vs] if kind == "ur" else []:
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(186, 150, 96))
        d.ellipse((x - rad + 0.6 * k, y - rad, x + rad, y + rad), fill=(24, 14, 8))
    return im


def solder(kind, k):
    """The other side, seen from it (so u runs to the left): dark varnish, tops of the transistors, rows of joints, dark printed
    lines that swing round the transistors (all of this is in the slide with the logic card face on)."""
    u0, u1 = inn.BOARD[kind]
    w, h = round((u1 - u0) * k), round((inn.V1 - inn.V0) * k)
    im = mottled(w, h, (156, 78, 26), 8, 0.1)
    d = ImageDraw.Draw(im)

    def at(u, v):
        return ((u1 - u) * k, (inn.V1 - v) * k)

    def joint(x, y, rad=0.95):
        d.ellipse((x - rad * k + 2, y - rad * k + 3, x + rad * k + 2, y + rad * k + 3), fill=(60, 30, 10))
        d.ellipse((x - rad * k, y - rad * k, x + rad * k, y + rad * k), fill=(164, 160, 148))
        d.ellipse((x - rad * k * 0.5, y - rad * k * 0.7, x + rad * k * 0.2, y), fill=(236, 234, 226))

    front = inn.STRIP[kind][1]
    d.line((*at(front, inn.V0), *at(front, inn.V1)), fill=(70, 32, 10), width=round(0.7 * k))
    for u, n, sway in (
        (139.5, 4, 2.6),
        (107, 2, 0.8),
        (92, 3, 1.6),
        (71, 3, 1.8),
        (30.5 if kind == "u" else 41, 2, 1.0),
    ):
        for i in range(n):
            pts = [
                (u + 1.9 * i + sway * math.sin(math.tau * (v - 9) / 32 + u) * (0.7 + 0.5 * math.sin(0.07 * v + u)), v)
                for v in range(12, 142, 4)
            ]
            d.line(curve([at(*q) for q in pts], 4), fill=(58, 36, 18), width=round(0.95 * k), joint="curve")
            d.line(
                [(x - 1, y - 1) for x, y in curve([at(*q) for q in pts], 4)],
                fill=(104, 84, 60),
                width=max(1, round(0.25 * k)),
            )
    for q, u, v, a, _ in inn.PARTS[kind]:
        if q in ("can", "black"):
            x, y = at(u, v)
            d.ellipse((x - 6.6 * k, y - 6.6 * k, x + 6.6 * k, y + 6.6 * k), fill=(118, 52, 20))
    spots = []
    for q, u, v, a, _ in inn.PARTS[kind]:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for t in (-5.4, 5.4) if q == "res" else (-4, 0, 4) if q in ("can", "black", "core") else (-3, 3):
            spots.append((u + t * c if q == "res" else u + 7, v + (t * s if q == "res" else t)))
    if kind == "ur":
        spots += [(u, v + t) for u in (*inn.UR_CARRIER, *inn.UR_REAR) for v in inn.UR_CANS for t in (-3, 3)]
    for i, (u, v) in enumerate(spots):  # tinned links between neighbours
        near = sorted(spots, key=lambda q: math.hypot(q[0] - u, q[1] - v))[1 + i % 3]
        if math.hypot(near[0] - u, near[1] - v) < 13:
            d.line((*at(u, v), *at(*near)), fill=(74, 52, 30), width=max(1, round(1.0 * k)))
    for u, v in spots:
        joint(*at(u, v))
    return im


def in_frame(im, kind, k, back):
    """The board in the frame of its card, as one sees it in the gap beside it."""
    out = Image.new("RGB", (round(inn.DEEP * k), round(lay.CARD_H * k)), (16, 15, 15))
    w, h = out.size
    u0, u1 = inn.BOARD[kind]
    small = im.resize((round((u1 - u0) * k), round((inn.V1 - inn.V0) * k)), Image.LANCZOS)
    x = round((inn.DEEP - u1 if back else u0) * k)
    out.paste(small.point(lambda v: int(v * 0.8)), (x, round((lay.CARD_H - inn.V1) * k)))
    d = ImageDraw.Draw(out)
    edge = lambda a, b: (w - b * k, w - a * k) if back else (a * k, b * k)  # noqa: E731
    for y0, y1 in ((0, inn.RIM), (lay.CARD_H - inn.RIM, lay.CARD_H)):
        d.rectangle((0, y0 * k, w, y1 * k), fill=(62, 60, 57))
    a, b = edge(0, inn.END)
    d.rectangle((a, 0, b, h), fill=(66, 64, 61))
    a, b = edge(inn.RAIL, inn.DEEP)
    d.rectangle((a, 0, b, h), fill=(128, 52, 32))
    for v in inn.CONTACTS:
        a, b = edge(inn.RAIL - 6, inn.RAIL + 3)
        d.rectangle((a, (lay.CARD_H - v - 0.8) * k, b, (lay.CARD_H - v + 0.8) * k), fill=(150, 148, 142))
    fade = Image.new("L", (w, 1))
    fade.putdata([int(255 * (0.62 - 0.42 * ((w - i) if back else i) / w)) for i in range(w)])
    return Image.composite(out, Image.new("RGB", (w, h), (9, 8, 8)), fade.resize((w, h)))


# --- round faces --------------------------------------------------------------


def core_top(word, k=10):
    n = 14 * k
    im = Image.new("RGB", (n, n), PATCH["core"])
    d = ImageDraw.Draw(im)
    ink = (222, 208, 192)
    t = Image.new("L", (n, n), 0)
    e = ImageDraw.Draw(t)
    write(e, word, n * 0.46, n * 0.36, 3.4 * k, 255, 0.11)
    write(e, "06 77", n * 0.5, n * 0.62, 2.2 * k, 255, 0.14)
    e.arc((n * 0.4, n * 0.72, n * 0.6, n * 0.88), 0, 360, fill=255, width=3)
    e.line((n * 0.28, n * 0.8, n * 0.72, n * 0.8), fill=255, width=3)
    im.paste(ink, (0, 0), t.rotate(68, resample=Image.BICUBIC))
    del d
    return im


def can_base(black, k=12):
    """The side of a transistor with the three leads in glass beads."""
    n = 12 * k
    c = PATCH["black" if black else "can"]
    im = Image.new("RGB", (n, n), shade(c, 0.95))
    d = ImageDraw.Draw(im)
    d.ellipse((0.9 * k, 0.9 * k, n - 0.9 * k, n - 0.9 * k), fill=shade(c, 0.7))
    d.ellipse((1.5 * k, 1.4 * k, n - 1.4 * k, n - 1.4 * k), fill=shade(c, 1.0 if not black else 1.3))
    for x, y in ((5, 3.6), (7, 6), (5, 8.4)):
        d.ellipse(((x - 1) * k, (y - 1) * k, (x + 1) * k, (y + 1) * k), fill=(18, 18, 18))
        d.ellipse(((x - 0.4) * k, (y - 0.4) * k, (x + 0.4) * k, (y + 0.4) * k), fill=(200, 200, 190))
    return im


def can_top(k=12):
    n = 10 * k
    im = mottled(n, n, (186, 187, 182), 21, 0.06)
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, n - 2, n - 2), outline=(138, 138, 132), width=6)
    d.arc((8, 8, n - 8, n - 8), 190, 300, fill=(232, 232, 226), width=5)
    return im


# --- sockets and wires --------------------------------------------------------


def socket(k=9):
    """Front of a socket: a rib down the middle, contacts in notches at the left."""
    w, h = 10 * k, 130 * k
    im = mottled(w, h, PATCH["brown"], 12, 0.08)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 3.4 * k, h), fill=shade(PATCH["brown"], 0.86))
    d.line((5.4 * k, 0, 5.4 * k, h), fill=shade(PATCH["brown"], 0.45), width=5)
    d.line((6.0 * k, 0, 6.0 * k, h), fill=shade(PATCH["brown"], 1.35), width=3)
    for i in range(36):
        y = (3 + 3.55 * i) * k
        d.polygon([(3.4 * k, y - 0.9 * k), (0.4 * k, y + 0.9 * k), (3.4 * k, y + 1.1 * k)], fill=(66, 24, 14))
        d.line((0, y - 4, 2.8 * k, y + 2), fill=(206, 148, 84), width=6)
        if i % 3 != 1:
            d.ellipse((1.8 * k, y - 0.7 * k, 3.6 * k, y + 0.8 * k), fill=(160, 158, 156))
            d.ellipse((2.2 * k, y - 0.5 * k, 2.9 * k, y), fill=(220, 220, 216))
    return im


def tangle(w, h, k, seed, count, dark):
    """Wires on wires, those at the bottom darkest."""
    r = random.Random(seed)
    im = Image.new("RGB", (round(w * k), round(h * k)), (17, 16, 15))
    d = ImageDraw.Draw(im)
    for n in range(count):
        b = dark * (0.35 + 0.65 * n / count)
        x, y = r.uniform(-20, w), r.uniform(0, h)
        ln = r.uniform(25, min(320, w * 1.4))
        up = r.gauss(0, 14) if r.random() < 0.8 else r.uniform(-h, h) * 0.8
        pts = [
            (x, y),
            (x + ln * 0.35, y + up * 0.2 + r.gauss(0, 3)),
            (x + ln * 0.7, y + up * 0.7 + r.gauss(0, 3)),
            (x + ln, y + up),
        ]
        wire(d, [(p * k, q * k) for p, q in pts], 1.5 * k, PATCH[r.choice(WIRES)], b)
    return im


def wiring_side(k=3):
    """One row seen from the rear: tails of the sockets' contacts between runs of white wire."""
    w, h = 2 * lay.OPEN, 173
    im = tangle(w, h, k, 5, 330, 0.75)
    d = ImageDraw.Draw(im)
    r = random.Random(9)
    for j in range(lay.SLOTS):
        x = (w / 2 - lay.SLOTS * lay.PITCH / 2 + (j + 0.5) * lay.PITCH) * k
        if r.random() < 0.06:
            continue
        d.rectangle((x - 4.4 * k, 15 * k, x + 4.4 * k, 158 * k), fill=shade(PATCH["brown"], 0.62))
        d.line((x - 4.4 * k, 15 * k, x - 4.4 * k, 158 * k), fill=shade(PATCH["brown"], 1.0), width=2)
        for i in range(20):
            y = (20 + 7 * i) * k
            for e in (-2, 2):
                d.rectangle((x + e * k - 2, y - 2, x + e * k + 2, y + 5), fill=(176, 168, 150))
    for n in range(190):
        x, y = r.uniform(0, w - 30), r.uniform(16, 156)
        ln = r.uniform(15, 260)
        a, b = r.gauss(0, 5), r.gauss(0, 9)
        pts = [(x, y), (x + 4, y + a), (x + ln - 4, y + a + b * 0.8), (x + ln, y + b)]
        wire(d, [(p * k, q * k) for p, q in pts], 1.5 * k, PATCH[r.choice(WIRES)], 0.6 + 0.4 * n / 190)
    return im


def busbars(k=2.6):
    """Between two rows: packs of flat brown bars, and plates of insulation with green dabs of varnish."""
    w, h = round(2 * lay.OPEN * k), round(52 * k)
    im = Image.new("RGB", (w, h), (30, 14, 10))
    d = ImageDraw.Draw(im)
    for i in range(9):
        y = (3 + 5.4 * i) * k
        d.rectangle((0, y, w, y + 3.6 * k), fill=(112, 44, 28))
        d.line((0, y, w, y), fill=(168, 84, 54), width=2)
    for x in (150, 420, 700, 985):
        d.rectangle((x * k, 1 * k, (x + 62) * k, 51 * k), fill=PATCH["tan"])
        d.line((x * k, 25 * k, (x + 62) * k, 25 * k), fill=(82, 60, 28), width=2)
        for e, f in ((6, 6), (55, 8), (8, 33), (54, 44)):
            d.ellipse(((x + e - 3) * k, (f - 2.4) * k, (x + e + 3) * k, (f + 2.4) * k), fill=(58, 118, 52))
    return im


def tag(n, k=9):
    """Bent tin label with the number of the place, written by hand in black."""
    im = Image.new("RGB", (9 * k, 6 * k), (184, 186, 186))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 9 * k, 1.2 * k), fill=(214, 216, 214))
    write(d, str(n), 4.5 * k, 3.1 * k, 3.6 * k, (20, 20, 24), 0.15)
    return im


def artwork(a):
    s = Sheet()
    s.put("rear", wiring_side())
    s.put("bus", busbars())
    s.put("void_strip", Image.new("RGB", (40, 12), PATCH["void"]))
    for kind in ("u", "ur"):
        s.put("end_" + kind, end(kind))
    s.put("socket", socket())
    s.put("gap", tangle(75, 153, 7, 31, 130, 0.62))
    s.put("board_u", board("u", 9, False))
    s.put("board_ur", board("ur", 8, False))
    back = {"u": solder("u", 7), "ur": solder("ur", 5)}
    s.put("solder_u", back["u"])
    s.put("solder_ur", back["ur"])
    for q in ("u", "ur"):
        s.put("side_" + q, in_frame(board(q, 5, True), q, 5, False))
    s.put("side_back", in_frame(back["u"], "u", 5, True))
    for n in range(4):
        s.put(f"jack{n + 1}", jack(n + 1))
    for n in ("016", "015"):
        s.put("core" + n, core_top(n))
    s.put("base", can_base(False))
    s.put("base_black", can_base(True))
    s.put("top", can_top())
    for n in sorted({lay.SLOTS - j for r in range(4) for j in inn.open_places(r)}):
        s.put(f"tag{n}", tag(n))
    for n, c in PATCH.items():
        s.put("_" + n, Image.new("RGB", (14, 14), c))
    s.pack().save(f"{a}/besm6_inside.png")
    uv = {}
    for n in PATCH:
        q = s.rects.pop("_" + n)[0]
        uv[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    return {"inside": {"uv": uv, "rects": s.rects}}
