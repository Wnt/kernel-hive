"""Printed matter for the inside of the DL380 Gen9: circuit boards, chip tops, modules. One opaque atlas, `dl_inside.png`, serves every
inner part. The system board is drawn from dl380g9_layout.py; labels are in dl380g9_inlabels.py. Serial numbers, bar codes with
content, addresses and dates are left out. Sources: dl380g9.sources.md, "Inside".
"""

import math
import random

from machines import dl380g9_inlabels as labels
from machines import dl380g9_layout as lay
from machines.dc5800_labels import Image, hplogo, put
from machines.dl380g9_inlabels import COLOURS, DEEP, GREEN, SILK, P, PB, canvas
from machines.ibm5160_open_art import mix, pack


class Sheet:
    """Drawing surface in millimetres of the machine: x to the right, y upwards."""

    def __init__(self, box, k, bg):
        self.x0, self.y1, self.k = box[0], box[3], k
        self.im, self.d = canvas(box[2] - box[0], box[3] - box[1], k, bg)

    def p(self, x, y):
        return ((x - self.x0) * self.k, (self.y1 - y) * self.k)

    def rect(self, x, y, a, b, fill=None, line=None, w=1):
        (x0, y0), (x1, y1) = self.p(x - a / 2, y + b / 2), self.p(x + a / 2, y - b / 2)
        self.d.rectangle((x0, y0, x1, y1), fill=fill, outline=line, width=w)

    def ring(self, x, y, r, fill=None, line=None, w=1):
        (x0, y0), (x1, y1) = self.p(x - r, y + r), self.p(x + r, y - r)
        self.d.ellipse((x0, y0, x1, y1), fill=fill, outline=line, width=w)

    def line(self, pts, ink, w=1):
        self.d.line([self.p(*q) for q in pts], fill=ink, width=w)

    def text(self, x, y, t, mm, ink=SILK, spec=P, turn=0, anchor="mm"):
        put(self.im, *self.p(x, y), t, max(6, mm * self.k), ink, spec, turn, anchor)

    def tracks(self, area, n, light, rng, bundles=()):
        """Short tracks by lot and bundles between the large parts; their courses are invented."""
        base = self.im.getpixel((1, 1))

        def run(a, b, m, gap):
            dx, dy = b[0] - a[0], b[1] - a[1]
            c = min(abs(dx), abs(dy)) * math.copysign(1, dx)
            for i in range(m):
                o = (i - m / 2) * gap
                q = [(a[0], a[1] + o), (b[0] - c + o * 0.4, a[1] + o), (b[0] + o * 0.4, b[1] + o)]
                self.line(q, mix(base, light, rng.uniform(0.35, 1)))

        for a, b, m in bundles:
            run(a, b, m, 0.9)
        x0, y0, x1, y1 = area
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            run((x, y), (x + rng.uniform(-26, 26), y + rng.uniform(-14, 14)), rng.choice((1, 1, 2, 3, 5)), 0.8)

    def vias(self, area, n, rng, ink=(110, 150, 130)):
        x0, y0, x1, y1 = area
        for _ in range(n):
            self.ring(rng.uniform(x0, x1), rng.uniform(y0, y1), 0.28, ink)

    def parts(self, parts, rng, names=0.2, bg=GREEN):
        """Small parts with their pads, some with a name beside them."""
        for x, y, a, b, c in parts:
            flat = a > b
            self.rect(x, y, a + 1, b + 1, None, mix(bg, SILK, 0.5))
            self.rect(x, y, a + 0.4 * flat, b + 0.4 * (not flat), (190, 193, 188))
            self.rect(x, y, a * (0.6 if flat else 1), b * (1 if flat else 0.6), COLOURS[c])
            if rng.random() < names:
                self.text(x, y + b / 2 + 1.1, rng.choice("CRRCQLU") + str(rng.randint(10, 999)), 1.3)


