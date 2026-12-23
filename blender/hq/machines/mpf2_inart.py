"""Artwork for the inside of the MPF-II: the main board, the colour card and the keyboard's board from both sides, and an atlas with
chip faces, the modulator's lid and labels. All drawn from mpf2_layout.py; no photo is used. No photo shows the solder side of the
main board or of the card: they get their pads and nothing else (ESTIMATE)."""

import math
import os
import random

import art
from machines import mpf2_layout as lay
from machines.mpf2_faces import (
    COLOURS,
    can_lid,
    chip_face,
    eprom_face,
    koyo,
    label,
    qa,
    ram_face,
    sleeve,
    speaker_face,
    strip,
    tin,
)
from machines.mpf2_marks import board as drawing
from machines.mpf2_marks import hexagon
from machines.zx81_inart import Sheet, bundle

SILK = (222, 230, 222)
MASK, SHADE, TRACK, POUR = (12, 70, 46), (8, 56, 37), (50, 126, 86), (54, 130, 90)
CARD, CARD_TRACK, CARD_POUR = (20, 92, 56), (62, 142, 96), (92, 168, 128)
KEYB, KEYB_TRACK = (12, 100, 56), (70, 140, 54)
PAD, PAD_HI, HOLE = (150, 158, 148), (212, 216, 208), (16, 26, 22)


