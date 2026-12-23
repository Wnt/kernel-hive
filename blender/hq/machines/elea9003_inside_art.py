"""Printed matter inside the cabinet of the ELEA 9003, all drawn: card faces, coloured frames, connector strips with their wires,
terminal rows. What each follows: elea9003.sources.md, "Inside"."""

import random

import inside_art as ia
from art import Image, ImageDraw
from machines import elea9003_art as outer
from machines import elea9003_inside_layout as lay

YELLOW, GREEN = (224, 192, 26), (13, 92, 76)
BROWN, OLIVE, DARK, JADE = (62, 28, 25), (92, 82, 42), (40, 24, 24), (30, 74, 54)
TIN, WIRE = (206, 200, 178), (222, 212, 178)
EXTRA = {
    "yel": YELLOW, "yeldark": (150, 122, 20), "grn": GREEN, "grndark": (9, 58, 48), "alu": (164, 166, 166), "aludark": (112, 115, 117), "wall": (104, 108, 112), "void": (12, 12, 13),
    "edge": (150, 122, 84), "edgeo": (150, 138, 84), "edged": (96, 70, 52), "wire": WIRE, "lace": (52, 46, 38), "hose": (176, 22, 22), "lug": (178, 176, 164), "lugdark": (56, 52, 48),
    "bakelite": (92, 34, 26), "blue": (28, 62, 128), "bluedark": (16, 34, 74), "capsilver": (190, 188, 178), "board": (142, 60, 40), "block": (208, 148, 40), "tubeblack": (18, 18, 22), "orangewire": (206, 140, 44),
    "block2": (98, 96, 78), "hook": (222, 220, 210),
}  # fmt: skip


def canvas(w, h, bg, k):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def frame(colour, wide_right, k=3):
    """One row of a coloured frame, seen from the card side: joints between the guide blocks, the comb round the opening (domus-8)."""
    im, d = canvas(lay.PLATE, lay.ROW, colour, k)
    x0 = lay.NEAR if wide_right else lay.FAR
    y0, y1 = lay.OPEN[0], sum(lay.OPEN)
    low, line = outer.shade(colour, 0.62), outer.shade(colour, 0.72)
    d.line((0, im.height - 2, im.width, im.height - 2), fill=outer.shade(colour, 0.45), width=2)
    d.line((0, 1, im.width, 1), fill=outer.shade(colour, 1.1), width=2)
    for n in range(lay.SLOTS + 1):
        x = (x0 + 7.5 + lay.PITCH * (n - 0.5)) * k
        d.line((x, 0, x, y0 * k), fill=line)
        d.line((x, y1 * k, x, im.height), fill=line)
    for n in range(lay.SLOTS):
        x = (x0 + 7.5 + lay.PITCH * n) * k
        for a, b in ((y0, -5), (y1, 8)):  # the grooves that take the cards, dark and pointed
            d.polygon(
                [(x - 4 * k, a * k), (x + 4 * k, a * k), (x + 1.4 * k, (a + b) * k), (x - 1.4 * k, (a + b) * k)],
                fill=low,
            )
    return im


def shelf(colour, k=2):
    """Upper or lower guide blocks from the opening back to the connectors; the front is at the bottom edge."""
    im, d = canvas(lay.WIDE, lay.BACK, outer.shade(colour, 0.7), k)
    for n in range(lay.SLOTS):
        x = (7.5 + lay.PITCH * n) * k
        d.rectangle((x - 2.2 * k, 0, x + 2.2 * k, im.height), fill=outer.shade(colour, 0.3))
        d.line((x + lay.PITCH * k / 2, 0, x + lay.PITCH * k / 2, im.height), fill=outer.shade(colour, 0.5))
    return darker(im, 0.06)


def darker(im, far):
    """Less light toward the upper edge, the depth of the frame."""
    fade = Image.linear_gradient("L").resize(im.size).point(lambda v: round(255 * (far + (1 - far) * v / 255)))
    return Image.composite(im, Image.new("RGB", im.size, (6, 5, 5)), fade)


