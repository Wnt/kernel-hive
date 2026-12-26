"""Printed matter of the VAX-11/780 cabinets, all drawn: the word marks (traced from the plate photo), the
console control panel's legends (places and letters from the Commons photo DSC09593), the 869D power controller's
legends (Installation Manual, figure 9-31), the filter mesh and the rail holes. One see-through atlas,
vax780_decals.png, and one of plain colours, vax780_plain.png. Sources: vax780_racks.sources.md."""

import math

import art

HELV, HELVB, HELVM = "Helvetica", "Helvetica:bold", "Helvetica Neue:bold"
WHITE, INK = (236, 234, 226), (28, 28, 30)
BLOCK = 132.0  # width of "digital", mm; the plate photo then gives everything else
K = BLOCK / 225  # mm in one pixel of the plate photo
LAMPS = (("ATTN", 898.4), ("RUN", 923.2), ("POWER", 948.0), ("REMOTE", 972.8))
SWITCH = (815.0, 852.6)  # middles, mm from the outer left edge of the CPU cabinet
KEY = 1037.0
LAMP_Z = -4.2  # their middle below that of the word marks
LEGENDS = {"legend_a": (774.0, 988.0), "legend_b": (990.0, 1082.0)}  # two pictures that do not touch: a shared edge showed as a line
STRIP = 45.0  # their height
FACE869 = (482.6, 133.0)

PLAIN = {
    "ivory": (228, 219, 198), "lens_red": (112, 14, 20), "lens_green": (18, 84, 50), "white": (232, 230, 220), "ink": (18, 18, 20), "void": (3, 3, 3),
    "cord": (104, 104, 108), "cordblack": (26, 26, 28), "rubber": (22, 22, 23), "matt": (15, 15, 18),
    "amber": (196, 120, 40), "brown": (62, 42, 34), "yellow": (206, 170, 60),
}  # fmt: skip


class Sheet:
    """A drawing in millimetres, oversampled twice, see-through."""

    def __init__(self, w, h, ppm, ss=2):
        self.k, self.ss, self.size = ppm * ss, ss, (round(w * ppm), round(h * ppm))
        self.im = art.Image.new("RGBA", (self.size[0] * ss, self.size[1] * ss), (*WHITE, 0))
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, s, x, y, cap, ink, anchor="mm", spec=HELV):
        """`cap` is the height of the capitals; the anchor's second letter counts from their middle."""
        f = art.font(spec, cap * self.k / 0.72)
        self.d.text((x * self.k, (y + cap / 2) * self.k), s, font=f, fill=(*ink, 255), anchor=anchor[0] + "s")

    def line(self, pts, w, ink):
        q, r = [(x * self.k, y * self.k) for x, y in pts], w * self.k / 2
        self.d.line(q, fill=(*ink, 255), width=max(1, round(2 * r)))
        for x, y in q[1:-1]:  # round the joints without slits
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=(*ink, 255))

    def disc(self, x, y, r, ink, line=0.0):
        q = [v * self.k for v in (x - r, y - r, x + r, y + r)]
        if line:
            self.d.ellipse(q, outline=(*ink, 255), width=round(line * self.k))
        else:
            self.d.ellipse(q, fill=(*ink, 255))

    def rect(self, x0, y0, x1, y1, ink, line=0.0):
        q = [v * self.k for v in (x0, y0, x1, y1)]
        if line:
            self.d.rectangle(q, outline=(*ink, 255), width=round(line * self.k))
        else:
            self.d.rectangle(q, fill=(*ink, 255))

    def done(self):
        return self.im.resize(self.size, art.Image.LANCZOS)


def arc(cx, cy, rx, ry, a, b, n=36):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + rx * math.cos(q), cy - ry * math.sin(q)) for q in t]


