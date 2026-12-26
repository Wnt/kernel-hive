"""Printed matter of the Sun Fire V120. Everything is drawn; nothing is a photo. The mark is traced (sun_mark.py), keyboard, mouse
and their prints come from ultra80_desk.py. Sources: v120.sources.md. No serial numbers, bar codes or asset marks.
"""

import math

import art
import sun_mark
from machines import blade1000_art as b1
from machines import deskproen_art as dp
from machines import ultra80_art as ua
from machines import ultra80_desk as desk
from machines.proliant380_art import scsi68

INK = (38, 42, 50)  # legends on the rear sheet
WHITE = (236, 238, 242)
SWATCH = {
    "lensfront": "#6f7874", "lensamber": "#75746a", "lensrear": "#2c4a40", "lenscd": "#c4c4be", "rail": "#4c4550", "dark": "#101012",
    "drive": "#2b292b", "lampkey": "#2c3a2e", "yellow": "#e6c423",
}  # fmt: skip
SANS, BOLD = "Helvetica", "Helvetica:bold"


def shrink(im, s):
    return im.resize((im.width // s, im.height // s), art.Image.LANCZOS)


def text(d, q, s, x, y, h, spec=SANS, fill=(*INK, 255), anchor="mm"):
    """`h`: cap height in millimetres."""
    d.text((x * q, y * q), s, font=art.font(spec, h * 1.39 * q), fill=fill, anchor=anchor)


def silver(px=300):
    """Raised metallic mark on the bezel: light faces with a dark line round them."""
    rim = sun_mark.brand(px, (24, 26, 38), bold=1.1)
    face = sun_mark.brand(px, (214, 217, 224))
    out = art.Image.new("RGBA", rim.size, (24, 26, 38, 0))
    out.alpha_composite(rim)
    out.alpha_composite(face.resize(rim.size))
    return out


def badge(k=34):
    """SunFire in orange, V120 in white. 35 x 5.6 mm; the moulded field round it is geometry."""
    s = 2
    q = k * s
    im, _ = ua.canvas(35, 5.6, q, WHITE)

    def word(st, x, y, mm, col, wide):
        f = art.font("Lato:black", mm * 1.39 * q)
        b = f.getbbox(st)
        pic = art.Image.new("L", (b[2] + 8, b[3] + 8), 0)
        art.ImageDraw.Draw(pic).text((0, 0), st, font=f, fill=255)
        pic = pic.crop(pic.getbbox())
        pic = pic.resize((round(wide * q), pic.height), art.Image.LANCZOS)
        im.paste((*col, 255), (round(x * q), round(y * q) - pic.height), pic)

    word("SunFire", 3.0, 4.9, 4.2, (232, 150, 34), 18.0)
    word("V120", 22.2, 4.9, 3.3, WHITE, 10.2)
    return shrink(im, s)


def power_sign(d, x, y, r, q, c, t):
    """Circle with the bent double arrow of Sun's running lamp."""
    w = max(1, round(t * q))
    d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), outline=c, width=w)
    a = r * 0.62
    pts = [(x - a * 0.75, y + a * 0.35), (x - a * 0.1, y - a * 0.75), (x + a * 0.1, y + a * 0.75), (x + a * 0.75, y - a * 0.35)]
    d.line([(u * q, v * q) for u, v in pts], fill=c, width=w, joint="curve")
    for s, (u, v) in ((-1, pts[0]), (1, pts[-1])):
        d.polygon([((u + s * 0.12 * r) * q, (v - s * 0.34 * r) * q), ((u - s * 0.36 * r) * q, (v + s * 0.02 * r) * q), ((u + s * 0.22 * r) * q, (v + s * 0.22 * r) * q)], fill=c)


def wrench(d, x, y, r, q, c, turn=0.0):
    """Spanner, jaws up to the left; `turn` in degrees."""
    a = math.radians(45 + turn)
    u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

    def p(s, t):
        return ((x + u[0] * s * r + n[0] * t * r) * q, (y + u[1] * s * r + n[1] * t * r) * q)

    d.line([p(-0.5, 0), p(0.95, 0)], fill=c, width=round(0.42 * r * q))
    for s in (0.95,):
        cx, cy = p(s, 0)
        d.ellipse((cx - 0.21 * r * q, cy - 0.21 * r * q, cx + 0.21 * r * q, cy + 0.21 * r * q), fill=c)
    cx, cy = p(-0.72, 0)
    g = 0.5 * r * q
    d.pieslice((cx - g, cy - g, cx + g, cy + g), 225 + turn + 32, 225 + turn + 328, fill=c)
    d.polygon([p(-1.3, -0.17), p(-0.72, -0.17), p(-0.72, 0.17), p(-1.3, 0.17)], fill=(c[0], c[1], c[2], 0))


