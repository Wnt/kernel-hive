"""Printed and moulded lettering of the DataRover 840. Pillow only, no photo is used; millimetres. The rabbit in the hat was traced as
strokes over a straight-on photo of the face (datarover.sources.md)."""

import math

import art
from machines.palm_art import Sheet, face

WHITE, TEAL, GROUND = (226, 228, 226), (26, 112, 124), (66, 66, 62)
SANS, BOLD, NARROW = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow"
SWATCH = {"void": "#070708", "grey": "#8b8d8c", "white": "#d9d6c8", "steel": "#a4a5a3", "screw": "#1c1c1e", "rubber": "#232426", "jack": "#26272a", "gold": "#b08a46",
          "wheel": "#7b7d7b", "flap": "#3f3f3d", "door": "#474846"}  # fmt: skip
# the rabbit, in tenths of a pixel of the photo (12.64 a millimetre / 10); x to the right, y down
RABBIT = [
    [(545, 325), (440, 322), (320, 325), (250, 305), (228, 275), (270, 245), (340, 215), (430, 200), (510, 217), (590, 258), (690, 300), (780, 278), (910, 265), (990, 292), (1010, 340), (960, 410), (880, 470), (825, 530), (790, 630)],
    [(545, 325), (592, 345), (590, 372), (510, 405), (400, 395), (300, 380), (215, 402), (180, 432), (255, 500), (370, 530), (480, 495), (590, 448), (622, 480), (600, 555), (540, 640)],
    [(848, 360), (880, 398), (950, 402)],
    [(500, 595), (390, 615), (270, 645), (195, 680), (300, 745), (480, 780), (700, 752), (900, 715), (1100, 705), (1182, 660), (1130, 620), (1000, 592), (860, 590)],
    [(470, 650), (530, 688), (750, 682), (960, 650)],
    [(440, 780), (452, 850), (435, 940), (385, 1090), (312, 1250)],
    [(980, 725), (968, 860), (948, 1000), (960, 1150), (1012, 1310)],
    [(325, 1340), (480, 1362), (600, 1395), (730, 1412), (860, 1402), (982, 1380)],
]  # fmt: skip


def curve(pts, per=8):
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))
    return [*out, pts[-1]]


def rabbit(s, x, y, h, ink, w=0.42):
    """The General Magic rabbit, h high, its lower left corner at x, y."""
    k = h / 1250
    for i, q in enumerate(RABBIT):
        s.line([(x + (u - 165) * k, y + (1430 - v) * k) for u, v in curve(q)], (w * 1.25 if i in (5, 7) else w) * h / 9.9, ink)
    s.disc(x + 550 * k, y + 1070 * k, 0.17 * h / 9.9, ink)


def words(w, h, *lines, ppm=30, bg=(0, 0, 0, 0), ink=WHITE):
    """Lines of (text, x, y, height of the capitals, width)."""
    s = Sheet(0, 0, w, h, ppm, bg)
    for t, x, y, k, wide in lines:
        s.word(t, SANS, x, y, k, ink, wide, fat=3)
    return s.done()


def cover_name():
    """DataRover, heavy condensed letters set wide and leaning; each placed where the photo has it."""
    s = Sheet(0, 0, 30, 7, 30)
    # left edge, width, height of each letter (mm)
    for c, x, w, h in (("D", 0.4, 3.35, 5.05), ("a", 4.35, 2.45, 3.75), ("t", 7.35, 1.95, 4.6), ("a", 9.6, 2.45, 3.75), ("R", 12.75, 3.3, 5.05), ("o", 16.55, 2.45, 3.75), ("v", 19.6, 2.45, 3.6), ("e", 22.5, 2.45, 3.75), ("r", 25.45, 1.95, 3.65)):
        f = face("LeagueGothic.ttf", 300)
        x0, y0, x1, y1 = f.getbbox(c)
        im = art.Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0)
        art.ImageDraw.Draw(im).text((20 - x0, 20 - y0), c, font=f, fill=255, stroke_width=2)
        im = im.crop(im.getbbox())
        im = im.resize((round(w * s.k), round(h * s.k)), art.Image.LANCZOS)
        lean = 0.2
        wide = im.width + round(im.height * lean)
        im = im.transform((wide, im.height), art.Image.AFFINE, (1, lean, -lean * im.height, 0, 1, 0), art.Image.BICUBIC)
        px, py = s.p(x, 1.2)
        s.im.paste(art.Image.new("RGBA", im.size, (*WHITE, 255)), (round(px), round(py - im.height)), im)
    return s.done()


