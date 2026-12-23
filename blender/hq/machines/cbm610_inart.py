"""Artwork for the inside of the Commodore CBM 610: both sides of the main board, and an atlas with chip faces, the back of the
keyboard, labels and small prints. All drawn from cbm610_layout.py; no photo is used."""

import random

import art
import bits
from machines import cbm610_layout as lay
from machines.cbm610_vias import VIAS
from machines.plus4_inart import mos
from machines.zx81_art import face
from machines.zx81_inart import Sheet, bundle

SILK, PPM = (222, 232, 222), 10.0
MASK, TRACK, POUR = (16, 86, 62), (40, 122, 92), (44, 146, 108)
UNDER_MASK, UNDER_TRACK, UNDER_POUR = (18, 82, 58), (36, 112, 80), (40, 126, 90)
PAD, PAD_HI, GOLD = (160, 166, 160), (220, 224, 218), (190, 150, 84)
COLOURS = {
    **bits.PATCHES, "chip": (40, 39, 41), "chipbody": (40, 39, 41), "teal": (30, 146, 124), "yellow": (222, 168, 44), "sky": (96, 168, 196), "bluedisc": (28, 104, 190), "resistor": (208, 172, 128), "coil": (176, 168, 84), "bead": (50, 50, 54),
    "orange": (204, 130, 44), "navy": (32, 38, 62), "crystalgrey": (156, 154, 156), "cream": (222, 208, 172), "steel": (184, 186, 186), "alu": (196, 198, 198), "grey": (120, 124, 126), "void": (8, 8, 9), "redplug": (128, 34, 30),
    "orangeplug": (214, 104, 28), "ceramic": (112, 96, 92), "white": (226, 226, 220), "goldpin": (190, 156, 92), "nylon": (222, 220, 208), "core": (62, 58, 56), "coilwrap": (204, 106, 42), "phenol": (154, 66, 34), "phenoledge": (122, 50, 24),
    "blackplate": (34, 31, 30), "brass": (178, 146, 84), "khaki": (150, 142, 98), "paper": (40, 38, 36), "w_red": (196, 34, 40), "w_yellow": (230, 180, 36), "w_blue": (38, 92, 172), "w_green": (52, 140, 60), "w_black": (26, 26, 28),
    "lightblue": (52, 150, 208), "tin": (170, 172, 168), "plate": (184, 186, 184), "rubber": (24, 24, 25), "tie": (214, 210, 196),
}  # fmt: skip
BANDS = {"k": (28, 24, 22), "n": (104, 58, 32), "r": (190, 40, 34), "o": (216, 100, 34), "y": (222, 180, 40), "v": (116, 62, 140), "b": (28, 24, 22), "u": (40, 64, 150)}  # fmt: skip


def chip_pads(u, v, pins, wide):
    n, half = pins // 2, 30 if wide else 15
    return [(u + s * half, v + (i - (n - 1) / 2) * 10) for s in (-1, 1) for i in range(n)]


def places(c):
    """Pins of a chip's place on the board: the 28-pin EPROMs stand in adapters over places for 24 pins, level at the front end."""
    _, _, u, v, pins, wide, socket, _ = c
    return (u, v + 10, 24, wide) if socket == 3 else (u, v, pins, wide)


