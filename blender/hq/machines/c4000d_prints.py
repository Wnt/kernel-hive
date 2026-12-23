"""Single prints for the inside of the 4000D: graphics card, power supply, memory, processor, sockets, marks. Drawn after the photos in
c4000d.sources.md, "Inside"."""

import math
import random

from machines import c4000d_layout as lay
from machines.a3000_art import face
from machines.dc5800_labels import Image, ImageDraw, put
from machines.ibm5160_open_art import mix

P, PB = "Nimbus Sans", "Nimbus Sans:bold"
PCB, SILK = (23, 24, 26), (198, 199, 196)
COLOURS = {
    "pcb": PCB, "chip": (36, 37, 40), "tan": (128, 112, 92), "taupe": (74, 70, 64), "armour": (50, 50, 53), "sink": (44, 44, 47), "sinkd": (28, 28, 30), "slotblack": (30, 30, 33), "slotred": (186, 34, 44), "dred": (124, 26, 32), "white": (222, 218, 206),
    "tin": (178, 180, 182), "tind": (112, 114, 117), "nickel": (196, 194, 188), "gold": (204, 168, 88), "pin": (186, 178, 150), "can": (188, 190, 192), "red": (196, 34, 42), "satared": (200, 40, 46), "usbred": (140, 28, 40), "black": (24, 24, 26), "plug": (20, 20, 22),
    "silver": (172, 171, 166), "silverd": (132, 131, 127), "ink": (12, 12, 13), "green": (52, 104, 66), "copper": (188, 108, 66), "alu": (196, 198, 200), "alud": (136, 138, 141), "topfin": (216, 216, 212), "spread": (186, 26, 32), "spreadd": (120, 16, 22), "screw": (30, 30, 32),
    "orange": (207, 100, 32), "yellow": (216, 176, 32), "blue": (47, 127, 192), "violet": (109, 92, 156), "lime": (223, 227, 42), "sleeve": (17, 17, 19), "psu": (32, 32, 34), "edge": (112, 108, 72), "grey": (92, 94, 98), "cage": (34, 34, 37), "strap": (24, 24, 26), "board": (30, 31, 34),
    "button": (188, 26, 32), "blade": (22, 22, 24), "jackorange": (207, 120, 60), "fanlight": (150, 152, 154),
}  # fmt: skip


def canvas(w, h, k, bg):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def lettering(t, name, px, ink, weight=None):
    """Words in one of the free fonts of $HQ_FONTS, by file name: the system would put another face in their place without a word."""
    f = face(name, px, weight) if weight else face(name, px)
    x0, y0, x1, y1 = f.getbbox(t)
    im = Image.new("RGBA", (round(x1 - x0) + 2, round(y1 - y0) + 2), (*ink, 0))
    ImageDraw.Draw(im).text((1 - x0, 1 - y0), t, font=f, fill=(*ink, 255))
    return im


def word(t, px, ink):
    """Wide square capitals of the gaming brand's line."""
    return lettering(t, "Michroma.ttf", px, ink)


def caps(t, big, small, ink):
    """SupremeFX in capitals: S, F and X stand taller. Pixels of cap height."""
    out = [lettering(c.upper(), "Michroma.ttf", (big if c.isupper() else small) * 1.36, ink) for c in t]
    im = Image.new("RGBA", (sum(p.width for p in out), max(p.height for p in out)), (*ink, 0))
    x = 0
    for p in out:
        im.paste(p, (x, im.height - p.height), p)
        x += p.width
    return im.crop(im.getbbox())


# the eye of the brand on the armour, traced from the squared-up photo of the back plate; 100 units wide
ROG = [
    [(0, 45), (22, 62), (30, 58), (44, 40), (62, 24), (82, 13), (100, 8), (93, 26), (88, 50), (76, 76), (56, 94), (34, 96), (52, 88), (68, 72), (77, 48), (81, 28), (62, 36), (48, 50), (36, 68), (22, 70), (8, 60)],
    [(18, 80), (34, 80), (42, 62), (56, 48), (72, 40), (68, 60), (58, 74), (44, 80), (50, 86), (36, 92)],
]  # fmt: skip