def digital(ppm=16, block=WHITE, ink=(24, 23, 24)):
    """Seven square-cornered blocks. Coordinates are pixels of the plate photo less (42, 13.5)."""
    s = Sheet(225 * K, 66 * K, ppm, 3)
    s.k *= K
    pen = 5.4
    for i in range(7):
        x = 32.75 * i
        s.rect(x, 0, x + 28.5, 66, block)
        m = x + 14.2
        if i == 0:  # d
            s.line(arc(m - 0.2, 39.5, 8.0, 11.2, 0, 360), pen, ink)
            s.rect(x + 20.5, 16.5, x + 25.9, 52.8, ink)
        elif i in (1, 3):  # i, its dot a square
            s.rect(m - 2.8, 16.5, m + 2.8, 22.9, ink)
            s.rect(m - 2.8, 26.8, m + 2.8, 52.8, ink)
        elif i == 2:  # g
            s.line(arc(m - 0.4, 38.2, 8.0, 9.9, 0, 360), pen, ink)
            s.rect(x + 20.5, 26.8, x + 25.9, 49, ink)
            s.line([(x + 23.2, 48.5), *arc(m - 0.4, 49.2, 9.3, 7.6, 0, -158)], pen, ink)
        elif i == 4:  # t
            s.rect(m - 3.4, 16.5, m + 2.0, 45, ink)
            s.rect(m - 6.4, 26.8, m + 6.2, 30.6, ink)
            s.line([(m - 0.7, 44.5), *arc(m + 4.2, 45.2, 4.9, 4.9, 180, 270), (m + 7.0, 50.1)], pen, ink)
        elif i == 5:  # a
            s.line([*arc(m, 33.6, 7.4, 5.0, 165, 0), (m + 7.4, 52.4)], pen - 0.3, ink)
            s.line(arc(m - 1.0, 43.6, 6.6, 6.3, 0, 360), pen - 0.6, ink)
        else:  # l
            s.rect(m - 2.8, 16.0, m + 2.8, 52.0, ink)
    return s.done()


def vax(ppm=16):
    """"VAX 11/780". Pixels of the plate photo less (304, 23); the word is 252 x 46 of them."""
    s = Sheet(252 * K, 46 * K, ppm, 3)
    k, ss = K * ppm * 3, 3
    del ss

    def P(*pts):
        s.d.polygon([((x - 304) * k, (y - 23) * k) for x, y in pts], fill=(*WHITE, 255))

    def ring(cx, cy, rx, ry, pen):
        s.d.ellipse([v * k for v in (cx - rx - 304, cy - ry - 23, cx + rx - 304, cy + ry - 23)], outline=(*WHITE, 255), width=round(pen * k))

    t, b = 28, 66
    P((305, t), (311, t), (321.5, 55), (332, t), (338.3, t), (324, b), (319, b))  # V
    P((334.5, b), (349.5, t), (356.5, t), (370, b), (363.5, b), (360, 55), (344.5, 55), (340.5, b))  # A
    s.d.polygon([((x - 304) * k, (y - 23) * k) for x, y in ((347.5, 49.8), (352.8, 35.5), (358, 49.8))], fill=(*WHITE, 0))
    P((373, t), (380, t), (404, b), (397, b))  # X
    P((398, t), (405, t), (378.5, b), (371.5, b))
    for x in (0, 13.4):  # the two ones, their flags square
        P((429 + x, t), (440.3 + x, t), (439.2 + x, 65.7), (433.7 + x, 65.7), (434.5 + x, 34), (429 + x, 34))
    P((471.5, 24.5), (476, 24.5), (459, 68), (454.5, 68))  # /
    P((477, 29), (498.5, 29), (498.5, 34), (484, b), (477.5, b), (490.8, 34.5), (477, 34.5))  # 7
    ring(507.5, 38.3, 9.9, 10.3, 5.4)  # 8
    ring(507, 55.2, 11.5, 11.3, 5.6)
    ring(537, 47, 18.4, 19, 5.8)  # 0
    return s.done()