def pads():
    """Every hole with a lead in it."""
    out = [p for c in lay.CHIPS for p in chip_pads(*places(c))]
    out += [p for q in lay.AXIAL for p in (q[:2], q[2:4])] + [p for q in lay.DISCS for p in (q[:2], q[2:4])]
    for u, v, n, rows in lay.HEADERS:
        out += [(u + 10 * i, v + (r - (rows - 1) / 2) * 10) for i in range(n) for r in range(rows)]
    u, v, n = lay.P10
    out += [(u, v + 10 * i) for i in range(n)]
    u, v, n = lay.SOCKET
    out += [(u + (i - (n - 1) / 2) * 10, v + r) for i in range(n) for r in (0, 20)]
    out += [(1330.6 + (i - 6) * 10.8 + (5.4 if r else 0), 44 + r * 11) for r in (0, 1) for i in range(13 - r)]
    out += [(1180 + d, 62) for d in (-24, -12, 0, 12, 24)] + [
        (lay.CRYSTAL[0], lay.CRYSTAL[2]),
        (lay.CRYSTAL[1], lay.CRYSTAL[2]),
    ]
    out += [(u + s * 5, v) for u, v, *_ in lay.CANS for s in (-1, 1)] + [
        (u + d, v) for u, v, _ in lay.TRANSISTORS for d in (-6, 0, 6)
    ]
    out += [(966 + 7 * d, 78 - 7 * d) for d in (-1, 0, 1)]
    a, b, c, e = lay.J5
    out += [((a + b) / 2 + s * 12, (c + e) / 2 + i * 30) for s in (-1, 1) for i in (-1, 0, 1)]
    out += [(sum(lay.J6[:2]) / 2 + 10 * i, sum(lay.J6[2:]) / 2) for i in (-1, 0, 1)] + [
        (u + 5 * s, v) for u, v in (lay.J7, lay.J9) for s in (-1, 1)
    ]
    a, b, c, e, _ = lay.CAN  # parts of the clock under its tin box: places ESTIMATE
    out += [(a + 22 + 20 * i, c + 24 + 26 * j) for i in range(6) for j in range(5) if (i * 3 + j) % 4]
    return out


def empty_pads():
    out = [p for u, v in lay.EMPTY for p in chip_pads(u, v, 16, 0)]
    return out + [(u + 49.3 * i, v) for a, b, v, _ in lay.OVALS for i in range(8) for u in (a, b)]


def mirror_free(s, col):
    """What lies outside the board's outline."""
    s.poly([(210, -2), (260, -2), (260, 39), (210, 39)], col)
    for a, b in ((457, 508), (920, 968), (1072, 1121)):
        s.poly([(a, -2), (b, -2), (b, 39), (a, 39)], col)
    s.poly([(650, -2), (920, -2), (920, 97), (650, 97)], col)


def fingers(s):
    for q in lay.FINGERS:
        s.box(q[0] - 13, -2, q[-1] + 13, 38, (108, 124, 84))
        for u in q:
            s.box(u - 5.4, 3, u + 5.4, 36, GOLD)
            s.box(u + 1.4, 3, u + 2.6, 34, (224, 188, 122))


def holes(s, ring):
    for u, v in lay.SCREWS:
        s.dot(u, v, 14, ring)
        s.dot(u, v, 7.4, (10, 14, 13))
    for u, v, r in lay.HOLES:
        if r and u > 100:
            s.dot(u, v, 13.4, SILK)
            s.dot(u, v, 12, MASK)
        elif r:
            s.dot(u, v, 13, ring)
        s.dot(u, v, 7.6, (10, 14, 13))
    for u, v in lay.J1_HOLES:
        s.dot(u, v, 7, PAD)
        s.dot(u, v, 5, (10, 14, 13))


def solder(s, u, v, r=3.6):
    s.dot(u, v, r, PAD)
    s.dot(u - 0.5, v - 0.6, r * 0.6, PAD_HI)


def tracks(s, table, pour, mask, track, wide=1.7):
    dark = tuple(round(c * 0.86) for c in mask)
    for p in pour:
        s.poly(p, POUR if mask == MASK else UNDER_POUR)
    for n, a, b in table:
        for t in bundle(n, a, b):
            s.line(t, wide * 2.1, dark)
            s.line(t, wide, track)


def stubs(s, track, seed):
    """Short tracks from the through holes to a neighbour: where each one really goes was not traced."""
    q = random.Random(seed)
    for u, v in VIAS:
        if q.random() < 0.5:
            d, up = q.choice((-1, 1)) * q.uniform(8, 26), q.choice((-7, 0, 0, 7))
            s.line([(u, v), (u + d * 0.4, v + up), (u + d, v + up)], 1.7, track)


