"""Drawn faces for the insides of the VAX-11/780 cabinets, all on one sheet with every flat colour; a second sheet says
how rough and how metallic each of them is. Nothing is cut from a photo. Sources: vax780_racks.sources.md, "Inside"."""

import math
import random

import art
import inside_art as ia
from machines import vax780_art as va
from machines import vax780_layout as lay

SIZE = (4096, 2816)
WHITE, INK = (232, 230, 222), (26, 26, 28)
# flat colours: (sRGB, roughness, metalness); the first ones stand for the closed model's materials of those names
FLAT = {
    "zinc": ((150, 137, 96), 0.52, 0.75), "steel": ((184, 184, 186), 0.34, 0.9), "olive": ((74, 70, 50), 0.5, 0.3), "gapside": ((21, 20, 15), 0.7, 0),
    "vaxvoid": ((3, 3, 3), 1, 0), "black": ((19, 19, 22), 0.6, 0), "smoke": ((52, 52, 58), 0.5, 0),
    "zincdark": ((104, 97, 74), 0.56, 0.75), "alu": ((196, 192, 178), 0.42, 0.45), "lever": ((104, 104, 109), 0.42, 0.85), "edgebar": ((134, 129, 118), 0.45, 0.85), "blank": ((38, 39, 43), 0.5, 0),
    "brass": ((168, 146, 92), 0.35, 0.8), "card": ((34, 40, 38), 0.55, 0), "cardedge": ((92, 98, 66), 0.6, 0), "chipb": ((30, 30, 32), 0.45, 0),
    "chipc": ((84, 72, 70), 0.55, 0), "pins": ((196, 196, 190), 0.35, 0.8), "gold": ((202, 164, 84), 0.3, 0.9), "resistor": ((168, 116, 70), 0.5, 0),
    "jumper": ((86, 48, 34), 0.5, 0), "greencap": ((34, 134, 58), 0.4, 0), "tubular": ((186, 184, 172), 0.45, 0.2), "can": ((190, 180, 156), 0.3, 0.9),
    "redled": ((190, 26, 30), 0.25, 0), "ledoff": ((70, 14, 16), 0.3, 0), "ledgreen": ((24, 92, 62), 0.3, 0), "guidew": ((206, 204, 198), 0.5, 0), "guidep": ((122, 44, 92), 0.5, 0),
    "ribbon": ((146, 148, 150), 0.55, 0), "coax": ((58, 58, 64), 0.5, 0), "wirered": ((176, 32, 30), 0.45, 0), "wireblack": ((22, 22, 24), 0.45, 0),
    "nylon": ((224, 220, 204), 0.45, 0), "pcbdark": ((28, 40, 38), 0.55, 0), "drum": ((66, 68, 74), 0.5, 0.2), "motor": ((40, 41, 45), 0.5, 0.2),
    "ecream": ((206, 198, 172), 0.5, 0), "drive": ((176, 170, 154), 0.55, 0), "plasticw": ((222, 220, 210), 0.45, 0), "blackp": ((20, 20, 22), 0.5, 0),
    "capblue": ((44, 62, 104), 0.4, 0), "capsilver": ((176, 178, 180), 0.35, 0.8), "transformer": ((64, 58, 50), 0.6, 0.1), "copper": ((172, 104, 66), 0.35, 0.8),
    "yellow": ((206, 176, 50), 0.5, 0), "orange": ((206, 84, 36), 0.55, 0), "band": ((226, 224, 214), 0.5, 0), "hole": ((8, 8, 8), 1, 0), "sleeve": ((104, 104, 108), 0.5, 0),
    "tinned": ((176, 174, 166), 0.38, 0.85), "sink": ((46, 47, 50), 0.5, 0.4), "ceramic": ((206, 200, 184), 0.7, 0), "capgrey": ((150, 154, 158), 0.45, 0.1),
    "pcbgreen": ((46, 78, 54), 0.5, 0), "cordbrown": ((98, 62, 40), 0.45, 0), "cordblue": ((44, 74, 130), 0.45, 0),
}  # fmt: skip
ALIAS = {"p_" + n: (c, 0.45, 0) for n, c in va.PLAIN.items()}


OLIVE = (152, 140, 100)


