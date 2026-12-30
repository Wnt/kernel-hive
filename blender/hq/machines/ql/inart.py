"""Artwork for the inside of the Sinclair QL: both sides of the Issue 6 main board and of the small Microdrive board, the
keyboard membrane with its tails, chip tops and labels.  Everything is drawn from layout.py and layout_tracks.py; photos are
only looked at.  No serial numbers."""

import random

import art
import bits
import inside_art as ia
from machines.c64.art import face
from machines.ql import art as prints
from machines.ql import case
from machines.ql import layout as lay
from machines.ql import layout_tracks as tracks
from machines.spectrum import art as spectrum_art
from machines.sam.inart import band, Sheet

MASK, TRACK, SILK = (17, 60, 48), (84, 146, 122), (206, 214, 206)
SOLDER, STRACK = (18, 74, 54), (64, 134, 100)
RING, TIN = (124, 164, 142), (190, 196, 190)
CHIP, INK, GREY = bits.PATCHES["chip"], (190, 190, 186), (128, 128, 128)
FONT, BOLD = "Barlow-Medium.ttf", "BarlowSemi-Medium.ttf"
TAPE = (0.135, 0.199)  # where the tape crosses a tail, as a part of its length
FOIL, PASTE = (118, 117, 113), (216, 213, 206)  # clear film on the grey plate; printed conductors
EXTRA = {
    "socketred": (112, 26, 26), "viking": (214, 214, 204), "capblue": (28, 142, 196), "bead2": (150, 74, 44), "case": (29, 30, 32), "sink": (26, 26, 28),
    "coil": (66, 66, 69), "coildark": (44, 44, 47), "coillight": (142, 146, 152), "molex": (222, 220, 204), "burgess": (208, 204, 180), "pushred": (196, 26, 40), "wiregreen": (74, 208, 44),
    "crystal": (146, 146, 138), "tinbox": (150, 147, 137), "greenbead": (70, 120, 84), "copper": (178, 104, 62), "rust": (78, 60, 51), "rustdark": (58, 53, 50), "fibre": (134, 58, 44), "steelgrey": (150, 152, 152),
    "wirewhite": (224, 222, 206), "wiregrey": (118, 120, 124), "edgedark": (79, 65, 50), "tape": (222, 194, 104), "sleeve": (228, 230, 230), "pinrow": (170, 170, 164), "clear": (206, 206, 196),
}  # fmt: skip


class Mm(Sheet):
    """Sheet in millimetres of the machine, y up. `flip`: seen from the other side."""

    def __init__(self, x0, x1, y0, y1, k, bg, flip=False):
        super().__init__(x1 - x0, y1 - y0, k, 0, 0, bg)
        self.f = (lambda x: x1 - x) if flip else (lambda x: x - x0)
        self.top = y1

    def q(self, x, y):
        return self.f(x), self.top - y

    def run(self, pts, w, c):
        self.line([self.q(*p) for p in pts], w, c)

    def frame(self, x0, y0, x1, y1, c=SILK, w=0.24):
        a, b = self.q(x0, y0), self.q(x1, y1)
        (u, v), (s, t) = sorted((a[0], b[0])), sorted((a[1], b[1]))
        self.rect(u, s, v, t, outline=c, width=max(1, round(w * self.k)))

    def fill(self, x0, y0, x1, y1, c):
        a, b = self.q(x0, y0), self.q(x1, y1)
        (u, v), (s, t) = sorted((a[0], b[0])), sorted((a[1], b[1]))
        self.rect(u, s, v, t, fill=c)

    def spot(self, x, y, r, ring=RING, tin=TIN):
        x, y = self.q(x, y)
        self.dot(x, y, r, ring)
        self.dot(x, y, r * 0.68, tin)

    def say(self, s, x, y, h, turn=0, c=SILK, name=FONT):
        self.word(s, *self.q(x, y), h, c, turn, None, name)


