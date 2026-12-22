"""Silicon Graphics parts: Indy system unit, 17-inch monitor, granite AT-101 keyboard,
three-button mouse, IndyCam.

MEASURED  Indy 3 x 16 x 14 in and 17-inch monitor 16.1 x 15.7 x 17.7 in, SGI Indy product
          guide 1994 (archive.org), whole inches for the system unit.
          Monitor shape front and rear, control strip order and vent layout: figure 30
          "Sony GDM17E11 Monitor", SGI monitor guide (erikarn.github.io/sgi).
SCALED    front, seam, louvres and badges from Commons "SGI indy front.jpg" and "Silicon
          Graphics Indy.jpg"; rear panel from "SGI indy back.jpg"; right flank from seller
          photos; monitor front from Commons "SGI Indy CRT Keyboard Mouse.jpg"; keyboard
          (part 9500900) from deskthority.net "Sgi granite 101.jpg", scaled by the 19.05 mm
          key pitch; IndyCam from Commons "IndyCam (1993).jpg".
ESTIMATED monitor depths behind the bezel (axonometric drawing), stand depth, mouse size
          and all relief. The museum's keyboard has Ctrl outside and Alt inside.
"""

import math

import art
import geo
import keyboard as kb
import pipeline as pl
from parts import connector, mark

INK = (28, 28, 32)
W, D, H = 406.0, 356.0, 76.0

# INDY as brushed on the badge, outlined from the 1994 product guide; y runs down.
INDY = (
    ((105, 556), (78, 556), (64, 545), (61, 468), (107, 443), (97, 410), (116, 375), (108, 347),
     (130, 323), (134, 288), (168, 240), (161, 201), (204, 124), (196, 106), (205, 84), (239, 83),
     (280, 65), (330, 70), (356, 87), (362, 101), (362, 150), (349, 184), (310, 233), (307, 274),
     (283, 302), (263, 355), (246, 361), (212, 403), (187, 454), (150, 500), (144, 531)),
    ((593, 538), (568, 522), (554, 492), (617, 395), (635, 340), (636, 311), (670, 265), (681, 198),
     (714, 156), (681, 128), (682, 91), (705, 90), (727, 98), (741, 90), (783, 90), (885, 138),
     (933, 195), (963, 214), (987, 255), (1040, 313), (1058, 348), (1108, 391), (1125, 381),
     (1140, 325), (1180, 260), (1209, 192), (1259, 124), (1318, 99), (1341, 126), (1321, 137),
     (1291, 174), (1216, 302), (1205, 350), (1179, 390), (1179, 444), (1162, 470), (1171, 494),
     (1157, 510), (1073, 510), (1013, 473), (980, 441), (956, 399), (932, 398), (903, 339),
     (887, 334), (872, 320), (839, 262), (824, 257), (800, 235), (779, 254), (725, 349), (705, 357),
     (680, 410), (642, 448)),
    ((1578, 561), (1515, 550), (1482, 535), (1479, 517), (1498, 513), (1531, 522), (1579, 510),
     (1578, 464), (1588, 423), (1623, 320), (1633, 267), (1659, 206), (1658, 148), (1629, 137),
     (1590, 153), (1578, 140), (1589, 117), (1621, 106), (1648, 106), (1696, 80), (1710, 88),
     (1756, 79), (1792, 79), (1810, 87), (1880, 87), (1900, 96), (2017, 104), (2049, 129),
     (2086, 141), (2109, 163), (2132, 216), (2132, 276), (2142, 300), (2110, 370), (2061, 417),
     (2041, 427), (2025, 445), (2024, 456), (1927, 505), (1874, 526), (1855, 526), (1826, 544),
     (1802, 543), (1783, 553), (1594, 553)),
    ((2447, 686), (2408, 686), (2399, 677), (2400, 660), (2420, 630), (2466, 586), (2505, 492),
     (2505, 474), (2489, 453), (2478, 422), (2487, 401), (2486, 294), (2495, 271), (2477, 220),
     (2476, 177), (2457, 145), (2411, 125), (2387, 134), (2352, 134), (2343, 115), (2349, 107),
     (2458, 94), (2502, 68), (2541, 77), (2579, 103), (2583, 145), (2592, 165), (2583, 188),
     (2593, 215), (2593, 235), (2583, 256), (2592, 283), (2592, 350), (2584, 368), (2588, 395),
     (2644, 336), (2652, 310), (2680, 292), (2703, 224), (2728, 221), (2749, 163), (2768, 161),
     (2787, 146), (2812, 101), (2865, 75), (2901, 84), (2934, 77), (2922, 148), (2909, 152),
     (2862, 235), (2823, 253), (2795, 307), (2742, 356), (2732, 377), (2705, 393), (2697, 418),
     (2659, 456), (2641, 492), (2604, 527), (2579, 567), (2557, 580), (2518, 627), (2492, 642)),
)  # fmt: skip
INDY_D_HOLE = (
    (1640, 531), (1676, 521), (1730, 530), (1765, 504), (1796, 511), (1815, 496), (1824, 477),
    (1847, 486), (1882, 465), (1911, 437), (1927, 432), (1943, 405), (1967, 391), (2001, 337),
    (2017, 279), (2018, 244), (2027, 231), (2001, 165), (1985, 143), (1927, 119), (1877, 118),
    (1837, 141), (1805, 171), (1763, 262), (1728, 310), (1729, 326), (1707, 378), (1630, 492),
)  # fmt: skip


def cube_paths(r=1.0):
    """Centre lines of the cube logo in a circle of radius r: three bent bars, each closing
    a triangle on both sides."""
    s = 0.135  # half the spacing between neighbouring bars
    g, ln = s / math.cos(math.radians(30)), 0.80
    x1, y1 = -ln * math.cos(math.radians(30)), g + ln / 2
    y2 = y1 + (-s - x1) * math.tan(math.radians(30))
    half = [(-s, g + s * math.tan(math.radians(30)) + 0.03), (-s, y2), (x1, y1)]
    path = [*half, (0, g), *[(-x, y) for x, y in reversed(half)]]
    out = []
    for k in range(3):
        a = math.radians(120 * k)
        c, n = math.cos(a) * r, math.sin(a) * r
        out.append([(x * c - y * n, x * n + y * c) for x, y in path])
    return out


# --- artwork ---------------------------------------------------------------


def cube_flat(px, color):
    im = art.Image.new("L", (px * 4, px * 4), 0)
    d = art.ImageDraw.Draw(im)
    w = px * 4 * 0.053
    for path in cube_paths(px * 1.9):
        q = [(px * 2 + x, px * 2 - y) for x, y in path]
        d.line(q, fill=255, width=round(w * 1.85), joint="curve")
        for x, y in q[1:-1]:
            d.ellipse((x - w * 0.9, y - w * 0.9, x + w * 0.9, y + w * 0.9), fill=255)
    out = art.Image.new("RGBA", (px, px), (*color, 0))
    out.putalpha(im.resize((px, px), art.Image.LANCZOS))
    return out