def main_top(path):
    s = Sheet(lay.W, lay.H, 3072 / lay.W, MASK)
    tracks(s, lay.TOP, lay.POUR, MASK, TRACK)
    stubs(s, TRACK, 5)
    for u, v in VIAS:
        solder(s, u, v, 2.7)

    def frame(x0, y0, x1, y1, w=1.3):
        s.box(x0, y0, x1, y1, None, SILK, w)

    for u0, v0, u1, v1, look in lay.AXIAL:
        a, b, h = (u0 + u1) / 2, (v0 + v1) / 2, 5
        if (look in ("coil", "b") and v0 in (66, 123)) or (look == "rooro" and u0 == 46) or (look == "d" and u0 == 805):
            continue
        frame(a - 17, b - h, a + 17, b + h) if v0 == v1 else frame(a - h, b - 17, a + h, b + 17)
        s.line([(u0, v0), (u1, v1)], 1.3, SILK)
    for q in (
        (57, 260, 88, 430),
        (814, 469, 844, 631),
        (262, 72, 498, 160),
        (1183, 95, 1360, 131),
        (25, 513, 79, 610),
        (1168, 257, 1243, 331),
        (1444, 655, 1484, 671),
        (709, 143, 858, 171),
        (786, 443, 796, 676),
        (786, 682, 796, 693),
    ):
        frame(*q)
    for u, v, n, rows in lay.HEADERS:
        frame(u - 6, v - 11, u + 10 * n - 4, v + 11)
    for c in [*(places(q) for q in lay.CHIPS), *((u, v, 16, 0) for u, v in lay.EMPTY)]:
        u, v, pins, wide = c
        ln, h = pins * 2.5 + 1.5, 22 if wide else 10
        frame(u - h, v - ln, u + h, v + ln)
        s.box(u - 4, v - ln - 1, u + 4, v - ln + 4, MASK)
        s.line([(u - 4, v - ln), (u - 4, v - ln + 4), (u + 4, v - ln + 4), (u + 4, v - ln)], 1.3, SILK)
    for a, b, v, _ in lay.OVALS:
        for i in range(8):
            x = (a + b) / 2 + 49.3 * i
            s.d.rounded_rectangle(
                [q * s.k for q in (x - 8, v - 5.4, x + 8, v + 5.4)], 5 * s.k, outline=SILK, width=round(1.3 * s.k)
            )
    for u, v, r in [
        *((q[0], q[1], q[2] * 2.3) for q in lay.CANS),
        (964, 551, 11),
        (964, 640, 11),
        *((q[0], q[1], 10) for q in lay.TRANSISTORS),
    ]:
        s.dot(u, v, r, SILK)
        s.dot(u, v, r - 1.4, MASK)
    s.line([(983, 612), (983, 642)], 2, SILK)
    s.line([(964, 672), (980, 658)], 1.6, SILK)
    s.poly([(125, 72), (167, 72), (146, 38)], (52, 104, 84))
    s.poly([(133, 68), (159, 68), (146, 47)], MASK)
    for i in range(17):  # the numbers of the resistor row stand at the edge
        s.word(32, 266 + 9.88 * i, str(21 + i), 5, SILK)
        s.word(16, 266 + 9.88 * i, "R", 5, SILK)
    for u, v in [*pads(), *empty_pads()]:
        solder(s, u, v)
    for i in range(7):
        solder(s, 1074 + 10 * i, 937)
    holes(s, PAD)
    fingers(s)
    mirror_free(s, (12, 16, 14))
    for t, u, v, h, turn in lay.SILK:
        s.word(u, v, t, h * 0.94, SILK, 90 * turn, spread=0.5, kind="med")
    s.save(path)


