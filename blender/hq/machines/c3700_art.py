"""Printed matter of the hp workstation c3700 set. Everything is drawn; nothing is a photo. `print` is the opaque sheet: blue sign
strips, labels, connector faces and the plain colours; `decals` is see-through ink. Serial numbers, the network address and the
seller's marks on the photographed machine are left out. Sources: c3700.sources.md.
"""

import art
import keyboard as kb
import ports as pt
from hp_art import KBTAG, TOPCUT, enhanced_keys, hp_logo
from machines import c3700_layout as lay
from machines.dc5800_labels import bars
from machines.dl380g9_art import canvas, done, hp_mark, write
from machines.ibm5160_open_art import pack

SANS, BOLD, COND = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow:bold"
FUTURA, FUTB = "Futura:medium", "Futura:bold"
BLUE, SIGN = (124, 146, 192), (30, 36, 62)
GREEN = (34, 158, 104)
PALE = (232, 233, 228)
SWATCH = {
    "dark": (16, 16, 18), "black": (27, 27, 30), "gold": (184, 150, 82), "bronze": (200, 176, 140), "torxgold": (196, 158, 92), "clip": (226, 226, 214), "cardblue": (38, 78, 170), "toc": (46, 110, 200), "keylens": (51, 51, 46),
    "blade": (36, 36, 39), "fanframe": (28, 28, 31), "lcdoff": (62, 72, 36), "cdoff": (112, 116, 60), "lanoff": (40, 74, 52), "steelgrey": (150, 150, 146), "white": (220, 208, 192), "cdblank": (180, 167, 147), "cover": (194, 203, 208), "wheel": (164, 156, 134), "cable": (165, 164, 158),
    "tray": (34, 34, 37), "vcable": (60, 60, 64), "rimblue": (70, 82, 122), "lcdrim": (168, 180, 206), "signblue": BLUE,
}  # fmt: skip


def trapezoid(d, p, x0, x1, z0, z1, slope, w):
    """Outline of a D connector standing on end, its wide side to the right."""
    d.line(
        [p(x0, z1 - slope), p(x1, z1), p(x1, z0), p(x0, z0 + slope), p(x0, z1 - slope), p(x1, z1)],
        fill=(*SIGN, 255),
        width=w,
        joint="curve",
    )


