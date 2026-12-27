"""Artwork for the inside of the CM-5: the faces of its boards after the lists in cm5_boards.py, tops and sides of chips, backplanes, labels.
Print that cannot be read in a photo is drawn as plain marks; the designators that are written out stand on the photographed boards."""

import random


from art import Image
from machines import cm5_boards as boards
from machines.cm5_inpic import LOOK, Pic

SIZE = 3584
K = 4.8  # pixels a millimetre on a board
MASK = {"clk": ((17, 42, 36), 0.36, 0), "dn": ((22, 92, 50), 0.36, 0), "dr": ((62, 70, 65), 0.42, 0), "cn": ((52, 49, 48), 0.42, 0), "pn": ((24, 72, 54), 0.6, 0), "cnh": ((70, 65, 62), 0.5, 0)}  # fmt: skip
BARE = {"clk": ((208, 150, 44), 0.5, 0), "dn": ((190, 164, 104), 0.5, 0), "dr": ((198, 192, 104), 0.5, 0), "cn": ((186, 174, 100), 0.5, 0), "pn": ((190, 170, 96), 0.5, 0), "cnh": ((186, 174, 100), 0.5, 0)}  # fmt: skip
VIA = ((150, 150, 134), 0.4, 0.3)
# designators that can be read on the photos: board -> text, u, v
WORDS = {
    "clk": (("U45", 8, 52), ("U56", 3.5, 104), ("U55", 3.5, 128), ("U54", 3.5, 152), ("U53", 3.5, 176), ("DS2", 5, 218), ("U40", 58, 222), ("DS1", 5, 255), ("Y1", 41, 269), ("U51", 12, 279), ("U50", 27, 309.5), ("U49", 12, 345), ("U26", 58, 257), ("L2", 104, 343), ("L1", 127, 343), ("C176", 8, 192), ("C161", 21, 192), ("C170", 11, 180), ("C150", 30, 180)),
    "pn": (("R392", 85.5, 151.5), ("U65", 79, 154), ("U74", 89.5, 164), ("R401", 72, 173), ("R402", 72, 183), ("R360", 91.8, 178), ("R361", 89.5, 193.5), ("U75", 89.5, 216.5), ("R426", 70.5, 214), ("R374", 89.5, 230), ("U86", 78.5, 235), ("LYR3", 63.5, 169.5), ("LYR4", 63.5, 179.5), ("U69", 99.5, 195.5), ("U65", 109, 195.5), ("U61", 118.4, 195.5), ("U57", 127.5, 195.5)),
}  # fmt: skip


def outline(kind):
    """Edge of the solder mask: corners stay bare where the levers and the guides hold the board."""
    w, h = boards.SIZES[kind]
    s = 30 if w < 200 else 26
    d = 26 if h > 300 else 16
    return [(2.5, h - d), (s, h - d), (s, h - 7), (w - 22, h - 7), (w - 22, h - 14), (w - 2, h - 14), (w - 2, 14), (w - 22, 14), (w - 22, 7), (s, 7), (s, d), (2.5, d)]  # fmt: skip


def bundle(p, r, a, b, n, col, step=0.95):
    """n tracks side by side: along, a corner of 45 degrees, up."""
    (x0, y0), (x1, y1) = a, b
    sx, sy = (1 if x1 >= x0 else -1), (1 if y1 >= y0 else -1)
    cut = min(abs(x1 - x0), abs(y1 - y0), r.uniform(4, 14))
    for i in range(n):
        o = (i - n / 2) * step
        q = [(x0 + o, y0), (x0 + o, y1 - sy * cut - sx * sy * o * 0.4), (x0 + sx * cut + o * 0.4, y1 - sx * sy * o), (x1, y1 - sx * sy * o)]  # fmt: skip
        p.line([(min(max(u, 4), p.w - 4), min(max(v, 15), p.h - 15)) for u, v in q], col, 0.34)


def legs(p, x, y, a, b, sides, pitch=1.27, out=1.6):
    """Solder lands with the feet of the leads round a body of a x b."""
    for s in sides:
        long = a if s in "ns" else b
        n = max(2, int((long - 0.8) / pitch))
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            if s in "ns":
                q = y + b / 2 if s == "n" else y - b / 2 - out
                p.box(x + t - 0.38, q, x + t + 0.38, q + out, "tin")
            else:
                q = x + a / 2 if s == "e" else x - a / 2 - out
                p.box(q, y + t - 0.38, q + out, y + t + 0.38, "tin")


