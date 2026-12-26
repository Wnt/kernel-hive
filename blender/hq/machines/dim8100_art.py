"""Printed matter of the Dell Dimension 8100 desk set, all of it drawn here from straight-on photographs:
logos, stickers, port panel colours, connector faces and key legends. See dim8100.sources.md."""

import math

import art
import ports

from machines import dim8100_trace as trace

Image, ImageDraw = art.Image, art.ImageDraw
SWATCH = {"dark": "#17181b", "black": "#101114", "void": "#050506", "cable": "#191a1d", "violet": "#6a4fa8", "blue": "#2a3c9a",
          "teal": "#0b8f86", "orange": "#e0851c", "gold": "#c9a24a", "jblack": "#1c1c1f", "jgreen": "#8fd06a", "jpink": "#ec7f9d",
          "jblue": "#6fb4d8", "jyellow": "#e6c33a", "ledoff": "#787e75", "mousegrey": "#6b6f77", "wheel": "#33373c", "lens": "#8f1210",
          "green": "#3fae4c", "lampgrey": "#6d706c", "capdark": "#24262b", "emblem": "#4a4d55", "tagwhite": "#e8e8e4",
          "sign": "#1c1e24", "tray": "#3a3b3f", "well": "#08080a", "doorback": "#26272c", "dooredge": "#121316"}  # fmt: skip
INK = (24, 25, 32)
TOP = (6.0, 4.6)  # how much narrower a key's top is than its pitch


# --- the Dell logo -----------------------------------------------------------


def arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# corner points read off the print on the back of the monitor, levelled; the logo is 1064 wide and 250 high, y down
DELL_D = [(0, 0), (176, 0), *arc(172, 125, 128, 125, -88, -28), (300, 72), (300, 180), *arc(172, 125, 128, 125, 28, 88), (176, 250), (0, 250)]
DELL_HOLE = [(110, 74), (140, 74), *arc(140, 125, 40, 51, -80, 80), (140, 176), (110, 176)]
DELL_E = [(296, 70), (463, -15), (520, 18), (380, 100), (424, 116), (550, 40), (611, 72), (482, 143), (524, 163), (652, 88), (652, 172), (463, 264), (296, 182)]
DELL_L1 = [(650, 0), (760, 0), (760, 172), (846, 172), (846, 250), (650, 250)]
DELL_L2 = [(866, 0), (978, 0), (978, 172), (1064, 172), (1064, 250), (866, 250)]


def dell_mask(px_h, pad=2):
    """White on black mask of the logo, `px_h` high over all."""
    k = 4 * px_h / 280
    im = Image.new("L", (round(1064 * k), round(280 * k)), 0)
    d = ImageDraw.Draw(im)

    def poly(p, c=255):
        d.polygon([(x * k, (y + 15.5) * k) for x, y in p], fill=c)

    poly(DELL_D)
    poly(DELL_HOLE, 0)
    for p in (DELL_E, DELL_L1, DELL_L2):
        poly(p)
    im = im.resize((round(1064 * px_h / 280), px_h), Image.LANCZOS)
    out = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    out.paste(im, (pad, pad))
    return out


def dell(px_h, color):
    m = dell_mask(px_h)
    im = Image.new("RGBA", m.size, (*color, 0))
    im.putalpha(m)
    return im


