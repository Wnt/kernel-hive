"""Printed matter of the PDP-11/70 cabinets, all drawn: console panel, mastheads, TU56 and RL02 legends.
Coordinates are millimetres from the top left corner of the part, read off photos that were squared
up first; see pdp1170.sources.md. Two atlases: pdp1170_paint.png (opaque: console panel, mastheads
and a patch for every plain colour) and pdp1170_decals.png (see-through prints)."""

import math

import art
from machines import vt100_art

try:
    from PIL import ImageChops, ImageFilter
except ImportError:  # inside Blender only the tables below are used
    ImageChops = ImageFilter = None

HELV, HELVB, ROUND = "Helvetica", "Helvetica:bold", "Futura:medium"
PANEL = (455.0, 156.0)  # the smoked acrylic of the console
PITCH, BIT21, LOAD = 14.07, 23.8, 347.8  # one switch; middle of switch 21; middle of LOAD ADRS
LAMP_Y = {"status": 36.2, "address": 74.0, "data": 113.0}
MAST = (491.0, 90.0)  # window of a masthead
WHITE, RED, PURPLE = (238, 238, 234), (184, 34, 62), (104, 42, 94)
SMOKE, WELL, GEL = (40, 24, 42), (13, 14, 17), (40, 14, 15)

# plain colours of the small parts: name -> sRGB
PLAIN = {
    "key_red": (182, 16, 36), "key_purple": (86, 18, 62), "key_white": (226, 224, 214),
    "knob": (20, 20, 22), "smoked": (24, 24, 27), "tape": (27, 27, 30), "hub": (52, 53, 55),
    "lever": (62, 62, 60), "head": (222, 218, 208), "reel": (226, 221, 206), "load": (212, 176, 38),
    "ready": (226, 224, 216), "fault": (184, 28, 40), "key_red_edge": (222, 74, 84), "key_purple_edge": (142, 66, 112), "key_white_edge": (240, 238, 230), "pit": (5, 5, 6), "plate": (37, 37, 41), "table": (20, 20, 22),
    "cord_grey": (150, 150, 146), "cord_black": (24, 24, 25), "sheet": (70, 71, 70),
}  # fmt: skip

# what the photo of the machine running shows (LCM): lamps lit, and switches whose ridge is up
LIT = {"status": (2, 3, 7, 9), "address": (6, 7, *range(9, 21)), "data": (6, 7, *range(9, 22)),
       "parity": (0, 1), "space": ((0, 0),), "source": ((0, 0),)}  # fmt: skip
RAISED = (2, 5, 8, 9, 11, 12, 17)


def bit(i):
    """Middle of switch, legend and lamp i, counted from 21 at the left."""
    return BIT21 + PITCH * i


def lamps():
    """Every lamp behind the panel: (x, y, lit)."""
    out = [(164.3 + PITCH * i, LAMP_Y["status"], i in LIT["status"]) for i in range(12)]
    out += [(bit(i), LAMP_Y["address"], i in LIT["address"]) for i in range(22)]
    out += [(bit(i), LAMP_Y["data"], i in LIT["data"]) for i in range(6, 22)]
    out += [(x, LAMP_Y["data"], i in LIT["parity"]) for i, x in enumerate((65.7, 79.8))]
    out += [(x, y, (c, r) in LIT["space"]) for c, x in enumerate((351.6, 383)) for r, y in enumerate((35.4, 46.6, 57.8, 69))]
    out += [(x, y, (c, r) in LIT["source"]) for c, x in enumerate((351.6, 383)) for r, y in enumerate((99, 110.3))]
    return out


# --- marks ----------------------------------------------------------------------


