"""Artwork of the Power Mac G4 Cube set. Everything is drawn from measured positions; the apple comes from the shared
traced outline. Labels carry no serial number and no Ethernet address."""

import math

import apple_art
import art

from machines import apple_pro_input as pro
from machines import g4_art as ga
from machines import g4cube_glass as gl

INK = (62, 92, 116)  # blue of the port icons
PLATE = 172.5
PITCH = 3.5
HOLE = 1.75

SWATCH = {
    "silver": "#c2cad0", "liner": "#9ca1a5", "grille": "#c4c8ca", "navy": "#56626d", "navy2": "#2b343d", "lens": "#8fa5b1", "slate": "#5f7a92", "slatee": "#e9ecee",
    "dark": "#1b1d21", "black": "#0c0d0f", "white": "#dfe1e0", "gold": "#b59a55", "bronze": "#a39c92", "fins": "#141517", "metal": "#b9bdbf", "disc": "#d3d6d7",
    "brick": "#b9bdbf", "brickd": "#7c8184", "dcase": "#b4babf", "dline": "#4b5259", "mask": "#101113", "lip": "#cdd1d4", "hinge": "#a4aaaf", "well": "#3b4147",
    "cone": "#101113", "dome": "#d9dcde", "ring": "#e4e4e0", "amp": "#15171a", "cord": "#a5a69f", "mains": "#b4b5b0", "wire": "#cfccc4", "felt": "#55534d", "wired": "#3b3c3e",
}  # fmt: skip


def front_holes():
    return [((i - 23) * PITCH, -73.0 + PITCH * j) for j in range(17) for i in range(j % 2, 47, 2)]


def port_holes():
    out = []
    for j in range(9):
        y = 40.5 + PITCH * j
        cols = [0, 2, 44, 46] if j % 2 == 0 else [1, 45]
        if j in (6, 8):
            cols += [4, 6, 8, *range(18, 29, 2)]
        if j == 7:
            cols += [3, 5, 7, *range(19, 28, 2)]
        if j == 8:
            cols += list(range(30, 44, 2))
        out += [((i - 23) * PITCH, y) for i in cols]
    return out


def latch_holes():
    return [((k - 9 + (0.5 if n % 2 == 0 else 0)) * 7.0, 9.0 + PITCH * n) for n in range(-5, 6) for k in range(19 if n % 2 else 18)]


# openings of the plate: name -> (x, y, w, h, corner); x to the right and y to the rear, seen from below with the rear at the bottom
CUTS = {
    "latch": (0.0, 9.0, 150.0, 42.0, 4.0), "eth": (-56.7, 49.3, 20.0, 16.2, 1.5), "fw": (-32.5, 54.0, 22.6, 23.0, 4.6), "usb": (0.9, 51.9, 36.8, 9.6, 1.4),
    "modem": (30.3, 53.9, 14.6, 16.6, 1.2), "power": (57.5, 54.8, 15.6, 15.6, 7.8), "reset": (-67.8, 77.9, 8.2, 8.2, 4.1), "nmi": (-57.1, 77.9, 8.2, 8.2, 4.1),
    "card": (14.6, 77.4, 81.0, 11.2, 5.6),
}  # fmt: skip


def plate(k=11.6, side=PLATE):
    """The painted bottom plate seen from below, rear edge down; holes and openings are transparent."""
    n = round(side * k)
    base = (194, 202, 208)
    im = art.Image.new("RGBA", (n, n), (*base, 255))
    d = art.ImageDraw.Draw(im)

    def c(x, y):
        return (x + side / 2) * k, (y + side / 2) * k

    def disc(x, y, r, fill, dx=0.0, dy=0.0):
        a, b = c(x + dx, y + dy)
        d.ellipse((a - r * k, b - r * k, a + r * k, b + r * k), fill=fill)

    for x, y in ((-79.5, -79.5), (79.5, -79.5), (-79.5, 80.0), (79.5, 80.0), (-47.6, 64.5)):  # ghost discs of the moulding
        a, b = c(x, y)
        d.ellipse((a - 2.5 * k, b - 2.5 * k, a + 2.5 * k, b + 2.5 * k), outline=(180, 189, 196, 255), width=max(1, round(0.16 * k)))
    fields = [(front_holes(), 0), (port_holes(), 1)]
    for pts, _y in fields:
        for x, y in pts:
            disc(x, y, HOLE + 0.34, (222, 228, 232, 255), -0.06, -0.1)  # the pressed lip catches the light
            disc(x, y, HOLE + 0.16, (150, 160, 168, 255))
    for pts, spider in fields:
        for x, y in pts:
            disc(x, y, HOLE, (0, 0, 0, 0))
            if not spider:
                continue
            a, b = c(x, y)  # behind these holes stands a light plastic screen with three-armed webs
            for q in (90, 210, 330):
                t = math.radians(q)
                d.line((a, b, a + (HOLE - 0.05) * k * math.cos(t), b + (HOLE - 0.05) * k * math.sin(t)), fill=(134, 142, 146, 255), width=round(0.62 * k))
    for x, y, w, h, r in CUTS.values():
        a, b = c(x, y)
        d.rounded_rectangle((a - w * k / 2, b - h * k / 2, a + w * k / 2, b + h * k / 2), r * k, fill=(0, 0, 0, 0))
    return im


