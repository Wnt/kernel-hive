"""Printed matter inside the CBM 8032: both faces of the main board and of the monitor board, chip faces, labels, patches.
Everything is drawn from cbm8032_layout.py; photographs only told where things are (cbm8032.sources.md, "Inside")."""

import math
import random

import art
import bits
from c64_art import face
from machines import cbm8032_layout as lay
from machines.pet2001_inart import PPM, chip, ground, lines, sleeve, strip

FONT = "BarlowSemi-Medium.ttf"
K = 8.0  # pixels a millimetre on the main board
BX0, BX1, BY0, BY1 = -66.0, 194.0, 79.0, 479.0  # what the board pictures cover
MASK, LINE, POUR, TIN = (38, 82, 70), (74, 130, 112), (62, 122, 104), (198, 204, 196)
COLOURS = {
    "teal": (28, 142, 152), "elec": (176, 164, 152), "orange": (226, 88, 30), "orange2": (206, 134, 58), "yellow": (206, 178, 92), "greybead": (92, 88, 90),
    "sheet": (24, 24, 27), "sheet2": (34, 34, 38), "nylon": (222, 218, 200), "orangeconn": (224, 98, 26), "whiteconn": (226, 218, 204), "tan": (190, 152, 112),
    "bluecer": (92, 104, 150), "can": (176, 174, 172), "brassring": (178, 132, 78), "sounder": (96, 92, 96), "copper": (150, 76, 40), "steel2": (150, 148, 144),
    "core": (58, 52, 48), "wrap": (126, 124, 122), "paper": (214, 178, 140), "caplid": (200, 194, 186), "blackcan": (28, 32, 52), "ruby": (170, 40, 44),
    "aqua": (52, 54, 58), "band": (150, 152, 152), "yoke": (54, 56, 60), "flyback": (36, 38, 42), "ferrite": (62, 60, 62), "film": (156, 62, 34), "green2": (44, 110, 70),
    "sleeve": (26, 26, 29), "socket6": (214, 206, 186), "phenred": (142, 50, 38), "cement": (222, 218, 206), "trim": (54, 90, 160), "bobbin": (220, 206, 176),
    "clay": (196, 158, 110), "nylonblack": (32, 32, 34),
}  # fmt: skip


class Copper:
    """One face of a board; millimetres in, pixels out."""

    def __init__(self, box, k, base, line, seed):
        self.box, self.k, self.line, self.r = box, k, line, random.Random(seed)
        self.im = ground((round((box[1] - box[0]) * k), round((box[3] - box[2]) * k)), base, seed)
        self.d = art.ImageDraw.Draw(self.im)

    def at(self, x, y):
        return (x - self.box[0]) * self.k, (self.box[3] - y) * self.k

    def path(self, pts, w=0.36, c=None):
        self.d.line([self.at(*p) for p in pts], fill=c or self.line, width=max(1, round(w * self.k)), joint="curve")

    def rect(self, x0, y0, x1, y1, c=POUR):
        self.d.rectangle((*self.at(x0, y1), *self.at(x1, y0)), fill=c)

    def dot(self, x, y, r=0.8, c=TIN):
        (u, v), q = self.at(x, y), r * self.k
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=self.line)
        q *= 0.74
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=c)

    def say(self, x, y, s, mm, ink, turn=0, mirror=False):
        """Text `mm` high with its middle at (x, y), turned anticlockwise."""
        f = face(FONT, mm * self.k * 1.4)
        a, b, c, d = f.getbbox(s)
        t = art.Image.new("L", (c - a + 4, d - b + 4), 0)
        art.ImageDraw.Draw(t).text((2 - a, 2 - b), s, font=f, fill=255)
        t = t.transpose(art.Image.FLIP_LEFT_RIGHT) if mirror else t
        t = t.rotate(turn, expand=True) if turn else t
        u, v = self.at(x, y)
        self.im.paste(ink, (round(u - t.width / 2), round(v - t.height / 2)), t)


INK = (214, 224, 212)


def rows():
    """[(first pin x, front row y, pins, pitch)] of all chips and sockets."""
    out = [(x, y, n, w) for _, _, x, y, n, w in lay.CHIPS] + [(x, y, n, w) for _, x, y, n, w in lay.LOGIC]
    x, y, n = lay.CPU
    return [*out, (x, y, n, 15.24), *((x, y, n, 15.24) for x, y, n in lay.SOCKETS)]