def main_under(path):
    """In the frame of the upper side. Only a small photo shows this side: pads and holes are those of the upper side."""
    s = Sheet(lay.W, lay.H, 1400 / lay.W, UNDER_MASK)
    edge = [[(3, 170), (14, 170), (14, 984), (1486, 984), (1486, 160), (1497, 160), (1497, 997), (3, 997)]]
    tracks(s, lay.UNDER, edge, UNDER_MASK, UNDER_TRACK, 2.0)
    stubs(s, UNDER_TRACK, 9)
    for u, v in VIAS:
        solder(s, u, v, 3.0)
    for u, v in [*pads(), *empty_pads()]:
        solder(s, u, v, 4.2)
    holes(s, PAD)
    fingers(s)
    mirror_free(s, (12, 16, 14))
    s.save(path)


def amd(d, x, y, h, ink):
    """The maker's arrow mark, x, y its middle, turned with the text."""
    q = lambda pts: [(x + a * h, y + b * h) for a, b in pts]  # noqa: E731
    d.line(
        q([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (0.26, 0.26), (0.26, -0.26), (-0.26, -0.26), (-0.5, -0.5)]),
        fill=ink,
        width=round(h * 0.07),
    )
    d.line(
        q([(-0.26, -0.1), (-0.5, 0.14), (-0.5, 0.5), (-0.14, 0.5), (0.1, 0.26), (-0.26, 0.26), (-0.26, -0.1)]),
        fill=ink,
        width=round(h * 0.07),
    )


def chip_face(w, h, lines, wide):
    """Face of a chip, w x h mm with h along its pins; the lines read from the notch on."""
    k = PPM
    tag = lines[0] == "label"
    im = art.Image.new(
        "RGB", (round(h * k), round(w * k)), COLOURS["ceramic"] if tag and len(lines[1]) == 10 else COLOURS["chip"]
    )
    d = art.ImageDraw.Draw(im)
    ink, r, W, H = (166, 168, 168), (1.3 if wide else 0.9) * k, im.width, im.height
    d.ellipse((-r, H / 2 - r, r, H / 2 + r), fill=(20, 20, 21))
    if tag:  # paper label over the window of an EPROM
        d.rounded_rectangle((W * 0.06, H * 0.13, W * 0.93, H * 0.87), k * 0.8, fill=(228, 228, 224))
        size = 2.5 if len(lines[1]) == 10 else 2.0
        for i, t in enumerate(lines[1:]):
            d.text(
                (W * 0.11, H * (0.34 + 0.34 * i)), t, font=face("med", size * k / 0.72), fill=(52, 50, 50), anchor="lm"
            )
        return im.rotate(-90, expand=True)
    if wide:
        for x in (0.17, 0.83):
            q = 1.5 * k
            d.ellipse((x * W - q, H / 2 - q, x * W + q, H / 2 + q), fill=(33, 32, 34), outline=(56, 55, 58))
    x = W * (0.5 if len(lines) > 1 or not wide else 0.45)
    if lines[0] == "AMD":
        amd(d, W * 0.24, H / 2, H * 0.56, (150, 152, 152))
        for i, t in enumerate(lines[1:]):
            d.text((W * 0.42, H * (0.36 + 0.24 * i)), t, font=face("cond", 1.9 * k / 0.72), fill=ink, anchor="lm")
        return im.rotate(-90, expand=True)
    size = {1: 1.7, 2: 1.45, 3: 2.0, 4: 1.7}[len(lines)]
    for i, t in enumerate(lines):
        y = H / 2 + (i - (len(lines) - 1) / 2) * size * 1.55 * k
        if t == "MOS":
            mos(d, x, y, size * 1.3 * k, ink)
        else:
            d.text((x, y), t, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    return im.rotate(-90, expand=True)


def keyboard_back():
    """Brown board under the keyboard as if seen from above, its rear edge up: from below it is mirrored, so the print is too."""
    k = 4.0
    x0, x1, y0, y1 = lay.KB_BOARD
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), COLOURS["phenol"])
    d, q = art.ImageDraw.Draw(im), random.Random(3)
    for _ in range(3000):
        u, v, c = q.uniform(0, im.width), q.uniform(0, im.height), q.choice((-5, -3, 3, 5))
        d.line((u, v, u + q.uniform(2, 14), v), fill=(154 + c, 66 + c, 34 + c), width=1)

    def P(x, y):
        return (x - x0) * k, (y1 - y) * k

    for _ in range(26):
        u, v = P(q.uniform(x0 + 8, x1 - 8), q.uniform(y0 + 8, y1 - 8))
        d.ellipse((u - 2, v - 2, u + 2, v + 2), fill=(46, 18, 12))
    for x in (-141, -125, -119, -113, -104, -95, -86, -58, -40):  # bare wire links
        a, b = P(x, -17), P(x, -33)
        d.line((*a, *b), fill=(206, 202, 194), width=3)
        for u, v in (a, b):
            d.ellipse((u - 3, v - 3, u + 3, v + 3), fill=(74, 26, 16))
    for a, b in (((-155, -84), (-143, -79)), ((-155, -90), (-143, -93))):
        d.line((*P(*a), *P(*b)), fill=(200, 196, 188), width=2)
    for i in range(25):
        u, v = P(lay.KB_LEAD[0] + (lay.KB_LEAD[1] - lay.KB_LEAD[0]) * i / 24, -15)
        d.ellipse((u - 3, v - 3, u + 3, v + 3), fill=(212, 210, 200))
    im.paste(
        (222, 214, 190), (*(round(c) for c in P(94, -78)), *(round(c) for c in P(113, -88)))
    )  # a paper label nobody photographed closely
    return im


