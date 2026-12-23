"""DEC System Building Blocks, the plug-in modules of the PDP-1: places of the parts on types 4106 and 1103, and the drawn faces.
u runs from the handle edge to the contacts, v across the board from the edge that is on top in the machine; millimetres.
Read from photos made square with the pitch of the 22 pins (3.96 mm) as the scale; see pdp1.sources.md, "Inside"."""

import math
import random

import art
from machines.pdp1_art import font

BW, BH = 153.0, 108.6  # visible board inside the frame, up to the connector
BF = 160.0  # on the wiring side it shows a little further
PIN = 3.96
GREEN = (142, 146, 92)
GLASS = (164, 164, 146)
Q = 0.0744  # mm to a pixel of the reading of 4106


def p41(x, y):
    return (x - 42) * Q, (y - 45) * Q


def axial41(kind, x0, x1, ys, length, r):
    return [(kind, *p41(x0, y), p41(x1, y)[0], length, r) for y in ys]


# kinds of leaded parts: (kind, u0, v, u1, length of the body, radius)
AXIAL = {
    "4106": [
        *axial41("black", 266, 566, (300, 516, 730, 943), 6.7, 1.3),
        *axial41("bluewhite", 628, 882, (427, 582, 740, 903, 1066, 1228), 6.3, 1.3),
        *axial41("greenred", 680, 945, (481, 639, 791, 958, 1121, 1284), 9.7, 1.75),
        *axial41("glass", 753, 1010, (530, 690, 845, 1007, 1167, 1333), 6.4, 1.3),
        *axial41("orange", 1008, 1270, (448, 605, 762, 922, 1083, 1242), 9.8, 1.75),
        *axial41("greenred", 425, 680, (1308,), 9.7, 1.8),
    ],
    "1103": [
        *[("black", 48, v, 64, 7.6, 1.25) for v in (44.3, 49, 59, 64)],
        ("greenred", 42.5, 54, 59.5, 12, 1.8),
        *[("bluewhite" if i % 2 else "greenred", 72, v, 84, 7.6, 1.3) for i, v in enumerate((11.5, 21.5, 26.7, 36.5, 41.7, 51.7, 56.7, 66.3, 71.5, 81.5, 86.5, 96.5))],
        *[("glass", 66, v, 84.5, 6.8, 1.3) for v in (16.2, 32, 46.5, 61.2, 76.5, 91.3)],
        *[("orange", 98.5, v, 110, 7.4, 1.3) for v in (19.5, 32.2, 44.5, 57, 69.3, 81.8)],
    ],
}  # fmt: skip
MICA = {
    "4106": [(*p41(1134, y), 11.2, 4.9) for y in (397, 555, 708, 873, 1003, 1145)],
    "1103": [(101, v, 12, 4.4) for v in (13, 25.5, 38, 49.5, 62.5, 74.8)],
}
DISC = {"4106": [(*p41(1540, 278), 8.6), (*p41(420, 1192), 8.6)], "1103": [(54, 32, 13.4), (53, 75, 13.0)]}
JUMP = {
    "4106": [(*p41(1322, y), p41(1410, y)[0], y < 900) for y in (550, 709, 875, 1030, 1195, 1353)],
    "1103": [(87, v, 96, True) for v in (17, 29.3, 42, 54.2, 66.6, 79.2)],
}
# transistors: middle of the can, radius, length, then the three pads
CANS = {
    "4106": [(*p41(x, y), 4.2, 10.8, [p41(1592, y - 47), p41(1512, y), p41(1592, y + 47)]) for x, y in ((1795, 500), (1805, 655), (1728, 814), (1790, 983), (1795, 1130), (1780, 1307))],
    "1103": [(116, v, 2.7, 12.8, [(129, v - 2.6), (134.5, v + 0.6), (129, v + 4)]) for v in (16.5, 29, 41, 54, 66, 78.5)],
}  # fmt: skip
PINS = {"4106": 13.7, "1103": 13.8}  # v of the first pin, A
# the photo of 1103 was read with pin Z on top: turn it over
AXIAL["1103"] = [(a, u0, BH - v, *q) for a, u0, v, *q in AXIAL["1103"]]
MICA["1103"] = [(u, BH - v, *q) for u, v, *q in MICA["1103"]]
DISC["1103"] = [(u, BH - v, q) for u, v, q in DISC["1103"]]
JUMP["1103"] = [(u, BH - v, *q) for u, v, *q in JUMP["1103"]]
CANS["1103"] = [(u, BH - v, r, n, [(a, BH - b) for a, b in q]) for u, v, r, n, q in CANS["1103"]]
SOLDER_U, SOLDER_V = 141.0, 13.8