BUNDLES = (((100, 20), (40, 60), 50), ((-103, 20), (-40, 70), 50), ((60, 60), (95, 140), 40), ((-60, 85), (-110, 45), 30), ((120, 40), (145, 145), 40), ((39, 190), (38, 245), 24),
           ((20, 124), (110, 45), 30), ((-8, 265), (5, 300), 16), ((145, 170), (187, 150), 18), ((-55, 60), (55, 55), 40), ((-150, 70), (-100, 45), 24))  # fmt: skip


def through():
    """Pins that go through the board: x, y, radius."""
    out, (y0, y1) = [], lay.DIMM_Y
    for x, _ in lay.DIMMS:
        out += [(x + q, y, 0.42) for q in (-1.9, 1.9) for y in range(int(y0) + 9, int(y1) - 6, 2)]
    for x, a, b in ((-60, 76, 293), (95.5, 136, 284)):
        out += [(x + q, a + 1.6 * i, 0.42) for q in (-2.6, 2.6) for i in range(int((b - a) / 1.6))]
    for x, y, w, h, _ in lay.HEADERS:
        n, m = max(1, int(w / 2)), max(1, int(h / 2))
        out += [(x + (i - (n - 1) / 2) * 2, y + (j - (m - 1) / 2) * 2, 0.45) for i in range(n) for j in range(m)]
    for x in (*lay.FAN_PLUGS, *lay.FAN_SPARE):
        out += [(x, -139 - 2 * i, 0.6) for i in range(6)]
    for i in range(24):
        out += [(-206 + 2.4 * i, y, 0.8) for y in (124, 128)] + [(-136 + 2.4 * i, y, 0.8) for y in (124, 128)]
    for x, y in lay.CPUS:
        out += [(x + s * a, y + t * b, 1.6) for a, b in (lay.HOLES,) for s in (-1, 1) for t in (-1, 1)]
    return out