def latch_floor(k=11.6, w=147.5, h=39.5):
    """Floor of the handle's recess, with its own rows of holes."""
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (176, 185, 192, 255))
    d = art.ImageDraw.Draw(im)
    for r, fill in ((HOLE + 0.3, (198, 206, 212, 255)), (HOLE, (0, 0, 0, 0))):
        for x, y in latch_holes():
            a, b = (x + w / 2) * k, (y - 9.0 + h / 2) * k
            d.ellipse((a - r * k, b - r * k, a + r * k, b + r * k), fill=fill)
    for s in (-1, 1):  # where the legs run in
        a, b = (w / 2 + s * 66.5) * k, h / 2 * k
        d.rounded_rectangle((a - 6.2 * k, b - 15.4 * k, a + 6.2 * k, b + 15.4 * k), 6.2 * k, fill=(0, 0, 0, 0))
    return im


def strip(k=22):
    """Pale adhesive strip with the port icons, 136 x 6.4 mm; its middle lies at x = 1.0."""
    w, h = 136.0, 6.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (222, 224, 217, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.2 * k, fill=(222, 224, 217, 255))

    def put(pic, x):
        im.alpha_composite(pic, (round((x - 1.0 + w / 2) * k - pic.width / 2), round(im.height / 2 - pic.height / 2)))

    put(ga.ethernet(round(5.6 * k), INK), -56.8)
    put(ga.firewire(round(4.8 * k), INK), -32.1)
    put(ga.ball("1", round(2.8 * k), INK), -8.3)
    put(ga.usb(round(5.0 * k), INK).rotate(90, expand=True), 1.0)
    put(ga.ball("2", round(2.8 * k), INK), 10.5)
    put(phone(round(4.8 * k)), 30.3)
    dc = art.Image.new("RGBA", (round(5.0 * k), round(2.0 * k)), (*INK, 0))
    e = art.ImageDraw.Draw(dc)
    e.rectangle((0, 0.2 * k, 5.0 * k, 0.75 * k), fill=(*INK, 255))
    for i in range(3):
        e.rectangle((i * 1.75 * k, 1.2 * k, (i * 1.75 + 1.45) * k, 1.75 * k), fill=(*INK, 255))
    put(dc, 57.4)
    return im


