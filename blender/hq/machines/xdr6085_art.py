"""Printed matter of the Xerox 6085 desk set, drawn with Pillow: logo, card labels, key legends, sockets.

The XEROX letters are traced, corner by corner, off the straight prints on the brochure and on the keyboard
(thousandths of the width). Other text uses Nimbus Sans, a stand-in for Xerox's Helvetica; the wording is the
real one. No serial numbers and no part numbers of single cards. Sources: xdr6085.sources.md.
"""

import math
from pathlib import Path

import art

PALE, INK, GREYINK = (206, 200, 206), (24, 24, 46), (92, 90, 98)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"void": "#060607", "black": "#17171a", "socket": "#1f2024", "gold": "#a8813f", "copper": "#93512c", "red": "#c2291f",
          "cable": "#5b4f4c", "cord": "#1a1a1c", "hood": "#4a4244", "zinc": "#a9adb0", "label": "#8e8aa0", "white": "#dddcd6",
          "button": "#433634", "fkey": "#221e1d", "redrib": "#a0262c", "brass": "#b7a878", "knob": "#262024", "coil": "#776d69", "lit": "#c6f23c"}  # fmt: skip

LOGO_W, LOGO_H = 1350, 385


def _curve(p0, p1, p2, n=10):
    return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(p0, p1, p2, strict=True)) for t in [i / n for i in range(n + 1)]]


def _oval(x0, x1, y0, y1, e, n=72):
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    out = []
    for i in range(n):
        c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)
        out.append((cx + a * math.copysign(abs(c) ** (2 / e), c), cy + b * math.copysign(abs(s) ** (2 / e), s)))
    return out


def logo(h, ink, ss=4):
    """XEROX, h pixels high, on clear ground. Coordinates are those of the traced print, less (78, 620)."""
    k = h * ss / LOGO_H
    im = art.Image.new("L", (round(LOGO_W * k), round(LOGO_H * k)), 0)
    d = art.ImageDraw.Draw(im)

    def poly(pts, on=255):
        d.polygon([((x - 78) * k, (y - 620) * k) for x, y in pts], fill=on)

    a, b = 632, 1002
    poly([(86, a), (150, a), (350, b), (285, b)])
    poly([(296, a), (328, a), (112, b), (78, b)])
    poly([(363, a), (590, a), (590, 658), (420, 658), (420, 798), (590, 798), (590, 824), (420, 824), (420, 976), (590, 976), (590, b), (363, b)])
    poly([(608, a), (663, a), (663, b), (608, b)])
    out = [(608, a), (740, a), *_curve((740, a), (850, a), (850, 735)), *_curve((850, 740), (850, 826), (768, 828))]
    inn = [*_curve((716, 799), (792, 800), (792, 738)), *_curve((792, 732), (792, 658), (735, 658)), (608, 658)]
    poly(out + [(865, b), (800, b), (688, 799)] + inn)
    poly(_oval(863, 1178, 621, 1005, 2.7))
    poly(_oval(922, 1118, 650, 977, 2.7), 0)
    poly([(1168, a), (1231, a), (1428, b), (1362, b)])
    poly([(1376, a), (1410, a), (1195, b), (1158, b)])
    im = im.resize((round(LOGO_W * k / ss), round(LOGO_H * k / ss)), art.Image.LANCZOS)
    pic = art.Image.new("RGBA", im.size, (*ink, 0))
    pic.putalpha(im)
    return pic


def sheet(w, h, bg, k):
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), bg if len(bg) == 4 else (*bg, 255))
    return im, art.ImageDraw.Draw(im), k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def write(d, k, x, y, size, s, ink=PALE, spec="Nimbus Sans", anchor="ls"):
    """`size` is the height of the capitals in mm; x, y the base line."""
    d.text((x * k, y * k), s, font=art.font(spec, size * k / 0.72), fill=ink, anchor=anchor)


