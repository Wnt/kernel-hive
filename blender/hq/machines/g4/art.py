"""Artwork of the Power Mac G4 (Gigabit Ethernet, M5183, 2000) in its graphite case. Everything is drawn:
pinstripes and wording from the measured positions, the apple from the shared traced outline.
Labels carry no serial number and no Ethernet address."""

import math

import apple_art
import art

from machines.shared import apple_pro_input as pro
from machines.shared import studio_display17 as sd

SANS = "Lato"
SANSR = "Lato"
INK = (72, 86, 108)
PITCH = 3.15  # mm of one dark and one light stripe, counted in two photos

SWATCH = {
    "hollow": "#101113", "beigelo": "#8f8a78", "beigetray": "#c3bfae", "lens": "#dfe3e2",
    "blue": "#4f5b69", "frame": "#2b323b", "btn": "#5b6268", "sock": "#484c51", "rim": "#aab2ba", "boss": "#8f979e", "latch": "#8b8e8f",
    "ring": "#d6d0ba", "dark": "#1b1d21", "black": "#101113", "red": "#b3202c", "white": "#dfe0dc", "beige": "#c9c6b4",
    "cable": "#c3c5bd", "graph": "#33363b", "gold": "#b59a55",
}  # fmt: skip


def stripes(w, h, dots, k=8):
    """Pinstriped inner layer behind the clear front, w x h mm; `dots` are the moulding pins (x, z from the top left)."""
    s = 4
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (84, 94, 104))
    d = art.ImageDraw.Draw(im)
    x = -PITCH / 2
    while x < w:
        d.rectangle((x * k, 0, (x + PITCH * 0.42) * k, h * k), fill=(64, 73, 83))
        d.line(((x + PITCH * 0.42) * k + 1, 0, (x + PITCH * 0.42) * k + 1, h * k), fill=(94, 104, 114), width=2)
        x += PITCH
    top = art.Image.new("L", (im.width, im.height), 0)
    td = art.ImageDraw.Draw(top)
    for px, pz, r in dots:
        td.ellipse(((px - r) * k, (pz - r) * k, (px + r) * k, (pz + r) * k), fill=255)
    im.paste((13, 17, 22), (0, 0), top)
    return im if s else None


def speaker(r=18.0, k=9):
    """Perforated metal: rings of small holes."""
    n = round(2 * r * k)
    im = art.Image.new("RGB", (n, n), (112, 118, 122))
    d = art.ImageDraw.Draw(im)
    p = 1.55
    j = -14
    while j <= 14:
        for i in range(-14, 15):
            x, y = (i + (j % 2) / 2) * p, j * p * 0.866
            if math.hypot(x, y) < r - 0.6:
                c = n / 2
                q = 0.5
                d.ellipse((c + (x - q) * k, c + (y - q) * k, c + (x + q) * k, c + (y + q) * k), fill=(12, 14, 17))
        j += 1
    return im


def power(k=30):
    """White power symbol on its button."""
    n = 10 * k
    im = art.Image.new("RGBA", (n, n), (235, 240, 242, 0))
    d = art.ImageDraw.Draw(im)
    c, r, w = n / 2, 2.6 * k, round(0.62 * k)
    d.arc((c - r, c - r, c + r, c + r), -52, 232, fill=(235, 240, 242, 255), width=w)
    d.rounded_rectangle((c - w / 2, c - 3.3 * k, c + w / 2, c - 0.2 * k), w / 2, fill=(235, 240, 242, 255))
    return im


def small(kind, k=30):
    n = 5 * k
    im = art.Image.new("RGBA", (n, n), (200, 208, 214, 0))
    d = art.ImageDraw.Draw(im)
    c, w = n / 2, round(0.35 * k)
    ink = (200, 208, 214, 255)
    if kind == "reset":
        q = [(c - 1.1 * k, c), (c + 0.8 * k, c - 1.1 * k), (c + 0.8 * k, c + 1.1 * k)]
        d.line([*q, q[0], q[1]], fill=ink, width=w, joint="curve")
    else:
        d.ellipse((c - 1.2 * k, c - 1.2 * k, c + 1.2 * k, c + 1.2 * k), outline=ink, width=w)
        d.ellipse((c - 0.45 * k, c - 0.45 * k, c + 0.45 * k, c + 0.45 * k), fill=ink)
    return im