def phone(s):
    """Modem icon: a handset leaning left, with a dotted and dashed line of data beside it."""
    im = art.Image.new("RGBA", (s, s), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    f = (*INK, 255)
    d.line([(s * 0.13, s * 0.34), (s * 0.2, s * 0.66), (s * 0.44, s * 0.88)], fill=f, width=round(s * 0.15), joint="curve")
    for x, y, a in ((0.2, 0.26, 65), (0.52, 0.86, 15)):
        q = [(x * s + (u * math.cos(math.radians(a)) - v * math.sin(math.radians(a))) * s, y * s + (u * math.sin(math.radians(a)) + v * math.cos(math.radians(a))) * s)
             for u, v in ((-0.13, -0.08), (0.13, -0.08), (0.13, 0.09), (-0.13, 0.09))]  # fmt: skip
        d.polygon(q, fill=f)
    w = max(2, round(s * 0.06))
    for t, ln in ((0.5, 0.0), (0.62, 0.1), (0.76, 0.0), (0.9, 0.1)):
        x, y = s * t, s * (0.5 - (t - 0.5) * 0.85)
        if ln:
            d.line((x - ln * s * 0.4, y - ln * s, x + ln * s * 0.4, y + ln * s), fill=f, width=w)
        else:
            r = s * 0.045
            d.ellipse((x - r, y - r, x + r, y + r), fill=f)
    return im


def bars(d, x, y, w, h, k, seed, ink=(28, 30, 34)):
    end = x + w
    while x < end:
        seed = (seed * 1103515245 + 12345) % 2**31
        b = (0.2, 0.42)[seed >> 16 & 1]
        d.rectangle((x * k, y * k, (x + b) * k, (y + h) * k), fill=ink)
        x += b + (0.22, 0.44)[seed >> 18 & 1]


def fit(s, w, k, ink, spec="Lato", low=1.0):
    """A line of print set to an exact width in millimetres; `low` below 1 makes the face wide."""
    p = art.text(s, spec, 80, ink, 0)
    return p.resize((round(w * k), max(1, round(p.height * low * w * k / p.width))), art.Image.LANCZOS)


def label(k=16):
    """Configuration label: neutral bar codes, no serial number, no Ethernet address."""
    w, h = 135.0, 7.1
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (236, 237, 235, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 0.9 * k, fill=(236, 237, 235, 255))
    bars(d, 3.0, 1.0, 42.5, 2.8, k, 5)
    bars(d, 85.4, 1.0, 45.5, 2.8, k, 9)
    ink = (30, 32, 36)
    for s, x, y, wd in (("- ASSEMBLED IN IRELAND -", 49.0, 0.8, 21.0), ("EMC# 1844", 75.0, 0.8, 7.6), ("450MHz/64M SDRAM/HD 20G/DVD-V/56K MDM", 48.4, 2.9, 33.2), ("Serial #:", 2.8, 4.5, 6.0), ("Ethernet ID:", 85.2, 4.5, 8.4)):
        im.alpha_composite(fit(s, wd, k, ink, "Nimbus Sans Narrow:bold"), (round(x * k), round(y * k)))
    return im


# the two characters of the Taiwanese mark, stroke by stroke in a unit square, y down
JIAN = [((0.0, 0.3), (0.42, 0.3)), ((0.21, 0.02), (0.21, 1.0)), ((0.2, 0.34), (0.0, 0.7)), ((0.23, 0.36), (0.4, 0.56)), ((0.7, 0.0), (0.44, 0.27)), ((0.7, 0.0), (1.0, 0.27)), ((0.57, 0.26), (0.85, 0.26)),
        ((0.49, 0.36), (0.67, 0.36), (0.67, 0.55), (0.49, 0.55), (0.49, 0.36)), ((0.76, 0.36), (0.94, 0.36), (0.94, 0.55), (0.76, 0.55), (0.76, 0.36)), ((0.6, 0.6), (0.56, 0.8), (0.44, 1.0)),
        ((0.58, 0.76), (0.7, 0.96)), ((0.86, 0.6), (0.82, 0.8), (0.72, 1.0)), ((0.84, 0.76), (1.0, 0.98))]  # fmt: skip
CI = [((0.0, 0.1), (0.42, 0.1)), ((0.2, 0.1), (0.14, 0.42), (0.0, 0.66)), ((0.12, 0.48), (0.37, 0.48), (0.37, 0.88), (0.12, 0.88), (0.12, 0.48)), ((0.56, 0.0), (0.63, 0.15)), ((0.88, 0.0), (0.8, 0.15)), ((0.46, 0.18), (1.0, 0.18)),
      ((0.6, 0.24), (0.49, 0.48), (0.64, 0.48), (0.48, 0.86), (0.68, 0.82)), ((0.62, 0.66), (0.71, 0.94)), ((0.88, 0.24), (0.77, 0.48), (0.92, 0.48), (0.76, 0.86), (0.96, 0.82)), ((0.9, 0.66), (1.0, 0.94))]  # fmt: skip


WIDE = ("Nimbus Sans", 0.84)  # the case print is a wide Helvetica


def approvals_shadow(k=12):
    """The rear print stands clear of the box and two lamps throw it there twice, soft."""
    from PIL import ImageChops, ImageFilter

    one = approvals(True, k).getchannel("A")
    out = art.Image.new("L", (round(90 * k), round(52 * k)), 0)
    for dx, dy, a in ((-5.6, -1.4, 0.30), (5.2, -1.0, 0.24)):
        lay = art.Image.new("L", out.size, 0)
        lay.paste(one, (round((8 + dx) * k), round((3 + dy) * k)))
        out = ImageChops.add(out, lay.filter(ImageFilter.GaussianBlur(0.45 * k)).point(lambda v, a=a: v * a))
    im = art.Image.new("RGBA", out.size, (86, 91, 96, 0))
    im.putalpha(out)
    return im


def apple_shadow(k=5, w=72.0):
    """Two soft shadows of the raised front apple on the box, one to each side."""
    from PIL import ImageChops, ImageFilter

    n = round(57.0 / 0.854 * k)
    out = art.Image.new("L", (round(w * k), round(w * k)), 0)
    for dx, dy, a in ((-4.2, -0.5, 0.30), (2.6, -0.8, 0.20)):
        lay = art.Image.new("L", out.size, 0)
        lay.paste(apple_art.apple_mask(n), (round((w / 2 + dx) * k - n / 2), round((w / 2 + dy) * k - n / 2)))
        out = ImageChops.add(out, lay.filter(ImageFilter.GaussianBlur(1.0 * k)).point(lambda v, a=a: v * a))
    im = art.Image.new("RGBA", out.size, (70, 76, 84, 0))
    im.putalpha(out)
    return im


def apple_line(n=200, ink=(206, 208, 208)):
    """Apple in outline only, as on the amplifier."""
    from PIL import ImageChops, ImageFilter

    m = apple_art.apple_mask(n)
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    im.putalpha(ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9))))
    return im