def strip(look):
    c = {"c": "teal", "g": "sky", "y": "yellow", "coil": "coil", "d": "glass"}.get(look, "resistor")
    im = art.Image.new("RGB", (72, 14), COLOURS[c])
    d = art.ImageDraw.Draw(im)
    if look == "d":
        d.rectangle((0, 0, 72, 14), fill=(150, 84, 52))
        d.rectangle((50, 0, 60, 14), fill=(22, 22, 24))
    elif look in ("c", "g"):
        for x in (24, 32, 40):
            d.line((x, 2, x, 10), fill=tuple(round(v * 0.55) for v in COLOURS[c]), width=2)
    elif look == "coil":
        for x in (12, 26, 40, 56):
            d.rectangle((x, 0, x + 4, 14), fill=(132, 120, 48))
    elif look != "y":
        for i, b in enumerate(look):
            d.rectangle((12 + i * 11, 0, 17 + i * 11, 14), fill=BANDS[b])
    return im


def sheet_metal(w, h, base, seed, n=300):
    """Rolled sheet: faint lines along it."""
    im = art.Image.new("RGB", (w, h), base)
    d, q = art.ImageDraw.Draw(im), random.Random(seed)
    for _ in range(n):
        x, y, c = q.uniform(-20, w), q.uniform(0, h), q.choice((-6, -3, 3, 5))
        d.line((x, y, x + q.uniform(10, w / 3), y + q.uniform(-1, 1)), fill=tuple(b + c for b in base), width=1)
    return im