def sign(kind, col, size=5.0, k=26, turn=0.0):
    s = 3
    q = k * s
    im, d = ua.canvas(size, size, q, col)
    c = (*col, 255)
    if kind == "power":
        power_sign(d, size / 2, size / 2, size * 0.44, q, c, size * 0.085)
    elif kind == "standby":
        r, t = size * 0.36, round(size * 0.1 * q)
        m = size / 2
        d.arc(((m - r) * q, (m - r + 0.2) * q, (m + r) * q, (m + r + 0.2) * q), -55, 235, fill=c, width=t)
        d.line((m * q, size * 0.08 * q, m * q, size * 0.52 * q), fill=c, width=t)
    elif kind == "one":
        d.line((size / 2 * q, size * 0.16 * q, size / 2 * q, size * 0.84 * q), fill=c, width=round(size * 0.11 * q))
    elif kind == "earth":
        m, t = size / 2, round(size * 0.055 * q)
        d.ellipse((0.06 * size * q, 0.06 * size * q, 0.94 * size * q, 0.94 * size * q), outline=c, width=t)
        d.line((m * q, 0.2 * size * q, m * q, 0.54 * size * q), fill=c, width=t)
        for y, w in ((0.54, 0.27), (0.66, 0.18), (0.78, 0.09)):
            d.line(((m - w * size) * q, y * size * q, (m + w * size) * q, y * size * q), fill=c, width=t)
    else:
        wrench(d, size / 2, size / 2, size * 0.42, q, c, turn)
    return shrink(im, s)


def net(d, x, y, q, c):
    """Three dots between two pointed brackets, 5.6 mm wide."""
    t = round(0.35 * q)
    for s in (-1, 1):
        d.line([((x + s * 1.7) * q, (y - 1.0) * q), ((x + s * 2.7) * q, y * q), ((x + s * 1.7) * q, (y + 1.0) * q)], fill=c, width=t, joint="curve")
    for i in (-1, 0, 1):
        d.ellipse(((x + i - 0.28) * q, (y - 0.28) * q, (x + i + 0.28) * q, (y + 0.28) * q), fill=c)


MAIN = (6.0, -80.0, 0.8, 38.0)  # x left, x right, z low, z high of the legends on the main rear sheet
REC = (-83.0, -178.0, 15.6, 21.0)  # the same on the recessed sheet


def legends_main(k=16):
    s = 2
    q = k * s
    x0, x1, z0, z1 = MAIN
    im, d = ua.canvas(x0 - x1, z1 - z0, q, INK)
    c, t = (*INK, 255), round(0.32 * q)

    def p(x, z):
        return x0 - x, z1 - z

    def write(st, x, z, h=2.1, spec=SANS, anchor="lm"):
        text(d, q, st, *p(x, z), h, spec, c, anchor)

    write("A", -0.4, 35.9, 2.5, BOLD)
    write("LOM", -3.6, 35.9)
    write("B", 1.6, 3.4, 2.5, BOLD)
    write("SERIAL", -1.4, 3.4)
    net(d, *p(-25.4, 25.6), q, c)
    write("NET 0", -28.8, 25.6)
    net(d, *p(-37.6, 4.6), q, c)
    write("NET 1", -41.0, 4.6)
    write("LINK", -66.8, 18.6, 2.1, SANS, "mm")
    for i, x in enumerate((-63.8, -69.8)):
        write(str(i), x, 15.0, 2.0, SANS, "mm")
    for way in ([(-39.2, 25.6), (-59.6, 25.6), (-59.6, 10.6), (-61.0, 10.6)], [(-51.0, 4.6), (-69.8, 4.6), (-69.8, 7.6)]):
        d.line([(u * q, v * q) for u, v in (p(*w) for w in way)], fill=c, width=t, joint="curve")
    for a, b, lo, hi in ((4.4, -17.0, 6.5, 32.9), (-21.6, -57.3, 7.9, 23.2)):  # spring slots at the corners of the jacks
        for x, u in ((a, 1), (b, -1)):
            for z, v in ((lo, -1), (hi, 1)):
                ends = p(x + u * 0.1, z + v * 0.1), p(x + u * 1.5, z + v * 1.5)
                d.line([(e[0] * q, e[1] * q) for e in ends], fill=(14, 14, 16, 255), width=round(0.8 * q))
    return shrink(im, s)