def specks(path, base, dark, light, n=1024, mm=180.0, seed=3, dens=1.0):
    """Tileable granite: chips of two colours in a tinted ground. Multiplied by the
    material colour, so `base` is the ground's share of it."""
    import numpy as np

    rng = np.random.default_rng(seed)
    ss = 2
    im = art.Image.new("RGB", (n * ss, n * ss), base)
    d = art.ImageDraw.Draw(im)
    k = n * ss / mm
    for cols, count, lo, hi in ((dark, 2400, 0.10, 0.42), (light, 1900, 0.09, 0.30)):
        for _ in range(int(count * dens)):
            x, y = rng.uniform(0, n * ss, 2)
            r = (lo + (hi - lo) * rng.random() ** 3) * k
            c = cols[rng.integers(len(cols))]
            t = rng.uniform(0.35, 1.0)
            c = tuple(round(a + (b - a) * t) for a, b in zip(base, c, strict=True))
            pts = [
                (r * q * math.cos(a), r * q * math.sin(a))
                for a, q in zip(np.linspace(0, 6.28, 7)[:-1], rng.uniform(0.6, 1.3, 6), strict=True)
            ]
            for ox in (-n * ss, 0, n * ss):
                for oy in (-n * ss, 0, n * ss):
                    if abs(x + ox - n) < n + 40 and abs(y + oy - n) < n + 40:
                        d.polygon([(x + ox + a, y + oy + b) for a, b in pts], fill=c)
    im.resize((n, n), art.Image.LANCZOS).save(path)


def wordmark(s, px, ink):
    return art.text(s, "Nimbus Sans Narrow:bold:oblique", px, ink, squeeze=1.06)


