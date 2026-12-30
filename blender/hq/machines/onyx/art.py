"""Printed matter and surface tiles of the SGI Onyx rack, drawn (never copied) after the photos in sources.md.

Wording that cannot be read in any photo is left out, not invented."""

import math

import art
import ports as pt
import sgi_art

from machines.onyx import band as onyx_band, marks as onyx_marks

OBL, BOLD = "Helvetica:oblique", "Helvetica:bold:oblique"
INK = (22, 22, 24)
K = 7  # pixels a millimetre on the printed panels


def word(polys, width_mm, ppm, colour):
    """Traced words, `width_mm` wide."""
    from PIL import ImageFilter

    ss = 4
    k = width_mm * ppm * ss / 1000
    hi = max(y for _, p in polys for _, y in p)
    im = art.Image.new("L", (round(1000 * k) + 4 * ss, round(hi * k) + 4 * ss), 0)
    d = art.ImageDraw.Draw(im)
    for on, p in polys:
        d.polygon([(x * k + 2 * ss, y * k + 2 * ss) for x, y in p], fill=255 if on else 0)
    im = im.filter(ImageFilter.GaussianBlur(0.42 * ppm * ss)).point(lambda v: min(255, max(0, (v - 96) * 4)))  # takes the wobble of the trace out
    im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


