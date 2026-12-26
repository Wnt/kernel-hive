"""Printed matter of the hp p1130 display. Everything is drawn; nothing is a photo. Sources: mon_p1130.sources.md."""

import art
import ports as pt
from machines.dl380g9_art import canvas, done, hp_mark, write

FUTURA, FUTB = "Futura:medium", "Futura:bold"
INK = (66, 68, 74)
SWATCH = {
    "dark": (14, 14, 16),
    "black": (26, 26, 29),
    "button": (96, 122, 146),
    "buttonrim": (188, 192, 196),
    "lampoff": (70, 84, 72),
    "white": (206, 208, 210),
    "steel": (176, 178, 178),
    "edge": (18, 19, 20),
}
LOGO = (112, 128, 166)


def tile(k=20):
    """The maker's mark: the strokes of h and p run out through the upper and lower edge of the tile."""
    im, _, s = canvas(23, 14, LOGO, k)
    im.alpha_composite(hp_mark(round(14.0 * s), (226, 230, 236), LOGO), (round(4.5 * s), 0))
    return done(im)


def name(k=22):
    im, _, s = canvas(30, 8, None, k)
    write(im, "hp", 0.2 * s, 4 * s, 5.2 * s, INK, FUTB, "lm")
    t = art.text("p1130", FUTURA, 5.6 * s, (110, 112, 118), 2)
    im.alpha_composite(
        t.resize((round(20.4 * s), t.height), art.Image.LANCZOS), (round(9.0 * s), round(4.2 * s - t.height / 2))
    )
    return done(im)


def trinitron(k=22):
    im, _, s = canvas(30, 7, None, k)
    t = art.text("Trinitron", "Gill Sans:bold", 6.4 * s, INK, 2)
    im.alpha_composite(
        t.resize((round(29.4 * s), t.height), art.Image.LANCZOS), (round(0.3 * s), round(3.5 * s - t.height / 2))
    )
    return done(im)


def signs(k=20):
    """Row under the buttons: input 1, plug, input 2, then contrast, brightness and menu. 96 x 5 mm."""
    im, d, s = canvas(96, 5, None, k)
    c, w = (*INK, 255), round(0.3 * s)
    write(im, "1", 1.6 * s, 2.5 * s, 3.4 * s, INK, FUTURA)
    write(im, "2", 20.0 * s, 2.5 * s, 3.4 * s, INK, FUTURA)
    d.rounded_rectangle((7.6 * s, 1.2 * s, 14.6 * s, 3.8 * s), 1.0 * s, outline=c, width=w)
    for x in (9.3, 11.1, 12.9):
        d.ellipse(((x - 0.3) * s, 2.2 * s, (x + 0.3) * s, 2.8 * s), fill=c)
    d.pieslice((50.6 * s, 0.9 * s, 53.8 * s, 4.1 * s), -90, 90, fill=c)
    d.arc((50.6 * s, 0.9 * s, 53.8 * s, 4.1 * s), 0, 360, fill=c, width=w)
    d.arc((69.8 * s, 1.0 * s, 72.8 * s, 4.0 * s), 0, 360, fill=c, width=w)
    d.rectangle((88.0 * s, 1.0 * s, 93.0 * s, 4.0 * s), outline=c, width=w)
    d.line((89.2 * s, 2.5 * s, 91.8 * s, 2.5 * s), fill=c, width=w)
    return done(im)


def power(k=26):
    im, d, s = canvas(9, 9, None, k)
    c = (40, 58, 78, 255)
    d.arc((2.6 * s, 2.9 * s, 6.4 * s, 6.7 * s), -58, 238, fill=c, width=round(0.45 * s))
    d.line((4.5 * s, 2.2 * s, 4.5 * s, 4.7 * s), fill=c, width=round(0.45 * s))
    return done(im)


def vents(cols, rows, p=6.0, r=1.7, k=6):
    """Staggered round holes of the rear housing, dark on clear."""
    im, d, s = canvas(cols * p, rows * p * 0.866, None, k)
    for j in range(rows):
        for i in range(cols - (j % 2)):
            x, y = (i + 0.5 + 0.5 * (j % 2)) * p * s, (j + 0.5) * p * 0.866 * s
            d.ellipse((x - r * s, y - r * s, x + r * s, y + r * s), fill=(22, 23, 25, 255))
    return done(im)


def hd15():
    im = [(x * 2.29 + (1.15 if j == 1 else 0) - 0.4, (1 - j) * 2.0, 0.55) for j in range(3) for x in range(-2, 3)]
    return pt.face_art(16.4, 8.0, im, bg=(36, 84, 178))


def artwork(a):
    at, da = art.Atlas(512, 512, (120, 122, 122, 255), 6), art.Atlas(2048, 2048, pad=6)
    out = {}

    def put(n, pic, atlas=da):
        out[n] = (atlas.add(pic), pic.width / pic.height)

    for n, c in SWATCH.items():
        put("sw_" + n, art.Image.new("RGB", (18, 18), c), at)
    put("vga", hd15(), at)
    put("tile", tile(), at)
    at.im.convert("RGB").save(f"{a}/p1130_print.png")
    put("name", name())
    put("trinitron", trinitron())
    put("signs", signs())
    put("power", power())
    put("venttop", vents(46, 16))
    put("ventside", vents(26, 16))
    da.im.save(f"{a}/p1130_decals.png")
    out["swatch"] = {
        n: ((out["sw_" + n][0][0] + out["sw_" + n][0][2]) / 2, (out["sw_" + n][0][1] + out["sw_" + n][0][3]) / 2)
        for n in SWATCH
    }
    return out