def rog(px, ink):
    ss = 4
    k = px * ss / 100
    im = Image.new("L", (round(100 * k), round(100 * k)), 0)
    d = ImageDraw.Draw(im)
    for q in ROG:
        d.polygon([(x * k, y * k) for x, y in q], fill=255)
    size = (round(px), round(px))
    out = Image.new("RGBA", size, (*ink, 0))
    out.putalpha(im.resize(size, Image.LANCZOS))
    return out


def eye(d, x, y, w, ink, line):
    """Outline of the graphics maker's eye, w wide: a frame open to the left and two nested lids."""
    h = w * 0.62
    d.line(
        [(x - w * 0.12, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w * 0.12, y + h / 2)],
        fill=ink,
        width=line,
    )
    for f in (1.0, 0.56):
        for s in (-1, 1):
            pts = [
                (x - w * 0.5 * f + w * 0.86 * f * t, y + s * h * 0.42 * f * math.sin(math.pi * t) ** 0.8)
                for t in (i / 14 for i in range(15))
            ]
            d.line(pts, fill=ink, width=line, joint="curve")
    d.ellipse((x - w * 0.12, y - w * 0.09, x + w * 0.06, y + w * 0.09), fill=ink)


def screwhead(d, x, y, r, ring, body, cross):
    d.ellipse((x - r, y - r, x + r, y + r), fill=body, outline=ring, width=max(2, round(r / 6)))
    for a, b in ((r * 0.55, r * 0.14), (r * 0.14, r * 0.55)):
        d.rectangle((x - a, y - b, x + a, y + b), fill=cross)


# --- graphics card ---------------------------------------------------------------------------------------


def gpu_face(k=5):
    """Shroud of the reference card with its bracket to the left, 267 x 98 mm; 3.39 photo pixels a mm. The fan is modelled."""
    w, h = lay.CARD
    im, d = canvas(w, h, k, COLOURS["silver"])

    def q(*pts):  # photo pixels
        return [((x - 62) / 3.39 * k, (y - 12) / 3.39 * k) for x, y in pts]

    d.line(q((62, 24), (560, 24)), fill=(202, 201, 196), width=6)
    d.line(q((200, 330), (560, 330)), fill=(118, 117, 113), width=5)
    d.line(q((140, 66), (190, 66), (200, 40), (560, 40)), fill=(140, 139, 135), width=4)
    d.polygon(
        q((180, 66), (548, 66), (566, 88), (566, 262), (548, 278), (180, 278), (176, 200), (176, 130)),
        fill=(120, 119, 116),
    )
    d.polygon(
        q((192, 72), (545, 72), (560, 90), (560, 258), (545, 274), (192, 274), (186, 200), (186, 130)),
        fill=(14, 14, 15),
    )
    for i in range(34):  # fins under the window
        y = 77 + i * 5.8
        d.line(q((194, y), (552, y)), fill=(44, 45, 48), width=3)
    for x in (270, 420, 476):
        d.line(q((x, 74), (x, 272)), fill=(20, 20, 21), width=4)
    tri = [
        (604, 26),
        (834, 26),
        (846, 60),
        (880, 92),
        (898, 130),
        (898, 206),
        (880, 250),
        (846, 280),
        (834, 318),
        (604, 318),
        (592, 282),
        (562, 256),
        (546, 220),
        (560, 200),
        (560, 130),
        (546, 116),
        (562, 86),
        (592, 58),
    ]
    d.polygon(q(*tri), fill=(34, 34, 36))
    d.line(q(*tri, tri[0]), fill=(74, 74, 77), width=4)
    x, y = q((721, 168))[0]
    for a0, a1 in ((150, 210), (-30, 30)):
        d.arc((x - 48.5 * k, y - 48.5 * k, x + 48.5 * k, y + 48.5 * k), a0, a1, fill=(18, 18, 19), width=12)
    for p in ((597, 72), (836, 72), (597, 272), (836, 272)):
        screwhead(d, *q(p)[0], 3.0 * k, (70, 70, 72), (170, 168, 162), (40, 40, 42))
    for p in ((270, 48), (476, 48), (270, 296), (476, 296)):
        screwhead(d, *q(p)[0], 3.4 * k, (110, 108, 104), (202, 199, 190), (60, 58, 54))
    t = lettering("GTX 980", "Michroma.ttf", 7.6 * k, (24, 24, 26)).rotate(90, expand=True)
    t = t.resize((round(9.6 * k), round(55 * k)), Image.LANCZOS)
    x, y = q((100, 174))[0]
    im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)
    eye(d, *q((936, 174))[0], 11 * k, (128, 127, 123), 3)
    return im