def legend(x0, x1, ppm=16):
    """Console control panel, white on the smoked strip; x in mm from the cabinet's outer left edge. Places, sizes and widths are
    read off a photo squared up with the word mark, the lamps and the strip's edges."""
    s = Sheet(x1 - x0, STRIP, ppm)
    cap, pen, mid = 3.3, 1.45, STRIP / 2

    def tx(t, x, up, w):
        """Middle of the word at x, `up` mm over the word marks' middle, w mm wide."""
        f = art.font(HELVM, cap * s.k / 0.714)
        a, b, c, d = f.getbbox(t, anchor="ls")
        im = art.Image.new("RGBA", (c - a + 8, d - b + 8), (*WHITE, 0))
        art.ImageDraw.Draw(im).text((4 - a, 4 - b), t, font=f, fill=(*WHITE, 255), anchor="ls")
        q = w * s.k / (c - a)
        im = im.resize((round(im.width * q), im.height), art.Image.LANCZOS)
        s.im.alpha_composite(im, (max(0, round((x - x0) * s.k - im.width / 2)), round((mid - up + cap / 2) * s.k + b - 4)))

    def bar(*pts):
        q = [(x - x0, mid - up) for x, up in pts]
        s.line(q, pen, WHITE)
        for x, y in (q[0], q[-1]):
            s.disc(x, y, pen / 2, WHITE)

    a, b = SWITCH
    if x0 < a < x1:
        tx("AUTO", a - 22.8, 1.7, 12.3)
        tx("RESTART", a - 22.8, -2.9, 19.4)
        tx("OFF", (a + b) / 2 - 1.8, 13.2, 8.6)
        tx("ON", (a + b) / 2 - 3.0, -14.3, 6.3)
        tx("BOOT", b + 19.6, -0.6, 12.2)
        for (n, x), w in zip(LAMPS, (11.3, 9.0, 15.4, 17.7), strict=True):
            tx(n, x, 8.6, w)
            bar((x - 8.6, 5.6), (x + 8.6, 5.6))
            bar((x, 5.6), (x, 3.8))
    x = KEY
    if x0 < x < x1:
        tx("LOCAL", x - 0.5, 18.2, 14.2)
        bar((x - 8.6, 15.0), (x + 8.6, 15.0))
        bar((x, 15.0), (x, 13.0))
        tx("LOCAL", x - 31.2, 13.5, 14.2)
        tx("DISABLE", x - 31.2, 9.7, 18.4)
        bar((x - 19.8, 12.0), (x - 13.6, 12.0), (x - 10.4, 8.9))
        tx("OFF", x - 27.0, 0, 8.6)
        bar((x - 20.6, 0), (x - 13.9, 0))
        tx("REMOTE", x + 29.4, 13.6, 17.7)
        tx("DISABLE", x + 29.4, 9.8, 18.4)
        bar((x + 18.4, 11.8), (x + 12.4, 11.8), (x + 9.0, 8.9))
        bar((x + 13.0, -0.2), (x + 19.2, -0.2))
        tx("REMOTE", x + 29.4, 0, 17.7)
    return s.done()


def barrel(ppm=24):
    """Face of the five-position tubular lock, turned to LOCAL: a ring with five notches from OFF over the top to REMOTE, a dark
    groove for the key and the middle post, which has a notch of its own."""
    s = Sheet(20, 20, ppm)
    black, ring = (18, 18, 20), (188, 189, 192)
    s.disc(10, 10, 9.9, (90, 90, 93))
    s.disc(10, 10, 9.2, ring)
    s.disc(10, 10, 6.5, black)
    for i in range(5):
        t = math.radians(45 * i)
        u, v = math.cos(t), -math.sin(t)
        s.line([(10 + 5.5 * u, 10 + 5.5 * v), (10 + 8.3 * u, 10 + 8.3 * v)], 1.9, black)
    s.disc(10, 10, 5.2, (176, 177, 180))
    s.rect(9.2, 4.4, 10.8, 6.4, black)
    return s.done()


def lock(ppm=16):
    """The door's cylinder lock: a flat keyway in a plated plug."""
    s = Sheet(20, 20, ppm)
    s.disc(10, 10, 9.9, (52, 52, 54))
    s.disc(10, 10, 6.3, (112, 112, 114), 0.5)
    s.rect(9.2, 6.5, 10.8, 13.5, (16, 16, 18))
    return s.done()


def mesh(w, h, ppm=5):
    """Expanded-metal filter guard behind the slots: diamonds 12.7 x 6 mm."""
    s = Sheet(w, h, ppm)
    n = int(w / 12.7) + int(h / 6) + 4
    for i in range(-n, n):
        x = i * 12.7
        s.line([(x, 0), (x + h * 12.7 / 6 / 1, h)], 1.3, (44, 44, 46))
        s.line([(x, h), (x + h * 12.7 / 6 / 1, 0)], 1.3, (44, 44, 46))
    return s.done()


def holes(length, ppm=3):
    """Rack rail: the 5/8, 5/8, 1/2 in rhythm of the 19-inch standard."""
    s = Sheet(12, length, ppm, 3)
    z = 7.0
    while z < length - 5:
        for d in (0, 15.875, 31.75):
            s.disc(6, z + d, 3.5, (10, 10, 9))
        z += 44.45
    return s.done()


