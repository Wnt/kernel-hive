"""Artwork of the Power Mac G5 (June 2004) and its desk set. Everything is drawn; labels carry no serial number.

Three pictures: `g5_sheet.png` opaque faces, plain colours, connector faces; `g5_decals.png` see-through prints;
`g5_perf.png` with `g5_perf_mr.png` and `g5_perf_n.png`, one tile of the hole pattern, two half pitches square, which repeats
without a seam because it holds nothing but the holes themselves."""

import math

import apple_art
import art

from machines.shared import apple_pro_input as pro

SANS = "Lato"
INK = (92, 95, 98)
GREY = (120, 123, 126)
HOLE = 1.5  # mm radius
TILE = (6.14, 5.732)  # mm
METAL = 0.62  # metalness of the aluminium
ROUGH = 0.35  # and its roughness
LIP = 0.5  # slope of the lip of a hole

SWATCH = {
    "white": "#e9eae8", "cream": "#dfdcc9", "pale": "#d5d8d9", "sock": "#33363a", "dark": "#17191c", "black": "#0b0c0e", "tongue": "#d8d9d6",
    "tongue_d": "#26282b", "gold": "#b99a55", "alu2": "#a9acaf", "well": "#5d6063", "pad": "#a9b0b8", "cable": "#e4e5e2", "k_cord": "#e4e5e2",
    "k_silver": "#c9cccd", "k_white": "#e9eae8", "k_dark": "#3a3d40", "ledoff": "#c4c7c6", "red": "#9c2a24", "grid": "#c2c3c4", "slope": "#8d9092", "plate": "#aeacb0", "bright": "#f0f2f2",
}  # fmt: skip


# --- hole pattern -------------------------------------------------------------