def approvals(shadow=False, k=24):
    """The white print on the rear: 74 x 46 mm, set line by line to the widths in the photo."""
    w, h = 74.0, 46.0
    ink = (96, 101, 106) if shadow else (232, 234, 235)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f = (*ink, 255)

    def mid(pic, x, y):
        im.alpha_composite(pic, (max(0, round((x + w / 2) * k - pic.width / 2)), max(0, round(y * k - pic.height / 2))))

    n = round(7.6 * k)
    a = art.Image.new("RGBA", (n, n), (*ink, 0))
    a.putalpha(apple_art.apple_mask(n))
    mid(a, 0, 3.7)
    mid(fit("Power Mac G4 Cube", 24.8, k, ink, "Nimbus Roman:medium"), 0.4, 11.7)
    for y, wd, s in ((15.0, 25.6, "Designed by Apple in California"), (16.9, 42.6, "Rated 28Vdc         8A Max.   Model Number: M7886"),
                     (20.1, 68.0, "Complies with the Canadian ICES-003 Class B specifications. This device complies"),
                     (21.9, 67.4, "with Part 15 of the FCC Rules. Operation is subject to the following two conditions:"),
                     (23.7, 68.8, "1) this device may not cause harmful interference, and 2) this device must accept any"),
                     (25.5, 65.6, "interference received, including interference that may cause undesired operation."),
                     (29.0, 72.0, "This product complies with the requirements of European Directives 73/23/EEC and 89/336/EEC."),
                     (31.8, 34.2, "Apparaten skall anslutas till jordat n\u00e4tuttag."),
                     (43.8, 35.4, "\u00a9 2000 Apple Computer, Inc. All rights reserved.")):  # fmt: skip
        mid(fit(s, wd, k, ink, *WIDE), 0, y)
    x0 = (-9.6 + w / 2) * k  # sign of direct current: a line over three dashes
    d.rectangle((x0, 16.35 * k, x0 + 3.0 * k, 16.55 * k), fill=f)
    for i in range(3):
        d.rectangle((x0 + 1.1 * i * k, 17.05 * k, x0 + (1.1 * i + 0.8) * k, 17.25 * k), fill=f)
    y = 37.6
    lw = round(0.28 * k)

    def r(x0, y0, x1, y1, rad=0.0, width=lw):
        d.rounded_rectangle(((x0 + w / 2) * k, y0 * k, (x1 + w / 2) * k, y1 * k), rad * k, outline=f, width=width)

    r(-32.8, y - 1.8, -18.2, y + 1.8)  # Taiwanese EMC mark
    for i, strokes in enumerate((JIAN, CI)):
        for q in strokes:
            d.line([((-32.1 + 2.7 * i + 2.3 * a + w / 2) * k, (y - 1.15 + 2.3 * b) * k) for a, b in q], fill=f, width=max(1, round(0.2 * k)), joint="curve")
    mid(fit("3892P905", 7.4, k, ink, "Nimbus Sans:bold", 0.86), -22.6, y)
    cx, cy = (-14.0 + w / 2) * k, (y - 0.9) * k  # CSA: an open ring, a large S and A joined in it
    d.arc((cx - 2.3 * k, cy - 2.3 * k, cx + 2.3 * k, cy + 2.3 * k), 32, 328, fill=f, width=round(0.42 * k))
    mid(fit("S", 1.75, k, ink, "Nimbus Sans:bold"), -14.65, y - 0.9)
    mid(fit("A", 2.0, k, ink, "Nimbus Sans:bold"), -12.95, y - 0.9)
    d.ellipse((cx + 2.4 * k, cy - 0.7 * k, cx + 3.8 * k, cy + 0.7 * k), outline=f, width=max(1, round(0.13 * k)))
    mid(fit("R", 0.62, k, ink, "Nimbus Sans:bold"), -10.9, y - 0.9)
    mid(fit("NRTL/C", 4.4, k, ink, *WIDE), -14.0, y + 2.1)
    mid(fit("LR45149", 5.2, k, ink, *WIDE), -14.0, y + 3.4)
    x0, y0 = (-9.0 + w / 2) * k, (y - 2.6) * k  # FCC: F, a large C and a small one inside it
    for box in ((0, 0, 0.75, 4.0), (0, 0, 2.5, 0.75), (0, 1.6, 2.2, 2.3)):
        d.rectangle([x0 + box[0] * k, y0 + box[1] * k, x0 + box[2] * k, y0 + box[3] * k], fill=f)
    for rad, wd in ((2.05, 0.66), (0.98, 0.5)):
        x, z = x0 + 4.5 * k, y0 + 2.0 * k
        d.arc((x - rad * k, z - rad * k, x + rad * k, z + rad * k), 42, 318, fill=f, width=round(wd * k))
    mid(fit("Tested to comply", 8.0, k, ink, "Nimbus Sans:bold", 0.84), 2.6, y - 1.0)
    mid(fit("with FCC standards", 9.4, k, ink, "Nimbus Sans:bold", 0.84), 3.3, y + 0.3)
    mid(fit("FOR HOME OR OFFICE USE", 14.6, k, ink, *WIDE), -1.6, y + 2.4)
    for q in (11.6, 15.6):  # CE: two open rings, the second with its tongue
        cx, cy = (q + w / 2) * k, y * k
        d.arc((cx - 2.5 * k, cy - 2.5 * k, cx + 2.5 * k, cy + 2.5 * k), 90, 270, fill=f, width=round(0.62 * k))
        for s in (-1, 1):
            d.rectangle((cx - 0.02 * k, cy + s * 2.19 * k - 0.31 * k, cx + 0.45 * k, cy + s * 2.19 * k + 0.31 * k), fill=f)
        if q > 12:
            d.rectangle((cx - 2.2 * k, cy - 0.31 * k, cx + 0.1 * k, cy + 0.31 * k), fill=f)
    r(18.4, y - 2.5, 25.4, y + 2.5, 0.8)
    r(19.1, y - 1.8, 24.7, y + 1.8, 0.4)
    for q, z0 in (([(19.7, -1.15), (20.35, 1.15), (21.35, -1.15)], 0), ([(23.95, -1.15), (23.75, 1.15)], 0)):  # V and I
        d.line([((a + w / 2) * k, (y + z0 + b) * k) for a, b in q], fill=f, width=round(0.42 * k), joint="curve")
    cx, cy = (22.5 + w / 2) * k, y * k  # the large C with a small one in it
    for rad, wd in ((1.2, 0.4), (0.5, 0.3)):
        d.arc((cx - rad * k, cy - rad * k, cx + rad * k, cy + rad * k), 45, 315, fill=f, width=round(wd * k))
    cx = (30.4 + w / 2) * k  # C-tick: a heavy open C, its lower arm running out into the tick
    d.arc((cx - 2.3 * k, cy - 2.3 * k, cx + 2.3 * k, cy + 2.3 * k), 30, 325, fill=f, width=round(1.0 * k))
    d.line([(cx - 0.6 * k, cy - 0.4 * k), (cx + 0.2 * k, cy + 0.6 * k), (cx + 2.3 * k, cy - 1.3 * k)], fill=f, width=round(0.7 * k), joint="curve")
    return im