def signs(k=7.4):
    """Blue strip beside the connectors, seen from the rear: x grows to the left. 13.6 x 268 mm, redrawn after the handbook's figure."""
    x1, x0 = lay.SIGNS[1], lay.SIGNS[0]
    z0, z1 = lay.SIGNS[2], lay.SIGNS[3]
    im, d, s = canvas(x1 - x0, z1 - z0, BLUE, k)
    ink = (*SIGN, 255)

    def p(x, z):
        return (x1 - x) * s, (z1 - z) * s

    def t(x, z, q, mm, spec=COND, squeeze=0.92, col=SIGN):
        write(im, q, *p(x, z), mm * s * 1.36, col, spec, "mm", squeeze)

    def arcs(x, z, r, a, b):
        (u, v) = p(x, z)
        for q in r:
            d.arc((u - q * s, v - q * s, u + q * s, v + q * s), a, b, fill=ink, width=round(0.55 * s))

    def arrow(xa, xb, z):
        d.line([p(xa, z), p(xb, z)], fill=ink, width=round(0.6 * s))
        w = 1.4 if xb > xa else -1.4
        d.polygon([p(xb, z), p(xb - w, z + 1.0), p(xb - w, z - 1.0)], fill=ink)

    w = round(0.5 * s)
    for q, a, b in (("2", 110.4, 106.0), ("1", 103.0, 99.0)):
        trapezoid(d, p, a, b, 265.6, 276.8, 1.2, w)
        t((a + b) / 2, 271.2, q, 3.0)
    t(105.0, 262.6, "SERIAL", 2.9)
    # the trident
    d.line([p(110.4, 247.0), p(100.0, 247.0)], fill=ink, width=w)
    d.polygon([p(111.4, 247.0), p(108.8, 248.2), p(108.8, 245.8)], fill=ink)
    u, v = p(99.8, 247.0)
    d.ellipse((u - 1.1 * s, v - 1.1 * s, u + 1.1 * s, v + 1.1 * s), fill=ink)
    d.line([p(101.6, 247.0), p(103.8, 249.2), p(107.6, 249.2)], fill=ink, width=w, joint="curve")
    d.line([p(103.0, 247.0), p(104.6, 245.0), p(105.6, 245.0)], fill=ink, width=w, joint="curve")
    d.rectangle((*p(109.0, 249.9), *p(107.6, 248.5)), fill=ink)
    u, v = p(106.0, 245.0)
    d.ellipse((u - 0.8 * s, v - 0.8 * s, u + 0.8 * s, v + 0.8 * s), fill=ink)
    t(104.8, 240.9, "USB", 3.1)
    t(104.8, 230.1, "TOC", 3.1)
    d.line([p(110.8, 216.0), p(99.6, 216.0)], fill=ink, width=w)
    for x, b in ((108.2, 2.0), (101.8, 2.0), (105.0, -2.0)):
        d.line([p(x, 216.0), p(x, 216.0 + b)], fill=ink, width=w)
        u, v = p(x, 216.0 + b)
        d.ellipse((u - 0.8 * s, v - 0.8 * s, u + 0.8 * s, v + 0.8 * s), fill=ink)
    t(105.0, 209.6, "LAN TP", 2.9)
    t(105.6, 204.6, "10/100", 2.9)
    trapezoid(d, p, 107.6, 102.0, 153.0, 191.6, 1.0, w)
    for i in (0, 1):
        d.polygon(
            [
                p(107.0 - 1.9 * i, 184.4),
                p(105.4 - 1.9 * i, 184.4),
                p(104.6 - 1.9 * i, 189.4),
                p(106.2 - 1.9 * i, 189.4),
            ],
            fill=ink,
        )
    for i, c in enumerate("PARALLEL"):
        t(104.8, 180.8 - 3.55 * i, c, 2.3)
    for z, way in ((135.2, 1), (122.4, -1)):  # sound going in, sound coming out
        arcs(105.0, z + 0.6, (1.2, 2.3, 3.4), 225, 315)
        arcs(105.0, z - 0.6, (1.2, 2.3, 3.4), 45, 135)
        arrow(*((99.4, 103.6) if way > 0 else (103.4, 99.0)), z)
    d.rounded_rectangle((*p(106.3, 112.6), *p(103.7, 107.0)), 1.3 * s, outline=ink, width=w)
    d.line([p(105.0, 107.0), p(105.0, 104.8)], fill=ink, width=w)
    u, v = p(105.0, 97.4)
    d.arc((u - 3.6 * s, v - 3.6 * s, u + 3.6 * s, v + 3.6 * s), 180, 360, fill=ink, width=w)
    for x in (108.4, 101.6):
        d.line([p(x, 97.4), p(x, 92.0)], fill=ink, width=round(0.9 * s))
    # green note on the kinds of SCSI: three lines, not legible on the photo
    d.rectangle((*p(112.2, 90.8), *p(98.6, 79.6)), fill=(*GREEN, 255))
    for i in range(3):
        d.line([p(110.6 - 1.2 * (i == 2), 87.8 - 2.6 * i), p(100.4, 87.8 - 2.6 * i)], fill=ink, width=w)
    for x, z0_, z1_, name, fill in ((111.6, 28.6, 75.2, "LVD SCSI", GREEN), (104.4, 40.4, 76.4, "NSE SCSI", None)):
        pts = [p(x, z1_ - 1.2), p(x - 5.4, z1_), p(x - 5.4, z0_), p(x, z0_ + 1.2)]
        if fill:
            d.polygon(pts, fill=(*fill, 255))
        d.line([*pts, pts[0]], fill=ink, width=w, joint="curve")
        u, v = p(x - 2.7, z1_ - 4.6)
        r = 2.2 * s
        d.polygon([(u, v - r), (u + r, v), (u, v + r), (u - r, v)], fill=ink)
        d.ellipse((u - 0.35 * r, v - 0.35 * r, u + 0.35 * r, v + 0.35 * r), fill=(*(fill or BLUE), 255))
        step = (z1_ - z0_ - 11.5) / len(name)
        for i, c in enumerate(name):
            t(x - 2.7, z1_ - 9.6 - step * i, c, 2.2)
    return done(im)


