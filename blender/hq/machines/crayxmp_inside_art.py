"""Artwork for the inside of the CRAY X-MP: one sheet with the wire mat of four bays, the two boards of a module, copper, connectors,
labels and plain colours. All drawn; what each was drawn from is in crayxmp.sources.md, "Inside". No serial numbers."""

import math
import random


from art import Image, ImageDraw
from machines import crayxmp_art as pr
from machines import crayxmp_slots as sl

W, H = 2048, 3456
PPM = 7.2  # boards
MAT = (214, 2560)  # one bay of wiring
# colour, roughness, metalness
FLAT = {
    "xi_alu": ("#b3b5b4", 0.36, 0.8), "xi_dim": ("#7d807f", 0.45, 0.7), "xi_copper": ("#a9694a", 0.36, 0.85), "xi_edge": ("#8f827c", 0.4, 0.75), "xi_black": ("#1b1b1e", 0.5, 0.0),
    "xi_void": ("#08080a", 0.9, 0.0), "xi_red": ("#ad262b", 0.45, 0.0), "xi_dred": ("#7f1c22", 0.5, 0.0), "xi_white": ("#dedcd2", 0.5, 0.0), "xi_cream": ("#d8d0b4", 0.5, 0.0),
    "xi_gold": ("#caa24a", 0.3, 0.85), "xi_chip": ("#454348", 0.55, 0.0), "xi_lead": ("#c4c3bc", 0.35, 0.7), "xi_lam": ("#6e6a5c", 0.6, 0.0), "xi_blue": ("#4c9ec6", 0.45, 0.0),
    "xi_bright": ("#d6d5d2", 0.25, 0.9), "xi_grey": ("#8b8d90", 0.5, 0.0), "xi_foam": ("#1d1d22", 0.9, 0.0),
}  # fmt: skip


def mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b, strict=True))


def strand(d, rng, pts, wide, ca, cb, twist):
    """A twisted pair along points: slanting dashes of its two colours by turns."""
    for i, (p, q) in enumerate(zip(pts, pts[1:], strict=False)):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * wide * 0.32, dx / n * wide * 0.32
        s = 1 if (i // twist) % 2 else -1
        a, b = (ca, cb) if i % 2 else (cb, ca)
        d.line((p[0] - nx, p[1] - ny, q[0] - nx, q[1] - ny), fill=b, width=max(1, round(wide * 0.5)))
        d.line((p[0] + nx * s, p[1] + ny * s, q[0] - nx * s, q[1] - ny * s), fill=a, width=max(1, round(wide * 0.62)))


def mat(seed):
    """Wire mat of one bay, twice too large and then reduced: thousands of pale blue twisted pairs with a dark partner, white and
    orange bundles lower down, black coaxial cables at the foot, cable ties."""
    rng = random.Random(seed)
    s = 2
    w, h = MAT[0] * s, MAT[1] * s
    im = Image.new("RGB", (w, h), (52, 58, 76))
    d = ImageDraw.Draw(im)
    pale = [(182, 204, 234), (196, 214, 240), (168, 192, 226), (212, 224, 240), (174, 198, 230)]
    dark = [(84, 96, 124), (118, 136, 170), (140, 160, 194)]
    white = [(222, 222, 220), (206, 208, 210)]
    warm = [(186, 98, 58), (204, 130, 76), (190, 160, 84), (166, 70, 50), (214, 190, 150)]
    swirl = [
        (rng.uniform(0, w), rng.uniform(0, h), rng.uniform(90, 240), rng.choice((-1, 1)) * rng.uniform(0.6, 1.8))
        for _ in range(26)
    ]
    total = 5200
    for n in range(total):
        x, y = rng.uniform(-10, w + 10), rng.uniform(-60, h)
        low = y / h
        k = 0.66 + 0.34 * n / total  # what lies deeper is darker
        r = rng.random()
        if low > 0.52 and r < 0.17:
            ca, cb = rng.choice(white), rng.choice(white if rng.random() < 0.6 else dark)
        elif low > 0.03 and (low < 0.045 or low > 0.62) and r < 0.24 and (x / w > 0.55) == (seed % 2 == 0):
            ca, cb = rng.choice(warm), rng.choice(warm)
        else:
            ca, cb = rng.choice(pale), rng.choice(dark if rng.random() < 0.6 else pale)
        ca, cb = mix((14, 16, 24), ca, k), mix((10, 11, 16), cb, k)
        a = math.pi / 2 + rng.gauss(0, 0.32 if rng.random() < 0.8 else 1.0)
        pts = [(x, y)]
        for _ in range(rng.randint(9, 26)):
            for cx, cy, cr, turn in swirl:
                q = math.hypot(x - cx, y - cy)
                if q < cr:
                    a += turn * 0.09 * (1 - q / cr)
            a += rng.uniform(-0.13, 0.13)
            x, y = x + 9 * math.cos(a), y + 9 * math.sin(a)
            pts.append((x, y))
        strand(d, rng, pts, 7.0, ca, cb, 1)
    for _ in range(46):  # loose black pairs on top
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.75)
        a = rng.uniform(0, 6.3)
        d.line(
            [
                (x + 11 * i * math.cos(a + 0.1 * i), y + 11 * i * math.sin(a + 0.1 * i))
                for i in range(rng.randint(3, 7))
            ],
            fill=(20, 20, 26),
            width=5,
            joint="curve",
        )
    x0 = w * (0.3 if seed % 2 else 0.12)  # coaxial cables come up from below and end in fanned leads
    top = h * rng.uniform(0.86, 0.9)
    for i in range(17):
        x = x0 + i * w * 0.036
        t = top + rng.uniform(-150, 90)
        for _ in range(4):
            lean = rng.uniform(-3, 3)
            strand(
                d,
                rng,
                [(x + rng.uniform(-2, 2) + j * lean, t - 13 * j) for j in range(rng.randint(8, 22))],
                6,
                rng.choice(warm),
                rng.choice(white + dark),
                1,
            )
        d.line((x, t, x + rng.uniform(-9, 9), h), fill=(16, 16, 18), width=13)
        d.line((x - 2, t, x - 2, h), fill=(50, 50, 56), width=3)
    im = im.resize(MAT, Image.LANCZOS)
    px = im.load()  # the edges of a bay lie in the shade of its walls
    for x in range(MAT[0]):
        e = min(x, MAT[0] - 1 - x) / 22
        if e < 1:
            for y in range(MAT[1]):
                px[x, y] = tuple(round(v * (0.45 + 0.55 * e)) for v in px[x, y])
    return im


