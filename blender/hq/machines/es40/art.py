"""Printed matter of the AlphaServer ES40, drawn (never copied) after the photos in sources.md."""

import math

import art
import ports as pt
from machines.ultra20 import ports_art as upa

RED = (203, 46, 48)
SHEET = (133, 138, 135)  # zinc of the chassis, as the material `plate`

# COMPAQ wordmark: outlines traced from a straight-on print of it, y down, 192 units tall without the tail.
# Each point is (x, y, corner radius); a letter is its outline and, if it has one, its counter.
LOGO = [
    ([(180, 556, 42), (331, 556, 5), (318, 602, 3), (222, 602, 26), (190, 706, 20), (291, 702, 5), (279, 748, 4), (128, 748, 46)], None),
    ([(348, 556, 44), (514, 556, 48), (460, 748, 44), (293, 748, 48)], [(394, 597, 18), (460, 597, 16), (423, 707, 18), (355, 707, 18)]),
    ([(529, 559, 12), (613, 559, 14), (634, 616, 6), (675, 559, 16), (748, 561, 4), (697, 748, 5), (639, 748, 5), (675, 636, 1), (609, 706, 9),
      (596, 706, 9), (577, 636, 1), (541, 748, 5), (481, 748, 5)], None),
    ([(778, 560, 14), (936, 560, 50), (900, 695, 60), (796, 695, 9), (780, 748, 5), (722, 748, 5)], [(823, 597, 8), (884, 597, 14), (864, 657, 20), (804, 657, 7)]),
    ([(1000, 562, 24), (1052, 562, 5), (1054, 748, 6), (1011, 748, 5), (1012, 708, 8), (952, 708, 10), (926, 748, 6), (875, 748, 5)],
     [(1012, 607, 3), (1012, 673, 5), (967, 673, 5)]),
    ([(1118, 562, 46), (1284, 562, 42), (1243, 710, 6), (1294, 711, 5), (1285, 753, 6), (1206, 750, 16), (1156, 778, 8), (1143, 766, 6), (1166, 748, 8),
      (1057, 748, 50)], [(1160, 597, 18), (1222, 597, 14), (1183, 700, 12), (1158, 716, 12), (1139, 707, 8), (1123, 704, 16)]),
]


# plain paints of the closed model that share the picture of the prints, so that a part that opens takes fewer draws
PAINT = {"shade": "#465564", "edge": "#28231e", "dark": "#17181a", "black": "#222326", "latch": "#7c2c2b", "teal": "#2fa58a", "lampoff": "#3b3c40", "ocplip": "#98a2b4"}


def rounded(p, seg=9):
    out, n = [], len(p)
    for i, (x, y, r) in enumerate(p):
        a, b = p[i - 1], p[(i + 1) % n]
        la, lb = math.hypot(a[0] - x, a[1] - y), math.hypot(b[0] - x, b[1] - y)
        ta, tb = min(r, la * 0.5), min(r, lb * 0.5)
        s, e = (x + (a[0] - x) * ta / la, y + (a[1] - y) * ta / la), (x + (b[0] - x) * tb / lb, y + (b[1] - y) * tb / lb)
        for k in range(seg + 1):
            q = k / seg
            out.append(tuple((1 - q) ** 2 * s[j] + 2 * q * (1 - q) * (x, y)[j] + q * q * e[j] for j in (0, 1)))
    return out