def small_pads(c):
    for kind, x, y, t in lay.AXIAL:
        h = 11 if kind.startswith("elecbig") else 8.6 if kind in ("elec", "orange") else 6.4 if kind != "bead" else 5.4
        for s in (-h, h):
            c.dot(x + s * (1 - t), y + s * t, 0.95)
    for x0, y0, x1, y1 in lay.JUMPERS:
        c.dot(x0, y0, 0.8)
        c.dot(x1, y1, 0.8)
    for (x, y, n), p, turned in ((lay.KEYS, 2.54, 0), (lay.VIDEO, 2.54, 0), (lay.POWER, 3.96, 1)):
        for i in range(n):
            d = (i - (n - 1) / 2) * p
            c.dot(x + d * (1 - turned), y + d * turned, 0.95 if p < 3 else 1.5)
    for x, y, n in lay.HEADERS:
        for i in range(n):
            for s in (-1.27, 1.27):
                c.dot(x + s, y + (i - (n - 1) / 2) * 2.54, 0.85)
    for x, y in lay.SCREWS:
        c.dot(x, y, 4.4)
    for x, y in lay.HOLES:
        c.dot(x, y, 2.4, (8, 10, 10))
    for x, y, *_ in (lay.BIGCAN, lay.SMALLCAN):
        for s in (-1, 1):
            c.dot(x + s * 4, y, 1.4)


def fingers(c):
    for x0, x1, first, n, _ in lay.TONGUES:
        for i in range(n):
            x = first - 3.96 * i
            c.rect(x - 1.3, lay.Y1 - 1, x + 1.3, BY1, (188, 182, 160))
            c.path([(x, lay.Y1), (x, lay.Y1 - 6 - (i % 3) * 2)], 0.8)
    x0, y0, y1, _ = lay.TAPE
    for i in range(6):
        y = y0 + 1.6 + i * 3.96
        c.rect(x0 - 1, y - 1.3, BX1, y + 1.3, (188, 182, 160))
        c.path([(x0, y), (x0 - 5, y)], 0.7)


