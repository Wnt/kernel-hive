"""Printed matter of the DPS 8/70M cabinets, all drawn: strip legends, the panels inside the left doors, power
panels, wire-wrap, and patches of plain colour. The big letters are not here: they are cut as meshes from the outlines in
dps8_racks_layout.py. What each was drawn from: dps8_racks.sources.md. No serial numbers."""

import math
import random

import art
from machines import dps8_racks_layout as lay

BOLD, PLAIN = "Helvetica:bold", "Helvetica"
CREAM, INK, BLACK = (226, 222, 204), (24, 24, 26), (22, 22, 24)
FLAT = {"dr_ink": "#141113", "dr_letter": "#e9e8e2", "dr_rule": "#cfcbb6", "dr_red": "#a32a24", "dr_void": "#070708", "dr_soft": "#1a1a1c", "dr_blue": "#2f719c",
        "dr_orange": "#bd3524", "dr_cap": "#2b2b2f", "dr_green": "#23c07a", "dr_lampred": "#e2342e", "dr_dim": "#0f3b2a", "dr_dimred": "#4a1412", "dr_yellow": "#c79a2c",
        "dr_edge": "#b5ae90", "dr_board": "#463a24", "dr_grey": "#7d8186", "dr_bluecap": "#2b5b88", "dr_cream": "#d9d4bd", "dr_wire": "#d8d5cb", "dr_copper": "#99512a",
        "dr_steel": "#b9b8b0", "dr_frame": "#141416", "dr_hose": "#8f9090", "dr_zinc": "#a5a391", "dr_edgelight": "#34353b", "dr_doorbox": "#6b6a66"}  # fmt: skip


def put(d, x, y, s, h, ink, anchor="mm", spec=BOLD):
    """Capitals h px high, anchored on their own middle line."""
    f = art.font(spec, h / 0.72)
    d.text((x, y), s, font=f, fill=ink, anchor=anchor[0] + "m")


