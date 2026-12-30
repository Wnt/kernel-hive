"""The Macintosh's logic and analog boards, the card over the analog board, and its labels, drawn from `mac128k_layout`."""

import apple
import art
from machines.indy import board_art as ib
from machines.indy.board_art import mix, SILK
from machines.lisa import board_art as lb
from machines.mac128k import layout as lay

TOP, SIDE, UNDER = 7.0, 5.0, 1.6  # pixels a millimetre
GREEN = (130, 174, 146)
ib.MASK.update({"mac_logic": (34, 46, 42), "mac_analog": GREEN})
ib.RIM.update({"mac_logic": (34, 112, 70), "mac_analog": mix(GREEN, (70, 140, 90), 0.3)})
lb.AXIAL["bluecap"] = (13.6, 5, (44, 104, 204), 19)  # length, thickness, colour, span of the leads
AMBER = (218, 158, 34)
TINT = {"amber": AMBER, "sigma": (40, 38, 40), "silver": (186, 188, 184), "chip": (40, 40, 43)}
RED = (206, 66, 52)


class Mac(lb.Lisa):
    def part(self, p):
        """The kit's chip, its notch at the left end."""
        ib.Painter.part(self, p)
        x, y, w, h = p[:4]
        if w > h:
            self.disc(x - w / 2 + 0.5, y, 0.9 if h < 10 else 1.4, (22, 22, 24))


def _tracks(p, n, col, seed_w=0.32):
    """Bundles of tracks under the mask, mostly along and across the board."""
    r = p.rng
    for _ in range(n):
        x, y, lanes = r.uniform(6, p.w - 40), r.uniform(8, p.h - 14), r.randint(2, 7)
        ln, up = r.uniform(12, 44), r.random() < 0.55
        for i in range(lanes):
            o = i * 1.27
            q = [(x + o, y), (x + o, min(y + ln, p.h - 4))] if up else [(x, y + o), (min(x + ln, p.w - 4), y + o)]
            p.line(q, col, seed_w)


def logic():
    p = Mac(lay.LOGIC, "mac_logic", TOP, None, 21)
    p.ground()
    r = p.rng
    _tracks(p, 210, mix(p.mask, (120, 146, 96), 0.42))
    for _ in range(620):
        p.via(r.uniform(5, 195), r.uniform(6, 214), r.uniform(0.35, 0.6))
    for x, y in ((3.4, 5), (3.4, 215.6), (1.4 + 3, 84)):
        p.hole(x, y, 1.7)
    d, w = p.d, max(1, round(0.3 * p.k))
    d.rectangle(p.box(27.5, 118.5, 54, 93), outline=SILK, width=w)
    for x, y, _ in lay.RINGS:
        d.rectangle(p.box(x, y, 21, 18), outline=SILK, width=w)
    for i in range(8):  # the place kept for the 512K
        for s in (-1, 1):
            p.disc(16.5 + (i - 3.5) * 2.54, 170.5 + s * 3.81, 0.85, (196, 198, 192), 210)
    d.rectangle(p.box(16.5, 170.5, 20.4, 5.4), outline=SILK, width=w)
    p.text(16.5, 170.5, "U13G", 1.7)
    for kind, x, y, up in lay.AXIAL:
        p.lead(kind, x, y, up)
    p.chips([(c, "") for c in lay.CHIPS])
    # the processor: purple ceramic, white patch with its print, tinned clips
    x, y, cw, ch = next(c for c in lay.CHIPS if c[5] == "dip:h")[:4]
    p.rect(x, y, cw, ch, (114, 99, 130), 0.4, 40)
    p.rect(x, y, 16.6, 17, (222, 214, 196), 0.8)
    p.text(x, y, "HD68000-8", 1.9, 90, (70, 64, 60))
    for s in (-1, 1):
        p.rect(x, y + s * 38.6, 9, 4, (164, 156, 166), 0.3, 90)
    p.disc(x + 7.4, y + 38.6, 1.2, (190, 182, 160), 160)
    for bx, by, bw, bh, _, col in lay.BLOCKS:
        p.rect(bx, by, bw, bh, TINT[col], 0.4, 190 if col == "silver" else 0)
        if col == "amber" and bh > bw:
            p.text(bx, by, "115-0002", 1.7, 270, (96, 60, 20))
    p.disc(188.5, 114.6, 1.8, (22, 24, 24))
    for q in (lay.SOCKET_POWER, lay.SOCKET_DISK):
        p.rect(*q, (30, 30, 32), 0.3)
    p.silk([(a, b, rot, "*" + s, mm) for a, b, rot, s, mm in lay.SILK])
    p.apple(82, 209.4, 3.4, "apple computer")
    for bx, by, bw, bh in ((118, 207, 12.6, 6), (78, 216.6, 8.6, 4.4), (114, 214.6, 9, 4.4)):
        p.rect(bx, by, bw, bh, (232, 230, 222), 0.4)
    p.rect(150, 212, 54, 9, (222, 204, 160), 0.4)  # the long paper label, left without its number
    p.rect(154, 212, 27, 5, (196, 176, 132), 0.2)
    p.text(48, 217, "\u00a9 1983", 1.7)
    return p.done()


