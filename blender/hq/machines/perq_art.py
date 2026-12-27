"""Printed matter of the Three Rivers PERQ 1A, drawn with Pillow: the two logos, control strip, backplane, key legends.

PERQ and the Three Rivers mark are traced from the straight prints on the company's own 1980 sheet; the numbers are pixels of
that tracing. Other lettering uses stand-in fonts: Superclarendon for OFF and ON, Nimbus Sans for the rest. No serial numbers.
Sources: perq.sources.md.
"""

import math

import art

IVORY, BROWN, SILK, KEYBG, KEYINK = (232, 226, 210), (112, 84, 72), (206, 214, 200), (75, 82, 82), (232, 233, 228)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"void": "#050505", "socket": "#17181b", "gold": "#a8813f", "olive": "#9c9150", "zinc": "#aeb0b0", "iron": "#4a4644", "pcb": "#2e4e34", "orange": "#b4431b", "lensred": "#4a1719",
          "cable": "#4d2e24", "cord": "#1a1a1c", "wire": "#3c4148", "pencord": "#7f7b75", "hood": "#1c1e22", "pen": "#33231d", "latch": "#43484b", "fan": "#a59b80", "pink": "#94503f", "red": "#5a201b"}  # fmt: skip
SS = 3


class Pen:
    """A mask in the coordinates of a tracing; each glyph is a layer of its own, so holes do not eat neighbours."""

    def __init__(self, w, h, k):
        self.k = k * SS
        self.size = (round(w * self.k), round(h * self.k))
        self.out = (round(w * k), round(h * k))
        self.im = art.Image.new("L", self.size, 0)
        self.new()

    def new(self):
        self.lay = art.Image.new("L", self.size, 0)
        self.d = art.ImageDraw.Draw(self.lay)

    def done(self):
        self.im.paste(255, (0, 0), self.lay)
        self.new()

    def poly(self, pts, on=1):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=255 * on)

    def rect(self, x0, y0, x1, y1, on=1):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], on)

    def oval(self, cx, cy, rx, ry=None, on=1):
        ry = ry or rx
        self.poly([(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in (2 * math.pi * i / 120 for i in range(120))], on)

    def sector(self, cx, cy, r, a0, a1, on=1, ry=None):
        """Slice of a disc; degrees, clockwise from the right."""
        n = 60
        a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        return [(cx + r * math.cos(t), cy + (ry or r) * math.sin(t)) for t in a]

    def picture(self, ink):
        pic = art.Image.new("RGBA", self.out, (*ink, 0))
        pic.putalpha(self.im.resize(self.out, art.Image.LANCZOS))
        return pic


def perq(px, ink):
    """The word PERQ, px wide. Tracing box 1480 x 470, origin (65, 62)."""
    p = Pen(1480, 470, px / 1480)

    def at(pts):
        return [(x - 65, y - 62) for x, y in pts]

    def box(x0, y0, x1, y1, on=1):
        p.rect(x0 - 65, y0 - 62, x1 - 65, y1 - 62, on)

    def oval(cx, cy, rx, ry, on=1):
        p.oval(cx - 65, cy - 62, rx, ry, on)

    # P
    box(65, 70, 252, 377)
    oval(250, 223.5, 153, 153.5)
    box(182, 175, 240, 275, 0)
    oval(239, 225, 49, 50, 0)
    box(182, 270, 213, 520, 0)
    box(65, 70, 181, 515)
    p.done()
    # E
    box(417, 65, 663, 515)
    box(530, 169, 670, 420, 0)
    box(562, 241, 663, 342)
    p.done()
    # R
    box(697, 66, 876, 366)
    oval(874, 216, 148, 150)
    p.poly(at([(805, 320), (900, 330), (930, 363), (1037, 513), (903, 513), (805, 385)]))
    box(805, 170, 858, 292, 0)
    oval(856, 231, 55, 61, 0)
    box(697, 66, 805, 513)
    p.done()
    # Q
    oval(1250, 295, 240, 231)
    oval(1250, 295, 124, 118, 0)
    p.poly(at([(1120, 261), (1200, 261), (1232, 266), (1262, 279), (1300, 303), (1362, 352), (1420, 392), (1455, 421), (1468, 432), (1484, 439), (1505, 441),
               (1545, 441), (1545, 529), (1450, 529), (1420, 524), (1398, 513), (1373, 495), (1285, 407), (1262, 380), (1238, 361), (1212, 348), (1180, 341), (1120, 341)]))  # fmt: skip
    p.done()
    return p.picture(ink)


def curve(*pts, n=6):
    """Smooth line through the points."""
    q = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3) for j in (0, 1)))
    return [*out, pts[-1]]