def rope(ca, cb, seed):
    """A bundle of twisted pairs seen from the side, to be wrapped round a cable; runs left to right and joins to itself."""
    rng = random.Random(seed)
    w, h, s = 96, 64, 3
    im = Image.new("RGB", (w * s, h * s), (34, 36, 44))
    d = ImageDraw.Draw(im)
    for n in range(26):
        y = (n * 0.62 % 1) * h * s
        o = rng.uniform(0, 1)
        for i in range(-1, 9):
            x = (i + o) * w * s / 8
            c = ca if (i + n) % 2 else cb
            c = c[(n + i // 8) % len(c)]
            d.line((x, y - 5, x + w * s / 8, y + 6), fill=c, width=9)
    return im.resize((w, h), Image.LANCZOS)


MARKS = (
    ("SINGAPORE", "SL44042", "24470", "F 8707 E"),
    ("XEBSQ", "SC30229F2", "8732 Y"),
    ("XRAYQ", "SC30215F2", "8744 Q"),
    ("XMBRQ", "SC30212F2", "8739 M"),
    ("CRI H23", "1180900", "8743 H2"),
)


def board(which):
    """One circuit board, face up, connector pins at the top. Chips, pads and nuts at their read places; the tracks are free-hand."""
    rng = random.Random(ord(which))
    q = PPM * 2
    bw, bh = sl.BOARD
    im = Image.new("RGB", (round(bw * q), round(bh * q)), (92, 87, 77))
    d = ImageDraw.Draw(im)
    ink, pad = (172, 170, 158), (205, 201, 186)

    def L(pts, c=ink, wd=0.26):
        d.line([(x * q, y * q) for x, y in pts], fill=c, width=max(1, round(wd * q)), joint="curve")

    def dot(x, y, r=0.55, c=pad):
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=c)

    spots = sl.chips(which)
    cw, ch, _ = sl.CHIP
    rows = sorted({round(y / 4) for _, y in spots})
    for x, y in spots:  # fields of small pads above and below each row
        for gy in (-9.4, -7.9, 7.6, 9.1):
            for i in range(6):
                if rng.random() < 0.72:
                    dot(x - 5.2 + 2.1 * i + (1.05 if gy in (-7.9, 9.1) else 0), y + gy, 0.5)
    for r in rows:  # tracks run across between the rows
        for k in range(18):
            y = r * 4 + rng.choice((-1, 1)) * rng.uniform(5.2, 10.5)
            x = rng.uniform(3, bw * 0.8)
            ln = rng.uniform(8, 52)
            j = rng.choice((-1.4, 0, 1.4))
            pts = [(x, y), (x + ln * 0.4, y), (x + ln * 0.4 + abs(j), y + j), (min(bw - 3, x + ln), y + j)]
            L(pts)
            dot(*pts[0], 0.5)
            dot(*pts[-1], 0.5)
    for k in range(7):  # nests of parallel tracks
        x, y = rng.uniform(12, bw - 50), rng.uniform(0.5, 0.93) * bh
        for i in range(6):
            L([(x + i, y + i * 0.75), (x + 24 + 3 * (i % 3), y + i * 0.75)], ink, 0.22)
    for x0, y0, n, ln in (
        (130, 92, 9, 60),
        (136, 22, 5, 10),
        (128, 47, 6, 9),
        (8, 178, 9, 9),
        (60, 193, 8, 5),
    ):  # upright bars
        for i in range(n):
            if x0 + i * 2.4 < bw - 3:
                L([(x0 + i * 2.4, y0 + (i % 3) * 3), (x0 + i * 2.4, y0 + ln - (i % 2) * 5)], (184, 182, 170), 0.3)
    f = pr.font("Barlow-Medium.ttf", 1.25 * q)
    fs = pr.font("Barlow-Medium.ttf", 1.5 * q)
    for i in range(96):  # soldered pins of the rear connector
        x = 8 + i * (bw - 16) / 95
        if i % 32 not in (15, 31):
            L([(x, 0), (x, 3 + 1.6 * (i % 2))], (206, 203, 192), 0.45)
            dot(x, 3 + 1.6 * (i % 2), 0.55)
    for i, (x, y) in enumerate(spots):
        for j in range(8):
            px = x - cw / 2 + 0.7 + j * (cw - 1.4) / 7
            for s in (-1, 1):
                if s < 0 and j % 2:
                    continue
                e = ch / 2 + (1.9 if j % 2 == 0 else 1.0)
                L([(px, y + s * ch / 2), (px, y + s * e)], (206, 204, 196), 0.5)
                dot(px, y + s * e, 0.5)
        d.rectangle(((x - cw / 2) * q, (y - ch / 2) * q, (x + cw / 2) * q, (y + ch / 2) * q), fill=(70, 68, 74))
        t = MARKS[(i * 7 + round(y / 17) * 3) % len(MARKS)]
        for j, s in enumerate(t):
            d.text(
                ((x - cw / 2 + 1.1) * q, (y - ch / 2 + 0.7 + (6.2 - 1.45 * len(t)) / 2 + 1.45 * j) * q),
                s,
                font=f,
                fill=(196, 194, 196),
            )
        dot(x - cw / 2 + 0.7, y + ch / 2 - 0.7, 0.25, (180, 178, 180))
    for r in rows:  # ceramic discs, pale blue and brown
        for _ in range(4):
            x, y = rng.uniform(14, bw - 14), r * 4 + 8.4
            c = rng.choice(((190, 206, 218), (190, 206, 218), (74, 46, 32)))
            dot(x, y, 1.15, c)
            dot(x - 0.3, y - 0.3, 0.45, mix(c, (255, 255, 255), 0.4))
    for x, y in sl.NUTS:
        dot(x, y, 2.3, (150, 150, 146))
        dot(x, y, 1.5, (206, 206, 202))
        dot(x, y, 0.8, (96, 96, 94))
    t = Image.new("L", (round(9 * q), round(2.4 * q)), 0)
    ImageDraw.Draw(t).text((0, 0), "2BIA" if which == "a" else "2BID", font=fs, fill=255)
    t = t.rotate(90, expand=True)
    im.paste((206, 203, 190), (round((bw - 5) * q), round(18 * q)), t)
    return im.resize((round(bw * PPM), round(bh * PPM)), Image.LANCZOS)


def front_connector(w, h):
    """Black connector over the front edge: ribs with the bare ends of the contacts, screws in the two bridges."""
    q = 14
    im = Image.new("RGB", (round(w * q), round(h * q)), (27, 27, 29))
    d = ImageDraw.Draw(im)
    for i in range(82):
        x = 6 + i * (w - 10) / 82
        if abs(x - w * 0.29) < 3.4 or abs(x - w * 0.72) < 3.4:
            continue
        d.line((x * q, 2.4 * q, x * q, h * q), fill=(9, 9, 10), width=6)
        d.line((x * q, 0.5 * q, x * q, (3.4 if i % 2 else 2.2) * q), fill=(186, 184, 178), width=9)
    for x in (w * 0.29, w * 0.72):
        d.ellipse(((x - 1.6) * q, 5 * q, (x + 1.6) * q, 8.2 * q), fill=(186, 186, 184))
        d.line(((x - 1.4) * q, 6.6 * q, (x + 1.4) * q, 6.6 * q), fill=(80, 80, 80), width=6)
    return im


def rear_connector(w, h):
    q = 14
    im = Image.new("RGB", (round(w * q), round(h * q)), (216, 207, 178))
    d = ImageDraw.Draw(im)
    for x in (4, w * 0.335, w * 0.665, w - 4):
        d.ellipse(((x - 1.7) * q, 2 * q, (x + 1.7) * q, 5.4 * q), fill=(176, 176, 172))
        d.line(((x - 1.3) * q, 4.6 * q, (x + 1.3) * q, 2.9 * q), fill=(70, 70, 70), width=5)
    return im


def hexes(w, h):
    """Honeycomb grille of the blue fan boxes."""
    im = Image.new("RGB", (w * 2, h * 2), (76, 158, 198))
    d = ImageDraw.Draw(im)
    p = 15
    for j in range(h * 2 // 13 + 1):
        for i in range(w * 2 // p + 1):
            x, y = i * p + (p / 2 if j % 2 else 0), j * 13
            if 8 < x < w * 2 - 8 and 8 < y < h * 2 - 8:
                d.regular_polygon((x, y, 7), 6, rotation=30, fill=(14, 22, 28))
    return im.resize((w, h), Image.LANCZOS)


def foot_label():
    """Warning label on the plate at the foot of a column: do not step; its text is only hinted at, no photo is sharp enough."""
    im = Image.new("RGB", (520, 260), (236, 236, 232))
    d = ImageDraw.Draw(im)
    d.line((36, 40, 36, 220), fill=(24, 24, 24), width=12)
    d.polygon(
        [
            (110, 40),
            (160, 40),
            (156, 120),
            (214, 176),
            (222, 206),
            (150, 196),
            (104, 168),
            (92, 190),
            (74, 178),
            (98, 128),
        ],
        fill=(24, 24, 24),
    )
    d.rectangle((262, 24, 500, 92), fill=(214, 104, 44))
    d.text((381, 58), "WARNING", font=pr.font("Barlow-Medium.ttf", 50), fill=(30, 24, 22), anchor="mm")
    d.rectangle((262, 92, 500, 236), fill=(24, 24, 24))
    for i, n in enumerate((200, 176, 208, 150)):
        d.rectangle((280, 112 + 30 * i, 280 + n, 122 + 30 * i), fill=(222, 222, 218))
    return im


def copper(w, h):
    import numpy as np

    rng = np.random.default_rng(4)
    a = np.array((176, 108, 78), "f4")[None, None] + (rng.normal(0, 5, (h, 1)) + rng.normal(0, 3, (h, w)))[..., None]
    small = Image.fromarray((rng.random((9, 9)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    a += ((np.asarray(small, "f4") / 255 - 0.5) * 34)[..., None] * np.array((1, 0.9, 0.8))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def artwork(a):
    sheet = Image.new("RGB", (W, H), (110, 110, 110))
    shine = Image.new("RGB", (W, H), (255, 150, 0))
    out = {}

    def add(n, im, x, y, rough, metal):
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x - 2, y - 2, x + im.width + 2, y + im.height + 2))
        out[n] = (x / W, 1 - (y + im.height) / H, (x + im.width) / W, 1 - y / H)

    for i in range(4):
        add(f"mat{i}", mat(21 + i), 4 + 218 * i, 4, 0.6, 0.0)
    for i, n in enumerate("ad"):
        add("board_" + n, board(n), 884, 4 + 1472 * i, 0.5, 0.12)
    add("front", front_connector(113, 13).resize((1100, 126), Image.LANCZOS), 884, 2956, 0.5, 0.1)
    add("rear", rear_connector(152, 8).resize((1100, 58), Image.LANCZOS), 884, 3090, 0.5, 0.05)
    add("copper", copper(520, 290), 884, 3160, 0.4, 0.8)
    add("hexes", hexes(220, 220), 1412, 3160, 0.45, 0.0)

    add("foot", foot_label().resize((400, 200), Image.LANCZOS), 1640, 3160, 0.4, 0.0)
    pale, dark = [(158, 184, 218), (176, 198, 226)], [(34, 38, 52), (150, 176, 212)]
    add("rope_blue", rope(pale, dark, 1), 4, 2580, 0.6, 0.0)
    add("rope_white", rope([(222, 221, 216)], [(196, 196, 192), (150, 154, 160)], 2), 108, 2580, 0.6, 0.0)
    add("rope_warm", rope([(196, 112, 64), (206, 166, 92)], [(160, 66, 48), (214, 196, 160)], 3), 212, 2580, 0.6, 0.0)
    flat = {}
    for i, (n, (c, rough, metal)) in enumerate(FLAT.items()):
        add(n, Image.new("RGB", (40, 40), pr.rgb(c)), 4 + 48 * (i % 16), 2660 + 48 * (i // 16), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/crayxmp_open.png")
    shine.save(f"{a}/crayxmp_open_shine.png")

    return {"in_" + k: v for k, v in out.items()} | {"in_flat": flat}