def words(w, h, lines, bg, ink, size, k=12, kind="cond"):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text(
            (im.width / 2, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.55 * k),
            t,
            font=face(kind, size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im


def earth():
    """Round red sticker at the earth screw."""
    im = art.Image.new("RGB", (150, 150), COLOURS["alu"])
    d, red = art.ImageDraw.Draw(im), (176, 44, 52)
    d.ellipse((4, 4, 146, 146), fill=(230, 214, 208), outline=red, width=8)
    d.line((75, 30, 75, 76), fill=red, width=9)
    for i, w in enumerate((40, 27, 14)):
        d.line((75 - w, 78 + 17 * i, 75 + w, 78 + 17 * i), fill=red, width=9)
    return im


def windings():
    """Transformer in its amber wrapping: two windings, one above the other, red where they shine through the resin."""
    from PIL import ImageFilter

    im = art.Image.new("RGB", (190, 280), COLOURS["coilwrap"])
    d, q = art.ImageDraw.Draw(im), random.Random(8)
    for _ in range(260):
        x, y, r, c = (
            q.uniform(0, 190),
            q.uniform(0, 280),
            q.uniform(6, 34),
            q.choice(((208, 111, 45), (201, 102, 41), (206, 108, 43), (198, 99, 40))),
        )
        d.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=c)
    glow = art.Image.new("L", im.size, 0)
    g = art.ImageDraw.Draw(glow)
    for y0, y1 in ((16, 134), (146, 264)):
        g.rounded_rectangle((18, y0, 172, y1), 12, fill=110)
        g.polygon([(q.uniform(62, 128), q.uniform(y0 + 26, y1 - 26)) for _ in range(9)], fill=230)
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    im.paste(art.Image.new("RGB", im.size, (186, 38, 18)), (0, 0), glow)
    d.rectangle((0, 136, 190, 144), fill=(222, 156, 84))  # the web between the windings
    for x, y in ((40, 34), (146, 122), (52, 240), (150, 168)):  # drops of resin
        d.ellipse((x - 9, y - 6, x + 9, y + 6), fill=(232, 160, 92))
    return im


def mesh_under():
    """Wire cloth under the ventilation slots with the light bars of the hood between them: eight slots."""
    im = art.Image.new("RGB", (400, 504), (128, 124, 114))
    d = art.ImageDraw.Draw(im)
    for i in range(8):
        d.rounded_rectangle((i * 50 + 11, 8, i * 50 + 39, 496), 13, fill=(70, 67, 62))
    for x in range(0, 400, 8):
        d.line((x, 0, x, 504), fill=(166, 162, 150), width=2)
    for y in range(0, 504, 8):
        d.line((0, y, 400, y), fill=(156, 152, 140), width=2)
    return im


def can_lid():
    im = sheet_metal(300, 320, (176, 174, 164), 5)
    d, q = art.ImageDraw.Draw(im), random.Random(6)
    for _ in range(700):
        x, y, c = q.uniform(0, 300), q.uniform(0, 320), q.choice((-12, -7, 6, 9))
        d.ellipse((x, y, x + q.uniform(1, 6), y + q.uniform(1, 5)), fill=(172 + c, 170 + c, 158 + c))
    d.ellipse((105, 115, 195, 205), outline=(96, 128, 104), width=3)
    return im


def artwork(a):
    main_top(f"{a}/cbm610_board.png")
    main_under(f"{a}/cbm610_under.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=4)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (14, 14), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {
        "kbback": keyboard_back(),
        "meshunder": mesh_under(),
        "canlid": can_lid(),
        "earth": earth(),
        "windings": windings(),
        "psu": sheet_metal(900, 330, (198, 200, 200), 1),
    }
    pics["magnet"] = words(31, 31, ("JULY", "50 F", "8Ω 0.2W", "TAIWAN"), COLOURS["khaki"], (52, 50, 40), 2.4, 8)
    pics["crystal"] = words(18.6, 19, ("1.843200", "M-TRON", "83-3-S"), COLOURS["crystalgrey"], (50, 50, 54), 2.3)
    pics["amp"] = words(42, 12, ("AMP 1-530218-2", "8310"), COLOURS["black"], (112, 112, 110), 2.1, 9)
    for c in lay.CHIPS:
        ln = c[4] / 2 * 2.54 + 0.3
        pics["f_" + "|".join(c[7])] = chip_face(13.2 if c[5] else 5.6, ln, c[7], c[5])
    for look in {q[4] for q in lay.AXIAL} - {"b"}:
        pics["a_" + look] = strip(look)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/cbm610_inside.png")
    return {"in_uv": uv, "in": rects}