def word(lines, size, ink=PALE, spec="Nimbus Sans:bold:italic", k=26, anchor="l"):
    """One or more lines, see-through ground."""
    f = art.font(spec, size * k / 0.72)
    w = max(f.getlength(s) for s in lines) + 0.6 * k
    im = art.Image.new("RGBA", (round(w), round(size * k * 1.45 * len(lines) + 0.35 * size * k)), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        x = 0.2 * k if anchor == "l" else im.width - 0.4 * k
        d.text((x, size * k * (1.15 + 1.45 * i)), s, font=f, fill=(*ink, 255), anchor=anchor + "s")
    return im


def outlined(s, h, k=26):
    """Outline letters of the slot numbers."""
    f = art.font("Nimbus Sans", h * k * 2 / 0.72)
    t = 0.42 * k * 2
    w, hh = round(f.getlength(s) + 2 * t), round(h * k * 2 + 4 * t)
    big = art.Image.new("L", (w, hh), 0)
    art.ImageDraw.Draw(big).text((t, hh - 2 * t), s, font=f, fill=255, anchor="ls", stroke_width=round(t * 1.2))
    small = art.Image.new("L", (w, hh), 0)
    art.ImageDraw.Draw(small).text((t, hh - 2 * t), s, font=f, fill=255, anchor="ls")
    from PIL import ImageChops

    pic = art.Image.new("RGBA", (w, hh), (*PALE, 0))
    pic.putalpha(ImageChops.subtract(big, small))
    return pic.resize((w // 2, hh // 2), art.Image.LANCZOS)


def card_label(name):
    """24.5 x 34 mm: revision grid, card name, figure grid."""
    im, d, k = sheet(24.5, 34, (112, 86, 95), 15)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(188, 176, 184), width=round(0.35 * k))
    t = round(0.25 * k)

    def line(*p):
        d.line([v * k for v in p], fill=PALE, width=t)

    for i, c in enumerate("ABCDEF"):
        write(d, k, 5.2 + 7.0 * (i % 3), 4.4 + 4.2 * (i // 3), 2.3, c, spec="Nimbus Sans:italic", anchor="ms")
    for x in (8.7, 15.7):
        line(x, 1.6, x, 9.4)
        line(x, 21.4, x, 32.6)
    line(2, 5.1, 22.4, 5.1)
    write(d, k, 22.2, 13.7, 3.1, name, spec="Nimbus Sans:italic", anchor="rs")
    line(2, 15.2, 22.4, 15.2)
    write(d, k, 22.2, 18.2, 1.8, "P/N", spec="Nimbus Sans:italic", anchor="rs")
    for i in range(9):
        write(d, k, 5.2 + 7.0 * (i % 3), 24.4 + 3.9 * (i // 3), 2.2, str(i + 1), spec="Nimbus Sans:italic", anchor="ms")
    for y in (20.9, 25.1, 29.0):
        line(2, y, 22.4, y)
    return done(im)


def ul(d, k, x, y, r, ink):
    d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=ink, width=round(0.4 * k))
    write(d, k, x - r * 0.62, y + r * 0.12, r * 0.8, "U", ink)
    write(d, k, x + r * 0.05, y + r * 0.6, r * 0.8, "L", ink)
    write(d, k, x - r * 0.2, y + r * 0.78, r * 0.26, "®", ink, anchor="ms")


def csa(d, k, x, y, r, ink):
    d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 42, 318, fill=ink, width=round(r * 0.3 * k))
    write(d, k, x - r * 0.62, y + r * 0.36, r * 0.72, "S", ink, "Nimbus Sans:bold")
    write(d, k, x - r * 0.02, y + r * 0.36, r * 0.72, "A", ink, "Nimbus Sans:bold")


def type_label():
    """Type strip beside card C5, 30 x 118 mm, white on dark brown."""
    im, d, k = sheet(31, 118, (92, 76, 81), 15)
    w, it = (226, 222, 226), "Nimbus Sans:italic"
    p = logo(round(6.8 * k), w, 2)
    im.paste(p, (round(3 * k), round(4 * k)), p)
    for i, s in enumerate(("Manufactured by", "Xerox Corporation,", "El Segundo, California")):
        write(d, k, 3, 15.6 + 3.5 * i, 1.75, s, w, it)
    write(d, k, 3, 33, 1.75, "Product Code", w, it)
    write(d, k, 19.6, 33, 1.75, "53D", w, it)
    d.rectangle((20.4 * k, 35 * k, 28.4 * k, 40.6 * k), outline=w, width=round(0.3 * k))
    write(d, k, 19.6, 45.6, 1.75, "100-115", w, it)
    for i, (s, v) in enumerate((("Volts", ""), ("Amperes", "8"), ("Hertz", "50/60"), ("Phase", "1"))):
        write(d, k, 3, 46.4 + 3.9 * i, 1.75, s, w, it)
        write(d, k, 19.6, 46.0 + 3.9 * i, 1.75, v, w, it)
    ul(d, k, 9, 69, 5.8, w)
    for i, s in enumerate(("Listed", "EDP", "Equip.", "178F")):
        write(d, k, 19.6, 66 + 3.3 * i, 1.75, s, w, it)
    csa(d, k, 9, 85, 5.4, w)
    write(d, k, 19.6, 85.6, 1.75, "LR2196", w, it)
    return done(im)


def supply_label():
    """Fuse warning on the power supply, 26 x 52 mm, and C6 below it."""
    im, d, k = sheet(30, 62, (158, 155, 176), 18)
    c = (28, 26, 32)
    d.rectangle((3 * k, 2.5 * k, 9 * k, 5 * k), outline=c, width=round(0.4 * k))
    d.line((1 * k, 3.75 * k, 11 * k, 3.75 * k), fill=c, width=round(0.4 * k))
    write(d, k, 1.4, 9, 1.9, "10 A/250 V", c)
    d.rectangle((0, 10.2 * k, im.width, 11 * k), fill=c)
    write(d, k, 1.4, 14.4, 2.2, "WARNING", c, "Nimbus Sans:bold")
    for i, s in enumerate(("For continued protection", "against fire, replace only", "with same type and rating", "of fuse.")):
        write(d, k, 1.4, 17.7 + 2.9 * i, 1.45, s, c)
    write(d, k, 1.4, 30.6, 2.2, "ATTENTION", c, "Nimbus Sans:bold")
    for i, s in enumerate(("Afin d'assurer une protection", "permanente contre les", "risques d'incendie, remplacez", "uniquement par un fusible", "de même type.")):
        write(d, k, 1.4, 33.9 + 2.8 * i, 1.45, s, c)
    d.rectangle((0, 47.6 * k, im.width, im.height), fill=(48, 42, 48))
    p = outlined("C6", 7.4, 18)
    p = p.resize((p.width * 2, p.height * 2))
    im.paste(p, (round(1.4 * k), round(49 * k)), p)
    return done(im)


def sockets(rows, w, h, k=20):
    """Mating face of a female D connector, the longer row on top."""
    im, d, k = sheet(w, h, (34, 36, 42), k)
    for j, n in enumerate(rows):
        for i in range(n):
            x, y = w / 2 + (i - (n - 1) / 2) * 2.77, h / 2 + (j - 0.5) * 2.84
            for r, c in ((0.95, (62, 64, 72)), (0.74, (3, 3, 4)), (0.3, (120, 84, 44))):
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)
    return done(im)


def edge_contacts(w, h, k=20):
    """Bus Extender: two gilt contact rows on black, as the photo shows them; the single contacts are too fine to count."""
    im, d, k = sheet(w, h, (16, 16, 18), k)
    for y in (h / 2 - 1.42, h / 2 + 1.42):
        x = 1.4
        while x < w - 1.4:
            d.rectangle((x * k, (y - 0.62) * k, (x + 0.8) * k, (y + 0.62) * k), fill=(196, 146, 72))
            x += 1.27
    return done(im)


def finger_stock(w=1.8, h=60, k=16):
    """Copper spring fingers between the card plates."""
    im, d, k = sheet(w, h, (120, 60, 30), k)
    y = 0.0
    while y < h:
        d.line((0, (y + 1.1) * k, w * k, y * k), fill=(190, 150, 104), width=round(0.45 * k))
        y += 3.0
    return done(im)


FUNCTIONS = (("CENTER",), ("BOLD",), ("ITALIC",), ("CASE",), ("STRIKEOUT",), ("UNDERLINE",), ("SUPER", "SUB"), ("LARGER", "SMALLER"), ("MARGINS",), ("LOOKS",))


def function_strip(xs, w, h, k=13):
    """Paper strip under the function keys; `xs` are the left edges of the keys."""
    im, d, k = sheet(w, h, (214, 212, 208), k)
    for i, (x, s) in enumerate(zip(xs, FUNCTIONS, strict=True)):
        d.rectangle(((x + 0.7) * k, 0.4 * k, (x + 4.2) * k, (h - 0.5) * k), fill=(40, 39, 48))
        write(d, k, x + 2.45, 3.3, 1.9, "F", (232, 232, 230), "Nimbus Sans:bold", "ms")
        write(d, k, x + 2.45, 6.1, 1.9, str(i + 1), (232, 232, 230), "Nimbus Sans:bold", "ms")
        for j, t in enumerate(s):
            write(d, k, x + 5.4, (5.7 if len(s) == 1 else 3.0 + 2.8 * j), 2.05, t, (30, 29, 46))
    return done(im)


def pad_sheet(w, h, k=5):
    """The dotted mouse pad: white margin, then a fine dot screen."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (214, 212, 208))
    d = art.ImageDraw.Draw(im)
    m = 3.4
    d.rectangle((m * k, m * k, (w - m) * k, (h - m) * k), fill=(82, 82, 78))
    step = 4
    for j, y in enumerate(range(round(m * k) + 2, round((h - m) * k) - 2, step)):
        for x in range(round(m * k) + 2 + (j % 2) * 2, round((w - m) * k) - 2, step):
            im.putpixel((x, y), (120, 120, 114))
    return im


# --- keyboard: legends as (kind, x, y, size, value) of art.keytop, y at the base line ---------


def line_arrow(turn):
    """Long thin arrow; `turn` 1 right, -1 left, 0 the Return arrow."""

    def draw(d, x, y, s, ink):
        w = max(2, round(s * 0.035))
        a, b = (x, x + s) if turn >= 0 else (x + s, x)
        if turn == 0:
            a, b = x + s, x
            d.line((a, y, a, y - s * 0.55), fill=ink, width=w)
        d.line((a, y, b, y), fill=ink, width=w)
        f = 1 if b > a else -1
        for t in (-1, 1):
            d.line((b, y, b - f * s * 0.14, y + t * s * 0.09), fill=ink, width=w)

    return draw


def red_stop(d, x, y, s, ink):
    d.text((x, y), "STOP", font=art.font("Nimbus Sans", s / 0.72), fill=(206, 84, 56), anchor="ls")


SIGN = {"+": "+", "-": "−", "x": "×", "/": "÷"}


def legend(s):
    """Items for one keycap, from a short code."""
    return [("fn", x, y, z, heavy(v)) if k == "t" else (k, x, y, z, v) for k, x, y, z, v in _legend(s)]


def _legend(s):
    if s == "STOP":
        return [("fn", 1.3, 8.6, 2.75, red_stop)]
    if s == "TAB":
        return [("fn", 2.0, 8.2, 16.0, line_arrow(1))]
    if s == "BKSP":
        return [("fn", 2.0, 7.6, 16.0, line_arrow(-1))]
    if s == "RETURN":
        return [("fn", 1.6, 26.0, 9.0, line_arrow(0))]
    if s.startswith("num:"):
        n, t = s[4:].split("~")
        it = [("t", 1.6, 5.4, 3.7, SIGN.get(n, n))]
        if t in ("l", "r", "u", "d"):
            it.append(("a", 1.6, 9.0, 3.9, t))
        elif "\n" in t:
            it.append(("t", 1.2, 9.4, 2.35, t))
        elif t in ("|", "\\"):
            it.append(("t", 1.8, 12.4, 3.6, t))
        elif t:
            it.append(("t", 1.2, 12.5, 2.4, t))
        return it
    if s == "PrtSc":
        return [("t", 1.0, 5.4, 2.45, "PrtSc"), ("t", 1.0, 12.4, 2.45, "DO IT")]
    if len(s) == 1:
        return [("t", 1.7, 5.7, 4.0, s)]
    if "\n" in s:
        a, b = s.split("\n")
        if len(a) == 1:
            return [("t", 1.7, 5.5, 3.4, a), ("t", 1.7, 12.4, 3.4, b)]
        return [("t", 1.3, 7.0, 2.7, a), ("t", 1.3, 10.7, 2.7, b)]
    return [("t", 1.3, 8.6, 2.75, s)]


def soften(a, out, blur=0.8):
    """Second copies of the prints for the far version, blurred to its grain; `blur` in mm."""
    from PIL import ImageFilter

    im = art.Image.open(f"{a}/xdr_keys.png")
    im.filter(ImageFilter.GaussianBlur(blur * 13)).save(f"{a}/xdr_keys_far.png")
    tall = {"decals": {"logo_w": 6.73, "logo_g": 8.7, "logo_pad": 8.0, **{f"slot{i}": 10.3 for i in range(1, 6)}, "reset": 4.0},
            "plates": {"strip": 7.4, **{"card" + n: 34 for n in ("DCM", "MEB", "MPB", "IOP", "PCE")}}}  # fmt: skip
    for name, prints in tall.items():
        im = art.Image.open(f"{a}/xdr_{name}.png")
        for n, mm in prints.items():
            u0, v0, u1, v1 = out[n][0]
            y0, y1 = sorted((round((1 - v0) * im.height), round((1 - v1) * im.height)))
            box = (round(min(u0, u1) * im.width), y0, round(max(u0, u1) * im.width), y1)
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(blur * (y1 - y0) / mm)), box)
        im.save(f"{a}/xdr_{name}_far.png")


def heavy(s):
    """Legend text as printed on the caps: a little bolder than Nimbus Sans, the small signs much bolder."""

    def draw(d, x, y, size, ink):
        for i, line in enumerate(s.split("\n")):
            w, size_ = (0.085, size * 1.2) if line in SMALL else (0.045 if len(line) == 1 else 0.05, size)
            d.text((x, y + i * size * 1.38), line, font=art.font("Nimbus Sans", size_ * 1.36), fill=ink, anchor="ls", stroke_width=max(1, round(size * w)))

    return draw


SMALL = (":", ";", ",", ".")


def crop_screen():
    """The museum's still shows the emulator's own window: tool bar in rows 0-32, status line from row 894. What is
    left is 1152 x 861, the full raster of the real 19-inch display, pixel for pixel."""
    here = Path(__file__).resolve().parent
    pic = art.Image.open(here.parents[2] / "spa/public/posters/daybreak/desktop.webp").convert("RGB")
    if pic.size != (1152, 914):
        raise SystemExit(f"daybreak/desktop.webp has changed to {pic.size}: find the tool bar and status line again")
    pic.crop((0, 33, 1152, 894)).save(here / "xdr6085_screen.webp", lossless=True)


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2048, bg=(40, 33, 36, 255), pad=6)
    dt = art.Atlas(2048, 2048, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    from machines import xdr6085_kbd as kbd

    put("pad", pad_sheet(*kbd.PAD))
    put("type", type_label())
    put("supply", supply_label())
    teeth = art.Image.new("RGB", (16, 56 * 6), (19, 19, 22))
    for i in range(56):
        art.ImageDraw.Draw(teeth).rectangle((0, i * 6, 15, i * 6 + 1), fill=(58, 58, 62))
    put("knurl", teeth)
    for n in ("DCM", "MEB", "MPB", "IOP", "PCE"):
        put("card" + n, card_label(n))
    put("fingers", finger_stock())
    put("strip", function_strip(kbd.FXS, kbd.STRIP_W, 7.4))
    put("da15", sockets((8, 7), 24.0, 7.0))
    put("de9", sockets((5, 4), 15.4, 7.0))
    put("db25", sockets((13, 12), 37.4, 7.0))
    put("d25edge", edge_contacts(37.4, 7.0))
    put("dc37", sockets((19, 18), 53.9, 7.0))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/xdr_plates.png")
    put("logo_w", logo(200, (236, 234, 230)), dt)
    put("logo_g", logo(220, GREYINK), dt)
    put("logo_pad", logo(100, (150, 150, 146)), dt)
    for i in range(1, 6):
        put(f"slot{i}", outlined(f"C{i}", 12.0), dt)
    for n, s in (("display", ("Display",)), ("enet", ("Enet",)), ("floppy", ("Floppy",)), ("keybd", ("Key'bd",)), ("comm", ("Comm", "DTE")), ("printer", ("Printer",)), ("busext", ("Bus", "Extender"))):
        put(n, word(s, 2.9, anchor="r" if len(s) > 1 else "l"), dt)
    put("reset", word(("B Reset",), 2.1, (232, 230, 226)), dt)
    put("on", word(("I",), 3.0, (232, 230, 226), "Nimbus Sans:bold"), dt)
    ring = art.Image.new("RGBA", (120, 120), (232, 230, 226, 0))
    art.ImageDraw.Draw(ring).ellipse((8, 8, 111, 111), outline=(232, 230, 226, 255), width=24)
    put("off", ring.resize((60, 60), art.Image.LANCZOS), dt)
    put("v115", word(("115V",), 2.4, (240, 236, 232), "Nimbus Sans:bold"), dt)
    for n, w in (("arr_r", "r"), ("arr_l", "l")):
        im = art.Image.new("RGBA", (260, 160), (*PALE, 0))
        art.arrow(art.ImageDraw.Draw(im), 50, 0, 160, w, (*PALE, 255), 14)
        put(n, im.resize((130, 80), art.Image.LANCZOS), dt)
    dt.im.save(f"{a}/xdr_decals.png")

    import keyboard as kb

    crop_screen()
    out["keys"] = kb.legends(kbd.layout(), f"{a}/xdr_keys.png", INK, "Nimbus Sans", kbd.TOP, 13.0, (2048, 2048))
    soften(a, out)
    return out