def plated(w, h, k, seed, base=OLIVE, light=1.0):
    """Yellow zinc plate: soft clouds of purple, green and straw over the metal."""
    r = random.Random(seed)
    small = art.Image.new("RGB", (max(4, round(w / 45)), max(4, round(h / 45))))
    tints = [(140, 126, 140), (128, 142, 116), (170, 154, 98), (154, 128, 116), (130, 136, 140)]
    tints = [tuple(round(c * light) for c in t) for t in tints]
    small.putdata([ia.mix(base, r.choice(tints), r.uniform(0.05, 0.65)) for _ in range(small.width * small.height)])
    im = small.resize((round(w * k), round(h * k)), art.Image.BICUBIC)
    d = art.ImageDraw.Draw(im)
    for _ in range(int(h * 0.8)):  # rolling lines
        y = r.randrange(im.height)
        c = im.getpixel((r.randrange(im.width), y))
        x = r.randrange(im.width)
        d.line((x, y, x + r.randrange(20, 90), y), fill=ia.mix(c, (184, 174, 134), 0.05))
    return im


def put(im, k, s, x, y, cap, ink=INK, spec="Helvetica", anchor="l"):
    """Print with capitals `cap` mm high, middle height y; x is the left end, middle or right end."""
    f = art.font(spec, cap * k / 0.72)
    art.ImageDraw.Draw(im).text((x * k, (y + cap / 2) * k), s, font=f, fill=ink, anchor=anchor + "s")


def supply(k=4.5):
    """Front of an H7100, flat: legends, holes for the lamps, the maker's plate."""
    w, _, h = lay.SUPPLY
    im = plated(w, h, k, 3, (136, 131, 124))
    for y, s in zip((*lay.LAMPS, 98.5), lay.LEGENDS, strict=True):
        put(im, k, s, 26, y, 3.0)
    p = va.digital(8, INK, (176, 170, 140))
    p = p.resize((round(41.5 * k), round(41.5 * k * p.height / p.width)), art.Image.LANCZOS)
    im.paste(p, (round(126 * k), round(6.5 * k)), p)
    put(im, k, "H7100", 147, 26, 5.2, anchor="m")
    put(im, k, "120V @ 12A", 147, 36.5, 2.6, anchor="m")
    put(im, k, "50/60 Hz", 147, 43, 2.6, anchor="m")
    for x, y, s in (
        (79, 245.5, "120V"),
        (79, 252.3, "J-1"),
        (79, 259, "ONLY"),
        (142, 229.5, "J-2"),
        (142, 266, "BATTERY"),
        (142, 272, "ADAPTOR"),
    ):
        put(im, k, s, x, y, 3.0, anchor="m")
    d = art.ImageDraw.Draw(im)
    for x, y in ((42, 6), (110, 6), (42, 104), (108, 104)):
        d.ellipse([v * k for v in (x - 2.6, y - 2.6, x + 2.6, y + 2.6)], fill=(140, 130, 96), outline=(92, 84, 58))
    return im