def ticks(p, r, x, y, n=3, size=1.1, tall=False):
    """Print too small to read."""
    for i in range(n):
        u, v = (x, y - i * size) if tall else (x + i * size, y)
        p.frame(u, v, u + size * 0.5, v + size * r.uniform(0.6, 0.95), "ink", 0.2)


def footprint(p, r, it, h):
    kind, x, y = it[0], it[1], h - it[2]
    if kind in ("so", "sn"):
        wide = 7.5 if kind == "so" else 3.9
        a, b = (it[3], wide) if it[4] == "h" else (wide, it[3])
        for s in (-1, 1):  # plated holes beside the leads
            for i in range(int(it[3] / 2.54)):
                t, d = (i - it[3] / 5.08 + 0.5) * 2.54, s * (wide / 2 + 3.6)
                p.disc(x + (t if it[4] == "h" else d), y + (d if it[4] == "h" else t), 0.4, VIA)
        legs(p, x, y, a, b, "ns" if it[4] == "h" else "ew")
        ticks(p, r, x - a / 2 - 0.5, y + b / 2 + 2.6)
    elif kind == "plcc":
        legs(p, x, y, it[3], it[3], "nesw", out=1.2)
        ticks(p, r, x - 3, y + it[3] / 2 + 2.2)
    elif kind in ("plccs", "big", "router", "vector", "ni", "sparc", "cache", "can", "canv", "leds4", "relay"):
        a, b = boards.foot(it)
        e = 0.7
        p.line([(x - a - e, y + b * 0.5), (x - a - e, y + b + e), (x + a + e, y + b + e), (x + a + e, y - b - e), (x - a - e, y - b - e), (x - a - e, y + b * 0.5)], "ink", 0.35)  # fmt: skip
        if kind in ("router", "vector", "ni", "sparc"):  # the socket is empty once the chip is lifted
            n = int(2 * a / 2.54) - 1
            for i in range(n):
                for j in range(n):
                    if min(i, j, n - 1 - i, n - 1 - j) < 5:
                        p.disc(x + (i - (n - 1) / 2) * 2.54, y + (j - (n - 1) / 2) * 2.54, 0.7, "gold")
        else:
            ticks(p, r, x + a - 3.4, y + b + 1.5)
    elif kind == "tant":
        a, b = boards.foot(it)
        for s in (-1, 1):
            if it[-1] == "v":
                p.rect(x, y + s * b, 2.4, 1.8, "tin")
            else:
                p.rect(x + s * a, y, 1.8, 2.4, "tin")
        p.line([(x - a - 0.4, y - b - 1.7), (x - a + 1, y - b - 1.7)], "ink", 0.25)
        p.line([(x - a + 0.3, y - b - 2.4), (x - a + 0.3, y - b - 1)], "ink", 0.25)
    elif kind == "simms":
        for s in (-1, 1):
            for i in range(36):
                p.disc(x + s * 1.3, y + (i - 17.5) * 2.54 * 1.1, 0.42, "tin")
    elif kind == "dip":
        for s in (-1, 1):
            for i in range(12):
                p.disc(x + s * 3.81, y + (i - 5.5) * 2.54, 0.95, "tin")
        p.frame(x - 5, y - 16, x + 5, y + 16)
    elif kind == "hole":
        p.disc(x, y, 3, "gold")
        p.disc(x, y, 1.6, "void")
    elif kind in ("pico", "white", "reg", "chip", "toggle", "led"):
        a, b = boards.foot(it)
        p.frame(x - a - 0.8, y - b - 0.8, x + a + 0.8, y + b + 0.8, "ink", 0.35)