def locksign(k=9):
    """Blue strip about locking the cover: the text runs down. 166 x 14.4 mm, to be turned by a quarter."""
    w, h = lay.LOCKSIGN[3] - lay.LOCKSIGN[2], lay.LOCKSIGN[1] - lay.LOCKSIGN[0]
    im, d, s = canvas(w, h, BLUE, k)
    ink = (*SIGN, 255)
    d.arc((2.6 * s, 3.8 * s, 9.8 * s, 11.0 * s), 90, 270, fill=ink, width=round(1.3 * s))
    for y in (4.45, 10.35):
        d.line((6.2 * s, y * s, 9.0 * s, y * s), fill=ink, width=round(1.3 * s))
    for i in range(4):
        d.rectangle(((9.6 + 2.2 * i) * s, 2.6 * s, (11.2 + 2.2 * i) * s, 12.2 * s), fill=ink)
    write(im, "To Lock Cover:", 21.4 * s, 4.9 * s, 3.3 * s, SIGN, BOLD, "lm")
    write(im, "Push Pin, Attach Lock", 21.4 * s, 9.4 * s, 3.3 * s, SIGN, BOLD, "lm")
    x = 79.0
    d.line(
        [(x * s, 7.2 * s), ((x + 9) * s, 2.4 * s), ((x + 9) * s, 12.0 * s), (x * s, 7.2 * s), ((x + 1) * s, 6.7 * s)],
        fill=ink,
        width=round(0.8 * s),
        joint="curve",
    )
    d.rectangle(((x + 3.4) * s, 6.7 * s, (x + 6.0) * s, 7.7 * s), fill=ink)
    d.ellipse(((x + 6.6) * s, 6.7 * s, (x + 7.6) * s, 7.7 * s), fill=ink)
    write(im, "CAUTION:  Cover must be installed", 91 * s, 4.9 * s, 3.3 * s, SIGN, BOLD, "lm")
    write(im, "for computer to operate!", 108 * s, 9.4 * s, 3.3 * s, SIGN, BOLD, "lm")
    return done(im).rotate(-90, expand=True)