def legends_rec(k=20):
    s = 2
    q = k * s
    x0, x1, z0, z1 = REC
    im, d = ua.canvas(x0 - x1, z1 - z0, q, INK)
    c = (*INK, 255)
    y = (z1 - z0) / 2
    text(d, q, "0", x0 + 89.6, y, 2.1)
    text(d, q, "1", x0 + 107.6, y, 2.1)
    b1.usb_sign(d, x0 + 98.6, y, q, c, 0.8)
    m = x0 + 151.5
    text(d, q, "SCSI", m - 3.6, y, 2.2, SANS, c, "rm")
    text(d, q, "LVD/SE", m + 3.4, y, 2.2, SANS, c, "lm")
    t = round(0.35 * q)
    for r in (2.3, 1.25):  # SCSI sign: nested open diamonds with a stroke to the right
        d.line([((m + r * 0.55) * q, (y - r * 0.45) * q), (m * q, (y - r) * q), ((m - r) * q, y * q), (m * q, (y + r) * q), ((m + r * 0.55) * q, (y + r * 0.45) * q)], fill=c, width=t, joint="curve")
    d.line((m * q, y * q, (m + 2.4) * q, y * q), fill=c, width=t)
    return shrink(im, s)


def mesh(k=12):
    """Woven wire over the pair of 40 mm fans behind the round holes. 92 x 38 mm."""
    s = 2
    q = k * s
    im = art.Image.new("RGB", (92 * q, 38 * q), (112, 120, 128))
    d = art.ImageDraw.Draw(im)
    net_ = art.Image.new("RGB", im.size, (20, 20, 23))
    e = art.ImageDraw.Draw(net_)
    p = 1.9
    for i in range(int(92 / p) + 2):
        e.line((i * p * q, 0, i * p * q, 38 * q), fill=(124, 126, 128), width=round(0.42 * q))
    for i in range(int(38 / p) + 2):
        e.line((0, i * p * q, 92 * q, i * p * q), fill=(104, 106, 108), width=round(0.42 * q))
    m = art.Image.new("L", im.size, 0)
    g = art.ImageDraw.Draw(m)
    for x in (25.0, 66.8):
        g.ellipse(((x - 19.5) * q, (18.5 - 19.5) * q, (x + 19.5) * q, (18.5 + 19.5) * q), fill=255)
    im.paste(net_, (0, 0), m)
    for x in (25.0, 66.8):
        d.ellipse(((x - 9) * q, 9.5 * q, (x + 9) * q, 27.5 * q), outline=(60, 62, 66), width=round(0.5 * q))
    return shrink(im, s)


def usb_face(k=30):
    """Lying USB A socket seen from outside. 12.4 x 5.0 mm."""
    im = art.Image.new("RGB", (round(12.4 * k), round(5.0 * k)), (12, 12, 13))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0.5 * k, 0.5 * k, 11.9 * k, 2.3 * k), fill=(38, 38, 42))
    for i in range(4):
        x = (2.7 + 2.33 * i) * k
        d.rectangle((x - 0.5 * k, 2.0 * k, x + 0.5 * k, 2.6 * k), fill=(176, 148, 84))
    return im


def disc_mark(k=20):
    """The drive's Compact Disc mark, pressed into black plastic."""
    im = b1.disc(k)
    a = im.split()[3]
    out = art.Image.new("RGBA", im.size, (70, 67, 68, 0))
    out.putalpha(a)
    return out