def slots():
    """PC CARD and the two boxes with their numbers."""
    s = Sheet(0, 0, 22, 8, 30)
    s.word("PC CARD", SANS, 0.4, 2.35, 2.1, WHITE, 11.8, fat=3)
    for y, t in ((3.9, "1"), (0.6, "2")):
        s.rect(14.3, y, 20.6, y + 3.1, 0.1, None, (*WHITE, 255), 0.2)
        s.word(t, SANS, 17.45, y + 1.55, 1.95, WHITE, middle=True, fat=3)
    return s.done()


def label():
    """The panel under the machine, read with the battery end up. The serial number is left out: its field is empty."""
    s = Sheet(0, 0, 92.6, 25.6, 24, (*GROUND, 255))
    s.word("DataRover840", BOLD, 3.0, 20.3, 2.45, WHITE, 25.8)
    s.word("DC 12V (Adapter) DC 7.2V (Battery)", SANS, 2.7, 15.2, 1.75, WHITE, 42.8, fat=2)
    s.line([(3.1, 7.6), (3.1, 12.1), (6.5, 12.1)], 1.0, (*WHITE, 255))
    s.line([(3.1, 9.9), (5.5, 9.9)], 0.95, (*WHITE, 255))
    s.arc(9.3, 9.85, 2.55, 45, 315, 0.85, (*WHITE, 255))
    s.arc(9.4, 9.85, 1.15, 45, 315, 0.8, (*WHITE, 255))
    s.word("Tested To Comply", SANS, 16.0, 10.6, 1.75, WHITE, 20.4, fat=2)
    s.word("With FCC Standards", SANS, 16.0, 8.0, 1.75, WHITE, 23.0, fat=2)
    s.word("FOR HOME OR OFFICE USE", SANS, 2.2, 3.1, 1.75, WHITE, 34.6, fat=2)
    s.word("SN :", SANS, 48.4, 20.9, 1.7, WHITE, 4.2, fat=2)
    s.rect(53.5, 20.0, 90.0, 23.5, 0, (*WHITE, 255))
    for i, (t, w) in enumerate((("COMPLIES WITH PART 68,FCC RULES", 41.8), ("FCC REG. No. : 5JWJPN-32338-DT-E", 38.8), ("RINGER EQUIVALENCE : 0.3B", 32.2), ("REQUIRED CONNECTOR : USOC RJ11C", 43.4))):
        s.word(t, SANS, 48.4, 17.4 - 2.42 * i, 1.65, WHITE, w, fat=2)
    # the recognized component mark: a reversed R and a U, leaning
    s.word("U", BOLD, 60.7, 4.5, 3.9, WHITE, 4.0)
    s.poly([(59.2, 4.5), (60.3, 4.5), (60.7, 8.4), (59.6, 8.4)], (*WHITE, 255))
    s.arc(58.7, 7.3, 1.05, 90, 270, 0.75, (*WHITE, 255))
    s.line([(58.7, 8.0), (60.0, 8.0)], 0.75, (*WHITE, 255))
    s.line([(58.7, 6.3), (59.8, 6.3), (58.0, 4.75)], 0.75, (*WHITE, 255))
    s.arc(56.0, 4.9, 0.8, 0, 360, 0.16, (*WHITE, 255))
    s.word("R", SANS, 56.0, 4.9, 0.8, WHITE, middle=True)
    s.word("E171479", SANS, 57.6, 2.5, 1.05, WHITE, 5.8, fat=2)
    s.word("General Magic Inc.", SANS, 70.8, 5.8, 1.7, WHITE, 20.9, fat=2)
    s.word("MADE IN JAPAN", SANS, 74.0, 3.1, 1.7, WHITE, 17.8, fat=2)
    return s.done()


def moulded(w, h, draw, ppm=24):
    """Raised or sunk marks of the mould: a dark line with a light one beside it, see-through."""
    s = Sheet(0, 0, w, h, ppm)
    for d, ink in ((0.1, (34, 34, 33)), (0.0, (104, 105, 101))):
        draw(s, d, ink)
    return s.done()


def battery(name):
    def draw(s, d, ink):
        s.word(name, NARROW, 0.7 + d, 0.75 - d, 2.4, ink, 8.2 if name == "MAIN" else 9.6, fat=3)
        s.rect(0.25 + d, 0.2 - d, 9.3 + d if name == "MAIN" else 10.7 + d, 3.7 - d, 0.1, None, (*ink, 255), 0.14)

    return moulded(11, 4, draw)


def lock():
    def draw(s, d, ink):
        s.rect(0.2 + d, 0.3 - d, 16.6 + d, 13.9 - d, 0.8, None, (*ink, 255), 0.14)
        for t, x, y, w in (("BACKUP BATTERY", 2.0, 10.3, 14.0), ("LOCK", 2.6, 6.4, 5.4), ("MAIN BATTERY", 2.0, 2.4, 12.6)):
            s.word(t, NARROW, x + d, y - d, 1.9, ink, w, fat=3)
        for y0, y1 in ((11.6, 12.2), (7.3, 7.3), (3.0, 2.4)):
            s.line([(0.4 + d, y1 - d), (1.6 + d, y0 - d)], 0.16, (*ink, 255))

    return moulded(17, 14.2, draw)