def perforation(a, n=256):
    """One tile: a hole in the middle and a quarter of one in each corner. Three pictures of it, colour, roughness with
    metalness, and the normals of the rounded lip. `g5_perf2*` stacks two: above, the full tile; below, the middle hole alone, for the
    cells beside a port, where the corner holes are missing."""
    for tag, kinds in (("", (True,)), ("2", (True, False))):
        h = n * len(kinds)
        col, mr, nor = (art.Image.new("RGB", (n, h)) for _ in range(3))
        pc, pm, pn = col.load(), mr.load(), nor.load()
        for y in range(h):
            full = kinds[y // n]
            spots = [(0.5, 0.5), (0, 0), (0, 1), (1, 0), (1, 1)] if full else [(0.5, 0.5)]
            for x in range(n):
                best = min((math.hypot(((x + 0.5) / n - u) * TILE[0], ((y % n + 0.5) / n - v) * TILE[1]), u, v) for u, v in spots)
                r, u, v = best
                dx, dy = ((x + 0.5) / n - u) * TILE[0], ((y % n + 0.5) / n - v) * TILE[1]
                k = min(1.0, max(0.0, (r - HOLE) / 0.024 + 0.5))  # 1 is metal
                deep = (9, 10, 11)
                if r < HOLE and math.hypot(dx, dy + 0.3) > HOLE and dy < 0:  # upper wall of the hole, a little lighter
                    deep = (26, 27, 28)
                if r < HOLE and math.hypot(dx, dy - 0.3) > HOLE and dy > 0:
                    deep = (112, 114, 116)
                pc[x, y] = tuple(round(d + (255 - d) * k) for d in deep)
                pm[x, y] = (255, round(235 + (ROUGH * 255 - 235) * k), round(METAL * 255 * k))
                s = LIP * (1 - (r - HOLE) / 0.3) if HOLE < r < HOLE + 0.3 else 0.0
                q = (-dx / r * s, dy / r * s) if s else (0.0, 0.0)
                pn[x, y] = (round(127.5 + 127.5 * q[0]), round(127.5 + 127.5 * q[1]), round(127.5 + 127.5 * math.sqrt(1 - q[0] ** 2 - q[1] ** 2)))
        for im, s in ((col, ""), (mr, "_mr"), (nor, "_n")):
            im.save(f"{a}/g5_perf{tag}{s}.png")


# --- icons: square pictures, ink on nothing -------------------------------------


def pic(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    return im, art.ImageDraw.Draw(im), (*ink, 255)


def small(fn):
    """Draw at four times the size and scale down."""

    def run(s=96, ink=INK):
        return fn(s * 4, ink).resize((s, s), art.Image.LANCZOS)

    return run


@small
def firewire(s, ink):
    """Ring with three arms, each a row of strokes; the upper right one ends in a lozenge."""
    im, d, f = pic(s, ink)
    cx, cy, r, w = s * 0.5, s * 0.52, s * 0.105, round(s * 0.055)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=f, width=w)
    for ang, marks in ((-45, ((0.2, 0.06), (0.29, 0.075))), (-135, ((0.2, 0.06), (0.3, 0.075), (0.4, 0.09))), (90, ((0.2, 0.06), (0.3, 0.075), (0.4, 0.09)))):
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for k, b in marks:
            x, y, b = cx + ux * k * s, cy + uy * k * s, s * b
            d.line((x - uy * b, y + ux * b, x + uy * b, y - ux * b), fill=f, width=w)
    x, y, b = cx + 0.42 * s * 0.707, cy - 0.42 * s * 0.707, s * 0.1
    d.polygon([(x, y - b), (x + b, y), (x, y + b), (x - b, y)], fill=f)
    return im


@small
def usb(s, ink):
    """Trident standing up, ball at the foot."""
    im, d, f = pic(s, ink)
    c, w = s * 0.5, round(s * 0.05)
    d.line((c, s * 0.14, c, s * 0.86), fill=f, width=w)
    d.polygon([(c - s * 0.07, s * 0.18), (c, s * 0.03), (c + s * 0.07, s * 0.18)], fill=f)
    r = s * 0.075
    d.ellipse((c - r, s * 0.82, c + r, s * 0.82 + 2 * r), fill=f)
    d.line([(c, s * 0.74), (c - s * 0.2, s * 0.58), (c - s * 0.2, s * 0.42)], fill=f, width=w, joint="curve")
    d.ellipse((c - s * 0.2 - r * 0.8, s * 0.42 - 1.6 * r, c - s * 0.2 + r * 0.8, s * 0.42), fill=f)
    d.line([(c, s * 0.62), (c + s * 0.2, s * 0.46), (c + s * 0.2, s * 0.34)], fill=f, width=w, joint="curve")
    d.rectangle((c + s * 0.2 - r * 0.75, s * 0.34 - 1.5 * r, c + s * 0.2 + r * 0.75, s * 0.34), fill=f)
    return im


@small
def airport(s, ink):
    """Four arcs over a dot."""
    im, d, f = pic(s, ink)
    c, y = s * 0.5, s * 0.8
    d.pieslice((c - s * 0.1, y - s * 0.1, c + s * 0.1, y + s * 0.1), 225, 315, fill=f)
    for i in (1, 2, 3):
        r = s * (0.1 + 0.17 * i)
        d.arc((c - r, y - r, c + r, y + r), 225, 315, fill=f, width=round(s * 0.085))
    return im


@small
def bluetooth(s, ink):
    im, d, f = pic(s, ink)
    c, w = s * 0.5, round(s * 0.07)
    d.line([(s * 0.29, s * 0.3), (s * 0.71, s * 0.68), (c, s * 0.9), (c, s * 0.1), (s * 0.71, s * 0.32), (s * 0.29, s * 0.7)], fill=f, width=w, joint="curve")
    return im


@small
def speaker(s, ink):
    im, d, f = pic(s, ink)
    d.polygon([(s * 0.05, s * 0.38), (s * 0.18, s * 0.38), (s * 0.38, s * 0.18), (s * 0.38, s * 0.82), (s * 0.18, s * 0.62), (s * 0.05, s * 0.62)], fill=f)
    for r in (0.2, 0.34, 0.48):
        d.arc((s * (0.4 - r), s * (0.5 - r), s * (0.4 + r), s * (0.5 + r)), -48, 48, fill=f, width=round(s * 0.065))
    return im


@small
def linein(s, ink):
    """Two triangles pointing at a ring."""
    im, d, f = pic(s, ink)
    c = s * 0.5
    d.ellipse((c - s * 0.2, c - s * 0.2, c + s * 0.2, c + s * 0.2), outline=f, width=round(s * 0.065))
    for q in (-1, 1):
        d.polygon([(c + q * s * 0.47, c - s * 0.24), (c + q * s * 0.2, c), (c + q * s * 0.47, c + s * 0.24)], fill=f)
    return im


@small
def ethernet(s, ink):
    im, d, f = pic(s, ink)
    c, w, r = s * 0.5, round(s * 0.065), s * 0.045
    for q in (-1, 1):
        d.line([(c + q * s * 0.27, c - s * 0.2), (c + q * s * 0.46, c), (c + q * s * 0.27, c + s * 0.2)], fill=f, width=w, joint="curve")
    for q in (-1, 0, 1):
        d.ellipse((c + q * s * 0.14 - r, c - r, c + q * s * 0.14 + r, c + r), fill=f)
    return im


@small
def phone(s, ink):
    """Handset lying aslant with three dots leaving it."""
    im, d, f = pic(s, ink)
    d.arc((s * 0.16, -s * 0.18, s * 1.06, s * 0.72), 96, 172, fill=f, width=round(s * 0.13))
    d.line((s * 0.14, s * 0.2, s * 0.3, s * 0.34), fill=f, width=round(s * 0.17))
    d.line((s * 0.5, s * 0.7, s * 0.66, s * 0.86), fill=f, width=round(s * 0.17))
    for i in range(3):
        x, y, r = s * (0.52 + 0.14 * i), s * (0.44 - 0.14 * i), s * 0.05
        d.ellipse((x - r, y - r, x + r, y + r), fill=f)
    return im


@small
def headphones(s, ink):
    im, d, f = pic(s, ink)
    d.arc((s * 0.14, s * 0.1, s * 0.86, s * 0.86), 172, 368, fill=f, width=round(s * 0.08))
    for x in (0.12, 0.66):
        d.rounded_rectangle((s * x, s * 0.5, s * (x + 0.22), s * 0.9), s * 0.05, fill=f)
    return im


@small
def power(s, ink):
    im, d, f = pic(s, ink)
    c, r, w = s / 2, s * 0.36, round(s * 0.085)
    d.arc((c - r, c - r, c + r, c + r), -56, 236, fill=f, width=w)
    d.rounded_rectangle((c - w / 2, s * 0.08, c + w / 2, s * 0.5), w / 2, fill=f)
    return im


@small
def sun(s, ink):
    im, d, f = pic(s, ink)
    c, w = s / 2, round(s * 0.06)
    d.ellipse((c - s * 0.17, c - s * 0.17, c + s * 0.17, c + s * 0.17), outline=f, width=w)
    for i in range(8):
        a = math.pi * i / 4
        d.line((c + math.cos(a) * s * 0.27, c + math.sin(a) * s * 0.27, c + math.cos(a) * s * 0.42, c + math.sin(a) * s * 0.42), fill=f, width=w)
    return im


def sign(plus):
    @small
    def fn(s, ink):
        im, d, f = pic(s, ink)
        c, w = s / 2, s * 0.05
        d.rectangle((s * 0.2, c - w, s * 0.8, c + w), fill=f)
        if plus:
            d.rectangle((c - w, s * 0.2, c + w, s * 0.8), fill=f)
        return im

    return fn


@small
def monitor(s, ink):
    """Screen between two strokes, beside the video sockets."""
    im, d, f = pic(s, ink)
    w = round(s * 0.06)
    d.rectangle((s * 0.26, s * 0.3, s * 0.74, s * 0.7), outline=f, width=w)
    for x in (0.08, 0.92):
        d.line((s * x, s * 0.28, s * x, s * 0.72), fill=f, width=w)
    return im


@small
def lock(s, ink):
    im, d, f = pic(s, ink)
    d.rounded_rectangle((s * 0.24, s * 0.44, s * 0.76, s * 0.9), s * 0.05, fill=f)
    d.arc((s * 0.33, s * 0.12, s * 0.67, s * 0.62), 180, 360, fill=f, width=round(s * 0.09))
    d.line((s * 0.375, s * 0.36, s * 0.375, s * 0.5), fill=f, width=round(s * 0.09))
    d.line((s * 0.625, s * 0.36, s * 0.625, s * 0.5), fill=f, width=round(s * 0.09))
    return im


@small
def cross(s, ink):
    im, d, f = pic(s, ink)
    d.rectangle((s * 0.42, s * 0.08, s * 0.58, s * 0.92), fill=f)
    d.rectangle((s * 0.08, s * 0.42, s * 0.92, s * 0.58), fill=f)
    return im


LEAF = ((520, 268), (523, 180), (566, 116), (672, 70), (672, 134), (636, 200), (588, 246))  # TRACED from the side of an A1047


def apple(n, ink):
    """One-colour apple: the body Apple has used since 1977, the pointed leaf of this case."""
    im = art.Image.new("L", (n * 4, n * 4), 0)
    d, k = art.ImageDraw.Draw(im), n * 4 / 1000
    for pts in (apple_art.smooth(apple_art.BODY, (0, 5, 10)), apple_art.smooth(LEAF, (0, 3))):
        d.polygon([(x * k, y * k) for x, y in pts], fill=255)
    out = art.Image.new("RGBA", (n, n), (*ink, 0))
    out.putalpha(im.resize((n, n), art.Image.LANCZOS))
    return out


def spin(n=220):
    """Glints of a turned disc: soft bright and dark wedges round the middle."""
    im = art.Image.new("RGBA", (n, n), (0, 0, 0, 0))
    px = im.load()
    for y in range(n):
        for x in range(n):
            dx, dy = x + 0.5 - n / 2, y + 0.5 - n / 2
            r = math.hypot(dx, dy) / (n / 2)
            if r < 1:
                t = math.atan2(dy, dx)
                w = math.cos(2 * t + 0.35) * 0.7 + math.cos(6 * t) * 0.3
                c = 158 + 78 * w - (22 if abs(r - 0.36) < 0.025 else 0)
                px[x, y] = (round(c * 0.95), round(c * 0.99), round(min(255, c * 1.03)), round(255 * min(1, (1 - r) * 14)))
    d, k = art.ImageDraw.Draw(im), n / 2
    for w, f in ((13, (96, 104, 112, 255)), (8, (244, 247, 249, 255))):  # the sign: pale with a darker edge
        d.arc((k - 27, k - 27, k + 27, k + 27), -58, 238, fill=f, width=w)
        d.rounded_rectangle((k - w / 2, k - 34 - (w - 8) / 2, k + w / 2, k - 2 + (w - 8) / 2), w / 2, fill=f)
    return im


def numeral(s, n=64):
    """Number of a card slot: pale on a grey disc."""
    im = art.Image.new("RGBA", (n * 4, n * 4), (92, 92, 96, 0))
    art.ImageDraw.Draw(im).ellipse((4, 4, n * 4 - 5, n * 4 - 5), fill=(92, 92, 96, 255))
    im = im.resize((n, n), art.Image.LANCZOS)
    w = art.text(s, "Lato:bold", round(n * 0.62), (222, 224, 226))
    im.alpha_composite(w, (round((n - w.width) / 2), round((n - w.height) / 2)))
    return im


def door_slit(w=163.33, h=25.79, k=7):
    """Slit round the optical door, 1 mm of nothing outside it: a thin grey line."""
    s = k * 3
    im = art.Image.new("L", (round((w + 2) * s), round((h + 2) * s)), 0)
    d = art.ImageDraw.Draw(im)
    for g, r, v in ((0.0, 1.6, 255), (0.32, 1.3, 0)):
        d.rounded_rectangle(((1 + g) * s, (1 + g) * s, (w + 1 - g) * s, (h + 1 - g) * s), r * s, fill=v)
    im = im.resize((im.width // 3, im.height // 3), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (58, 60, 63, 0))
    out.putalpha(im.point(lambda v: round(v * 0.85)))
    return out


def approvals(n=52):
    """Row of approval signs beside the rating plate: a triangle with a tick, a double-framed word, two pairs of letters,
    an exclamation mark in a ring, and letters in a ring."""
    im = art.Image.new("RGBA", (n * 13, n), (92, 92, 96, 0))
    d, f = art.ImageDraw.Draw(im), (92, 92, 96, 255)
    d.line([(n * 0.1, n * 0.88), (n * 0.5, n * 0.12), (n * 0.9, n * 0.88), (n * 0.1, n * 0.88)], fill=f, width=n // 11, joint="curve")
    d.line([(n * 0.36, n * 0.6), (n * 0.48, n * 0.74), (n * 0.66, n * 0.46)], fill=f, width=n // 14)
    for i, r in ((0.0, 0.14), (0.1, 0.1)):
        d.rounded_rectangle((n * (1.9 + i), n * (0.12 + i), n * (3.1 - i), n * (0.9 - i)), n * r, outline=f, width=n // 22)
    w = art.text("VCI", "Lato:bold", round(n * 0.42), f[:3])
    im.alpha_composite(w, (round(n * 2.5 - w.width / 2), round(n * 0.51 - w.height / 2)))
    for s, x, size, ring in (("FC", 4.3, 0.95, 0), ("CE", 7.3, 0.95, 0), ("!", 9.4, 0.7, 0.46), ("SP", 12.2, 0.5, 0.42)):
        w = art.text(s, "Lato:bold", round(n * size), f[:3])
        im.alpha_composite(w, (round(n * x - w.width / 2), round(n * 0.5 - w.height / 2)))
        if ring:
            d.ellipse((n * (x - ring), n * (0.5 - ring), n * (x + ring), n * (0.5 + ring)), outline=f, width=n // 14)
    return im


# --- connector faces ------------------------------------------------------------


def dvi(k=26, w=24.0, h=8.4):
    """DVI-I dual link: three rows of eight wells and the cross blade with four wells round it, at the viewer's right."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (232, 232, 228))
    d = art.ImageDraw.Draw(im)

    def well(x, y, a=1.05, b=1.05):
        x, y = (w / 2 + x) * k, (h / 2 - y) * k
        d.rectangle((x - a * k / 2, y - b * k / 2, x + a * k / 2, y + b * k / 2), fill=(24, 24, 26))

    for j in range(3):
        for i in range(8):
            well(-10.2 + i * 1.905, (1 - j) * 1.905)
    well(8.0, 0, 5.6, 0.75)
    for x in (-1, 1):
        for y in (-1, 1):
            well(8.0 + x * 1.35, y * 1.35)
    return im


def adc(k=26, w=31.4, h=8.2):
    """Apple Display Connector: thirty wells, four large ones round a cross at the viewer's right."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (232, 232, 228))
    d = art.ImageDraw.Draw(im)

    def well(x, y, a, b):
        x, y = (w / 2 + x) * k, (h / 2 - y) * k
        d.rectangle((x - a * k / 2, y - b * k / 2, x + a * k / 2, y + b * k / 2), fill=(24, 24, 26))

    for j in range(3):
        for i in range(10):
            well((i - 4.5) * 2.05 - 3.6, (1 - j) * 2.2, 1.1, 1.2)
    for x in (-1, 1):
        for y in (-1, 1):
            well(11.2 + x * 1.55, y * 1.7, 2.0, 2.2)
    return im


# --- wording --------------------------------------------------------------------


def lines(rows, k, ink=INK, spec=SANS, step=1.3, align="c"):
    """Rows of (cap size mm, text); k pixels a millimetre."""
    pics = [art.text(s, spec, round(h * k), ink, 1) for h, s in rows]
    w = max(p.width for p in pics)
    im = art.Image.new("RGBA", (w, round(sum(h * step for h, _ in rows) * k + 0.6 * k)), (*ink, 0))
    y = 0.0
    for (h, s), p in zip(rows, pics, strict=True):
        top = art.font(spec, round(h * k)).getbbox(s)[1]
        im.alpha_composite(p, ({"c": (w - p.width) // 2, "l": 0, "r": w - p.width}[align], max(0, round(y + top - 0.12 * h * k))))
        y += h * step * k
    return im


def keys():
    """109 keys, US layout: the Pro Keyboard's, with the wide esc and F13 and the function row of the A1048."""
    kb, w = pro.kb, "t"
    ks = [k for k in pro.keys() if k.y > 1]

    def word(s):
        return [(w, 1.1, 12.0, 3.0, s)]

    def ic(fn, s=4.2):
        return [("fn", 1.8, 7.8, s, fn)]

    top = [(1.5, word("esc")), *[(1, word(f"F{i}")) for i in range(1, 13)], (1.5, word("F13"))]
    ks += kb.row(0, 0, top, row=0)[0]
    n = 15 + pro.GAP
    ks += kb.row(n * kb.U, 0, [(1, word(f"F{i}")) for i in (14, 15, 16)], row=0)[0]
    vol = [(1, ic(pro._speaker(q))) for q in (1, 3, 0)]
    ks += kb.row((n + 3 + pro.GAP) * kb.U, 0, [*vol, (1, ic(pro._eject, 3.8))], row=0)[0]
    return ks


def artwork(a):
    out = {}
    perforation(a)
    at = art.Atlas(1024, 1024, bg=(150, 152, 155, 255), pad=6)
    dt = art.Atlas(2048, 2048, pad=6)

    late = []

    def put(name, p, atlas=dt):
        if atlas is dt:
            late.append((name, p))
        else:
            out[name] = (atlas.add(p), p.width / p.height)

    put("dvi", dvi(), at)
    put("adc", adc(), at)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/g5_sheet.png")
    put("apple_side", apple(700, (150, 150, 158)))
    put("apple_rear", apple(360, (172, 172, 178)))
    put("apple_front", apple(200, (196, 198, 200)))
    put("apple_white", apple(300, (150, 153, 156)))
    for n, f in (("firewire", firewire), ("usb", usb), ("airport", airport), ("bluetooth", bluetooth), ("speaker", speaker), ("linein", linein),
                 ("ethernet", ethernet), ("phone", phone), ("headphones", headphones), ("power", power), ("sun", sun), ("plus", sign(True)),
                 ("minus", sign(False)), ("monitor", monitor), ("lock", lock)):  # fmt: skip
        put(n, f(96, INK))
    put("cross", cross(64, (30, 32, 34)))
    put("out", art.text("out", "Lato:bold", 64, INK))
    put("in", art.text("in", "Lato:bold", 64, INK))
    put("optical", lines([(1.5, "optical"), (1.5, "audio")], 34, spec="Lato:bold", step=1.1))
    pale = (205, 212, 217)
    rating = ["Power Mac G5", "Designed by Apple in California", "Model No.: A1047  EMC No.: 1969", "100-120V~/200-240V~ 6.5A/3.5A", "50-60 Hz  Assembled in China"]
    put("rating", lines([(2.5, s) for s in rating], 20, pale, step=1.45, align="l"))
    fcc = ["This device complies with Part 15 of the FCC Rules. Operation is subject to two conditions: it may not cause harmful",
           "interference, and it must accept any interference received. This Class B digital apparatus",
           "complies with the Canadian Interference-Causing Equipment Regulations.",
           "Apparaten skall anslutas till jordat uttag."]  # fmt: skip
    put("fcc", lines([(2.0, s) for s in fcc], 12, (92, 92, 96), step=1.45, align="l"))
    put("approvals", approvals())
    put("door_slit", door_slit())
    put("spin", spin())
    put("cinema", lines([(3.0, "Cinema Display")], 24, GREY))
    put("cinema_low", lines([(3.0, "Designed by Apple in California   Model No. A1081")], 11, GREY))
    put("kbd_name", lines([(4.6, "Keyboard")], 24, GREY, spec="Lato:bold"))
    put("kbd_low", lines([(1.5, "Designed by Apple in California   Model No. A1048"), (1.5, "Rated 5V DC, 500mA max.")], 13, GREY, step=1.3))
    for i in range(1, 5):
        put(f"slot_{i}", numeral(str(i)))
    put("mouse_name", lines([(2.4, "Apple Mouse")], 24, GREY))
    put("mouse_apple", apple(260, (150, 153, 156)))

    def grey(name, p):  # the prints of the black mouse, in grey for the white one
        if name in ("pro_marks", "pro_low", "pro_top"):
            q = art.Image.new("RGBA", p.size, (*GREY, 0))
            q.putalpha(p.getchannel("A"))
            put(name, q)

    pro.prints(grey)
    for name, p in sorted(late, key=lambda q: -q[1].height):  # tall ones first, or the sheet runs out
        out[name] = (dt.add(p), p.width / p.height)
    dt.im.save(f"{a}/g5_decals.png")
    pro.ramp(a)
    out["keys"] = pro.kb.legends(keys(), f"{a}/g5_keys.png", (104, 108, 112), pro.FONT, pro.TOPCUT, 11.0, (2048, 2048))
    return out
