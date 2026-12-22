"""Printed matter of the Alto II, all drawn: name plates, legends, connector faces, mesh, key legends.
Traced from the photos and drawings named in alto.sources.md."""

import math

import art
import keyboard as kb

INK, WHITE = (28, 27, 25), (232, 230, 222)
HELV, FUT = "Helvetica", "Futura:medium"
LIGHT, DARK = (160, 151, 139), (63, 60, 56)
TOPCUT = (7.0, 6.4)
# plain colours for small parts, all in one material
SWATCH = {
    "white": "#e6e2d4", "yellow": "#d8c322", "orange": "#dd4a1c", "red": "#b3171c", "plug": "#7d858b", "maroon": "#6b1f22",
    "socket": "#c9c8bf", "black": "#171717", "grey": "#6f6f6c", "cast": "#9b9992", "castside": "#838581", "mouse": "#d9c078", "rubber": "#1d1d1e", "key": "#26262a", "foam": "#0f0e0d",
}  # fmt: skip


def canvas(w, h, ppm, bg=(0, 0, 0, 0)):
    return art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), bg)


def word(s, cap, ppm, color, spec=HELV, squeeze=1.0, track=0.0):
    """A line of type whose capitals are `cap` mm high; `track` mm of extra space between letters."""
    if track:
        parts = [word(c, cap, ppm, color, spec, squeeze) if c != " " else canvas(cap * 0.3, cap, ppm) for c in s]
        h = max(p.height for p in parts)
        parts = [p.resize((p.width, h)) if p.height == h else _pad(p, h) for p in parts]
        return art.hstack(parts, round(track * ppm) - 2, color)
    return art.text(s, spec, cap * ppm / 0.715, color, 2, squeeze)


def _pad(p, h):
    im = art.Image.new("RGBA", (p.width, h))
    im.paste(p, (0, 0))
    return im


def _margin(p, d):
    """The same picture with d clear pixels round it, room for heavier strokes."""
    im = art.Image.new("RGBA", (p.width + 2 * d, p.height + 2 * d), (*p.getpixel((0, 0))[:3], 0))
    im.paste(p, (d, d))
    return im


def put(im, pic, x, y, ppm, anchor="l"):
    px = x * ppm - {"l": 0, "c": pic.width / 2, "r": pic.width}[anchor]
    im.alpha_composite(pic, (max(0, round(px)), max(0, round(y * ppm - pic.height / 2))))