def pdp(h, ink):
    """The outlined word pdp11/70, h px from the top of the d to the foot of the p. Traced from the
    console photo; units are pixels of that crop, 351 high and 1204 wide."""
    ss, u = 4, h / 351
    k = u * ss
    W, H = round(1204 * k), round(351 * k)
    pen = 9.5

    def blank():
        im = art.Image.new("L", (W, H), 0)
        return im, art.ImageDraw.Draw(im)

    def P(x, y):
        return ((x - 160) * k, (y - 95) * k)

    full = art.Image.new("L", (W, H), 0)

    def letter(shape):
        """The outline: the solid letter less the same letter worn down by the pen on all sides."""
        import numpy as np

        m, d = blank()
        shape(d)
        a = np.asarray(m)
        thin, r = a.copy(), pen * k
        for i in range(48):
            t = 2 * math.pi * i / 48
            thin = np.minimum(thin, np.roll(a, (round(r * math.sin(t)), round(r * math.cos(t))), (0, 1)))
        thin[: int(r)] = thin[-int(r):] = 0
        thin[:, : int(r)] = 0
        full.paste(255, (0, 0), art.Image.fromarray(a - thin))

    def bowl(d, cx, cy=272):
        d.ellipse((*P(cx - 100, cy - 100), *P(cx + 100, cy + 100)), fill=255)

    def pee(cx, x0, x1, top, bot):
        def f(d):
            bowl(d, cx)
            d.rectangle((*P(x0, top), *P(x1, bot)), fill=255)
            d.ellipse((*P(cx - 63, 209), *P(cx + 63, 335)), fill=0)
        return f

    def seven(d):
        def leg(x0, y0, x1, y1):
            q = [i / 16 for i in range(17)]
            return [(x0 + (x1 - x0) * t - 15 * math.sin(math.pi * t), y0 + (y1 - y0) * t) for t in q]

        out = [(1018, 172), (1186, 172), (1186, 200), *leg(1186, 200, 1108, 372), *reversed(leg(1141, 210, 1054, 372)), (1018, 210)]
        d.polygon([P(*p) for p in out], fill=255)

    def nought(d):
        bowl(d, 1258, 268)
        d.ellipse((*P(1196, 206), *P(1320, 330)), fill=0)

    for f in (pee(267, 163, 209, 172, 446), pee(464, 511, 557, 95, 374), pee(655, 552, 602, 172, 446), seven, nought):
        letter(f)
    d = art.ImageDraw.Draw(full)
    for x in (797, 902):  # the solid ones, with their flags
        flag = [(x - 62, 205), (x - 40, 203), (x - 20, 194), (x - 6, 182), (x + 2, 170)]
        d.polygon([P(*p) for p in [*flag, (x + 52, 170), (x + 52, 374), (x, 374), (x, 238), (x - 50, 238)]], fill=255)
    d.line([P(1036, 97), P(941, 444)], fill=255, width=round(pen * k))
    im = art.Image.new("RGBA", (W, H), (*ink, 0))
    im.putalpha(full)
    return im.resize((round(1204 * u), round(351 * u)), art.Image.LANCZOS)


# --- the console panel -------------------------------------------------------------