def tinted_apple(n, top, low, pin=105):
    """Apple in translucent slate, a little darker in the middle as over the dark pin behind it."""
    im = art.Image.new("RGBA", (n, n), (*top, 0))
    d = art.ImageDraw.Draw(im)
    for y in range(n):
        t = y / n
        d.line((0, y, n, y), fill=(*(round(a + (b - a) * t) for a, b in zip(top, low, strict=True)), 255))
    glow = art.Image.new("L", (64, 64), 0)
    for j in range(64):
        for i in range(64):
            q = min(1.0, math.hypot(i - 30, (j - 38) * 1.05) / 24)
            glow.putpixel((i, j), round(pin * (1 - q * q)))
    im.paste(art.Image.new("RGBA", (n, n), (22, 32, 48, 255)), (0, 0), glow.resize((n, n), art.Image.BICUBIC))
    im.putalpha(apple_art.apple_mask(n))
    return im


def power(k=40, ink=(236, 238, 238)):
    n = 9 * k
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    c, r, w = n / 2, 2.9 * k, round(0.6 * k)
    d.arc((c - r, c - r, c + r, c + r), -58, 238, fill=(*ink, 255), width=w)
    d.rounded_rectangle((c - w / 2, c - 3.4 * k, c + w / 2, c - 0.2 * k), w / 2, fill=(*ink, 255))
    return im