def top_side(path):
    c = Copper((BX0, BX1, BY0, BY1), K, MASK, LINE, 8032)
    r = c.r
    # ground along the front, the right side and the rear; the planes of the power corner
    c.rect(lay.X0, lay.Y0, lay.X1, 90)
    c.rect(185.2, lay.Y0, lay.X1, 372)
    c.rect(152, 82, lay.X1, 126)
    c.rect(lay.X0, 90, -47, 219)
    c.rect(-46, 189, -26, 219)
    c.rect(-46, 92, -31, 112, (30, 76, 62))
    c.rect(14, 82, 40.5, 91)
    c.rect(-60, 118, -46, 134, (30, 76, 62))
    for y0, y1 in ((139, 162), (166, 187)):
        c.rect(-46, y0, -31.5, y1, (30, 76, 62))
    # the tracks between the columns run from front to rear, stepping sideways together
    for x0, n, y0, y1 in (
        (4.5, 9, 95, 425),
        (74, 11, 100, 300),
        (74, 13, 305, 455),
        (129.5, 5, 95, 440),
        (163, 4, 170, 292),
        (171.5, 9, 170, 366),
        (46.5, 6, 95, 250),
        (125, 4, 130, 175),
    ):
        steps = sorted((r.uniform(y0 + 20, y1 - 20), r.choice((-1.6, 1.6))) for _ in range(3))
        for i in range(n):
            a, b, x = y0 + r.uniform(0, 70), y1 - r.uniform(0, 90), x0 + i * 1.2
            pts = [(x, a)]
            for s, h in steps:
                if a < s + i * 0.5 < b - 2:
                    pts += [(x, s + i * 0.5), (x + h, s + i * 0.5 + 1.6)]
                    x += h
            c.path([*pts, (x, b)])
            c.dot(*pts[0], 0.66)
            c.dot(x, b, 0.66)
    chips = rows()
    for x, y, n, w in chips:
        # every pin of the rear row looks for the front row of the next chip in its column
        up = min(
            (q for q in chips if abs(q[0] - x) < 1 and y + w < q[1] < y + w + 14), key=lambda q: q[1], default=None
        )
        for i in range(n // 2):
            u = x + i * lay.P
            if up and i < up[2] // 2:
                g, j = up[1] - y - w, r.choice((0, 1.27, 1.27, -1.27))
                c.path(
                    [
                        (u, y + w),
                        (u, y + w + g * 0.3),
                        (u + j, y + w + g * 0.3 + abs(j)),
                        (u + j, up[1] - 1.2),
                        (u, up[1]),
                    ]
                    if j
                    else [(u, y + w), (u, up[1])],
                    0.32,
                )
            else:
                ln, j = r.uniform(2, 4), r.choice((-1.2, 1.2))
                c.path([(u, y + w), (u, y + w + ln), (u + j, y + w + ln + 1.2)], 0.32)
                c.path([(u, y), (u, y - ln), (u + j, y - ln - 1.2)], 0.32)
                if r.random() < 0.4:
                    c.dot(u + j, y - ln - 1.2, 0.6)
    free = lambda a, b: all(not (x - 3 < a < x + n * 1.27 + 1 and y - 2 < b < y + w + 2) for x, y, n, w in chips)  # noqa: E731
    for _ in range(520):
        a, b = r.uniform(-24, 184), r.uniform(94, 455)
        if free(a, b):
            c.dot(a, b, 0.62)
    for x, y, n, w in chips:
        for i in range(n // 2):
            c.dot(x + i * lay.P, y, 0.86)
            c.dot(x + i * lay.P, y + w, 0.86)
    small_pads(c)
    fingers(c)
    for x, y in ((lay.TO3[0][0], lay.TO3[0][1]), (lay.TO3[1][0], lay.TO3[1][1])):
        c.dot(x, y, 8, LINE)
    prints(c)
    c.im.save(path)


def box(c, x0, y0, x1, y1, w=2):
    c.d.rectangle((*c.at(x0, y1), *c.at(x1, y0)), outline=INK, width=w)


def prints(c):
    """White print: numbers of the chips beside them, turned as on the real board, frames of the connectors."""
    say = c.say
    for col, x, side, w in (
        ("UA", lay.UA, 21.8, 0),
        ("UB", lay.UB, -4.2, 0),
        ("UC", lay.UC, -4.2, 0),
        ("UD", lay.UD, -4.2, 0),
        ("UE", lay.UE, -4.2, 0),
    ):
        ys = sorted({(y, p) for u, y, n, p in rows() if abs(u - x) < 1})
        for i, (y, p) in enumerate(ys):
            say(x + side + w, y + p / 2, f"{col}{i + 1 if col != 'UA' else i + 2}", 1.7, INK, 90)
            v = y + p / 2  # bracket round the notch
            c.path([(x - 2.6, v - 3), (x - 3.0, v - 3), (x - 3.0, v + 3), (x - 2.6, v + 3)], 0.22, INK)
    for i, (kind, x, y, t) in enumerate(lay.AXIAL):
        n = (
            "C"
            if kind in ("teal", "yellow", "elec", "orange")
            else "FB"
            if kind == "bead"
            else "CR"
            if kind == "diode"
            else "R"
        ) + str(i % 97 + 1)
        say(*((x + 8.4, y) if not t else (x + 2.8, y - 6)), n, 1.25, INK, 90)
    for x, y, n in lay.HEADERS:
        box(c, x - 3.6, y - n * 1.27 - 1, x + 3.6, y + n * 1.27 + 1)
    for s, x, y in (
        ("J9", 160.5, 397),
        ("J4", 176.4, 328),
        ("J7", -28, 92),
        ("J8", -44.4, 184),
        ("J10", -28.4, 212),
        ("+", -30, 137),
        ("E1", 163, 121),
        ("TP7", 146, 300.6),
        ("CR4", -31, 178),
        ("CR2", -31, 152),
    ):
        say(x, y, s, 1.8, INK, 0 if s in "+E1TP7" else 90)
    for i in range(20):
        say(lay.KEYS[0] + (i - 9.5) * 2.54, 267.6, "ABCDEFHJKLMN1234567890"[i], 1.3, INK)
    say(180.4, 212, "UNIVERSAL DYNAMIC PET", 1.9, LINE, 90)
    say(183.2, 209, "ASSY NO 8032089", 1.9, LINE, 90)
    say(-29.4, 306, "MADE IN HONG KONG", 2.0, LINE, 90)
    c.path([(181, 170), (183, 174), (181, 178), (179, 174), (181, 170)], 0.24)


def solder_side(path):
    """The back, drawn as if seen through the board. Its tracks are an ESTIMATE: no photograph shows it."""
    c = Copper((BX0, BX1, BY0, BY1), 5.0, (34, 92, 74), (62, 130, 106), 27)
    r = c.r
    c.rect(lay.X0, lay.Y0, lay.X1, 90, (70, 138, 114))
    for x, y, n, w in rows():
        for i in range(n // 2):
            u = x + i * lay.P
            for v in (y, y + w):
                if r.random() < 0.55:
                    a = r.uniform(4, 26) * r.choice((-1, 1))
                    c.path([(u, v), (u + r.choice((-1.2, 1.2)), v + 1.2), (u + a, v + 1.2)], 0.45)
    for y in range(100, 440, 34):
        c.path([(-24, y), (182, y)], 1.8)
    for x, y, n, w in rows():
        for i in range(n // 2):
            c.dot(x + i * lay.P, y, 1.05)
            c.dot(x + i * lay.P, y + w, 1.05)
    small_pads(c)
    fingers(c)
    c.im.save(path)


# --- monitor board -------------------------------------------------------------------

MK = 5.0


def monitor_board(top):
    """Drawing 321449 redrawn: numbers and outlines in white. Tracks are an ESTIMATE."""
    x0, y0 = lay.MCX - lay.MW / 2, lay.MY0
    bx = (x0, x0 + lay.MW, y0, y0 + lay.MH)
    c = Copper(bx, MK, (28, 84, 48) if not top else (34, 78, 52), (48, 116, 68) if not top else (40, 90, 60), 12 + top)
    r = c.r
    for _ in range(150):
        x, y, pts = r.uniform(bx[0] + 6, bx[1] - 6), r.uniform(bx[2] + 6, bx[3] - 6), []
        for i in range(r.randrange(2, 4)):
            pts.append((x, y))
            x, y = (x + r.uniform(-26, 26), y) if i % 2 else (x, y + r.uniform(-16, 16))
            x, y = min(bx[1] - 4, max(bx[0] + 4, x)), min(bx[3] - 4, max(bx[2] + 4, y))
        c.path([*pts, (x, y)], r.choice((0.8, 1.2, 2.0)))
    m, s = lay.mon, lay.MPX

    def name(u, v, t, turn=180):
        c.say(*m(u, v), t, 1.75, INK, turn, not top)

    for n, u, v, sp, t, _ in lay.MONLIE:
        x, y = m(u, v)
        h = sp * s / 2
        for q in (-1, 1):
            c.dot(x + q * h * (1 - t), y + q * h * t, 0.95)
        box(
            c,
            x - (h * 0.55 if not t else 1.2),
            y - (h * 0.55 if t else 1.2),
            x + (h * 0.55 if not t else 1.2),
            y + (h * 0.55 if t else 1.2),
            1,
        )
        name(u, v + (18 if not t else 0), n)
    for n, u, v, dia, _ in lay.MONCAN:
        x, y = m(u, v)
        a, b = c.at(x, y)
        q = dia * s / 2 * MK
        c.d.ellipse((a - q, b - q, a + q, b + q), outline=INK, width=1)
        for e in (-1, 1):
            c.dot(x + e * min(2.5, dia * s * 0.24), y, 1.0)
        name(u, v + 16, n)
    for n, u, v, ln, _, t in lay.MONFILM:
        x, y = m(u, v)
        for e in (-1, 1):
            c.dot(x + e * ln * s * 0.36 * (1 - t), y + e * ln * s * 0.36 * t, 1.0)
        name(u, v, n, 180 if not t else 90)
    for n, u, v in lay.MONQ:
        x, y = m(u, v)
        for a, b in ((-2.5, 1.5), (2.5, 1.5), (0, -2.2)):
            c.dot(x + a, y + b, 1.0)
        c.path([(x - 1.8, y), (x + 1.8, y)], 0.7, INK)
        name(u + 34, v - 8, n)
    for u, v in lay.MONPLUG:
        for i in (-1, 0, 1):
            c.dot(*m(u + i * 23.4, v), 1.2)
        box(c, *m(u + 38, v - 18), *m(u - 38, v + 18), 1)
    for u in lay.MONPINS:
        c.dot(*m(u, 942), 1.3)
    for i in range(9):
        a = 0.35 + i * 0.6
        c.dot(*m(1580 + 74 * math.cos(a), 730 - 74 * math.sin(a)), 1.4)
    for u, v in lay.MONSCREW:
        c.dot(*m(u, v), 3.4)
    for n, u, v in (
        ("T721", 1580, 730),
        ("T711", 1290, 300),
        ("L724", 1435, 465),
        ("L723", 1388, 690),
        ("IC901", 455, 485),
        ("R622", 712, 620),
        ("R612", 712, 697),
        ("R255", 1141, 872),
        ("R253", 1250, 872),
        ("Q721", 1688, 440),
        ("R902", 556, 270),
        ("R901", 538, 344),
        ("D901", 456, 832),
    ):
        name(u, v, n)
    return c.im


# --- small faces ---------------------------------------------------------------------------


def shield():
    """Lid of the oscillator can: tinned sheet, speckled grey."""
    r = random.Random(4)
    im = art.Image.effect_noise((280, 260), 46).convert("L")
    a, b = (art.Image.new("RGB", im.size, q) for q in ((150, 146, 146), (206, 200, 196)))
    im = art.Image.composite(b, a, im)
    d = art.ImageDraw.Draw(im)
    for _ in range(12):
        x, y = r.uniform(0, 280), r.uniform(0, 260)
        d.line((x, y, x + r.uniform(-30, 30), y + r.uniform(-20, 20)), fill=(140, 136, 136), width=1)
    return im


def faces(put):
    black, pale, faint = bits.PATCHES["chip"], (190, 188, 184), (150, 146, 144)
    wide, small = 13.24, 5.62
    ln = lambda n: n / 2 * 2.54 + 0.3  # noqa: E731
    put("cpu", chip(wide, ln(40), ("mos", "MPS 6502", "3182"), black, faint, 1.7))
    put("via", chip(wide, ln(40), ("mos", "MPS 6522", "0382"), black, pale, 1.9))
    put("pia", chip(wide, ln(40), ("mos", "MPS 6520", "3882"), black, pale, 1.9))
    put("crtc", chip(wide, ln(40), ("mos", "MPS 6545-1", "3782"), black, faint, 1.8))
    put("chargen", chip(wide, ln(24), ("mos", "901447-10", "3782"), black, pale, 2.0))
    for i, s in enumerate(("901465-22", "901474-03", "901465-21", "901465-20", "901465-23")):
        put(f"rom{i}", chip(wide, ln(24), ("mos", s, ("0183", "4481", "4982", "5282", "4982")[i]), black, pale, 2.1))
    put("ram", chip(small, ln(16), ("ITT 8240", "4116 3N"), black, pale, 1.45))
    put("vram", chip(small, ln(18), ("8243", "MM2114N-3"), black, faint, 1.35))
    put("ls154", chip(wide, ln(24), ("MALAYSIA 8109A", "SN74154N"), black, pale, 1.7))
    blue = COLOURS["bluecer"]
    put("ls244", chip(small, ln(20), ("SN74LS244N", "8242"), blue, (196, 204, 226), 1.45))
    for n, p in (("LS373", 20), ("LS145", 16), ("LS157", 16), ("LS138", 16), ("LS74", 14), ("LS08", 14), ("S74", 14), ("LS17", 14), ("LS00", 14), ("LS10", 14),
                 ("LS393", 14), ("S04", 14), ("LS02", 14), ("LS25", 14)):  # fmt: skip
        put(
            n.lower(),
            chip(
                small,
                ln(p),
                (f"{'HD' if n[0] == 'L' else 'DM'}74{n}{'P' if n[0] == 'L' else 'N'}", "8231"),
                black,
                faint,
                1.3,
            ),
        )
    put("mc", chip(small, ln(16), ("MC3446P", "8222"), black, faint, 1.3))
    for p in (8, 14, 16):
        put(f"a{p}", chip(small, ln(p), (), black, faint, 1.3))
    tan = (206, 162, 116)
    brown, blk, red, orange, yellow = (92, 52, 30), (24, 22, 22), (160, 44, 32), (206, 104, 36), (222, 186, 50)
    for i, s in enumerate(((red, red, red), (brown, blk, red), (yellow, (110, 60, 130), red), (orange, orange, brown))):
        put(
            f"res{i}",
            strip(
                tan, [(0.2 + j * 0.15, 0.28 + j * 0.15, q) for j, q in enumerate(s)] + [(0.74, 0.82, (186, 146, 62))]
            ),
        )
    put("yellowres", strip(COLOURS["yellow"], [(0.24, 0.32, brown), (0.42, 0.5, blk), (0.6, 0.68, brown)]))
    put("diode", strip((30, 30, 32), [(0.72, 0.84, (190, 190, 188))]))
    put(
        "elec",
        strip(
            COLOURS["elec"], [(0.06, 0.1, (120, 110, 104)), (0.86, 0.9, (120, 110, 104)), (0.3, 0.62, (150, 138, 128))]
        ),
    )


def artwork(a):
    top_side(f"{a}/cbm_board.png")
    solder_side(f"{a}/cbm_solder.png")
    at = art.Atlas(2048, 2560, bg=(40, 40, 42, 255), pad=5)
    uv, rects, pics = {}, {}, {}
    put = pics.__setitem__
    put("mon_top", monitor_board(1))
    put("mon_back", monitor_board(0).transpose(art.Image.FLIP_LEFT_RIGHT))
    faces(put)
    put("shield", shield())
    rows_ = [
        ("MEPCO/ELECTRA", 0.22, 4.2),
        ("3186 BD233U015AMA1", 0.28, 4.2),
        ("23000 UF - 10 + 75%", 0.34, 4.2),
        ("15 VDC  18 SURGE", 0.40, 4.2),
        ("85C MAX AMBIENT", 0.46, 4.2),
    ]
    put("mepco", sleeve(96, 110, rows_, (186, 180, 174), (52, 50, 54), 5))
    dark = (40, 40, 44)  # as Commodore's drawing 8032051: read from the rear
    put("translabel", lines(62, 36, [*((n, 0.13 + i * 0.25, 0.15, 5, dark) for i, n in enumerate("4678")), ("320902-02", 0.5, 0.5, 5, (60, 60, 64)),
                                     *((n, 0.13 + i * 0.25, 0.86, 5, dark) for i, n in enumerate(("5", "9", "10", "11")))], (206, 208, 210), 7))  # fmt: skip
    put(
        "7805",
        lines(
            24,
            12,
            [("MC7805CK", 0.5, 0.32, 3, (70, 68, 66)), ("HQ8242", 0.5, 0.7, 3, (70, 68, 66))],
            (150, 148, 144),
            9,
        ),
    )
    put(
        "7812",
        lines(
            24,
            12,
            [("MC7812CK", 0.5, 0.32, 3, (70, 68, 66)), ("HQ8242", 0.5, 0.7, 3, (70, 68, 66))],
            (150, 148, 144),
            9,
        ),
    )
    im = art.Image.new("RGB", (640, 320), COLOURS["blackcan"])  # sleeve of the big board capacitor: pale stripe twice
    d = art.ImageDraw.Draw(im)
    for y in (30, 190):
        d.rectangle((0, y, 640, y + 44), fill=(196, 202, 214))
        d.text((320, y + 22), "4700uF  25V", font=face(FONT, 40), fill=COLOURS["blackcan"], anchor="mm")
        d.text((320, y + 88), "ELNA  4700uF 25V", font=face(FONT, 40), fill=(196, 202, 214), anchor="mm")
    put("elna", im)
    im = art.Image.new("RGB", (44, 508), (30, 30, 32))  # one rail of a chip socket, 20 contacts
    for i in range(20):
        art.ImageDraw.Draw(im).rectangle(
            (12, i * 25.4 + 7, 32, i * 25.4 + 18), fill=(120, 118, 108), outline=(10, 10, 10), width=2
        )
    put("rail", im)
    im = art.Image.new("RGB", (64, 256), COLOURS["core"])  # laminations of the core
    for i in range(0, 256, 4):
        art.ImageDraw.Draw(im).line((0, i, 64, i), fill=(84, 74, 66) if i % 8 else (36, 32, 30), width=2)
    put("lamina", im)
    im = art.Image.new("RGB", (64, 128), COLOURS["copper"])
    for i in range(0, 64, 3):
        art.ImageDraw.Draw(im).line((i, 0, i, 128), fill=(190, 104, 56), width=1)
    put("winding", im)
    for name, im in sorted(pics.items(), key=lambda p: -p[1].height):
        rects[name] = (at.add(im), im.width / im.height)
    for n, q in (bits.PATCHES | COLOURS).items():
        b = at.add(art.Image.new("RGB", (18, 18), q))
        uv[n] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    at.im.convert("RGB").save(f"{a}/cbm_inside.png")
    return {"in_uv": uv, "in": rects}


if __name__ == "__main__":
    import sys

    print(PPM)
    artwork(sys.argv[1])