def apple(n, fill, line=None, glow=None, pad=0.0):
    """Apple with an optional bevel line round it, as on the side panels."""
    m = apple_art.apple_mask(n)
    im = art.Image.new("RGBA", (n, n), (*fill, 0))
    if not line:
        im.putalpha(m)
        return im
    big = art.Image.new("L", (round(n * (1 + 2 * pad)),) * 2, 0)
    big.paste(m, (round(n * pad),) * 2)
    from PIL import ImageFilter

    w = max(3, int(n * 0.018) | 1)
    out = big.filter(ImageFilter.MaxFilter(w)).filter(ImageFilter.MaxFilter(w))
    im = art.Image.new("RGBA", big.size, (*line, 0))
    im.paste((*line, 255), (0, 0), out)
    lit = big.filter(ImageFilter.MaxFilter(w))
    im.paste((*glow, 255), (0, 0), lit)
    im.paste((22, 32, 44, 255), (0, 0), big)
    core = big.filter(ImageFilter.MinFilter(w))
    shade = art.Image.new("RGBA", big.size)
    d = art.ImageDraw.Draw(shade)
    for y in range(big.height):  # lighter towards the lower edge, as the light falls through
        t = y / big.height
        d.line((0, y, big.width, y), fill=(*(round(a + (b - a) * t) for a, b in zip((76, 94, 117), (96, 115, 137), strict=True)), 255))
    im.paste(shade, (0, 0), core)
    a = out.point(lambda v: v)
    im.putalpha(a)
    return im