def sun(k=30, ink=(96, 104, 112)):
    """Brightness symbol of the display."""
    n = 7 * k
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    c = n / 2
    d.ellipse((c - 1.1 * k, c - 1.1 * k, c + 1.1 * k, c + 1.1 * k), outline=(*ink, 255), width=round(0.42 * k))
    for i in range(8):
        t = math.pi / 4 * i
        d.line((c + 1.8 * k * math.cos(t), c + 1.8 * k * math.sin(t), c + 2.9 * k * math.cos(t), c + 2.9 * k * math.sin(t)), fill=(*ink, 255), width=round(0.42 * k))
    return im


def dim(pic):
    """Contact field as it looks here: near black, the edges of the holes hardly lighter."""
    return pic.convert("L").point(lambda v: 8 + v * 0.3).convert("RGB")


def card_print(k=30):
    """Monitor sign and rating, engraved in the bracket of the graphics card; 9 x 9.4 mm."""
    ink = (250, 250, 248)
    im = art.Image.new("RGBA", (9 * k, round(9.4 * k)), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    w = round(0.36 * k)
    d.rectangle((2.6 * k, 0.4 * k, 6.4 * k, 3.4 * k), outline=(*ink, 255), width=w)
    for x in (1.2, 7.8):
        d.line((x * k, 0.4 * k, x * k, 3.4 * k), fill=(*ink, 255), width=w)
    for s, y, wd in (("Rated", 4.2, 4.4), ("28V DC", 5.9, 5.4), ("4A Max.", 7.6, 5.8)):
        p = fit(s, wd, k, ink)
        im.alpha_composite(p, (round(4.5 * k - p.width / 2), round(y * k)))
    return im


def torx(k=40):
    n = 5 * k
    im = art.Image.new("RGBA", (n, n), (28, 26, 24, 0))
    d = art.ImageDraw.Draw(im)
    pts = []
    for i in range(60):
        t = 2 * math.pi * i / 60
        r = (1.75 + 0.42 * math.cos(6 * t)) * k
        pts.append((n / 2 + r * math.cos(t), n / 2 + r * math.sin(t)))
    d.polygon(pts, fill=(30, 28, 26, 255))
    return im


def dc_face(k=30):
    """Power socket: a black face, four holes and the key at the front."""
    n = round(11.2 * k)
    im = art.Image.new("RGB", (n, n), (26, 27, 29))
    d = art.ImageDraw.Draw(im)
    c = n / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = c + sx * 1.75 * k, c + (sy * 1.75 + 0.3) * k
            for r, q in ((1.2, (138, 139, 140)), (0.84, (6, 6, 7))):
                d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=q)
    d.rectangle((c - 1.2 * k, 0.2 * k, c + 1.2 * k, 1.5 * k), fill=(5, 5, 6))
    for q in (-1, 1):
        d.rectangle((c + q * 4.9 * k - 0.4 * k, c - 1.1 * k, c + q * 4.9 * k + 0.4 * k, c + 1.1 * k), fill=(5, 5, 6))
    return im