def new(w, h, k, c):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), c)
    return im, art.ImageDraw.Draw(im)


def mix(c, d, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c, d, strict=True))


def disc(d, x, y, r, k, c):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)


def curve(pts, per=8):
    """Smooth line through points."""
    out = []
    for i in range(len(pts) - 1):
        p = [pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]]
        for j in range(per):
            t = j / per
            out.append(
                tuple(
                    0.5
                    * (
                        2 * p[1][a]
                        + (p[2][a] - p[0][a]) * t
                        + (2 * p[0][a] - 5 * p[1][a] + 4 * p[2][a] - p[3][a]) * t * t
                        + (3 * p[1][a] - p[0][a] - 3 * p[2][a] + p[3][a]) * t**3
                    )
                    for a in (0, 1)
                )
            )
    return [*out, pts[-1]]


def tracks(d, k, w, h, rng, n, c):
    """Loose bent tracks for boards no photo shows sharply."""
    for _ in range(n):
        x, y = rng.uniform(22, w - 6), rng.uniform(4, h - 4)
        p = [
            (x, y),
            (x + rng.uniform(6, 22), y),
            (x + rng.uniform(22, 40), max(3, min(h - 3, y + rng.uniform(-16, 16)))),
        ]
        d.line([(min(a, w - 3) * k, b * k) for a, b in curve(p)], fill=c, width=round(0.9 * k), joint="curve")
        disc(d, x, y, 1.2, k, (206, 202, 190))


def foil1103():
    """(smooth lines, straight lines, pads) of the wiring side of 1103, in the same u and v as the parts."""
    bent, straight = [], []
    pads = [(SOLDER_U, 13.8 + PIN * i) for i in range(22)]
    six = [15.2 * i for i in range(6)]
    knee = (30, 42.7, 55, 68, 80.3, 92.7)
    for i, e in enumerate(six):
        c = 12.65 * i
        pads += [(82.5, v + e) for v in (12.3, 17.5, 22.3)] + [
            (u, v + c)
            for u, v in (
                (87.7, 30),
                (94.5, 30),
                (98.7, 27),
                (100.3, 32.3),
                (107, 32),
                (109, 27),
                (116, 30),
                (129, 26.7),
                (129, 34),
                (134, 30),
            )
        ]
        straight += [
            [(82.5, 17.5 + e), (82.5, 22.3 + e)],
            [(82.5, (22.3 if i < 4 else 17.5) + e), (87.7, knee[i])],
            [(98.7, 27 + c), (100.3, 32.3 + c)],
            [(107, 32 + c), (109, 27 + c)],
        ]
        pin = [SOLDER_V + PIN * (3 * i + q) for q in (4, 5, 6)]
        bent += [
            [(u, v + c) for u, v in p] + [(SOLDER_U, pin[q])]
            for q, p in (
                (2, [(94.5, 30), (98, 35.3), (106, 37), (115, 36.4), (124, 34.2), (129, 34), (134, 35.6)]),
                (1, [(100.3, 32.3), (104, 34.6), (111, 34.4), (120, 32), (129, 30.8), (134, 33.4)]),
                (0, [(129, 26.7), (135, 26.7)]),
            )
        ]
        bent.append([(u, v + c) for u, v in ((109, 27), (115, 26), (121, 27.8), (127, 29), (134, 29.6))])
        a, b = 12.3 + e, 32 + c
        bent.append([(82.5, a), (88, a + (b - a) * 0.28), (98, a + (b - a) * 0.5), (103, a + (b - a) * 0.76), (107, b)])
    col = [17.3, 32.7, 47.7, 62.7, 78, 93]
    pads += [(67.6, v) for v in col] + [
        (72.5, v) for v in (12.4, 22.3, 27.5, 37.7, 42.7, 52.7, 57.7, 68, 73, 82.7, 87.7, 98)
    ]
    straight += [
        [(67.6, 17.3), (67.6, 93)],
        *([(70.4, v), (72.5, v)] for v in (27.5, 42.7, 57.7, 73)),
        *([(75.6, v), (72.5, v)] for v in (22.3, 37.7, 52.7, 68, 82.7)),
    ]
    bent += [
        [
            (141, 13.8),
            (125, 11),
            (110, 9),
            (95, 7.8),
            (82, 7.7),
            (76, 9.2),
            (72.5, 12.4),
            (70.6, 17),
            (70.3, 30),
            (70.3, 60),
            (70.4, 80),
            (72.5, 87.7),
        ],
        [
            (141, 21.7),
            (125, 17),
            (110, 13),
            (95, 10),
            (84, 9.6),
            (78, 12.5),
            (75.5, 20),
            (75.6, 40),
            (75.8, 70),
            (75.8, 88),
            (75, 94),
            (72.5, 98),
        ],
        [
            (141, 25.7),
            (144.3, 20),
            (144.4, 13),
            (142, 8.4),
            (137, 6.1),
            (128, 6),
            (80, 6),
            (62, 6),
            (59.4, 8.5),
            (59.3, 20),
            (59.5, 40.3),
        ],
        [(48.5, 45), (46.6, 48), (46.5, 58), (46.8, 66), (49.5, 69), (53.5, 70.3)],
        [
            (53.5, 40.3),
            (46.5, 40.4),
            (44, 43),
            (43.8, 55),
            (44.2, 80),
            (44.4, 94),
            (46.8, 97.5),
            (56, 97.8),
            (72.5, 98),
        ],
        [(63.7, 50.3), (57, 52.6), (52.5, 56), (49, 60.2)],
    ]
    straight += [
        [(59.5, 40.3), (48.5, 45)],
        [(63.7, 45.3), (48.7, 50)],
        [(59, 55.3), (67.6, 55.7)],
        [(64, 60), (49, 65)],
        [(60, 70.7), (64, 65), (67.6, 62.7)],
    ]
    pads += [
        (59.5, 40.3),
        (53.5, 40.3),
        (48.5, 45),
        (63.7, 45.3),
        (48.7, 50),
        (63.7, 50.3),
        (43.7, 55),
        (59, 55.3),
        (49, 60.2),
        (64, 60),
        (49, 65),
        (64, 65),
        (53.5, 70.3),
        (60, 70.7),
    ]
    return bent, straight, pads