def panel(name, ppm):
    p = lay.PANELS[name]()
    x0, y0, x1, y1 = p["frame"]
    ss = 2
    k = p["size"][0] / (x1 - x0) * ppm * ss
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), BLACK)
    d = art.ImageDraw.Draw(im)
    w = max(2, round(0.7 * ppm * ss))

    def q(x, y):
        return (x - x0) * k, (y - y0) * k

    for b in p["bar"]:
        d.rectangle((*q(*b[:2]), *q(*b[2:])), fill=CREAM)
    for b in p["b"]:
        d.rounded_rectangle((*q(*b[:2]), *q(*b[2:])), radius=1.2 * ppm * ss, outline=CREAM, width=w)
    if "poly" in p:
        q0 = [q(*c) for c in p["poly"]]
        d.line([*q0, *q0[:2]], fill=CREAM, width=w, joint="curve")
    for ln in p["l"]:
        d.line((*q(*ln[:2]), *q(*ln[2:])), fill=CREAM, width=w)
    for a, b, c, e, s in p["w"]:
        d.rectangle((*q(a, b), *q(c, e)), fill=(10, 10, 11), outline=(70, 70, 72), width=w)
        put(d, *q((a + c) / 2, (b + e) / 2), s, (e - b) * 0.26 * k, CREAM)
    for t in p["t"]:
        put(d, *q(t[0], t[1]), t[2], t[3] * k * 0.92, INK if len(t) > 5 else CREAM, t[4])
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def legends(ppm):
    """Words of the operator strip: one see-through sheet over the area x 190..424, y 12..43 mm of the plate."""
    ss = 2
    k = ppm * ss
    im = art.Image.new("RGBA", (round(234 * k), round(31 * k)), (232, 230, 220, 0))
    d = art.ImageDraw.Draw(im)
    ink = (232, 230, 220, 255)
    for x, s in zip(lay.LAMPS, ("OVERTEMP", "TROUBLE", "READY", "NORMAL", "TEST", "AC PRESENT"), strict=False):
        put(d, (x - 190 - (1.6 if s == "OVERTEMP" else 0)) * k, 4.6 * k, s, 2.05 * k, ink)
    for x, y, s in ((370.5, 36.0, "POWER"), (361.0, 40.3, "OFF"), (381.0, 40.3, "ON"), (402.5, 40.3, "ALARM RESET"), (324.5, 40.3, "CABINET SHUTDOWN")):
        put(d, (x - 190) * k, (y - 12) * k, s, 2.05 * k, ink)
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def wirewrap(w, h, ppm, seed=8):
    """The rear of the card cage: brown pin field under bundles of twisted yellow wire, white lacing."""
    rng = random.Random(seed)
    W, H = round(w * ppm), round(h * ppm)
    im = art.Image.new("RGB", (W, H), (52, 38, 32))
    d = art.ImageDraw.Draw(im)
    for y in range(0, H, 6):
        for x in range(0, W, 5):
            d.point((x, y), fill=(120, 100, 86))
    for y in (0.2, 0.4, 0.6, 0.8):
        d.rectangle((0, y * H - 5, W, y * H + 5), fill=(26, 24, 26))
    ink = [(188, 164, 88), (212, 190, 112), (160, 138, 70), (118, 98, 48), (206, 156, 52), (90, 74, 40)]
    for i in range(900):
        x = W * (0.5 + 0.36 * max(-1.25, min(1.25, rng.gauss(0, 0.62))))
        y = rng.uniform(-0.1, 0.95) * H
        n = rng.randint(6, 22)
        step, pts = H * 0.022, []
        a = rng.uniform(-0.12, 0.12)
        for j in range(n):
            pts.append((x, y + j * step))
            a += rng.uniform(-0.07, 0.07) - 0.05 * (x / W - 0.5)
            x += a * step
        d.line(pts, fill=ink[i % len(ink)], width=2 if i % 3 else 1, joint="curve")
    for i in range(420):  # short ends curl out to the pins at the sides
        s = rng.choice((-1, 1))
        x, y = W * (0.5 + s * 0.34), rng.uniform(0, H)
        r = rng.uniform(8, 34)
        d.arc((x - r, y - r / 2, x + r, y + r / 2), rng.randint(0, 180), rng.randint(200, 360), fill=ink[i % 5], width=1)
    for i in range(12):
        y = (i + 0.4) / 12 * H
        d.line([(0, y + 14), (W * 0.5, y + 4), (W, y - 16)], fill=(222, 214, 190), width=2)
    return im


def mesh(w, h, ppm):
    im = art.Image.new("RGB", (round(w * ppm), round(h * ppm)), (38, 32, 26))
    d = art.ImageDraw.Draw(im)
    for j, y in enumerate(range(2, im.height, 5)):
        for x in range(2 + 3 * (j % 2), im.width, 6):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(112, 100, 78))
    return im


def zinc(w, h, ppm, seed):
    """Bare sheet with a faint cloud, as the regulator fronts of open-01."""
    rng = random.Random(seed)
    im = art.Image.new("RGB", (16, 10))
    im.putdata([tuple(round(c * rng.uniform(0.94, 1.05)) for c in (166, 164, 146)) for _ in range(160)])
    im = art.Image.merge("RGB", [im.convert("L").point(lambda v, c=c: round(v * c)) for c in (1.02, 1.0, 0.89)])
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.BICUBIC)