def dots(w, h, pitch, r, base, hole, k, stagger=True, lip=None):
    """Perforated strip, w x h mm, holes staggered."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), base)
    d = art.ImageDraw.Draw(im)
    dy = pitch * (0.866 if stagger else 1.0)
    ny = int((h - 2 * r - 0.6) / dy) + 1
    for j in range(ny):
        y = h / 2 + (j - (ny - 1) / 2) * dy
        nx = int((w - 2 * r - 0.8 - (pitch / 2 if stagger else 0)) / pitch) + 1
        off = (pitch / 4 if j % 2 else -pitch / 4) if stagger else 0.0
        for i in range(nx):
            x = w / 2 + (i - (nx - 1) / 2) * pitch + off
            if stagger and abs(x - w / 2) > w / 2 - h / 2:  # round ends
                if math.hypot(abs(x - w / 2) - (w / 2 - h / 2), y - h / 2) > h / 2 - r - 0.2:
                    continue
            if lip:
                d.ellipse(((x - r - 0.2) * k, (y - r - 0.1) * k, (x + r + 0.1) * k, (y + r + 0.25) * k), fill=lip)
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=hole)
    return im


def brick_top(low=False, k=8, w=153.5, h=104.0):
    """The adapter seen from above or below: two fields of 33 columns, eleven rows each on top and ten below."""
    base, rows = (185, 189, 191), 10 if low else 11
    im = art.Image.new("RGB", (round(w * k), round(h * k)), base)
    d = art.ImageDraw.Draw(im)
    for s in (-1, 1):
        for j in range(rows):
            y = h / 2 + s * (6.95 + 3.81 * (j + 11 - rows))
            for i in range(33):
                x = w / 2 + (i - 16) * 3.81
                d.ellipse(((x - 1.0) * k, (y - 0.95) * k, (x + 1.0) * k, (y + 1.1) * k), fill=(206, 209, 210))
                d.ellipse(((x - 0.86) * k, (y - 0.86) * k, (x + 0.86) * k, (y + 0.86) * k), fill=(56, 60, 63))
    if low:
        ink = (222, 225, 226)
        for x, y, wd, t in ((-38, -6.4, 27, "Apple 205W Power Adapter"), (-33.5, -3.6, 36, "Designed by Apple in California"), (-36, -0.8, 31, "Assembled in Thailand"),
                            (-34.5, 2.0, 34, "Model Number: M5849"), (18, -4.6, 44, "Input: AC 100-240V 5A 50-60Hz"), (13, -1.4, 34, "Output: 28V DC 8.125A")):  # fmt: skip
            p = fit(t, wd, k, ink, *WIDE)
            im.paste(p, (round((w / 2 + x) * k - p.width / 2), round((h / 2 + y) * k - p.height / 2)), p)
    return im


def airslot(k=12, w=148.0, h=15.0):
    """Floor of the slot over the drive as one sees it through the acrylic: rear row of holes whole, a sliver of the second,
    the rest hidden by mirrored light. The metal below has three whole rows. Rear edge up."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (150, 155, 159))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, w * k, 1.2 * k), fill=(216, 220, 222))
    d.rectangle((0, 1.2 * k, w * k, 3.6 * k), fill=(104, 109, 114))
    d.rectangle((0, 3.6 * k, w * k, 4.4 * k), fill=(196, 200, 203))
    r = 1.6
    for y, off in ((9.9, 0.5), (6.9, 0.0)):
        n = 31 if not off else 32
        for i in range(n):
            x = w / 2 + (i - (n - 1) / 2) * 4.3
            d.ellipse(((x - r - 0.2) * k, (y - r - 0.1) * k, (x + r + 0.2) * k, (y + r + 0.25) * k), fill=(186, 190, 194))
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(12, 13, 14))
    for i in range(round((h - 8.9) * k)):  # the near wall mirrors the room
        t = i / ((h - 8.9) * k)
        c = 200 + 26 * math.sin(t * 9) - 40 * max(0.0, t - 0.7)
        d.line((0, 8.9 * k + i, w * k, 8.9 * k + i), fill=(round(c - 6), round(c - 2), round(c)))
    return im


def band(k=8, w=172.0, h=6.0):
    """Edge of the raised silver top, where the slab mirrors the room in broken bright and dark dashes."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (146, 151, 155))
    d = art.ImageDraw.Draw(im)
    for a, b, up in gl.flash(w, 33, 4, 24):
        y = 1.0 + 2.6 * ((a * 3.7) % 1)
        c = (222, 226, 228) if up else (84, 90, 96)
        d.polygon([(a * k, (y + 0.8) * k), ((a + 2) * k, y * k), (b * k, y * k), ((b - 2) * k, (y + 1.5) * k)], fill=c)
    d.rectangle((0, 0, w * k, 0.5 * k), fill=(206, 210, 213))
    d.rectangle((0, (h - 0.7) * k, w * k, h * k), fill=(70, 75, 80))
    from PIL import ImageFilter

    return im.filter(ImageFilter.GaussianBlur(0.22 * k))


def satin(n=256):
    """Satin of the silver box from its foot (bottom) to the top: slightly darker above."""
    im = art.Image.new("RGB", (16, n))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        t = i / (n - 1)
        q = round(148 + 22 * (3 * t * t - 2 * t**3))
        d.line((0, i, 16, i), fill=(q - 3, q + 1, q + 4))
    return im


def turned(k=40):
    """Face of a turned steel disc: the lathe's sheen as two bright and two dark wedges."""
    from PIL import ImageFilter

    n = 10 * k
    im = art.Image.new("L", (n, n))
    px = im.load()
    for j in range(n):
        for i in range(n):
            t = math.atan2(j - n / 2, i - n / 2)
            px[i, j] = round(150 + 78 * math.cos(2 * t - 0.9) ** 3 + 18 * math.cos(6 * t))
    im = im.filter(ImageFilter.GaussianBlur(1)).convert("RGB")
    art.ImageDraw.Draw(im).ellipse((0.2 * k, 0.2 * k, n - 0.2 * k, n - 0.2 * k), outline=(232, 234, 235), width=round(0.3 * k))
    return im


