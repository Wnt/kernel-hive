"""Printed matter of Deep Blue: faces and backs of its drawers after IBM's line drawings, the oval plate and the label strip after the
photographs. All drawn here."""

import math
import random

import art
from art import Image, ImageDraw

from machines.deepblue import layout as lay
from machines.ibmz14.pic import look, Pic

K = 2.4
SIZE = (3072, 2560)
RACK = ((17, 17, 19), 0.72, 0.0)  # face of a drawer
RACK2 = ((20, 20, 22), 0.72, 0.0)
ZINC = ((158, 160, 158), 0.38, 0.4)
ZINC2 = ((132, 135, 134), 0.42, 0.4)
FLAT = {
    "black": RACK, "black2": RACK2, "void": "void", "dark": "dark", "zinc": ZINC, "zinc2": ZINC2, "bright": ((214, 214, 212), 0.24, 0.6), "white": ((236, 236, 232), 0.45, 0.0),
    "cream": ((226, 220, 200), 0.4, 0.0), "shelf": ((74, 75, 76), 0.45, 0.2), "grey": ((120, 121, 122), 0.5, 0.0), "cord": ((30, 30, 32), 0.45, 0.0), "cord2": ((104, 106, 110), 0.5, 0.0), "coax": ((20, 20, 21), 0.4, 0.0),
    "yellow": ((206, 190, 40), 0.45, 0.0), "green": ((40, 126, 62), 0.45, 0.0), "lens": ((36, 62, 40), 0.25, 0.0), "lens2": ((112, 88, 26), 0.25, 0.0), "blue": ((40, 64, 88), 0.55, 0.0),
}  # fmt: skip


def screw(p, x, z, r):
    p.disc(x, z, r, "steel", "dark", 0.5)
    p.line([(x - r * 0.7, z), (x + r * 0.7, z)], "dark", r * 0.3)


def vents(p, cols, rows, x0, top, skip=()):
    """Square holes, 8 mm on an 11.6 mm pitch."""
    for i in range(cols):
        for j in range(rows):
            x, z = x0 + i * 11.6, top - j * 11.6
            if not any(a < x + 4 < c and b < z - 4 < d for a, b, c, d in skip):
                p.box(x, z - 8, x + 8, z, "void")


def lamp_holes(p, *at):
    for x, z in at:
        p.disc(x, z, 3.6, "grey")
        p.disc(x, z, 2.9, "void")


def breaker(p, x0, z0, x1, z1):
    """Rocker switch and circuit breaker, marked 0 and 1."""
    p.box(x0, z0, x1, z1, "dark", 1, "grey", 0.8)
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    p.box(x0 + 4, z0 + 5, x1 - 4, z1 - 5, "black2", 1)
    p.box(x0 + 5.5, z, x1 - 5.5, z1 - 7, "grey", 0.8)
    p.text("1", x, z1 - 11, 5, "ink")
    p.text("0", x, z0 + 10, 5, "white")


def thin_face(right):
    """Face of a thin node as IBM's film of the open machine shows it: the parts of figure 3-3, but the window is a sheet with round holes in shifted rows,
    and leads and boards show dimly behind it. What lies behind which hole is ESTIMATE."""
    w, h = lay.THIN
    p = Pic(w, h, K, RACK)
    c, top, r = w / 2 + (-8 if right else 8), h - 28, random.Random(5 if right else 4)
    p.box(c - 115, 10, c + 115, h - 12, ((40, 39, 43), 0.42, 0.15), 0.5, "dark", 0.8)
    p.box(c - 115, h - 15, c + 115, h - 12, "dark")  # the window lies a little behind the cover
    lead = [
        (
            r.uniform(-90, -20),
            r.uniform(30, 120),
            r.uniform(-0.5, 0.5),
            r.choice(((40, 21, 22), (37, 31, 23), (29, 30, 33))),
        )
        for _ in range(5)
    ]

    def behind(x, z):
        for a, b, k, col in lead:
            if x < c + 6 and abs(z - b - k * (x - c - a)) < 4:
                return col
        if x < c - 40 and z < 44:
            return (33, 17, 19)
        if c + 20 < x < c + 74 and 60 < z < top - 40:
            return (16, 23, 20)
        return (9, 9, 11)

    step, j, z = 6.3, 0, 15.5
    keep = (c + 39, top - 36, c + 65, h)
    lamps = [(w / 2 + a, b) for a, b in (lay.GREEN, lay.YELLOW)]
    while z < h - 18:
        x = c - 110.5 + (step / 2 if j % 2 else 0)
        while x < c + 112:
            if not (keep[0] < x < keep[2] and z > keep[1]) and all(math.hypot(x - a, z - b) > 8 for a, b in lamps):
                g = r.uniform(0.75, 1.2)
                p.disc(x, z, 2.35, (tuple(int(v * g) for v in behind(x, z)), 0.6, 0.0))
            x += step
        j, z = j + 1, z + step * 0.866
    breaker(p, c + 42, top - 32, c + 62, top)
    lamp_holes(p, *lamps)
    out = w - 9 if right else 9
    for z in (32, h - 43):
        screw(p, out, z, 4.4)
        for x in (c - 131, c + 131):
            if 6 < x < w - 6 and abs(x - out) > 9:
                screw(p, x, z, 3)
    p.line([(1, 0), (1, h)] if right else [(w - 1, 0), (w - 1, h)], "dark", 1.2)
    return p