def rivers(px, ink):
    """Three Rivers Computer, mark and name, px wide. Tracing box 1504 x 562, origin (54, 52)."""
    p = Pen(1504, 562, px / 1504)
    ox, oy = 54, 52

    def at(pts):
        return [(x - ox, y - oy) for x, y in pts]

    def poly(*pts, on=1):
        p.poly(at(pts), on)

    def box(x0, y0, x1, y1, on=1):
        p.rect(x0 - ox, y0 - oy, x1 - ox, y1 - oy, on)

    def disc(cx, cy, r, on=1, ry=None):
        p.oval(cx - ox, cy - oy, r, ry, on)

    # --- the mark: three dots and three streams
    for y in (100, 202, 306):
        disc(102, y, 47.5)
        p.done()
    box(102, 75, 216, 120)
    poly(*p.sector(215, 360, 285, -90, 2), *curve((500, 370), (497, 420), (484, 474), (462, 526), (430, 577)), *curve((350, 577), (398, 536), (430, 486), (446, 436), (456, 370)), *reversed(p.sector(215, 360, 240, -90, 2)))
    p.done()
    box(102, 178, 216, 223)
    poly(*p.sector(215, 360, 182, -90, 4), *curve((396, 376), (390, 420), (372, 464), (344, 502), (307, 532)), *curve((275, 499), (306, 474), (332, 442), (346, 408), (351, 372)), *reversed(p.sector(215, 360, 137, -90, 4)))
    p.done()
    box(102, 283, 211, 328)
    poly(*p.sector(209, 370, 86.5, -90, 90), *reversed(p.sector(209, 370, 42.5, -90, 90)))
    box(150, 412, 211, 457)
    poly(*p.sector(150, 459, 47, 133, 270), (158, 412), (158, 459), (265, 577), (198, 577))
    p.done()

    # --- the letters
    def e(cx, cy, r=63):
        disc(cx, cy, r)
        i = 0.43 * r
        poly(*p.sector(cx, cy, i, 205, 335), on=0)
        poly((cx - 0.40 * r, cy + 0.17 * r), (cx + 1.1 * r, cy + 0.17 * r), (cx + 1.1 * r, cy + 0.41 * r), (cx - 0.12 * r, cy + 0.41 * r), (cx - 0.28 * r, cy + 0.33 * r), on=0)
        p.done()

    def r_(x, y0, y1, reach):
        box(x, y0, x + 37, y1)
        poly((x + 30, y0 + 22), (x + 45, y0 + 5), (reach, y0 - 2), (reach, y0 + 35), (x + 50, y0 + 39), (x + 37, y0 + 56))
        p.done()

    def arch(x0, x1, top, bottom, w=37, down=False):
        """Two legs joined by a round top (or a round foot)."""
        r = (x1 - x0) / 2
        f = 1 if not down else -1
        a, b = (180, 360) if not down else (0, 180)
        yc = top + f * r
        cx = (x0 + x1) / 2
        poly(*p.sector(cx, yc, r, a, b))
        lo, hi = sorted((yc, bottom))
        box(x0, lo, x1, hi)
        ri = r - w
        yi = top + f * (w * 0.95 + ri)
        poly(*p.sector(cx, yi, ri, a, b), on=0)
        lo, hi = sorted((yi, bottom + 3 * f))
        box(cx - ri, lo, cx + ri, hi, 0)

    box(597, 84, 724, 118)
    box(627, 84, 664, 243)
    p.done()
    arch(690, 800, 122, 243)
    box(690, 84, 727, 243)
    p.done()
    r_(811, 125, 243, 877)
    e(939, 185, 64)
    e(1061, 188, 63)
    box(628, 257, 698, 362)
    disc(696, 309.5, 48, ry=52.5)
    poly((660, 340), (712, 340), (745, 416), (703, 416), (667, 362))
    box(667, 292, 692, 334, 0)
    disc(692, 313, 17, 0, 21)
    box(628, 257, 667, 416)
    p.done()
    box(750, 258, 785, 286)
    box(750, 299, 787, 416)
    p.done()
    poly((776, 297), (817, 297), (843, 362), (868, 297), (907, 297), (862, 416), (822, 416))
    p.done()
    e(952, 356, 63)
    r_(1017, 298, 416, 1083)
    s = [(1152, 324), (1141, 316), (1126, 313), (1111, 318), (1106, 331), (1116, 344), (1134, 352), (1150, 364), (1154, 379), (1144, 394), (1126, 400), (1109, 396), (1099, 385)]
    path, q = curve(*s, n=24), 17.5
    for x, y in path:
        disc(x, y, q)
    p.done()
    disc(679, 505, 82)
    disc(679, 505, 41, 0)
    poly((700, 484), (775, 484), (775, 528), (700, 528), on=0)
    p.done()
    disc(822, 520, 62)
    disc(822, 520, 26, 0)
    p.done()
    arch(887, 993, 457, 578)
    box(887, 461, 923, 578)
    p.done()
    arch(957, 1063, 457, 578)
    p.done()
    disc(1136, 520, 62)
    disc(1136, 520, 26, 0)
    box(1071, 461, 1106, 612)
    p.done()
    arch(1199, 1310, 582, 462, down=True)
    p.done()
    box(1318, 424, 1355, 578)
    box(1318, 462, 1374, 490)
    p.done()
    e(1427, 520, 62)
    r_(1490, 460, 578, 1556)
    return p.picture(ink)