def board(back=False):
    k = 2.4 if back else 4.6
    s = Sheet(lay.BOX, k, DEEP if back else GREEN)
    rng, area = random.Random("board" + str(back)), (-213, -152, 210, 320)
    s.tracks(area, 900 if back else 1100, (42, 118, 90) if back else (40, 132, 98), rng, BUNDLES)
    s.vias(area, 1400 if back else 1200, rng)
    if back:
        for x, y in lay.CPUS:
            for i in range(44):
                for j in range(44):
                    if max(abs(i - 21.5), abs(j - 21.5)) > 8:
                        s.ring(x + (i - 21.5) * 1.05, y + (j - 21.5) * 1.05, 0.3, (170, 184, 170))
            for _ in range(50):
                a, b = rng.uniform(-8, 8), rng.uniform(-8, 8)
                s.rect(x + a, y + b, 1.4, 0.8, COLOURS["tan"])
        s.parts([q for q in lay.small(seed="under", taken=(), per=60.0)], rng, 0, DEEP)
    else:
        for x, y in lay.CPUS:
            s.rect(x, y, 80, 106, None, SILK, 2)
            s.rect(x + (12 if x < 0 else -1), 47, 14, 14, None, SILK)
            for i in range(8):
                s.rect(x + (12 if x < 0 else -1), 41.5 + 1.6 * i, 13, 0.4, SILK)
        for x0, y0, a, b in ((-28, 72, 38, 13), (62, 74, 28, 26), (-28, 113, 32, 26), (-41, 153, 18, 20), (-17, 152, 18, 20), (71, 173, 24, 22), (72, 108, 22, 22), (88, 110, 22, 22), (103, 68, 16, 14),
                             (105, 252, 14, 20), (76, 240, 24, 40), (90, 74, 14, 24)):  # fmt: skip
            s.rect(x0, y0, a, b, None, mix(GREEN, SILK, 0.7))  # tables of settings, not legible on the photos
            for i in range(int(a / 3.2)):
                for j in range(int(b / 2.6)):
                    if rng.random() < 0.72:
                        q = s.p(x0 - a / 2 + 1.4 + i * 3.2, y0 + b / 2 - 1.8 - j * 2.6)
                        s.d.line((*q, q[0] + rng.uniform(1, 2.3) * k, q[1]), fill=mix(GREEN, SILK, 0.7), width=2)
        s.parts(lay.small(), rng)
        for x, y, a, b, *_ in (*lay.CHIPS, *lay.HEADERS, *lay.WHITE):
            s.rect(x, y, a + 2.2, b + 2.2, None, SILK, 2)
        for x, y in lay.COILS:
            s.rect(x, y - 4, 9, 18, None, SILK, 1)
        for x, y, dia, _ in lay.CANS:
            s.ring(x, y, dia / 2 + 1.4, DEEP, SILK, 2)
        for x, y, w, h in lay.LABELS:
            s.rect(x, y, w, h, (232, 234, 230))
        for x, _ in lay.DIMMS:
            s.rect(x, sum(lay.DIMM_Y) / 2, 8, lay.DIMM_Y[1] - lay.DIMM_Y[0] - 8, None, mix(GREEN, SILK, 0.6))
        for x, y, t in lay.SAS:
            s.rect(x, y - 28, 19, 32, None, SILK, 2)
            s.rect(x, y - 24, 5.4, 19, (228, 230, 226))
            s.text(x, y - 24, t, 4.0, (40, 60, 52), PB, 90)
        for x, y, t, mm, turn in lay.WORDS:
            s.text(x, y, t, mm, SILK, PB, turn)
        for a in (-1, 1):
            for b in (-1, 1):
                s.rect(-2 + a * 2.4, 75 + b * 2.4, 4, 4, (226, 230, 226))
        hplogo(s.im, *s.p(-2, 65), 8 * k, SILK, GREEN)
    for x, y in (*lay.POSTS, *lay.SCREWS, *lay.CAPTIVE, lay.THUMB):
        s.ring(x, y, 5.4, (186, 192, 186), SILK, 2)
    for x, y in lay.RINGS:
        s.ring(x, y, 7, (232, 234, 230))
        s.ring(x, y, 4, (196, 120, 74))
        s.ring(x, y, 2, (20, 24, 22))
    s.ring(111, -122, 7.4, (196, 120, 74), SILK, 2)
    s.ring(111, -122, 3.4, (30, 40, 36))
    for x, y, r in through():
        s.ring(x, y, r + 0.25, (186, 192, 184))
        if not back:
            s.ring(x, y, r * 0.6, (34, 44, 38))
    if back:
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    return s.im


def plain(box, n, seed, k=3.0, green=DEEP, small=()):
    """Solder side of the smaller boards: no photo shows them, so they are plain."""
    s, rng = Sheet(box, k, green), random.Random(seed)
    s.tracks((box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2), n, (42, 118, 90), rng)
    s.vias((box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2), n * 2, rng)
    s.parts(small, rng, 0, green)
    return s


def flip(s):
    return s.im.transpose(Image.FLIP_LEFT_RIGHT)