def analog():
    p = Mac(lay.ANALOG, "mac_analog", SIDE, None, 22)
    p.ground()
    r, A = p.rng, lay.A
    for _ in range(90):  # broad copper seen through the thin mask
        x, y = r.uniform(4, 240), r.uniform(4, 275)
        ln, wd = r.uniform(10, 46), r.uniform(1, 5)
        q = [(x, y), (x + ln, y)] if r.random() < 0.5 else [(x, y), (x, y + ln)]
        p.line(q, mix(GREEN, (92, 142, 108), r.uniform(0.3, 1)), wd)
    for _ in range(420):
        p.disc(r.uniform(6, 230), r.uniform(6, 272), r.uniform(0.5, 0.9), mix((206, 208, 196), GREEN, 0.2), 150)
    for y, z, d, *_ in lay.CANS:
        x, v = A(y, z)
        p.d.ellipse(p.box(x, v, d + 2, d + 2), outline=SILK, width=max(1, round(0.3 * p.k)))
        p.disc(x, v, d / 2 + 0.2, mix(GREEN, (0, 0, 0), 0.6))
    for y, z, w, h, _, col in lay.LUMPS:
        x, v = A(y, z)
        p.d.rectangle(p.box(x, v, w + 2.4, h + 2.4), outline=SILK, width=max(1, round(0.3 * p.k)))
        p.rect(x, v, w, h, mix(TINT.get(col, (120, 60, 40)), (0, 0, 0), 0.3))
    for q in lay.RESISTORS:
        p.lead(*q)
    for y, z in lay.TRIMMERS:
        x, v = A(y, z)
        p.d.rectangle(p.box(x, v, 24, 22), outline=SILK, width=max(1, round(0.4 * p.k)))
    for y, z, s in ((184, 291, 11), (180.5, 178.5, 12), (212, 245.5, 9)):  # triangles by the dangerous places
        x, v = A(y, z)
        tri = [(x, v - s * 0.55), (x + s * 0.6, v + s * 0.45), (x - s * 0.6, v + s * 0.45), (x, v - s * 0.55)]
        p.line(tri, SILK, 0.7)
        p.line([(x + 1, v - 2.6), (x - 1, v + 0.6), (x + 1, v + 0.4), (x - 0.8, v + 3.4)], SILK, 0.5)
    x, v = A(150, 300)
    p.d.ellipse(p.box(x, v, 56, 56), outline=SILK, width=max(1, round(0.4 * p.k)))
    x, v = A(214, 311)
    p.text(x, v, "INSPECTION", 2.2, -62, (70, 84, 76))
    for i, s in enumerate(("L5", "R17", "C14", "C24", "Q3", "R28", "U2", "C31", "T1", "Q11", "CR5", "R42")):
        x, v = A(60 + (i * 37) % 150, 112 + (i * 53) % 210)
        p.text(x, v, s, 2)
    p.apple(*A(58, 334), 3, "apple computer")
    for y, z in SPEAKER:
        p.disc(*A(y, z), 3.4, (24, 30, 26))
    return p.done()


# seven holes over the loudspeaker, in the frame of the board
SPEAKER = [
    apple.upright(*q) for q in ((69, 133.5), (79, 147), (62, 149), (53, 135.5), (85.5, 131.5), (75.5, 118), (59, 120))
]


def under(board, name, legs, col):
    p = Mac(board, name, UNDER, None, 23)
    p.ground()
    _tracks(p, 170, col, 0.6)
    for x, y in legs:
        p.disc(p.w - x, y, 0.9, (196, 198, 192), 215)
    return p.done()


def logic_under():
    legs = []
    for x, y, w, h, _, kind, *_ in lay.CHIPS:
        ln, across = (h, w) if kind.endswith("h") else (w, h)
        n = round((ln + 0.3) / 2.54)
        for s in (-1, 1):
            for i in range(n):
                t, o = (i - (n - 1) / 2) * 2.54, s * (across + 1.2) / 2
                legs.append((x + o, y + t) if kind.endswith("h") else (x + t, y + o))
    return under(lay.LOGIC, "mac_logic", legs, (64, 96, 74))


def analog_under():
    legs = [(*lay.A(y, z),) for y, z, *_ in (*lay.CANS, *lay.LUMPS, *lay.DISCS)]
    return under(lay.ANALOG, "mac_analog", [(x + d, y) for x, y in legs for d in (-3, 3)], (90, 150, 110))


CARD, REAR = (254, 286), 272.0  # size of the picture of the card, and the depth of its left edge


