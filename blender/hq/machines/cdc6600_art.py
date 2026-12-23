"""Printed matter of the CDC 6600: the wiring side (cdc6600_wires_art.py), gauge dials and labels of the refrigeration panel, name plates,
chassis letters, keycaps, plain colours, and the two pictures of the display console. All drawn here."""

import math

import art
from art import Image
from machines import cdc6600_layout as lay
from machines import cdc6600_wires_art as wires

FUTURA, FUTURA_BOLD, HELV = "Futura:style=Medium", "Futura:style=Bold", "Helvetica Neue:style=Medium"
W, HH = 2048, 3072
ALU, NAVY, INK, WHITE = (185, 183, 176), (23, 24, 38), (24, 23, 25), (226, 226, 222)
LABELS = {  # words on the navy panel: text, height of the capitals in mm
    "TEMPERATURE": 5.6, "HIGH": 4.0, "LOW": 4.0, "CHASSIS POWER": 5.0, "ALL FUSES SLO-BLO": 5.0, "OUTLET": 4.2, "15 AMP": 4.0, "SIGNAL CIRCUIT": 4.2, "1½ AMP": 4.0,
    "COMPRESSOR": 5.0, "ON": 4.6, "CONDENSER": 5.6, "CHASSIS 1": 5.6, "CHASSIS 2": 5.6, "CHASSIS 3": 5.6, "CHASSIS 4": 5.6,
}  # fmt: skip
SMALL = {f"CHASSIS   {i}": 4.4 for i in (1, 2, 3, 4)}
FUSE = "¼ A"
SIDES = "ABCDEFGHIJKLMNOPQR"
ROWS = ["0123456789", "QWERTYUIOP+-", "ASDFGHJKL*/", "ZXCVBNM,.()"]


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def brushed(w, h, tone=ALU, seed=3):
    import numpy as np

    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, 1)) * 2.4 + rng.normal(0, 1, (h, w)) * 1.4
    return Image.fromarray(np.clip(np.array(tone)[None, None, :] + n[..., None], 0, 255).astype("uint8"))


def word(s, h, k, ink, bg, spec=FUTURA, squeeze=1.0, pad=1.2):
    """A word with capitals h mm high at k pixels a millimetre, on its own ground."""
    f = art.font(spec, 100)
    cap = f.getbbox("H")
    f = art.font(spec, 100 * h * k * 3 / (cap[3] - cap[1]))
    x0, y0, x1, y1 = f.getbbox(s)
    p = pad * k * 3
    im = Image.new("RGB", (round(x1 - x0 + 2 * p), round(y1 - y0 + 2 * p)), bg)
    art.ImageDraw.Draw(im).text((p - x0, p - y0), s, font=f, fill=ink)
    return im.resize((max(1, round(im.width * squeeze / 3)), max(1, round(im.height / 3))), Image.LANCZOS)


def dial(px, first, last, step, names, plate):
    """Pressure gauge: black scale over three quarters of the circle, an outer red scale, its plate at the bottom."""
    q = px * 3
    im = Image.new("RGB", (q, q), (236, 233, 224))
    d = art.ImageDraw.Draw(im)
    c = q / 2

    def at(v, r):
        a = math.radians(222 - 264 * (v - first) / (last - first))
        return (c + r * c * math.cos(a), c - r * c * math.sin(a))

    n = round((last - first) / step)
    for i in range(n * 5 + 1):
        v = first + step * i / 5
        big = i % 5 == 0
        d.line((*at(v, 0.80), *at(v, 0.70 if big else 0.75)), fill=INK, width=round(q * (0.006 if big else 0.0035)))
        d.line((*at(v, 0.86), *at(v, 0.90 if big else 0.885)), fill=(186, 74, 52), width=round(q * 0.004))
    for r, ink in ((0.80, INK), (0.86, (186, 74, 52))):
        d.line([at(first + (last - first) * i / 80, r) for i in range(81)], fill=ink, width=round(q * 0.004))
    f = art.font("Futura:style=Condensed Medium", q * (0.066 if last > 200 else 0.078))
    for v, s in names:
        d.text(at(v, 0.565), s, font=f, fill=INK, anchor="mm")
    f = art.font(FUTURA, q * 0.02)
    d.text((c * 0.55, q * 0.80), "IN. HG VAC.", font=f, fill=INK, anchor="mm")
    d.text((c * 1.45, q * 0.80), "PSIG", font=f, fill=INK, anchor="mm")
    d.rounded_rectangle((c - q * 0.125, c - q * 0.12, c + q * 0.125, q * 1.2), q * 0.12, fill=plate)
    d.rectangle((c - q * 0.07, c + q * 0.03, c + q * 0.07, c + q * 0.26), fill=(24, 18, 18))
    for x in (-0.08, 0, 0.08):
        d.ellipse((c + (x - 0.012) * q, c + 0.36 * q, c + (x + 0.012) * q, c + 0.384 * q), fill=(224, 222, 214))
    return im.resize((px, px), Image.LANCZOS)