def plate_label(k=13):
    """The three white labels in one: 146 x 28 mm. The serial number and the bar codes' meaning are left out."""
    im, d, s = canvas(146, 28, PALE, k)
    ink, pale = (40, 40, 42), (128, 130, 128)

    def t(x, y, q, mm, spec=SANS, col=ink, anchor="lm", squeeze=1.0):
        write(im, q, x * s, y * s, mm * s, col, spec, anchor, squeeze)

    for x in (51.6, 98.8):
        d.line((x * s, 0, x * s, 28 * s), fill=(196, 197, 192), width=round(0.3 * s))
    d.rectangle((2.6 * s, 2.0 * s, 37.0 * s, 7.0 * s), outline=ink, width=round(0.25 * s))
    for y, a, b, c in ((3.4, "AC INPUT", "8.0  A", "100-120V~"), (5.7, "50/60Hz", "3.5  A", "220-240V~")):
        t(4.0, y, a, 2.2, BOLD)
        t(16.4, y, b, 2.2)
        t(27.0, y, c, 2.2)
    d.rectangle((38.2 * s, 2.0 * s, 44.4 * s, 6.6 * s), outline=ink, width=round(0.3 * s))
    t(41.3, 3.7, "TÜV", 2.8, BOLD, anchor="mm")
    d.pieslice((45.4 * s, 2.0 * s, 50.2 * s, 6.8 * s), 20, 330, fill=ink)
    t(47.4, 4.4, "GS", 1.7, BOLD, PALE, "mm")
    w = round(0.7 * s)
    d.arc((2.6 * s, 8.6 * s, 7.8 * s, 13.8 * s), 90, 270, fill=ink, width=w)
    d.arc((7.0 * s, 8.6 * s, 12.2 * s, 13.8 * s), 90, 270, fill=ink, width=w)
    d.line((7.4 * s, 11.2 * s, 9.6 * s, 11.2 * s), fill=ink, width=w)
    d.rounded_rectangle((11.8 * s, 8.8 * s, 17.6 * s, 13.8 * s), 0.6 * s, outline=ink, width=round(0.5 * s))
    t(14.7, 11.3, "VCCI", 2.4, BOLD, anchor="mm", squeeze=0.8)
    d.arc((19.4 * s, 8.6 * s, 24.4 * s, 13.6 * s), 40, 320, fill=ink, width=round(1.0 * s))
    d.line([(21.0 * s, 11.0 * s), (21.9 * s, 12.0 * s), (23.8 * s, 9.6 * s)], fill=ink, width=round(0.6 * s))
    d.arc((26.4 * s, 8.6 * s, 32.0 * s, 13.6 * s), 0, 360, fill=ink, width=round(0.35 * s))
    t(29.0, 11.1, "PC", 2.6, BOLD, anchor="mm")
    d.rectangle((35.4 * s, 8.2 * s, 40.6 * s, 13.8 * s), outline=ink, width=round(0.35 * s))
    t(38.0, 11.0, "S", 4.0, SANS, anchor="mm")
    d.arc((43.4 * s, 8.4 * s, 48.0 * s, 13.0 * s), 0, 360, fill=ink, width=round(0.45 * s))
    t(45.7, 10.7, "UL", 2.2, BOLD, anchor="mm")
    t(45.7, 13.9, "LISTED", 1.1, anchor="mm")
    t(2.8, 16.2, "Regulatory Model:  A4986A", 1.9)
    t(2.8, 18.3, "Made in Singapore", 1.9)
    bars(d, 3 * s, 19.6 * s, 41 * s, 2.6 * s, "c3700-a", ink)
    t(2.8, 24.0, "SERIAL", 1.9)
    t(2.8, 26.0, "NUMBER", 1.9)
    t(34, 25.2, "A4986-84004  Rev B", 1.5)
    logo = hp_mark(round(5.2 * s), (52, 54, 58), PALE)
    d.rounded_rectangle((55.2 * s, 1.0 * s, 62.4 * s, 6.6 * s), 0.5 * s, fill=(52, 54, 58))
    logo = hp_mark(round(4.8 * s), PALE, (52, 54, 58))
    im.alpha_composite(logo, (round(56.4 * s), round(1.4 * s)))
    t(58.8, 8.0, "i n v e n t", 1.5, SANS, pale, "mm")
    t(70.2, 3.6, "hp", 2.9, FUTB, pale)
    t(74.4, 3.6, "workstation c3700", 2.9, FUTURA, pale, squeeze=0.92)
    bars(d, 54.4 * s, 18.6 * s, 25 * s, 3.4 * s, "c3700-b", (70, 72, 74))
    t(54.2, 24.6, "A6057B", 3.2)
    rows = ((2.4, 104, 140), (11.0, 101, 143), (13.2, 101, 139), (15.4, 101, 142), (17.6, 101, 138), (19.8, 101, 121))
    for y, a, b in rows:  # notices of the two radio authorities, not legible at this size
        d.line((a * s, y * s, b * s, y * s), fill=pale, width=round(0.7 * s))
    return done(im)


def lan_label(k=12):
    """White label for the network address; the address itself is left out. 61 x 8 mm."""
    im, d, s = canvas(61, 8, PALE, k)
    write(im, "LAN ID", 4 * s, 2.0 * s, 2.4 * s, (40, 40, 42), SANS, "lm")
    bars(d, 4 * s, 3.8 * s, 52 * s, 3.4 * s, "c3700-lan")
    return done(im)


def slotnumber(n):
    """One sixth of the blue strip beside the card slots with its number."""
    im, _, s = canvas(11, 19.9, BLUE, 12)
    write(im, str(n), 5.5 * s, 9.95 * s, 9.6 * s, (22, 24, 34), BOLD)
    return done(im)


def lcd(k=20):
    """Dark glass of the display with its two empty rows of sixteen characters. 63 x 11.3 mm."""
    g = lay.GLASS
    im, d, s = canvas(g[1] - g[0], g[3] - g[2], SWATCH["lcdoff"], k, 2)
    for i in range(16):
        for j in (0, 1):
            x, y = 3.6 + 3.55 * i, 1.6 + 4.6 * j
            d.rectangle((x * s, y * s, (x + 2.9) * s, (y + 3.9) * s), fill=(56, 65, 32))
    return done(im, 2)


def tile(k=26):
    """The maker's mark on its light tile, 15.6 x 9.4 mm."""
    im, d, s = canvas(15.6, 9.4, None, k)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 0.7 * s, fill=(226, 222, 214, 255))
    logo = hp_mark(round(8.4 * s), (70, 68, 66), (226, 222, 214))
    im.alpha_composite(logo, (round(3.6 * s), round(0.5 * s)))
    return done(im)