def power(name, w, h, ppm):
    """Fronts in the power column, words and controls after the CPU power panel figure."""
    im = zinc(w, h, ppm, len(name) + ord(name[-1]))
    d = art.ImageDraw.Draw(im)
    k, dark = ppm, (34, 33, 30)

    def tx(x, y, s, c=2.2):
        put(d, x * k, y * k, s, c * k, dark)

    def dot(x, y, r=2.0, c=(40, 40, 38)):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c, outline=dark)

    if name == "regulator":
        d.rounded_rectangle((20 * k, 4 * k, 262 * k, (h - 4) * k), radius=6 * k, outline=(112, 108, 92), width=2)
        d.rectangle((96 * k, 16 * k, 160 * k, (h - 28) * k), fill=(190, 142, 46))
        for i in range(9):
            y = (24 + i * (h - 60) / 8) * k
            d.line((101 * k, y, (150 - 9 * (i % 3)) * k, y), fill=(120, 84, 24), width=2)
        dot(62, h / 2, 5)
        tx(62, h / 2 + 10, "FAULT", 3)
        dot(250, h / 2, 5)
        tx(250, h / 2 - 11, "F1 OPEN", 2.6)
    elif name == "control":
        d.line((0, h * 0.43 * k, w * k, h * 0.43 * k), fill=dark, width=3)
        tx(140, 9, "CONFIDENCE", 3)
        for i, s in enumerate(("A1", "A2", "A0", "A3", "A4")):
            dot(104 + 18 * i, 18)
            tx(104 + 18 * i, 25, s)
        for x, s, c in ((28, "AC ON", (214, 60, 40)), (66, "LOW AIR", None), (106, "OT", None), (131, "REG", None), (148, "LOGIC", None), (162, "+24V", None), (175, "A0", None), (189, "A1", None),
                        (203, "A2", None), (217, "A3", None), (231, "A4", None), (251, "CONT", None)):  # fmt: skip
            dot(x, h * 0.31, 2, c or (40, 40, 38))
            tx(x, h * 0.31 + 7, s, 1.9)
        for x0, x1, s in ((12, 82, "REG. CONTROL"), (97, 195, "MARGINS"), (223, 266, "POWER")):
            d.rectangle((x0 * k, h * 0.53 * k, x1 * k, (h - 9) * k), outline=dark, width=2)
            tx((x0 + x1) / 2, h * 0.53 + 5, s, 2.6)
        for x, y in ((22, 0.69), (47, 0.69), (72, 0.69), (47, 0.85), (72, 0.85), (110, 0.69), (132, 0.69), (153, 0.69), (175, 0.69), (132, 0.85), (153, 0.85), (175, 0.85), (243, 0.85), (257, 0.85)):
            dot(x, h * y, 3.2, (225, 224, 214))
        dot(212, h * 0.72, 3)
        tx(212, h * 0.72 + 8, "ALARM RESET", 1.9)
    elif name == "entry":
        for x, s in ((57, "F2"), (93, "F1")):
            dot(x, 16, 5)
            tx(x - 12, 16, s)
        for x, s in ((56, "FAN"), (93, "REGULATORS")):
            d.rectangle(((x - 14) * k, 36 * k, (x + 14) * k, 62 * k), fill=(20, 20, 21))
            for i in range(3):
                d.rectangle(((x - 12 + 8.6 * i) * k, 45 * k, (x - 5.5 + 8.6 * i) * k, 54 * k), fill=(216, 212, 198))
            tx(x, 67, s)
        d.rectangle((60 * k, 4 * k, 190 * k, 8 * k), fill=(198, 150, 40))
    elif name == "breaker":
        d.rectangle((128 * k, 22 * k, 186 * k, (h - 22) * k), fill=(16, 16, 17))
        d.rectangle((92 * k, 16 * k, 112 * k, (h - 16) * k), fill=(198, 150, 40))
        d.polygon([(200 * k, 40 * k), (200 * k, 80 * k), (232 * k, 60 * k)], fill=(205, 160, 45), outline=dark)
        tx(157, 14, "CIRCUIT BREAKER", 3)
    elif name == "voltage":
        d.rectangle((137 * k, 10 * k, 193 * k, (h - 12) * k), outline=dark, width=2)
        for x in (143, 187):
            d.rectangle(((x - 1.5) * k, 26 * k, (x + 1.5) * k, 44 * k), fill=(30, 30, 30))
        tx(165, 34, "VOLT ADJ")
        dot(210, h / 2, 4)
        tx(226, h / 2, "FAULT")
    elif name in ("maint", "scope"):
        im = art.Image.new("RGB", im.size, (196, 194, 184))
        d = art.ImageDraw.Draw(im)
        ink = (30, 30, 32)
        if name == "maint":  # IOM and CPU
            tx(w / 2, 11, "MAINT. PANEL", 4)
            dot(w / 2, 26, 7)
            for y, s in ((41, "LOCAL TERMINAL"), (69, "REMOTE TERMINAL")):
                tx(w / 2, y, s, 3.8)
                d.rounded_rectangle(((w / 2 - 19) * k, (y + 9) * k, (w / 2 + 19) * k, (y + 18) * k), radius=4.5 * k, fill=ink)
        else:  # MMU
            tx(w / 2, 20, "MAINT.", 5.5)
            dot(w / 2, 33, 7)
            for x, s in ((22, "LOCAL"), (62, "REMOTE")):
                tx(x, 48, s, 4.6)
                d.rounded_rectangle(((x - 4.5) * k, 55 * k, (x + 4.5) * k, 98 * k), radius=4.5 * k, fill=ink)
            d.line((0, 104 * k, w * k, 104 * k), fill=dark, width=2)
            tx(w / 2, 114, "SCOPE", 5)
            dot(w / 2, 128, 7)
            tx(w / 2, 144, "GATE", 5)
    elif name == "warn":
        im = art.Image.new("RGB", im.size, (202, 154, 42))
        d = art.ImageDraw.Draw(im)
        d.polygon([(w / 2 * k, 8 * k), (12 * k, 62 * k), ((w - 12) * k, 62 * k)], outline=dark, width=4)
        tx(w / 2, 44, "!", 20)
        for i in range(6):
            d.line((10 * k, (76 + 7 * i) * k, (w - 12 - 6 * (i % 3)) * k, (76 + 7 * i) * k), fill=(110, 78, 22), width=2)
    return im