def board(kind):
    w, h = boards.SIZES[kind]
    p = Pic(w, h, K, BARE[kind])
    p.poly(outline(kind), MASK[kind])
    c = MASK[kind][0]
    track = (tuple(min(255, v + t) for v, t in zip(c, (10, 20, 14))), 0.36, 0)
    r = random.Random(len(kind) * 7 + h)
    items = boards.ITEMS[kind]
    big = [q for q in items if q[0] not in ("tant", "led", "cc", "round", "hole", "white", "clip")]
    for a in big:
        near = sorted((b for b in big if b is not a), key=lambda b: abs(b[1] - a[1]) + abs(b[2] - a[2]))[:7]
        for b in r.sample(near, 2):
            bundle(p, r, (a[1], h - a[2]), (b[1], h - b[2]), r.randint(4, 9), track)
    for i in range(int(w * h / (55 if kind == "dr" else 95))):  # fields of plated holes
        x, y = 5 + 2.54 * r.randint(0, int((w - 28) / 2.54)), 28 + 2.54 * r.randint(0, int((h - 56) / 2.54))
        for j in range(r.randint(1, 6)):
            if y + j * 2.54 < h - 28:
                p.disc(x, y + j * 2.54, 0.36, VIA)
    if kind == "dn":  # guard ring round the quiet corner
        q = [(3, h - 22), (35, h - 22), (35, h - 30), (54, h - 30), (54, h - 55), (74, h - 55), (74, h - 71), (3, h - 74), (3, h - 22)]  # fmt: skip
        p.line(q, ((34, 168, 74), 0.35, 0), 2.6)
        p.box(42, h - 19, 100, h - 3, ((74, 92, 74), 0.4, 0))
        p.frame(42, h - 19, 100, h - 3)
    for it in items:
        footprint(p, r, it, h)
    for u, v, up, _ in boards.small(kind):
        a, b = (0.8, 1.7) if up else (1.7, 0.8)
        p.rect(u, h - v, 2 * a, 2 * b, "tin")
        if r.random() < 0.3:
            ticks(p, r, u - 1.4, h - v + b + 0.6, 3, 0.9)
    for v0, v1 in boards.PLUGS[kind]:
        x0 = w - boards.PLUG_DEEP
        for i in range(int((v1 - v0 - 12) / 2.54)):
            for j in range(4):
                p.disc(x0 - 1 + j * 1.9, h - (v0 + 7 + i * 2.54), 0.62, "tin")
    if kind == "pn":
        x, y = boards.PATCH
        for v in (29.5, 39.5):  # two marks of five rings
            for a, b in ((0, 0), (-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6)):
                p.disc(x + 6.6 + a, h - y - v + b, 1.25, "ink")
                p.disc(x + 6.6 + a, h - y - v + b, 0.85, MASK[kind])
    for s, u, v in WORDS.get(kind, ()):
        p.text(s, u, h - v, 1.5, turn=-90 if kind == "pn" else 0)
    for u, v in ((14, 8), (24, 8), (w - 10, 6), (14, h - 8), (24, h - 8), (w - 10, h - 6)):
        p.disc(u, h - v, 1.5, "void" if u != 24 else "tin")
    return p


def lines(p, x0, y0, x1, y1, n, c, seed=1, wide=0.6):
    r = random.Random(seed)
    for i in range(n):
        y, x = y1 - (i + 0.5) * (y1 - y0) / n, x0
        while x < x1 - 0.8:
            e = min(x1, x + r.uniform(1.0, 3.0))
            p.box(x, y - wide / 2, e, y + wide / 2, c)
            x = e + 0.6


FAINT = ((104, 104, 106), 0.5, 0)


def chip_top(w, h, seed, ground="chip", ink=FAINT, n=2):
    p = Pic(w, h, 8, ground)
    p.disc(w * 0.1, h * 0.2, min(w, h) * 0.07, ((22, 22, 24), 0.6, 0))
    lines(p, w * 0.2, h * 0.24, w * 0.86, h * 0.78, n, ink, seed, min(h * 0.12, 0.9))
    return p


def socketed(label):
    """Chip in its brown socket from above: slits of the contacts, the chip with its leads, a paper label."""
    p = Pic(17.6, 17.6, 8, "socket")
    for i in range(9):
        t = 8.8 + (i - 4) * 1.27
        for a, b in ((t, 2.6), (t, 15), (2.6, t), (15, t)):
            p.rect(a, b, 0.7 if b in (2.6, 15) and a == t else 2.2, 2.2 if a == t and b in (2.6, 15) else 0.7, "void")
            p.rect(a, b, 0.4 if b in (2.6, 15) and a == t else 1.3, 1.3 if a == t and b in (2.6, 15) else 0.4, "tin")
    p.rect(8.8, 8.8, 10.8, 10.8, "chip")
    if label:
        p.rect(8.8, 8.8, 7.4, 8, "paper")
        lines(p, 5.8, 5.6, 11.8, 12, 3, ((120, 116, 104), 0.6, 0), 3, 0.7)
    else:
        lines(p, 5, 6, 12.6, 11.6, 3, ((140, 140, 142), 0.5, 0), 4, 0.7)
    return p