def name(k=24):
    """hp workstation c3700, the line below the drives. 47.6 x 6 mm."""
    im, _, s = canvas(47.6, 6, None, k)
    c = (214, 211, 203)
    write(im, "hp", 0.2 * s, 3.0 * s, 3.95 * s, c, FUTB, "lm")
    t = art.text("workstation c3700", FUTURA, 4.3 * s, c, 2)
    im.alpha_composite(
        t.resize((round(40.4 * s), t.height), art.Image.LANCZOS), (round(7.0 * s), round(3.05 * s - t.height / 2))
    )
    return done(im)


def moulded(kind, k=18):
    """Raised marks of the drive in its own colour, drawn as a faint shade."""
    c = (128, 116, 94, 170)
    sizes = {
        "disc": (12.6, 7.2),
        "dvd": (16, 9.6),
        "phones": (4.2, 4.6),
        "wedge": (8.0, 2.4),
        "eject": (3.2, 1.4),
        "power": (5.0, 5.0),
    }
    im, d, s = canvas(*sizes[kind], None, k)
    w = round(0.24 * s)
    if kind == "disc":
        f = art.font(BOLD, 5.8 * s)
        d.text((6.3 * s, 4.6 * s), "disc", font=f, fill=(0, 0, 0, 0), stroke_width=w, stroke_fill=c, anchor="mm")
        d.text((6.3 * s, 0.9 * s), "COMPACT", font=art.font(BOLD, 1.7 * s), fill=c, anchor="mm")
    elif kind == "dvd":
        f = art.font("Helvetica:bold:italic", 5.4 * s)
        d.text((8 * s, 2.7 * s), "DVD", font=f, fill=(0, 0, 0, 0), stroke_width=w, stroke_fill=c, anchor="mm")
        d.ellipse((0.8 * s, 5.0 * s, 15.2 * s, 6.8 * s), outline=c, width=w)
        d.text((8 * s, 8.5 * s), "R O M", font=art.font(BOLD, 2.0 * s), fill=c, anchor="mm")
    elif kind == "phones":
        d.arc((0.5 * s, 0.4 * s, 3.7 * s, 3.6 * s), 170, 370, fill=c, width=w)
        for x in (0.3, 2.9):
            d.rounded_rectangle((x * s, 2.4 * s, (x + 1.0) * s, 4.2 * s), 0.4 * s, outline=c, width=w)
    elif kind == "wedge":
        d.line(
            [(0.2 * s, 2.1 * s), (7.7 * s, 0.4 * s), (7.7 * s, 2.1 * s), (0.2 * s, 2.1 * s)],
            fill=c,
            width=w,
            joint="curve",
        )
    elif kind == "eject":
        d.rectangle((0.2 * s, 0.2 * s, 3.0 * s, 1.1 * s), outline=c, width=w)
    else:
        q = (150, 142, 132, 230)
        d.arc((0.8 * s, 1.0 * s, 4.2 * s, 4.4 * s), -60, 240, fill=q, width=w)
        d.line((2.5 * s, 0.5 * s, 2.5 * s, 2.7 * s), fill=q, width=w)
    return done(im)


def dvi_face(k=18):
    """Black face of the DVI-I socket: 24 square ways, the blade and its four pins. 24.6 x 7.4 mm."""
    slots = [(-11 + 1.9 * i + 0.4, 1.9 * (1 - j), 1.15, 1.15, (70, 70, 74)) for i in range(8) for j in range(3)]
    slots += [(9.0, 0, 5.4, 0.7, (70, 70, 74))]
    slots += [(9.0 + 1.5 * a, 1.7 * b, 0.9, 0.9, (70, 70, 74)) for a in (-1, 1) for b in (-1, 1)]
    return pt.face_art(24.6, 7.4, (), slots, bg=(24, 24, 26))


def hd15():
    im = [(x * 2.29 + (1.15 if j == 1 else 0) - 0.4, (1 - j) * 2.0, 0.55) for j in range(3) for x in range(-2, 3)]
    return pt.face_art(16.4, 8.0, im, bg=(36, 84, 178))