def system_strip(k):
    """COMPUTER SYSTEM, widely spaced black letters on the lower bar of the door plate: 496 x 21.5 mm."""
    im = brushed(round(496 * k), round(21.5 * k))
    d = art.ImageDraw.Draw(im)
    f = art.font("Futura:style=Condensed Medium", 10.6 * k * 1.36)
    for s, x in zip("COMPUTERSYSTEM", (141, 274, 411, 545, 677, 807, 934, 1064, 1327, 1459, 1592, 1723, 1856, 1992), strict=True):
        d.text(((x - 35) / 4.177 * k, 10.9 * k), s, font=f, fill=INK, anchor="mm", stroke_width=round(0.22 * k))
    return im


def console_plate(k):
    """CONTROL DATA | 6600 on the small plate that stands on the console: 262 x 38 mm."""
    q = k * 3
    im = Image.new("RGB", (round(262 * q), round(38 * q)), (20, 20, 22))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=ALU, width=round(2.6 * q))
    d.rectangle((183.4 * q, 0, 185 * q, 38 * q), fill=ALU)
    # the strokes of the letters on the door, smaller: words from 12.5 to 176 mm, digits from 197 to 248
    for i, (p, closed) in enumerate(lay.letters()):
        digit = i >= len(lay.letters()) - 6
        x0, u0, kx, z0, v0, ky = (199, 1316, 48 / 696, 9.6, 490, 18.6 / 240) if digit else (15, 165, 158 / 1816, 9.6, 98, 18.6 / 172)
        pts = [((x0 + (x - u0) * kx) * q, (z0 + (y - v0) * ky) * q) for x, y in p]
        d.line(pts + pts[:1] if closed else pts, fill=WHITE, width=round(2.5 * q), joint="curve")
    return im.resize((round(262 * k), round(38 * k)), Image.LANCZOS)


def control_label(k):
    """Front of the pressure control on the cooler: 96 x 40 mm, only the maker's word and two scales are readable in the photo."""
    q = k * 3
    im = Image.new("RGB", (round(96 * q), round(40 * q)), (226, 226, 222))
    d = art.ImageDraw.Draw(im)
    for x in (4, 43):
        d.rectangle((x * q, 5 * q, (x + 14) * q, 34 * q), fill=(74, 74, 76))
        for i in range(7):
            d.line(((x + 3) * q, (8 + 3.8 * i) * q, (x + 11) * q, (8 + 3.8 * i) * q), fill=(30, 30, 32), width=round(0.5 * q))
    for i in range(4):
        d.line((26 * q, (15 + 2.6 * i) * q, 34 * q, (15 + 2.6 * i) * q), fill=(90, 90, 90), width=round(0.6 * q))
    d.text((78 * q, 13 * q), "Ranco", font=art.font("Brush Script MT:style=Italic", 13 * q), fill=INK, anchor="mm")
    d.line((66 * q, 19.4 * q, 90 * q, 19.4 * q), fill=(80, 80, 80), width=round(0.6 * q))
    d.ellipse((74 * q, 24 * q, 82 * q, 32 * q), outline=(60, 60, 60), width=round(0.7 * q))
    return im.resize((round(96 * k), round(40 * k)), Image.LANCZOS)