def traces(w, h, k, seed, holes):
    """Printed board of the H7100: green, tinned tracks between pads, parts outlined. Pattern drawn at random."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), FLAT["pcbgreen"][0])
    d, r = art.ImageDraw.Draw(im), random.Random(seed)
    light, pad = (92, 124, 88), (176, 172, 150)
    for _ in range(holes):
        x, y = r.randrange(4, round(w) - 4), r.randrange(4, round(h) - 4)
        a, b = r.choice((-1, 1)) * r.randrange(6, 40), r.choice((-1, 1)) * r.randrange(4, 26)
        pts = [(x, y), (x + a, y), (x + a, y + b)]
        d.line([(u * k, v * k) for u, v in pts], fill=light, width=max(1, round(k * r.choice((0.8, 1.2, 2)))))
        for u, v in (pts[0], pts[2]):
            d.ellipse([q * k for q in (u - 1.2, v - 1.2, u + 1.2, v + 1.2)], fill=pad)
    return im


def blank_supply(k=2.5):
    return plated(180, 290, k, 8, (128, 134, 118))


def strip(n, k=6):
    """Slot numbers under a cage, highest at the left: odd ones white, even ones dark purple."""
    im = art.Image.new("RGB", (round(n * lay.PITCH * k), round(9 * k)), (14, 14, 16))
    for i in range(1, n + 1):
        put(
            im, k, str(i), (n - i + 0.5) * lay.PITCH, 4.5, 3.6, WHITE if i % 2 else (104, 44, 84), "Helvetica:bold", "m"
        )
    return im


def backplane(w, h, k=2.5, seed=1, n=5600, wire=True):
    """Wire side of the processor's backplane, after the photo of one: twisted pairs, so every wire reads as a row of light
    dashes; they run up, across and aslant, with straw-coloured straight wires low down."""
    r, q = random.Random(seed), k * 2
    im = art.Image.new("RGB", (round(w * q), round(h * q)), (40, 47, 46))
    d = art.ImageDraw.Draw(im)
    for i in range(int(w / 3.2)):
        for j in range(int(h / 3.2)):
            x, y = i * 3.2 * q, j * 3.2 * q
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(70, 84, 78))
    inks = ((150, 152, 144), (126, 129, 122), (176, 177, 168), (150, 146, 104))
    lanes = [r.uniform(0, w) for _ in range(max(3, int(w / 24)))]
    for _ in range(n):
        x, y, ln = r.uniform(0, w), r.uniform(0, h), r.uniform(8, 42)
        t = r.choice((1.57, 1.57, 1.0, 2.1, 2.5, 0.65, 0)) + r.gauss(0, 0.16)
        if r.random() < 0.3:
            x = r.choice(lanes) + r.gauss(0, 3)
        u, v, c = math.cos(t), math.sin(t), r.choice(inks)
        s, turn = r.uniform(0, 2), r.uniform(5, 7)
        while s < ln:  # one lay of the pair: light where it lies on top, dark between
            e = min(s + turn * 0.7, ln)
            d.line(
                ((x + u * s) * q, (y + v * s) * q, (x + u * e + 0.35 * v) * q, (y + v * e - 0.35 * u) * q),
                fill=c,
                width=3,
            )
            d.line(
                ((x + u * e) * q, (y + v * e) * q, (x + u * (s + turn)) * q, (y + v * (s + turn)) * q),
                fill=(20, 22, 22),
                width=3,
            )
            s += turn
    for _ in range(int(w * 0.5)):  # single wires near the foot
        x, y = r.uniform(-20, w), h - abs(r.gauss(0, 1)) * 0.17 * h - 18
        d.line((x * q, y * q, (x + r.uniform(20, 110)) * q, (y + r.gauss(0, 0.8)) * q), fill=(168, 158, 102), width=2)
    if wire:  # the orange wire that both photos show
        for pts in (
            [(0.08, 0.18), (0.6, 0.17), (0.56, 0.24), (0.41, 0.36), (0.4, 1)],
            [(0.05, 0.71), (0.52, 0.71), (0.41, 0.87), (0.4, 1)],
        ):
            d.line([(x * w * q, y * h * q) for x, y in pts], fill=(206, 104, 62), width=5, joint="curve")
    return im.resize((round(w * k / 2), round(h * k / 2)), art.Image.LANCZOS)


def backplane_ms(w, h, k=2.5):
    """Wire side of the memory's backplane: short slanting wires in even rows, green board between the six connector rows."""
    r, q = random.Random(2), k * 2
    im = art.Image.new("RGB", (round(w * q), round(h * q)), (42, 56, 44))
    d = art.ImageDraw.Draw(im)
    for i in range(6):
        for j in range(17):
            y = 4 + 66.4 * i + 3.4 * j
            for g in range(int(w / 3.2)):
                x, c = g * 3.2 + (1.6 if j % 2 else 0), r.randrange(-26, 22)
                if r.random() < 0.9:
                    d.line((x * q, (y + 3.6) * q, (x + 2.6) * q, y * q), fill=(142 + c, 146 + c, 112 + c), width=5)
    for x in (0.2, 0.53, 0.8):  # a few long ones
        d.line((x * w * q, 0, (x * w + 2) * q, h * q), fill=(176, 170, 110), width=4)
    return im.resize((round(w * k / 2), round(h * k / 2)), art.Image.LANCZOS)