def panel869(ppm=8):
    """Legends of the 869D power controller, dark on the metal; measured off the manual's drawing."""
    w, h = FACE869
    s = Sheet(w, h, ppm)

    def X(px):
        return w / 2 + (px - 1439) * 0.776

    def Y(px):
        return h / 2 + (px - 858) * 0.858

    s.text("869D", X(1209), Y(804), 4.2, INK, "lm", HELVB)
    for i, t in enumerate(("INPUT 120/208 VAC", "3 PHASE WYE", "24 AMP/PHASE", "50/60 Hz")):
        s.text(t, X(1209), Y(813 + 7.6 * i), 2.5, INK, "lm")
    dk = digital(6, INK, (168, 167, 160)).rotate(90, expand=True)
    ph = round(56 * s.k)
    dk = dk.resize((round(ph * dk.width / dk.height), ph), art.Image.LANCZOS)
    s.im.alpha_composite(dk, (round(X(1181) * s.k), round(Y(786) * s.k)))
    for t, x, y in (("REPLACE FUSE WITH 1/8 AMP", 1402, 784), ("250V SLOW BLOW TYPE", 1392, 791), ("OFF", 1339, 808),
                    ("REMOTE", 1314, 818), ("LOCAL", 1364, 829), ("F1", 1384, 826), ("F2", 1406, 826), ("F3", 1430, 826),
                    ("PH1", 1455, 821), ("PH2", 1480, 821), ("PH3", 1505, 821), ("CB1", 1466, 903)):  # fmt: skip
        s.text(t, X(x), Y(y), 2.3, INK)
    for i in range(9):
        x = 1204 + 23.6 * i
        s.text("UN SW" if i % 3 == 0 else "SW", X(x), Y(902), 1.9, INK)
        s.text(f"CB{i + 2}", X(x), Y(910), 2.1, INK)
        s.text(f"J{i + 11}", X(x), Y(927), 2.1, INK)
    for i in range(3):
        a, b = X(1192 + 70.8 * i), X(1259 + 70.8 * i)
        s.line([(a, Y(866)), (a, Y(859)), (b, Y(859)), (b, Y(866))], 0.4, INK)
        s.text(f"PH{i + 1}", (a + b) / 2, Y(856), 2.3, INK)
    return s.done()


FIELD_W, FIELD_H = 40 * 12.7, 110.5  # a front slot field, two rows of 40; the 38-column doors use part of it
BACK_W, BACK_H = 80 * 12.7, 228.5  # a rear one, four rows of 80
MAST = (26.0, 1155.0)  # the CPU cabinet's smoked strip


def slots(n, rows, pitch, sheet, ppm):
    """Slot field as the far version shows it, opaque."""
    s = Sheet(n * 12.7, (rows - 1) * pitch + 51.5, ppm, 4)
    s.d.rectangle((0, 0, *s.im.size), fill=(*sheet, 255))
    for i in range(n):
        for j in range(rows):
            x, y = (12.7 * (i + 0.5) - 3.55) * s.k, j * pitch * s.k
            s.d.rounded_rectangle((x, y, x + 7.1 * s.k, y + 51.5 * s.k), 3.5 * s.k, fill=(7, 7, 8, 255))
    return s.done()