def gpu_back(k=4):
    """Back plate with its stepped grooves, bracket to the right; as in the straight photo of the card's back, 3.43 px a mm."""
    im, d = canvas(267, 98, k, (27, 27, 29))

    def q(*pts):
        return [((x - 18) / 3.43 * k, (y - 512) / 3.43 * k) for x, y in pts]

    lit, dim = (52, 52, 55), (12, 12, 13)

    def groove(pts):
        p = q(*pts)
        d.line([(x + 1, y + 2) for x, y in p], fill=lit, width=2)
        d.line(p, fill=dim, width=3)

    for i in range(9):
        o = i * 13
        groove([(410, 530 + o), (470 + o * 0.2, 530 + o), (540 - o * 0.6 + 40, 530 + o + 40), (640 + o * 0.6 - 20, 530 + o + 40), (720 - o * 0.1, 530 + o), (928, 530 + o)] if i < 4 else [(26, 530 + o + 40), (430 - o * 0.3, 530 + o + 40), (510 - o * 0.3, 530 + o + 90), (510 - o * 0.3, 700)])  # fmt: skip
        groove([(26, 846 - o), (430 - o * 0.3, 846 - o), (520 - o * 0.4, 800 - o * 0.6), (520 - o * 0.4, 710)] if i > 3 else [(26, 846 - o), (460, 846 - o), (540 - o, 800 - o), (650 + o, 800 - o), (730, 846 - o), (928, 846 - o)])  # fmt: skip
        if i > 2:
            groove(
                [(928, 580 + o * 1.0), (770 + o * 0.2, 580 + o), (690 + o * 0.3, 640 + o * 0.5), (690 + o * 0.3, 700)]
            )
            groove(
                [(928, 830 - o * 1.0), (770 + o * 0.2, 830 - o), (690 + o * 0.3, 770 - o * 0.5), (690 + o * 0.3, 710)]
            )
    d.rectangle((*q((64, 514))[0], *q((406, 632))[0]), outline=dim, width=5)
    d.line(q((66, 630), (404, 630), (404, 516)), fill=lit, width=2)
    d.rectangle((*q((538, 660))[0], *q((670, 760))[0]), fill=(27, 27, 29))
    eye(d, *q((603, 708))[0], 21 * k, (54, 54, 57), 4)
    for p in (
        (34, 526),
        (234, 526),
        (462, 526),
        (808, 560),
        (34, 686),
        (234, 686),
        (498, 708),
        (698, 708),
        (34, 832),
        (234, 832),
        (462, 832),
        (808, 832),
        (912, 526),
    ):
        screwhead(d, *q(p)[0], 2.2 * k, (60, 60, 63), (18, 18, 19), (52, 52, 55))
    for p in ((497, 606), (698, 606), (497, 808), (698, 808)):
        screwhead(d, *q(p)[0], 3.8 * k, (90, 84, 76), (188, 176, 160), (52, 48, 44))
    return im


def gpu_board(k=5):
    """Contacts and the strip of board above them, 90 x 14 mm, name of the maker included."""
    im, d = canvas(90, 14, k, PCB)
    for i in range(82):
        x = 1.2 + i * 1.0 + (2.4 if i > 10 else 0)
        d.rectangle((x * k, 7.4 * k, (x + 0.7) * k, 14 * k), fill=COLOURS["gold"])
    put(im, 36 * k, 3.4 * k, "NVIDIA", 4.4 * k, (222, 222, 220), PB)
    return im


def gpu_end(k=5):
    """Front end of the card: the upright black fins of its air intake."""
    im, d = canvas(98, 34, k, (16, 16, 17))
    for i in range(38):
        x = 2 + i * 2.5
        d.line((x * k, 2 * k, x * k, 30 * k), fill=(48, 49, 52), width=5)
    return im