def mainboard(solder, k):
    b = lay.BOARD
    mask, track = (SOLDER, STRACK) if solder else (MASK, TRACK)
    s = Mm(*b, k, mask, solder)
    pads = lay.pads()

    def lay_down(text, tone=1.0):
        for w, pts in tracks.routes(text):
            s.run([(b[0] + x, b[2] + y) for x, y in pts], w, ia.mix(mask, track, tone * (0.86 if w < 0.6 else 1)))

    for area in (tracks.BOTTOM_AREAS if solder else tracks.TOP_AREAS).split(";"):
        s.d.polygon([s.p(*s.q(b[0] + x, b[2] + y)) for x, y in tracks.corners(area)], fill=ia.mix(mask, track, 0.8))
    if solder:
        lay_down(tracks.BOTTOM_HIDDEN, 0.8)
        lay_down(tracks.BOTTOM)
        holes = tracks.BOTTOM_HOLES
    else:
        lay_down(tracks.TOP_HIDDEN, 0.9)
        lay_down(tracks.TOP)
        holes = tracks.TOP_HOLES
    for x, y in tracks.corners(holes):
        s.spot(b[0] + x, b[2] + y, 0.78, ia.mix(mask, TIN, 0.75), ia.mix(mask, TIN, 0.95))
    for (ref, pin), (x, y) in pads.items():
        s.spot(x, y, 0.92 if solder else 0.8)
        if solder:  # solder cone with a bright flank
            u, v = s.q(x, y)
            s.dot(u + 0.14, v - 0.14, 0.24, (236, 238, 234))
    for x, y in lay.BOARD_SCREWS:
        s.spot(x, y, 3.0, ia.mix(mask, TIN, 0.6), (30, 44, 38))
    if solder:
        return s.im
    silk(s)
    return s.im


def silk(s):
    for _, ref, page, px, py, n, wide, *_ in lay.CHIPS:
        x, y = lay.at(page, px, py)
        a, h = 5.4 if not wide else 9.4, n / 4 * 2.54 + 0.6
        s.frame(x - a + 2.7, y - h, x + a - 2.7, y + h)
        if ref not in ("IC38", "IC25", "IC18"):
            up = ref in ("IC19", "IC26", "IC20")
            s.say(ref, x + (6.6 if up else -2.2), y + (-h + 1.2 if up else h + 1.4), 1.35)
    pads = lay.pads()
    for name, _, _, _, up, _ in lay.AXIAL:
        (x0, y0), (x1, y1) = pads[name, 0], pads[name, 1]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        a, b = (1.35, 3.8) if up else (3.8, 1.35)
        s.frame(x - a, y - b, x + a, y + b, w=0.2)
        if up:
            s.say(name.rstrip("A"), x + 1.0, y + 7.0 if name[0] != "R" else y - 7.0, 1.2)
        else:
            s.say(name.rstrip("A"), x + 7.8, y, 1.2)
    for name, page, px, py, flat, ln, dia in lay.LYING:
        x, y = lay.at(page, px, py)
        a, b = (ln / 2, dia / 2) if flat else (dia / 2, ln / 2)
        s.frame(x - a, y - b, x + a, y + b)
        s.say(name, x + a + 1.8, y + b + 0.4, 1.3)
    for name, page, px, py, dia, *_ in lay.STANDING:
        x, y = lay.at(page, px, py)
        u, v = s.q(x, y)
        q = dia / 2 + 0.5
        s.d.ellipse((*s.p(u - q, v - q), *s.p(u + q, v + q)), outline=SILK, width=max(1, round(0.22 * s.k)))
        s.say(name, x + dia / 2 + 2.0, y - dia / 2, 1.3)
    for name, page, px, py, _ in lay.SMALL:
        x, y = lay.at(page, px, py)
        u, v = s.q(x, y)
        s.d.arc((*s.p(u - 3, v - 3), *s.p(u + 3, v + 3)), 0, 360, fill=SILK, width=max(1, round(0.22 * s.k)))
        s.say(name, x + 4.4, y + 2.2, 1.2)
    for a in (
        (93.2, 24, 100.4, 115.4),
        (113.0, 104.6, 160.4, 122.0),
        (235.6, lay.ROW_Y - 2.6, 304.2, lay.ROW_Y + 2.6),
        (lay.MOD[0], lay.MOD[2], lay.MOD[1], 124.4),
    ):
        s.frame(*a)
    for x in case.SER.values():
        s.frame(x - 11.4, 115.0, x + 11.4, 129.2)
    for x, y in lay.HBC:
        s.frame(x - 9.4, y - 2.7, x + 9.4, y + 2.7)
    for w, page, px, py, h, turn in lay.WORDS:
        s.say(w, *lay.at(page, px, py), h, turn)
    page, px, py, w = lay.SINCLAIR
    pic = spectrum_art.sinclair_pic(w, ia.mix(TRACK, SILK, 0.5), s.k)
    u, v = s.p(*s.q(*lay.at(page, px, py)))
    s.im.paste(pic, (round(u - pic.width / 2), round(v - pic.height / 2)), pic)