def danger(k=4):
    im = art.Image.new("RGB", (round(230 * k), round(28 * k)), (226, 62, 40))
    rows = [("DANGER", ["REMOVE RINGS AND WATCHES", "WHEN SERVICING."], "HIGH CURRENTS"),
            ("DANGER", ["ENLEVER BAGUES ET MONTRES", "AVANT LE DEPANNAGE."], "COURANT DE GRANDE INTENSITE."),
            ("PELIGRO", ["QUITENSE SORTIJAS Y RELOJES", "ANTES DE REPARAR CIRCUITOS"], "ALTA CORRIENTE"),
            ("VORSICHT", ["BEI WARTUNG RINGE", "UND UHREN ABLEGEN."], "HOCHSTROM")]  # fmt: skip
    for i, (a, b, c) in enumerate(rows):
        x = 3 + 57 * i
        put(im, k, a, x, 5.5, 5.2, INK, "Helvetica:bold")
        for j, s in enumerate(b):
            put(im, k, s, x, 12 + 3.8 * j, 1.9)
        put(im, k, c, x, 23, 2.3)
    return im


def warning(k=5):
    """Orange strip over the memory cage, as on another 11/780."""
    im = art.Image.new("RGB", (round(198 * k), round(13 * k)), (214, 112, 44))
    put(im, k, "WARNING", 4, 6.5, 4.6, INK, "Helvetica:bold")
    put(im, k, "SWITCH OFF MEMORY POWER SUPPLY BEFORE REMOVING MEMORY BOARDS", 42, 6.5, 2.7)
    return im


def volts(k=5):
    """Plate over the power supply of the BA11-K; the drawing gives its three words."""
    im = art.Image.new("RGB", (round(90 * k), round(44 * k)), (214, 186, 66))
    for i, t in enumerate(("DANGER", "HIGH", "VOLTAGE")):
        put(im, k, t, 45, 9 + 13 * i, 7, INK, "Helvetica:bold", "m")
    return im


def battery(k=2.5):
    """Battery and time-of-year clock panel; its print cannot be read in the photos, so it is letter shapes only."""
    x0, x1, z0, z1 = lay.BATTERY
    w, h = x1 - x0, z1 - z0
    im, d = ia.sheet(w, h, k, FLAT["ecream"][0])
    ia.grey_text(d, 100 * k, 31 * k, 100 * k, 2, 3.4 * k, (110, 104, 88), 4)
    ia.grey_text(d, 104 * k, 66 * k, 120 * k, 1, 3.4 * k, (110, 104, 88), 5)
    return im


def lsi(k=4):
    """LSI-11 box: the words of the User's Guide, figure 2-1."""
    im, _ = ia.sheet(150, 34, k, (24, 26, 25))
    d = art.ImageDraw.Draw(im)
    d.rectangle((k, k, im.width - k, im.height - k), outline=(92, 104, 60), width=2)
    p = va.digital(6, (150, 148, 138), (22, 22, 24))
    p = p.resize((round(38 * k), round(38 * k * p.height / p.width)), art.Image.LANCZOS)
    im.paste(p, (round(8 * k), round(7 * k)), p)
    for x, s in ((76, "DC ON"), (98, "ENABLE"), (120, "HALT")):
        put(im, k, s, x, 29, 2.4, (176, 176, 166), anchor="m")
    return im


def legs(k=8):
    """Side of a chip in its sixteen-leg case."""
    im, d = ia.sheet(20, 4, k, (22, 24, 24))
    for i in range(8):
        x = (1.2 + 2.54 * i) * k
        d.rectangle((x - 0.55 * k, 0.5 * k, x + 0.55 * k, 4 * k), fill=(190, 190, 184))
    return im


def fronts(k=5):
    """Row of chip ends as they show between the boards' fronts."""
    im, d = ia.sheet(12, 30, k, (16, 17, 18))
    for i in range(8):
        y = (3 + 3.2 * i) * k
        d.rectangle((1 * k, y, 10 * k, y + 1.3 * k), fill=(150, 150, 146))
    return im


def rods(k=8):
    """Resistor on its leads: the body with four colour bands."""
    im, d = ia.sheet(8, 2.4, k, (176, 124, 76))
    for x, c in ((1.6, (92, 52, 30)), (3.0, (150, 40, 30)), (4.4, (196, 110, 40)), (6.4, (190, 160, 80))):
        d.rectangle((x * k, 0, (x + 0.7) * k, im.height), fill=c)
    return im