def ends(kind):
    """Where the leads of the parts go through the board."""
    out = []
    for _, u0, v, u1, _, _ in AXIAL[kind]:
        out += [(u0, v), (u1, v)]
    for u, v, w, _ in MICA[kind]:
        out += [(u - w * 0.3, v), (u + w * 0.3, v)]
    for u0, v, u1, _ in JUMP[kind]:
        out += [(u0, v), (u1, v)]
    for c in CANS[kind]:
        out += c[4]
    return out


def ways(kind):
    """The tracks as seen from the component side."""
    if kind == "1103":
        return foil1103()
    # 4106: the broad shadows of the photo through the board; the short ones between the columns are an ESTIMATE
    bent = [[p41(*q) for q in p] for p in (
        [(1240, 130), (1600, 128), (1850, 135), (1950, 170), (1985, 230)], [(1600, 128), (1595, 185)], [(560, 125), (300, 150), (225, 220), (215, 700), (215, 1150)],
        [(270, 298), (400, 390), (470, 440)], [(265, 515), (420, 640), (500, 700)], [(265, 728), (400, 850), (540, 930)], [(262, 940), (420, 1060), (540, 1170), (550, 1300)],
        [(400, 1400), (800, 1430), (1500, 1440), (1850, 1430), (1960, 1380), (1990, 1250), (1990, 300)], [(620, 420), (620, 1230)], [(1200, 230), (1935, 230)], [(1200, 335), (1500, 355), (1935, 392)], [(1300, 290), (1600, 320), (1935, 338)],
    )]  # fmt: skip
    for y, a, b in (
        (500, 445, 550),
        (655, 605, 710),
        (814, 762, 866),
        (983, 922, 1027),
        (1130, 1083, 1190),
        (1307, 1242, 1350),
    ):
        bent += [
            [p41(1270, a), p41(1430, a + 6), p41(1512, y)],
            [p41(1592, y - 47), p41(1750, y - 50), p41(1935, a - 2)],
            [p41(1592, y + 47), p41(1750, y + 48), p41(1935, b)],
            [p41(1410, b - 2), p41(1480, b), p41(1592, y + 47)],
        ]
    straight = [[p41(882, y), p41(1008, y + 20)] for y in (427, 582, 740, 903, 1066, 1228)]
    return bent, straight, [*ends(kind), *((SOLDER_U, 13.7 + PIN * i) for i in range(22))]