class Sheet:
    """See-through print for a panel, millimetres from its top left corner."""

    def __init__(self, w, h, k=K, bg=(*INK, 0)):
        self.k = k * 2
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, s, x, y, mm=2.5, spec=OBL, anchor="mm", fill=(*INK, 255)):
        self.d.text((x * self.k, y * self.k), s, font=art.font(spec, mm * self.k * 1.38), fill=fill, anchor=anchor)

    def line(self, pts, t=0.35):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=(*INK, 255), width=round(t * self.k), joint="miter")

    def tag(self, s, x, y, w, h=5.0, mm=2.6):
        k = self.k
        self.d.rounded_rectangle(((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k), 0.7 * k, fill=(250, 250, 246, 255), outline=(150, 148, 140, 255), width=round(0.25 * k))
        self.text(s, x, y, mm)

    def done(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)


def main_io():
    """Main I/O panel, places from the photo of the open rear (1.73 pixels a millimetre)."""
    s = Sheet(306, 62)

    def p(x, y):
        return (x - 103) / 1.73, (y - 1013) / 1.73

    s.tag("EBus 11", *p(134, 1036), 16)
    s.text("Parallel", *p(206, 1069))
    s.tag("plp11", *p(234.5, 1069), 12)
    s.text("In", *p(182, 1081))
    s.text("Out", *p(260, 1081))
    for a, b in ((163, 176), (188, 201), (219, 250), (270, 300)):
        out = a if a in (163, 219) else b
        s.line([p(out, 1086), p(out, 1081), p(b if out == a else a, 1081)])
    for n, x in zip("010123", (172, 194, 226, 248, 270, 292)):
        s.text(n, *p(x, 1106), 2.2)
    s.text("Interrupts", *p(231, 1114.5))
    s.line([p(163, 1108), p(163, 1115), p(213, 1115)])
    s.line([p(250, 1114.5), p(300, 1114.5), p(300, 1108)])
    s.text("Network", *p(346, 1064))
    s.text("et0", *p(346, 1071))
    s.text("Serial RS422", *p(352, 1102))
    s.text("tty_4", *p(352, 1110))
    for x, n in ((456, "tty_3"), (527, "tty_2")):
        s.line([p(x - 6, 1030), p(x - 1, 1030), p(x - 1, 1049)])
        s.line([p(x - 6, 1098), p(x - 1, 1098), p(x - 1, 1079)])
        for i, t in enumerate(("Serial", "RS232", n)):
            s.text(t, *p(x, 1056 + 7.4 * i), 2.3)
    for x in (423, 489):
        s.text("peripheral", *p(x, 1103))
        s.text("power", *p(x, 1111))
    for i, t in enumerate(("System", "Console", "tty_1")):
        s.text(t, *p(599, 1034 + 7.6 * i))
    s.text("Keyboard", *p(557, 1097))
    return s.done()


# InfiniteReality graphics panel, mm from its left edge (rows: from its top edge), all from rack-rcc2io2.jpg
IR = {"up": (28.0, 143.5, 242.0, 276.1), "low": (112.5, 143.5, 242.0, 276.5), "sv": 52.6, "stereo": 37.2, "phono": 80.9, "w3": 193.0, "rows": (23.5, 45.0)}


def ir_io():
    """Its lettering: places from the photo, wording from SGI's drawing 2-5, which the photo's blurred words agree with."""
    s = Sheet(302, 64)
    for x, y, n in ((28, 14.0, "Swap Ready"), (53, 13.9, "S-Video"), (143.5, 14.6, "Genlock In"), (193, 14.6, "Chan 0"), (242, 14.4, "H/C Sync 0"), (276.3, 14.4, "V Sync 0"),
                    (37.2, 36.6, "Stereo"), (80.9, 36.6, "Cmpst B"), (112.5, 36.6, "Cmpst A"), (143.5, 36.4, "Genlock Out"), (193, 36.2, "Chan 1"), (242, 36.0, "H/C Sync 1"), (276.5, 36.0, "V Sync 1")):  # fmt: skip
        s.text(n, x, y, 2.3)
    return s.done()


def slots():
    """Numbered strip over the I/O panel of card cage 2; what stands under the numbers is drawn only where it can be read."""
    s = Sheet(414, 11, 5, (214, 212, 202, 255))
    for n, x in zip(("01", "03", "05", "07", "09", *(str(i) for i in range(11, 22))),
                    (121, 191, 260, 330, 399, 468, 503, 538, 572, 606, 640, 675, 709, 742, 776, 810)):  # fmt: skip
        s.text(n, (x - 107) / 1.73, 3.6, 4.0, BOLD)
    s.text("MC only", 8.1, 8.6, 2.6)
    s.text("1st IO", (468 - 107) / 1.73, 8.6, 2.6)
    s.text("VCAM", (503 - 107) / 1.73, 8.6, 2.6)
    s.line([((623 - 107) / 1.73, 7.2), ((817 - 107) / 1.73, 7.2)], 0.3)
    return s.done()


def slots_front():
    """Strip over card cage 1. Four entries at its left cannot be read and are left out."""
    s = Sheet(384, 10, 5, (208, 208, 204, 255))
    for n, f in (("10", 0.49), ("08", 0.587), ("06", 0.687), ("04", 0.79), ("02", 0.9)):
        s.text(n, 384 * f, 3.4, 4.0, BOLD)
    s.line([(384 * 0.475, 7.4), (384 * 0.915, 7.4)], 0.3)
    return s.done()


def caution():
    s = Sheet(74, 17, 8, (222, 220, 212, 255))
    s.text("CAUTION", 37, 3.4, 3.0, BOLD)
    s.text("Operation without this cover will cause", 37, 8.0, 2.7)
    s.text("system overheating and shutdown.", 37, 12.2, 2.7)
    return s.done()


def simple(lines, w, h, mm, bg=(*INK, 0), spec=OBL, k=8):
    s = Sheet(w, h, k, bg)
    n = len(lines)
    for i, t in enumerate(lines):
        s.text(t, w / 2, h / 2 + (i - (n - 1) / 2) * mm * 1.55, mm, spec)
    return s.done()


def controller():
    """Signs of the system controller, 146 x 64 mm: over the lamps, the keys and round the key switch (guide, figures 2-3 and 2-14)."""
    s, w = Sheet(146, 64, 7), (226, 226, 222, 255)

    def ln(pts, t=0.7):
        s.d.line([(x * s.k, y * s.k) for x, y in pts], fill=w, width=round(t * s.k), joint="curve")

    def box(x, y, a, b, fill=None):
        s.d.rectangle([v * s.k for v in (x - a, y - b, x + a, y + b)], outline=w, fill=fill, width=round(0.6 * s.k))

    ln([(25, 18), (25, 8), (31, 8), (31, 13), (25, 13)])  # flag: fault
    s.d.ellipse([v * s.k for v in (50, 11, 54, 15)], outline=w, width=round(0.7 * s.k))  # rays: power
    for i in range(8):
        c, q = math.cos(math.pi * i / 4), math.sin(math.pi * i / 4)
        ln([(52 + 3.2 * c, 13 + 3.2 * q), (52 + 5.4 * c, 13 + 5.4 * q)])
    y = 55
    box(12, y, 4, 5)  # menu, scroll up, scroll down, execute
    for d in (-2.6, -0.9, 0.9, 2.6):
        ln([(9.6, y + d), (14.4, y + d)], 0.6)
    for x, way in ((30, -1), (48, 1)):
        box(x, y, 4.4, 5)
        ln([(x, y - 3 * way), (x, y + 3 * way)], 0.8)
        ln([(x - 2, y + 1 * way), (x, y + 3.2 * way), (x + 2, y + 1 * way)], 0.8)
    ln([(66, y - 6), (72, y), (66, y + 6), (60, y), (66, y - 6)])
    ln([(68, y - 2), (68, y + 1), (64, y + 1), (65.4, y - 0.6)], 0.6)
    x, z = 112, 53  # the key's middle; off, on, manager
    s.d.ellipse([v * s.k for v in (x - 21, z - 21, x - 15, z - 15)], outline=w, width=round(0.7 * s.k))
    ln([(x, z - 27), (x, z - 21)], 0.8)
    ln([(x + 14, z - 14), (x + 20, z - 20), (x + 23, z - 20.5), (x + 20.6, z - 23.2)], 1.3)  # the wrench; the hand that holds it is too small to draw
    return s.done()


def small_print():
    """Label of the SCSI boxes: two lines of print too small to read, drawn as grey marks and no letters."""
    import random

    s, rnd = Sheet(76, 21, 6, (240, 234, 236, 255)), random.Random(4)
    s.d.rectangle([v * s.k for v in (34, 3.4, 42, 4.4)], fill=(150, 146, 150, 255))
    for y, x0, x1 in ((10, 10, 66), (15.5, 7, 69)):
        x = x0
        while x < x1:
            w = rnd.uniform(2, 6)
            s.d.rectangle([v * s.k for v in (x, y, min(x + w, x1), y + 1.3)], fill=(150, 146, 150, 255))
            x += w + 1.2
    return s.done()


def rating():
    s = Sheet(41, 13.5, 10, (206, 208, 214, 255))
    s.text("AC 208-230V", 20, 4.0, 3.3, "Helvetica")
    s.text("24A 50/60 Hz", 20, 8.6, 3.3, "Helvetica")
    return s.done()


def badge():
    """Option badge of the lower door: a cube and light lettering on purple."""
    s = Sheet(70.5, 15.5, 12, (174, 122, 212, 255))
    k = s.k
    s.d.rectangle((0.5 * k, 0.5 * k, 70 * k, 15 * k), outline=(214, 184, 232, 255), width=round(0.4 * k))
    c = sgi_art.cube_flat(round(8.4 * k), (244, 236, 250))
    s.im.paste(c, (round(3 * k), round(3.5 * k)), c)
    f = (246, 240, 250, 255)
    size = 5.6
    size *= 53.5 / (art.font(OBL, size * k * 1.38).getlength("InfiniteReality") / k)  # from the cube to the right end, as the blurred word fills it
    s.text("InfiniteReality", 14, 7.6, size, OBL, "lm", f)
    return s.done()


def scsi68():
    s = [(0, 0, 41.6, 4.9, (12, 12, 13))]
    for i in range(34):
        x = (i - 16.5) * 1.27 * 0.96
        s += [(x, z, 0.5, 0.9, (150, 132, 88)) for z in (1.15, -1.15)]
    return pt.face_art(42.8, 6.6, slots=s)


def sirius(n=7):
    """Green seven-way coaxial socket of the Sirius Video board."""
    im = pt.face_art(58, 9.6, coax=[((i - 3) * 7.6, 0, 2.5) for i in range(n)], bg=(26, 118, 70))
    d = art.ImageDraw.Draw(im)
    for i in range(n):  # broad gilt contacts
        x, z = (29 + (i - 3) * 7.6) * pt.PPM, 4.8 * pt.PPM
        d.ellipse((x - 1.9 * pt.PPM, z - 1.9 * pt.PPM, x + 1.9 * pt.PPM, z + 1.9 * pt.PPM), fill=(196, 160, 96))
        d.ellipse((x - 0.8 * pt.PPM, z - 0.8 * pt.PPM, x + 0.8 * pt.PPM, z + 0.8 * pt.PPM), fill=(40, 30, 16))
    return im


def din8():
    """Powered peripheral socket: seven pins round one, key at the top."""
    p = [(4.6 * math.cos(math.radians(a)), 4.6 * math.sin(math.radians(a)), 0.85) for a in (0, 45, 135, 180, 225, 270, 315)]
    return pt.face_art(18, 18, [*p, (0, 0, 0.85)], [(0, 7.6, 3.0, 2.0, (6, 6, 7))])


def svideo():
    return pt.face_art(9.6, 9.6, [(-1.7, 1.6, 0.55), (1.7, 1.6, 0.55), (-3.2, -0.6, 0.55), (3.2, -0.6, 0.55)], [(0, -3.0, 2.2, 1.0, (6, 6, 7))])


def w3():
    """13W3 as SGI draws it on this panel: one coaxial contact at the viewer's left, ten pins, two coaxial contacts."""
    pins = [((i - 2) * 2.77 - 2.9, 1.42, 0.6) for i in range(5)] + [((i - 2) * 2.77 - 2.9 + 1.4, -1.42, 0.6) for i in range(5)]
    im = pt.face_art(39.3, 8.7, pins, coax=((-16.2, 0, 2.3), (9.4, 0, 2.3), (16.2, 0, 2.3)))
    d = art.ImageDraw.Draw(im)
    for x, z, r in (*((x, z, 0.62) for x, z, _ in pins), *((x, 0, 1.5) for x in (-16.2, 9.4, 16.2))):  # gilt contacts, bright in the photo
        c = ((19.65 + x) * pt.PPM, (4.35 - z) * pt.PPM)
        d.ellipse((c[0] - r * pt.PPM, c[1] - r * pt.PPM, c[0] + r * pt.PPM, c[1] + r * pt.PPM), fill=(206, 164, 96))
        if r > 1:
            d.ellipse((c[0] - 0.6 * pt.PPM, c[1] - 0.6 * pt.PPM, c[0] + 0.6 * pt.PPM, c[1] + 0.6 * pt.PPM), fill=(40, 30, 16))
    return im


def cross():
    f = art.Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(f)
    d.rectangle((40, 10, 56, 86), fill=(24, 24, 26, 235))
    d.rectangle((10, 40, 86, 56), fill=(24, 24, 26, 235))
    return f.rotate(24, art.Image.BICUBIC).resize((48, 48), art.Image.LANCZOS)


def rfi():
    """Conductive cloth pressed on the blank inserts: fine mottled weave."""
    import numpy as np

    n = onyx_band._noise(400, 1280, 0, 2, 2, 21) * 7 + onyx_band._noise(400, 1280, 0, 90, 90, 22) * 4
    g = (204 + n).clip(0, 255)[..., None] * np.array((1, 1.0, 0.97))
    return art.Image.fromarray(g.astype("uint8")).resize((200, 640), art.Image.LANCZOS)


def tiles(a):
    """Surface tiles, 180 mm square and seamless: zinc, chromate, sparkling powder paint and the pierced sheets."""
    import numpy as np

    n = 768
    # zinc: spangle, fine upright brushing, faint stains, a few scratches
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:n, 0:n]
    best, who = np.full((n, n), 1e9), np.zeros((n, n), int)
    for i, (px, py) in enumerate(rng.uniform(0, n, (420, 2))):
        dx, dy = np.abs(xx - px), np.abs(yy - py)
        e = np.minimum(dx, n - dx) ** 2 + np.minimum(dy, n - dy) ** 2
        who[e < best] = i
        best = np.minimum(e, best)
    noise = onyx_band._noise
    g = 216 + rng.uniform(-2.5, 2.5, 420)[who] + noise(n, n, 90, 60, 1.2, 32) * 4.5 + noise(n, n, 0, 110, 80, 33) * 3 + noise(n, n, 20, 40, 26, 36) * 1.2 + noise(n, n, 0, 3, 3, 35) * 2
    lay = art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(lay)
    for _ in range(46):
        x, y, t, h = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, math.pi), rng.uniform(20, 120)
        bend = rng.uniform(-0.5, 0.5)
        pts = [(x + h * u * math.cos(t + bend * u), y + h * u * math.sin(t + bend * u)) for u in (0, 0.25, 0.5, 0.75, 1)]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                d.line([(a + ox, b + oy) for a, b in pts], fill=int(rng.uniform(30, 110)), width=1)
    g += np.asarray(lay, float) * 0.42
    art.Image.fromarray(np.dstack([g * 0.99, g * 0.995, g]).clip(0, 255).astype("uint8")).save(f"{a}/onyx_zinc.png")
    # powder paint and moulded plastic: fine dark grain with small dim glints, strongest where the camera's flash hits them
    rng = np.random.default_rng(5)
    g = 49 + onyx_band._noise(1024, 1024, 0, 3, 3, 34) * 4
    glint = rng.random((1024, 1024)) < 0.006
    g[glint] += rng.uniform(14, 52, int(glint.sum()))
    art.Image.fromarray(np.dstack([g * 1.01, g, g]).clip(0, 255).astype("uint8")).save(f"{a}/onyx_paint.png")
    ss = 2
    im = art.Image.new("L", (1080 * ss, 1080 * ss), 226)
    d = art.ImageDraw.Draw(im)
    k = 6 * ss
    for r in range(40 + 1):
        for c in range(36 + 1):
            x, y = (c * 5 + (2.5 if r % 2 else 0)) * k, r * 4.5 * k
            d.ellipse((x - 2.05 * k, y - 2.05 * k, x + 2.05 * k, y + 2.05 * k), fill=14)
    im.resize((1080, 1080), art.Image.LANCZOS).convert("RGB").save(f"{a}/onyx_mesh.png")