def rear_icon(kind, px=64):
    """The rear panel's pictograms, black line art."""
    n = px * 4
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*INK, 255), n // 16

    def r(a, b, c, e, **k):
        d.rounded_rectangle((a * n, b * n, c * n, e * n), radius=n * 0.06, **k)

    if kind == "screen":
        r(0.05, 0.15, 0.95, 0.75, outline=f, width=w)
        d.line((0.3 * n, 0.88 * n, 0.7 * n, 0.88 * n), fill=f, width=w)
    elif kind == "mouse":
        r(0.2, 0.3, 0.8, 0.98, outline=f, width=w)
        d.line((0.2 * n, 0.55 * n, 0.8 * n, 0.55 * n), fill=f, width=w // 2)
        d.line((0.5 * n, 0.3 * n, 0.5 * n, 0.55 * n), fill=f, width=w // 2)
        d.line((0.5 * n, 0.3 * n, 0.55 * n, 0.12 * n, 0.75 * n, 0.05 * n), fill=f, width=w // 2)
    elif kind == "keys":
        r(0.02, 0.3, 0.98, 0.75, outline=f, width=w // 2)
        for i in range(3):
            y = (0.42 + 0.1 * i) * n
            d.line((0.12 * n, y, 0.88 * n, y), fill=f, width=w // 2)
    elif kind in "12":
        d.ellipse((0.08 * n, 0.08 * n, 0.92 * n, 0.92 * n), outline=f, width=w)
        d.text((0.5 * n, 0.52 * n), kind, font=art.font("Lato:bold", n * 0.6), fill=f, anchor="mm")
    elif kind == "phones":
        d.arc((0.15 * n, 0.15 * n, 0.85 * n, 0.95 * n), 180, 360, fill=f, width=w)
        d.ellipse((0.08 * n, 0.5 * n, 0.25 * n, 0.8 * n), fill=f)
        d.ellipse((0.75 * n, 0.5 * n, 0.92 * n, 0.8 * n), fill=f)
    elif kind == "mic":
        d.ellipse((0.35 * n, 0.05 * n, 0.65 * n, 0.5 * n), fill=f)
        d.arc((0.22 * n, 0.1 * n, 0.78 * n, 0.7 * n), 0, 180, fill=f, width=w)
        d.line((0.5 * n, 0.7 * n, 0.5 * n, 0.95 * n), fill=f, width=w)
    elif kind == "line":
        for i in range(3):
            q = 0.14 + 0.13 * i
            for a in (-45, 135):
                d.arc(((0.5 - q) * n, (0.5 - q) * n, (0.5 + q) * n, (0.5 + q) * n), a, a + 90, fill=f, width=w)
    elif kind == "cam":
        r(0.12, 0.42, 0.72, 0.85, fill=f)
        d.ellipse((0.1 * n, 0.08 * n, 0.42 * n, 0.42 * n), fill=f)
        d.ellipse((0.42 * n, 0.08 * n, 0.74 * n, 0.42 * n), fill=f)
        d.polygon([(0.72 * n, 0.62 * n), (0.95 * n, 0.45 * n), (0.95 * n, 0.82 * n)], fill=f)
    elif kind == "phone":
        d.pieslice((0.05 * n, 0.12 * n, 0.95 * n, 0.8 * n), 180, 360, fill=f)
        d.polygon([(0.3 * n, 0.4 * n), (0.7 * n, 0.4 * n), (0.85 * n, 0.88 * n), (0.15 * n, 0.88 * n)], fill=f)
    elif kind == "net":
        for a, b in ((0.2, 0.2), (0.8, 0.2), (0.5, 0.8)):
            d.rectangle(((a - 0.11) * n, (b - 0.11) * n, (a + 0.11) * n, (b + 0.11) * n), fill=f)
        d.line((0.05 * n, 0.5 * n, 0.95 * n, 0.5 * n), fill=f, width=w)
    elif kind == "par":
        r(0.05, 0.1, 0.95, 0.9, outline=f, width=w)
        d.line((0.25 * n, 0.25 * n, 0.5 * n, 0.75 * n), fill=f, width=w)
        d.line((0.5 * n, 0.25 * n, 0.75 * n, 0.75 * n), fill=f, width=w)
    elif kind == "scsi":
        d.polygon([(0.5 * n, 0.1 * n), (0.9 * n, 0.5 * n), (0.5 * n, 0.9 * n), (0.1 * n, 0.5 * n)], outline=f, width=w)
        d.line((0.35 * n, 0.5 * n, n, 0.5 * n), fill=f, width=w)
    return im.resize((px, px), art.Image.LANCZOS)


REAR_ICONS = "screen mouse keys 1 2 phones mic line cam phone net par scsi".split()
STRIP = ("RESET", "CTRL", "C.TEMP", "CONV.", "GEOM.", "SIZE", "CENT.", "SELECT", "POWER\nSAVING")


def type_plate():
    """Monitor's rating plate. Layout ESTIMATED: no legible photo; only facts printed."""
    im = art.Image.new("RGBA", (624, 180), (226, 224, 214, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((3, 3, 620, 176), outline=INK, width=2)
    rows = (("COLOR GRAPHIC DISPLAY", 30, 16), ("MODEL NO.  GDM-17E11", 26, 56), ("SONY CORPORATION", 22, 96),
            ("MADE IN JAPAN", 22, 126))  # fmt: skip
    for s, px, y in rows:
        d.text((20, y), s, font=art.font("Nimbus Sans", px), fill=(*INK, 255))
    d.rectangle((440, 90, 600, 160), outline=INK, width=2)
    return im


def artwork(a):
    white = (236, 238, 238)
    at = art.Atlas(2048, 1024)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    x0, y0 = 40, 50
    im = art.Image.new("L", (2934, 660), 0)
    d = art.ImageDraw.Draw(im)
    for p in INDY:
        d.polygon([(x - x0, y - y0) for x, y in p], fill=255)
    d.polygon([(x - x0, y - y0) for x, y in INDY_D_HOLE], fill=0)
    im = im.resize((800, 180), art.Image.LANCZOS)
    pic = art.Image.new("RGBA", im.size, (*white, 0))
    pic.putalpha(im)
    put("indy", pic)
    put("sgw", wordmark("SiliconGraphics", 120, white))
    put("sgk", wordmark("SiliconGraphics", 120, INK))
    put("silicon", wordmark("Silicon", 110, INK))
    put("graphics", wordmark("Graphics", 110, INK))
    put("cube", cube_flat(220, INK))
    for k in REAR_ICONS:
        put("r_" + k, rear_icon(k))
    grey = (74, 74, 72)
    for s in STRIP:
        rows = [art.text(t, "Nimbus Sans", 30, grey, 3) for t in s.split("\n")]
        w = max(r.width for r in rows)
        pic = art.Image.new("RGBA", (w, sum(r.height for r in rows)), (*grey, 0))
        y = 0
        for r in rows:
            pic.paste(r, (0, y))
            y += r.height
        put("m_" + s.split("\n")[0], pic)
    for s in ("Num\nLock", "Caps\nLock", "Scroll\nLock"):
        pic = art.Image.new("RGBA", (120, 84), (*INK, 0))
        art.ImageDraw.Draw(pic).multiline_text((4, 2), s, font=art.font("Nimbus Sans:italic", 34), fill=(*INK, 255))
        put("k_" + s.split("\n")[0], pic)
    im = art.Image.new("RGBA", (90, 420), (238, 238, 234, 255))  # serial number label
    d = art.ImageDraw.Draw(im)
    x = 90
    while x < 350:
        w = 2 + (x * 7919) % 5
        d.rectangle((22, x, 62, x + w), fill=INK)
        x += w + 2 + (x * 104729) % 4
    put("label", im)
    put("type", type_plate())
    at.im.save(f"{a}/sgi_decals.png")
    specks(f"{a}/speck_blue.png", (165, 165, 165), [(66, 40, 110), (52, 56, 84), (70, 62, 104)],
           [(255, 255, 235), (215, 255, 240)], seed=5, dens=1.5)  # fmt: skip
    specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)],
           [(255, 255, 255), (250, 250, 240)], seed=9)  # fmt: skip
    out["at101"] = kb.legends(at101_keys(), f"{a}/at101.png", (74, 74, 84), "Nimbus Sans:italic", TOPCUT)
    return out


def materials(a):
    g = {"grain": a}
    blue, gran = f"{a}/speck_blue.png", f"{a}/speck_gran.png"
    return {
        "blue": pl.material("blue", "#48a4dc", 0.56, speck=blue, normal=0.6, **g),
        "bluein": pl.material("blue_in", "#17486b", 0.7),
        "gran": pl.material("granite", "#bbbcb4", 0.56, speck=gran, **g),
        "kcase": pl.material("kcase", "#b3b6b3", 0.56, speck=gran, **g),
        "zinc": pl.material("zinc", "#c4c3bc", 0.42, 0.35, **g),
        "steel": pl.material("steel", "#c9c6bb", 0.3, 0.9),
        "gold": pl.material("gold", "#d3a02c", 0.35, 0.6),
        "chrome": pl.material("chrome", "#f4e9de", 0.3, 0.8),
        "dark": pl.material("dark", "#17171a", 0.6),
        "black": pl.material("black", "#232326", 0.42, **g),
        "cable": pl.material("cable", "#c3bfb0", 0.5),
        "ivory": pl.material("ivory", "#d9d6c6", 0.45),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sgi_decals.png", blend=True),
        "screen": pl.material("screen", "#14181c", 0.1),
        "tube": pl.material("tube", "#090b0d", 0.1),
        "plate": pl.material("plate", "#77786f", 0.5),
        "led": pl.material("led", "#3c5c46", 0.3),
        "key": pl.material("key", "#d6d2c5", 0.5, tex=f"{a}/at101.png"),
        "keymod": pl.material("keymod", "#9b9f9e", 0.5, tex=f"{a}/at101.png"),
    }


def wide(m, arts, name, w, at, *axes):
    """`mark` by the width of the print, which is what a photo gives."""
    return mark(m, arts, name, w / arts[name][1], at, *axes)


def badge(m, x, z, r, y):
    """Plated cube badge: round bars standing just proud of the case."""
    out = []
    for p in cube_paths(r * 0.93):
        out.append(geo.pipe("cube", [(x + a, z + b) for a, b in p], r * 0.112, y - r * 0.03, m["chrome"], 10, 0.9))
        geo.shade(out[-1], math.radians(50))
    return out


# --- system unit -----------------------------------------------------------


def seam(x, y):
    """Height of the slanting joint between lid and base."""
    return 26 + (x + 203) * 0.0553 + (y + D / 2) * 0.026


def system(m, arts):
    f, b = -D / 2, D / 2
    parts = []
    lid = [(-203, f), (196.5, f), (196.5, b + 5), (-203, b + 5)]
    base = [(-197, f), (-84, f), (203, f - 6), (199.5, b), (-197, b)]
    body = geo.hull("base", [(x, y, 2.5) for x, y in base], [(x, y, seam(x, y)) for x, y in base], m["blue"], 1.3)
    top = geo.hull("lid", [(x, y, seam(x, y) + 0.7) for x, y in lid], [(x, y, H) for x, y in lid], m["blue"], 1.5)
    core = [(-192, f + 4), (192, f + 4), (192, b - 4), (-192, b - 4)]
    parts.append(geo.hull("core", [(x, y, 20) for x, y in core], [(x, y, 62) for x, y in core], m["dark"]))
    # louvres: five in the lid, five in the base
    geo.cut(
        top,
        [geo.box("s", (107 if i < 4 else 113.5, 14, 2.3), (-144.2 if i < 4 else -141, f, 50.6 - 5.25 * i), None, 0) for i in range(5)],
        m["bluein"],
    )  # fmt: skip
    geo.cut(body, [geo.box("s", (104, 14, 2.2), (-136.4, f, 4.6 + 4.9 * i), None, 0) for i in range(5)], m["bluein"])
    # power button with its light pipe, volume triangles
    geo.cut(top, [geo.cylinder("s", 4.3, f - 5, f + 3, "y", None, (-172.7, 64.3), 28)], m["bluein"])
    geo.cut(top, [geo.box("s", (18, 5, 1.1), (-186.2, f, 63.8), None, 0)], m["bluein"])
    parts.append(geo.cylinder("pwr", 3.9, f + 0.3, f + 4, "y", m["black"], (-172.7, 64.3), 28, 0.4))
    parts.append(geo.box("pled", (6, 2, 0.9), (-181, f + 1.2, 63.9), m["dark"], 0))
    parts.append(geo.box("reset", (4.5, 2, 1.8), (-172.5, f + 1, 50.8), m["dark"], 0))
    for x, z, s in ((-121, 62.6, -1), (-106.6, 61.4, 1)):
        def tri(q):
            pts = [(-q, -q * 0.62), (q, -q * 0.62), (0, q * 1.08)]
            return [(x + a * s, z + c * s) for a, c in pts][:: 1]
        well = geo.prism("s", tri(7.2), "y", f - 4, f + 2, None)
        geo.cut(top, [well], m["dark"])
        parts.append(geo.prism("tri", tri(6.1), "y", f - 1.3, f + 3, m["black"], 0.8, 2))
    # floppy mouth in the right flank
    fl = f + 63
    geo.cut(top, [geo.box("s", (16, 97, 3.6), (196.5, fl, 52.5), None, 0)], m["dark"])
    geo.cut(top, [geo.box("s", (13, 33, 9), (196.5, fl - 1, 51.0), None, 0)], m["dark"])
    parts.append(geo.box("fd", (4, 86, 2.6), (191.5, fl, 53), m["black"], 0.3, 1))
    for y in (fl - 38, fl + 36):
        parts.append(geo.box("tick", (6, 2.2, 5), (199.6, y, seam(199, y) - 3), m["blue"], 0.6, 2))
    parts.append(geo.cylinder("dot", 0.9, 195, 202.7, "x", m["dark"], (fl + 28, 43), 10))
    slots = []
    for c in range(4):
        for r in range(6):
            slots.append(geo.box("s", (14, 24, 1.7), (201, b - 23 - 26.6 * c, 5 + 4.4 * r), None, 0))
    geo.cut(body, slots, m["dark"])
    geo.cut(top, [geo.box("s", (391, 30, 80), (0, b + 9, -12.3), None, 0)], m["blue"])
    geo.cut(body, [geo.box("s", (391, 30, 80), (0, b + 9, -4), None, 0)], m["blue"])
    parts += [body, top]
    yf = f - 0.25
    parts += badge(m, 104, 60, 9.0, f - 0.4)  # one Commons unit has it reglued further left
    parts.append(wide(m, arts, "indy", 48.5, (152.5, yf, 59.6)))
    base_y = f - 6 * (165 + 84) / 287 - 0.3
    parts.append(wide(m, arts, "sgw", 42.5, (164.5, base_y, 14), (1, -0.021, 0)))
    parts += rear(m, arts, b)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(geo.cylinder("foot", 9, 0, 3, "z", m["dark"], (sx * 170, sy * 145), 16))
    return parts


def rear(m, arts, b):
    """Metal rear, laid out in the pixels of "SGI indy back.jpg" (2353 wide). Seen from
    behind, so +x is on the left."""
    y = b
    p = []

    def X(px, row=1250):
        return -(px - 1127) * (0.180 + 0.006 * (row - 1100) / 300)

    def Z(py):
        return 4.2 + (1400 - py) * 0.207

    def slab(x0, x1, z0, z1, yy, mat, t=2.0, r=0.4):
        return geo.box("p", (abs(x1 - x0), t, z1 - z0), ((x0 + x1) / 2, yy - t / 2, z0), m[mat], r, 1)

    def flat(px, py, w, h, mat, out=0.3, r=0.3, t=2.5):
        return geo.box("p", (w, t, h), (X(px, py), y + out + 0.4 - t / 2, Z(py) - h / 2), m[mat], r, 1)

    def rnd(px, py, rad, mat, out, n=14, t=3):
        return geo.cylinder("r", rad, y + 0.4 - t, y + 0.4 + out, "y", m[mat], (X(px, py), Z(py)), n)

    def din(px, py):
        out = [rnd(px, py, 5.6, "steel", 0.9, 20), rnd(px, py, 4.5, "dark", 1.1, 18)]
        for a in (35, 90, 145, 215, 325):
            x, z = X(px, py) + 2.6 * math.cos(math.radians(a)), Z(py) + 2.6 * math.sin(math.radians(a))
            out.append(geo.box("pin", (1.1, 1, 1.1), (x, y + 1.2, z - 0.5), m["steel"], 0))
        return out

    def dsub(px, py, w, h, inner="dark", nuts=True, pins=0):
        out = [flat(px, py, w + 13, h + 3.5, "steel", 0.6, 0.5), flat(px, py, w, h, "steel", 5.4, 1.4, 7)]
        out.append(flat(px, py, w - 1.6, h - 1.8, inner, 5.7, 0.9, 7))
        if nuts:
            for s in (-1, 1):
                q = geo.cylinder("nut", 2.3, y, y + 5.5, "y", m["steel"], (X(px, py) + s * (w / 2 + 4), Z(py)), 6)
                out.append(q)
        for i in range(pins):
            x = X(px, py) + ((i + 0.5) / pins - 0.5) * (w - 6)
            for dz in (-1.3, 1.3):
                out.append(geo.box("pin", (1, 1, 1), (x + dz * 0.5, y + 6, Z(py) + dz - 0.5), m["steel"], 0))
        return out

    split = X(1646)
    p.append(slab(194.5, split + 0.5, 3.5, 67.4, y + 0.4, "zinc", 5))
    psu = slab(split - 0.5, -194.5, 3.5, 67.4, y + 0.4, "zinc", 3)
    vents = []
    for j, py in enumerate((1234, 1263, 1293, 1325, 1353, 1383)):
        for i, px in enumerate((1682, 1748, 1829, 1909, 1990, 2072, 2153)):
            if j > 1 and i < 2:
                continue
            w = 6 if i == 0 else 12.6
            vents.append(geo.box("s", (w, 8, 3.6), (X(px, py), y, Z(py) - 1.8), None, 0))
    geo.cut(psu, vents, m["dark"])
    p.append(psu)
    p.append(geo.box("in", (105, 2, 56), ((split - 194.5) / 2, y - 4.6, 6), m["dark"], 0))
    # mains inlet
    p.append(flat(1716, 1339, 22.5, 27.5, "black", 1.6, 1.6, 6))
    p.append(flat(1716, 1337, 17, 20, "dark", 1.9, 2.2, 6))
    for dx, dz in ((-3.6, -1.5), (3.6, -1.5), (0, 4.5)):
        p.append(geo.box("pin", (2, 3, 5.5), (X(1716, 1337) + dx, y + 1.4, Z(1337) + dz - 2.7), m["steel"], 0.2, 1))
    # option slots, their finger tabs and screws
    for a, c, h, s in ((126, 509, 98, 525), (644, 1035, 616, 1048)):
        p.append(slab(X(a, 1158), X(c, 1158), Z(1186), Z(1130), y + 1.0, "zinc", 1.5, 0.3))
        p.append(rnd(h, 1158, 5.6, "zinc", 0.45, 20, 1))
        p.append(rnd(s, 1168, 2.9, "steel", 1.8, 14))
    p += din(176, 1244)
    p += dsub(370, 1248, 37, 9.5, pins=0)
    for px in (281, 404, 440):
        p.append(rnd(px, 1262, 2.3, "gold", 5.9, 12))
        p.append(rnd(px, 1262, 1.0, "dark", 6.1, 8))
    for i in range(5):
        for dz in (-1.3, 1.3):
            x = X(312 + 14 * i, 1262)
            p.append(geo.box("pin", (1, 1, 1), (x, y + 6, Z(1258) + dz), m["steel"], 0))
    for px in (591, 647, 903, 958, 1014, 1070):
        p += [rnd(px, py, 2.3, "dark", 0.12, 14) for py in (1229, 1265)]
    p.append(flat(771, 1255, 41, 11, "steel", 1.0, 0.6))
    p += dsub(774, 1258, 24, 9, nuts=False, pins=8)
    for px in (158, 225, 292, 359, 427, 495):
        p.append(flat(px, 1301, 4.3, 1.4, "dark", 0.12, 0))
    for px in (197, 265, 331, 400, 467):
        p += [rnd(px, 1336, 3.7, "steel", 1.6, 18), rnd(px, 1336, 1.8, "dark", 1.8, 12)]
    p += [rnd(546, 1330, 4.4, "steel", 7.5, 18), rnd(546, 1330, 2.9, "gold", 7.8, 16), rnd(546, 1330, 1.2, "dark", 8, 10)]
    p += din(626, 1322)
    p += dsub(777, 1336, 24, 9, pins=10)
    for px in (954, 1067):
        p.append(flat(px, 1330, 15.5, 13.5, "steel", 0.7, 0.4))
        p.append(flat(px, 1330, 12.6, 8.6, "dark", 0.9, 0))
        p.append(flat(px, 1347, 5, 3.4, "dark", 0.9, 0))
    for px in (671, 719, 845, 893, 1010, 1116, 1276, 1323, 1370, 1481, 1527):
        p.append(rnd(px, 1379, 2.2, "dark", 0.12, 14))
    for px in (1160, 1237):
        for py in (1266, 1326):
            p += din(px, py)
    p += dsub(1430, 1258, 39, 9, pins=13)
    p += dsub(1430, 1340, 37, 7, pins=16)
    # latch with its padlock ring
    p.append(flat(1225, 1146, 28, 17, "black", 2.0, 2.5, 5))
    p.append(flat(1225, 1108, 33, 3.2, "black", 3.2, 0.6, 6))
    ring = geo.cylinder("ring", 7.6, y + 2, y + 4, "y", m["steel"], (X(1227, 1160), Z(1168)), 24, 0.4)
    geo.cut(ring, [geo.cylinder("s", 4.3, y, y + 9, "y", None, (X(1227, 1160), Z(1168)), 20)], m["steel"])
    p.append(ring)
    # the lid's rear lip: two pull tabs
    p.append(geo.box("tab", (36, 8, 5), (X(1050, 1080), b + 5.5, 65.5), m["blue"], 1, 2))
    p.append(geo.box("tab", (23, 9, 6.5), (X(1229, 1080), b + 4.5, 70.5), m["blue"], 1, 2))
    lf, q = (-1, 0, 0), y + 0.62

    def pic(name, px, py, h):
        p.append(mark(m, arts, name, h, (X(px, py), q, Z(py)), lf))

    pic("cube", 1376, 1158, 7.4)
    p.append(wide(m, arts, "sgk", 27, (X(1480, 1160), q, Z(1160)), lf))
    pic("label", 1588, 1274, 43)
    for n, px, py in (("screen", 540, 1252), ("mouse", 1157, 1216), ("1", 1236, 1222), ("keys", 1158, 1375),
                      ("2", 1234, 1378), ("phones", 199, 1373), ("mic", 267, 1373), ("line", 335, 1372),
                      ("line", 402, 1372), ("line", 470, 1372), ("cam", 549, 1376), ("cam", 630, 1376),
                      ("cam", 778, 1377), ("phone", 953, 1376), ("net", 1065, 1378), ("par", 1428, 1299),
                      ("scsi", 1428, 1376)):  # fmt: skip
        pic("r_" + n, px, py, 5.4 if n != "screen" else 7.6)
    return p


# --- 17-inch monitor (Sony GDM-17E11) ---------------------------------------

MW, MH = 399.0, 336.0
SHELL, DEPTH = 122.0, 450.0
OW, OH, OZ = 339.0, 252.0, 6.5  # opening and its centre above the bezel's
RASTER = (314.0, 235.5)
MZ, TILT = 73.0, -4.0  # bezel bottom above the stand's foot; back-tilt


def bow(x):
    return -5.5 * (1 - (2 * x / MW) ** 2)


def monitor(m, arts):
    parts = []

    def lp(w, h, r, y, cz=0.0, bend=1.0):
        return [geo.Vector((x, y + bend * bow(x), z)) for x, z in geo.rrect_n(w, h, r, 4, 8, 0, cz)]

    loops = [lp(OW - 11, OH - 11, 4, 22, OZ, 0.6), lp(OW - 9.5, OH - 9.5, 4, 11, OZ, 0.8)]
    loops += [lp(OW - 1.4, OH - 1.4, 3.5, 1.2, OZ), lp(OW + 0.6, OH + 0.6, 4, 0, OZ)]
    for i, y in geo.edge_arc(5, 4):
        loops.append(lp(MW - 2 * i, MH - 2 * i, max(9 - i * 0.7, 5), y))
    loops += [lp(MW, MH, 9, SHELL - 1.5, 0, 0), lp(MW - 3, MH - 3, 8, SHELL, 0, 0), lp(MW - 12, MH - 12, 8, SHELL, 0, 0)]
    bez = geo.loft("bezel", loops, m["gran"], False, True)
    geo.shade(bez, math.radians(24))
    parts.append(bez)
    ring = [lp(OW - 9, OH - 9, 4, 13, OZ, 0.9), lp(OW - 21, OH - 13.5, 3, 14.5, OZ, 0.9)]
    parts.append(geo.loft("gasket", ring, m["dark"], False, False))
    glass, edge = geo.crt_glass(OW - 9, OH - 9, 6, 21.5, OZ, RASTER, m["screen"], m["tube"], vert=0.0)
    parts.append(edge)
    parts += housing(m, arts)
    lo = -MH / 2
    # the case tapers in under the bezel, with two slanted vents a side
    chin = geo.hull("chin", [(-168, 24, lo - 19), (168, 24, lo - 19), (176, SHELL + 20, lo - 19), (-176, SHELL + 20, lo - 19)],
                    [(-196, 7, lo + 3), (196, 7, lo + 3), (196, SHELL - 2, lo + 3), (-196, SHELL - 2, lo + 3)],
                    m["gran"], 2.0)  # fmt: skip
    vents = []
    for s in (-1, 1):
        v = geo.box("s", (2.6, 12, 13), (0, 0, -6.5), None, 0)
        vents.append(geo.move(v, (s * 173, 12, lo - 7.5), (0, s * -18, 0)))
        v = geo.box("s", (12, 60, 3), (0, 0, -1.5), None, 0)
        vents.append(geo.move(v, (s * 184, 75, lo - 7), (0, 0, 0)))
    geo.cut(chin, vents, m["dark"])
    parts.append(chin)
    # control strip under the bezel
    prof = [(3, lo + 4), (3, lo - 13.6), (8, lo - 18), (60, lo - 19.5), (60, lo + 4)]
    st = geo.prism("strip", prof, "x", -157, 157, m["gran"])
    geo.bevel(st, 1.6, 2, 40)
    parts.append(st)
    zc, yy = lo - 4.6, 2.9

    def at(px):
        return (px / 3.01 + 217.6 - 506.5) * 0.757

    parts.append(geo.cylinder("rst", 1.5, yy - 0.15, yy + 1, "y", m["dark"], (at(297), zc), 12))
    for px, w, h in ((357, 5, 4), (797, 23, 4), (929, 16.4, 4), (996, 16.4, 4), (1117, 16.4, 4), (1184, 16.4, 4)):
        parts.append(geo.box("btn", (w, 5, h), (at(px), yy + 0.6, zc - h / 2 + 0.6), m["ivory"], 0.9, 2))
    for px in (465, 513, 562, 612, 660, 1325, 1365):
        parts.append(geo.box("led", (4.4, 1, 1.9), (at(px), yy + 0.3, zc), m["led" if px != 1325 else "dark"], 0.2, 1))
    parts.append(geo.box("sp", (0.7, 1, 12), (at(1345), yy + 0.4, lo - 11), m["dark"], 0))
    for s, px in zip(("RESET", "CTRL", "C.TEMP", "CONV.", "GEOM.", "SIZE", "CENT.", "SELECT"),
                     (297, 357, 465, 513, 562, 612, 660, 797), strict=True):  # fmt: skip
        parts.append(mark(m, arts, "m_" + s, 2.5, (at(px), yy - 0.1, lo - 10)))
    parts.append(mark(m, arts, "m_POWER", 4.6, (at(1285), yy - 0.1, lo - 4.6)))
    z = lo + 24
    parts += badge(m, -2.7, z, 9.6, bow(0) - 0.4)
    parts.append(wide(m, arts, "silicon", 34, (-34.5, bow(28) - 0.35, z)))
    parts.append(wide(m, arts, "graphics", 42, (30.3, bow(28) - 0.35, z)))
    for ob in [*parts, glass]:
        geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 190, lo))
    parts += stand(m)
    return parts, glass


def housing(m, arts):
    """Tapered back: a ribbed hood over a plain lower box, split by a groove."""
    lo = -MH / 2
    y0, y1 = SHELL - 1, DEPTH
    p = []

    def lerp(a, b, t):
        return a + (b - a) * t

    def half(t):
        return lerp(192, 124, t)

    def crease(t):
        return lo + lerp(262, 166, t)

    def crown(t):
        return lo + lerp(329, 204, t)

    def hood(t, out):
        y, w = lerp(y0, y1 - 4, t), half(t) + out - 0.8
        z0, z1 = crease(t) + 2.4, crown(t) + out
        pts = [(w, z0), (w, z1 - 9)]
        pts += [(w - 9 + 9 * math.cos(a), z1 - 9 + 9 * math.sin(a)) for a in (0.4, 0.8, 1.2)]
        pts += [(w - 9, z1), (-w + 9, z1)]
        pts += [(-w + 9 - 9 * math.sin(a), z1 - 9 + 9 * math.cos(a)) for a in (0.4, 0.8, 1.2)]
        pts += [(-w, z1 - 9), (-w, z0)]
        return geo.xz(pts, y)

    loops = []
    n = 25
    for i in range(n):  # ribs run round the hood: slots across the top, uprights at the sides
        a = 0.03 + 0.88 * i / n
        s = 0.88 / n
        loops += [hood(a, -2.2), hood(a + s * 0.30, -2.2), hood(a + s * 0.34, 0), hood(a + s * 0.96, 0)]
    loops = [hood(0, 0), hood(0.028, 0), *loops, hood(0.93, 0), hood(0.993, 0), hood(1.0, -2)]
    ob = geo.loft("hood", loops, m["gran"])
    geo.shade(ob, math.radians(30))
    p.append(ob)
    core = geo.hull("core", [(-187, y0, lo + 255), (187, y0, lo + 255), (187, y0, lo + 268), (-187, y0, lo + 268)],
                    [(-119, y1 - 5, lo + 159), (119, y1 - 5, lo + 159), (119, y1 - 5, lo + 174), (-119, y1 - 5, lo + 174)],
                    m["dark"])  # fmt: skip
    p.append(core)

    def lower(t, inset=0.0):
        y, w = lerp(y0, y1, t), half(t) - inset
        z0, z1 = lo + 4 + inset, crease(t) - inset
        return geo.xz(geo.rrect(2 * w, z1 - z0, [6, 1.5, 1.5, 6], 3, 0, (z0 + z1) / 2), y)

    box = geo.loft("lower", [lower(0), lower(0.991), lower(0.997, 1), lower(1.0, 3)], m["gran"])
    slots = []
    ang = math.degrees(math.atan2(68, y1 - y0))
    for s in (-1, 1):
        for i in range(34):
            t = 0.05 + 0.90 * i / 33
            h = lerp(96, 32, t)
            sl = geo.box("s", (7, 3.4, h), (0, 0, 0), None, 0)
            geo.move(sl, (s * half(t), lerp(y0, y1, t), lo + 14), (0, 0, s * ang))
            slots.append(sl)
    slots.append(geo.box("s", (190, 60, 26), (0, y1, lo + 2), None, 0))
    geo.cut(box, slots, m["dark"])
    geo.shade(box, math.radians(28))
    p.append(box)
    yb = y1 - 29.5
    p.append(geo.box("rpan", (188, 2, 24), (0, yb, lo + 4), m["ivory"], 0.3, 1))
    p.append(geo.box("iec", (28, 6, 21), (72, yb + 3, lo + 5.5), m["black"], 1.5, 2))
    p.append(geo.box("iecin", (21, 6, 14), (72, yb + 3.5, lo + 9), m["dark"], 2, 2))
    p += connector(m, 10, lo + 16, 38, 10, yb + 2)
    p.append(geo.cylinder("knob", 3.4, yb, yb + 5, "y", m["black"], (-62, lo + 16), 16))
    p.append(mark(m, arts, "type", 30, (-22, y1 + 0.25, lo + 73), (-1, 0, 0)))
    return p


def stand(m):
    """Swivel bowl, round neck and the wedge foot."""

    def circ(r, z, n=36):
        cy = 175
        pts = [(r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return geo.xy(pts, z)

    neck = [circ(86, 22), circ(76, 28), circ(70.5, 32), circ(68, 36), circ(67, 47), circ(66, 49), circ(62, 49)]
    bowl = [circ(60, 47)]
    for i in range(7):
        a = i / 6
        bowl.append(circ(66 + 62 * a**0.8, 50 + 24 * a**1.6))
    foot = geo.hull("foot", [(-150, 18, 0), (150, 18, 0), (146, 318, 0), (-146, 318, 0)],
                    [(-148, 20, 17), (148, 20, 17), (136, 316, 34), (-136, 316, 34)], m["gran"], 2.2)  # fmt: skip
    return [foot, geo.loft("neck", neck, m["gran"]), geo.loft("bowl", bowl, m["gran"])]


# --- AT-101 granite keyboard ------------------------------------------------

TOPCUT = (6.6, 5.2)
S = 2.15


def hollow(d, x, y, s, ink):
    """Outlined Shift arrow."""
    p = ((0.5, 0), (1, 0.5), (0.75, 0.5), (0.75, 1), (0.25, 1), (0.25, 0.5), (0, 0.5), (0.5, 0))
    d.line([(x + a * s, y + b * s) for a, b in p], fill=ink, width=max(1, round(s * 0.08)), joint="curve")


def tabs(d, x, y, s, ink):
    """Tab arrows running into their stops."""
    w = max(1, round(s * 0.07))
    for yy, a, b in ((0.22, 1, 0.12), (0.75, 0, 0.88)):
        k = 0.17 if b < a else -0.17
        d.line((x + a * s, y + yy * s, x + b * s, y + yy * s), fill=ink, width=w)
        d.polygon([(x + b * s, y + yy * s), (x + (b + k) * s, y + (yy - 0.11) * s), (x + (b + k) * s, y + (yy + 0.11) * s)], fill=ink)
        e = b - k * 0.6
        d.line((x + e * s, y + (yy - 0.18) * s, x + e * s, y + (yy + 0.18) * s), fill=ink, width=w)


def at101_keys():
    """Origin: top-left of the ` key. y grows toward the typist."""
    t, big, u, keys = "t", 3.2, kb.U, []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x, y, spec, **kw)[0])

    def al(c):
        return [(t, 1.4, 4.4, big, c)]

    def two(a, b):
        return [(t, 1.7, 3.9, 2.7, a), (t, 1.7, 10.2, 2.7, b)]

    def word(s, y=3.6):
        return [(t, 1.1, y, S, s)]

    def arr(w, x=3.4, y=1.2, s=5.0):
        return [("a", x, y, s, w)]

    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 _- +=".split()
    bksp = [("a", 1.2, 1.5, 3.4, "l"), (t, 5.2, 3.9, S, "Backspace")]
    add(0, 0, [*[(1, two(c[0], c[1])) for c in nums], (2, bksp, "m")], row=1)
    tab = [(t, 1.1, 3.8, S, "Tab"), ("fn", 7.6, 1.2, 7.2, tabs)]
    mid = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]"))]
    add(0, u, [(1.5, tab, "m"), *mid, (1.5, two("|", "\\"))], row=2)
    ret = [("a", 1.4, 1.5, 3.6, "l"), (t, 5.8, 3.9, S, "Enter")]
    home = [(1, al(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Caps Lock"), "m"), *home, (2.25, ret, "m")], row=3)
    shift = [("fn", 1.1, 1.0, 3.8, hollow), (t, 5.4, 3.9, S, "Shift")]
    low = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, shift, "m"), *low, (2.75, shift, "m")], row=3)
    ctl, alt = (1.5, word("Ctrl"), "m"), (1.5, word("Alt"), "m")
    add(0, 4 * u, [ctl, (1, None), alt], row=4)
    keys.append(kb.Key(4 * u, 4 * u, 7 * u, u, [], "a", 4, -0.7))
    add(11 * u, 4 * u, [alt, (1, None), ctl], row=4)
    nav, num = 15.25 * u, 18.5 * u
    add(nav, 0, [(1, word(w), "m") for w in ("Insert", "Home", "Page\nUp")], row=1)
    add(nav, u, [(1, word(w), "m") for w in ("Delete", "End", "Page\nDown")], row=2)
    add(nav + u, 3 * u, [(1, arr("u"), "m")], row=3)
    add(nav, 4 * u, [(1, arr(w), "m") for w in "ldr"], row=4)
    add(num, 0, [(1, word("Num\nLock"), "m"), *[(1, [(t, 3.6, 4.6, 3.2, c)], "m") for c in "/*-"]], row=1)

    def pad(d, w):
        return al(d) + (arr(w, 1.8, 6.6, 4.6) if len(w) == 1 else [(t, 1.4, 10.6, S, w)])

    add(num, u, [(1, pad("7", "Home")), (1, pad("8", "u")), (1, pad("9", "Pg Up"))], row=2)
    add(num, 2 * u, [(1, pad("4", "l")), (1, al("5")), (1, pad("6", "r"))], row=3)
    add(num, 3 * u, [(1, pad("1", "End")), (1, pad("2", "d")), (1, pad("3", "Pg Dn"))], row=3)
    add(num, 4 * u, [(2, pad("0", "Ins")), (1, pad(".", "Del"))], row=4)
    keys.append(kb.Key(num + 3 * u, u, u, 2 * u, [(t, 3.8, 4.8, 3.2, "+")], "m", 2))
    keys.append(kb.Key(num + 3 * u, 3 * u, u, 2 * u, word("Enter"), "m", 3))
    fy = -2 * u
    add(0, fy, [(1, word("Esc"), "m")], row=0)
    for k, x in enumerate((1.95, 6.37, 10.8)):
        add(x * u, fy, [(1, word(f"F{4 * k + i}", 4.2)) for i in range(1, 5)], row=0)
    add(nav, fy, [(1, word(w), "m") for w in ("Print\nScreen", "Scroll\nLock", "Pause")], row=0)
    return keys


def keyboard(m, arts):
    keys = at101_keys()
    kb.assign(keys, arts["at101"])
    ox = -22.5 * kb.U / 2
    for k in keys:
        k.x += ox
    # main block's top edge sits 87 mm behind the front edge plus five rows
    f, r = -103.5, 103.5
    ang, zc, yc = 6.2, 28.0, f + 24.5 + 5 * kb.U
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    prof = [(f + 3, 2), (f + 0.8, 6), (f, 10), (f + 0.4, top(f) - 5), (f + 3, top(f + 3) - 1.6), (f + 9, top(f + 9))]
    prof += [(66, top(66)), (72, top(72) + 0.8), (r - 9, top(66) + 1.6), (r - 3, top(66) - 0.8), (r, top(66) - 6), (r - 2, 2)]
    body = geo.loft("kbcase", [geo.yz(prof, x) for x in (-233, 233)], m["kcase"])
    geo.bevel(body, 2.4, 4, 38)
    groups = {}
    for k in keys:
        u = (k.x - ox + k.w / 2) / kb.U
        gx = 0 if u < 15.1 else 1 if u < 18.4 else 2
        g = (gx, 0)
        if k.y < 0:
            g = (gx, 1, 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
        elif gx == 1:
            g = (gx, 0, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        elif gx == 0 and k.y > 3.5 * kb.U:
            g = (0, 3) if 2.4 < u < 12.6 else (0, 2, u > 8)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -10, 20, 0.6), ang, yc, zc)], m["plate"])
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, arts["at101"]["white"], TOPCUT, 9.6, 0.9, fine=True)
    geo.move(capo, (0, 0, -3.2))
    kb.tilt_onto(capo, ang, yc, zc)
    parts = [body, capo]
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))

    def on(name, h, x, y, lift=0.15):
        parts.append(mark(m, arts, name, h, (x, y, top(y) + lift), (1, 0, 0), up))

    on("cube", 15.5, -205, 84, 2.0)
    on("sgk", 55 / arts["sgk"][1], -166, 83.5, 1.9)
    yl = yc + 1.5 * kb.U
    panel = geo.box("ledp", (75, 19.5, 0.8), (0, 0, 0), m["kcase"], 0.2, 1)
    kb.tilt_onto(geo.move(panel, (176, yl - yc, -0.55)), ang, yc, zc)
    parts.append(panel)
    for i, s in enumerate(("Num", "Caps", "Scroll")):
        x = 147 + 25.5 * i
        on("k_" + s, 7.2, x + 2, yl + 3.5, 0.45)
        led = geo.box("kled", (4.6, 1.9, 0.6), (x, yl - 6 - yc, -0.1), m["led"], 0.1, 1)
        parts.append(kb.tilt_onto(led, ang, yc, zc))
    # the joint between top and bottom shell, seen along the front lip
    parts.append(geo.box("kseam", (462, 0.5, 0.45), (0, f + 0.05, 9.4), m["plate"], 0))
    for s in (-1, 1):
        for y in (f + 14, r - 14):
            parts.append(geo.box("kfoot", (24, 12, 3), (s * 180, y, 0), m["plate"], 0.6, 1))
    return parts