def compaq(k=1.3):
    """The wordmark, 1168 x 228 units."""
    ss = 3
    im = art.Image.new("L", (round(1172 * k * ss), round(230 * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for outer, inner in LOGO:
        for poly, fill in ((outer, 255), (inner, 0)):
            if poly:
                d.polygon([((x - 128) * k * ss, (y - 552) * k * ss) for x, y in rounded(poly)], fill=fill)
    im = im.resize((round(1172 * k), round(230 * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*RED, 0))
    out.putalpha(im)
    return out


def powered():
    """AlphaPowered sticker, 39 x 7 mm."""
    f = upa.Face(39, 7, (112, 44, 47), 16)
    f.box(0, -3.1, 39, 0.5, (90, 34, 37))
    t = art.text("AlphaPowered", "Lato:italic", 150, (232, 216, 212), 0, 1.0)
    t = t.crop(t.getbbox())
    t = t.resize((round(f.im.width * 30 / 39), round(f.im.height * 0.7)), art.Image.LANCZOS)
    im = f.im
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2 + 2))
    return f.done()


def nameplate():
    """ALPHASERVER ES40, white slanted capitals: 88 mm wide on the panel."""
    return art.text("ALPHASERVER ES40", "Nimbus Sans:bold:italic", 150, (238, 238, 232), 4)


def symbol(kind):
    """Symbols moulded in the panel: a lit edge above a shaded one."""
    f = upa.Face(9, 9, (90, 98, 116, 0), 14)
    for o, c in ((-0.16, (152, 160, 178, 255)), (0.1, (62, 69, 86, 255))):
        def at(x, z, o=o):
            return x + o, z + o
        def arc(a0, a1, r=2.5, c=c, at=at):
            f.line([at(r * math.cos(math.radians(a0 + (a1 - a0) * i / 28)), r * math.sin(math.radians(a0 + (a1 - a0) * i / 28))) for i in range(29)], c, 0.42)
        if kind == "power":
            arc(118, 422)
            f.line([at(0, 0.2), at(0, 3.4)], c, 0.42)
        elif kind == "halt":
            f.line([at(1.7, 2.0), at(-2.0, 2.0), at(-2.0, -0.6), at(-1.7, -1.7), at(-0.8, -2.4), at(0.4, -2.5), at(1.4, -1.9), at(1.9, -0.9)], c, 0.42)
            f.line([at(0.8, 3.1), at(2.1, 2.0), at(0.8, 0.9)], c, 0.42)
            f.dot(*at(1.8, -0.4), 0.7, c)
        else:
            arc(0, 360)
            f.line([at(-1.9, 1.2), at(1.9, 1.2), at(0, -2.1), at(-1.9, 1.2)], c, 0.42)
    return f.done()


def perforation(w, h, area, clear=(), k=5):
    """Punched sheet: round holes, 3.1 mm, in staggered rows 4.45 mm apart. `area` is x0, x1, y0, y1 in mm from the
    upper left corner, or a list of such boxes; `clear` are (x, y, r) that stay plain."""
    ss = 2
    im = art.Image.new("RGB", (round(w * k * ss), round(h * k * ss)), SHEET)
    d = art.ImageDraw.Draw(im)
    p, r, j, y = 4.45, 1.55, 0, 2.0
    while y < h - 1.5:
        x = 2.0 + (p / 2 if j % 2 else 0)
        while x < w - 1.5:
            if any(a <= x <= b and c <= y <= e for a, b, c, e in area) and all(math.hypot(x - a, y - b) > c for a, b, c in clear):
                q = [(x - r) * k * ss, (y - r) * k * ss, (x + r) * k * ss, (y + r) * k * ss]
                d.ellipse([q[0] - 1, q[1] + 2, q[2] + 1, q[3] + 5], fill=(164, 169, 165))
                d.ellipse(q, fill=(20, 20, 21))
            x += p
        y += p * 0.866
        j += 1
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def warning():
    """The two warning triangles on a power supply, attention and hot surface: symbols only."""
    f = upa.Face(26, 13, (230, 207, 46), 14)
    ink = (28, 27, 24)
    f.box(0, 0, 0.3, 13, ink)
    for x in (-6.5, 6.5):
        f.line([(x - 5, -4.2), (x + 5, -4.2), (x, 4.6), (x - 5, -4.2), (x + 5, -4.2)], ink, 0.9)
    f.line([(-6.5, 1.8), (-6.5, -1.2)], ink, 1.0)
    f.dot(-6.5, -2.7, 0.6, ink)
    for q in (-1.7, 0, 1.7):
        f.line([(6.5 + q + 0.35 * math.sin(i * 1.3), -2.0 + 0.4 * i) for i in range(8 if q == 0 else 6)], ink, 0.45)
    f.line([(3.9, -2.9), (9.1, -2.9)], ink, 0.5)
    return f.done()


def artwork(a):
    out = {}
    dt = art.Atlas(2048, 1024, pad=8)
    at = art.Atlas(2048, 2048, bg=(30, 31, 34, 255), pad=8)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("compaq", compaq())
    put("alphapowered", powered())
    put("name", nameplate())
    for s in ("power", "halt", "reset"):
        put("s_" + s, symbol(s))
    put("cross", upa.cross(16))
    put("smoke", art.Image.new("RGBA", (32, 32), (50, 44, 37, 186)))
    dt.im.save(f"{a}/es40_decals.png")
    # places in millimetres from the upper left corner of each print: es40_cage.PERF_A and PERF_B
    put("perf", perforation(235, 169, ((18.5, 231, 3.5, 50), (2, 231, 49, 164)), ((5, 91, 9.5),)), at)
    put("perf_b", perforation(193, 140, ((4, 188.5, 4, 135),)), at)
    put("warning", warning(), at)
    put("db25", pt.face_art(39.3, 8.7, pt.rows(25)), at)
    put("minidin", pt.minidin_art(9.6, 6), at)
    out["swatch"] = {}
    for name, color in PAINT.items():
        r = at.add(art.Image.new("RGB", (18, 18), color))
        out["swatch"][name] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/es40_prints.png")
    return out
