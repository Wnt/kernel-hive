"""Printed matter of the KC 85/4: front and rear legends, sockets, key legends, foil of the keyboard, badge and label.
All drawn (kc85_font.py); no photo is used. Places in millimetres come from kc85.sources.md."""

import math

import art
from machines import tv_fidelity14_art as tvprints
from machines.kc85_font import MARK, Pen, heavy, plain, width

INK, BROWN = (26, 26, 28), (92, 84, 72)
PLASTIC, FOIL = (202, 198, 182), (172, 177, 178)
# plain small parts sample a flat patch of the decal atlas each: fewer draws
SWATCH = {"void": "#060607", "ink": "#1c1c1e", "black": "#17171a", "soft": "#242427", "cream": "#dcdacd", "tape": "#a9a8a2", "nickel": "#b4b2ab", "screw": "#8f8d86",
          "green": "#2f6b52", "red": "#d6213a", "board": "#8c946a", "rubber": "#161617", "white": "#dcdcd6", "mask": "#74b265", "tin": "#a7aaa8", "strip": "#b9bab7"}  # fmt: skip

P = 19.05  # key pitch
KEYW, KEYH = 13.8, 9.2  # a key at its top
ROWS = (
    (-122.9, 113.2, ("F1", "F2", "F3", "F4", "F5", "F6", "BRK", "STOP", "INS", "DEL", "CLR", "HOME")),
    (-122.9, 94.2, ("1!", '2"', "3#", "4$", "5%", "6&", "7'", "8(", "9)", "0@", ":*", "-=")),
    (-113.3, 75.1, ("Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "^¬")),
    (-126.8, 56.1, ("lock", "A", "S", "D", "F", "G", "H", "J", "K", "L", "+;", "_|")),
    (-117.5, 37.2, ("shift", "Y", "X", "C", "V", "B", "N", "M", ",<", ".>", "/?")),
)
LOOSE = (("up", 121.2, 94.2), ("left", 111.4, 75.1), ("right", 130.4, 75.1), ("down", 120.9, 56.1), ("enter", 120.5, 37.2))
FOILBOX = (-138.7, 27.9, 98.8, 128.8)  # x0, y0, x1, y1 on the keyboard


def keys():
    """(name, x, y, on the foil) of the 63 keys but the space bar."""
    out = [(n, x + P * i, y, True) for x, y, names in ROWS for i, n in enumerate(names)]
    return out + [(n, x, y, False) for n, x, y in LOOSE]


def keytop(name, k=12.0):
    w, h, t = KEYW, KEYH, 0.42
    p = Pen(w, h, k)
    cx, cy = w / 2, h / 2

    def arrow(x, y, dx, dy, ln, s=1.0):
        """Small solid arrow, tip at x, y."""
        p.line([(x - dx * ln, y - dy * ln), (x - dx * 1.2, y - dy * 1.2)], 0.4)
        p.poly([(x, y), (x - dx * 1.7 - dy * s, y - dy * 1.7 + dx * s), (x - dx * 1.7 + dy * s, y - dy * 1.7 - dx * s)])

    if name in ("up", "down", "left", "right"):
        dx, dy = {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)}[name]
        f = lambda a, b: (cx + dx * a - dy * b, cy + dy * a + dx * b)  # noqa: E731
        p.line([f(*q) for q in ((-2.9, -0.5), (0.7, -0.5), (0.7, -1.25), (2.9, 0), (0.7, 1.25), (0.7, 0.5), (-2.9, 0.5), (-2.9, -0.5))], 0.3)
    elif name == "lock":
        arrow(cx - 2.7, cy + 1.7, 0, 1, 4.0)
        p.line([(cx - 4.0, cy + 2.2), (cx - 1.4, cy + 2.2)], 0.36)
        arrow(cx + 2.6, cy - 1.7, 0, -1, 4.0)
        p.line([(cx + 1.3, cy - 2.2), (cx + 3.9, cy - 2.2)], 0.36)
    elif name == "shift":
        arrow(cx, cy + 2.5, 0, 1, 2.5, 0.9)
        arrow(cx, cy - 2.5, 0, -1, 2.5, 0.9)
    elif name == "enter":
        p.line([(cx - 3.0, cy - 1.5), (cx - 3.0, cy + 1.5)], 0.36)
        p.line([(cx + 3.0, cy + 1.2), (cx + 3.0, cy), (cx - 1.0, cy)], 0.4)
        p.poly([(cx - 2.6, cy), (cx - 0.4, cy + 1.0), (cx - 0.4, cy - 1.0)])
    elif name[0] == "F" and len(name) == 2 or name in ("BRK", "STOP", "INS", "DEL", "CLR", "HOME"):
        full = {"BRK": 10.4, "STOP": 10.6, "INS": 8.6, "DEL": 9.9, "CLR": 10.3, "HOME": 10.6}.get(name, 7.0)
        gap = 0.95 if name in ("STOP", "HOME") else 1.2
        n = len(name)
        lw = (full - gap * (n - 1)) / (n - 1 if "I" in name else n)
        p.text(name, cx - width(name, lw, gap) / 2, cy - 2.2, 4.4, lw, gap, t)
    elif len(name) == 1:
        lw = 4.6
        p.text(name, cx - (0 if name == "I" else lw / 2), cy - 1.95, 3.9, lw, 0, t)
    elif name == "^¬":
        p.text("^", cx - 3.2, cy - 2.4, 2.4, 2.2, 0, t)
        p.text("¬", cx + 2.0, cy + 0.2, 2.2, 2.4, 0, 0.36)
    elif name == "_|":
        p.text("_", cx - 3.6, cy - 2.4, 3, 3.4, 0, 0.4)
        p.line([(cx + 4.3, cy + 0.2), (cx + 4.3, cy + 2.4)], 0.36)
    else:
        a, b = name
        low = {":": (1.6, 2.6), ",": (2, 2.6), ".": (2, 2.6), "/": (1.9, 3.0), "+": (2.4, 2.4), "-": (2.8, 3)}.get(a, (3.4, 3.7))
        p.text(a, cx - 2.7 - low[0] / 2, cy - 2.5, low[1], low[0], 0, t)
        up = {"'": (1, 2.4), "!": (1, 2.6), '"': (2.0, 3.0), "(": (2, 2.7), ")": (2, 2.7), "=": (2.8, 2.4), ";": (1.6, 2.6)}.get(b, (2.6, 2.7))
        p.text(b, cx + 3.0 - up[0] / 2, cy - 0.2, up[1], up[0], 0, 0.4)
    ink = p.done(BROWN)
    im = art.Image.new("RGBA", ink.size, (*PLASTIC, 255))
    im.alpha_composite(ink)
    return im


def foil(k=8.0):
    """The silver foil: a fine pebble, a dark edge and a dark line round each key's opening."""
    import numpy as np

    x0, y0, x1, y1 = FOILBOX
    w, h = x1 - x0, y1 - y0
    p = Pen(w, h, k, 2)
    q = Pen(w, h, k, 2)
    for p_, grow, inks in ((p, 0.35, 255), (q, 0.0, 255)):
        for _, x, y, on in keys():
            if on:
                a, b = p_.at(x - x0 - 7.9 - grow, y - y0 + 5.65 + grow), p_.at(x - x0 + 7.9 + grow, y - y0 - 5.65 - grow)
                p_.d.rounded_rectangle((*a, *b), radius=(5.65 + grow) * p_.s, fill=inks)
    p.d.rounded_rectangle((0, 0, p.im.width - 1, p.im.height - 1), radius=4 * p.s, outline=255, width=round(0.4 * p.s))
    rng = np.random.default_rng(85)
    size = (round(w * k), round(h * k))
    n = art.Image.fromarray(rng.integers(0, 255, (size[1] // 6, size[0] // 6), dtype="uint8")).resize(size, art.Image.BICUBIC)
    base = np.asarray(FOIL)[None, None, :] + (np.asarray(n, dtype="f4")[..., None] - 127) * 0.05
    im = art.Image.fromarray(np.clip(base, 0, 255).astype("uint8")).convert("RGBA")
    im.alpha_composite(p.done((62, 62, 62)))
    im.alpha_composite(q.done(PLASTIC))
    return im


def din(k=22.0):
    """Face of a five-pole DIN socket, 12.6 mm across: keyhole contacts over 180 degrees on a 7.5 mm circle, key at the top."""
    r = 6.3
    p, q, c = Pen(2 * r, 2 * r, k), Pen(2 * r, 2 * r, k), Pen(2 * r, 2 * r, k)
    p.disc(r, r, r)
    for i in range(5):
        a = math.radians(180 + 45 * i)
        x, y = math.cos(a), math.sin(a)
        b = math.radians((20, 13, 0, -13, -20)[i])  # the slots lean like a fan: 3.3 mm long, wider in the middle
        px, py, u, v = r + 3.75 * x, r + 3.75 * y, math.sin(b), math.cos(b)
        q.disc(px, py, 0.95)
        q.line([(px - 1.15 * u, py - 1.15 * v), (px + 1.15 * u, py + 1.15 * v)], 1.05)
        c.line([(px - 0.5 * u, py - 0.5 * v), (px + 0.3 * u, py + 0.3 * v)], 0.4)
    q.poly([(r - 1.35, 2 * r + 1), (r + 1.35, 2 * r + 1), (r + 1.35, 2 * r - 1.9), (r - 1.35, 2 * r - 1.9)])
    im = p.done((38, 39, 42))
    im.alpha_composite(q.done((3, 3, 4)))
    im.alpha_composite(c.done((74, 72, 66)))
    im.putalpha(p.done((0, 0, 0)).getchannel("A"))
    return im


def boards(light, k=2.5):
    """What lies behind the vents, 372 x 96 mm, seen from above: the solder side of the boards with rows of chip legs up
    to the partition, then the dark power supply with its transformer. A free drawing in the manner of the real one.
    `light` makes up for the shade that is baked over it, which is deeper below."""
    import random

    rnd = random.Random(854)
    w, h, edge = 372.0, 96.0, 276.0
    copper, solder, dark, coil, cap = (Pen(w, h, k, 2) for _ in range(5))
    dark.poly([(edge, 0), (w, 0), (w, h), (edge, h)])
    for y in range(3, 94, 3):
        x = 3.0
        while x < edge - 12:
            ln = rnd.uniform(8, 46)
            e = min(x + ln, edge - 4)
            copper.line([(x, y), (e - 2, y), (e, y + rnd.choice((-1.5, 0, 1.5)))], 0.8)
            x = e + rnd.uniform(2, 9)
    for cy in (12, 36, 60, 84):
        for cx in range(8, int(edge) - 22, 27):
            cy += rnd.choice((-2, 0, 1, 3))
            if rnd.random() < 0.7:
                for i in range(8):
                    for d in (-3.8, 3.8):
                        solder.disc(cx + 2.5 * i, cy + d + rnd.uniform(-0.3, 0.3), rnd.uniform(0.35, 0.65))
    for x0, y0, x1, y1, pen in ((294, 22, 342, 70, cap), (302, 34, 334, 58, coil)):
        pen.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    for x, y in ((290, 10), (303, 8), (352, 14), (356, 82)):
        cap.disc(x, y, 4.5)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*(round(v * light) for v in (30, 66, 28)), 255))
    for pen, c in ((copper, (62, 102, 48)), (solder, (128, 132, 118)), (dark, (13, 12, 12)), (cap, (38, 35, 32)), (coil, (118, 68, 32))):
        im.alpha_composite(pen.done(tuple(min(255, round(v * light)) for v in c)))
    return im


def badge(k=20.0):
    w, h = 33.8, 14.6
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (176, 181, 184, 255))
    p = Pen(w, h, k)
    heavy(p, 3.0, 7.55, 3.5, "KC85")
    # HOME in outline: a stroke with its own core taken out again
    for t, v in ((1.15, 255), (0.68, 0)):
        p.text("HOME", 8.7, 3.25, 2.45, 3.36, 1.4, t, v, True)
    im.alpha_composite(p.done(INK))
    return im


def label(k=14.0):
    """The plate under the keyboard; its stamped number is left out."""
    w, h = 77.0, 38.5
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (178, 181, 182, 255))
    p = Pen(w, h, k)
    s = 77 / 1155  # mm for a pixel of the photo crop, whose plate ran from (62, 68) to (1217, 648)
    X, Y = (lambda x: (x - 62) * s), (lambda y: (648 - y) * s)
    u = 2.2 / 112
    for m in MARK:
        p.poly([(X(226) + a * u, Y(206) + (112 - b) * u) for a, b in m])
    p.text("KEYBOARD", X(433), Y(206), 2.35, 2.75, 0.75, 0.24)
    for y in (229, 470):
        p.line([(X(228), Y(y)), (X(1056), Y(y))], 0.28)
    for s_, y, right in (("VEB", 291, 372), ("MIKROELEKTRONIK", 342, 928), ("WILHELM PIECK", 396, 845), ("MÜHLHAUSEN", 447, 746)):
        x = X(248) if s_[0] == "W" else X(232)
        g = 0.75
        lw = 2.4
        for _ in range(8):  # letters of a width that fills the line as in the photo
            lw *= (X(right) - x) / width(s_, lw, g)
        p.text(s_, x, Y(y), 2.35, lw, g, 0.24)
    p.text("›", X(228), Y(396), 2.35, 2.2, 0, 0.26)
    p.text("‹", X(858), Y(396), 2.35, 2.2, 0, 0.26)
    star(p, X(1037), Y(430), 1.05, 0.24)
    im.alpha_composite(p.done(INK))
    for t, cap, wd, x, y in (("RFT", 2.3, 6.4, 1008, 206), ("MADE IN GDR", 1.95, 19.4, 642, 611)):
        c = plain(t, cap, INK, k, wd, "Nimbus Sans:bold", 0)
        im.alpha_composite(c, (round(X(x) * k - c.width / 2), round((h - Y(y)) * k - c.height)))
    return im