def card(back, k=13):
    """Small board of a Microdrive. The drawing's side with the parts faces the rear of the machine."""
    x0, x1 = lay.CARD[:2]
    s = Mm(x0, x1, *lay.CARD_Z, k, SOLDER if back else MASK, not back)
    r = random.Random(3 + back)
    track = STRACK if back else TRACK
    pads = card_pads()
    names = sorted(pads, key=lambda q: pads[q])
    for i, a in enumerate(names):
        b = names[(i * 7 + 5) % len(names)]
        (x, y), (u, v) = pads[a], pads[b]
        if abs(x - u) + abs(y - v) < 34:
            m = min(abs(x - u), abs(y - v)) * (1 if r.random() < 0.7 else 0)
            p = (x + (m if u > x else -m), y + (m if v > y else -m))
            s.run([(x, y), p, (u, p[1]), (u, v)], 0.5, track)
    s.fill(x0 + 4.6, 38.6, x1 - 4, 40.2, track)
    s.fill(x0 + 0.8, 10.0, x0 + 60, 11.0, track)
    for x, y in pads.values():
        s.spot(x, y, 0.85)
    for x, y in card_screws():
        s.spot(x, y, 2.6, ia.mix(MASK, TIN, 0.5), (28, 40, 34))
    if back:
        return s.im
    turn = 180  # the print stands on its head once the board is upright
    a, b = lay.D(450, 920), lay.D(683, 1047)
    s.frame(*a, *b)
    for name, px, py, up, _ in lay.CARD_AXIAL:
        x, y = lay.D(px, py)
        q, h = (1.35, 3.7) if up else (3.7, 1.35)
        s.frame(x - q, y - h, x + q, y + h, w=0.2)
        s.say(name, x + (0 if up else -5.4), y - (5.4 if up else 0), 1.1, turn)
    for t, px, py, h in (
        ("HEAD", 508, 1082, 1.6),
        ("BD.1", 532, 1094, 1.4),
        ("ISS.6", 505, 1133, 1.5),
        ("TAPE HEAD", 672, 1080, 1.4),
        ("SW1", 917, 1084, 1.4),
        ("IC31", 577, 1082, 1.3),
    ):
        s.say(t, *lay.D(px, py), h, turn)
    return s.im


def card_screws():
    return [lay.D(488, 1132), lay.D(955, 1107)]


def card_pads():
    out = {}
    for i in range(12):
        for s in (-1, 1):
            out["IC29", i, s] = (lay.D(566, 0)[0] + (i - 5.5) * 2.54, lay.D(0, 983)[1] + s * 7.62)
    for i in range(7):
        for s, py in ((-1, 988), (1, 1033)):
            out["J", i, s] = (lay.D(752, 0)[0] + (i - 3) * 2.54, lay.D(0, py)[1])
    for name, px, py, up, _ in lay.CARD_AXIAL:
        x, y = lay.D(px, py)
        for s in (-1, 1):
            out[name, 0, s] = (x, y + s * 4.7) if up else (x + s * 4.9, y)
    for i in range(3):
        out["IC31", i, 0] = (lay.D(589 + 19 * (i - 1), 1100)[0], lay.D(0, 1100)[1])
        out["SW1", i, 0] = lay.D(907, 1097 + 18 * i)
        for s in (-1, 1):
            out["HEAD", i, s] = (lay.D(700, 0)[0] + (i - 1) * 3.4, lay.D(0, 1115)[1] + s * 2.2)
    for s in (-1, 1):
        out["C9", 0, s] = lay.D(589 + 34 * s, 1125)
        out["C11", 0, s] = lay.D(713 + 34 * s, 1060)
    return out


def key_places():
    """(name, x, y, width in mm) of the middle of every key in the machine frame."""
    p = prints.P
    return [(n, case.KX + (x + w / 2) * p, case.KY - (r + 0.5) * p, w * p) for n, x, r, w in prints.keys()]