def clock(k=5):
    """M8232, component side, connector edge down: tracks, pads, contacts and silk screen; the parts are real shapes on it."""
    w, h = lay.BOARD
    q = k / 5
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (98, 101, 95))
    d, r = art.ImageDraw.Draw(im), random.Random(8232)
    for y in range(0, im.height, 6):  # the weave
        d.line((0, y, im.width, y), fill=(92, 95, 89))
    tr, pad, silk = (168, 168, 156), (206, 206, 198), (206, 206, 196)

    def line(pts, ww=2):
        d.line([(x * q, y * q) for x, y in pts], fill=tr, width=round(ww * q))

    def dot(x, y, s=4.0):
        d.ellipse([v * q for v in (x - s, y - s, x + s, y + s)], fill=pad)
        d.ellipse([v * q for v in (x - 1.4, y - 1.4, x + 1.4, y + 1.4)], fill=(40, 40, 38))

    def chip(x, y, n=8):
        for i in range(n):
            for s in (-1, 1):
                dot(x + (i - (n - 1) / 2) * 12.7, y + s * 23, 3.2)

    # bundles that run down to the contacts, as the photo shows them between the columns of chips
    for x0, n, y0, x1 in ((8, 6, 500, 60), (185, 4, 300, 212), (205, 5, 480, 470), (525, 7, 300, 500), (655, 7, 700, 540), (735, 5, 480, 720), (905, 4, 400, 860),
                          (1090, 5, 560, 990), (1110, 4, 720, 1010), (1440, 4, 220, 1345), (1360, 4, 860, 1330), (1520, 3, 1080, 1480), (1660, 4, 800, 1490)):  # fmt: skip
        for i in range(n):
            o = i * 7
            line(
                [
                    (x0 + o, y0 + o * 2),
                    (x0 + o, 1040 + o * 3),
                    (x1 + o, 1140 + o * 3 + abs(x1 - x0) * 0.4),
                    (x1 + o, 1430),
                ]
            )
    for x, y in [*lay.CERAMIC, *lay.PLASTIC]:
        for i in r.sample(range(8), 5):
            a = x + (i - 3.5) * 12.7
            b = r.choice((-1, 1)) * r.uniform(8, 30)
            line([(a, y + 23), (a, y + 45), (a + b, y + 45 + abs(b)), (a + b, y + r.uniform(80, 120))])
            line([(a, y - 23), (a, y - 60)])
            dot(a + b, y + 80, 3.2)
    for x, y in lay.CANS[4:]:  # wide supply tracks from the transistors to the contacts
        if y > 1250:
            line([(x, y + 20), (x + 14, y + 50), (x + 14, 1430)], 11)
    for x, y in [
        *lay.CERAMIC,
        *lay.PLASTIC,
        (646, 117),
        (1525, 117),
        (646, 454),
        (1172, 402),
        (104, 1080),
        (1700, 518),
        (1875, 408),
        (1700, 622),
        (1875, 518),
        (1875, 625),
    ]:
        chip(x, y)
    for x, y in [*lay.RESISTORS, *lay.GREEN, *lay.JUMPERS]:
        dot(x, y - 27, 3.6)
        dot(x, y + 27, 3.6)
        line([(x, y - 27), (x, y + 27)], 3)
    for x in (32, 230, 386, 637, 700, 953, 1048, 1300, 1362, 1616, 1712, 1960):  # rivets of the stiffener
        d.ellipse([v * q for v in (x - 13, 1, x + 13, 27)], fill=(196, 188, 160))
        d.ellipse([v * q for v in (x - 6, 8, x + 6, 20)], fill=(60, 58, 50))
    for x, y, s in (
        (107, 52, "E58"),
        (281, 52, "E51"),
        (466, 52, "E45"),
        (640, 52, "E40"),
        (817, 52, "E36"),
        (1540, 52, "E9"),
        (1707, 456, "E5"),
        (1800, 428, "E3"),
    ):
        put(im, k, s, x / 5, y / 5, 3.6, silk, anchor="m")
    put(im, k, "SIDE 1", 292, 2.6, 2.4, silk)
    put(im, k, "CSWABCDEFHJKLMNPRS", 12, 2.6, 2.4, silk)
    for i, (x, _) in enumerate(lay.RED):  # turned a quarter
        t = art.text(f"CPT{3 - i}", "Helvetica", 3.0 * k * 1.38, silk, 1).rotate(-90, expand=True)
        im.paste(t, (round((x + 20) * q), round(40 * q)), t)
    a = va.digital(6, (98, 101, 95), silk)
    a = a.resize((round(18 * k), round(18 * k * a.height / a.width)), art.Image.LANCZOS)
    im.paste(a, (round(357 * k), round(1 * k)), a)
    # six groups of eighteen contacts, notches between them
    y0 = 1437
    d.rectangle((0, y0 * q, im.width, im.height), fill=(98, 101, 95))
    for g in range(6):
        x0 = (6 + 339 * g) * q if g < 5 else 1710 * q
        for i in range(18):
            x = x0 + i * 15.6 * q
            d.rectangle((x, y0 * q, x + 11 * q, im.height), fill=(210, 170, 84))
    return im