def tracks(d, k, ink):
    """The conductors of the card in the picture: eight front contacts that fan out, the rail in the middle, links between the rows."""
    s = lay.S * k

    def p(x, y):
        return (x - 70) * s, (y - 30) * s

    end = lay.CARD[1] / lay.S
    for m in (1, -1):

        def q(x, y, m=m):
            return p(x if m > 0 else 1550 - x, y)

        for a, b, y in zip(lay.CONTACT, lay.LEFT, (380, 440, 400, 440), strict=True):
            x0, x1 = sorted((q(a - 17, 0)[0], q(a + 17, 0)[0]))
            d.rectangle((x0, 0, x1, q(a, 235)[1]), fill=ink)
            stop = 495 if b == 293 else end
            d.line([q(a, 225), q(b, y), q(b, stop)], fill=ink, width=round(17 * s), joint="curve")
        for x in (183, 725):  # outer lines of a half
            for y0, y1 in ((545, 1005), (1155, 1262), (1390, 1590), (1680, 1760)):
                d.line([q(x, y0), q(x, y1)], fill=ink, width=round(15 * s))
        for y0, y1 in ((755, 808), (1205, 1262)):
            d.line([q(248, y0), q(430, y0), q(500, y1)], fill=ink, width=round(17 * s), joint="curve")
        d.line([q(400, 912), q(505, 912)], fill=ink, width=round(16 * s))
        d.line([q(400, 1262), q(455, 1306), q(668, 1306)], fill=ink, width=round(17 * s), joint="curve")
        for x in (400, 505):
            d.line([q(x, 1000), q(x, 1155)], fill=ink, width=round(16 * s))
    d.line([p(775, 383), p(775, end)], fill=ink, width=round(24 * s))
    d.line([p(725, 383), p(825, 383)], fill=ink, width=round(20 * s))
    for kind, y in lay.PARTS:
        if kind == "transistor":
            continue
        for x in lay.COLUMNS:
            for e in (-108, 108):
                a, b = p(x + e, y)
                d.ellipse((a - 22 * s, b - 22 * s, a + 22 * s, b + 22 * s), fill=ink)
                d.ellipse((a - 8 * s, b - 8 * s, a + 8 * s, b + 8 * s), fill=(60, 40, 32))


def card(base, seed, parts, k, plain=False):
    """A card with its front edge at the top, as in the magazine. `parts`: the components are drawn too (cards that stay in the frame)."""
    im, d = canvas(*lay.CARD, base, k)
    r = random.Random(seed)
    for _ in range(60):  # weave of the laminate
        x, t = r.randrange(im.width), r.uniform(0.95, 1.05)
        d.line((x, 0, x, im.height), fill=outer.shade(base, t), width=max(1, round(0.4 * k)))
    ink = ia.mix(base, TIN, 0.85 if plain else 0.38 if parts else 0.13)
    tracks(d, k, ink)
    if not plain:
        d.ellipse([(60.5 - 3) * k, 9 * k, (60.5 + 3) * k, 15 * k], fill=(8, 6, 6))  # the hole behind the front edge
    if not parts and not plain:  # solder side: rows of joints
        for _, y in lay.PARTS:
            for x in lay.COLUMNS:
                for e in (-108, 108):
                    a, b = ((x + e - 70) * lay.S * k, (y - 30) * lay.S * k)
                    d.ellipse((a - 0.9 * k, b - 0.9 * k, a + 0.9 * k, b + 0.9 * k), fill=ia.mix(base, TIN, 0.4))
    if parts:
        for kind, y in lay.PARTS:
            for x in lay.TRANSISTORS if kind == "transistor" else lay.COLUMNS:
                a, b = (x - 70) * lay.S * k, (y - 30) * lay.S * k
                if kind == "transistor":
                    d.ellipse((a - 5 * k, b - 5 * k, a + 5 * k, b + 5 * k), fill=(16, 16, 20))
                    continue
                w, h = {"tube": (8.6, 2.6), "block": (8, 2.6), "diode": (2.8, 1.2)}.get(kind, (7.5, 3.1))
                d.rectangle(
                    (a - w * k, b - h * k, a + w * k, b + h * k),
                    fill={"tube": (18, 18, 22), "block": (200, 142, 42), "diode": (30, 40, 56)}.get(
                        kind, (150, 40, 32)
                    ),
                )
                if kind.startswith("band"):
                    for i, c in enumerate(
                        ((226, 224, 210), (34, 66, 50), (226, 224, 210), (196, 60, 44), (226, 224, 210))
                    ):
                        d.rectangle((a + (-4.6 + 2 * i) * k, b - h * k, a + (-2.8 + 2 * i) * k, b + h * k), fill=c)
    return im