def backplane():
    """Front of the 8 SFF backplane 777279-001, after the spare part's photo."""
    x0, z0, x1, z1 = lay.BP
    s = plain(lay.BP, 260, "bp", 6.0, (22, 104, 52))
    for x in (x0 + 34.6, x0 + 114):
        s.rect(x, z1 - 4.4, 17, 8, (202, 140, 92))
        s.ring(x, z1 - 4.4, 2.6, (228, 226, 220))
        s.ring(x, z1 - 4.4, 1.6, (24, 26, 24))
    for i in range(4):
        s.rect(x0 + 11 + i * 33, z0 + 1.6, 5, 2.6, (206, 146, 104))
    hplogo(s.im, *s.p(x0 + 29, z1 - 13), 26, SILK, (22, 104, 52))
    for a in (0, 4.4):
        for b in (0, 4.4):
            s.rect(x0 + 34.5 + a, z1 - 12 - b, 3.4, 3.4, (228, 230, 226))
    s.rect(x0 + 78, z1 - 4, 24, 5, None, SILK, 2)
    s.text(x0 + 76, z1 - 4, "FIS", 3.2)
    s.rect(x0 + 68, z1 - 16.6, 24, 4.4, (232, 234, 230))
    s.text(x0 + 68, z1 - 16.6, "SPS#: 777279-001", 1.9, (50, 52, 52))
    s.rect(x0 + 116, z1 - 16.6, 23, 4.4, (232, 234, 230))
    s.text(x0 + 73, z1 - 9.4, "94V-0", 1.7)
    for i, x in enumerate(lay.BP_X):
        s.rect(x, 40, 9, 46, None, mix((22, 104, 52), SILK, 0.6))
        s.text(x + 4.6, 55, f"J{i + 1}", 1.7)
        for z in (38, 25):
            s.rect(x + 3.6, z, 2.4, 5, (196, 198, 192))
            s.rect(x + 3.6, z, 2.0, 2.8, (34, 35, 37))
        s.rect(x + 1.6, 11.6, 13, 7.4, (26, 28, 28), SILK, 1)
        for j in range(6):
            for q in (-1.6, 1.6):
                s.rect(x - 3.4 + j * 2, 11.6 + q, 0.9, 2.4, (214, 176, 72))
        s.text(x + 5, 17, f"J{i + 9}", 1.7)
    return s.im


def riser():
    """Component side of the riser: 777281-001, two x16 slots and one x8 slot."""
    y0, z0, y1, z1 = lay.RISER_BOX
    bg = (18, 88, 56)
    s, rng = plain(lay.RISER_BOX, 200, "riser", 6.0, bg), random.Random("rr")
    s.parts(
        lay.small(((y0, z0 + 8, y1, z1, 0.5),), lay.RISER, [(160, 24, 290, 80), (137, 40, 160, 78)], "riser", 16),
        rng,
        0.2,
        bg,
    )
    for a, b, z in lay.RISER_SLOTS:
        s.rect((a + b) / 2, z, b - a + 3, 9, None, SILK, 2)
    y = 138.4
    while y < 283:
        if not 185 < y < 190:
            s.rect(y, z0 + 2.4, 0.7, 4.4, (212, 172, 78))
        y += 1.0
    hplogo(s.im, *s.p(297, 62), 40, SILK, bg)
    for a in (0, 4.4):
        for b in (0, 4.4):
            s.rect(222 + a, 38 - b, 3.4, 3.4, (228, 230, 226))
    s.rect(206, 24, 34, 5, (232, 234, 230))
    s.text(206, 24, "SPS# 777281-001", 2.2, (50, 52, 52))
    for y in (180, 181):
        s.ring(y, 74 if y == 180 else 33, 4.6, (190, 196, 190), SILK, 2)
    return s.im


def controller():
    """Upper side of the P440ar, after spare part photos."""
    bg = (52, 116, 78)
    s, rng = plain(lay.CARD_BOX, 300, "card", 6.0, bg), random.Random("cc")
    s.parts(lay.card_small(), rng, 0.2, bg)
    s.rect(22, 113, 34, 8, (226, 230, 232))
    s.rect(24, 113, 28, 7, (74, 110, 190))
    s.text(24, 113, "PUSH HERE TO INSTALL", 2.3, (20, 34, 90), PB)
    s.rect(20, 125, 60, 7, (234, 236, 232))
    s.text(20, 125, "P440ar", 4, (50, 52, 52), PB)
    s.rect(74, 103, 4.4, 46, (234, 236, 232))
    for y in (146, 151):
        for i in range(24):
            s.rect(-40 + i * 1.7, y, 0.9, 3, (206, 206, 192))
    for x, y in lay.CARD_SCREWS:
        s.ring(x, y, 5.4, (190, 196, 190), SILK, 2)
    return s.im