def star(p, x, y, r, t):
    for a in (0, 60, 120):
        c, s = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        p.line([(x - c, y - s), (x + c, y + s)], t)


def ribs(w, h, pitch, k=16.0):
    """White contact strip behind the slots of the rear."""
    p = Pen(w, h, k, 2)
    for i in range(int(w / pitch) + 1):
        p.line([(i * pitch, 0), (i * pitch, h)], pitch * 0.3)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (196, 200, 200, 255))
    im.alpha_composite(p.done((120, 124, 126)))
    return im


def pictures():
    """name -> (picture, height in mm, width in mm)"""
    out = {}

    def add(n, pic, k):
        out[n] = (pic, pic.height / k, pic.width / k)

    k = 16.0
    p = Pen(53, 5.6, k)
    heavy(p, 0.3, 0.3, 5.05)
    add("logo", p.done(INK), k)
    add("BASIS", plain("BASIS DEVICE", 2.4, INK, k, 24.6, track=0.12), k)
    for s, w in (("TAPE", 8.8), ("KEYBOARD", 18.4), ("SYSTEM", 14.2), ("RESET", 10.7), ("POWER", 12.6)):
        add(s, plain(s, 2.45, INK, k, w, track=0.08), k)
    add("C", plain("C", 4.1, INK, k, 3.7, fat=0.05), k)
    add("8", plain("8", 4.1, INK, k, 2.9, fat=0.05), k)
    add("rft", plain("R F T", 5.0, INK, k, 15.6, "Nimbus Sans:bold", 0), k)
    add("made", plain("MADE IN GDR", 2.6, INK, k, 23.7, track=0.08), k)
    add("veb", plain("veb mikroelektronik »wilhelm pieck«", 3.3, INK, k, 73.2, fat=0.024), k)
    add("muehl", plain("mühlhausen", 3.3, INK, k, 24.5, fat=0.024), k)
    for n, s, w in (("220", "220 V~", 13.6), ("50", "50 Hz", 11.2), ("35", "35 W", 9.4), ("mpf", "MPF – HF – D 03 – 88", 36.9),
                    ("vor1", "VOR ÖFFNEN NETZSTECKER ZIEHEN !", 77.4), ("vor2", "VOR FEUCHTIGKEIT SCHÜTZEN !", 66.4)):  # fmt: skip
        add(n, plain(s, 2.75, INK, k, w, track=0.08), k)
    add("tvrgb", plain("TV – RGB", 2.75, INK, k, 16.5, track=0.08), k)
    add("exp", plain("EXPANSION – INTERFACE", 2.75, INK, k, 48.4, track=0.08), k)
    add("out", plain("OUT", 2.75, INK, k, 7.8, track=0.08), k)
    p = Pen(16, 5, k)
    for r, t in ((2.0, 0.36), (0.95, 0.34)):
        p.line([(2.3 - r, 2.5 - r), (2.3 + r, 2.5 - r), (2.3 + r, 2.5 + r), (2.3 - r, 2.5 + r), (2.3 - r, 2.5 - r)], t)
    out["class2"] = (p.done(INK).crop((0, 0, round(4.7 * k), round(5 * k))), 5.0, 4.7)
    p = Pen(5.4, 5, k)
    star(p, 2.7, 2.5, 2.3, 0.4)
    add("star", p.done(INK), k)
    add("din", din(), 22.0)
    add("badge", badge(), 20.0)
    add("label", label(), 14.0)
    add("ribs", ribs(33, 6, 1.27), 16.0)
    add("boards", boards(1.25), 2.5)
    add("boards_low", boards(2.2), 2.5)
    return out


def artwork(a):
    im = foil()
    im.convert("RGB").save(f"{a}/kc85_foil.png")
    at = art.Atlas(2048, 1024, bg=(*PLASTIC, 255), pad=5)
    out = {"keys": {n: at.add(keytop(n)) for n, *_ in keys()}}
    b = at.add(art.Image.new("RGBA", (16, 16), (*PLASTIC, 255)))
    out["blank"] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    at.im.convert("RGB").save(f"{a}/kc85_keys.png")
    at = art.Atlas(2048, 2048)
    out["swatch"] = {}
    for n, c in {**SWATCH, **tvprints.SWATCH}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    pics, h = pictures(), {}
    pics |= {n: (p, q, q * p.width / p.height) for n, (p, q) in tvprints.pictures().items()}
    for n, (pic, hh, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
        h[n] = hh
    at.im.save(f"{a}/kc85_decals.png")
    out["h"] = h  # millimetres
    return out