def fibre(kind, k=16):
    """Bands of a resistor, 15 mm long; the length runs to the right."""
    im, d = canvas(15, 6, (150, 26, 22) if kind == 1 else (196, 34, 28), k)
    w = (230, 228, 212)
    bands = (
        (3.4, 5.4, w),
        (5.4, 6.4, (30, 70, 52)),
        (6.4, 7.8, w),
        (7.8, 8.7, (206, 70, 44)),
        (8.7, 10.2, w),
        (10.6, 11.4, (110, 160, 120)),
        (11.4, 13.0, w),
    )
    if kind == 2:
        bands = (
            (2.6, 4.4, w),
            (4.4, 5.6, (214, 132, 158)),
            (5.6, 7.4, w),
            (8.6, 10.4, w),
            (10.4, 11.3, (70, 130, 90)),
            (11.3, 13.0, w),
        )
    for a, b, c in bands:
        d.rectangle((a * k, 0, b * k, im.height), fill=c)
    return im


def worded(s, k=16):
    im, d = canvas(16, 5.2, (208, 148, 40), k)
    outer.write(d, im.width / 2, im.height / 2, s, 2.7 * k, (66, 42, 14))
    return im


def connector(seed, k=7):
    """Rear of one connector: blue moulding with two rows of soldered tails and the wires that leave them to the right (brochure sheet 33)."""
    im, d = canvas(11, 118, (28, 62, 128), k)
    r = random.Random(seed)
    d.rectangle((0, 0, 1.2 * k, im.height), fill=(16, 36, 80))
    d.rectangle((9.6 * k, 0, im.width, im.height), fill=(20, 46, 98))
    d.rectangle((2 * k, 1 * k, 9 * k, 6 * k), fill=(224, 222, 210))
    outer.write(d, 5.5 * k, 3.5 * k, str(seed), 3.6 * k, (30, 30, 34))
    way = r.choice((-1, 1))
    d.line((9.9 * k, 7 * k, 9.9 * k, im.height), fill=WIRE, width=round(1.5 * k))  # the bundle beside the pins
    d.line((10.3 * k, 7 * k, 10.3 * k, im.height), fill=(150, 142, 112), width=2)
    for i in range(32):
        y = (9 + 3.35 * i) * k
        d.rectangle((2.4 * k, y, 4.0 * k, y + 1.5 * k), fill=(186, 180, 156))
        d.rectangle((6.0 * k, y + 1 * k, 7.6 * k, y + 2.4 * k), fill=(196, 190, 166))
        d.line((1.2 * k, y + 2.9 * k, 9.6 * k, y + 2.9 * k), fill=(18, 42, 92))
        if r.random() < 0.55:
            q = y + way * r.uniform(5, 9) * k
            d.line(
                [(6.8 * k, y + 1.7 * k), (8.4 * k, y + 1.7 * k), (9.9 * k, q)],
                fill=ia.mix(WIRE, (90, 80, 60), r.uniform(0, 0.4)),
                width=round(0.7 * k),
                joint="curve",
            )
    return im


def backs(k=2.4):
    """What shows between the connectors: the dark depth, card ends, and wires that cross from one connector to the next (domus-7)."""
    im, d = canvas(lay.WIDE, 118, (20, 19, 20), k)
    r = random.Random(7)
    for n in range(lay.SLOTS):
        x = (7.5 + lay.PITCH * n) * k
        d.rectangle((x + 6 * k, 0, x + 7 * k, im.height), fill=(74, 50, 36))
        for _ in range(4):  # upright wires in the gap
            a = x + r.uniform(5.5, 11.5) * k
            d.line(
                (a, r.uniform(0, 30) * k, a + r.uniform(-2, 2) * k, r.uniform(80, 118) * k),
                fill=ia.mix(WIRE, (60, 54, 44), r.uniform(0, 0.5)),
                width=2,
            )
    for _ in range(9):
        y, a, b = r.uniform(6, 112) * k, r.uniform(0, 200) * k, r.uniform(210, 407) * k
        d.line((a, y, b, y + r.uniform(-2, 2) * k), fill=WIRE, width=2)
    return im


def wired(colour, k=3):
    """A whole row of the wiring side as one picture, for the wing whose sheet stays on and for the ground of the clips."""
    im, d = canvas(lay.WIDE, 20, outer.shade(colour, 0.5), k)
    r = random.Random(3)
    for y in range(4, im.height, 5):  # the long bundles that run between two rows
        d.line(
            (0, y + r.randint(-2, 2), im.width, y + r.randint(-2, 2)),
            fill=ia.mix(WIRE, (90, 80, 60), r.uniform(0, 0.6)),
            width=3,
        )
    return im