def sheet(w, h, bg, k):
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), bg if len(bg) == 4 else (*bg, 255))
    return im, art.ImageDraw.Draw(im), k * 2


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def write(d, k, x, y, size, s, ink, spec="Nimbus Sans", anchor="ls"):
    """`size` is the height of the capitals in mm; x, y the base line."""
    d.text((x * k, y * k), s, font=art.font(spec, size * k / 0.72), fill=ink, anchor=anchor)


def word(s, size, ink, spec, k=30):
    f = art.font(spec, size * k / 0.72)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    im = art.Image.new("RGBA", (round(x1 - x0) + 8, round(y1 - y0) + 8), (*ink, 0))
    art.ImageDraw.Draw(im).text((4 - x0, 4 - y0), s, font=f, fill=(*ink, 255), anchor="ls")
    return im


def warning(k=16):
    """Middle print of the rear strip. The widths of the blurred words in two video frames fit this wording; it is an estimate."""
    im, d, k = sheet(110, 14, (*IVORY, 0), k)
    write(d, k, 1, 4.6, 4.0, "No user serviceable parts inside.", (*IVORY, 255), "Nimbus Sans:bold")
    write(d, k, 1, 12.2, 4.0, "Refer servicing to qualified personnel.", (*IVORY, 255), "Nimbus Sans:bold")
    return done(im)


def hint(w, rows, k=10):
    """A print that no photo shows sharply: soft bars where its lines are, no invented words."""
    im, d, k = sheet(w, 3.4 * len(rows) + 1, (*IVORY, 0), k)
    for i, (a, b) in enumerate(rows):
        d.rounded_rectangle((a * k, (0.9 + 3.4 * i) * k, b * k, (2.4 + 3.4 * i) * k), 0.5 * k, fill=(*IVORY, 105))
    return done(im)