def lines(rows, k, spec=SANS, ink=INK, step=1.27, align="r"):
    """Rows of (cap size mm, text) set solid; k pixels a millimetre."""
    pics = [art.text(s, spec, round(h * k), ink, 1) for h, s in rows]
    w = max(p.width for p in pics)
    ys, y = [], 0
    for h, _s in rows:
        ys.append(y)
        y += h * step * k
    im = art.Image.new("RGBA", (w, round(y + 0.6 * k)), (*ink, 0))
    for (h, s), p, y in zip(rows, pics, ys, strict=True):
        f = art.font(spec, round(h * k))
        top = f.getbbox(s)[1]
        x = {"r": w - p.width, "c": (w - p.width) // 2, "l": 0}[align]
        im.alpha_composite(p, (x, max(0, round(y + top - 0.12 * h * k))))
    return im


def firewire(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    c, r, w, f = s * 0.42, s * 0.13, max(2, round(s * 0.055)), (*ink, 255)
    d.ellipse((c - r, c + s * 0.06 - r, c + r, c + s * 0.06 + r), outline=f, width=w)
    cy = c + s * 0.06
    for ang, marks in ((-45, (0.24, 0.34)), (-135, (0.24, 0.34, 0.44)), (90, (0.24, 0.34, 0.44))):  # each arm is a row of dashes
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for k in marks:
            x, y, b = c + ux * k * s, cy + uy * k * s, s * 0.075
            d.line((x - uy * b, y + ux * b, x + uy * b, y - ux * b), fill=f, width=w)
    x, y, b = c + 0.47 * s * 0.707, cy - 0.47 * s * 0.707, s * 0.105
    d.polygon([(x, y - b), (x + b, y), (x, y + b), (x - b, y)], fill=f)
    return im


def ethernet(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    w, f, c = max(2, round(s * 0.07)), (*ink, 255), s / 2
    for q in (-1, 1):
        d.line([(c + q * s * 0.28, c - s * 0.2), (c + q * s * 0.47, c), (c + q * s * 0.28, c + s * 0.2)], fill=f, width=w)
    for q in (-1, 0, 1):
        r = s * 0.045
        d.ellipse((c + q * s * 0.15 - r, c - r, c + q * s * 0.15 + r, c + r), fill=f)
    return im


def usb(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    w, f, c = max(2, round(s * 0.05)), (*ink, 255), s / 2
    d.line((s * 0.08, c, s * 0.86, c), fill=f, width=w)
    r = s * 0.07
    d.ellipse((s * 0.03, c - r, s * 0.03 + 2 * r, c + r), fill=f)
    d.polygon([(s * 0.84, c - r), (s * 0.98, c), (s * 0.84, c + r)], fill=f)
    d.line([(s * 0.28, c), (s * 0.42, c - s * 0.18), (s * 0.58, c - s * 0.18)], fill=f, width=w)
    d.ellipse((s * 0.55, c - s * 0.18 - r * 0.8, s * 0.55 + 1.6 * r, c - s * 0.18 + r * 0.8), fill=f)
    d.line([(s * 0.4, c), (s * 0.54, c + s * 0.18), (s * 0.66, c + s * 0.18)], fill=f, width=w)
    d.rectangle((s * 0.65, c + s * 0.12, s * 0.76, c + s * 0.24), fill=f)
    return im


def mic(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    w, f, c = max(2, round(s * 0.07)), (*ink, 255), s / 2
    d.rounded_rectangle((c - s * 0.12, s * 0.05, c + s * 0.12, s * 0.56), s * 0.12, fill=f)
    d.arc((c - s * 0.24, s * 0.16, c + s * 0.24, s * 0.7), 0, 180, fill=f, width=w)
    d.line((c, s * 0.7, c, s * 0.9), fill=f, width=w)
    d.line((c - s * 0.16, s * 0.92, c + s * 0.16, s * 0.92), fill=f, width=w)
    return im


def phone(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f = (*ink, 255)
    d.arc((s * 0.12, -s * 0.2, s * 1.1, s * 0.8), 95, 172, fill=f, width=round(s * 0.13))
    d.ellipse((s * 0.06, s * 0.16, s * 0.32, s * 0.42), fill=f)
    d.ellipse((s * 0.42, s * 0.6, s * 0.68, s * 0.86), fill=f)
    for i in range(3):
        x, y, r = s * (0.5 + 0.16 * i), s * (0.4 - 0.12 * i), s * 0.05
        d.ellipse((x - r, y - r, x + r, y + r), fill=f)
    return im


def ball(n, s, ink):
    im = art.Image.new("RGBA", (s * 4, s * 4), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=(*ink, 255))
    t = art.text(n, "Lato:bold", round(s * 3.0), (205, 208, 212), 0)
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im.resize((s, s), art.Image.LANCZOS)


PLATE = (60.0, 165.0)  # layout units of the silver sheet inside the port recess, 0.925 mm each


def io_print(k=13):
    """Wording and icons of the port plate. Positions (mm from its top left corner) measured square-on."""
    w, h = PLATE
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (206, 209, 212, 255))
    d = art.ImageDraw.Draw(im)
    for y0, y1 in ((-8, 12), (h - 12, h + 8)):  # bare steel showing past the notched corners
        d.rounded_rectangle(((w - 8) * k, y0 * k, (w + 8) * k, y1 * k), 5 * k, fill=(186, 190, 192), outline=(120, 125, 130), width=round(0.4 * k))

    def put(pic, x, y, ax=0.0, ay=0.0):
        im.alpha_composite(pic, (max(0, round(x * k - pic.width * ax)), round(y * k - pic.height * ay)))

    for n, y in (("1", 14.0), ("2", 33.0)):
        put(ball(n, round(2.9 * k), INK), 18.6, y, 0.5, 0.5)
        put(firewire(round(6.2 * k), INK), 23.6, y, 0.5, 0.5)
    put(ethernet(round(5.4 * k), INK), 21.4, 62.0, 0.5, 0.5)
    for n, x in (("1", 5.3), ("2", 14.0)):
        put(ball(n, round(2.9 * k), INK), x, 91.6, 0.5, 0.5)
    put(usb(round(5.2 * k), INK), 21.6, 102.3, 0.5, 0.5)
    put(mic(round(4.4 * k), INK), 15.0, 121.0, 0.5, 0.5)
    sp = art.Image.new("RGBA", (round(4.6 * k),) * 2, (*INK, 0))
    pro._speaker(3)(art.ImageDraw.Draw(sp), 0, 0, sp.width * 0.92, (*INK, 255))
    put(sp, 15.6, 136.6, 0.5, 0.5)
    put(phone(round(4.6 * k), INK), 40.4, 111.0, 0.5, 0.5)
    t = ["Designed by Apple", "in California", "Model Number: M5183", "100–120V~/200–240V~", "8A/4.5A, 50–60 Hz"]
    put(lines([(2.15, s) for s in t], k), 53.6, 28.4, 1.0)
    t = ["This device complies with", "Part 15 of the FCC Rules.", "Operation is subject to the", "following two conditions:", "1) this device may not cause",
         "harmful interference, and", "2) this device must accept any", "interference received, including", "interference that may cause", "undesired operation."]  # fmt: skip
    put(lines([(1.95, s) for s in t], k), 52.6, 53.6, 1.0)
    fc = art.text("FC", "Nimbus Sans:bold", round(5.2 * k), INK, 0)
    put(fc, 34.8, 80.4)
    cx = 34.8 * k + fc.width * 0.86
    d.arc((cx - 1.7 * k, 80.9 * k, cx + 1.7 * k, 84.3 * k), 40, 320, fill=INK, width=round(0.55 * k))
    put(lines([(1.25, "Tested to comply"), (1.25, "with FCC standards")], k, align="l"), 43.0, 81.0)
    put(lines([(1.25, "FOR HOME OR OFFICE USE")], k, align="l"), 34.8, 85.6)
    put(lines([(1.95, "© 2000 Apple Computer, Inc."), (1.95, "All rights reserved.")], k), 52.2, 88.8, 1.0)
    ox, oy, ow, oh = 4.0, 145.4, 41.6, 12.6
    d.rounded_rectangle((ox * k, oy * k, (ox + ow) * k, (oy + oh) * k), oh / 2 * k, outline=(214, 217, 220), width=round(0.5 * k))
    d.rounded_rectangle((ox * k, oy * k, (ox + ow) * k, (oy + oh) * k), oh / 2 * k, outline=(118, 124, 132), width=round(0.22 * k))
    put(lines([(3.3, "Power Mac G4"), (3.0, "Assembled in Ireland")], k, align="c"), ox + ow / 2, oy + 2.1, 0.5)
    d.rounded_rectangle((8.0 * k, 160.2 * k, 43.4 * k, 163.4 * k), 1.6 * k, outline=INK, width=round(0.22 * k))
    put(lines([(1.95, "Agency approvals inside access door")], k, align="c"), 25.7, 160.55, 0.5)
    return im.convert("RGB")


def label(k=12):
    """White configuration label. The two bar codes are neutral; no serial number, no Ethernet address."""
    w, h = 63.0, 21.0
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (228, 229, 226, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.9 * k, fill=(228, 229, 226, 255))
    ink = (28, 30, 34)

    def t(s, x, y, size=3.0):
        p = art.text(s, "Nimbus Mono PS:bold", round(size * k), ink, 0)
        im.alpha_composite(p, (round(x * k), round(y * k)))

    t("EMC# 1856", 45.6, 1.2)
    seed = 11
    for y in (5.0, 9.4):
        x = 5.8
        while x < 50.5:
            seed = (seed * 1103515245 + 12345) % 2**31
            b = (0.2, 0.42)[seed >> 16 & 1]
            d.rectangle((x * k, y * k, (x + b) * k, (y + 2.1) * k), fill=ink)
            x += b + (0.22, 0.44)[seed >> 18 & 1]
    t("400 MHz/1M CACHE/DVD-V", 5.8, 13.4)
    t("64MB SDRAM/HD 20G/56K MDM", 5.8, 16.8)
    return im


def under(k=5):
    """Galvanised underside: rows of round holes along one long edge, four pressed ovals. 176 x 284 mm, front at the top."""
    w, h = 176, 284
    im = art.Image.new("RGB", (w * k, h * k), (158, 163, 166))
    d = art.ImageDraw.Draw(im)
    for j in range(38):
        y = 9 + j * 7.1
        if j % 13 in (6, 7):
            continue
        for i in range(3):
            x = 8 + i * 6.4 + (j % 2) * 3.2
            d.ellipse(((x - 2.2) * k, (y - 2.2) * k, (x + 2.2) * k, (y + 2.2) * k), fill=(30, 32, 35))
    for i in range(4):
        y = 44 + i * 66
        d.rounded_rectangle((44 * k, (y - 19) * k, 146 * k, (y + 19) * k), 19 * k, outline=(136, 141, 145), width=round(1.2 * k))
        d.rounded_rectangle((43 * k, (y - 20) * k, 147 * k, (y + 20) * k), 20 * k, outline=(182, 187, 190), width=round(0.5 * k))
    for x, y in ((160, 20), (160, 96), (152, 150), (160, 210), (152, 262)):
        d.ellipse(((x - 3) * k, (y - 3) * k, (x + 3) * k, (y + 3) * k), fill=(196, 200, 203), outline=(110, 114, 118), width=k // 2)
    return im


def digit(n, k=16):
    im = art.Image.new("RGBA", (9 * k, 9 * k), (150, 170, 186, 0))
    d = art.ImageDraw.Draw(im)
    ink = (128, 146, 162, 255)
    d.ellipse((0.8 * k, 0.8 * k, 8.2 * k, 8.2 * k), outline=ink, width=round(0.4 * k))
    t = art.text(n, SANSR, 6 * k, ink[:3], 0)
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


def word(s, h, ink, spec=SANSR, k=20):
    return art.text(s, spec, round(h * k), ink)


def monitor_icon(k=20):
    im = art.Image.new("RGBA", (6 * k, 6 * k), (40, 42, 46, 0))
    d = art.ImageDraw.Draw(im)
    ink = (40, 42, 46, 255)
    d.rounded_rectangle((0.5 * k, 0.8 * k, 5.5 * k, 4.6 * k), 0.4 * k, outline=ink, width=round(0.35 * k))
    d.line((1.8 * k, 5.3 * k, 4.2 * k, 5.3 * k), fill=ink, width=round(0.35 * k))
    return im


def cross(k=20):
    im = art.Image.new("RGBA", (5 * k, 5 * k), (20, 20, 22, 0))
    d = art.ImageDraw.Draw(im)
    for a in ((2.1 * k, 0.4 * k, 2.9 * k, 4.6 * k), (0.4 * k, 2.1 * k, 4.6 * k, 2.9 * k)):
        d.rectangle(a, fill=(20, 20, 22, 235))
    return im


def vga_face(k=30):
    """Socket face of the VGA port: three rows of five copper-lined holes."""
    w, h = 17.3, 8.7
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (30, 29, 30))
    d = art.ImageDraw.Draw(im)
    for z, s in ((2.05, 0), (0, -1.1), (-2.05, 0)):
        for i in range(5):
            x, y = (w / 2 + (i - 2) * 2.29 + s) * k, (h / 2 - z) * k
            for r, c in ((0.8, (138, 88, 60)), (0.62, (9, 8, 8))):
                d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=c)
    return im


def adc_face(k=26):
    """Contact face of the Apple Display Connector: thirty square wells, and four round the cross at the left."""
    w, h = 31.4, 8.2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (33, 33, 34))
    d = art.ImageDraw.Draw(im)

    def well(x, y, a, b):
        x, y = (w / 2 + x) * k, (h / 2 - y) * k
        q = (x - a * k / 2, y - b * k / 2, x + a * k / 2, y + b * k / 2)
        d.rounded_rectangle(q, 0.25 * k, fill=(8, 8, 9), outline=(214, 210, 198), width=round(0.26 * k))

    for j in range(3):
        for i in range(10):
            well((i - 4.5) * 2.05 + 3.6, (1 - j) * 2.2, 1.5, 1.6)
    for x in (-1, 1):
        for y in (-1, 1):
            well(-11.2 + x * 1.55, y * 1.7, 2.3, 2.6)
    return im


def artwork(a):
    out = {}
    at = art.Atlas(4096, 2720, bg=(110, 116, 122, 255), pad=6)
    dt = art.Atlas(2048, 2816, pad=6)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    d1 = [(9, 4.4, 0.8), (82, 4.0, 0.8), (155, 4.4, 0.8), (9, 32, 0.6), (13, 32, 0.6), (155, 32, 0.8)]
    d2 = [(9, 5, 0.8), (155, 5, 0.8), (9, 32, 0.8), (155, 32, 0.8)]
    d3 = [(9, 5, 0.8), (155, 5, 0.8), (9, 111, 0.8), (155, 111, 0.8), (82, 65, 0.6), (82, 92, 0.6)]
    tall = [("door1", stripes(164, 38, d1)), ("door2", stripes(164, 37.4, d2)), ("lower", stripes(164, 117, d3))]
    col = art.Image.new("RGB", (tall[0][1].width, sum(p.height for _n, p in tall)))
    y, spans = 0, []
    for n, p in tall:  # one column in the atlas
        col.paste(p, (0, y))
        spans.append((n, y / col.height, (y + p.height) / col.height))
        y += p.height
    put("io", io_print(), at)
    put("under", under(), at)
    u0, v0, u1, v1 = at.add(col)
    for n, a0, a1 in spans:
        out[n] = ((u0, v1 - (v1 - v0) * a1, u1, v1 - (v1 - v0) * a0), 1.0)
    put("speaker", speaker(), at)
    put("label", label())
    put("de15", vga_face(), at)
    put("adc", adc_face(), at)
    sd.sheets(lambda n, p: put(n, p, at))
    out["swatch"] = {}
    for n, c in (SWATCH | pro.SWATCH | sd.SWATCH).items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/g4_sheet.png")
    put("apple_side", apple(620, (0, 0, 0), (58, 66, 74), (128, 136, 143), 0.05))
    put("apple_front", apple(300, (178, 184, 188)))
    put("power", power())
    put("reset", small("reset"))
    put("nmi", small("nmi"))
    put("cross", cross())
    for n in "1234":
        put("slot" + n, digit(n))
    put("monicon", monitor_icon())
    put("v230", word("230", 3.0, (238, 200, 204)))
    put("wave", word("~", 9, (24, 32, 42), "Lato:bold"))
    put("volt", lines([(3.6, "100-120V~3.0A"), (3.6, "220-240V~1.5A")], 14, "Lato:bold", (26, 35, 46), align="l"))
    pro.prints(put)
    sd.prints(put)
    dt.im.save(f"{a}/g4_decals.png")
    pro.ramp(a)
    out["prokey"] = pro.legends(a)
    return out