# --- three-button mouse ------------------------------------------------------


def outline(w, ln):
    """Blunt front (+y) with tight corners, widest behind the buttons, tapering to a round heel.
    Traced from a seller photo of the underside, SGI part 063-0009-001."""
    half = [(math.cos(a), 0.08 - 0.58 * math.sin(a)) for a in (math.pi / 2 * i / 14 for i in range(14, -1, -1))]
    half += [(0.998, 0.16), (0.988, 0.26), (0.965, 0.36), (0.948, 0.405), (0.936, 0.422), (0.912, 0.435), (0.875, 0.443), (0.83, 0.449)]
    half += [(0.64, 0.468), (0.42, 0.485), (0.2, 0.497), (0, 0.5)]
    pts = [(x * w / 2, y * ln) for x, y in half]
    return pts + [(-x, y) for x, y in reversed(pts[1:-1])]


def mouse(m, arts):
    w, ln = 63.0, 112.0

    def crown(x, y):
        return 35.5 - 0.0021 * (y + 12) ** 2 - 0.0052 * x * x

    p = []
    skirt = [geo.xy(outline(w - 6, ln - 6), 0.8), geo.xy(outline(w - 2, ln - 2), 3), geo.xy(outline(w, ln), 8)]
    skirt += [geo.xy(outline(w, ln), 14.2)]
    dome = [geo.xy(outline(w - 0.2, ln - 0.2), 14.9)]
    for i in range(1, 11):  # superellipsoid shell: full shoulders, no plateau
        a = math.pi / 2 * i / 10.6
        c, k = math.cos(a) ** 0.62, math.sin(a) ** 0.66
        dome.append(geo.xy(outline(w * c, ln * c), lambda x, y, k=k: 14.9 + (crown(x, y) - 14.9) * k))
    p.append(geo.loft("mbase", skirt, m["gran"]))
    p.append(geo.loft("mgap", [geo.xy(outline(w - 1.6, ln - 1.6), z) for z in (13, 16)], m["dark"]))
    body = geo.loft("mbody", dome, m["gran"])
    # button joints: one across, two along
    for size, x, y in (((80, 0.55, 40), 0, 22), ((0.55, 60, 40), -10.5, 52.4), ((0.55, 60, 40), 10.5, 52.4)):
        zt = 16.2 if size[0] > 1 else 17.5
        geo.cut(body, [geo.box("s", size, (x, y, zt), None, 0)], m["dark"])
    geo.shade(body, math.radians(40))
    p.append(body)
    p.append(geo.cylinder("mrel", 3.1, ln / 2 - 4, ln / 2 + 9, "y", m["cable"], (0, 11), 14, 0.8))
    return p