# --- sockets, plugs, modules -----------------------------------------------------------------------------


def slot(ln, wide, body, pitch, gap):
    """Mouth of a socket: two rows of contact wells beside the slit, the key `gap` mm from the start."""
    k = 5
    im, d = canvas(ln, wide, k, body)
    dark, lit = mix(body, (0, 0, 0), 0.6), mix(body, (255, 255, 255), 0.18)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=lit, width=2)
    d.rectangle((1.4 * k, (wide / 2 - 0.9) * k, (ln - 1.4) * k, (wide / 2 + 0.9) * k), fill=(10, 10, 11))
    for i in range(int((ln - 3) / pitch)):
        x = 1.6 + i * pitch
        for s in (-2.3, 2.3):
            d.rectangle((x * k, (wide / 2 + s - 0.55) * k, (x + 0.55) * k, (wide / 2 + s + 0.55) * k), fill=dark)
        for s in (-0.75, 0.75):
            d.rectangle(
                (x * k, (wide / 2 + s - 0.2) * k, (x + 0.5) * k, (wide / 2 + s + 0.2) * k),
                fill=mix(body, (190, 160, 110), 0.3),
            )
    d.rectangle(((gap - 0.9) * k, 0.8 * k, (gap + 0.9) * k, (wide - 0.8) * k), fill=body)
    return im


def plug(n, m, pitch, body=(20, 20, 22), k=8):
    """Mating face of a power plug or its socket: square wells with a contact in each."""
    im, d = canvas(n * pitch + 1.4, m * pitch + 1.4, k, body)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(62, 62, 65), width=3)
    for i in range(n):
        for j in range(m):
            x, y, r = (0.7 + (i + 0.5) * pitch) * k, (0.7 + (j + 0.5) * pitch) * k, pitch * 0.38 * k
            d.rounded_rectangle(
                (x - r, y - r, x + r, y + r), 4 if (i + j) % 2 else 11, fill=(6, 6, 7), outline=(48, 48, 51), width=2
            )
            d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(150, 142, 116))
    return im


def dimm(k=5.4):
    """Edge of the memory module's black board with its 240 contacts, 133.35 x 8 mm."""
    im, d = canvas(133.35, 8, k, PCB)
    for i in range(120):
        x = 5.2 + 1.0 * i + (3.0 if i > 47 else 0)
        d.rectangle((x * k, 4.2 * k, (x + 0.72) * k, 7.9 * k), fill=COLOURS["gold"])
        if i % 4 == 0:
            d.rectangle((x * k, 1.6 * k, (x + 1.5) * k, 2.4 * k), fill=COLOURS["tan"])
    return im


def spreader(k=5):
    """Red heat spreader, 133 x 30 mm, without the maker's name: which make it is cannot be read in the photo."""
    red, lit, dark = COLOURS["spread"], (222, 62, 62), COLOURS["spreadd"]
    im, d = canvas(133, 30, k, red)
    for x0, x1 in ((4, 44), (89, 129)):
        for i in range(5):
            x = x0 + i * 8
            pts = [(x, 4), (x + 5, 4), (x + 11, 26), (x + 6, 26)]
            if x + 11 <= x1 + 6:
                d.polygon([(a * k, b * k) for a, b in pts], fill=dark)
                d.line([(a * k, b * k) for a, b in (pts[0], pts[3])], fill=lit, width=3)
    d.rectangle((52 * k, 5 * k, 82 * k, 24 * k), outline=dark, width=4)
    d.line((0, 1 * k, 133 * k, 1 * k), fill=lit, width=4)
    d.line((0, 29 * k, 133 * k, 29 * k), fill=dark, width=5)
    return im


def lid(k=9):
    """Heat spreader of the processor. Its print cannot be known: the cooler covers it; only the family's name is set."""
    im, d = canvas(32, 32, k, (184, 186, 186))
    d.rectangle((3, 3, im.width - 4, im.height - 4), outline=(150, 152, 153), width=4)
    put(im, 16 * k, 9.6 * k, "INTEL", 2.6 * k, (92, 94, 96), PB)
    put(im, 16 * k, 13.4 * k, "CORE", 2.6 * k, (92, 94, 96), PB)
    return im