def big_socket():
    p = Pic(32, 32, 7, "socket")
    for i in range(21):
        t = 16 + (i - 10) * 1.27
        for a, b, w, h in ((t, 3, 0.7, 2.6), (t, 29, 0.7, 2.6), (3, t, 2.6, 0.7), (29, t, 2.6, 0.7)):
            p.rect(a, b, w, h, "tin")
    p.rect(16, 16, 23, 23, ((92, 62, 50), 0.4, 0), 0.6)
    p.disc(7, 25, 0.7, "void")
    return p


def pga(size, lid, ground, dots=0, rim="gold", face="gold", seed=1):
    """Ceramic carrier from its lid side; `dots` rings of pin ends."""
    p = Pic(size, size, 6, ground)
    c, n = size / 2, int(size / 2.54)
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < dots:
                p.disc(c + (i - (n - 1) / 2) * 2.54, c + (j - (n - 1) / 2) * 2.54, 0.62, "tin")
    a, b = lid
    p.rect(c, c, a + 3, b + 3, rim, 0.5)
    p.rect(c, c, a, b, face, 0.4)
    lines(p, c - a * 0.36, c - b * 0.3, c + a * 0.36, c + b * 0.3, 3, ((110, 88, 48), 0.5, 0), seed, 0.8)
    p.poly([(1.2, size - 1.2), (4.4, size - 1.2), (1.2, size - 4.4)], rim)
    return p


def comb(n, pitch, tall, ground, col="tin", share=0.55, gap=()):
    """Row of leads seen from the side."""
    p = Pic(n * pitch, tall, 5 if n > 30 else 8, ground)
    for i in range(n):
        if i not in gap:
            p.rect((i + 0.5) * pitch, tall / 2, pitch * share, tall, col)
    return p


def simm(back=False):
    w, h = boards.SIMM
    p = Pic(w, h, 8, ((26, 66, 46), 0.36, 0))
    for i in range(72):
        x = 5.5 + i * 1.32 + (3 if i > 35 else 0)
        p.box(x - 0.45, 0.2, x + 0.45, 3, "gold")
    for x in boards.memory_at():
        legs(p, x, 9.6, 17, 7.6, "ns", 1.27, 1.2)
    for x in boards.memory_at()[:-1]:
        p.rect(x + 10.2, 9, 1.3, 2.6, "tin")
        p.rect(x + 10.2, 9, 1.3, 1.3, "cap")
    p.disc(3, 12, 1.6, "void")
    p.disc(w - 3, 12, 1.6, "void")
    return p