def xerox(h, color):
    """The 1970s word mark, traced from the title block of drawing 209911: h = pixels of the capitals."""
    k = h * 3 / 350
    im = art.Image.new("L", (round(1262 * k), round(350 * k)), 0)
    d = art.ImageDraw.Draw(im)

    def poly(p, fill=255):
        d.polygon([(x * k, y * k) for x, y in p], fill=fill)

    def ex(x):
        poly([(x + 5, 0), (x + 70, 0), (x + 258, 350), (x + 190, 350)])
        poly([(x + 192, 0), (x + 236, 0), (x + 46, 350), (x, 350)])

    def ring(x0, x1, r, wide, thin):
        d.rounded_rectangle((x0 * k, 0, x1 * k, 350 * k), radius=r * k, fill=255)
        d.rounded_rectangle(((x0 + wide) * k, thin * k, (x1 - wide) * k, (350 - thin) * k), radius=(r - wide * 0.55) * k, fill=0)

    ring(748, 1038, 118, 57, 29)
    ex(0)
    ex(1016)
    poly([(268, 0), (325, 0), (325, 350), (268, 350)])
    for y in (0, 159, 321):
        poly([(268, y), (482, y), (482, y + 28), (268, y + 28)])
    d.rounded_rectangle((560 * k, 0, 728 * k, 188 * k), radius=80 * k, fill=255)
    d.rounded_rectangle((540 * k, 28 * k, 673 * k, 160 * k), radius=48 * k, fill=0)
    poly([(498, 0), (640, 0), (640, 28), (498, 28)])
    poly([(498, 0), (554, 0), (554, 350), (498, 350)])
    poly([(554, 28), (600, 28), (600, 160), (554, 160)], 0)
    poly([(580, 160), (640, 160), (640, 188), (596, 188)])
    poly([(590, 180), (655, 180), (748, 350), (680, 350)])
    im = im.resize((round(im.width / 3), round(im.height / 3)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def plate_xerox():
    p = 20
    im = canvas(21.6, 5.8, p, (30, 42, 80, 255))
    w = xerox(4.3 * p, (214, 219, 224))
    im.alpha_composite(w, ((im.width - w.width) // 2, (im.height - w.height) // 2))
    return im


def plate_diablo():
    """Grey plate: a disc whose left half is covered by an orange arrow head, then the name."""
    p = 12
    im = canvas(54, 14.4, p, (74, 70, 64, 255))
    d = art.ImageDraw.Draw(im)
    c = (108, 102, 92)
    d.ellipse([v * p for v in (4.4, 2.2, 14.4, 12.2)], fill=(104, 98, 89))
    d.polygon([v * p for v in (1.4, 7.2, 8.6, 1.4, 8.6, 13.0)], fill=(214, 70, 30))
    put(im, word("Diablo", 6.4, p, c, "Helvetica:bold", 1.16), 18.0, 7.2, p)
    return im


def mesh():
    """Expanded metal seen through one louvre slot."""
    p = 12
    im = canvas(54, 15, p, (14, 14, 13, 255))
    d = art.ImageDraw.Draw(im)
    a, b = 13.0, 5.6
    for j in range(-1, 8):
        for i in range(-1, 6):
            x, y = i * a + (j % 2) * a / 2, j * b / 2
            q = [(x * p, y * p), ((x + a / 2) * p, (y + b / 2) * p), (x * p, (y + b) * p), ((x - a / 2) * p, (y + b / 2) * p)]
            d.line([*q, q[0]], fill=(140, 137, 128, 255), width=round(0.75 * p))
    return im


def perf(w, h):
    """Round holes in staggered rows, steel between."""
    p = 4
    im = canvas(w, h, p, (176, 174, 166, 255))
    d = art.ImageDraw.Draw(im)
    a = 6.4
    for j in range(int(h / (a * 0.866)) + 2):
        for i in range(int(w / a) + 2):
            x, y = i * a + (j % 2) * a / 2, j * a * 0.866
            d.ellipse([v * p for v in (x - 2.6, y - 2.6, x + 2.6, y + 2.6)], fill=(16, 16, 16, 255))
    return im


def pins(rows, pitch, gap, w, h, bg, hole, r):
    """Face of a D connector: contacts in staggered rows, seen from outside."""
    p = 14
    im = canvas(w, h, p, (*bg, 255))
    d = art.ImageDraw.Draw(im)
    for j, n in enumerate(rows):
        y = h / 2 + (j - (len(rows) - 1) / 2) * gap
        for i in range(n):
            x = w / 2 + (i - (n - 1) / 2) * pitch
            d.ellipse([v * p for v in (x - r, y - r, x + r, y + r)], fill=(*hole, 255))
    return im


def screw(kind):
    p = 14
    im = canvas(8, 8, p)
    d = art.ImageDraw.Draw(im)
    c = (30, 28, 24, 255)
    d.rectangle([v * p for v in (1.2, 3.55, 6.8, 4.45)], fill=c)
    if kind == "cross":
        d.rectangle([v * p for v in (3.55, 1.2, 4.45, 6.8)], fill=c)
    return im


def lines(rows, cap, step, anchor):
    """Block of silk-screened lines, left or right aligned."""
    p = 13
    pics = [word(s, cap, p, INK, FUT, 1.05, 0.55) for s in rows]
    w = max(q.width for q in pics) / p + 0.2
    im = canvas(w, step * len(rows), p)
    for i, q in enumerate(pics):
        put(im, q, 0 if anchor == "l" else w, step * (i + 0.5), p, anchor)
    return im


PORTS = {"J1": ("J1", "ETHERNET"), "J2": ("J2", "DISPLAY"), "J3": ("J3", "HYTYPE"), "J4": ("J4", "EX REG"), "J5": ("J5", "KEYBD"),
         "J6": ("J6", "TRICON", "RADIAL"), "J7": ("J7", "TRICON", "BUSSED")}  # fmt: skip


# --- keys -------------------------------------------------------------------------

STAIR = (0, -0.5, -0.25, -0.75)


def two(a, b):
    return ("two", a, b)


ROWS = [
    ["ESC", *(two(a, b) for a, b in zip("!@#$%~&*()", "1234567890", strict=True)), two("\u2014", "-"), two("+", "="), two("|", "\\"), "LF", "DEL"],
    [("w", 2, "TAB"), *"QWERTYUIOP", two("{", "["), two("}", "]"), "arrows", "BS", "blank"],
    [("w", 2, "CTRL"), *"ASDFGHJKL", two(":", ";"), two('"', "'"), ("w", 2, "RETURN"), "blank"],
    ["LOCK", ("w", 2, "SHIFT"), *"ZXCVBNM", two("<", ","), two(">", "."), two("?", "/"), ("w", 2, "SHIFT"), "blank"],
]  # fmt: skip
WORDS = {"ESC", "LF", "DEL", "TAB", "BS", "CTRL", "RETURN", "LOCK", "SHIFT", "blank"}
SPACE = (2.75, 8.8)  # left edge and width, in key units from the left of ESC


def keys():
    """[(Key, what)] and the outline of the opening, in key units, y down."""
    out = []
    for r, (x0, spec) in enumerate(zip(STAIR, ROWS, strict=True)):
        x = x0
        for ent in spec:
            w, what = (ent[1], ent[2]) if ent[0] == "w" and len(ent) == 3 else (1, ent)
            out.append((kb.Key(x * kb.U, r * kb.U, w * kb.U, kb.U, [], "b" if what in WORDS else "a", r, 0.7), what))
            x += w
    out.append((kb.Key(SPACE[0] * kb.U, 4 * kb.U, SPACE[1] * kb.U, kb.U * 0.95, [], "a", 4, 0), "blank"))
    return out


def outline():
    ends = []
    for x0, spec in zip(STAIR, ROWS, strict=True):
        ends.append(x0 + sum(e[1] if e[0] == "w" and len(e) == 3 else 1 for e in spec))
    pts = []
    for r, (a, _) in enumerate(zip(STAIR, ends, strict=True)):
        pts += [(a, -r), (a, -r - 1)]
    pts += [(SPACE[0], -4), (SPACE[0], -4.95), (SPACE[0] + SPACE[1], -4.95), (SPACE[0] + SPACE[1], -4)]
    for r in range(3, -1, -1):
        pts += [(ends[r], -r - 1), (ends[r], -r)]
    out = []
    for p in pts:  # drop doubled corners where two rows end together
        if not out or p != out[-1]:
            out.append(p)
    return out


def top(k, what, ppm):
    
    from PIL import ImageFilter

    ss = 3
    q = ppm * ss
    w, h = k.w - TOPCUT[0], k.h - TOPCUT[1]
    dark = k.tone == "b"
    im = art.Image.new("RGBA", (round(w * q), round(h * q)), (*(DARK if dark else LIGHT), 255))
    if what != "blank":
        ink = WHITE if dark else INK

        def line(s, cap, y, wide=1.18, heavy=3):
            pic = word(s, cap, q, ink, HELV, wide)
            pic = _margin(pic, 4)
            pic.putalpha(pic.getchannel("A").filter(ImageFilter.MaxFilter(heavy)))
            im.alpha_composite(pic, (round((im.width - pic.width) / 2), max(0, round(y * q - pic.height / 2))))

        if what == "arrows":
            d = art.ImageDraw.Draw(im)
            for way, y in (("u", 1.6), ("l", 7.0)):
                art.arrow(d, (w / 2 - 1.9) * q, y * q, 3.8 * q, way, (*ink, 255), round(0.5 * q))
        elif isinstance(what, tuple):
            line(what[1], 3.6 if what[1] not in "\u2014~" else 6, 3.5, 1.18, 7)
            line(what[2], 3.5, 8.8, 1.18, 7)
        elif dark:
            line(what, 1.9, 4.4, 1.1)
        else:
            line(what, 4.1, 4.6)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS).convert("RGB")


def artwork(a):
    at = art.Atlas(2048, 1024)
    pics = {
        "xerox": plate_xerox(), "diablo": plate_diablo(), "mesh": mesh(), "perf": perf(194, 56), "cross": screw("cross"), "slot": screw("slot"), "hole": pins((1,), 1, 1, 7, 7, (197, 188, 170), (18, 18, 18), 2.9),
        "d25": pins((13, 12), 2.76, 2.84, 38.2, 7.6, (196, 194, 184), (30, 28, 26), 0.62),
        "d50": pins((17, 16, 17), 2.76, 2.5, 51.6, 9.2, (92, 24, 28), (214, 190, 140), 0.45),
        "d15": pins((8, 7), 2.76, 2.84, 24.4, 7.6, (44, 44, 46), (150, 140, 110), 0.55),
        "d50b": pins((17, 16, 17), 2.76, 2.5, 51.6, 9.2, (60, 44, 42), (150, 130, 100), 0.45),
        "two": word("2", 5.0, 20, WHITE, "Helvetica:bold"),
    }  # fmt: skip
    for s in ("LOAD", "RUN", "READY", "CHECK", "POWER"):
        pics["t_" + s] = word(s, 2.5, 20, INK, HELV, 1.15, 0.2)
    for n, rows in PORTS.items():
        pics["t_" + n] = lines(rows, 2.5, 7.0 if len(rows) == 2 else 5.2, "l" if len(rows) == 2 else "r")
    made = {}
    for n, p in sorted(pics.items(), key=lambda q: -q[1].height):
        made[n] = (at.add(p), p.width / p.height)
    at.im.save(f"{a}/alto_decals.png")

    n = len(SWATCH)
    sw = art.Image.new("RGB", (16 * n, 16))
    for i, c in enumerate(SWATCH.values()):
        sw.paste(c, (16 * i, 0, 16 * i + 16, 16))
    sw.save(f"{a}/alto_swatch.png")
    made["swatch"] = {s: ((i + 0.5) / n, 0.5) for i, s in enumerate(SWATCH)}

    kt = art.Atlas(1024, 1024, bg=(*LIGHT, 255), pad=3)
    mids = {}
    for tone, c in (("a", LIGHT), ("b", DARK)):
        r = kt.add(art.Image.new("RGB", (16, 16), c))
        mids[tone] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    rects = [mids[k.tone] if what == "blank" else kt.add(top(k, what, 9)) for k, what in keys()]
    kt.im.convert("RGB").save(f"{a}/alto_keys.png")
    made["keys"] = {"white": mids, "rects": rects}
    return made


__all__ = ["SWATCH", "artwork", "keys", "math", "outline"]