def membrane():
    """Seen from below in the machine: domes shimmer through the clear film, conductors and contact discs are printed on it."""
    x0, x1, y0, y1 = lay.PLATE[0] + 1, lay.PLATE[1] - 1, lay.PLATE[2] + 1.4, lay.PLATE[3] - 0.5
    s = Mm(x0, x1, y0, y1, 6, FOIL)
    keys = key_places()
    for _, x, y, _ in keys:
        for q, t in ((8.6, 0.10), (7.6, 0.03), (6.2, 0.12), (5.6, 0.05)):
            s.dot(*s.q(x, y), q, ia.mix(FOIL, (235, 235, 230), t))
    for w, pts in tracks.routes(tracks.FILM):
        s.run(pts, w, PASTE)
    for i in range(9):  # into the two tails
        s.run([(238.8 + 2.54 * i, 112), (238.8 + 2.54 * i, 127)], 1.05, PASTE)
    for i in range(11):
        s.run([(266.6 + 2.54 * i, 118), (266.6 + 2.54 * i, 127)], 1.05, PASTE)
    for _, x, y, _ in keys:
        s.dot(*s.q(x, y), 2.7, PASTE)
    return s.im


def tail(n, k=14):
    """A flat tail across its width: foil with n printed conductors, black at the bare ends."""
    w = n * 2.54 + 2.0
    s = Sheet(w, 30, k, bg=(196, 194, 184))
    for i in range(n):
        x = w / 2 + (i - (n - 1) / 2) * 2.54
        s.rect(x - 0.72, 0, x + 0.72, 30, fill=(226, 216, 190))
        s.rect(x - 0.72, 29.2, x + 0.72, 30, fill=(44, 44, 46))
    a, b = (round(q * 30 * k) for q in TAPE)  # clear yellow tape lies across it
    strip = s.im.crop((0, a, s.im.width, b))
    s.im.paste(art.Image.blend(strip, art.Image.new("RGB", strip.size, EXTRA["tape"]), 0.55), (0, a))
    return s.im


def logo(d, kind, x, y, s, ink):
    """Maker's mark in an s-high field round (x, y)."""
    h, w = s / 2, max(2, round(s * 0.09))
    if kind == "motorola":
        d.ellipse((x - h, y - h, x + h, y + h), outline=ink, width=w)
        d.line(
            [
                (x - h * 0.55, y + h * 0.6),
                (x - h * 0.25, y - h * 0.5),
                (x, y + h * 0.3),
                (x + h * 0.25, y - h * 0.5),
                (x + h * 0.55, y + h * 0.6),
            ],
            fill=ink,
            width=w,
            joint="curve",
        )
    elif kind == "hitachi":
        d.ellipse((x - h, y - h, x + h, y + h), outline=ink, width=w)
        d.line((x - h * 0.7, y, x + h * 0.7, y), fill=ink, width=w)
        d.line((x, y - h * 0.7, x, y + h * 0.7), fill=ink, width=w)
        d.rectangle((x - h * 0.35, y - h * 0.35, x + h * 0.35, y + h * 0.35), outline=ink, width=w)
    elif kind == "ti":
        d.polygon(
            [
                (x - h * 0.4, y - h),
                (x + h * 0.3, y - h),
                (x + h * 0.3, y - h * 0.3),
                (x + h, y - h * 0.3),
                (x + h * 0.5, y + h * 0.4),
                (x + h * 0.1, y + h),
                (x - h * 0.2, y + h * 0.3),
                (x - h, y),
            ],
            fill=ink,
        )
    elif kind == "vti":  # a wedge, a block and a flag of lines
        d.polygon([(x - h * 1.5, y - h), (x - h * 0.35, y - h), (x - h * 0.35, y + h)], fill=ink)
        d.rectangle((x - h * 0.2, y - h * 0.3, x + h * 0.3, y + h), fill=ink)
        for i in range(5):
            v = y - h + i * h * 0.28
            d.line((x - h * 0.2, v, x + h * (1.5 - i * 0.12), v), fill=ink, width=w)
        d.rectangle((x + h * 0.5, y - h * 0.1, x + h * 1.0, y + h), fill=ink)