def lands(k=9):
    """Underside: gold lands round a field of small parts, two notches at the sides."""
    im, d = canvas(37.5, 37.5, k, COLOURS["green"])
    for i in range(40):
        for j in range(40):
            x, y = 1.05 + i * 0.9, 1.05 + j * 0.9
            if not (11.5 < x < 26 and 11.5 < y < 26):
                d.ellipse(((x - 0.33) * k, (y - 0.33) * k, (x + 0.33) * k, (y + 0.33) * k), fill=(214, 182, 104))
    rng = random.Random("cap")
    for i in range(9):
        for j in range(7):
            if rng.random() < 0.8:
                x, y = 12.8 + i * 1.5, 13 + j * 1.9
                d.rectangle((x * k, y * k, (x + 1) * k, (y + 0.6) * k), fill=(150, 128, 98), outline=(190, 190, 184))
    return im


def module_face(k=6):
    """Contact field of the open LGA1150 socket, 38 mm square: gold springs round a square opening."""
    im, d = canvas(38, 38, k, (26, 26, 28))
    for i in range(40):
        for j in range(40):
            x, y = 1.4 + i * 0.9, 1.4 + j * 0.9
            if not (12 < x < 26 and 12 < y < 26):
                d.line((x * k, y * k, (x + 0.4) * k, (y + 0.3) * k), fill=(190, 158, 88), width=2)
    d.rectangle((12.4 * k, 12.4 * k, 25.6 * k, 25.6 * k), fill=(14, 14, 15), outline=(52, 52, 55), width=3)
    return im


def ic(w, h, t, k=9):
    im, d = canvas(w, h, k, COLOURS["chip"])
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(22, 22, 24), width=3)
    d.ellipse((0.6 * k, 0.6 * k, 1.4 * k, 1.4 * k), fill=(20, 20, 21))
    if t:
        put(im, im.width / 2, im.height / 2, t, min(1.7, w / 4.4) * k * 1.2, (150, 152, 154), PB)
    return im


# --- power supply ------------------------------------------------------------------------------------------


def corsair(im, x, y, w, ink):
    """Sail and name in one line, w px wide, left end at x."""
    from machines.c4000d_art import sail

    s = sail(round(w * 0.27), ink)
    im.paste(s, (round(x), round(y - s.height * 0.62)), s)
    t = lettering("CORSAIR", "EBGaramond.ttf", w * 0.2, ink, 600)
    t = t.resize((round(w * 0.73), round(t.height * w * 0.73 / t.width)), Image.LANCZOS)
    im.paste(t, (round(x + w * 0.27), round(y - t.height / 2 + w * 0.02)), t)


def psu_label(k=8):
    """Band on the long side: 160 x 41 mm."""
    im, d = canvas(158, 41, k, (13, 12, 14))
    corsair(im, 11 * k, 22 * k, 54 * k, (232, 232, 230))
    t = lettering("RM850", "LeagueGothic.ttf", 32 * k, (240, 240, 238))
    t = t.resize((round(67 * k), round(23 * k)), Image.LANCZOS)
    im.paste(t, (round(79 * k), round(9 * k)), t)
    return im


def psu_sockets(k=7):
    """Face with the modular sockets, 150 x 86 mm. The sockets' bodies are modelled over it."""
    im, d = canvas(150, 86, k, COLOURS["psu"])
    ink = (212, 212, 210)
    for x, y, t in (
        (26, 5.6, "PERIPHERAL & SATA"),
        (57.5, 5.6, "6+2 PCIe & 4+4 CPU"),
        (103, 5.6, "24PIN ATX"),
        (35, 53.4, "PERIPHERAL & SATA"),
        (102, 53.8, "6+2 PCIe & 4+4 CPU"),
    ):
        put(im, x * k, y * k, t, 2.4 * k, ink, PB)
    for x in (8.6, 140.4):
        screwhead(d, x * k, 49.6 * k, 2.6 * k, (70, 70, 73), (26, 26, 28), (62, 62, 65))
    return im