def handset():
    """Relief on the door of the telephone jack: a handset beside a line, an arrow."""

    def draw(s, d, ink):
        k = (*ink, 255)
        s.line([(1.4 + d, 1.4 - d), (1.4 + d, 9.6 - d), (12.6 + d, 9.6 - d)][:2], 0.2, k)
        s.line([(1.4 + d, 1.4 - d), (11.4 + d, 1.4 - d)], 0.2, k)
        s.line(curve([(7.6 + d, 9.6 - d), (9.2 + d, 9.0 - d), (8.6 + d, 7.4 - d), (8.3 + d, 5.0 - d), (9.0 + d, 3.0 - d), (10.2 + d, 2.0 - d)]), 0.2, k)
        s.line([(3.4 + d, 6.0 - d), (2.5 + d, 5.4 - d), (3.4 + d, 4.8 - d)], 0.18, k)

    return moulded(13, 10.4, draw)


def reset():
    return moulded(9.4, 3.6, lambda s, d, ink: (s.rect(0.2 + d, 0.3 - d, 9.0 + d, 3.3 - d, 0, None, (*ink, 255), 0.14), s.word("RESET", NARROW, 0.9 + d, 0.8 - d, 2.0, ink, 7.4, fat=4)))


def arrows():
    """Outline of a grip with an arrow over two bars, on both battery doors."""

    def draw(s, d, ink):
        k = (*ink, 255)
        s.rect(0.3 + d, 0.3 - d, 14.6 + d, 13.1 - d, 0.6, None, k, 0.14)
        s.line([(1.9 + d, 7.4 - d), (7.4 + d, 11.6 - d), (13.0 + d, 7.4 - d)], 0.14, k)

    return moulded(15, 13.4, draw)


def chevron():
    def draw(s, d, ink):
        k = (*ink, 255)
        s.rect(0.3 + d, 0.3 - d, 12.3 + d, 12.9 - d, 0.2, None, k, 0.16)
        s.line([(1.9 + d, 9.8 - d), (1.9 + d, 7.6 - d), (6.3 + d, 4.0 - d), (10.7 + d, 7.6 - d), (10.7 + d, 9.8 - d)], 0.16, k)

    return moulded(12.6, 13.2, draw)


def cavity():
    """Round mark of the mould on the plain panel."""
    return moulded(4, 4, lambda s, d, ink: (s.arc(2 + d, 2 - d, 1.7, 0, 360, 0.16, (*ink, 255)), s.word("G", NARROW, 2 + d, 2 - d, 1.4, ink, middle=True)))


def artwork(a):
    logo = Sheet(0, 0, 8.8, 10.4, 40)
    rabbit(logo, 0.3, 0.25, 9.9, (*TEAL, 255), 0.34)
    pics = {
        "rabbit": logo.done(), "rover": cover_name(), "label": label(), "slots": slots(), "lock": lock(), "handset": handset(), "reset": reset(), "arrows": arrows(), "chevron": chevron(), "cavity": cavity(),
        "main": battery("MAIN"), "backup": battery("BACKUP"),
        "option": words(10, 2.6, ("OPTION", 0.2, 0.25, 2.0, 9.6)), "mic": words(5, 2.6, ("MIC", 0.2, 0.25, 2.0, 4.6)),
        "contrast": words(14, 2.6, ("CONTRAST", 0.3, 0.25, 2.0, 13.3)), "power": words(9.6, 2.6, ("POWER", 0.3, 0.25, 2.0, 9.0)),
        "backlight": words(19, 7, ("BACK LIGHT", 1.0, 4.45, 2.05, 17.2), ("ON", 2.4, 0.35, 2.05, 4.5), ("OFF", 11.9, 0.35, 2.05, 5.9)),
        "tel": words(12, 2.6, ("TEL LINE", 0.4, 0.25, 2.05, 11.0)), "phones": words(12, 2.6, ("PHONES", 0.4, 0.25, 2.05, 11.0)),
        "dc": words(10, 2.6, ("DC 12V", 0.4, 0.25, 2.05, 9.2)),
        "bus": words(13, 3.2, ("Magic Bus", 0.3, 0.75, 2.1, 12.3)),
    }  # fmt: skip
    at = art.Atlas(2304, 1536)
    out = {"swatch": {}}
    for n, c in SWATCH.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/datarover_decals.png")
    return out


def ring(n, r=1.0):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
