"""Artwork of the Power Macintosh 9500/132: badge plate, PowerPC mark, rating label, pictograms, socket faces. Drawn, not photographed.
What the Quadra 800 has in the same form (socket faces, port pictograms, underside of the feet) comes from its artwork."""

import math

import art
import ports
from apple_art import rainbow
from machines.pm9500 import word as wd
from machines.quadra800 import art as q800
from machines.quadra800.marks import din_face, icon, Label, pressed, SERIF, vivid

PLATE = (47.4, 16.6)  # picture of the badge plate, a little larger than its opening
OPEN = (46.2, 13.8, 15.4)  # opening: width, height at the ends and in the middle
SILVER, LETTERS = (207, 207, 213), (60, 62, 76)
SWATCH = q800.SWATCH | {
    "traylip": "#cfcbbf",
    "tray": "#a9aaac",
    "coupler": "#37373b",
    "well": "#1b1b1d",
    "zinc": "#aba69d",
    "button": "#cdc9bb",
}


def badge(k=26):
    """The silver-blue plate with both lines."""
    ss = 3
    im = art.Image.new("RGB", (round(PLATE[0] * k) * ss, round(PLATE[1] * k) * ss), SILVER)
    d = art.ImageDraw.Draw(im)
    u, x0, y0 = k * ss / 30, (PLATE[0] - OPEN[0]) / 2 * k * ss, 0.5 * k * ss
    for line, dx in ((wd.LINE1, 7), (wd.LINE2, 7)):  # both lines stand in the middle of the plate
        for hole, pts in line:
            d.polygon([(x0 + (x + dx) * u, y0 + y * u) for x, y in pts], fill=SILVER if hole else LETTERS)
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS).convert("RGBA")


def powerpc(k=24):
    """The PowerPC word mark, 30 mm wide."""
    ss, u = 4, 30.0 / wd.LONG
    w, h = 31.0, 6.6
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    q = u * k * ss

    def at(x, y):
        return (0.4 / u + x + (100 - y) * wd.LEAN) * q, (0.4 / u + y) * q

    for wide, pts in wd.POWERPC:
        for (xa, ya), (xb, yb) in zip(
            pts, pts[1:], strict=False
        ):  # each stretch is a slab in the upright form, then leant
            n = math.hypot(xb - xa, yb - ya)
            nx, ny = (yb - ya) / n * wide / 2, -(xb - xa) / n * wide / 2
            d.polygon(
                [at(xa + nx, ya + ny), at(xb + nx, yb + ny), at(xb - nx, yb - ny), at(xa - nx, ya - ny)], fill=255
            )
        for x, y in pts if pts[0] == pts[-1] else pts[1:-1]:
            ring = [
                (x + wide / 2 * math.cos(math.pi * i / 8), y + wide / 2 * math.sin(math.pi * i / 8)) for i in range(16)
            ]
            d.polygon([at(*p) for p in ring], fill=255)
    a = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (58, 56, 66, 0))
    out.putalpha(a)
    return out