def terminals(k=5):
    """One row's length of the terminal strip, 40 x 163 mm: ten marked links between screws, brown blocks at the ends (brochure sheet 33)."""
    im, d = canvas(40, lay.ROW, (38, 34, 32), k)
    for y in (0, 151):
        d.rectangle((3 * k, y * k, 37 * k, (y + 12) * k), fill=(98, 34, 26))
        for x in (12, 28):
            d.ellipse(((x - 4) * k, (y + 2) * k, (x + 4) * k, (y + 10) * k), fill=(166, 164, 152))
            d.line(((x - 3) * k, (y + 7) * k, (x + 3) * k, (y + 5) * k), fill=(50, 46, 42), width=3)
    for i, s in enumerate(("-", "1", "-20", "+", "-12", "-", "+55", "2", "-100", "1")):
        y = 19.6 + 13.7 * i
        d.rounded_rectangle(
            (6 * k, (y - 5) * k, 34 * k, (y + 5) * k), 4 * k, fill=(158, 156, 146) if i % 2 == 0 else (48, 46, 46)
        )
        for x in (10, 30):
            d.ellipse(
                ((x - 3.6) * k, (y - 3.6) * k, (x + 3.6) * k, (y + 3.6) * k),
                fill=(200, 198, 184),
                outline=(90, 86, 78),
                width=2,
            )
            d.line(((x - 2.6) * k, (y + 1) * k, (x + 2.6) * k, (y - 1) * k), fill=(66, 62, 56), width=2)
        if i % 2 == 0:
            outer.write(d, 20 * k, y * k, s, 4 * k, (40, 38, 36))
    return im


def numbers(k=5):
    im, d = canvas(19 * lay.PITCH, 9, (222, 218, 200), k)
    for i in range(19):
        outer.write(d, (i + 0.5) * lay.PITCH * k, 4.5 * k, str(i + 1), 3 * k, (60, 58, 52))
    return im


def label(k=4):
    """The grey strip at the left end of a green row; its writing cannot be read: strokes."""
    im, d = canvas(8, 110, (168, 168, 160), k)
    for i in range(9):
        d.line((2.5 * k, (7 + 12 * i) * k, 5.5 * k, (6 + 12 * i) * k), fill=(70, 70, 68), width=2)
    return im


def sockets(k=5):
    """The pale plate with round holes at the head of the hinge bay (brochure sheet 30)."""
    im, d = canvas(120, 70, (206, 208, 206), k)
    for i in range(4):
        for j in range(2):
            x, y = 18 + 28 * i, 20 + 30 * j
            d.ellipse(
                ((x - 7) * k, (y - 7) * k, (x + 7) * k, (y + 7) * k),
                fill=(48, 50, 54),
                outline=(130, 132, 132),
                width=3,
            )
    return im


def artwork(a):
    big = Image.open(
        f"{a}/elea9003_panel.png"
    )  # the open file has less room for pictures: the same panel, 3.3 px a millimetre
    big.resize((2400, round(big.height * 2400 / big.width)), Image.LANCZOS).save(f"{a}/elea9003_panel_s.png")
    pics = [
        ("show", card((142, 60, 40), 1, False, 9, True)),
        ("fr_g", frame(GREEN, True)),
        ("fr_y", frame(YELLOW, False)),
    ]
    pics += [
        ("sh_g", shelf(GREEN)),
        ("sh_y", shelf(YELLOW)),
        ("backs", backs()),
        ("run_g", wired(GREEN)),
        ("run_y", wired(YELLOW)),
    ]
    for n, c in (("b", BROWN), ("o", OLIVE), ("d", DARK), ("j", JADE)):
        pics += [
            (
                f"s_{n}",
                darker(card(c, 5, False, 3.2).transpose(Image.FLIP_TOP_BOTTOM), 0.1).transpose(Image.FLIP_TOP_BOTTOM),
            )
        ]
        pics += [
            (
                f"c_{n}",
                darker(card(c, 6, True, 3.2).transpose(Image.FLIP_TOP_BOTTOM), 0.1).transpose(Image.FLIP_TOP_BOTTOM),
            )
        ]
    pics += [(f"con{i}", connector(i)) for i in range(1, 6)]
    pics += [("term", terminals()), ("numbers", numbers()), ("label", label()), ("sockets", sockets())]
    pics += [("band1", fibre(1)), ("band2", fibre(2)), ("w300", worded("300/5")), ("w100", worded("100/5"))]
    uv, rects = ia.pack(pics, f"{a}/elea9003_inside.png", (4096, 3072), EXTRA)
    return {"in_uv": uv, "in": rects}