def plane(back):
    """Backplane between its connectors, 160 x 200 mm: groups of plated holes; from behind the pins of all connectors."""
    p = Pic(160, 200, 2.5, ((54, 64, 54), 0.42, 0) if not back else ((44, 60, 50), 0.42, 0))
    r = random.Random(9)
    if back:
        for i in range(8):
            for j in range(78):
                for k in range(4):
                    p.rect(6 + i * 20.32 + k * 2.54, 2 + j * 2.54, 0.9, 0.9, "gold")
        return p
    for i in range(int(160 / 2.54)):
        for j in range(int(200 / 2.54)):
            if (i // 4) % 2 == 0 or r.random() < 0.12:
                p.disc(1.27 + i * 2.54, 1.27 + j * 2.54, 0.42, VIA)
    for i in range(14):
        x, y = r.uniform(8, 150), r.uniform(8, 170)
        for a in range(2):
            for b in range(7):
                p.disc(x + a * 3, y + b * 2.54, 0.95, "tin")
    return p


def solder():
    """Back of a node board: the ends of pins and holes, no parts."""
    w, h = boards.SIZES["pn"]
    p, r = Pic(w, h, 2.6, (MASK["pn"][0], 0.85, 0)), random.Random(4)
    p.frame(1.5, 1.5, w - 1.5, h - 1.5, BARE["pn"], 3)
    for i in range(2600):
        x, y = 6 + 2.54 * r.randint(0, 98), 12 + 2.54 * r.randint(0, 144)
        for j in range(r.randint(1, 5)):
            p.rect(x, y + j * 2.54, 0.7, 0.7, VIA)
    for it in boards.ITEMS["pn"]:
        x, y = w - it[1], h - it[2]
        if it[0] == "simms":
            for i in range(72):
                p.rect(x + (i % 2) * 2.4 - 1.2, y + (i - 35.5) * 1.45, 1, 1, "tin")
        elif it[0] in ("sparc", "vector", "ni", "router"):
            n = int(2 * boards.foot(it)[0] / 2.54) - 1
            for i in range(n):
                for j in range(n):
                    if min(i, j, n - 1 - i, n - 1 - j) < 5:
                        p.rect(x + (i - (n - 1) / 2) * 2.54, y + (j - (n - 1) / 2) * 2.54, 1.2, 1.2, "tin")
    for v0, v1 in boards.PLUGS["pn"]:
        for i in range(int((v1 - v0 - 12) / 2.54)):
            for j in range(4):
                p.rect(boards.PLUG_DEEP + 1 - j * 2.2, h - (v0 + 7 + i * 2.54), 1.2, 1.2, "tin")
    return p


def empty_socket():
    """Pin grid socket without its chip."""
    p = Pic(50, 50, 6, "dark")
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) < 5:
                x, y = 25 + (i - 8.5) * 2.54, 25 + (j - 8.5) * 2.54
                p.disc(x, y, 0.85, "gold")
                p.disc(x, y, 0.45, "void")
    p.rect(25, 25, 17, 17, ((58, 60, 62), 0.6, 0), 0.6)
    return p


def pinfield(cols, n, ground="brown", pitch=2.54):
    """Mating face of a backplane connector."""
    p = Pic(cols * 2, n * pitch, 5, ground)
    for i in range(cols):
        for j in range(n):
            p.rect(i * 2 + 1, (j + 0.5) * pitch, 1.15, 1.5, ((38, 22, 17), 0.6, 0))
            p.rect(i * 2 + 1, (j + 0.5) * pitch, 0.5, 0.8, "gold")
    return p


def rail(names, w=404, h=15):
    p = Pic(w, h, 4, ((186, 189, 188), 0.4, 0.4))
    for x, s in names:
        p.text(s, x, h / 2, 5, ((48, 52, 56), 0.5, 0))
    return p


def slot_names():
    """DR0 to DR7, BUF, DR8 to DR15 and DR BP as on the strip under the upper cage."""
    words = [f"DR{n}" for n in range(8)] + ["BUF"] + [f"DR{n}" for n in range(8, 16)]
    return [(boards.slot(n) - boards.RAIL_X0, s) for n, s in enumerate(words)] + [(boards.slot(17.5) - boards.RAIL_X0, "DR BP")]  # fmt: skip


def holes(w, h, pitch, r, ground="zinc"):
    p = Pic(w, h, 5, ground)
    j, y = 0, pitch * 0.6
    while y < h - 1:
        x = pitch * (0.6 if j % 2 else 1.1)
        while x < w - 1:
            p.disc(x, y, r, "void")
            x += pitch
        j, y = j + 1, y + pitch * 0.87
    return p


def sticker():
    p = Pic(40, 24, 6, "paper")
    lines(p, 3, 3, 37, 21, 5, ((90, 90, 90), 0.6, 0), 8, 1.1)
    return p


def ribbon():
    p = Pic(50, 20, 6, "cable")
    for i in range(39):
        p.box(i * 1.27 + 0.8, 0, i * 1.27 + 1.2, 20, ((92, 94, 98), 0.6, 0))
    return p