# --- IndyCam ------------------------------------------------------------------


def indycam(m, arts):
    """Barrel in a cradle; the shutter is slid aside, so the lens shows."""
    w = 165.0
    p = []

    def barrel(name, x0, x1, grow, mat, n=28):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            pts.append((math.copysign(abs(c) ** 0.78, c) * (29 + grow), 40 + math.copysign(abs(s) ** 0.78, s) * (24.5 + grow)))
        return geo.prism(name, pts, "x", x0, x1, m[mat], 1.4, 2)

    b = barrel("cam", -w / 2 + 9, w / 2 - 9, 0, "gran")
    cav = geo.box("s", (50, 40, 41), (-5, -27, 22), None, 9, 3)
    geo.cut(b, [cav], m["gran"])
    # moulding joints along the barrel, as on "IndyCam (1993).jpg"
    joints = [geo.box("s", (w, 4, 0.7), (0, -28.5, 55), None, 0), geo.box("s", (46, 4, 0.7), (50, -27.5, 23), None, 0)]
    geo.cut(b, joints, m["dark"])
    geo.shade(b, math.radians(40))
    p.append(b)
    sh = barrel("shutter", 21, 71, 1.3, "gran")
    p.append(sh)
    p.append(geo.cylinder("lens", 10.5, -24, -5, "y", m["black"], (-5, 41), 28, 1))
    p.append(geo.cylinder("lring", 8, -24.4, -20, "y", m["dark"], (-5, 41), 24))
    p.append(geo.cylinder("lglass", 5, -24.6, -20, "y", m["dark"], (-5, 41), 20))
    base = [(-w / 2, 28), (-w / 2, -22), (-w / 4, -33), (0, -37), (w / 4, -33), (w / 2, -22), (w / 2, 28)]
    p.append(geo.prism("cbase", base, "z", 0, 7, m["gran"], 1.6, 2))
    for s in (-1, 1):
        x = s * (w / 2 - 3.4)
        arm = [(-22, 2), (28, 2), (22, 50), (14, 57), (-4, 57), (-12, 50)]
        p.append(geo.prism("arm", arm, "x", x - 3.2, x + 3.2, m["gran"], 1.6, 2))
    p.append(geo.cylinder("mic", 4.2, w / 2, w / 2 + 11, "x", m["ivory"], (-2, 12), 18, 0.6))
    p.append(geo.cylinder("micf", 3.3, w / 2 + 10, w / 2 + 11.15, "x", m["black"], (-2, 12), 16))
    for x in (-30, 30):
        p.append(geo.box("fin", (2.4, 34, 12), (x, -4, 6), m["gran"], 0.6, 1))

    def on(name, h, a0):
        """Print on the shutter: wrapped round the barrel about angle a0."""
        rect, asp = arts[name]

        def at(u, v):
            a = math.radians(a0) - v * h / 28
            c, q = math.cos(a), math.sin(a)
            y = math.copysign(abs(c) ** 0.78, c) * 30.55
            return (46 + u * h * asp, y, 40 + math.copysign(abs(q) ** 0.78, q) * 26.05)

        p.append(geo.wrap_decal("d_" + name, at, m["decal"], rect, 1, 8))

    on("cube", 11, 133)
    on("sgk", 41 / arts["sgk"][1], 158)
    return p