def wide_face():
    """A wide node fills the drawer: figure 3-19."""
    w, h = lay.PANEL
    p = Pic(w, h, K, RACK)
    c = w / 2
    p.box(c - 266, 10, c + 236, h - 12, RACK2, 0.5, "dark", 0.8)
    top = h - 28
    vents(p, 8, 11, c - 256, top, ((c - 260, 0, c - 208, 76),))
    vents(p, 21, 11, c - 138, top)
    vents(p, 8, 11, c + 138, top)
    breaker(p, c - 255, 22, c - 234, 54)
    lamp_holes(p, *[(c + x, z) for x, z in (lay.WIDE_GREEN, lay.WIDE_YELLOW)])
    for x in (9, w - 9):
        for z in (32, h - 43):
            screw(p, x, z, 4.4)
    return p


def dsub(p, x, z, n, upright=False):
    """D connector with its two posts, n contacts."""
    a = n / 2 * 2.76 / 2 + 5
    b = 5.5
    q = (lambda u, v: (x + v, z + u)) if upright else (lambda u, v: (x + u, z + v))
    p.poly([q(-a, b), q(a, b), q(a - 2.4, -b), q(-a + 2.4, -b)], "steel")
    p.poly([q(-a + 1.6, b - 1.5), q(a - 1.6, b - 1.5), q(a - 3.6, -b + 1.5), q(-a + 3.6, -b + 1.5)], "ink")
    for i in range(n):
        u, v = (i // 2 - (n / 2 - 1) / 2) * 2.76, 1.4 if i % 2 else -1.4
        p.disc(*q(u, v), 0.55, "gold")
    for s in (-1, 1):
        p.disc(*q(s * (a + 5.5), 0), 3, "bright", "dark", 0.4)
        p.disc(*q(s * (a + 5.5), 0), 1.3, "dark")


def grille(p, x, z, r):
    p.box(x - r - 6, z - r - 6, x + r + 6, z + r + 6, ZINC2, 14)
    p.disc(x, z, r, "void")
    for q in (r * 0.95, r * 0.66, r * 0.36):
        pts = [(x + q * math.cos(t * math.pi / 24), z + q * math.sin(t * math.pi / 24)) for t in range(49)]
        p.line(pts, "steel", 1.5)
    for t in range(8):
        a = t * math.pi / 4
        p.line([(x + r * 0.36 * math.cos(a), z + r * 0.36 * math.sin(a)), (x + r * math.cos(a), z + r * math.sin(a))], "steel", 1.5)  # fmt: skip
    for sx in (-1, 1):
        for sz in (-1, 1):
            screw(p, x + sx * r * 0.98, z + sz * r * 0.98, 3)


def thin_back():
    """Back of a thin node, figure 3-2: J5, four card brackets, the fan and the plate of the serial and Ethernet connectors."""
    w, h = lay.BODY[:2]
    p = Pic(w, h, K, ZINC)
    p.box(9, 34, 27, 128, ZINC2, 0.5, "dark", 0.5)
    p.text("J5", 18, 133, 7, "ink")
    dsub(p, 18, 98, 22, True)
    screw(p, 18, 42, 4)
    for i in range(16):
        p.box(41, 48 + i * 6.3, 63, 51.6 + i * 6.3, "void", 1.6)
    p.box(68, 118, 74, 127, "void", 0.5)
    for i in range(12):
        p.box(81 + i * 6.4, 112, 84.6 + i * 6.4, 128, "void", 1.6)
    for i in range(4):
        x = 78 + i * 21.2
        p.box(x, 8, x + 18, 101, "steel", 0.5, "dark", 0.6)
        p.text(f"J{i + 1}", x + 9, 105, 6, "ink")
        screw(p, x + 9, 16, 4)
    grille(p, 225, 86, 40)
    p.box(5, 6, 66, 31, "steel", 0.5, "dark", 0.5)
    dsub(p, 36, 18, 26)
    p.box(163, 2, 280, 36, "steel", 0.5, "dark", 0.6)
    dsub(p, 204, 24, 24)
    dsub(p, 255, 20, 8, True)
    return p


def wide_back():
    """Back of a wide node, figure 3-18: fan at the left, eight card brackets in the perforated wall."""
    w, h = lay.WIDE_BODY[:2]
    p = Pic(w, h, K, ZINC)
    p.honey(8, 6, w - 8, h - 6, 9.4, 3)
    p.box(24, 10, 158, 150, ZINC2, 1, "dark", 0.7)
    p.honey(30, 14, 152, 146, 9.4, 3)
    p.disc(91, 80, 23, ZINC2)
    p.box(184, 18, 420, 134, "dark", 0.5, "steel", 1)
    for i in range(3):
        p.box(188 + i * 19, 74, 204 + i * 19, 130, ZINC, 0.5, "dark", 0.6)
    p.box(186, 22, 246, 68, ZINC2, 0.5, "dark", 0.6)
    for i in range(8):
        x = 250 + i * 21
        p.box(x, 20, x + 18, 130, "steel", 0.5, "dark", 0.6)
        screw(p, x + 9, 28, 3.6)
    p.box(442, 60, 486, 128, ZINC, 0.5)
    dsub(p, 458, 92, 24, True)
    p.box(490, 66, 518, 122, ZINC, 0.5)
    dsub(p, 504, 94, 8, True)
    for x in (12, w - 12):
        screw(p, x, 92, 4)
    return p


def switch_face():
    """SP Switch, two units high: handles, breaker and the pair of lamps at the left, slots for the five fans."""
    w, h = lay.SWITCH
    p = Pic(w, h, K, RACK)
    p.box(86, 12, w - 30, h - 12, "dark", 1, "black2", 1)
    for i in range(76):
        p.box(92 + i * 6.3, 17, 95.4 + i * 6.3, h - 17, "void", 1.4)
    breaker(p, 54, 26, 74, 60)
    lamp_holes(p, *[(w / 2 + x, z) for x, z in (lay.SWITCH_GREEN, lay.SWITCH_YELLOW)])
    for x in (9, w - 9):
        for z in (14, h - 14):
            screw(p, x, z, 4.2)
    return p


def switch_back():
    """Bulkhead with a row of upright connectors."""
    w, h = lay.SWITCH
    p = Pic(w, h, K, ZINC)
    for i in range(34):
        x = 30 + i * 13.6
        p.box(x, 18, x + 9.6, h - 14, "steel", 1)
        p.box(x + 2, 22, x + 7.6, h - 18, "ink", 0.6)
        p.disc(x + 4.8, 14, 1.6, "dark")
    p.box(502, 18, 590, h - 14, ZINC2, 0.5, "dark", 0.6)
    dsub(p, 545, 44, 15)
    return p


def power_back():
    """Rear of the power unit, figure 1-7: power control card, frame supervisor card, rows of connectors, the mains socket."""
    w, h = lay.POWER
    p = Pic(w, h, K, ZINC)
    c = w / 2
    p.box(22, 116, 48, 250, "steel", 0.5, "dark", 0.7)
    for i, s in enumerate(("AUX", "AUX", "MAIN", "MAIN")):
        p.disc(36, 214 - i * 18, 5.6, "ink", "grey", 1)
        p.text(s, 27, 214 - i * 18, 3, "ink", turn=90)
    p.box(c + lay.SUPPLY_LAMPS[0][0] - 28, 100, c + lay.SUPPLY_LAMPS[0][0] + 10, 250, "steel", 0.5, "dark", 0.7)
    for x, z in lay.SUPPLY_LAMPS:
        p.disc(c + x, z, 2.6, "void")
    dsub(p, c - 214, 145, 25, True)
    for i, s in enumerate("J7 J8 J5 J21 J22 J23 J24 J1 J2 J3 J4".split()):
        x = 34 + i * 20 + (18 if i > 6 else 0)
        dsub(p, x, 60, 15, True)
        p.text(s, x, 88, 5, "ink")
    dsub(p, 126, 238, 9, True)
    p.box(148, 228, 164, 248, "ink", 1, "steel", 1)
    for i in range(3):
        p.disc(388 + i * 20, 240, 5, "dark", "bright", 1.2)
        p.text(f"{i + 1}", 388 + i * 20, 226, 5, "ink")
    p.box(396, 30, 452, 196, ZINC2, 1, "dark", 1)
    p.text("AC-IN", 424, 184, 6, "ink")
    p.box(c + 227, 24, c + 241, 48, "dark", 1, "bright", 1)
    for x in (8, w - 8):
        for z in (12, h / 2, h - 12):
            screw(p, x, z, 3.4)
    return p


def power_face():
    """The three power modules and the blank fourth place."""
    w, h = lay.POWER
    p = Pic(w, h, K, RACK)
    for i in range(4):
        x = 12 + i * 142
        p.box(x, 8, x + 138, h - 8, ZINC, 1, "dark", 1)
        for z in (20, h - 20):
            screw(p, x + 8, z, 3.4)
            screw(p, x + 130, z, 3.4)
        if i == 3:
            continue
        p.honey(x + 28, 76, x + 112, 160, 8, 3)
        breaker(p, x + 90, 190, x + 114, 232)
        p.text("ABC"[i], x + 34, 214, 16, "ink")
    return p


def label():
    """The strip under the door: grey approval print too small to read, the maker's mark. The museum's barcode is left out."""
    p = Pic(700, 60, 3.6, ((22, 22, 24), 0.45, 0))
    for x0, z0, x1, z1, n, s in ((310, 12, 372, 50, 11, 1), (392, 40, 452, 50, 3, 2), (418, 14, 446, 34, 5, 3), (468, 40, 520, 50, 3, 4),
                                 (534, 36, 566, 50, 4, 5), (534, 14, 562, 32, 5, 6), (576, 12, 590, 32, 4, 7)):  # fmt: skip
        p.print_lines(x0, z0, x1, z1, n, ((126, 126, 126), 0.5, 0), s, 1.0)
    for x in (404, 454):
        p.disc(x, 25, 5.4, ((130, 130, 130), 0.5, 0))
        p.disc(x, 25, 4.3, ((22, 22, 24), 0.45, 0))
        p.text("UL", x, 25, 4, ((150, 150, 150), 0.5, 0))
    p.ibm(576, 40, 7, ((160, 160, 160), 0.5, 0))
    return p


def oval():
    """The plate on door and skirt: the mark and three lines, all turned up by thirty degrees."""
    w, h, _, _ = lay.OVAL[2], lay.OVAL[3], 0, 0
    k, side = 9 * 2, 110
    im = Image.new("RGB", (side * k, side * k), (42, 43, 46))
    d = ImageDraw.Draw(im)
    f = lambda s: art.font("Helvetica Neue:style=Medium", s * k * 1.38)  # noqa: E731
    for i, s in enumerate(("RS/6000 Scalable", "POWERparallel", "Systems")):
        d.text(
            ((side / 2 + 28.5) * k, (side / 2 + 7.5 + i * 6.4) * k), s, font=f(4.3), fill=(214, 214, 214), anchor="rs"
        )
    from machines.ibmz14.pic import ibm_bars

    for q in ibm_bars():
        d.polygon(
            [((side / 2 - 28 + u * 18.5) * k, (side / 2 + 0.5 - v * 18.5) * k) for u, v in q], fill=(236, 236, 236)
        )
    im = im.rotate(30, Image.BICUBIC)
    a, b = w / 2 * k, h / 2 * k
    c = side / 2 * k
    im = im.crop((round(c - a), round(c - b), round(c + a), round(c + b))).resize(
        (round(w * 9), round(h * 9)), Image.LANCZOS
    )
    return im, Image.new("RGB", im.size, (255, 100, 0))


def outlines(words, spec, squeeze):
    """Letters as polygons in units of the height of the capitals, holes included."""
    import numpy as np
    from skimage import measure

    f = art.font(spec, 400)
    _, y0, _, y1 = f.getbbox(words)
    im = Image.new("L", (round(f.getlength(words)) + 200, y1 - y0 + 20), 0)
    x = 10.0
    for c in words:  # set tight, with a clear gap between the words
        if c != " ":
            ImageDraw.Draw(im).text((x, 10 - y0), c, font=f, fill=255)
        x += 105 if c == " " else f.getlength(c) - 9
    cap = f.getbbox("P")
    cap, foot = cap[3] - cap[1], cap[3] - y0 + 10
    out = []
    for c in measure.find_contours(np.asarray(im, float), 127):
        c = measure.approximate_polygon(c, 1.6)[:-1]
        if len(c) > 2:
            out.append([[round((x - 10) / cap * squeeze, 4), round((foot - y) / cap, 4)] for y, x in c.tolist()])
    return out


def tile(path, metal, edge):
    """Perforated sheet: 4 x 7 holes of 3 mm, staggered, 4.76 mm between rows (3/16 inch, measured in the flash photograph)."""
    n, ss = 512, 3
    px, pz = n * ss / 4, n * ss / 7
    im = Image.new("RGBA", (n * ss, n * ss), (*edge, 255))
    d = ImageDraw.Draw(im)
    a = 1.48 / lay.HOLE[1] * pz
    b = a * (px / (lay.HOLE[0])) / (pz / lay.HOLE[1])
    for r, c in ((1.17, metal), (1.0, None)):
        for i in range(-1, 5):
            for j in range(-1, 8):
                for u, v in ((0.25, 0.25), (0.75, 0.75)):
                    x, z = (i + u) * px, (j + v) * pz
                    box = (x - b * r, z - a * r, x + b * r, z + a * r)
                    d.ellipse(
                        box, fill=(*(tuple(int(q * 0.55) for q in metal) if r > 1 else edge), 255 if r > 1 else 0)
                    )
    im.resize((n, n), Image.LANCZOS).save(path)


def artwork(a):
    sheet, shine = art.Atlas(*SIZE), art.Atlas(*SIZE)
    pics = {
        "thin_l": thin_face(False), "thin_r": thin_face(True), "wide": wide_face(), "thin_back": thin_back(), "wide_back": wide_back(), "switch": switch_face(),
        "switch_back": switch_back(), "power_back": power_back(), "power": power_face(), "label": label(),
    }  # fmt: skip
    done = {n: p.done() for n, p in pics.items()} | {"oval": oval()}
    out = {}
    for n in sorted(done, key=lambda n: -done[n][0].height):
        out[n] = [sheet.add(done[n][0].convert("RGBA")), done[n][0].size]
        shine.add(done[n][1].convert("RGBA"))
    flat = {}
    for n, c in FLAT.items():
        col, r, m = look(c)
        x0, y0, x1, y1 = sheet.add(Image.new("RGBA", (24, 24), (*col, 255)))
        shine.add(Image.new("RGBA", (24, 24), (255, round(r * 255), round(m * 255), 255)))
        flat[n] = [(x0 + x1) / 2, (y0 + y1) / 2]
    sheet.im.convert("RGB").save(f"{a}/deepblue_print.png")
    shine.im.convert("RGB").save(f"{a}/deepblue_shine.png")
    tile(f"{a}/deepblue_mesh.png", (50, 50, 52), (50, 50, 52))
    tile(f"{a}/deepblue_mesh2.png", (196, 188, 168), (196, 188, 168))
    return {"db": out, "db_flat": flat, "db_name": outlines("RS/6000 SP", "Bodoni 72:style=Bold", 1.0)}