def keycap(s, mm, k):
    """Top of a key, legend a little above its middle."""
    q = k * 3
    im = Image.new("RGB", (round(mm * q), round(mm * q)), rgb(lay.FLAT["cd_key"][0]))
    word_key = len(s) > 1
    size = 2.7 if word_key else 5.3
    f = art.font(HELV, size * q * 1.39)
    box = f.getbbox(s)
    t = Image.new("L", (box[2] - box[0] + 8, box[3] - box[1] + 8), 0)
    art.ImageDraw.Draw(t).text((4 - box[0], 4 - box[1]), s, font=f, fill=255, stroke_width=0 if word_key else round(0.02 * q))
    t = t.resize((round(t.width * (0.94 if word_key else 1.14)), t.height), Image.LANCZOS)
    base = 0.62 * mm * q  # foot of the capitals
    top = base - size * q
    y = base - t.height + 4 if s in ",." else (top + base) / 2 - t.height / 2
    im.paste((40, 39, 42) if word_key else (238, 238, 234), (round(mm * q / 2 - t.width / 2), round(y)), t)
    return im.resize((round(mm * k), round(mm * k)), Image.LANCZOS)


def artwork(a):
    sheet = Image.new("RGB", (W, HH), (120, 120, 120))
    shine = Image.new("RGB", (W, HH), (255, 150, 0))
    out = {}

    def add(n, im, x, y, rough, metal):
        if x + im.width > W or y + im.height > HH:
            raise ValueError(f"{n} runs off the sheet")
        sheet.paste(im.resize((im.width + 4, im.height + 4)), (x - 2, y - 2))  # its own colours round it, for the small mip levels
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x - 2, y - 2, x + im.width + 2, y + im.height + 2))
        out[n] = (x / W, 1 - (y + im.height) / HH, (x + im.width) / W, 1 - y / HH)

    add("wires", wires.draw(1.75), 4, 4, 0.6, 0.0)
    x0 = 1170
    strip = system_strip(3.48)
    cut = round(lay.STRIP * 3.48)
    for i, (u0, u1) in enumerate(((0, cut), (cut, strip.width))):  # too wide for the space beside the wiring
        add(f"system{i}", strip.crop((u0, 0, u1, strip.height)), x0, 4 + 80 * i, 0.42, 0.55)
    add("console_plate", console_plate(3.3), x0, 170, 0.4, 0.0)
    psi = [(-30, "30"), (10, "10"), (30, "30"), (50, "50"), (70, "70"), (90, "90"), (110, "110"), (130, "130"), (150, "150")]
    add("dial", dial(430, -30, 150, 10, psi, (110, 43, 29)), x0, 304, 0.18, 0.0)
    psi = [(-25, "30")] + [(v, str(v)) for v in range(25, 301, 25)]
    add("condenser", dial(430, -25, 300, 25, psi, (22, 22, 26)), x0 + 436, 304, 0.18, 0.0)
    add("control", control_label(5), x0, 744, 0.4, 0.0)
    x, y = x0, 960
    marks = [(s, word(s, h, 6.5, WHITE, NAVY)) for s, h in (LABELS | SMALL).items()]
    marks.append(("fuse", word(FUSE, 3.6, 6.5, WHITE, (30, 31, 38))))
    ground = rgb(lay.FLAT["cd_frame"][0])
    marks += [("s" + s, word(s, 9.5, 6, (52, 50, 52), ground, HELV)) for s in SIDES]
    marks += [(f"T{i:02}", word(f"T{i:02}", 6.5, 6, (52, 50, 52), ground, HELV)) for i in range(1, 13)]
    shelf, size = 0, {}
    for n, im in marks:
        if x + im.width > W - 4:
            x, y, shelf = x0, y + shelf + 6, 0
        navy = n in LABELS or n in SMALL or n == "fuse"
        add(n, im, x, y, 0.5, 0.0 if navy else 0.15)
        size[n] = (im.width / (6.5 if navy else 6), im.height / (6.5 if navy else 6))
        x, shelf = x + im.width + 6, max(shelf, im.height)
    y += shelf + 8
    for i, n in enumerate(wires.PAIRS):
        add("pair_" + n, wires.strip(n), x0 + 104 * i, y, 0.55, 0.0)
    y += 24
    flat = {}
    for i, (n, (c, rough, metal)) in enumerate(lay.FLAT.items()):
        add(n, Image.new("RGB", (40, 40), rgb(c)), x0 + 44 * (i % 18), y + 44 * (i // 18), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for i, s in enumerate(["", "BKSP", "CR", "=", *"".join(ROWS)]):
        add("key" + s, keycap(s, 12.65, 9.6), 4 + 126 * (i % 16), 2366 + 126 * (i // 16), 0.42, 0.0)
    sheet.save(f"{a}/cdc6600_print.png")
    shine.save(f"{a}/cdc6600_shine.png")
    return out | {"flat": flat, "size": size}