def chiptop(w, ln, rows, mark=None, k=15, ink=INK):
    """Top of a chip, w across the pins and ln along them, its notch at the rear; the text runs from the notch."""
    im = art.Image.new("RGB", (round(ln * k), round(w * k)), CHIP)
    d = art.ImageDraw.Draw(im)
    q = im.height
    d.rectangle((0, 0, im.width - 1, q - 1), outline=ia.mix(CHIP, (255, 255, 255), 0.1), width=3)
    n = min(q * 0.13, 1.6 * k)
    d.ellipse((-n, q / 2 - n, n, q / 2 + n), fill=(20, 20, 21))
    for x in (0.12, 0.88) if w > 8 else ():  # ejector marks
        d.ellipse(
            (im.width * x - k * 1.3, q / 2 - k * 1.3, im.width * x + k * 1.3, q / 2 + k * 1.3),
            fill=ia.mix(CHIP, (0, 0, 0), 0.25),
        )
    size = min(q * 0.8 / max(len(rows), 1), 2.6 * k if w > 8 else 1.9 * k)
    room = im.width * (0.5 if mark in ("vti", "ti", "hitachi") else 0.62)
    longest = max((face(BOLD, size).getlength(t) for t in rows), default=1)
    size *= min(1, room / longest)
    x0 = im.width * (
        0.52
        if mark == "vti"
        else 0.36
        if mark in ("ti", "hitachi")
        else 0.32
        if len(rows) == 3 and w > 8 and mark is None
        else 0.36
        if mark == "motorola"
        else 0.2
        if w > 8
        else 0.16
    )
    for i, t in enumerate(rows):
        d.text(
            (x0, q * (0.63 if mark == "motorola" else 0.5) + (i - (len(rows) - 1) / 2) * size * 1.12),
            t,
            font=face(BOLD, size),
            fill=ink,
            anchor="lm",
        )
    if mark == "vti":
        logo(d, mark, im.width * 0.37, q * 0.36, q * 0.3, ink)
    elif mark == "ireland":
        d.text((x0, q * 0.5), "IRELAND", font=face(BOLD, size * 0.6), fill=ink, anchor="lm")
    elif mark == "motorola":
        logo(d, mark, im.width * 0.49, q * 0.27, q * 0.17, ink)
    elif mark:
        logo(d, mark, im.width * 0.26, q * 0.42, q * 0.36, ink)
    return im.rotate(-90, expand=True)


def lines(w, h, rows, bg, ink, k=16, name=BOLD):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for t, x, y, px in rows:
        d.text((x * k, y * k), t, font=face(name, px * k * 1.35), fill=ink, anchor="mm")
    return im


def astec():
    im = lines(
        29, 15, [("UM1233  E36", 11, 9.4, 1.9), ("MALAYSIA   8336", 11.5, 13, 1.9)], (224, 220, 206), (150, 146, 138)
    )
    d = art.ImageDraw.Draw(im)
    k = 16
    d.rectangle((0, 0, 29 * k, 2.8 * k), fill=(206, 34, 32))
    d.rectangle((0, 2.8 * k, 29 * k, 6.4 * k), fill=(24, 24, 26))
    for i in range(5):
        x, y = (2.6 + i * 1.25) * k, 1.4 * k
        d.line([(x - 6, y), (x, y - 9), (x + 6, y), (x, y + 9), (x - 6, y)], fill=(236, 226, 214), width=3)
    d.text((2 * k, 4.6 * k), "ASTEC", font=face(BOLD, 2.6 * k), fill=(236, 236, 230), anchor="lm")
    d.text((11 * k, 4.7 * k), "INTERNATIONAL", font=face(FONT, 1.6 * k), fill=(236, 236, 230), anchor="lm")
    return im


def dull(c):
    m = sum(c) / 3
    return tuple(round(m + (v - m) * 0.67) for v in c)