def plain(k=2.2, seed=5, rows=12, cols=10):
    """Stand-in for a board nobody has photographed: rows of chips on a dark board, no print. ESTIMATE."""
    w, h = lay.BOARD
    im = art.Image.new("RGB", (round(w * k), round(h * k)), FLAT["card"][0])
    d, r = art.ImageDraw.Draw(im), random.Random(seed)
    for _ in range(520):
        x, y, a = r.randrange(im.width), r.randrange(im.height), r.randrange(20, 160)
        d.line((x, y, x + a, y) if r.random() < 0.4 else (x, y, x, y + a), fill=(56, 64, 58))
    for g in range(6):
        for i in range(18):
            x = (1.4 + 67.3 * g + i * 3.12) * k
            d.rectangle((x, (h - 12.5) * k, x + 2.2 * k, h * k), fill=(204, 166, 84))
    return im


def mark(im):
    return im.convert("RGB")


def artwork(a):
    w, h = lay.BOARD
    pics = [
        ("clock", clock()), ("supply", supply()), ("blank_supply", blank_supply()), ("mother", traces(355, 265, 2.0, 41, 420)), ("bias", traces(152, 261, 2.5, 42, 300)), ("back_ka", backplane(384, 400, 2.5)), ("back_ms", backplane_ms(262, 400, 2.5)),
        ("back_dw", backplane(84, 400, 2.5, 3, 1200, False)), ("danger", danger()), ("strip_ka", strip(29)), ("strip_ms", strip(20)), ("strip_dw", strip(6)),
        ("battery", battery()), ("lsi", lsi()), ("plain", plain()), ("warning", warning()), ("volts", volts()), ("legs", legs()), ("fronts", fronts()), ("rods", rods()), ("carrier", plated(412, 371, 1.0, 21, OLIVE)),
        ("plate", plated(420, 420, 1.5, 31, OLIVE)), ("plate_up", plated(420, 420, 1.0, 33, (128, 118, 84), 0.86)),
        ("plate_dark", plated(420, 420, 1.0, 32, (102, 94, 68), 0.6)),
    ]  # fmt: skip
    every = {**ALIAS, **FLAT}
    path = f"{a}/vax780_inside.png"
    uv, rects = ia.pack([(n, mark(p)) for n, p in pics], path, SIZE, {n: c for n, (c, _, _) in every.items()})
    shine = art.Image.new("RGB", SIZE, (0, 128, 0))
    d = art.ImageDraw.Draw(shine)
    for n, (_, rough, metal) in every.items():
        x, y = uv[n][0] * SIZE[0], (1 - uv[n][1]) * SIZE[1]
        d.rectangle((x - 13, y - 13, x + 13, y + 13), fill=(0, round(rough * 255), round(metal * 255)))
    for n in ("supply", "blank_supply", "carrier", "plate", "plate_dark"):
        (u0, v0, u1, v1), _ = rects[n]
        d.rectangle((u0 * SIZE[0], (1 - v1) * SIZE[1], u1 * SIZE[0], (1 - v0) * SIZE[1]), fill=(0, 133, 191))
    (u0, v0, u1, v1), _ = rects["plate_up"]
    d.rectangle((u0 * SIZE[0], (1 - v1) * SIZE[1], u1 * SIZE[0], (1 - v0) * SIZE[1]), fill=(0, 215, 128))
    shine.save(f"{a}/vax780_inside_shine.png")
    return {"in_uv": uv, "in": rects}