def shield(k=3.4):
    """White card behind the analog board, seen from outside: the front of the machine is on the right.

    Places are read off the flattened photo, in the frame of the case."""
    im = art.Image.new("RGB", (round(CARD[0] * k), round(CARD[1] * k)), (226, 224, 214))
    d = art.ImageDraw.Draw(im)

    def at(y, z):
        u, v = apple.upright(y, z)
        return (REAR - u) * k, (lay.EDGE[1] - v) * k

    def dot(y, z, r, col):
        x, v = at(y, z)
        d.ellipse((x - r * k, v - r * k, x + r * k, v + r * k), fill=col)

    def rows(y, z, lines, size, gap, bold=False):
        x, v = at(y, z)
        f = art.font("Nimbus Sans:bold" if bold else "Nimbus Sans", size * k)
        for i, t in enumerate(lines):
            d.text((x, v + i * gap * k), t, font=f, fill=RED)

    dot(69, 133, 24.6, (40, 118, 72))
    for y, z in SPEAKER:
        x, v = (REAR - y) * k, (lay.EDGE[1] - z) * k
        for r, col in ((4.2, (196, 186, 140)), (3.4, (20, 34, 26))):
            d.ellipse((x - r * k, v - r * k, x + r * k, v + r * k), fill=col)
    dot(184, 306.5, 1.8, (24, 26, 25))
    # hole over each adjuster, the arrow round it, its picture and its name in six languages
    size = ("Width", "Largeur", "Breite", "Ampiezza", "Anchura", "Bredo")
    names = (
        (122, 311, size),
        (228.5, 258.5, ("Cut-off", "Luminosit\u00e9 Maximum", "Helligkeitsgrenze", "Limite della Luminosit\u00e0", "Luminosidad M\u00e1xima", "Maximal Ljusstyrka")),
        (221.5, 237.5, ("Focus", "Mise au Point", "Fokus", "Fuoco", "Foco", "Focus")),
        (89, 222, ("Height", "Hauteur", "H\u00f6he", "Altezza", "Altura", "H\u00f6jd")),
        (87, 202, ("Voltage", "Voltage", "Spannung", "Voltaggio", "Voltaje", "Utsp\u00e4nning")),
    )  # fmt: skip
    thin = round(0.4 * k)
    for n, (y, z, lines) in enumerate(names):
        dot(y, z, 4.5, (24, 26, 25))
        x, v = at(y, z)
        d.arc((x - 8.5 * k, v - 8.5 * k, x + 8.5 * k, v + 8.5 * k), 205, 335, fill=RED, width=thin)
        for s in (-1, 1):
            d.line([(x + s * 9.8 * k, v - 3.4 * k), (x + s * 7.7 * k, v - 3.6 * k), (x + s * 8.6 * k, v - 5.8 * k)], fill=RED, width=thin)  # fmt: skip
        x += 21 * k
        d.rounded_rectangle((x - 5.8 * k, v - 5.8 * k, x + 5.8 * k, v + 5.8 * k), k, outline=RED, width=thin)
        if n == 1:
            d.ellipse((x - 2 * k, v - 2 * k, x + 2 * k, v + 2 * k), outline=RED, width=thin)
        elif n == 4:
            for q in (-1, 1):
                d.line([(x - 4.4 * k, v + q * k), (x + 4.4 * k, v + q * k)], fill=RED, width=thin)
        else:
            d.rounded_rectangle((x - 4 * k, v - 3.2 * k, x + 4 * k, v + 3.2 * k), 1.6 * k, outline=RED, width=thin)
            a, b = {0: (3, 0), 2: (3.2, 2.2), 3: (0, 2.6)}[n]
            d.line([(x - a * k, v - b * k), (x + a * k, v + b * k)], fill=RED, width=thin)
            if n == 2:
                d.line([(x - a * k, v + b * k), (x + a * k, v - b * k)], fill=RED, width=thin)
        x0, v0 = x + 7.4 * k, v - 9 * k
        f = art.font("Nimbus Sans:bold", 2.1 * k)
        for i, t in enumerate(lines):
            d.text((x0, v0 + i * 2.9 * k), t, font=f, fill=RED)
    x, v = at(219.5, 104)
    s = 43 * k
    tri = [(x, v - s * 0.5), (x + s * 0.56, v + s * 0.5), (x - s * 0.56, v + s * 0.5)]
    d.line([*tri, tri[0], tri[1]], fill=RED, width=round(2.4 * k), joint="curve")
    bolt = [(2.2, -8), (-3, 3), (2.4, 0.6), (0.4, 11)]
    d.line([(x + a * k, v + b * k) for a, b in bolt], fill=RED, width=round(1.8 * k), joint="curve")
    d.polygon([(x + a * k, v + b * k) for a, b in ((-2.6, 9), (3, 9.6), (0, 15.4))], fill=RED)
    danger = ("Danger: High Voltage", "Danger : Haute Tension", "Gefahr: Hohe Spannung", "Pericolo: Alta Tensione", "Peligro: Alta Tensi\u00f3n", "Varning! H\u00f6gsp\u00e4nning")  # fmt: skip
    rows(192, 130, danger, 4.2, 5.8, True)
    return im