POWER = {"regulator": (280, 145), "control": (280, 172), "entry": (280, 82), "breaker": (280, 128), "voltage": (280, 92), "maint": (84, 95), "scope": (84, 164), "warn": (84, 122)}


def signs(path):
    """Everything the far version must keep legible, on one sheet: the six strips, the blue panel, a black patch."""
    w, h = lay.PLATE[1] - lay.PLATE[0], lay.STRIP[1] - lay.STRIP[0]
    ss, px = 3, 900 / w  # sheet pixels a millimetre on the strips
    sheet, out = art.Image.new("RGB", (2048, 1024), FLAT["dr_void"]), {}

    def put_at(n, im, x, y):
        im = im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)
        sheet.paste(im, (x, y))
        out[n] = ((x + 1) / 2048, 1 - (y + im.height - 1) / 1024, (x + im.width - 1) / 2048, 1 - (y + 1) / 1024)

    def outline(d, glyph, x, y, kx, ky, k, fill, bg):
        for i, c in enumerate((glyph[0], *glyph[1])):
            d.polygon([((x + a * kx) * k, (y + b * ky) * k) for a, b in c], fill=bg if i else fill)

    k = px * ss
    l1, l2 = lay.LINES
    for i, (unit, _, word, number) in enumerate(lay.CABINETS):
        for side in (0, 1):
            im = art.Image.new("RGB", (round(w * k), round(h * k)), FLAT["dr_soft"])
            d = art.ImageDraw.Draw(im)

            def rule(xa, xb, y, d=d):
                d.rectangle((xa * k, (y - 0.7) * k, xb * k, (y + 0.7) * k), fill=FLAT["dr_rule"])

            if side:
                g = lay.WIDE
                rule(0, w - 2, l1)
                rule(0, lay.GAP[0] * g, l2)
                rule(lay.GAP[1] * g, w - 2, l2)
                d.rectangle(((w - 3.4) * k, l1 * k, (w - 2) * k, l2 * k), fill=FLAT["dr_rule"])
                words = legends(k)
                im.paste(words, (round(190 * g * k), round(12 * k)), words)
                for j, x in enumerate(lay.LAMPS):
                    on = unit == "cpu" or j > 1
                    c = ("dr_lampred" if on else "dr_dimred") if j < 2 else "dr_green"
                    for r, col in ((3.4, FLAT["dr_void"]), (2.3, tuple(int(FLAT[c][n : n + 2], 16) * 3 // 4 for n in (1, 3, 5)))):
                        d.ellipse(((x * g - r) * k, (lay.LAMP_Y - r) * k, (x * g + r) * k, (lay.LAMP_Y + r) * k), fill=col)
                for x0, x1, y0, y1 in (lay.STOP, lay.KEYS):
                    d.rectangle((x0 * g * k, y0 * k, x1 * g * k, y1 * k), fill=FLAT["dr_void"])
                for x0, x1, col in lay.CAPS:
                    d.rectangle((x0 * g * k, 45.8 * k, x1 * g * k, 65.8 * k), fill=FLAT[col])
            else:
                x, y0 = lay.word_start(word), (l1 + l2) / 2 - lay.CAP * 0.15
                for y in (l1, l2):
                    rule(5, x - 4, y)
                    rule(434, w - 0.5, y)
                d.rectangle((5 * k, l1 * k, 6.4 * k, l2 * k), fill=FLAT["dr_rule"])
                for c in word:
                    glyph, gw = lay.letter(c)
                    for c2 in (glyph[0], *glyph[1]):
                        q = [((x + a * 0.3) * k, (y0 + b * 0.3) * k) for a, b in c2]
                        d.line([*q, *q[:2]], fill=FLAT["dr_rule"], width=round(1.4 * k), joint="curve")
                    x += gw * 0.3 + 1.8
                glyph, gw = lay.letter(number)
                outline(d, glyph, 413.5 - gw * 0.135, (l1 + l2) / 2 - lay.CAP * 0.1675, 0.27, 0.335, k, FLAT["dr_red" if number == "B" else "dr_letter"], FLAT["dr_soft"])
            put_at(f"{unit}{side}", im, 0, (2 * i + side) * 170)
    z = lay.BLUE[1] - lay.BLUE[0]
    k = 1.6 * ss
    im = art.Image.new("RGB", (round(w * k), round(z * k)), FLAT["dr_blue"])
    for glyph in lay.dps8():
        outline(art.ImageDraw.Draw(im), glyph, 0, 0, lay.WIDE, 1, k, FLAT["dr_ink"], FLAT["dr_blue"])
    put_at("blue", im, 940, 8)
    out["black"] = (1900 / 2048, 0.4, 1960 / 2048, 0.6)
    sheet.save(path)
    return out


def artwork(a):
    out = {}
    at = art.Atlas(4096, 4096, (22, 22, 24, 255), 6)

    def add(name, im):
        out[name] = (at.add(im.convert("RGBA")), im.width / im.height)

    add("iom", panel("iom", 3.5))
    add("scu", panel("scu", 4.0))
    add("wrap", wirewrap(310, 1560, 1.35))
    add("cpu", panel("cpu", 4.2))
    add("syn", panel("syn", 4.0))
    for n, (w, h) in POWER.items():
        add("p_" + n, power(n, w, h, 3.4))
    add("mesh", mesh(250, 262, 2.4))
    out["flat"] = {}
    for n, c in FLAT.items():
        r = at.add(art.Image.new("RGBA", (22, 22), c))
        out["flat"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dps8_racks_print.png")
    out["signs"] = signs(f"{a}/dps8_racks_signs.png")
    im = legends(14)
    side = 2 ** math.ceil(math.log2(im.width + 8))
    dt = art.Atlas(side, side // 4, (232, 230, 220, 0), 4)
    out["legends"] = (dt.add(im), im.width / im.height)
    dt.im.save(f"{a}/dps8_racks_decals.png")
    return out