def component(kind, k=6):
    """Component side of the bare board: glass cloth, tracks shining through, pads, soft shadows under the parts."""
    base = GLASS if kind == "4106" else (164, 156, 124)
    im, d = new(BW, BH, k, base)
    bent, straight, _ = ways(kind)
    for p in [curve(q) for q in bent] + straight:
        d.line(
            [(u * k, v * k) for u, v in p], fill=mix(base, (92, 104, 122), 0.42), width=round(1.3 * k), joint="curve"
        )
    im = im.filter(art_blur(0.55 * k))
    sh = art.Image.new("L", im.size, 0)
    s = art.ImageDraw.Draw(sh)
    for _, u0, v, u1, ln, r in AXIAL[kind]:
        m = (u0 + u1) / 2
        s.rectangle(((m - ln / 2) * k, (v - r * 0.6) * k, (m + ln / 2) * k, (v + r * 1.7) * k), fill=130)
    for u, v, w, h in MICA[kind]:
        s.ellipse(((u - w / 2) * k, (v - h * 0.3) * k, (u + w / 2) * k, (v + h * 0.75) * k), fill=140)
    for u, v, r, ln, _ in CANS[kind]:
        s.rectangle(((u - ln / 2) * k, (v - r * 0.6) * k, (u + ln / 2) * k, (v + r * 1.4) * k), fill=130)
    im.paste((60, 56, 40), (0, 0), sh.filter(art_blur(0.5 * k)))
    im = cloth(im, 7)
    d = art.ImageDraw.Draw(im)
    for u, v in [*ends(kind), *((SOLDER_U, PINS[kind] + PIN * i) for i in range(22))]:
        disc(d, u, v, 0.95, k, (112, 104, 84))
        disc(d, u, v, 0.6, k, (64, 58, 44))
    return im


def art_blur(r):
    from PIL import ImageFilter

    return ImageFilter.GaussianBlur(r)


def cloth(im, seed, amp=4.0):
    """The weave of the glass cloth, and unevenness."""
    import numpy as np

    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype("float32")
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    n = amp * 0.5 * (np.sin(x * 2.1) + np.sin(y * 2.1)) + rng.normal(0, amp * 0.5, (h, w))
    big = art.Image.fromarray((rng.random((5, 7)) * 255).astype("uint8")).resize((w, h), art.Image.BICUBIC)
    n += (np.asarray(big).astype("float32") / 255 - 0.5) * 14
    return art.Image.fromarray(np.clip(a + n[..., None], 0, 255).astype("uint8"))


def foil(kind, k=6):
    """Wiring side: tinned tracks on the yellow-green board, read from that side: handle to the right, pin A on top."""
    im, d = new(BF, BH, k, GREEN)
    bent, straight, pads = ways(kind)
    lines = [curve(q) for q in bent] + straight
    m = lambda p, e=0.0: [((BF - u + e) * k, (v + e * 1.4) * k) for u, v in p]  # noqa: E731
    for p in lines:
        d.line(m(p, 0.25), fill=mix(GREEN, (0, 0, 0), 0.35), width=round(0.9 * k), joint="curve")
    im = cloth(im, 9, 2.5)
    d = art.ImageDraw.Draw(im)
    for p in lines:
        d.line(m(p), fill=(176, 176, 166), width=round(0.85 * k), joint="curve")
        d.line([(x, y - 0.12 * k) for x, y in m(p)], fill=(226, 226, 218), width=max(1, round(0.35 * k)), joint="curve")
    for u, v in pads:
        u = BF - u
        disc(d, u + 0.2, v + 0.3, 1.25, k, (96, 100, 66))
        disc(d, u, v, 1.15, k, (168, 168, 160))
        disc(d, u - 0.25, v - 0.3, 0.55, k, (238, 238, 232))
    if kind == "1103":  # etched letters of the pins and the name, as on the board
        f = font("Barlow-Medium.ttf", 3.0 * k)
        tin = (214, 214, 204)
        for i, c in enumerate("ABCDEFHJKLMNPRSTUVWXYZ"):
            t = art.Image.new("L", (round(4 * k), round(4 * k)), 0)
            art.ImageDraw.Draw(t).text((2 * k, 2 * k), c, font=f, fill=255, anchor="mm")
            im.paste(tin, (round((BF - 148.8) * k), round((11.8 + PIN * i) * k)), t.rotate(-90))
        t = art.Image.new("L", (round(40 * k), round(4.4 * k)), 0)
        art.ImageDraw.Draw(t).text(
            (20 * k, 2.2 * k), "INVERTER 1103", font=font("Barlow-Medium.ttf", 3.9 * k), fill=255, anchor="mm"
        )
        t = t.rotate(90, expand=True)
        im.paste(tin, (round((BF - 158.6) * k), round(44 * k)), t)
    return im


