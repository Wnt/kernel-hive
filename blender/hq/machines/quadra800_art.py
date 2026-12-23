"""Artwork of the Macintosh Quadra 800 itself: badge, rating label, pictograms, socket faces. Drawn, not photographed."""

import math

import art
import ports
from apple_art import rainbow
from machines import quadra800_word as wd
from machines.quadra800_marks import INK, NARROW, NBOLD, SERIF, Label, din_face, icon, pressed, slots, vivid, words

BADGE = (47, 53, 70)
PORT_ICONS = ("power", "video", "scsi", "ether", "printer", "modem", "adb", "speaker", "mic")


def outline(glyphs, k, squeeze=1.0, ink=BADGE):
    """Traced lettering at k pixels a mm: (picture, width mm, height mm)."""
    pts = [q for _h, p in glyphs for q in p]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    ss, u = 4, 30 / squeeze
    w, h = (x1 - x0) / u, (y1 - y0) / u
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for hole, p in glyphs:
        d.polygon([((x - x0) / u * k * ss, (y - y0) / u * k * ss) for x, y in p], fill=0 if hole else 255)
    a = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (*ink, 0))
    out.putalpha(a)
    return out


def rating():
    """117.5 x 47.5 mm."""
    a = Label(117.5, 47.5, 9, (206, 206, 203), (52, 55, 68))
    a.apple(5.4, 5.0, 6.2)
    a.lines(5.6, 16.0, 3.0, 1.75, (("Apple Computer, Inc.", 21.5), ("Cupertino, California", 20.3)), SERIF)
    a.lines(5.6, 22.8, 2.75, 1.65, (("Assembled in U.S.A.", 19.5), ("Model Number: M1206", 23)))
    a.lines(5.6, 31.0, 2.5, 1.65, (("100-240V~", 12.5), ("50-60 Hz, 9A", 13.2)))
    a.lines(5.6, 39.2, 1.95, 1.15, (("\u00a9 1993 Apple Computer, Inc. Apple", 25), ("and the Apple logo are trademarks", 24.6), ("of Apple Computer, Inc., registered", 24.8), ("in the U.S.A. and other countries.", 23)))
    a.rule(32.6, 14.4, 32.6, 45.2)
    a.box(35.2, 14.6, 54, 18.6)
    a.text(36.2, 17.6, "FCC ID: BCGM1206", 1.75, 16.8, NBOLD)
    a.lines(35.2, 21.6, 2.15, 1.35, (("This device complies with Part 15 of the FCC Rules.", 39), ("Operation is subject to the following two conditions:", 40.5), ("(1) this device may not cause harmful interference, and", 42.5),
                                    ("(2) this device must accept any interference received,", 41), ("including interference that may cause undesired operation.", 44.5)))  # fmt: skip
    a.text(35.2, 33.4, "This product meets the requirements of EN 60 950 for a Class I device.", 1.35, 44)
    a.lines(35.2, 38.4, 2.15, 1.35, (("Om apparaten kopplas till ett utbrett ledningsn\u00e4t, skall den", 44.5), ("anslutas till jordat n\u00e4tuttag.", 21)))
    a.text(35.2, 44.2, "Laite on liitett\u00e4v\u00e4 suojakosketinpistorasiaan.", 1.35, 34)
    a.rule(81.6, 14.4, 81.6, 45.2)
    for x, y, r, s, h in ((86.4, 17.6, 2.9, "UL", 2.4), (105.4, 17.8, 2.6, "N", 3), (112, 17.8, 2.6, "S", 3), (86.2, 25.8, 2.6, "SA", 2.0), (94.8, 25.4, 2.6, "FI", 2.4), (111.8, 25.6, 2.6, "D", 3)):
        a.round_mark(x, y, r, s, h)
    a.lines(90.2, 16.0, 1.9, 1.15, (("LISTED", 5), ("UL 1950", 5.6), ("Info. Tech. Equip.", 11)))
    a.box(100, 24, 106.2, 27.6)
    a.text(101, 26.7, "VDE", 1.7, 4.2)
    a.box(83, 30.6, 91, 37)
    a.text(84, 33.4, "ERG", 1.9, 6, "Nimbus Sans:bold")
    a.text(84, 36.0, "T\u00dcV Rheinl.", 0.9, 6)
    a.d.ellipse([v * a.k for v in (92.4, 30.2, 99.8, 37.6)], outline=a.ink, width=round(0.7 * a.k))
    a.text(93.7, 35.4, "GS", 3.0, 4.9, "Nimbus Sans:bold")
    a.text(104.2, 45.4, "825-1841-A", 1.5, 10)
    return a.done()


def mains_mark():
    """100-240V over ~3A, moulded."""

    def draw(d, q):
        words(d, q, 7, 2.4, "100-240V", 1.9, w=12.6)
        words(d, q, 7, 5.6, "~ 3A", 1.9, w=6.6)

    return pressed(draw, 14, 6.4, 18, 0.1)


def aaui():
    """Ethernet socket, 17 x 5.4 mm: a tongue with seven contacts on each side."""
    s = [(0, 0, 15.6, 4.0, (9, 9, 10)), (0, 0, 14.4, 1.2, (40, 40, 43))]
    s += [((i - 3) * 1.27 * 1.45, z, 0.6, 0.9, (150, 128, 74)) for i in range(7) for z in (1.0, -1.0)]
    return ports.face_art(17, 5.4, slots=s).convert("RGBA")