def usb_face():
    """Beige tongue in the dark shell, four contacts. 12.4 x 5.0 mm standing on its long side."""
    c = [(x, -0.15, 1.1, 0.5, (196, 160, 90)) for x in (-3.5, -1.0, 1.0, 3.5)]
    return pt.face_art(12.6, 5.1, (), [(0, 0.8, 11.0, 1.9, (206, 160, 116)), *c], bg=(34, 32, 30))


def keyboard_tag():
    """Raised maker's plate on the C3346 keyboard, the same as on the museum's B160L set."""
    grey = (98, 96, 92)
    tag = art.Image.new("RGBA", (round(KBTAG[0] * 8), round(KBTAG[1] * 8)), (*grey, 0))
    art.ImageDraw.Draw(tag).rounded_rectangle((2, 2, tag.width - 3, tag.height - 3), 6, outline=(*grey, 210), width=3)
    logo = hp_logo(52, (150, 149, 145))
    tag.paste(logo, (130, 42), logo)
    for i, s in enumerate(("HEWLETT", "PACKARD")):
        t = art.text(s, BOLD, 27, (150, 149, 145), 2)
        t = t.resize((round(t.width * 1.28), t.height), art.Image.LANCZOS)
        tag.paste(t, (216, 42 + i * 27), t)
    return tag


def recess(kind):
    im, d, s = canvas(3, 3, None, 24)
    import math

    c = 1.5 * s
    if kind == "torx":
        p = [
            (c + r * s * math.cos(math.radians(30 * i)), c + r * s * math.sin(math.radians(30 * i)))
            for i in range(12)
            for r in [1.35 if i % 2 else 0.85]
        ]
        d.polygon(p, fill=(60, 44, 24, 240))
    else:
        for a in ((1.35, 0.3), (0.3, 1.35)):
            d.rectangle((c - a[0] * s, c - a[1] * s, c + a[0] * s, c + a[1] * s), fill=(40, 40, 42, 240))
    return done(im)


def artwork(a):
    da, sheet, out = art.Atlas(2048, 1024, pad=6), {}, {}

    def put(n, pic, atlas=None):
        if atlas:
            out[n] = (atlas.add(pic), pic.width / pic.height)
        else:
            sheet[n] = pic

    for n, c in SWATCH.items():
        put("sw_" + n, art.Image.new("RGB", (18, 18), c))
    put("signs", signs())
    put("locksign", locksign())
    put("label", plate_label().rotate(-90, expand=True))
    put("lan", lan_label().rotate(-90, expand=True))
    for i in range(1, 7):
        put(f"slot{i}", slotnumber(i))
    put("par", pt.face_art(39.3, 8.7, pt.rows(25), bg=(24, 24, 26)))
    put("scsi68", pt.comb_art(46.6, 4.4, 34))
    put("scsi50", pt.scsi50_art())
    put("dvi", dvi_face())
    put("vga", hd15())
    put("stereo", pt.minidin_art(9.6, 3))
    put("usb", usb_face())
    put("lcd", lcd())
    pa = art.Image.new("RGB", (2048, 2048), (120, 122, 122))
    for n, (x, y) in pack(sheet, *pa.size)[0].items():
        pic = sheet[n]
        pa.paste(pic.convert("RGB"), (x, y))
        out[n] = ((x / 2048, 1 - (y + pic.height) / 2048, (x + pic.width) / 2048, 1 - y / 2048), pic.width / pic.height)
    pa.save(f"{a}/c37_print.png")
    put("tile", tile(), da)
    put("name", name(), da)
    for n in ("disc", "dvd", "phones", "wedge", "eject", "power"):
        put(n, moulded(n), da)
    put("torx", recess("torx"), da)
    put("cross", recess("cross"), da)
    put("kbtag", keyboard_tag(), da)
    put("hplogo", hp_logo(80, (44, 48, 68)), da)
    for n, w in (("dvitext", "DVI DISPLAY"), ("stereotext", "STEREO")):
        put(n, art.text(w, BOLD, 40, (30, 28, 24), 2), da)
    da.im.save(f"{a}/c37_decals.png")
    out["swatch"] = {
        n: ((out["sw_" + n][0][0] + out["sw_" + n][0][2]) / 2, (out["sw_" + n][0][1] + out["sw_" + n][0][3]) / 2)
        for n in SWATCH
    }
    out["keys"] = kb.legends(enhanced_keys(), f"{a}/hpkeys.png", (74, 72, 70), "Nimbus Sans", TOPCUT)
    return out