def type_label(k=6):
    """Rating label, 104 x 58 mm: its table as read in Corsair's picture; serial number and test stamps left out."""
    im, d = canvas(104, 58, k, (206, 207, 209))
    ink = (28, 28, 30)
    d.rectangle((53 * k, 0, 104 * k, 35 * k), fill=(148, 147, 142))
    put(im, 26 * k, 1.8 * k, "MODEL: RPS0120   POWER SUPPLY", 1.9 * k, ink, PB)
    put(im, 26 * k, 6.6 * k, "PART NUMBER: CP-9020196/75-003894", 2.2 * k, ink, PB)
    rows = (
        ("AC INPUT", ("100V - 240V  10A - 5A  47Hz - 63Hz",)),
        ("DC OUTPUT", ("+5V", "+3.3V", "+12V", "-12V", "+5Vsb")),
        ("MAX LOAD", ("20A", "20A", "70.8A", "0.3A", "3A")),
        ("MAX POWER", ("150W", "", "849.6W", "3.6W", "15W")),
    )
    for i, (h, cells) in enumerate(rows):
        y = 9.4 + 5.6 * i
        d.line((0, y * k, 53 * k, y * k), fill=(110, 110, 112), width=2)
        put(im, 11 * k, (y + 2.8) * k, h, 1.8 * k, ink, PB)
        for j, c in enumerate(cells):
            put(im, (35 if len(cells) == 1 else 20.4 + 7.2 * j) * k, (y + 2.8) * k, c or " ", 1.7 * k, ink, PB)
    d.line((0, 31.8 * k, 53 * k, 31.8 * k), fill=(110, 110, 112), width=2)
    put(im, 30 * k, 33.6 * k, "TOTAL POWER: 850W", 1.9 * k, ink, PB)
    for i, t in enumerate(
        (
            "I.T.E. POWER SUPPLY.",
            "CAUTION HAZARDOUS AREA.",
            "Do not remove this cover.",
            "Trained service personnel only.",
            "No user serviceable components inside.",
        )
    ):
        put(im, 55 * k, (2 + 2.5 * i) * k, t, 1.6 * k, ink, PB if i < 2 else P, 0, "lm")
    for i, t in enumerate(("FC", "CE", "EAC", "CCC", "RoHS")):
        put(im, (7 + 13 * i) * k, 41 * k, t, 5 * k, ink, PB)
    put(im, 72 * k, 55.6 * k, "CORSAIR MEMORY, INC.  MADE IN CHINA", 1.7 * k, ink, PB)
    return im


def hub(k=7):
    """Hub of the supply's fan with its turned rings."""
    im, d = canvas(44, 44, k, (30, 30, 32))
    for r in range(8, 22, 1):
        d.ellipse(((22 - r) * k, (22 - r) * k, (22 + r) * k, (22 + r) * k), outline=(46, 46, 49), width=2)
    d.ellipse((12 * k, 12 * k, 32 * k, 32 * k), fill=(20, 20, 22))
    corsair(im, 14.5 * k, 23 * k, 15 * k, (206, 206, 204))
    return im


def fan_back(k=7):
    """Motor plate of the 120 mm fans, seen from the side of the struts. No photo shows it: plain."""
    im, d = canvas(44, 44, k, COLOURS["black"])
    d.ellipse((2 * k, 2 * k, 42 * k, 42 * k), fill=(34, 34, 36), outline=(56, 56, 58), width=3)
    put(im, 22 * k, 24 * k, "DC 12V", 3.2 * k, (150, 150, 150), PB)
    return im


def sail_on(w, h, mark, bg, ink, k=9):
    """Sail mark on a hook-and-loop strap."""
    from machines.c4000d_art import sail

    im, d = canvas(w, h, k, bg)
    rng = random.Random("loop")
    for _ in range(1500):
        x, y = rng.uniform(0, im.width), rng.uniform(0, im.height)
        d.line((x, y, x + 4, y + 3), fill=mix(bg, (60, 60, 64), rng.random()), width=1)
    s = sail(mark * k, ink)
    im.paste(s, (round((im.width - s.width) / 2), round((im.height - s.height) / 2)), s)
    return im