def cd_face():
    """Dust door of the AppleCD 300i behind its slot, 140 x 12 mm: nearly the colour of the case, a grip at each end, a small emblem."""
    k = 8
    im = art.Image.new("RGB", (140 * k, 12 * k), (176, 174, 162))
    d = art.ImageDraw.Draw(im)

    def r(x0, y0, x1, y1, c, w=0):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=None if w else c, outline=c, width=w or 1)

    for x0, x1 in ((5, 13.6), (126.4, 135)):
        r(x0, 2.4, x1, 8.4, (196, 194, 183))
        r(x0, 8.0, x1, 8.5, (140, 138, 128))
    r(65.4, 2.8, 72.4, 7.4, (142, 140, 131), 3)
    r(66.6, 5.6, 71.2, 6.4, (142, 140, 131))
    r(0, 0, 140, 1.0, (112, 110, 102))
    return im.convert("RGBA")


def wheel(size, spokes, hub, case=(196, 193, 184), deep=(112, 109, 101), corner=None):
    """Underside of a foot, or the round vent in the floor: rim, spokes and hub over a hollow."""
    k = 4 if size > 40 else 8
    n = round(size * k)
    im = art.Image.new("RGBA", (n * 2, n * 2), (*(corner or case), 255 if corner else 0))
    d, c = art.ImageDraw.Draw(im), n

    def disc(r, col):
        d.ellipse([c - r * 2 * k, c - r * 2 * k, c + r * 2 * k, c + r * 2 * k], fill=(*col, 255))

    disc(size / 2, case)
    disc(size / 2 - (3.2 if hub else 0.6), deep)
    for i in range(spokes):
        t = math.pi * i / spokes
        a, b = math.cos(t) * (size / 2 - 1) * 2 * k, math.sin(t) * (size / 2 - 1) * 2 * k
        d.line([c - a, c - b, c + a, c + b], fill=(*case, 255), width=round(2.2 * 2 * k))
    if hub:
        disc(hub, case)
        disc(hub - 2.2, (150, 144, 130))
    return im.resize((n, n), art.Image.LANCZOS)


def psu_grille(k=4):
    """What the rear grille shows of the power supply's slotted sheet, with the edge of the chassis wall beside it."""
    from machines import quadra800_labels as labels
    from machines.quadra800_inart import SHEET, slots as sheet
    from machines.quadra800_rear import GR

    left, top, foot = GR[1] + 2, GR[3] + 2, GR[2] + 5 * (GR[3] - GR[2] + 2.5) / 18 - 3
    im = art.Image.new("RGB", (round((left - GR[0] + 2) * k), round((top - foot) * k)), (18, 18, 19))
    d = art.ImageDraw.Draw(im)
    d.rectangle(((left - 49) * k, 0, (left - 46.5) * k, im.height), fill=(191, 192, 190))
    im.paste(sheet(k), (round((left - 45.4) * k), round((top - 122.6 - SHEET[1]) * k)))
    tag = labels.socket(12).resize((12 * k, 26 * k), art.Image.LANCZOS)
    im.paste(tag, (round((left - 45.4 + 116.4 - 6) * k), round((top - 164.6 - 13) * k)))
    d.rectangle(((left + 78) * k, 0, (left + 86.6) * k, im.height), fill=(191, 192, 190))
    return im.convert("RGBA")


SWATCH = {"black": "#19191b", "void": "#060606", "gold": "#b8a06a", "gap": "#3a3833", "drive": "#26262a", "led": "#6fd93a", "white": "#e2e0d9",
          "cable": "#b3b2ac", "cord": "#a9a8a3", "ledoff": "#3c4030", "foot": "#a8a59d", "button": "#cfccc3", "sheet": "#a7a9ab", "wheel": "#d5d2c8",
          "ball": "#6d6e70", "pad": "#d3cfbe", "mains": "#1b1b1c", "iec": "#dcdcd8", "iecfloor": "#c9c9c5", "back": "#c2beb3", "pad2": "#77746c"}  # fmt: skip


def prints(put):
    put("apple", vivid(rainbow(320)))
    put("word1", outline(wd.MACINTOSH, 26))
    put("word2", outline(wd.QUADRA_800, 26, 0.928))
    for n in PORT_ICONS:
        put("q_" + n, icon(n, 4.8, 0.42))
    put("q_wave", icon("wave", 7, 0.5))
    put("q_chain", icon("chain", 6, 0.42))
    put("q_left", icon("left", 2.4, 0.26, 24))
    put("q_ring", icon("ring", 2.4, 0.26, 24))
    put("q_mains", mains_mark())
    put("psugrille", psu_grille())
    put("rating", rating())
    put("din8", din_face(8))
    put("din4", din_face(4))
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)).convert("RGBA"))
    put("db15", ports.face_art(25.6, 8.7, ports.rows(15)).convert("RGBA"))
    put("aaui", aaui())
    put("cdface", cd_face())
    put("footface", wheel(68, 4, 10))
    put("floorvent", wheel(20, 2, 0, deep=(24, 23, 22)))


__all__ = ["INK", "NARROW", "SWATCH", "outline", "prints", "slots"]