def mast(ppm=1.8):
    """The CPU cabinet's strip with everything on it, for the far version."""
    big = 4
    s = Sheet(MAST[1] - MAST[0], STRIP, ppm, big)
    s.d.rectangle((0, 0, *s.im.size), fill=(*FAR["smoke"], 255))
    mid = STRIP / 2

    def put(pic, x, h, dy=0.0):  # x: left edge on the cabinet; h: height, mm
        w = h * pic.width / pic.height
        pic = pic.resize((round(w * s.k), round(h * s.k)), art.Image.LANCZOS)
        s.im.alpha_composite(pic, (round((x - MAST[0]) * s.k), round((mid - h / 2 + dy) * s.k)))

    up = 0.5  # the word marks' middle over the strip's
    put(digital(), 102, 66 * K, -up)
    put(vax(), 102 + (304 - 42) * K, 46 * K, -0.5 * K - up)
    for x0, x1 in LEGENDS.values():
        put(legend(x0, x1, 8), x0, STRIP, -up)
    for x, q in zip(SWITCH, (1, -1), strict=True):  # q: the end that stands out, +1 the lower one
        s.rect(x - 7.8 - MAST[0], mid - 17.3, x + 7.8 - MAST[0], mid + 17.3, (18, 18, 20))
        for ink, pts in (((190, 182, 163), ((-7.1, -16.4), (7.1, -16.4), (7.1, 16.4), (-7.1, 16.4))),
                         ((228, 219, 198), ((-4.6, -16), (4.6, -16), (7, 0), (3.9, 11), (-3.9, 11), (-7, 0)))):  # fmt: skip
            s.d.polygon([((x + a - MAST[0]) * s.k, (mid + q * b) * s.k) for a, b in pts], fill=(*ink, 255))
    for n, x in LAMPS:
        s.disc(x - MAST[0], mid - up - LAMP_Z, 5.0, (18, 18, 20))
        s.disc(x - MAST[0], mid - up - LAMP_Z, 4.4, PLAIN["lens_green" if n in ("RUN", "POWER") else "lens_red"])
    s.disc(KEY - MAST[0], mid - up, 10.3, (150, 150, 153))
    put(barrel(), KEY - 6.8, 13.6, -up)
    x = MAST[1] - 24.5 - MAST[0]
    s.rect(x - 10.5, mid - 9.5, x + 10.5, mid + 9.5, (15, 15, 18))
    return s.done()


def far_latch(ppm=4):
    """Flush lever in its dark well, 33 x 76."""
    s = Sheet(33, 76, ppm)
    s.rect(0, 0, 33, 76, FAR["steel"])
    s.rect(4, 4, 29, 72, (15, 15, 18))
    s.rect(7, 11, 26, 71, FAR["lever"])
    s.rect(4.5, 26, 28.5, 71.4, FAR["lever"])
    return s.done()


def far_lock(sheet, ppm=4):
    s = Sheet(24, 24, ppm)
    s.rect(0, 0, 24, 24, FAR[sheet])
    s.disc(12, 12, 10.9, FAR["steel"])
    s.disc(12, 12, 6.6, (104, 104, 106))
    s.rect(11.2, 8.5, 12.8, 15.5, (16, 16, 18))
    return s.done()


# colours of the far version's own sheet, matched to its baked surroundings
FAR = {"smoke": (74, 74, 80), "cream": (203, 200, 192), "char": (85, 88, 95), "steel": (120, 120, 122), "lever": (140, 140, 142)}


def signs(a):
    """Sheet of the far version's second draw: the strip, slot fields, latches and plain black. Returns the uv rects."""
    at = art.Atlas(2048, 1024)
    out = {
        "mast": at.add(mast()), "back": at.add(slots(80, 4, 59.0, FAR["char"], 2)), "front": at.add(slots(40, 2, 59.0, FAR["cream"], 2)),
        "latch": at.add(far_latch()), "lock": at.add(far_lock("cream")), "lock_back": at.add(far_lock("char")),
    }  # fmt: skip
    u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (32, 32), (6, 6, 7, 255)))
    out["black"] = ((u0 + u1) / 2, (v0 + v1) / 2) * 2
    at.im.convert("RGB").save(f"{a}/vax780_racks_signs.png")
    return out


def artwork(a):
    dec, plain = art.Atlas(4096, 4096), art.Atlas(256, 64)
    out = {}

    def add(name, pic):
        out[name] = (dec.add(pic), pic.width / pic.height)

    add("digital", digital())
    add("legend_b", legend(*LEGENDS["legend_b"], 15))
    add("vax", vax())
    add("barrel", barrel())
    add("lock", lock())
    add("legend_a", legend(*LEGENDS["legend_a"], 15))
    add("p869", panel869(6))
    add("mesh", mesh(500, 150, 4))
    add("holes", holes(1290).rotate(90, expand=True))
    flat = {}
    for n, c in PLAIN.items():
        u0, v0, u1, v1 = plain.add(art.Image.new("RGBA", (16, 16), (*c, 255)))
        flat["p_" + n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    out["plain"] = flat
    out["signs"] = signs(a)
    dec.im.save(f"{a}/vax780_decals.png")
    plain.im.convert("RGB").save(f"{a}/vax780_plain.png")
    return out