class Sheet:
    """A drawing in millimetres, three times oversampled."""

    def __init__(self, w, h, ppm, bg, ss=2):
        self.k, self.ss = ppm * ss, ss
        self.im = art.Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, fill, r=0.0, corners=(True,) * 4, line=0.0):
        q = [v * self.k for v in (x0, y0, x1, y1)]
        kw = {"outline": fill, "width": round(line * self.k)} if line else {"fill": fill}
        self.d.rounded_rectangle(q, r * self.k, corners=corners, **kw)

    def text(self, s, x, y, cap, ink=WHITE, anchor="m", spec=HELVB, wide=1.0):
        pic = art.text(s, spec, cap * self.k / 0.72, ink, 0, wide)
        px = x * self.k - {"l": 0, "m": pic.width / 2, "r": pic.width}[anchor]
        self.im.alpha_composite(pic, (max(0, round(px)), max(0, round(y * self.k - pic.height / 2))))

    def done(self):
        return self.im.resize((self.im.width // self.ss, self.im.height // self.ss), art.Image.LANCZOS)


GROUPS = ((0, 1), (1, 4), (4, 7), (7, 10), (10, 13), (13, 16), (16, 19), (19, 22))  # slots of each colour


def _wells(s, x0, x1, n, y0, y1):
    """Lamp windows: dark, open into each other at the top, each with its own rounded foot."""
    s.box(x0, y0, x1, y0 + 4, WELL)
    w = (x1 - x0) / n
    for i in range(n):
        s.box(x0 + i * w + 0.45, y0, x0 + (i + 1) * w - 0.45, y1, WELL, 2.2)


def panel(ppm=8.8):
    s = Sheet(*PANEL, ppm, (*SMOKE, 255))
    hue = [RED if g % 2 == 0 else PURPLE for g in range(8)]

    def span(a, b, gap=0.65):
        return bit(a) - PITCH / 2 + gap, bit(b - 1) + PITCH / 2 - gap

    for g, (a, b) in enumerate(GROUPS):
        x0, x1 = span(a, b)
        ends = (a == 0, b == 22, False, False)
        s.box(x0, 50.5, x1, 57, hue[g], 3, ends)
        _wells(s, x0, x1, b - a, 57.8, 79)
        if b > 6:
            y0 = span(6, 7)[0] if g == 2 else x0
            s.box(y0, 90, x1, 96.5, hue[g], 3, (g == 2, b == 22, False, False))
            _wells(s, y0, x1, 1 if g == 2 else 3, 97.3, 119)
        for i in range(a, b):  # legends over the switches
            c = (i == a, i == b - 1, i == b - 1, i == a)
            l, r = bit(i) - PITCH / 2 + (0.65 if i == a else 0.4), bit(i) + PITCH / 2 - (0.65 if i == b - 1 else 0.4)
            s.box(l, 131, r, 148.3, hue[g], 3, c)
            s.text(str(21 - i), bit(i) - 1.1, 139.6, 2.7)
    for x in (bit(7), bit(10), bit(13)):  # byte marks of the octal grouping, small spikes in the bar
        c = x + PITCH / 2
        pts = [(c - 2.9, 96.6), (c - 1.6, 95.8), (c - 0.8, 94.4), (c - 0.6, 92.4), (c + 0.6, 92.4), (c + 0.8, 94.4), (c + 1.6, 95.8), (c + 2.9, 96.6)]
        s.d.polygon([(px * s.k, py * s.k) for px, py in pts], fill=WELL)
    s.text("ADDRESS", 322.6, 53.2, 3.0, anchor="r")
    s.text("DATA", 322.6, 93.1, 3.0, anchor="r")
    # status row
    for a, b in ((0, 2), (2, 5), (5, 8), (8, 12)):
        s.box(164.3 + PITCH * a - 6.5, 25, 164.3 + PITCH * (b - 1) + 6.5, 41.6, WELL, 2)
    for i, w in enumerate(("PAR", "ADRS", "RUN", "PAUSE", "MASTER", "USER", "SUPER", "KERNEL", "DATA")):
        s.text(w, 164.3 + PITCH * i, 26.9, 1.75)
    for x in (0, 1):
        s.text("ERR", 164.3 + PITCH * x, 29.5, 1.75)
    s.text("ADDRESSING", 305.3, 26.7, 1.75)
    for i, w in enumerate(("16", "18", "22")):
        s.text(w, 291 + PITCH * i, 29.3, 1.75)
    # parity and the key switch
    s.box(59.3, 91, 86.4, 97, WELL, 2)
    _wells(s, 59.3, 86.4, 2, 95, 119)
    s.text("PARITY", 72.6, 93.5, 2.7)
    s.text("HIGH", 65.6, 98.3, 2.2)
    s.text("LOW", 79.8, 98.3, 2.2)
    s.text("POWER", 23.3, 91.9, 1.75)
    s.text("LOCK", 39.7, 91.9, 1.75)
    s.text("OFF", 21.4, 118.7, 1.75)
    # selector fields
    s.box(341, 24.5, 440, 78.5, WELL, 2.5)
    s.box(341, 89, 440, 118, WELL, 2.5)
    for r, (p, q) in enumerate((("USER  D", "USER  I"), ("SUPER  D", "SUPER  I"), ("KERNEL  D", "KERNEL  I"), ("CONS  PHY", "PROG  PHY"))):
        y = 35.6 + 11.15 * r
        s.text(p, 358, y, 2.35, anchor="l")
        s.text(q, 389.4, y, 2.35, anchor="l")
    for t, x, y in (("DATA", 358, 97.1), ("PATHS", 358, 100.9), ("BUS  REG", 358, 110.3), ("ADRS", 394.4, 97.1),
                    ("FPP/CPU", 390.4, 100.9), ("DISPLAY", 389.4, 108.4), ("REGISTER", 389.4, 112.3)):  # fmt: skip
        s.text(t, x, y, 2.35, anchor="l")
    s.text("\u00b5", 390.0, 97.6, 3.7, anchor="l", spec="Helvetica:style=Bold Oblique")
    # the function switches
    for i, w in enumerate(("LOAD\nADRS", "EXAM", "DEP", "CONT", None, None, "START")):
        x, c = LOAD + PITCH * i, RED if i % 2 == 0 else PURPLE
        if w:
            s.box(x - 6.5, 129.6, x + 6.5, 146.9, c, 3)
            for j, t in enumerate(w.split("\n")):
                s.text(t, x, 138.6 + (j - 0.5) * 2.7 * (len(w.split("\n")) - 1), 1.85)
        else:
            s.box(x - 6.3, 129.6, x + 6.3, 137.5, c, 2.4, (True, True, False, False))
            s.box(x - 6.3, 139, x + 6.3, 146.9, c, 2.4, (False, False, True, True))
            up, low = (("ENABLE", ["HALT"]), ("S  INST", ["S  BUS", "CYCLE"]))[i - 4]
            s.text(up, x, 134.1, 1.75)
            for j, t in enumerate(low):
                s.text(t, x, 143.2 + (j - 0.5 * (len(low) - 1)) * 2.7, 1.75)
    # lamps: brown-red gels when dark, a glow round the lit ones (the bulb itself is geometry)
    for x, y, on in lamps():
        s.box(x - 3.9, y - 3.9, x + 3.9, y + 3.9, GEL, 1.4)
    glow = art.Image.new("L", s.im.size, 0)
    g = art.ImageDraw.Draw(glow)
    for x, y, on in lamps():
        if on:
            g.ellipse([v * s.k for v in (x - 5, y - 5, x + 5, y + 5)], fill=190)
    s.im.paste((196, 24, 14, 255), (0, 0), glow.filter(ImageFilter.GaussianBlur(1.1 * s.k)))
    return s.done()


# --- mastheads ----------------------------------------------------------------------

PLUM, SCARLET = (92, 34, 68), (184, 24, 44)


def mast_cpu(ppm=5):
    s = Sheet(*MAST, ppm, (*PLUM, 255))
    s.box(3.5, 3, MAST[0] - 3.5, MAST[1] - 3, SCARLET, 6, line=0.55)
    s.box(19.5, 21, 394, 57.5, SCARLET)
    s.box(18, 19.5, 395.5, 59, SCARLET, 1.0, line=0.5)
    return s.done()


def mast_plain(ppm=5):
    s = Sheet(*MAST, ppm, (*PLUM, 255))
    s.box(0, 39, MAST[0], MAST[1], SCARLET)
    s.box(0, 37.6, MAST[0], 39.4, (232, 196, 200))
    return s.done()


# --- see-through prints ---------------------------------------------------------------


def tape_legend(ppm=9):
    """One of the two control fields of the TU56, 202 x 54 mm."""
    s = Sheet(202, 54, ppm, (*WHITE, 0))
    s.box(0.4, 0.4, 201.6, 53.6, WHITE, 0.3, line=1.1)

    def tag(x, y, words, side):
        s.box(x - 1.2, y - 1.2, x + 1.2, y + 1.2, WHITE)
        for i, w in enumerate(words):
            s.text(w, x + side * 3, y + i * 4.1, 2.3, anchor="l" if side > 0 else "r", spec=HELVB, wide=1.08)

    tag(43.5, 9.6, ["WRITE", "ENABLE"], 1)
    s.text("WRITE", 46.5, 41.6, 2.3, anchor="l", wide=1.08)
    tag(43.5, 45.7, ["LOCK"], 1)
    tag(159, 9.6, ["REMOTE"], -1)
    tag(159, 27.8, ["OFF"], -1)
    tag(159, 45.7, ["LOCAL"], -1)
    for y, w in ((9.6, 1), (45.7, -1)):  # winding arrows
        c = 105.2
        p = [(-5.4, -1.3), (1.5, -1.3), (1.5, -2.9), (5.4, 0), (1.5, 2.9), (1.5, 1.3), (-5.4, 1.3)]
        s.d.polygon([((c + w * x) * s.k, (y + v) * s.k) for x, v in p], fill=WHITE)
    return s.done()


def letters(s, cap, ppm, ink, spec=HELVB, wide=1.0):
    return art.text(s, spec, cap * ppm / 0.72, ink, 3, wide)


def ring_text(ppm=7):
    """DIGITAL EQUIPMENT CORPORATION pressed into the face of a DECtape reel, 104 mm across."""
    n = round(104 * ppm)
    im = art.Image.new("RGBA", (n, n), (150, 143, 126, 0))
    for word, mid in (("DIGITAL", 142), ("EQUIPMENT", 246), ("CORPORATION", 354)):
        step = 9.4
        for i, ch in enumerate(word):
            t = mid + (i - (len(word) - 1) / 2) * step
            pic = art.text(ch, HELVB, 6.2 * ppm / 0.72, (150, 143, 126), 2)
            pic = pic.rotate(-t, expand=True, resample=art.Image.BICUBIC)
            r = 42.6 * ppm
            x, y = n / 2 + r * math.sin(math.radians(t)), n / 2 - r * math.cos(math.radians(t))
            im.alpha_composite(pic, (round(x - pic.width / 2), round(y - pic.height / 2)))
    return im


def grille(w, h, n, tiers, ppm=5):
    """Black rear-door grille: n upright slots in `tiers` rows; the slots are see-through."""
    k = ppm
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (24, 24, 26, 255))
    d = art.ImageDraw.Draw(im)
    p, q = w / (n + 0.4), h / tiers
    for i in range(n):
        for j in range(tiers):
            x0, y0 = (0.4 + i) * p, j * q + 1.3
            d.rectangle((x0 * k, y0 * k, (x0 + p * 0.6) * k - 1, (y0 + q - 2.6) * k), fill=(24, 24, 26, 0))
    return im


def fan_guard(ppm=4):
    """Wire guard of the roof fan, 250 mm: rings and spokes, see-through between them."""
    n = 250 * ppm
    im = art.Image.new("RGBA", (n, n), (216, 213, 204, 0))
    d = art.ImageDraw.Draw(im)
    for r in range(36, 125, 5):
        d.ellipse([(125 - r) * ppm, (125 - r) * ppm, (125 + r) * ppm, (125 + r) * ppm], outline=(216, 213, 204, 255), width=round(2.1 * ppm))
    for a in range(0, 360, 60):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([((125 + 34 * c) * ppm, (125 + 34 * s) * ppm), ((125 + 123 * c) * ppm, (125 + 123 * s) * ppm)], fill=(216, 213, 204, 255), width=round(2.4 * ppm))
    return im


def embossed(pic, ppm):
    """The same shape as pressed into pale plastic: a soft dark edge above, a light one below."""
    a = pic.getchannel("A")
    s = max(1, round(0.22 * ppm))
    out = art.Image.new("RGBA", pic.size, (0, 0, 0, 0))
    low = ImageChops.subtract(a, ImageChops.offset(a, s, s))
    high = ImageChops.subtract(ImageChops.offset(a, s, s), a)
    out.paste((96, 92, 82, 170), (0, 0), low)
    out.paste((150, 145, 132, 130), (0, 0), high)
    return out


def strip(ppm=9):
    """Raised strip on the console's top band, 299 x 20 mm: word mark and the maker's line."""
    s = Sheet(299, 20, ppm, (0, 0, 0, 0), 1)
    a = art.Image.new("RGBA", s.im.size, (255, 255, 255, 0))
    mark = blocks(13.6, ppm, True)
    a.alpha_composite(mark, (round(19.5 * ppm), round(3 * ppm)))
    line = art.text("digital equipment corporation \u00b7 maynard, massachusetts", "Futura:medium", 6.6 * ppm, (255, 255, 255), 0)
    line = line.resize((round(210 * ppm), round(line.height * 210 * ppm / line.width)), art.Image.LANCZOS)
    a.alpha_composite(line, (round(69 * ppm), round(6.3 * ppm)))
    edge = art.Image.new("RGBA", s.im.size, (255, 255, 255, 0))
    art.ImageDraw.Draw(edge).rounded_rectangle((3, 3, edge.width - 4, edge.height - 4), 2.4 * ppm, fill=(255, 255, 255, 255))
    out = embossed(edge, ppm)
    out.alpha_composite(embossed(a, ppm))
    return out


def blocks(h, ppm, cut):
    """The seven blocks of the word mark; `cut` leaves the letters open."""
    pic = vt100_art.digital(round(h * ppm), WHITE, (0, 0, 0))
    if cut:
        dark = pic.convert("L").point(lambda v: 255 if v > 235 else round(v * 255 / 235))
        pic.putalpha(ImageChops.multiply(pic.getchannel("A"), dark))
        solid = art.Image.new("RGBA", pic.size, (*WHITE, 0))
        solid.putalpha(pic.getchannel("A"))
        return solid
    return pic


def artwork(a):
    paint = art.Atlas(4096, 2048, (30, 30, 32, 255))
    dec = art.Atlas(4096, 4096)
    out = {}

    def add(at, name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    add(paint, "panel", panel())
    add(paint, "mast_plain", mast_plain(4))
    add(paint, "mast_cpu", mast_cpu(4))
    plain = {}
    for name, c in PLAIN.items():
        u0, v0, u1, v1 = paint.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        plain[name] = ((u0 + u1) / 2, (v0 + v1) / 2)
    out["plain"] = plain
    paint.im.convert("RGB").save(f"{a}/pdp1170_paint.png")

    add(dec, "strip", strip())
    add(dec, "tape", tape_legend())
    add(dec, "grille", grille(142, 135, 42, 4))
    add(dec, "fan", fan_guard())
    add(dec, "reel", embossed(ring_text(9), 9))
    add(dec, "pdp_console", pdp(round(17.6 * 18), WHITE))
    add(dec, "pdp_mast", pdp(round(20 * 16), WHITE))
    add(dec, "digital_mast", blocks(24, 16, True))
    add(dec, "digital_rl", embossed(blocks(14.4, 14, True), 14))
    add(dec, "rl02", letters("RLO2", 9.0, 16, (62, 60, 58), ROUND))
    for n in "056":
        add(dec, "n" + n, letters(n, 5.0 if n == "0" else 12.5, 16, WHITE))
    for n in "012":
        s = Sheet(17, 17, 16, (0, 0, 0, 0))
        s.text(n, 8.5, 6.9, 7.2, (34, 34, 36))
        s.text("READY", 8.5, 13.4, 1.9, (34, 34, 36))
        add(dec, "ready" + n, s.done())
    for n, words in (("load", ["LOAD"]), ("fault", ["FAULT"]), ("prot", ["WRITE", "PROT"])):
        s = Sheet(17, 17, 16, (0, 0, 0, 0))
        for i, w in enumerate(words):
            s.text(w, 8.5, 8.5 + (i - (len(words) - 1) / 2) * 3.4, 2.1, (40, 30, 16))
        add(dec, n, s.done())
    s = Sheet(14, 14, 20, (0, 0, 0, 0))  # barrel of the key switch, seen from the front
    s.box(2.2, 2.2, 11.8, 11.8, (38, 39, 43), 4.8)
    s.box(3.3, 3.3, 10.7, 10.7, (30, 30, 32), 3.7)
    s.box(4.2, 4.2, 9.8, 9.8, (62, 62, 67), 2.8)
    s.d.polygon([(v * s.k, w * s.k) for v, w in ((3.0, 4.0), (4.1, 2.9), (5.6, 4.5), (4.6, 5.5))], fill=(20, 20, 22))
    for v, w in ((9.9, 4.4), (4.4, 9.9), (9.7, 9.5)):  # the small keyways
        s.box(v - 0.5, w - 0.5, v + 0.5, w + 0.5, (12, 12, 14), 0.2)
    add(dec, "key", s.done())
    n = 160  # light of the lit key on the plastic round it
    halo = art.Image.new("RGBA", (n, n), (255, 150, 20, 0))
    halo.putalpha(art.Image.radial_gradient("L").resize((n, n)).point(lambda v: max(0, 170 - round(v * 1.36))))
    add(dec, "halo", halo)
    s = Sheet(3, 14, 20, (0, 0, 0, 0))  # pointer line on a knob
    s.d.line([(1.5 * s.k, 1.5 * s.k), (1.5 * s.k, 13.6 * s.k)], fill=WHITE, width=round(0.7 * s.k))
    s.d.ellipse([v * s.k for v in (0.3, 0.3, 2.7, 2.7)], fill=WHITE)
    add(dec, "pointer", s.done())
    dec.im.save(f"{a}/pdp1170_decals.png")
    return out