def small():
    out = []
    for _, ref, _, _, _, n, wide, _, rows, mark in lay.CHIPS:
        if ref[2:].isdigit() and rows == lay.RAM_LINES:
            continue
        ink = GREY if ref in ("IC24", "IC23", "IC38", "IC28") else INK
        out.append((ref, chiptop(13.2 if wide else 5.6, n * 1.27 + 0.3, rows, mark, 13 if wide else 15, ink)))
    out.append(("RAM", chiptop(5.6, 20.6, lay.RAM_LINES, "hitachi")))
    out.append(("ULA", chiptop(13.2, 30.8, ("FERRANTI", "ULA 2G007E", "8412"), None)))
    tan, red, org, brn, blk, gold, yel = (
        (204, 164, 116),
        (178, 44, 34),
        (220, 112, 40),
        (112, 60, 34),
        (30, 28, 28),
        (196, 156, 70),
        (214, 200, 60),
    )
    tan, red, org, brn, gold, yel = map(dull, (tan, red, org, brn, gold, yel))
    for i, c in enumerate(((org, org, red), (brn, blk, org), (red, red, red), (org, org, brn))):
        out.append(
            (
                f"r{i}",
                band(tan, [(0.16 + j * 0.17, 0.27 + j * 0.17, x) for j, x in enumerate(c)] + [(0.78, 0.86, gold)]),
            )
        )
    glass = band(
        (186, 160, 132),
        [(0, 0.27, (208, 100, 52)), (0.4, 0.44, (60, 44, 36)), (0.52, 0.58, (60, 44, 36)), (0.73, 1, (208, 100, 52))],
    )
    out += [("g0", glass), ("y0", band(tan, [(0.15, 0.3, yel), (0.4, 0.5, blk), (0.58, 0.72, yel), (0.8, 0.88, gold)]))]
    out.append(("d0", band((156, 50, 32), [(0.7, 0.86, blk)])))
    out.append(
        (
            "r90",
            band(
                (204, 164, 116), [(0.2, 0.3, red), (0.38, 0.48, (120, 60, 140)), (0.56, 0.66, blk), (0.78, 0.86, gold)]
            ),
        )
    )
    out.append(("b0", band((60, 110, 180), [(0.2, 0.28, org), (0.36, 0.44, blk), (0.52, 0.6, brn), (0.8, 0.86, red)])))
    im = lines(17, 22, [("elec", 6, 4, 2.6), ("100µF 25V", 8, 11, 1.7)], EXTRA["capblue"], (18, 40, 60))
    art.ImageDraw.Draw(im).rectangle((0, 15 * 16, 17 * 16, 16.4 * 16), fill=(18, 40, 60))
    out.append(("elec", im))
    out.append(("tant", lines(10, 8, [("0µ47M", 5, 2, 1.6), ("+35V", 4, 4.4, 1.6)], (38, 42, 62), (206, 206, 200))))
    for n, a in (("78M05", "MC78M05CT"), ("7805", "MC7805CT")):
        out.append(
            (
                n,
                lines(
                    10,
                    9,
                    [("M", 5, 2, 1.8), (a, 5, 4.8, 1.5), ("QQ8406" if n == "78M05" else "QC8325", 5, 6.9, 1.4)],
                    (40, 40, 43),
                    (176, 176, 172),
                ),
            )
        )
    out.append(("astec", astec()))
    im = lines(90, 9, [("VIKING   TPM2R64V22P00", 48, 4.5, 2.5)], EXTRA["viking"], (40, 40, 44), 10)
    out.append(("viking", im.rotate(90, expand=True)))
    im = lines(20, 10, [("BURGESS", 11, 4, 2.6), ("ENGLAND", 11, 7, 1.2)], EXTRA["burgess"], (176, 172, 148))
    art.ImageDraw.Draw(im).rectangle((2.6 * 16, 1.6 * 16, 19 * 16, 8.4 * 16), outline=(184, 180, 156), width=3)
    out.append(("burgess", im.rotate(90, expand=True)))
    out.append(
        (
            "mhz",
            lines(
                11,
                11,
                [("11.000", 5.5, 3, 1.9), ("MHz", 5.5, 5.6, 1.9), ("ITC", 5.5, 8.2, 1.7)],
                EXTRA["crystal"],
                (84, 84, 82),
            ),
        )
    )
    return out


def artwork(a):
    at = art.Atlas(3440, 2940, bg=(*MASK, 255), pad=6)
    boards = {}
    for n, im in (("top", mainboard(False, 9)), ("solder", mainboard(True, 7)), ("tail9", tail(9)), ("tail11", tail(11)), ("membrane", membrane()), ("card", card(False)), ("cardback", card(True))):  # fmt: skip
        boards[n] = at.add(im)
    e = at.add(art.Image.new("RGB", (18, 18), (150, 146, 86)))
    boards["edge"] = ((e[0] + e[2]) / 2, (e[1] + e[3]) / 2)
    e = at.add(art.Image.new("RGB", (18, 18), FOIL))
    boards["foil"] = ((e[0] + e[2]) / 2, (e[1] + e[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ql_boards.png")
    uv, rects = ia.pack(small(), f"{a}/ql_inside.png", (2048, 1536), EXTRA)
    return {"in_uv": uv, "in": rects, "boards": boards}