def dimm(face):
    """Registered DDR4 module, 133.35 x 31.25 mm. Its label is an estimate."""
    k = 6
    im, d = canvas(133.35, 31.25, k, (24, 78, 50))
    rng = random.Random("ddr4" + str(face))
    for _ in range(300):
        x, y = rng.uniform(2, 128) * k, rng.uniform(3, 27) * k
        d.line((x, y, x + rng.uniform(-6, 6) * k, y), fill=(36, 100, 66), width=1)
    for i in range(144):
        x = 3.2 + 0.85 * i + (4.2 if i > 76 else 0)
        d.rectangle((x * k, 27.6 * k, (x + 0.6) * k, 30.8 * k), fill=(210, 174, 90))
    for i in range(40):
        x = 5 + i * 3.1
        d.rectangle((x * k, 24.2 * k, (x + 1.2) * k, 25.0 * k), fill=(150, 122, 92))
    if face:
        d.rectangle((14 * k, 2 * k, 60 * k, 11 * k), fill=(236, 236, 232))
        put(im, 37 * k, 6.5 * k, "DDR4 REG ECC", 4 * k, (50, 50, 54), PB)
    return im


def cpu(lands=False, k=6):
    """Xeon E5: heat spreader with the maker's name only, for no photo shows the model of this unit; pads below."""
    if lands:
        im, d = canvas(52.5, 45, k, (54, 96, 70))
        for i in range(50):
            for j in range(43):
                if max(abs(i - 24.5) / 10, abs(j - 21) / 8) > 1:
                    x, y = (1.8 + i) * k, (1.5 + j) * k
                    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(212, 186, 112))
        rng = random.Random("caps")
        for i in range(8):
            for j in range(6):
                if rng.random() < 0.8:
                    x, y = (18.6 + 2.2 * i) * k, (16.4 + 2.2 * j) * k
                    d.rectangle((x, y, x + 1.5 * k, y + 0.9 * k), fill=(168, 150, 124))
        return im
    im, d = canvas(44, 38, k, (188, 190, 192))
    ink = (112, 114, 118)
    for y, t, mm, spec in ((8, "INTEL", 4.4, PB), (14, "XEON", 4.0, P), (20, "E5", 3.4, P)):
        put(im, 6 * k, y * k, t, mm * k, ink, spec, 0, "lm")
    d.rectangle((k, k, 43 * k, 37 * k), outline=(170, 172, 174), width=2)
    return im


def artwork(a):
    C = COLOURS
    pics = {
        "board": board(), "board_b": board(True), "bp": backplane(), "riser": riser(), "card": controller(),
        "bp_b": flip(plain(lay.BP, 220, "bpb", 3.0, small=lay.small(((62, 7, 190, 80, 0.7),), [(61, 6), (191, 6), (191, 81), (61, 81)], [(x + 5, 20, x + 11, 58) for x in lay.BP_X], "bpb", 14))),
        "riser_b": flip(plain(lay.RISER_BOX, 200, "riserb", 3.0)), "card_b": flip(plain(lay.CARD_BOX, 200, "cardb", 3.0)),
        "dimm1": dimm(True), "dimm0": dimm(False), "ihs": cpu(), "lands": cpu(True),
    }  # fmt: skip
    pics |= labels.pictures()
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    b = pics["board_b"]  # solder side: an estimate, so it may be coarser
    pics["board_b"] = b.resize((b.width * 7 // 10, b.height * 7 // 10), Image.LANCZOS)
    w = 3072
    at, used = pack(pics, w, 5000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im = im.resize((2560, round(h * 2560 / w)), Image.LANCZOS)  # keeps the packed file near 4 MB
    im.save(f"{a}/dl_inside.png")
    print("[hq] dl_inside", w, h)
    return {"rects": rects, "patch": patch}