# plain colours of small parts: a patch each in the printed sheet, so that they need no material of their own
PATCH = {"grey": "#a3a7a1", "white": "#dcdad2", "foam": "#3a3a39", "black": "#101011", "edge": "#5c5e60", "red": "#9c2a26"}


def artwork(a):
    tiles(a)
    out = {}
    prints, decals = art.Atlas(3072, 1280, (30, 30, 32, 255)), art.Atlas(2304, 2496)

    def put(atlas, name, im):
        out[name] = (atlas.add(im.convert("RGBA")), im.width / im.height)

    put(prints, "band", onyx_band.band(4))
    for name, im in (("rfi", rfi()), ("13w3", w3()), ("d25", pt.face_art(39.3, 8.7, pt.rows(25))), ("d15", pt.face_art(25.6, 8.7, pt.rows(15))),
                     ("d9", pt.face_art(17.3, 8.7, pt.rows(9))), ("din8", din8()), ("minidin", pt.minidin_art(9.6, 6)), ("svideo", svideo()),
                     ("scsi68", scsi68()), ("sirius", sirius()), ("hd50", pt.comb_art(34, 6.0, 25))):  # fmt: skip
        put(prints, name, im)
    put(decals, "main_io", main_io())
    put(decals, "ir_io", ir_io())
    put(decals, "slots", slots())
    put(decals, "slots_front", slots_front())
    put(decals, "logo", word(onyx_marks.SILICON_GRAPHICS, 128, 8, (238, 238, 236)))
    put(decals, "logo2", word(onyx_marks.COMPUTER_SYSTEMS, 90, 8, (238, 238, 236)))
    put(decals, "cube", sgi_art.cube_flat(400, (238, 238, 236)))
    put(decals, "caution", caution())
    put(decals, "badge", badge())
    put(decals, "rating", rating())
    put(decals, "remote", simple(("Remote System Control", "SSE Use Only"), 46, 9, 2.6))
    put(decals, "cross", cross())
    tag = (250, 250, 246, 255)
    for n in ("DF SCSI 3", "DF SCSI 4", "DF SCSI 5", "DF SCSI 6", "DF SCSI 7", "SE SCSI 90", "DF SCSI 91"):
        put(decals, n, simple((n,), 22, 5, 2.9, tag, BOLD))
    for n in ("plp9", "EBus 09", "tty_47", "tty_46", "tty_45"):
        put(decals, n, simple((n,), 13 if n != "EBus 09" else 17, 5, 2.7, tag, OBL))
    for n in ("ANALOG 1", "ANALOG 2", "DIGITAL", "Sirius Video", "tty_77", "1", "2", "3"):
        put(decals, n, simple((n,), 24 if len(n) > 6 else 12 if len(n) > 1 else 4, 4.4, 2.7, spec=BOLD if n[0] in "AD" else OBL))
    put(decals, "blank", small_print())
    put(decals, "controller", controller())
    out["patch"] = {}
    for n, col in PATCH.items():
        q = prints.add(art.Image.new("RGBA", (12, 12), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    strip = Sheet(102, 1.7, 8, (112, 104, 96, 255))  # contact fingers, 2.5 mm apart
    for i in range(40):
        strip.d.rectangle([v * strip.k for v in (0.7 + i * 2.5, 0.2, 2.2 + i * 2.5, 1.5)], fill=(196, 112, 68, 255))
    put(decals, "fingers", strip.done())
    dash = Sheet(160, 1.8, 6)
    for i in range(11):
        dash.d.rectangle([v * dash.k for v in (i * 15, 0.3, i * 15 + 9.5, 1.5)], fill=(18, 18, 20, 255))
    put(decals, "dashes", dash.done())
    rock = Sheet(9, 5, 16)  # white mark on the mains rocker, at the limit of the picture
    rock.d.ellipse([v * rock.k for v in (3.2, 1.2, 5.8, 3.8)], fill=(230, 230, 228, 255))
    rock.d.rectangle([v * rock.k for v in (1, 2.1, 8, 2.9)], fill=(230, 230, 228, 255))
    put(decals, "rock", rock.done())
    prints.im.convert("RGB").save(f"{a}/onyx_prints.png")
    decals.im.save(f"{a}/onyx_decals.png")
    return out