def pack(sizes, gap=4):
    """{name: (x, y)} on the sheet: each picture in the tightest free corner."""
    free, out = [(gap, gap, SIZE - gap, SIZE - gap)], {}
    for n in sorted(sizes, key=lambda n: (-sizes[n][1], -sizes[n][0])):
        a, b = sizes[n][0] + gap, sizes[n][1] + gap
        fits = [f for f in free if f[2] >= a and f[3] >= b]
        if not fits:
            raise ValueError(f"no room for {n}")
        x, y, c, d = f = min(fits, key=lambda f: min(f[2] - a, f[3] - b))
        free.remove(f)
        if (c - a) * d > c * (d - b):
            free += [(x + a, y, c - a, d), (x, y + b, a, d - b)]
        else:
            free += [(x + a, y, c - a, b), (x, y + b, c, d - b)]
        out[n] = (x, y)
    return out


def artwork(a):
    pics = {k: board(k) for k in boards.KINDS} | {
        "t_so": chip_top(15.4, 7.5, 3), "t_sn": chip_top(10, 3.9, 5), "t_plcc": chip_top(11.5, 11.5, 6, "chip2", ((178, 178, 180), 0.5, 0), 3), "t_soj": chip_top(17, 7.6, 9), "t_dip_v": chip_top(6.6, 31, 12, n=6), "t_cache": chip_top(18, 18, 14, n=3),
        "t_label": socketed(True), "t_socket": socketed(False), "t_big": big_socket(), "t_router": pga(57, (21, 25), ((34, 34, 36), 0.5, 0), 8), "t_vector": pga(48, (24, 24), "ceramic", 0, face=((186, 182, 168), 0.3, 0.5), seed=5),
        "t_ni": pga(42, (20, 20), "ceramic", 0, seed=7), "t_sparc": pga(43, (18, 18), "ceramic", 0, seed=9), "t_pico": chip_top(20, 20, 21, "pico", ((176, 178, 180), 0.5, 0), 4), "t_can": chip_top(20, 12.6, 23, ((184, 186, 184), 0.28, 0.6), ((120, 122, 122), 0.5, 0)),
        "legs": comb(12, 1.27, 2.4, ((20, 24, 24), 0.6, 0)), "sojlegs": comb(13, 1.27, 2.2, ((20, 24, 24), 0.6, 0), gap=(5, 6, 7)), "sockside": comb(13, 1.27, 6, "socket", ((44, 30, 26), 0.6, 0), 0.4), "bluepins": comb(22, 2.54, 9, "blue", "tin", 0.42), "blackpins": comb(18, 2.54, 5, "black", "tin", 0.3),
        "plugpins": comb(62, 2.54, 9, "brown2", "tin", 0.5), "simm": simm(), "simmback": simm(True), "plane": plane(False), "plane_back": plane(True), "pinfield": pinfield(5, 62), "rail": rail(slot_names()), "grid": holes(120, 60, 5, 1.7), "sticker": sticker(), "solder": solder(), "empty": empty_socket(), "ribbon": ribbon(),
    }  # fmt: skip
    done = {n: p.done() for n, p in pics.items()}
    for n, (c, r, m) in LOOK.items():
        done["_" + n] = Image.new("RGB", (18, 18), c), Image.new("RGB", (18, 18), (255, round(r * 255), round(m * 255)))
    for k in boards.KINDS:
        for tag, src in (("mask_", MASK), ("bare_", BARE)):
            c, r, m = src[k]
            done[f"_{tag}{k}"] = Image.new("RGB", (18, 18), c), Image.new("RGB", (18, 18), (255, round(r * 255), 0))
    sheet, shine = Image.new("RGB", (SIZE, SIZE), (30, 30, 32)), Image.new("RGB", (SIZE, SIZE), (255, 140, 0))
    out = {"patch": {}, "xt": {}}
    for n, (x, y) in pack({k: v[0].size for k, v in done.items()}).items():
        im, sh = done[n]
        sheet.paste(im, (x, y))
        shine.paste(sh, (x, y))
        w, h = im.size
        if n[0] == "_":
            out["patch"][n[1:]] = ((x + w / 2) / SIZE, 1 - (y + h / 2) / SIZE)
        else:
            out["xt"][n] = [(x / SIZE, 1 - (y + h) / SIZE, (x + w) / SIZE, 1 - y / SIZE), w / h]
    sheet.save(f"{a}/cm5_inside.png")
    shine.resize((SIZE // 2, SIZE // 2), Image.BOX).save(f"{a}/cm5_inside_shine.png")
    return out