def pressed(mask, light=(255, 255, 255), dark=(60, 66, 66), k=2):
    """Outline of a shape pressed into sheet metal: lit on one side, shaded on the other."""
    f = art.Image.new("L", mask.size, 0)
    f.paste(mask, (0, 0))
    from PIL import ImageChops

    hi = ImageChops.subtract(f, ImageChops.offset(f, k, k))
    lo = ImageChops.subtract(f, ImageChops.offset(f, -k, -k))
    im = Image.new("RGBA", mask.size, (*dark, 0))
    im.paste(Image.new("RGBA", mask.size, (*dark, 255)), (0, 0), lo.point(lambda v: v * 6 // 10))
    im.paste(Image.new("RGBA", mask.size, (*light, 255)), (0, 0), hi.point(lambda v: v * 8 // 10))
    return im


def moulded(mask):
    """Raised letters on the keyboard and the trays: a shade darker than the case, one edge lit, the other in shadow."""
    im = Image.new("RGBA", mask.size, (14, 15, 19, 0))
    im.putalpha(mask.point(lambda v: v * 5 // 10))
    im.alpha_composite(pressed(mask, (122, 126, 136), (4, 5, 7), 6))
    return im


def flakes(path, n=512):
    """Tile of silver paint: fine metal flakes, close to white so that the material keeps its own tone."""
    import numpy as np

    rng = np.random.default_rng(81)
    v = 238 + rng.normal(0, 9, (n, n))
    v[rng.random((n, n)) < 0.03] += 17
    v[rng.random((n, n)) < 0.03] -= 26
    Image.fromarray(np.clip(v, 0, 255).astype("uint8")).convert("RGB").save(path)


# --- small pieces ------------------------------------------------------------


def canvas(w, h, k, bg):
    im = Image.new("RGBA" if len(bg) == 4 else "RGB", (round(w * k * 2), round(h * k * 2)), bg)
    return im, ImageDraw.Draw(im), k * 2


def shrink(im):
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


def line_text(d, x, y, s, spec, size, ink, k, anchor="lm", width=None):
    """Text `size` mm high (capitals), set to `width` mm by letter spacing when given."""
    f = art.font(spec, size * k * 1.4)
    if not width:
        d.text((x * k, y * k), s, font=f, fill=ink, anchor=anchor)
        return
    adv = [f.getlength(c) for c in s]
    gap = (width * k - sum(adv)) / max(1, len(s) - 1)
    q = x * k
    for c, a in zip(s, adv, strict=True):
        d.text((q, y * k), c, font=f, fill=ink, anchor="l" + anchor[1])
        q += a + gap


def badge():
    """The plate on the front, "Dimension" over "8100", with the thin shadow gap it is let in by: 36.1 x 13.9 mm."""
    im, d, k = canvas(36.1, 13.9, 26, (0, 0, 0, 0))
    o = 0.6
    box = [o * k, o * k, im.width - o * k, im.height - o * k]
    d.rounded_rectangle([box[0] - 0.42 * k, box[1] - 0.42 * k, box[2] + 0.3 * k, box[3] + 0.2 * k], 0.95 * k, fill=(30, 32, 36, 255))
    d.rounded_rectangle([box[0] - 0.02 * k, box[1] - 0.02 * k, box[2] + 0.02 * k, box[3] + 0.02 * k], 0.65 * k, fill=(232, 233, 236, 255))
    clear = Image.new("L", im.size, 0)
    ImageDraw.Draw(clear).rounded_rectangle([box[0] + 0.12 * k, box[1] + 0.12 * k, box[2] - 0.12 * k, box[3] - 0.12 * k], 0.55 * k, fill=255)
    im.paste((*INK, 0), (0, 0), clear)
    trace.fill(d, "PLATE", (*INK, 255), (*INK, 0), k, (o, o))
    return shrink(im)


def rounded(im, r):
    """Cut the corners of a sticker round, `r` pixels."""
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def brushed(im, tone, spread=7):
    """Fine upright streaks of brushed metal foil."""
    d, v = ImageDraw.Draw(im), 0.0
    for x in range(im.width):
        v = 0.6 * v + math.sin(x * 12.9898) * 43758.5453 % 1 - 0.3
        d.line((x, 0, x, im.height), fill=tuple(max(0, min(255, round(c + spread * (v - 0.2)))) for c in tone))


def sticker_intel():
    """20 x 24.6 mm: the open swirl with the two words, a foot with the processor's name and an orange field."""
    w, h = 20.0, 24.6
    im, d, k = canvas(w, h, 24, (232, 233, 234))
    blue, orange, white = (34, 84, 176), (232, 92, 34), (244, 245, 246)
    dip = [(20 * t / 24, 17.05 + 1.95 * math.sin(math.pi * t / 24) ** 0.9) for t in range(25)]
    d.polygon([(0, h * k), *((x * k, y * k) for x, y in dip), (w * k, h * k)], fill=blue)
    d.polygon([(14.4 * k, h * k), (14.4 * k, 18.62 * k), *((x * k, y * k) for x, y in dip if x > 14.4), (w * k, h * k)], fill=orange)
    trace.fill(d, "RING", blue, white, k)
    trace.fill(d, "INTEL", blue, (232, 233, 234), k)
    d.line((9.2 * k, 7.9 * k, 10.3 * k, 7.25 * k), fill=blue, width=round(0.5 * k))  # bar of the e, worn away on the photographed one
    trace.fill(d, "FOUR", white, orange, k)
    for x, y, c in ((13.65, 4.65, blue), (13.6, 20.3, blue)):
        d.ellipse(((x - 0.45) * k, (y - 0.45) * k, (x + 0.45) * k, (y + 0.45) * k), fill=white)
        d.text((x * k, y * k), "R", font=art.font("Helvetica Neue:style=Bold", 0.62 * k), fill=c, anchor="mm")
    f = art.font("Tahoma:bold", 3.55 * k)  # stand-in: the word is torn on the only sharp photo
    word = Image.new("L", (round(16 * k), round(5 * k)), 0)
    ImageDraw.Draw(word).text((k, 2.5 * k), "pentium", font=f, fill=255, anchor="lm")
    word = word.crop(word.getbbox())
    word = word.resize((round(11.9 * k), round(3.2 * k)), Image.LANCZOS)
    im.paste(white, (round(1.2 * k), round(20.15 * k)), word)
    return shrink(rounded(im, round(0.8 * k)))


def sticker_windows():
    """19.6 x 26 mm of brushed foil: the flag with its tail, then the names of the systems."""
    im, d, k = canvas(19.6, 26.0, 24, (206, 207, 208))
    foil = (206, 207, 208)
    brushed(im, foil)
    trace.fill(d, "WIN_INK", (22, 24, 28), foil, k)
    for n, c in (("RED", (222, 36, 34)), ("GRN", (104, 196, 84)), ("BLU", (110, 176, 214)), ("YEL", (240, 196, 44))):
        trace.fill(d, "WIN_" + n, c, foil, k)
    return shrink(rounded(im, round(0.55 * k)))


# --- rear --------------------------------------------------------------------
IO = (85.3, 47.8, 401.5, 160.0)  # x left (seen from the rear), x right, top, bottom of the printed panel


def usb_sign(d, x, y, w, k, ink):
    """Trident, `w` mm long: ball at the left, arrow head at the right; x, y is its left end."""
    lw = max(1, round(0.05 * w * k))
    d.polygon([((x + w) * k, y * k), ((x + 0.85 * w) * k, (y - 0.08 * w) * k), ((x + 0.85 * w) * k, (y + 0.08 * w) * k)], fill=ink)
    d.line(((x + 0.1 * w) * k, y * k, (x + 0.88 * w) * k, y * k), fill=ink, width=lw)
    r = 0.105 * w
    d.ellipse((x * k, (y - r) * k, (x + 2 * r) * k, (y + r) * k), fill=ink)
    for s, a, b in ((-1, 0.27, 0.45), (1, 0.4, 0.58)):
        yy = y + s * 0.17 * w
        d.line([((x + a * w) * k, y * k), ((x + b * w) * k, yy * k), ((x + b * w + 0.12 * w) * k, yy * k)], fill=ink, width=lw)
        cx, q = x + b * w + 0.14 * w, 0.06 * w
        (d.ellipse if s < 0 else d.rectangle)(((cx - q) * k, (yy - q) * k, (cx + q) * k, (yy + q) * k), fill=ink)


def number(d, x, y, n, k, disc, ink, r=1.5):
    d.ellipse(((x - r * 0.8) * k, (y - r) * k, (x + r * 0.8) * k, (y + r) * k), fill=disc)
    d.text((x * k, y * k), str(n), font=art.font("Helvetica Neue:style=Bold", 2.5 * k), fill=ink, anchor="mm")


def io_panel():
    """The colour-coded sheet round the board's connectors, as seen from the rear."""
    x0, x1, z1, z0 = IO
    w, h = x0 - x1, z1 - z0
    im, d, k = canvas(w, h, 9, (150, 154, 158))
    white = (235, 236, 238)

    def field(xa, xb, za, zb, c):  # front-view x and heights, as measured
        d.rectangle(((x0 - xa) * k, (z1 - za) * k, (x0 - xb) * k, (z1 - zb) * k), fill=c)

    def at(x, z):
        return x0 - x, z1 - z

    field(86, 69.6, 402, 264.7, (14, 152, 146))
    field(69.6, 47, 402, 264.7, (186, 14, 132))
    field(86, 71.6, 264.7, 219.8, (150, 148, 214))
    field(71.6, 47, 264.7, 219.8, (92, 232, 146))
    field(86, 47, 212.9, 191.4, (12, 12, 14))
    field(86, 68.2, 190.0, 180.6, (12, 12, 14))
    # printer
    lw = round(0.42 * k)
    px, py = at(65.4, 380.6)
    d.rectangle(((px + 0.2) * k, py * k, (px + 9.0) * k, (py + 2.6) * k), outline=white, width=lw)
    d.line([((px + 1.4) * k, py * k), ((px + 1.4) * k, (py - 3.6) * k), ((px + 4.0) * k, (py - 6.2) * k), ((px + 7.4) * k, (py - 6.2) * k), ((px + 7.4) * k, py * k)], fill=white, width=lw)
    d.line([((px + 1.4) * k, (py - 3.6) * k), ((px + 4.0) * k, (py - 3.6) * k), ((px + 4.0) * k, (py - 6.2) * k)], fill=white, width=lw)
    for i in range(3):
        q = px + 4.7 + 1.35 * i
        d.ellipse((q * k, (py + 0.8) * k, (q + 0.85) * k, (py + 1.7) * k), fill=white)
    # serial sign, read from below: I O I O I with a figure one in a disc
    px, py = at(76.7, 357.6)
    for i, c in enumerate("IOIOI"):
        y = py + 2.05 + 2.1 * i
        if c == "I":
            d.line(((px - 1.2) * k, y * k, (px + 1.2) * k, y * k), fill=white, width=round(0.36 * k))
        else:
            d.ellipse(((px - 1.25) * k, (y - 0.8) * k, (px + 1.25) * k, (y + 0.8) * k), outline=white, width=round(0.36 * k))
    d.ellipse(((px - 1.7) * k, (py + 12.1) * k, (px + 1.7) * k, (py + 14.7) * k), fill=white)
    d.line(((px - 0.9) * k, (py + 13.4) * k, (px + 0.9) * k, (py + 13.4) * k), fill=(14, 152, 146), width=round(0.5 * k))
    # keyboard and mouse
    ink = (18, 20, 30)
    px, py = at(82.6, 243.6)
    d.rectangle((px * k, py * k, (px + 8.2) * k, (py + 4.4) * k), outline=ink, width=round(0.35 * k))
    for r_ in range(2):
        for c in range(6):
            d.rectangle(((px + 1.0 + 1.1 * c) * k, (py + 0.85 + 1.0 * r_) * k, (px + 1.6 + 1.1 * c) * k, (py + 1.4 + 1.0 * r_) * k), fill=ink)
    d.rectangle(((px + 2.0) * k, (py + 3.05) * k, (px + 6.2) * k, (py + 3.6) * k), fill=ink)
    px, py = at(62.4, 242.8)
    d.rectangle((px * k, py * k, (px + 4.7) * k, (py + 4.9) * k), outline=ink, width=round(0.4 * k))
    d.rectangle(((px + 1.0) * k, (py + 0.9) * k, (px + 1.9) * k, (py + 2.6) * k), fill=ink)
    d.rectangle(((px + 2.8) * k, (py + 0.9) * k, (px + 3.7) * k, (py + 2.6) * k), fill=ink)
    d.line([((px + 2.4) * k, py * k), ((px + 2.4) * k, (py - 2.6) * k), ((px + 3.6) * k, (py - 4.0) * k)], fill=ink, width=round(0.4 * k))
    # USB 1 and 2, network
    x, y = at(64.6, 202.0)
    usb_sign(d, x, y, 8.4, k, white)
    number(d, x + 10.6, y, 1, k, white, (12, 12, 14))
    x, y = at(82.0, 185.4)
    usb_sign(d, x, y, 7.8, k, white)
    number(d, x + 10.4, y, 2, k, white, (12, 12, 14))
    x, y = at(56.6, 185.0)
    lw = round(0.35 * k)
    for bx, by in ((0, -2.3), (-2.4, 2.2), (2.4, 2.2)):  # one box above, two below, all on one line
        d.rectangle(((x + bx - 1.3) * k, (y + by - 0.85) * k, (x + bx + 1.3) * k, (y + by + 0.85) * k), outline=ink, width=lw)
        d.line(((x + bx) * k, (y + by - math.copysign(0.85, by)) * k, (x + bx) * k, y * k), fill=ink, width=lw)
    d.line(((x - 4.6) * k, y * k, (x + 4.6) * k, y * k), fill=ink, width=lw)
    return shrink(im)


def dsub_face(pins, bg):
    w, h, _ = ports.DSUB[pins]
    return ports.face_art(w + 0.4, h + 0.4, ports.rows(pins), bg=bg)


def ps2_face(bg):
    """Six-hole mini-DIN lying on its side: the key slot points to the viewer's right."""
    holes = [(-2.5, 1.3), (-2.5, -1.3), (-0.2, 3.1), (-0.2, -3.1), (2.3, 2.3), (2.3, -2.3)]
    return ports.face_art(9.6, 9.6, [(x, z, 0.7) for x, z in holes], [(0.7, 0, 2.4, 1.3, (12, 12, 16))], bg=bg)


def vga_face():
    w, h = 17.3, 8.7
    p = [((i - 2) * 2.29 + s, z, 0.52) for z, s in ((1.98, 0.6), (0, -0.55), (-1.98, 0.6)) for i in range(5)]
    return ports.face_art(w, h, p, bg=(18, 150, 142))


def barcode_label():
    """The sticker in the middle of the rear, without its number: only neutral bars."""
    im, d, k = canvas(39.5, 17.2, 14, (0, 0, 0, 0))
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=1.6 * k, fill=(233, 234, 232, 255))
    for y0, y1, n0, n1 in ((1.0, 8.4, 5.0, 34.0), (12.6, 16.4, 6.0, 30.0)):
        x, i = n0, 0
        while x < n1:
            b = (0.28, 0.56, 0.28, 0.84, 0.28, 0.56)[i % 6]
            d.rectangle((x * k, y0 * k, (x + b) * k, y1 * k), fill=(24, 24, 26, 255))
            x += b + (0.42, 0.28, 0.7)[i % 3]
            i += 1
    return shrink(im)


def turned_word(s, spec, size, ink, bg=None, w=10.0, h=3.4, turn=-90):
    im, d, k = canvas(w, h, 18, bg or (0, 0, 0, 0))
    d.text((w * k / 2, h * k / 2), s, font=art.font(spec, size * k * 1.4), fill=ink if bg else (*ink, 255), anchor="mm")
    return shrink(im).rotate(turn, expand=True)


def sound_signs():
    """Pressed signs over the sound card's jacks."""
    im, d, k = canvas(46, 6, 16, (0, 0, 0, 0))
    c = (238, 236, 228, 150)
    for i, x in enumerate((5, 14.1, 23.3, 32.5)):
        for r in (0.7, 1.4, 2.1):
            d.arc(((x - r) * k, (3 - r) * k, (x + r) * k, (3 + r) * k, ), 0 if i != 2 else 120, 360 if i != 2 else 330, fill=c, width=round(0.22 * k))
    return shrink(im)


def power_sign(size=5.0, ink=(28, 30, 36)):
    im, d, k = canvas(size, size, 24, (0, 0, 0, 0))
    c = size / 2
    r = size * 0.33
    w = round(size * 0.155 * k)
    d.arc(((c - r) * k, (c - r + 0.2) * k, (c + r) * k, (c + r + 0.2) * k), -58, 238, fill=(*ink, 255), width=w)
    d.line((c * k, (c - r - 0.35) * k, c * k, (c + 0.1) * k), fill=(*ink, 255), width=w)
    return shrink(im)


def chrome():
    """DELL as raised bright metal: dark where it mirrors the room, a light band near the foot and a lit rim."""
    m = dell_mask(170, 6)
    band = Image.new("RGB", (1, m.height))
    for y in range(m.height):
        t = y / m.height
        c = 44 + 40 * t + 70 * math.exp(-(((t - 0.86) / 0.09) ** 2))
        band.putpixel((0, y), (round(c), round(c * 1.01), round(c * 1.04)))
    im = band.resize(m.size).convert("RGBA")
    im.putalpha(m)
    rim = pressed(m, (250, 250, 252), (26, 28, 32), 4)
    im.alpha_composite(rim)
    return im


def reset_sign():
    """The mark on the smaller front button: the tilted E of the maker's name, raised."""
    k = 1.1
    im = Image.new("L", (round(380 * k), round(300 * k)), 0)
    ImageDraw.Draw(im).polygon([((x - 284) * k, (y + 26) * k) for x, y in DELL_E], fill=255)
    return pressed(im, (214, 216, 220), (30, 32, 36), 8)


def groove():
    """Shallow channel between the buttons, 2.7 mm wide: shaded on the left, lit on the right."""
    im, d, k = canvas(2.7, 8.4, 24, (0, 0, 0, 0))
    h = im.height
    d.rectangle((0.2 * k, 0, 2.5 * k, h), fill=(120, 122, 127, 70))
    d.rectangle((0.2 * k, 0, 0.62 * k, h), fill=(52, 54, 60, 225))
    d.rectangle((2.05 * k, 0, 2.5 * k, h), fill=(240, 241, 243, 235))
    return shrink(im)


def disk_sign():
    """Drum of a hard disk, moulded in relief."""
    k = 40
    im = Image.new("L", (6 * k, 8 * k), 0)
    d, w = ImageDraw.Draw(im), round(0.55 * k)
    d.rounded_rectangle((0.8 * k, 1.0 * k, 5.2 * k, 7.0 * k), 1.5 * k, outline=255, width=w)
    d.arc((0.8 * k, 0.9 * k, 5.2 * k, 3.3 * k), 0, 180, fill=255, width=w)
    return pressed(im, (246, 247, 249), (84, 86, 92), 5)


def disc_logo():
    """Compact disc mark, black relief on a black tray: squared letters of even stroke with a slit along them."""
    k = 26
    im = Image.new("L", (17 * k, 10 * k), 0)
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, v=255):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=v)

    def bowl(x0, x1, open_right):
        d.rounded_rectangle((x0 * k, 3.6 * k, x1 * k, 7.6 * k), 1.1 * k, fill=255)
        box(x0 + 1.2, 4.8, x1 if open_right else x1 - 1.2, 6.4, 0)

    bowl(2.4, 6.0, False)
    box(4.8, 2.4, 6.0, 7.6)
    box(6.5, 3.6, 7.7, 7.6)
    box(6.5, 2.4, 7.7, 3.1)
    d.rounded_rectangle((8.2 * k, 3.6 * k, 11.2 * k, 7.6 * k), 0.8 * k, fill=255)
    box(9.3, 4.55, 11.2, 5.0, 0)
    box(8.2, 6.1, 10.1, 6.6, 0)
    bowl(11.7, 14.8, True)
    for i, c in enumerate("COMPACT"):
        d.text(((2.9 + 1.9 * i) * k, 1.4 * k), c, font=art.font("Helvetica Neue:style=Bold", 1.6 * k), fill=255, anchor="mm")
    return moulded(im)


def cross():
    im, d, k = canvas(4, 4, 16, (0, 0, 0, 0))
    c = (34, 35, 38, 235)
    d.rectangle((1.75 * k, 0.6 * k, 2.25 * k, 3.4 * k), fill=c)
    d.rectangle((0.6 * k, 1.75 * k, 3.4 * k, 2.25 * k), fill=c)
    return shrink(im)


# --- monitor -----------------------------------------------------------------


def monitor_label():
    """Type label of the E770s, 172 x 72 mm at drawing size. Its lower, white part held the unit's own numbers and stays blank."""
    w, h = 172.0, 72.0
    im, d, k = canvas(w, h, 6, (30, 31, 36))
    c, sans, bold = (188, 190, 194), "Helvetica Neue", "Helvetica Neue:style=Bold"
    for i, s in enumerate(("DELL® COMPUTER CORPORATION", "One Dell Way", "Round Rock, Texas 78682", "MADE IN SEREMBAN, MALAYSIA")):
        line_text(d, 6, 5.0 + 3.4 * i, s, sans, 2.3, c, k)
    line_text(d, 72, 15.2, "www.dell.com", sans, 2.6, c, k)
    line_text(d, 166, 15.2, "MODEL NO. E770s", sans, 2.3, c, k, "rm")
    lw = round(0.35 * k)
    d.line((6 * k, 17.8 * k, 166 * k, 17.8 * k), fill=c, width=lw)
    d.line((86 * k, 17.8 * k, 86 * k, 49 * k), fill=c, width=lw)
    text = ("Die in diesem Gerät entstehende Röntgenstrahlung ist durch eine", "eigensichere Kathodenstrahlröhre nach Anlage III Röntgenverordung", "ausreichend abgeschirmt. Beschleunigungsspannung: Max. 29kV.",
            "Apparatet må kun tilkoples jordet stikkontakt.", "Complies with DHHS radiation performance standards, 21 CFR Subchapter J.", "IC Class B ICES-003                                Chassis Code : DPH")  # fmt: skip
    for y, s in zip((20.0, 22.8, 25.6, 30.0, 34.0, 37.0), text, strict=True):
        line_text(d, 7, y, s, sans, 1.45, c, k)
    line_text(d, 88, 20.4, "AC  100-240V~  60/50Hz  1.4A", sans, 1.9, c, k)
    for x, y, r, s in ((93, 28, 4, "PG"), (91.5, 42.5, 3.6, "UL"), (110, 42.5, 3.6, "SA"), (125.5, 43.5, 3.6, "N"), (13, 44, 4, "")):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=c, width=lw)
        line_text(d, x, y, s, bold, 1.9, c, k, "mm")
    d.rounded_rectangle((102 * k, 24.4 * k, 112 * k, 31 * k), radius=k, outline=c, width=lw)
    line_text(d, 107, 27.7, "VCI", bold, 1.7, c, k, "mm")
    for y, s in ((25.8, "NOM"), (30.2, "166")):
        line_text(d, 119.5, y, s, bold, 2.1, c, k, "mm")
    for x in (136, 143.4):  # CE: two open rings
        d.arc((x * k, 21.8 * k, (x + 7.4) * k, 29.2 * k), 65, 295, fill=c, width=round(1.0 * k))
    d.line((144.4 * k, 25.5 * k, 148.6 * k, 25.5 * k), fill=c, width=round(1.0 * k))
    d.polygon([(154 * k, 22 * k), (162 * k, 22 * k), (158 * k, 29.4 * k)], outline=c)
    line_text(d, 158, 24.4, "B", bold, 2.0, c, k, "mm")
    im.paste(dell(round(3.6 * k), c), (round(127 * k), round(33 * k)), dell(round(3.6 * k), c))
    d.arc((122 * k, 33 * k, 125.8 * k, 36.8 * k), 40, 320, fill=c, width=round(0.8 * k))
    d.rectangle((144 * k, 33 * k, 166 * k, 37 * k), outline=c, width=lw)
    for x0, x1, s in ((24, 45, "FC"), (51, 82, "TÜV  GS")):
        d.rectangle((x0 * k, 39.6 * k, x1 * k, 48 * k), outline=c, width=lw)
        line_text(d, x0 + 1.2, 43.6, s, bold, 3.2, c, k)
    d.rectangle((133 * k, 39.4 * k, 148 * k, 47.6 * k), outline=c, width=lw)
    line_text(d, 140, 44, "energy", "Helvetica Neue:style=Italic", 1.8, c, k, "mm")
    d.rectangle((155 * k, 38.6 * k, 165 * k, 48 * k), outline=c, width=lw)
    d.arc((157 * k, 39.6 * k, 163 * k, 45 * k), 120, 330, fill=c, width=lw)
    d.arc((157 * k, 42 * k, 163 * k, 47.2 * k), 300, 150, fill=c, width=lw)
    d.rectangle((7 * k, 50 * k, 166 * k, 70 * k), fill=(226, 227, 226))
    for i, s in enumerate(("MANUFACTURED:", "AUGUST", "2001")):
        line_text(d, 119, 56 + 4.4 * i, s, "Arial Narrow:bold", 2.0, (30, 30, 34), k)
    return shrink(im)


def monitor_marks(c=(120, 122, 130)):
    """The faint signs round the display's buttons."""
    out = {}
    ink = (*c, 255)
    for name, s in (("exit", "EXIT"), ("menu", "MENU")):
        im, d, k = canvas(8, 2.4, 24, (0, 0, 0, 0))
        line_text(d, 4, 1.2, s, "Helvetica Neue", 1.5, ink, k, "mm")
        out[name] = shrink(im)
    im, d, k = canvas(5, 5, 24, (0, 0, 0, 0))  # door with an arrow
    w = round(0.32 * k)
    d.polygon([(2.4 * k, 0.8 * k), (4.0 * k, 1.4 * k), (4.0 * k, 4.4 * k), (2.4 * k, 3.8 * k)], outline=ink, width=w)
    d.line((0.6 * k, 2.4 * k, 1.9 * k, 2.4 * k), fill=ink, width=w)
    d.polygon([(0.3 * k, 2.4 * k), (1.1 * k, 1.8 * k), (1.1 * k, 3.0 * k)], fill=ink)
    out["i_exit"] = shrink(im)
    im, d, k = canvas(5, 5, 24, (0, 0, 0, 0))
    d.ellipse((1.55 * k, 1.55 * k, 3.45 * k, 3.45 * k), outline=ink, width=w)
    for i in range(8):
        a = math.pi / 4 * i
        d.line(((2.5 + 1.4 * math.cos(a)) * k, (2.5 + 1.4 * math.sin(a)) * k, (2.5 + 2.2 * math.cos(a)) * k, (2.5 + 2.2 * math.sin(a)) * k), fill=ink, width=w)
    out["i_bright"] = shrink(im)
    im, d, k = canvas(5, 5, 24, (0, 0, 0, 0))
    d.ellipse((0.8 * k, 0.8 * k, 4.2 * k, 4.2 * k), outline=ink, width=w)
    d.pieslice((0.8 * k, 0.8 * k, 4.2 * k, 4.2 * k), -90, 90, fill=ink)
    out["i_contrast"] = shrink(im)
    im, d, k = canvas(5, 4, 24, (0, 0, 0, 0))
    d.rounded_rectangle((0.5 * k, 0.5 * k, 4.5 * k, 3.5 * k), radius=0.6 * k, outline=ink, width=w)
    d.rectangle((1.4 * k, 1.3 * k, 3.6 * k, 2.7 * k), outline=ink, width=w)
    out["i_menu"] = shrink(im)
    for name in ("minus", "plus"):
        im, d, k = canvas(4, 4, 24, (0, 0, 0, 0))
        g = (90, 92, 96, 255)
        d.rectangle((0.9 * k, 1.8 * k, 3.1 * k, 2.2 * k), fill=g)
        if name == "plus":
            d.rectangle((1.8 * k, 0.9 * k, 2.2 * k, 3.1 * k), fill=g)
        out[name] = shrink(im)
    out["mpower"] = power_sign(5.0, (90, 92, 96))
    return out


def hot_marks():
    """Signs of the keyboard's hot keys (their drawing is a stand-in, see the sources) and the keyhole round a lamp."""
    out = {}
    ink = (190, 192, 196, 255)
    w = 12
    im, d, k = canvas(5, 3.4, 30, (0, 0, 0, 0))
    d.rectangle((0.4 * k, 0.4 * k, 4.6 * k, 3.0 * k), outline=ink, width=w)
    d.line([(0.4 * k, 0.4 * k), (2.5 * k, 1.9 * k), (4.6 * k, 0.4 * k)], fill=ink, width=w)
    out["h_mail"] = shrink(im)
    im, d, k = canvas(4, 4, 30, (0, 0, 0, 0))
    d.line([(0.3 * k, 2.1 * k), (2 * k, 0.5 * k), (3.7 * k, 2.1 * k)], fill=ink, width=w)
    d.rectangle((0.9 * k, 1.9 * k, 3.1 * k, 3.7 * k), outline=ink, width=w)
    out["h_home"] = shrink(im)
    im, d, k = canvas(4, 4, 30, (0, 0, 0, 0))
    d.ellipse((0.4 * k, 0.4 * k, 2.7 * k, 2.7 * k), outline=ink, width=w)
    d.line((2.4 * k, 2.4 * k, 3.7 * k, 3.7 * k), fill=ink, width=round(w * 1.6))
    out["h_find"] = shrink(im)
    im, d, k = canvas(6, 6, 24, (0, 0, 0, 0))
    d.ellipse((0.8 * k, 0.8 * k, 5.2 * k, 5.2 * k), fill=(12, 13, 16, 255))
    d.ellipse((2.0 * k, 0.2 * k, 6.0 * k, 4.2 * k), fill=(0, 0, 0, 0))
    out["h_moon"] = shrink(im)
    im, d, k = canvas(8, 12, 24, (0, 0, 0, 0))
    c = (12, 13, 15, 255)
    d.ellipse((0.8 * k, 5.4 * k, 7.2 * k, 11.8 * k), fill=c)
    d.rounded_rectangle((3.2 * k, 0.2 * k, 4.8 * k, 7 * k), radius=0.8 * k, fill=c)
    out["ledwell"] = shrink(im)
    return out


def microsoft(px_h=70, ink=(176, 179, 184)):
    """The wordmark on the mouse: heavy slanted sans, the o cut into the s."""
    f = art.font("Helvetica Neue:style=Bold Italic", px_h * 2)
    s = "Microsoft"
    im = Image.new("RGBA", (px_h * 16, px_h * 3), (*ink, 0))
    d = ImageDraw.Draw(im)
    x = px_h * 0.4
    for i, c in enumerate(s):
        d.text((x, px_h * 2.2), c, font=f, fill=(*ink, 255), anchor="ls", stroke_width=round(px_h * 0.05), stroke_fill=(*ink, 255))
        if i == 4:
            d.polygon([(x + px_h * 0.98, px_h * 1.86), (x + px_h * 1.4, px_h * 1.62), (x + px_h * 1.4, px_h * 1.72)], fill=(*ink, 0))
        x += f.getlength(c) - px_h * 0.06
    return im.crop(im.getbbox())


# --- keyboard ----------------------------------------------------------------


def key_atlas(path, keys, ppm=9.0, bg=(40, 42, 48), ink=(214, 215, 217)):
    """Black caps with light legends: the caps' own colour is in the picture, so their material is white."""
    rects = []
    at = art.Atlas(2048, 1280, bg=(*bg, 255), pad=3)
    blank = at.add(Image.new("RGB", (12, 12), bg))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    for q in keys:
        tw, th = q.w - TOP[0], q.h - TOP[1]
        rects.append(at.add(art.keytop(tw, th, q.items, ink, "Helvetica Neue", ppm, bg)) if q.items else mid)
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


class Beside(art.Atlas):
    """Atlas whose first picture is a tall column; the shelves of the others run beside it."""

    def add(self, pic):
        if not hasattr(self, "left"):
            rect = super().add(pic)
            self.left, self.shelf = self.x, 0
            return rect
        if self.x + pic.width + self.pad > self.im.width:
            self.x, self.y, self.shelf = self.left, self.y + self.shelf + self.pad, 0
        return super().add(pic)


def artwork(a):
    out = {}
    dt = art.Atlas(2048, 2400, pad=8)
    pt = Beside(2048, 2200, bg=(30, 31, 34, 255), pad=8)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("panel_io", io_panel(), pt)
    put("db25", dsub_face(25, (188, 20, 128)), pt)
    put("db15", dsub_face(15, (236, 150, 34)), pt)
    put("vga", vga_face(), pt)
    put("ps2v", ps2_face((140, 138, 214)), pt)
    put("ps2g", ps2_face((64, 214, 120)), pt)
    put("mlabel", monitor_label(), pt)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = pt.add(Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dim_plates.png")

    put("badge", badge())
    put("intel", sticker_intel())
    put("win", sticker_windows())
    put("dell_chrome", chrome())
    put("groove", groove())
    put("dell_grey", dell(330, (158, 160, 162)))
    put("dell_press", pressed(dell_mask(150, 6).rotate(180), (255, 255, 255), (38, 44, 44), 3))
    put("barcode", barcode_label())
    put("linein", turned_word("LINE IN", "Arial Narrow:bold", 1.9, (20, 30, 20), (70, 176, 70), 10.2, 4.0))
    put("tophone", turned_word("TO PHONE", "Arial Narrow:bold", 1.7, (30, 30, 32), None, 11.5, 2.6))
    put("digital", turned_word("DIGITAL OUT", "Helvetica Neue:style=Bold", 1.2, (236, 234, 226), None, 12.0, 2.0, 90))
    put("signs", sound_signs())
    put("power", power_sign())
    put("reset", reset_sign())
    put("disk", disk_sign())
    put("cd", disc_logo())
    put("cross", cross())
    for n, pic in monitor_marks().items():
        put(n, pic)
    put("dell_light", dell(170, (206, 207, 210)))
    put("microsoft", microsoft())
    put("dell_dark", moulded(dell_mask(170, 6)))
    for n, pic in hot_marks().items():
        put(n, pic)
    for n, s in (("num", "Num\nLock"), ("caps", "Caps\nLock"), ("scroll", "Scroll\nLock")):
        im, d, k = canvas(12, 6, 18, (0, 0, 0, 0))
        for i, q in enumerate(s.split("\n")):
            line_text(d, 6, 1.6 + 2.5 * i, q, "Helvetica Neue:style=Bold", 1.5, (206, 207, 210, 255), k, "mm")
        put("k" + n, shrink(im))
    dt.im.save(f"{a}/dim_decals.png")
    flakes(f"{a}/dim_flake.png")

    from machines import dim8100_kbd

    out["keys"] = key_atlas(f"{a}/dim_keys.png", dim8100_kbd.layout())
    return out