def label(w=41.0, h=9.6, k=8):
    """Aluminium label of the module, red and black print."""
    q = k * 2
    im = art.Image.new("RGB", (round(w * q), round(h * q)), (196, 197, 198))
    d = art.ImageDraw.Draw(im)
    red = (186, 38, 62)
    f = lambda s, b=False: font("BarlowSemi-Medium.ttf" if b else "Barlow-Medium.ttf", s * q)  # noqa: E731
    d.rectangle((1.4 * q, 1.0 * q, 26.4 * q, 5.6 * q), outline=red, width=round(0.22 * q))
    d.rectangle((3.6 * q, 1.0 * q, 6.2 * q, 5.6 * q), fill=red)
    for i, c in enumerate("dec"):
        d.text((4.9 * q, (1.7 + 1.55 * i) * q), c, font=f(2.3, True), fill=(236, 236, 234), anchor="mm")
    d.text((16.3 * q, 2.1 * q), "S Y S T E M", font=f(1.9, True), fill=red, anchor="mm")
    d.text((16.3 * q, 4.2 * q), "BUILDING  BLOCKS", font=f(2.0, True), fill=red, anchor="mm")
    d.text((39.2 * q, 6.6 * q), "digital equipment corporation", font=f(2.0, True), fill=(26, 26, 28), anchor="rm")
    d.text((39.2 * q, 8.2 * q), "MAYNARD, MASSACHUSETTS", font=f(1.25, True), fill=(26, 26, 28), anchor="rm")
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


_LABEL = {}


def edge(kind, k=3.6):
    """Handle edge of a module as it stands in the machine, 12.4 x 114 mm: the label on top, its type stamped below, both reading down."""
    from machines.pdp1_layout_in import MOD_H, MOD_T

    if kind in ("1103", "4106"):
        k = 8
    im, d = new(MOD_H, MOD_T, k, (190, 190, 188))
    import numpy as np

    rng = np.random.default_rng(sum(map(ord, kind)))
    a = np.asarray(im).astype("float32") + np.repeat(rng.normal(0, 4.5, (im.height, 1)), im.width, axis=1)[..., None]
    im = art.Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    d = art.ImageDraw.Draw(im)
    for x in range(round(4 * k)):  # light along the rounded corners
        t = 1 - x / (4 * k)
        for q in (x, im.width - 1 - x):
            d.line((q, 0, q, im.height), fill=mix((190, 190, 188), (128, 128, 128), t * 0.8))
    d.rounded_rectangle((5.6 * k, 0.9 * k, 47.6 * k, 11.3 * k), 1.6 * k, fill=(150, 150, 150))
    if k not in _LABEL:
        _LABEL[k] = label(k=k)
    im.paste(_LABEL[k], (round(6 * k), round(1.3 * k)))
    if kind != "blank":
        f = font("Barlow-Medium.ttf", 9.5 * k)
        for i, c in enumerate(kind):
            x = 76 + 6.0 * i
            d.text(((x + 0.25) * k, 6.6 * k), c, font=f, fill=(236, 236, 234), anchor="mm")
            d.text((x * k, 6.3 * k), c, font=f, fill=(84, 84, 84), anchor="mm")
    return im.rotate(-90, expand=True)


BANDS = {
    "black": ((34, 26, 28), ((40, 74, 150), (40, 74, 150), (120, 50, 40))),
    "bluewhite": ((122, 66, 34), ((60, 90, 160), (214, 118, 44), (214, 118, 44), (226, 222, 214))),
    "greenred": ((126, 68, 36), ((42, 92, 52), (150, 36, 34), (150, 36, 34), (228, 224, 216))),
    "orange": ((120, 72, 40), ((226, 130, 44), (24, 22, 24), (120, 40, 34), (176, 142, 62))),
    "glass": ((176, 142, 118), ((120, 66, 44), (24, 22, 24), (120, 66, 44))),
}


def bands(kind, k=14):
    """The skin of a resistor or diode, 9 x 6 mm, along the body."""
    c, rings = BANDS[kind]
    im, d = new(9, 6, k, c)
    for i, b in enumerate(rings):
        x = 1.3 + 1.45 * i
        d.rectangle((x * k, 0, (x + 0.75) * k, im.height), fill=b)
    for y in range(im.height):
        if 0.1 < y / im.height < 0.2:
            for x in range(im.width):
                im.putpixel((x, y), mix(im.getpixel((x, y)), (255, 255, 255), 0.25))
    return im


def faces():
    return [
        *((f"c_{n}", component(n)) for n in ("1103", "4106")),
        *((f"f_{n}", foil(n)) for n in ("1103", "4106")),
        *(("r_" + n, bands(n)) for n in BANDS),
    ]


__all__ = ["edge", "faces", "math", "random", "tracks"]