class Plan(Sheet):
    """Sheet whose places are pixels of the photo's frame; `k` pixels of the picture for one of them."""

    def __init__(self, x0, y0, w, h, k, bg):
        self.x0, self.y0 = x0, y0
        super().__init__(w, h, k, bg)

    def shift(self, pts):
        return [(x - self.x0, y - self.y0) for x, y in pts]

    def line(self, pts, w, col):
        super().line(self.shift(pts), w, col)

    def dot(self, x, y, r, col):
        super().dot(x - self.x0, y - self.y0, r, col)

    def box(self, x0, y0, x1, y1, fill=None, line=None, w=4):
        super().box(x0 - self.x0, y0 - self.y0, x1 - self.x0, y1 - self.y0, fill, line, w)

    def poly(self, pts, col):
        super().poly(self.shift(pts), col)

    def word(self, x, y, *a, **kw):
        super().word(x - self.x0, y - self.y0, *a, **kw)

    def oval(self, x, y, rx, ry, col, w=3.4):
        x, y, k = x - self.x0, y - self.y0, self.k
        self.d.ellipse(((x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k), outline=col, width=round(w * k))

    def picture(self):
        return self.im.resize((self.im.width // 2, self.im.height // 2), art.Image.LANCZOS)

    def hole(self, x, y, r=9.5, pad=PAD):
        self.dot(x, y, r, pad)
        self.dot(x - 1, y - 1.2, r * 0.7, PAD_HI)
        self.dot(x, y, r * 0.42, HOLE)


def chip_pads(x, y, pins, wide, lying, pitch=25.4):
    half, n = (76.2 if wide else 38.1), pins // 2
    row = [(s * half, (i - (n - 1) / 2) * pitch) for s in (-1, 1) for i in range(n)]
    return [(x + b, y + a) if lying else (x + a, y + b) for a, b in row]


def bead_pads(x, y):
    """A drop leans to the lower left over its two holes."""
    return [(x + 14, y - 26), (x + 14, y - 1)]


def pads():
    out = [p for c in lay.CHIPS for p in chip_pads(*c[2:7])]
    out += [p for q in [*lay.AXIAL, *lay.BIG_AXIAL, *lay.DISCS] for p in (q[:2], q[2:4])]
    out += [p for q in lay.BEADS for p in bead_pads(*q)]
    out += [(x + i * 25.4 * a, y + i * 25.4 * (1 - a)) for x, y, n, a in lay.ROWS for i in range(n)]
    for y, _ in lay.HEADS:
        out += [(x, lay.py(y) + (i - 3.5) * 25.4) for i in range(8) for x in (71, 96)]
    out += [(x, lay.py(197.15) + (i - 12) * 25.4) for i in range(25) for x in (120, 148)]
    out += [(x + (i - 5) * 25.4, y) for x, y in lay.SIPS for i in range(11)]
    out += [(x, e) for x, a, b, _ in lay.LYING for e in (a - 12, b + 12)]
    out += [(x + s * 12, y) for x, y, *_ in lay.CANS for s in (-1, 1)]
    out += [(x + s * 25, y) for x, y, _ in lay.TRANSISTORS for s in (-1, 0, 1)]
    return out


def card_pads():
    out = [p for x, y, n, _ in lay.C_CHIPS for p in chip_pads(x, y, n, 0, 0, 26.7)]
    out += [p for q in [*lay.C_AXIAL, *lay.C_DISCS] for p in (q[:2], q[2:4])]
    out += [p for q in [*lay.C_BEADS, lay.C_BIGBEAD] for p in bead_pads(*q)]
    x, a, b = lay.C_ROW
    out += [(x, a + (b - a) * i / 9) for i in range(10)]
    for x, a, b, _, along in lay.C_LYING:
        out += [(e, x) if along else (x, e) for e in (a - 14, b + 14)]
    for x, y, rz, _ in lay.C_TRANSISTORS:
        out += [(x + s * 27, y) if rz % 180 == 0 else (x, y + s * 27) for s in (-1, 0, 1)]
    x, y, *_ = lay.C_CRYSTAL
    return out + [(545, y - 28), (545, y + 28)]


def strew(s, holes, col, width, seed, avoid, area):
    """Short tracks from a pad to a free via, the way they leave the chips; their exact ways are approximate."""
    d = random.Random(seed)
    for x, y in holes:
        if d.random() < 0.5:
            continue
        dx, ln = d.choice((-22, -14, 0, 14, 22)), d.uniform(34, 120) * d.choice((-1, 1))
        a = (x + dx, y + math.copysign(abs(dx) + 12, ln))
        b = (a[0], y + ln)
        if not (area[0] < b[0] < area[2] and area[1] < b[1] < area[3]) or any(
            q[0] - 10 < b[0] < q[2] + 10 and q[1] - 10 < b[1] < q[3] + 10 for q in avoid
        ):
            continue
        s.line([(x, y), (x, y + math.copysign(8, ln)), a, b], width, col)
        if d.random() < 0.7:
            s.hole(*b, 8.5)


def cap_mark(s, x, y, k=1.0, under=True):
    """The scholar's cap with the letters in it, as printed on the boards."""
    s.poly(
        [
            (x - 62 * k, y),
            (x, y - 24 * k),
            (x + 62 * k, y - 4 * k),
            (x + 24 * k, y + 14 * k),
            (x + 22 * k, y + 30 * k),
            (x - 24 * k, y + 32 * k),
            (x - 26 * k, y + 16 * k),
        ],
        SILK,
    )
    s.word(x, y + 6 * k, "uP", 15 * k, MASK, kind="med")
    s.line(
        [(x - 58 * k, y + 2 * k), (x - 66 * k, y + 12 * k), (x - 66 * k, y + (92 if under else 74) * k)], 5 * k, SILK
    )


def main_top(path):
    s = Plan(lay.PX, lay.PY, lay.W, lay.H, 1.25, MASK)
    for p in lay.POUR:
        s.poly(p, POUR)
    d = random.Random(3)
    body = [
        (x - (90 if w else 45), y - n * 6.4, x + (90 if w else 45), y + n * 6.4)
        for _, _, x, y, n, w, ly, *_ in lay.CHIPS
        if not ly
    ]
    for n, a, b in lay.TOP:
        for t in bundle(n, a, b):
            s.line(t, 11, SHADE)
            s.line(t, 5.2, TRACK)
            if d.random() < 0.5 and n < 12:
                s.hole(*t[d.choice((0, -1))], 8.5)
    holes = pads()
    strew(s, [p for c in lay.CHIPS if not c[5] for p in chip_pads(*c[2:7])], TRACK, 5.2, 5, body, (0, 60, 1690, 2130))
    s.line([(1600, 100), (1600, 40), (640, 40)], 30, POUR)
    for q in lay.CHIPS:  # end marks round the chips
        x, y, n, w, ly = q[2:7]
        a, b = n / 4 * 25.4 + 14, (76 if w else 38) + 14
        if ly:
            s.box(x - a, y - b, x + a, y + b, None, SILK, 3.2)
        else:
            s.line([(x - b, y - a), (x + b, y - a)], 3.2, SILK)
        if q[1] and not ly:
            s.word(x + 12, y - a - 15, q[1], 15)
    for x0, y0, x1, y1 in (
        (-12, 1760, 54, 2184),
        (58, 1050, 109, 1258),
        (58, 1412, 109, 1622),
        (60, 60, 160, 724),
        (230, 60, 388, 165),
        (1662, 900, 1688, 1155),
        (1086, 306, 1150, 350),
        (1545, 1916, 1656, 2055),
        (158, 1862, 444, 1960),
    ):
        s.box(x0, y0, x1, y1, None, SILK, 3.6)
    for x, y in lay.BEADS:
        s.word(x + 34, y - 30, "+", 15)
    for x, y, flat in lay.OVALS:
        s.oval(x, y, *((24, 13) if flat else (13, 29)), SILK)
        for q in (-1, 1):
            s.hole(x + q * 11 * flat, y + q * 12 * (1 - flat), 6)
    for x, y in lay.POINTS:
        s.oval(x, y, 14, 14, SILK, 3)
        s.hole(x, y, 7)
    for x0, y0, x1, y1, _ in lay.AXIAL:
        s.line([(x0, y0), (x1, y1)], 3, SILK)
    for t, x, y, h, turn in lay.SILK:
        s.word(x, y, t, h, SILK, turn, spread=1.0, kind="bold")
    cap_mark(s, 952, 551)
    try:  # the Chinese name, "little professor"; the last two signs are blotted in the photo
        f = art.ImageFont.truetype(f"{os.environ.get('HQ_FONTS', '')}/NotoSansJP.ttf", round(27 * s.k))
        f.set_variation_by_axes([700])
    except OSError:
        f = None
    for i, sign in enumerate("\u5c0f\u6559\u6388" if f else ""):
        s.d.text(((904 + i * 46 - s.x0) * s.k, (597 - s.y0) * s.k), sign, font=f, fill=SILK, anchor="mm")
    for x, y in ((835, 2230), (905, 2230), (787, 2182), (787, 2237), (698, 2243)):
        s.dot(x, y, 15, (142, 146, 140))
    s.box(905, 2212, 942, 2248, (142, 146, 140))
    for x, y in holes:
        s.hole(x, y)
    for x, y in [*lay.SCREWS, *((lay.px(a), lay.py(b)) for a, b in lay.SPACERS), lay.CARD_POST]:
        s.dot(x, y, 34, PAD)
        s.dot(x, y, 16, HOLE)
    s.save(path)


def plain_under(places, holes, bg, k, r):
    s = Plan(*places, k, bg)
    d = random.Random(9)
    for x, y in holes:
        q = d.uniform(-8, 8)
        s.dot(x, y, r, tuple(round(c + q) for c in PAD))
        s.dot(x - 2, y - 3, r * 0.6, PAD_HI)
    return s.picture()


def card_top():
    s = Plan(lay.CX0, lay.CY0, lay.CX1 - lay.CX0, lay.CY1 - lay.CY0, 1.4, CARD)
    for p in lay.C_POUR:
        s.poly(p, CARD_POUR)
    for n, a, b in lay.C_TOP:
        for t in bundle(n, a, b):
            s.line(t, 5, CARD_TRACK)
            s.hole(*t[-1], 8)
    strew(s, card_pads(), CARD_TRACK, 5, 8, (), (400, 910, 1700, 1385))
    for x0, y0, x1, y1, _ in lay.C_AXIAL:
        s.line([(x0, y0), (x1, y1)], 3, SILK)
    for x, y, n, _ in lay.C_CHIPS:
        a = n / 4 * 26.7 + 10
        s.box(x - 50, y - a, x + 50, y + a, None, SILK, 3)
    x, a, b = lay.C_ROW
    s.box(x - 16, a - 14, x + 15, b + 14, None, SILK, 3.6)
    s.box(507, 1016, 533, 1102, None, SILK, 3.2)
    s.box(484, 1302, 508, 1386, None, SILK, 3.2)
    s.box(823, 1345, 902, 1362, None, SILK, 3.2)
    s.box(1204, 1226, 1284, 1248, None, SILK, 3.2)
    s.box(1372, 1246, 1398, 1318, None, SILK, 3.2)
    s.box(1446, 1192, 1527, 1218, None, SILK, 3.2)
    for x, y in lay.C_POTS:
        s.oval(x, y, 54, 54, SILK)
        s.line([(x - 78, y), (x - 30, y)], 3.2, SILK)
    s.oval(617, 1218, 58, 58, SILK)
    s.line([(565, 1218), (600, 1218)], 3.2, SILK)
    for t, x, y, h, turn in lay.C_SILK:
        s.word(x, y, t, h, SILK, turn, spread=1.0, kind="bold")
    x, y = 1320, 1112  # the date in seven-segment figures, etched
    for i, fig in enumerate(("abcdefg", "adefg", "abcdef", "abcdefg")):
        cx = x + (i - 1.5) * 34
        seg = {
            "a": ((-7, -14), (7, -14)),
            "b": ((8, -13), (8, -2)),
            "c": ((8, 2), (8, 13)),
            "d": ((-7, 14), (7, 14)),
            "e": ((-8, 2), (-8, 13)),
            "f": ((-8, -13), (-8, -2)),
            "g": ((-7, 0), (7, 0)),
        }
        for q in fig:
            (a, b), (c, e) = seg[q]
            s.line([(cx + a, y + b), (cx + c, y + e)], 2.4, CARD_POUR)
    for x, y in card_pads():
        s.hole(x, y, 10)
    x, y, r = lay.C_HOLE
    s.dot(x, y, r + 8, CARD_POUR)
    s.dot(413, 1135, 36, CARD_POUR)
    return s.picture()


def kb_plan(k, bg):
    """Keyboard's board; frame: 10 px a mm from its rear left corner."""
    s = Plan(0, 0, 1722, 854, k, bg)
    return s, lambda x, y: ((x + 86.1) * 10, (93.6 - y) * 10)


def kb_top():
    s, P = kb_plan(1.1, KEYB)
    line = lambda w, *q: s.line([P(*p) for p in q], w, KEYB_TRACK)  # noqa: E731
    s.box(*P(-86.1, 88), *P(-49, 74), (14, 94, 56))
    line(4, (-49, 93.4), (-49, 74))
    for i, y in enumerate((86.2, 84.8, 83.4, 82.0)):  # tracks sweep up to the logo and on to the right
        line(
            5,
            (-79, y - 3.4),
            (-44, y - 3.4),
            (-34, y),
            (8, y + (0.8 if i < 2 else 0)),
            (14, y - 1.0),
            (74, y - 1.0),
            (76, y - 3),
        )
    line(24, (-77, 82.6), (-46, 82.6), (-42, 84.0))
    for x in (-22, -12.6, -33.6):
        line(20, (x, 87 if x > -30 else 83.4), (x, 74))
        s.dot(*P(x, 86.5 if x > -30 else 83), 8, (150, 176, 120))
    for a in (
        ((-73, 21), (-70, 15.0), (-53, 15.0)),
        ((-68, 17), (-33.6, 17)),
        ((-29.6, 16.6), (-28, 12.6), (-11.6, 12.6)),
        ((-55, 18.4), (-24, 18.4), (-22, 14.2), (-13.8, 14.2)),
    ):
        line(8, *a)
        for q in (a[0], a[-1]):
            s.hole(*P(*q), 9, (186, 150, 86))
    for q in ((-79, 82.8), (-81, 79.6), (-9.6, 81.8), (-26, 80.6), (4, 80.8)):
        s.hole(*P(*q), 9, (186, 150, 86))
    x, y = P(-17.6, 89.4)
    s.poly(
        [
            (x - 48, y),
            (x, y - 26),
            (x + 50, y - 24),
            (x + 26, y + 6),
            (x + 24, y + 26),
            (x - 14, y + 30),
            (x - 22, y + 6),
        ],
        SILK,
    )
    s.word(x + 4, y, "uP", 15, KEYB, kind="med")
    s.line([(x - 46, y), (x - 50, y + 60)], 4.5, SILK)
    s.word(*P(8.6, 91.0), "MPF-II KEY BOARD", 17, SILK, spread=3.2, kind="med")
    s.word(*P(4.2, 87.4), "PB8200320-4", 17, SILK, spread=3.2, kind="med")
    kb_holes(s, P)
    return s.picture()


def kb_holes(s, P):
    for x, y in lay.SPACERS:
        s.dot(*P(x, y), 30, (20, 116, 66))
    x, a, b, n = lay.KEY_ROW
    for i in range(n):
        s.hole(*P(x, a + (b - a) * i / (n - 1)), 9)


def kb_under():
    """Solder side: long tracks along the depth of the board, each with a few gilt pads; as seen from above."""
    s, P = kb_plan(0.6, (16, 118, 72))
    d = random.Random(17)
    gold = (196, 164, 104)
    for i in range(30):
        x = -78 + i * 5.45 + d.uniform(-1, 1)
        a, b = d.uniform(17, 32), d.uniform(46, 78)
        m, off = (a + b) / 2, d.choice((0, 0, 1.6, -1.6))
        s.line([P(x, a), P(x, m), P(x + off, m + abs(off)), P(x + off, b)], 6, (72, 124, 62))
        for q in (a, a + (m - a) * d.uniform(0.3, 0.9)):
            s.hole(*P(x, q), 11, gold)
        for q in (b, m + (b - m) * d.uniform(0.4, 0.8)):
            s.hole(*P(x + off, q), 11, gold)
    for i in range(6):
        s.line([P(-81 + i * 1.7, 24 + 3 * i), P(-81 + i * 1.7, 70 + 2.4 * i)], 5, (72, 124, 62))
        s.hole(*P(-81 + i * 1.7, 70 + 2.4 * i), 11, gold)
    kb_holes(s, P)
    return s.picture()


def small_sheets(path):
    """Everything but the main board's upper side on one sheet: {name: rect}."""
    at = art.Atlas(2048, 3168, bg=(20, 60, 44, 255), pad=6)
    under = plain_under((lay.PX, lay.PY, lay.W, lay.H), pads(), (18, 84, 56), 0.6, 13)
    card = plain_under((lay.CX0, lay.CY0, lay.CX1 - lay.CX0, lay.CY1 - lay.CY0), card_pads(), (22, 94, 58), 0.7, 13)
    pics = [
        ("kbtop", kb_top()),
        ("cardtop", card_top()),
        ("under", under),
        ("cardunder", card),
        ("kbunder", kb_under()),
    ]
    out = {n: at.add(p.convert("RGBA")) for n, p in pics[:4]}
    u = pics[4][1].resize((948, 470), art.Image.LANCZOS)  # stands below the card's, beside the main board's
    x, y = round(out["cardunder"][0] * 2048), round((1 - out["cardunder"][1]) * 3168) + 12
    at.im.paste(u, (x, y))
    out["kbunder"] = (x / 2048, 1 - (y + u.height) / 3168, (x + u.width) / 2048, 1 - y / 3168)
    at.im.convert("RGB").save(path)
    return out


def artwork(a):
    main_top(f"{a}/mpf2_board.png")
    sheets = small_sheets(f"{a}/mpf2_cards.png")
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    hexa = drawing(12, 13, (20, 92, 56), 12)
    hexagon(hexa, 6, 6.5, 12, SILK, (20, 92, 56))
    pics = {"canlid": can_lid(), "speaker": speaker_face(), "koyo": koyo(), "qa": qa(), "l_can": sleeve(("10uF", "35V")), "l_can22": sleeve(("22uF", "16V")),
            "xtal": label(13, 11, ("14.25045", "NEC"), COLOURS["crystalgrey"], (70, 66, 62), 1.7), "steel": tin(300, 60, 8, (176, 174, 166))}  # fmt: skip
    for c in lay.CHIPS:
        lines = c[8]
        if c[0] == "ic_rom":
            pics["f_" + "|".join(lines)] = eprom_face(lines)
        elif c[0] == "ram":
            pics["f_" + "|".join(lines)] = ram_face(lines)
        else:
            pics["f_" + "|".join(lines)] = chip_face(
                13.2 if c[5] else 5.6,
                c[4] / 2 * 2.54 + 0.3,
                lines,
                c[5],
                "ceramic" if c[0] == "ic_hal" else "chip",
                (206, 200, 194) if c[0] == "ic_hal" else (150, 152, 156),
            )
    for c in lay.C_CHIPS:
        pics["f_" + "|".join(c[3])] = chip_face(5.6, c[2] / 2 * 2.54 + 0.3, c[3])
    pics["sip"] = label(18, 3, ("M11-1-R 1KJ",), COLOURS["sip"], (232, 196, 192), 1.7)
    pics["sullins"] = label(60, 3.4, ("3775W-1A   SULLINS   EAC25DCAN",), COLOURS["slate"], (150, 150, 168), 1.9, 12)
    for look in {q[4] for q in [*lay.AXIAL, *lay.BIG_AXIAL, *lay.C_AXIAL]}:
        pics["a_" + look] = strip(look)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/mpf2_inside.png")
    return {"in_uv": uv, "in": rects, "sheets": sheets}