def rating(k=17):
    """Label under the machine, 116 x 86 mm: ratings and model line as on the photographed one; the small print of the authorities
    is set as fine lines, as it reads from a hand's distance."""
    s = 2
    q = k * s
    im = art.Image.new("RGB", (116 * q, 86 * q), (208, 212, 214))
    d = art.ImageDraw.Draw(im)
    ink = (34, 34, 38)
    b = sun_mark.brand(round(11 * q), ink)
    im.paste(b, (round(2.5 * q), round(2 * q)), b)
    for y, st in ((6.2, "ELECTRICAL RATINGS: ~100-240V, 47-63Hz, 2A"), (10.0, "COMPLIANCE MODEL NUMBER: FJ2A")):
        text(d, q, st, 40, y, 1.75, BOLD, ink, "lm")

    def lines(x, y, w, n, step=2.4, h=0.8, seed=7):
        for i in range(n):
            u, j = x, seed + i * 3
            end = x + (w if i < n - 1 else w * 0.7)
            while u < end - 1:
                ln = 1.6 + (j * 37 % 11) * 0.42
                d.rectangle((u * q, (y + i * step) * q, min(u + ln, end) * q, (y + i * step + h) * q), fill=(104, 106, 112))
                u, j = u + ln + 0.8, j + 1

    text(d, q, "FCC Class A", 13, 17.2, 1.4, BOLD, ink, "lm")
    lines(26, 16.8, 57, 1)
    lines(13, 19.4, 76, 3)
    for x, w, st in ((14, 9, "UL"), (36, 9, "N"), (62, 8, "GS")):
        d.ellipse((x * q, 28 * q, (x + w) * q, (28 + w) * q), outline=ink, width=round(0.4 * q))
        text(d, q, st, x + w / 2, 28 + w / 2, 2.4, BOLD, ink)
    text(d, q, "CE", 86, 32.5, 4.4, SANS, ink)
    lines(13, 41, 74, 1)
    for y in (45.5, 49.8, 54.1, 58.4, 62.7, 67.0):
        lines(13, y, 92 if y < 66 else 60, 1, h=1.9, seed=int(y))
    lines(13, 72.5, 62, 4, 2.5, 0.8)
    text(d, q, "Assembled", 105, 76.2, 1.9, BOLD, ink)
    text(d, q, "in China", 105, 79.4, 1.9, BOLD, ink)
    return shrink(im, s)


def caution(k=20):
    s = 2
    q = k * s
    im = art.Image.new("RGB", (41 * q, 4 * q), (232, 204, 34))
    d = art.ImageDraw.Draw(im)
    d.polygon([(2.6 * q, 0.5 * q), (4.4 * q, 3.5 * q), (0.8 * q, 3.5 * q)], outline=(20, 20, 20), width=round(0.25 * q))
    text(d, q, "Caution: For Copper Conductor Use Only", 5.6, 2.05, 1.25, BOLD, (20, 20, 20), "lm")
    return shrink(im, s)


def holes(w, h, pitch, r, k=7, keep=None, ink=(12, 12, 14)):
    """Field of round holes in hexagonal rows, dark on clear, for sheets that are seen only when the machine is open."""
    s = 3
    q = k * s
    im, d = ua.canvas(w, h, q, ink)
    row = pitch * 0.866
    for j in range(int(h / row)):
        for i in range(int(w / pitch) + 1):
            x, y = pitch * (0.5 + i + (j % 2) / 2), row * (j + 0.6)
            if x + r > w or y + r > h or (keep and not keep(x, h - y)):
                continue
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=(*ink, 255))
    return shrink(im, s)


def artwork(a):
    decals, _, keys = desk.artwork(a, usb=True)
    for n in ("mon", "back", "osd"):
        del decals[n]
    prints = {
        "hd15": dp.hd15(), "scsi68": scsi68(), "mesh": mesh(), "usbface": usb_face(), "rating": rating(), "caution": caution(),
    }  # fmt: skip
    decals |= {
        "lidlogo": sun_mark.brand(600, (226, 229, 230)), "face": silver(), "badge": badge(), "s_power": sign("power", WHITE), "s_wrench": sign("wrench", WHITE),
        "r_power": sign("power", INK), "r_wrench": sign("wrench", INK, turn=-45), "one": sign("one", WHITE), "standby": sign("standby", WHITE), "earth": sign("earth", INK),
        "leg_main": legends_main(), "leg_rec": legends_rec(), "disc": disc_mark(), "cross": dp.cross(), "i_power": ua.legend("power", ink=(104, 116, 122)),
        "chassisholes": holes(184, 41, 4.3, 1.45, keep=chassis_field),
    }  # fmt: skip
    return ua.sheets(a, decals, prints, SWATCH, ("fan2",)) | {"type6": keys}


def chassis_field(x, z):
    """Which holes of the front sheet exist: x from its left edge at -206, z from 1 mm above the desk (doge-06-front-no-bezel.jpg)."""
    x -= 206.0
    if z < 19.5:
        return x > -60 or (x > -66 and z > 11) or (x > -69 and z > 11)
    if -187 < x < -117 and z > 23:
        return False
    if z > 33 and (x < -187 or -78 < x < -61):
        return False
    return not (x < -188 and 26 < z < 36)