def fine_print(k=14):
    """Small print below the grommet of the display; too small to read in any photo, so it is only grey lines."""
    im = art.Image.new("RGBA", (60 * k, 7 * k), (110, 118, 126, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((21 * k, 0, 39 * k, 2.6 * k), 0.5 * k, fill=(212, 215, 216, 255))
    rows = ((3.6, 6, 54), (4.8, 10, 50), (6.0, 18, 42))
    for y, a, b in rows:
        x = a
        while x < b:
            e = min(b, x + 1.2 + (x * 7 % 5) * 0.5)
            d.rectangle((x * k, y * k, e * k, (y + 0.55) * k), fill=(96, 104, 112, 120))
            x = e + 0.7
    return im


def ribs(w, h, k=7):
    """Pinstripes of the display's bezel, running across."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (172, 176, 180))
    d = art.ImageDraw.Draw(im)
    y = 0.0
    while y < h:
        d.rectangle((0, y * k, w * k, (y + 0.9) * k), fill=(154, 159, 165))
        y += 2.4
    return im


def amp_face(k=40):
    """End of the amplifier: black, with the headphone socket."""
    im = art.Image.new("RGB", (30 * k, 10 * k), (17, 19, 22))
    d = art.ImageDraw.Draw(im)
    for r, c in ((2.9, (214, 210, 194)), (1.75, (150, 144, 124)), (1.45, (40, 38, 33))):
        d.ellipse((15 * k - r * k, 5 * k - r * k, 15 * k + r * k, 5 * k + r * k), fill=c)
    return im


def artwork(a, outline):
    out = {"glass": gl.artwork(a, outline)}
    at = art.Atlas(3072, 2800, bg=(120, 126, 130, 255), pad=6)
    dt = art.Atlas(3072, 3300, pad=6)
    pt = art.Atlas(2048, 2560, bg=(194, 202, 208, 255), pad=6)

    waiting = []

    def put(name, pic, atlas=None):
        if not atlas:  # decals go in by height, so that the shelves pack well
            waiting.append((name, pic))
            return
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("plate", plate(), pt)
    put("latchfloor", latch_floor(), pt)
    r = pt.add(art.Image.new("RGB", (40, 40), (194, 202, 208)))
    out["paint"] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    r = pt.add(art.Image.new("RGB", (40, 40), (168, 177, 184)))
    out["paintd"] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.save(f"{a}/g4cube_plate.png")

    put("bezel", ribs(12, 319, 3), at)  # stretched sideways
    put("brick", brick_top(), at)
    put("bricklow", brick_top(True, 6), at)
    put("de15", dim(ga.vga_face()), at)
    put("adc", dim(ga.adc_face()), at)
    put("dcface", dc_face(), at)
    put("ampface", amp_face(), at)
    put("airslot", airslot(), at)
    put("band", band(), at)
    put("satin", satin(), at)
    put("turned", turned(), at)
    put("dvtop", dots(290, 16, 4.6, 1.45, (180, 186, 191), (34, 38, 42), 8), at)
    put("dvlow", dots(114, 18, 5.4, 1.7, (180, 186, 191), (34, 38, 42), 8), at)
    out["swatch"] = {}
    for n, c in (SWATCH | pro.SWATCH).items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[art] sheet filled to", at.y + at.shelf, "of", at.im.height)
    at.im.convert("RGB").save(f"{a}/g4cube_sheet.png")

    put("approvals", approvals())
    put("approvals_sh", approvals_shadow())
    put("apple_shadow", apple_shadow())
    put("apple_line", apple_line())
    put("strip", strip())
    put("label", label())
    put("apple_front", tinted_apple(900, (70, 85, 104), (79, 95, 115), 30))
    put("apple_rear", tinted_apple(420, (98, 118, 140), (110, 130, 152), 60))
    put("apple_dark", tinted_apple(260, (62, 72, 84), (74, 86, 100)))
    put("apple_brick", tinted_apple(220, (204, 206, 201), (204, 206, 201), 0))
    put("power", power())
    put("dpower", power(30, (96, 104, 112)))
    put("sun", sun())
    put("cardprint", card_print())
    put("torx", torx())
    put("fineprint", fine_print())
    put("cross", ga.cross())
    pro.prints(put)
    for name, pic in sorted(waiting, key=lambda q: -q[1].height):
        put(name, pic, dt)
    print("[art] decals filled to", dt.y + dt.shelf, "of", dt.im.height)
    dt.im.save(f"{a}/g4cube_decals.png")
    pro.ramp(a)
    out["prokey"] = pro.legends(a)
    return out