def inlay(n=300):
    """The rainbow apple as an inlay sunk in the plastic: a dark edge on its upper left, a light one on its lower right."""
    from PIL import ImageFilter

    apple = vivid(rainbow(n))
    size, off = n + 28, 7
    mask = art.Image.new("L", (size, size), 0)
    mask.paste(apple.getchannel("A"), (14, 14))
    fat = mask.filter(ImageFilter.MaxFilter(7))
    out = art.Image.new("RGBA", (size, size), (120, 118, 108, 0))
    for ink, shift, a in (((250, 249, 243), off, 210), ((62, 58, 52), -off // 2, 220)):
        edge = art.Image.new("L", (size, size), 0)
        edge.paste(fat, (shift, shift))
        lay = art.Image.new("RGBA", (size, size), (*ink, 0))
        lay.putalpha(edge.filter(ImageFilter.GaussianBlur(1.5)).point(lambda v, a=a: v * a // 255))
        out = art.Image.alpha_composite(out, lay)
    out.alpha_composite(apple, (14, 14))
    return out


def rating():
    """Rating label, 116 x 46 mm, after the studio photo of the rear. What cannot be read there (model number, FCC number, the end of the
    line on the supply, part number) is left as grey bars; the approval mark at the upper right is only sketched."""
    a = Label(116, 46, 10, (222, 220, 222), (62, 62, 72))
    k, faint = a.k, (140, 140, 148)

    def bar(x, y, w, h):
        a.d.rectangle([v * k for v in (x, y - h, x + w, y)], fill=faint)

    a.apple(6.2, 5.0, 6.2)
    a.lines(6.2, 16.0, 2.8, 1.75, (("Apple Computer, Inc.", 20.6), ("Cupertino, California", 19.8)), SERIF)
    a.text(6.2, 22.4, "Assembled in U.S.A.", 1.7, 19.2)
    a.text(6.2, 25.1, "Model Number:", 1.7, 14.4)
    bar(21.6, 25.1, 6.8, 1.6)
    a.lines(6.2, 30.0, 2.5, 1.7, (("100-240V~", 11.4), ("50-60 Hz", 8.8)))
    bar(16, 32.5, 3, 1.6)
    rows = (
        ("\u00a9 1995 Apple Computer, Inc. All", 22),
        ("rights reserved. Apple and the", 20.2),
        ("Apple logo are trademarks of Apple", 23.8),
        ("Computer, Inc., registered in the", 22),
        ("U.S.A. and other countries.", 17.8),
    )
    a.lines(6.0, 36.4, 1.95, 1.2, rows)
    a.rule(31.6, 14.2, 31.6, 46)
    a.box(32.8, 13.6, 51.6, 17.4)
    a.text(33.8, 16.2, "FCC ID:", 1.6, 6.2)
    bar(40.6, 16.2, 9.4, 1.5)
    rows = (("This device complies with Part 15 of the FCC Rules. Operation", 58.6), ("is subject to the following two conditions: (1) this device may", 58), ("not cause harmful interference, and (2) this device must", 53.8),
            ("accept any interference received, including interference that", 56.2), ("may cause undesired operation.", 29.6))  # fmt: skip
    a.lines(33.0, 20.4, 2.4, 1.7, rows)
    a.lines(
        33.0,
        33.4,
        2.3,
        1.7,
        (
            ("This product complies with the requirements of European", 54.4),
            ("Directives 73/23/EEC and 89/336/EEC.", 35.6),
        ),
    )
    a.text(33.0, 39.2, "Apparaten skall anslutas till jordat n\u00e4tuttag.", 1.7, 40.4)
    a.text(33.0, 42.6, "Complies with the Canadian ICES-003 Class B specifications.", 1.7, 57)
    a.rule(93.2, 14.2, 93.2, 46)
    a.d.arc([v * k for v in (95.0, 15.0, 100.8, 20.8)], 50, 310, fill=a.ink, width=round(0.75 * k))
    a.text(96.6, 19.0, "SA", 2.2, 3.6)
    bar(95.4, 22.9, 5.4, 0.7)
    a.box(94.6, 25.4, 102.2, 31.0, 0.45)
    a.box(95.6, 26.4, 101.2, 30.0, 0.25)
    for x in (94.6, 98.0):  # the CE mark: two arcs, the second with a bar
        a.d.arc([v * k for v in (x, 33.2, x + 5, 38.2)], 100, 260, fill=a.ink, width=round(0.85 * k))
    a.d.rectangle([v * k for v in (98.3, 35.3, 100.4, 36.1)], fill=a.ink)
    bar(103.0, 44.4, 9.4, 1.2)
    return a.done()


def eject(k=24):
    """Triangle over a bar, sunk in the plastic."""

    def draw(d, q):
        d.polygon([(2.6 * q, 0.6 * q), (4.6 * q, 2.6 * q), (0.6 * q, 2.6 * q)], outline=255, width=round(0.35 * q))
        d.rectangle([0.6 * q, 3.2 * q, 4.6 * q, 3.7 * q], fill=255)

    return pressed(draw, 5.2, 4.3, k)


def adb_mark(k=18):
    """The desktop bus: a stem with a fork, between two hooks."""

    def draw(d, q):
        for way in (
            ((2.3, 2.4), (3.0, 3.1), (3.7, 2.4)),
            ((3.0, 3.1), (3.0, 5.2)),
            ((0.5, 3.4), (1.3, 2.7), (1.6, 1.0)),
            ((4.3, 3.0), (4.9, 2.5), (5.3, 1.0)),
        ):
            d.line([(x * q, y * q) for x, y in way], fill=255, width=round(0.45 * q), joint="curve")
        for x, y in ((1.6, 1.0), (5.3, 1.0), (0.6, 3.4)):
            d.ellipse([(x - 0.4) * q, (y - 0.4) * q, (x + 0.4) * q, (y + 0.4) * q], fill=255)

    return pressed(draw, 6, 6, k)


def lock_mark(k=18):
    """Two links of a chain, one above the other, beside the slot for a security lock."""

    def draw(d, q):
        for y in (0.6, 3.6):
            d.rounded_rectangle([1.9 * q, y * q, 4.1 * q, (y + 2.4) * q], 1.0 * q, outline=255, width=round(0.42 * q))
        d.line([(3 * q, 2.4 * q), (3 * q, 4.2 * q)], fill=255, width=round(0.42 * q))

    return pressed(draw, 6, 6.6, k)


def grille_back(k=4):
    """What the rear grille lets one see: the dark of the power supply behind upright strips of bright sheet. 132 x 110 mm."""
    im = art.Image.new("RGB", (132 * k, 110 * k), (15, 15, 17))
    d = art.ImageDraw.Draw(im)
    for r in range(15):  # rungs of the slotted sheet, half hidden by the bars
        d.rectangle([0, (r * 7.75 + 6.4) * k, 132 * k, (r * 7.75 + 8.4) * k], fill=(58, 58, 60))
    for x in (28.6, 58.4, 86.8, 115.4):
        d.rectangle([(x - 2.1) * k, 0, (x + 2.1) * k, 110 * k], fill=(112, 112, 112))
    d.rectangle([0, 0, 10.6 * k, 110 * k], fill=(84, 84, 84))
    return im.convert("RGBA")


def power_mark(k=26):
    """The upright stroke on the power button."""
    return pressed(
        lambda d, q: d.rounded_rectangle([0.55 * q, 0.4 * q, 1.05 * q, 4.2 * q], 0.24 * q, fill=255), 1.6, 4.6, k, 0.1
    )


def prints(put):
    put("badge", badge())
    put("powerpc", powerpc())
    put("apple", inlay())
    put("rating", rating())
    put("ejectmark", eject())
    put("adbmark", adb_mark())
    put("lockmark", lock_mark())
    put("powermark", power_mark())
    put("grilleback", grille_back())
    for n in ("video", "scsi", "ether", "printer", "modem", "speaker", "mic"):
        put("q_" + n, icon(n, 4.8, 0.42))
    put("q_wave", icon("wave", 7, 0.5))
    put("q_mains", q800.mains_mark())
    put("din8", din_face(8))
    put("din4", din_face(4))
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)).convert("RGBA"))
    put("db15", ports.face_art(25.6, 8.7, ports.rows(15)).convert("RGBA"))
    put("aaui", q800.aaui())
    put("footface", q800.wheel(68, 4, 10))
    put("floorvent", q800.wheel(20, 2, 0, deep=(24, 23, 22)))


__all__ = ["OPEN", "PLATE", "SWATCH", "prints"]