# --- backplane: x to the right as seen from behind, y down, both from the corner of the printed field ---------

PCB_W, PCB_H = 183.0, 134.0
# name: (x, y of the middle on the board); one place for the print and for the parts in perq_rear
SPOT = {"J1": (45.0, 77.8), "J2": (72.0, 61.5), "J3": (100.0, 65.7), "J4": (130.0, 72.5), "J5": (160.0, 80.8), "J6": (74.0, 93.4), "GPIB": (86.0, 119.0)}


def board(k=10):
    im, d, k = sheet(PCB_W, PCB_H, (46, 78, 52), k)
    dark, light = (34, 62, 44), (84, 112, 62)
    d.polygon([(0, 0), (60 * k, 0), (76 * k, 30 * k), (76 * k, 84 * k), (30 * k, PCB_H * k), (0, PCB_H * k)], fill=(62, 80, 42))
    d.polygon([(95 * k, 84 * k), (150 * k, 96 * k), (PCB_W * k, 96 * k), (PCB_W * k, PCB_H * k), (60 * k, PCB_H * k)], fill=dark)
    for i in range(9):
        x = 112 + 1.7 * i
        d.line([(x * k, 0), (x * k, (14 + i) * k), ((x + 16) * k, (30 + i) * k), ((x + 16) * k, 88 * k)], fill=light, width=round(0.7 * k))
    for i in range(7):
        x = 172 + 1.5 * i
        d.line([(x * k, 0), (x * k, PCB_H * k)], fill=light, width=round(0.6 * k))
    for i in range(6):
        d.line([((4 + 2.0 * i) * k, 0), ((4 + 2.0 * i) * k, (34 - 3 * i) * k)], fill=light, width=round(0.7 * k))

    def upright(s, x, y, size):
        """Lettering that reads downwards, middle at x, y."""
        p = word(s, size, SILK, "Futura:medium", 40)
        q = p.rotate(-90, expand=True)
        f = k / 40
        q = q.resize((round(q.width * f), round(q.height * f)), art.Image.LANCZOS)
        im.alpha_composite(q, (round(x * k - q.width / 2), round(y * k - q.height / 2)))

    for n, up in (("J1", 40.6), ("J2", 21.6), ("J3", 25.8), ("J4", 32.6), ("J5", 40.6)):
        x, y = SPOT[n]
        write(d, k, x, y - up, 6.8, n, SILK, "Futura:medium", "ms")
    write(d, k, 77, 85.4, 4.6, "J6", SILK, "Futura:medium", "ms")
    write(d, k, 26, 114, 5.0, "J13", SILK, "Futura:medium", "ms")
    write(d, k, 90, 108.6, 5.0, "GPIB", SILK, "Futura:medium", "ms")
    for s, n, dx, dy in (("I/O OPTION", "J1", 13.4, -17), ("TABLET", "J2", 12.4, -6), ("KEYBOARD", "J3", 13.4, -4), ("RS-232", "J4", 13.0, -3), ("DISPLAY", "J5", 11.8, 0)):
        upright(s, SPOT[n][0] + dx, SPOT[n][1] + dy, 5.2)
    p = rivers(620, SILK).rotate(-90, expand=True)
    p = p.resize((round(23 * k), round(23 * k * p.height / p.width)), art.Image.LANCZOS)
    im.alpha_composite(p, (round(3.5 * k), round(41 * k)))
    return done(im)


def mains(k=14):
    """Light plate round the mains inlet, 94 x 64 mm. The serial number of the real one is left out."""
    im, d, k = sheet(94, 64, (188, 170, 142), k)
    ink = (38, 28, 24)
    write(d, k, 43, 17.5, 3.6, "made in usa", ink, "Futura:bold")
    write(d, k, 34.5, 59.6, 1.9, "120 VAC", ink, "Nimbus Sans:bold")
    return done(im)


def cheat(k=14):
    """Paper tag of the safety switch, exactly as it reads."""
    im, d, k = sheet(25.6, 25.6, (206, 186, 150), k)
    for i, s in enumerate(("PULL", "TO", "CHEAT")):
        write(d, k, 12.8, 8.0 + 7.3 * i, 4.6, s, (30, 24, 20), "Nimbus Sans:bold", "ms")
    return done(im)


def sockets(rows, w, h, k=20):
    """Mating face of a female D connector, the longer row on top."""
    im, d, k = sheet(w, h, (26, 30, 38), k)
    for j, n in enumerate(rows):
        for i in range(n):
            x, y = w / 2 + (i - (n - 1) / 2) * 2.77, h / 2 + (j - (len(rows) - 1) / 2) * 2.84
            for r, c in ((0.95, (52, 58, 68)), (0.74, (3, 3, 4)), (0.3, (130, 96, 50))):
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)
    return done(im)


# --- keyboard ------------------------------------------------------------------------------------


def legend(s):
    """Items of one keycap as (kind, x, y, size, value); two lines are the shifted sign above the plain one."""
    if len(s) == 1:
        return [("t", 1.7, 5.6, 3.7, s)]
    if "\n" in s:
        a, b = s.split("\n")
        if max(len(a), len(b)) == 1:
            return [("t", 2.2, 5.2, 3.1, a), ("t", 2.2, 11.2, 3.1, b)]
        return [("t", 1.3, 4.9, 2.1, a), ("t", 1.3, 8.1, 2.1, b)]
    return [("t", 1.3, 5.2, 2.2, s)]


def key_legends(keys, path, top, ppm=13.0, size=(2048, 2048)):
    """As keyboard.legends, but light ink on the key's own colour."""
    at = art.Atlas(*size, bg=(*KEYBG, 255), pad=3)
    r = at.add(art.Image.new("RGB", (12, 12), KEYBG))
    mid = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    rects = []
    for k in keys:
        rects.append(at.add(art.keytop(k.w - top[0], k.h - top[1], k.items, KEYINK, "Nimbus Sans", ppm, KEYBG)) if k.items else mid)
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def artwork(a):
    from machines import perq_desk as desk

    out = {}
    at = art.Atlas(4096, 2048, bg=(20, 20, 20, 255), pad=6)
    dt = art.Atlas(4096, 2048, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("board", board())
    put("mainsplate", mains())
    put("cheat", cheat())
    put("de9", sockets((5, 4), 15.4, 7.0))
    put("da15", sockets((8, 7), 23.7, 7.0))
    put("db25", sockets((13, 12), 37.4, 7.0))
    put("dc37", sockets((19, 18), 53.9, 7.0))
    put("dd50", sockets((17, 16, 17), 51.5, 9.9))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/perq_plates.png")
    put("word", perq(1640, IVORY), dt)
    put("rivers", rivers(1130, IVORY), dt)
    put("word_b", perq(800, BROWN), dt)
    put("rivers_b", rivers(1130, BROWN), dt)
    put("rivers_s", rivers(620, IVORY), dt)
    put("off", word("OFF", 4.6, IVORY, "Superclarendon:regular"), dt)
    put("on", word("ON", 4.6, IVORY, "Superclarendon:regular"), dt)
    put("warning", warning(), dt)
    put("hint_l", hint(32, ((0, 24), (0, 32))), dt)
    put("hint_r", hint(53, ((2, 50), (0, 53), (4, 46))), dt)
    put("hint_m", hint(28, ((0, 28),)), dt)
    for n, c in (("bar", IVORY), ("bar_b", BROWN)):
        r = dt.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        u, v = (r[2] - r[0]) / 4, (r[3] - r[1]) / 4
        out[n] = ((r[0] + u, r[1] + v, r[2] - u, r[3] - v), 1.0)
    dt.im.save(f"{a}/perq_decals.png")
    out["keys"] = key_legends(desk.keys(), f"{a}/perq_keys.png", desk.TOP)
    return out
