"""Printed matter of the BBC Micro and the Microvitec Cub 653 (Pillow only, no photo is used).

The owl is set dot by dot from the real pattern, the keycap legends are drawn with a single
line of even width like the engraved originals, and the cub letters are traced shapes.
Lettering on labels: Helvetica and Rockwell from macOS, else what fc-match gives.
"""

import math
import os

import art

SILVER, CREAM, WHITE = (206, 206, 200), (226, 220, 194), (238, 236, 226)
CAP, RED, BROWN = (27, 27, 29), (196, 38, 30), (58, 48, 38)
PPM = 11.0  # keycaps
# plain small parts share one atlas material and sample a flat patch each: fewer draws
SWATCH = {"black": "#1b1b1d", "dark": "#141416", "void": "#060606", "socket": "#2b2b2d", "panel": "#202127",
          "grey": "#a9abab", "header": "#adb7c1", "pcb": "#1f6f58", "gold": "#b79a55", "lead": "#54565a", "bronze": "#2a2826", "cord": "#dcdad2", "plug": "#e4e2da", "red": "#b3221d",
          "brass": "#b08d4a", "ctrl": "#7d7468", "white": "#dedcd4", "acryl": "#565960", "backing": "#1a1b22",
          "slotdeep": "#565248", "clear": "#3d3f46", "clearlit": "#6a6e77", "slotwall": "#b9bec8", "lampred": "#7c1512", "glassblack": "#0d0e10", "tin": "#a6a8a8"}  # fmt: skip
SYS = "/System/Library/Fonts/"
FACES = {
    "helv": (SYS + "Helvetica.ttc", 0, "Nimbus Sans"),
    "helvb": (SYS + "Helvetica.ttc", 1, "Nimbus Sans:bold"),
    "light": (SYS + "Helvetica.ttc", 0, "Nimbus Sans"),
    "heavy": (SYS + "HelveticaNeue.ttc", 9, "Nimbus Sans:bold"),
    "slab": (SYS + "Supplemental/Rockwell.ttc", 0, "Rokkitt"),
    "slabb": (SYS + "Supplemental/Rockwell.ttc", 2, "Rokkitt:bold"),
}


def face(name, px):
    path, index, spec = FACES[name]
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)), index=index)
    return art.font(spec, px)


# --- the owl ----------------------------------------------------------------

# dots per half row: columns in half steps, 0..16, read off two square-on photos
OWL = [
    (0, 2, 4, 6, 8, 10, 12, 14, 16), (1, 7, 9, 15), (0, 4, 8, 12, 16), (3, 5, 11, 13), (0, 4, 12, 16),
    (1, 7, 9, 15), (0, 2, 8, 14, 16), (1, 3, 13), (0, 2, 4, 6, 8, 10, 12, 16), (1, 3, 5, 7), (0, 2, 4, 6, 8, 16),
    (1, 3, 5, 7), (2, 4, 6, 8, 16), (3, 5, 7, 9), (4, 6, 8, 10, 16), (5, 7, 9, 11), (6, 8, 10, 12, 16),
    (7, 11, 13), (6, 10, 14, 16), (1, 3, 5, 7, 9, 11, 15), (16,),
]  # fmt: skip
OWL_STEP, OWL_DOT = 0.80, 1.22  # mm


def owl(k, ink):
    ss = 4
    w, h = 16 * OWL_STEP + OWL_DOT, 20 * OWL_STEP + OWL_DOT
    im = art.Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for j, row in enumerate(OWL):
        for i in row:
            x, y = i * OWL_STEP * k * ss, j * OWL_STEP * k * ss
            d.ellipse((x, y, x + OWL_DOT * k * ss, y + OWL_DOT * k * ss), fill=255)
    return inked(im.resize((round(w * k), round(h * k)), art.Image.LANCZOS), ink)


def inked(mask, ink):
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.putalpha(mask)
    return im


# --- engraved line lettering ---------------------------------------------------


def arc(cx, cy, rx, ry, a, b, n=14):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n)))
            for i in range(n + 1)]  # fmt: skip


def ring(cx, cy, rx, ry):
    return arc(cx, cy, rx, ry, 0, 360, 32)


# each glyph: advance width and its strokes, height 1, y up
G = {
    "A": (0.74, [[(0, 0), (0.37, 1), (0.74, 0)], [(0.13, 0.34), (0.61, 0.34)]]),
    "B": (0.62, [[(0, 0), (0, 1), (0.34, 1), *arc(0.34, 0.76, 0.24, 0.24, 90, -90), (0, 0.52)],
                 [(0.34, 0.52), *arc(0.36, 0.26, 0.26, 0.26, 90, -90), (0, 0)]]),
    "C": (0.76, [arc(0.44, 0.5, 0.44, 0.5, 48, 312, 26)]),
    "D": (0.7, [[(0, 0), (0, 1), (0.25, 1), *arc(0.25, 0.5, 0.45, 0.5, 90, -90, 20), (0, 0)]]),
    "E": (0.56, [[(0.56, 1), (0, 1), (0, 0), (0.56, 0)], [(0, 0.52), (0.48, 0.52)]]),
    "F": (0.54, [[(0.54, 1), (0, 1), (0, 0)], [(0, 0.52), (0.46, 0.52)]]),
    "G": (0.8, [[*arc(0.44, 0.5, 0.44, 0.5, 48, 360, 28), (0.5, 0.5)]]),
    "H": (0.66, [[(0, 0), (0, 1)], [(0.66, 0), (0.66, 1)], [(0, 0.52), (0.66, 0.52)]]),
    "I": (0.0, [[(0, 0), (0, 1)]]),
    "J": (0.46, [[(0.46, 1), (0.46, 0.25), *arc(0.23, 0.24, 0.23, 0.24, 0, -170)]]),
    "K": (0.62, [[(0, 0), (0, 1)], [(0.6, 1), (0, 0.38)], [(0.2, 0.58), (0.62, 0)]]),
    "L": (0.52, [[(0, 1), (0, 0), (0.52, 0)]]),
    "M": (0.78, [[(0, 0), (0, 1), (0.39, 0.28), (0.78, 1), (0.78, 0)]]),
    "N": (0.66, [[(0, 0), (0, 1), (0.66, 0), (0.66, 1)]]),
    "O": (0.88, [ring(0.44, 0.5, 0.44, 0.5)]),
    "P": (0.6, [[(0, 0), (0, 1), (0.32, 1), *arc(0.32, 0.73, 0.28, 0.27, 90, -90), (0, 0.46)]]),
    "Q": (0.88, [ring(0.44, 0.5, 0.44, 0.5), [(0.52, 0.26), (0.84, -0.06)]]),
    "R": (0.62, [[(0, 0), (0, 1), (0.34, 1), *arc(0.34, 0.74, 0.27, 0.26, 90, -90), (0, 0.48)], [(0.34, 0.48), (0.62, 0)]]),
    "S": (0.6, [[*arc(0.3, 0.75, 0.28, 0.25, 30, 270, 18), *arc(0.3, 0.25, 0.3, 0.25, 90, -150, 18)]]),
    "T": (0.66, [[(0, 1), (0.66, 1)], [(0.33, 1), (0.33, 0)]]),
    "U": (0.64, [[(0, 1), (0, 0.32), *arc(0.32, 0.32, 0.32, 0.32, 180, 360), (0.64, 1)]]),
    "V": (0.72, [[(0, 1), (0.36, 0), (0.72, 1)]]),
    "W": (1.0, [[(0, 1), (0.25, 0), (0.5, 0.8), (0.75, 0), (1.0, 1)]]),
    "X": (0.68, [[(0, 1), (0.68, 0)], [(0.68, 1), (0, 0)]]),
    "Y": (0.7, [[(0, 1), (0.35, 0.5), (0.7, 1)], [(0.35, 0.5), (0.35, 0)]]),
    "Z": (0.64, [[(0, 1), (0.64, 1), (0, 0), (0.64, 0)]]),
    "1": (0.2, [[(0, 0.82), (0.2, 1), (0.2, 0)]]),
    "2": (0.58, [[*arc(0.29, 0.72, 0.28, 0.28, 165, -35, 16), (0, 0), (0.58, 0)]]),
    "3": (0.56, [[*arc(0.27, 0.76, 0.24, 0.24, 150, -90, 14), *arc(0.27, 0.26, 0.29, 0.26, 90, -150, 16)]]),
    "4": (0.62, [[(0.46, 0), (0.46, 1), (0, 0.3), (0.62, 0.3)]]),
    "5": (0.56, [[(0.5, 1), (0.08, 1), (0.03, 0.55), *arc(0.27, 0.32, 0.29, 0.32, 125, -150, 18)]]),
    "6": (0.58, [ring(0.29, 0.3, 0.29, 0.3), [(0.02, 0.38), (0.12, 0.72), (0.4, 1)]]),
    "7": (0.56, [[(0, 1), (0.56, 1), (0.18, 0)]]),
    "8": (0.58, [ring(0.29, 0.77, 0.23, 0.23), ring(0.29, 0.27, 0.29, 0.27)]),
    "9": (0.58, [ring(0.29, 0.7, 0.29, 0.3), [(0.56, 0.62), (0.46, 0.28), (0.18, 0)]]),
    "0": (0.72, [ring(0.36, 0.5, 0.34, 0.5), [(0.04, -0.04), (0.68, 1.04)]]),
    "!": (0.0, [[(0, 1), (0, 0.3)], [(0, 0.03), (0, 0)]]),
    '"': (0.26, [[(0, 1), (0, 0.66)], [(0.26, 1), (0.26, 0.66)]]),
    "#": (0.8, [[(0.18, 0), (0.32, 1)], [(0.5, 0), (0.64, 1)], [(0.02, 0.32), (0.74, 0.32)], [(0.08, 0.68), (0.8, 0.68)]]),
    "$": (0.6, [[*arc(0.3, 0.7, 0.27, 0.2, 30, 270, 16), *arc(0.3, 0.3, 0.29, 0.2, 90, -150, 16)], [(0.3, 1.04), (0.3, -0.04)]]),
    "%": (0.8, [ring(0.17, 0.79, 0.17, 0.2), ring(0.63, 0.21, 0.17, 0.2), [(0.7, 1), (0.1, 0)]]),
    "&": (0.76, [[(0.74, 0), (0.18, 0.66), *arc(0.32, 0.8, 0.18, 0.2, 200, -30, 12), (0.1, 0.42),
                  *arc(0.28, 0.24, 0.27, 0.24, 140, 300, 12), (0.72, 0.42)]]),
    "'": (0.1, [[(0.1, 1), (0, 0.7)]]),
    "(": (0.24, [arc(0.5, 0.5, 0.5, 0.62, 125, 235)]),
    ")": (0.24, [arc(-0.26, 0.5, 0.5, 0.62, 55, -55)]),
    "=": (0.6, [[(0, 0.68), (0.6, 0.68)], [(0, 0.34), (0.6, 0.34)]]),
    "-": (0.56, [[(0, 0.5), (0.56, 0.5)]]),
    "_": (0.7, [[(0, 0.2), (0.7, 0.2)]]),
    "~": (0.76, [[(0, 0.42), *arc(0.2, 0.46, 0.18, 0.16, 160, 30, 8), *arc(0.56, 0.54, 0.18, 0.16, 210, 340, 8), (0.76, 0.6)]]),
    "^": (0.5, [[(0, 0.3), (0.25, 0.9), (0.5, 0.3)]]),
    "\\": (0.44, [[(0, 1), (0.44, 0)]]),
    "/": (0.44, [[(0, 0), (0.44, 1)]]),
    "|": (0.0, [[(0, 1), (0, 0.6)], [(0, 0.4), (0, 0)]]),
    "@": (0.9, [[*arc(0.45, 0.5, 0.45, 0.5, -50, -352, 30), (0.88, 0.36), (0.66, 0.34), (0.66, 0.72)], ring(0.45, 0.5, 0.2, 0.22)]),
    "{": (0.26, [[(0.26, 1), (0.12, 0.96), (0.12, 0.6), (0, 0.5), (0.12, 0.4), (0.12, 0.04), (0.26, 0)]]),
    "}": (0.26, [[(0, 1), (0.14, 0.96), (0.14, 0.6), (0.26, 0.5), (0.14, 0.4), (0.14, 0.04), (0, 0)]]),
    "[": (0.26, [[(0.26, 1), (0, 1), (0, 0), (0.26, 0)]]),
    "]": (0.26, [[(0, 1), (0.26, 1), (0.26, 0), (0, 0)]]),
    "+": (0.7, [[(0, 0.5), (0.7, 0.5)], [(0.35, 0.86), (0.35, 0.14)]]),
    ";": (0.1, [[(0.1, 0.62), (0.1, 0.6)], [(0.1, 0.12), (0, -0.14)]]),
    ":": (0.0, [[(0, 0.64), (0, 0.62)], [(0, 0.1), (0, 0.08)]]),
    "*": (0.6, [[(0.3, 0.9), (0.3, 0.2)], [(0, 0.72), (0.6, 0.38)], [(0.6, 0.72), (0, 0.38)]]),
    "<": (0.6, [[(0.6, 0.86), (0, 0.5), (0.6, 0.14)]]),
    ">": (0.6, [[(0, 0.86), (0.6, 0.5), (0, 0.14)]]),
    ",": (0.12, [[(0.12, 0.14), (0, -0.14)]]),
    ".": (0.0, [[(0, 0.06), (0, 0.04)]]),
    "?": (0.5, [[*arc(0.24, 0.76, 0.24, 0.24, 165, -40, 14), (0.26, 0.42), (0.26, 0.28)], [(0.26, 0.03), (0.26, 0)]]),
    "£": (0.62, [[*arc(0.36, 0.74, 0.22, 0.26, 25, 180, 14), (0.18, 0.2), (0, 0), (0.62, 0)], [(0, 0.48), (0.44, 0.48)]]),
    "f": (0.5, [[*arc(0.44, 0.84, 0.16, 0.16, 60, 170, 8), (0.1, -0.06)], [(0.06, 0.6), (0.5, 0.6)]]),
}  # fmt: skip


def line(d, k, s, cx, base, h, w, ink, squeeze=1.0, gap=0.26):
    """Set `s` centred on cx (mm), baseline at `base` (mm from the top), cap height h, line width w."""
    ws = [G[c][0] if c != " " else 0.4 for c in s]
    x = cx - h * squeeze * (sum(ws) + gap * (len(s) - 1)) / 2
    for c, adv in zip(s, ws, strict=True):
        for st in G[c][1] if c != " " else ():
            p = [((x + a * h * squeeze) * k, (base - b * h) * k) for a, b in st]
            if len(p) > 1:
                d.line(p, fill=ink, width=round(w * k), joint="curve")
            for q in p:
                r = w * k / 2
                d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=ink)
        x += h * squeeze * (adv + gap)


def keytop(w, h, label, bg):
    ss = 3
    k = PPM * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    ink, cx = WHITE, w / 2
    if label in ("left", "right", "up", "down"):
        a = {"left": 180, "right": 0, "up": 90, "down": -90}[label]
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))

        def at(u, v):
            return ((cx + u * c - v * s) * k, (h / 2 - u * s - v * c) * k)

        d.line([at(-3.0, 0), at(1.4, 0)], fill=ink, width=round(0.62 * k))
        d.polygon([at(3.1, 0), at(0.7, 1.25), at(0.7, -1.25)], fill=ink)
    elif label[0] == "f" and len(label) == 2:
        line(d, k, "f", cx - 1.5, h / 2 + 1.7, 4.0, 0.5, ink)
        line(d, k, label[1], cx + 1.4, h / 2 + 2.1, 2.3, 0.45, ink)
    elif len(label) == 1:
        line(d, k, label, cx, h / 2 + 2.3, 4.6, 0.62, ink)
    elif len(label) == 2:
        up, low = label
        line(d, k, up, cx, h / 2 - 1.0, 3.6 if up not in "=~<>+*" else 3.9, 0.56, ink)
        line(d, k, low, cx, h / 2 + 4.6, 4.0, 0.58, ink)
    else:
        rows = label.split("\n")
        for i, s in enumerate(rows):
            base = h / 2 + 1.2 + (i - (len(rows) - 1) / 2) * 3.4
            line(d, k, s, cx, base, 2.35, 0.46, ink, min(1.0, (w - 1.2) / (0.93 * 2.35 * len(s))))
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


# --- printed lines ------------------------------------------------------------


def words(runs, cap, k, ink, width=None, track=0.0, lead=1.5, align="l", keep=False, fat=0.0):
    """Lines of runs [(face, text), ...] with cap height `cap` mm; `width` mm sets the
    printed width, by scaling, or with `keep` by stretching at the same height. fat: mm added round every stroke."""
    ss = 3
    kk = k * ss
    f = {n: face(n, 100) for ln in runs for n, _ in ln}
    size = {n: cap * kk * 100 / -x.getbbox("H", anchor="ls")[1] for n, x in f.items()}
    f = {n: face(n, s) for n, s in size.items()}

    def length(ln):
        return sum(f[n].getlength(s) + track * kk * len(s) for n, s in ln)

    wide, step = max(length(ln) for ln in runs), cap * lead * 1.4 * kk
    pad = 0.5 * kk
    im = art.Image.new("L", (round(wide + 2 * pad), round((len(runs) - 1) * step + cap * 1.75 * kk + 2 * pad)), 0)
    d = art.ImageDraw.Draw(im)
    for i, ln in enumerate(runs):
        x = pad + {"l": 0, "c": (wide - length(ln)) / 2, "r": wide - length(ln)}[align]
        for n, s in ln:
            for c in s if track else (s,):
                d.text((x, pad + cap * 1.3 * kk + i * step), c, font=f[n], fill=255, anchor="ls", stroke_width=round(fat * kk))
                x += f[n].getlength(c) + track * kk * len(c)
    box = im.getbbox()
    im = im.crop((max(0, box[0] - ss), max(0, box[1] - ss), box[2] + ss, box[3] + ss))
    w = round(width * k) if width else round(im.width / ss)
    h = im.height / ss if keep or not width else im.height * w / im.width
    return inked(im.resize((w, round(h)), art.Image.LANCZOS), ink)


# --- cub ----------------------------------------------------------------------

CUBK = ((205, 62, 34), (20, 142, 80), (18, 86, 178))


def cub(k, inks, gold, name="653", foot=None):
    """The mark in units of the straight photo: 1140 wide, letters 332 high, stem 445."""
    ss = 2
    u = k * ss
    im = art.Image.new("RGBA", (round(1142 * u), round((450 + (100 if foot else 0)) * u)), (*inks[0], 0))
    d = art.ImageDraw.Draw(im)

    def rr(x0, y0, x1, y1, r, ink, corners):
        d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), radius=r * u, fill=ink, corners=corners)

    no = (0, 0, 0, 0)
    c, g, b = inks
    rr(20, 116, 352, 448, 84, (*c, 255), (True, False, False, True))
    rr(150, 234, 360, 332, 24, no, (True, False, False, True))
    rr(382, 116, 740, 448, 84, (*g, 255), (False, False, True, True))
    rr(504, 100, 618, 330, 30, no, (False, False, True, True))
    rr(776, 116, 1136, 448, 84, (*b, 255), (False, True, True, False))
    rr(776, 0, 900, 200, 1, (*b, 255), (False, False, False, False))
    rr(900, 228, 1014, 334, 14, no, (True, True, True, True))

    def put(txt, x0, x1, y0, y1, fat):
        f = face("heavy" if fat else "helvb", 300)
        a = f.getbbox(txt)
        t = art.Image.new("L", (a[2] - a[0], a[3] - a[1]), 0)
        art.ImageDraw.Draw(t).text((-a[0], -a[1]), txt, font=f, fill=255)
        t = t.resize((round((x1 - x0) * u), round((y1 - y0) * u)), art.Image.LANCZOS)
        im.paste((*gold, 255), (round(x0 * u), round(y0 * u)), t)

    put("MICRO", 2, 372, 12, 92, False)
    put("VITEC", 376, 734, 12, 92, True)
    if name:
        put(name, 922, 1136, 4, 86, False)
    if foot:
        put(foot, 90, 1080, 474, 544, False)
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS)


def rating(k):
    """Grey plate at the rear; the model and serial fields stay empty."""
    ss = 2
    u = k * ss
    w, h = 73, 57
    ink = (34, 40, 56)
    im = art.Image.new("RGB", (round(w * u), round(h * u)), (130, 146, 164))
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, cap, n="helvb", anchor="ls"):
        px = cap * u * 100 / -face(n, 100).getbbox("H", anchor="ls")[1]
        d.text((x * u, y * u), s, font=face(n, px), fill=ink, anchor=anchor)

    t(21, 7.5, "WARNING HIGH", 2.9, anchor="ms")
    t(21, 12, "VOLTAGE", 2.9, anchor="ms")
    for i, s in enumerate(("IT IS DANGEROUS TO", "OPERATE THE DISPLAY", "WITH THIS COVER", "REMOVED")):
        t(3, 15.8 + i * 3.1, s, 1.85)
    t(10, 28.3, "230V ~ 50HZ", 1.85)
    d.polygon([(x * u, y * u) for x, y in ((45.4, 3), (40.6, 14.6), (42.4, 14.0), (38.4, 25), (44, 11.6), (42.2, 12.2))], fill=ink)
    for i, s in enumerate(("Manufactured by:-", "MICROVITEC", "FUTURES WAY", "BOLLING ROAD", "BRADFORD.", "WEST YORKS", "ENGLAND")):
        t(48, 5.6 + i * 3.2, s, 1.95)
    d.line([(0, 30.6 * u), (w * u, 30.6 * u)], fill=ink, width=round(0.35 * u))
    t(3, 39, "MODEL No. —", 1.8)
    d.rounded_rectangle((24 * u, 33.2 * u, 66 * u, 42.6 * u), radius=1.4 * u, fill=(222, 224, 224))
    t(3, 50, "SERIAL No. —", 1.8)
    d.rectangle((26 * u, 45.6 * u, 58 * u, 53 * u), outline=ink, width=round(0.35 * u))
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def artwork(a, keys, top):
    out, pics = {}, []
    at = art.Atlas(2048, 2048, pad=4)

    def put(name, pic, k=None):
        """k: pixels per mm, so that the model can place the print at its true size."""
        pics.append((name, pic, pic.height / k if k else 0))

    k = 24
    put("owl", owl(k, CREAM), k)
    put("bbc1", words([[("slab", "BRITISH BROADCASTING CORPORATION")]], 2.15, k, CREAM, 59.0, 0.05, keep=True), k)
    put("bbc2", words([[("slab", "MICROCOMPUTER SYSTEM")]], 2.8, k, CREAM, 59.2, 0.08, keep=True, fat=0.055), k)
    put("badge", cub(0.5, CUBK, (176, 172, 164)))
    k = 16
    put("rating", rating(10).convert("RGBA"), 10)
    black = (20, 20, 22)
    put("ctrlcub", cub(0.4, (black,) * 3, black, None, "COLOUR DISPLAYS"))
    for s in ("CONTRAST", "OFF", "ON", "T.T.L."):
        put(s, words([[("helv", s)]], 2.7, k, black, track=0.12), k)
    for s in ("cassette\nmotor", "caps\nlock", "shift\nlock"):
        put("l_" + s[:4], words([[("light", x)] for x in s.split("\n")], 2.75, k, CREAM, lead=1.12, align="c"), k)
    put("designed", words([[("light", "Designed by "), ("helvb", "Acorn Computers Limited, Cambridge. England")]], 2.65, 15, SILVER, 131.5), 15)
    put("registered", words([[("light", "©1981 Registered design.")]], 2.65, k, SILVER, 49.5), k)
    for s, w in (("UHF out", 16), ("video out", 16.6), ("RGB", 9.6), ("RS423", 13.4), ("cassette", 15.6), ("analogue in", 21.8), ("econet", 12.7)):
        put(s, words([[("light", s)]], 2.5, k, SILVER, w), k)
    put("psu1", words([[("helvb", "Manufactured to BS415")], [("helvb", "by  BSR (UK)")]], 2.3, k, SILVER, 38, 0.18, 1.35), k)
    put("On", words([[("helvb", "On")]], 2.6, k, SILVER), k)
    put("Off", words([[("helvb", "Off")]], 2.6, k, SILVER), k)
    put("volts", words([[("helvb", "220-240V")], [("helvb", "50/60 HZ")], [("helvb", "50 WATTS")]], 2.0, k, SILVER, track=0.2, lead=1.25), k)
    under(put, k)
    for name, pic, h in sorted(pics, key=lambda p: -p[1].height):  # tall ones first: full shelves
        out[name] = (at.add(pic), pic.width / pic.height, h)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (16, 16), (*(int(c[i : i + 2], 16) for i in (1, 3, 5)), 255)))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/bbc_prints.png")

    ka = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    blank = {}
    for n, c in (("k", CAP), ("r", RED), ("b", BROWN)):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    tone = {"k": CAP, "r": RED, "b": BROWN}
    out["keys"] = [{"top": ka.add(keytop(*top(q["w"]), q["label"], tone[q["tone"]])), "blank": blank[q["tone"]]} for q in keys]
    ka.im.convert("RGB").save(f"{a}/bbc_keys.png")
    out["capblank"] = blank["k"]
    return out


def pieces(runs, w, h, base, k, ink):
    """Text runs (string, x, size as cap height, drop) in mm on one line, for the two names set by hand."""
    ss = 4
    u = k * ss
    im = art.Image.new("L", (round(w * u), round(h * u)), 0)
    d = art.ImageDraw.Draw(im)
    x = 0.1
    for s, cap, drop, gap in runs:
        f = face("light", cap * u / 0.72)
        d.text(((x + gap) * u, (base + drop) * u), s, font=f, fill=255, anchor="ls")
        x += gap + d.textlength(s, font=f) / u
    return im, d, x, u


def tube_mark(k, ink):
    """tube with a large ringed R standing a little high."""
    w, h, base = 12.6, 3.7, 3.1
    im, d, x, u = pieces([("tube", 2.6, 0, 0)], w, h, base, k, ink)
    r, cx, cy = 1.72, x + 1.95, 1.78
    d.ellipse(((cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u), outline=255, width=round(0.26 * u))
    d.text((cx * u, cy * u), "R", font=face("light", 2.3 * u / 0.72), fill=255, anchor="mm")
    return inked(im.resize((round(w * k), round(h * k)), art.Image.LANCZOS), ink)


def mhz(k, ink):
    """1MHz BUS with the z small and below the line."""
    w, h, base = 16.4, 3.7, 2.9
    im, _, _, _ = pieces([("1MH", 2.6, 0, 0), ("z", 1.5, 0.6, 0.1), ("BUS", 2.6, 0, 0.9)], w, h, base, k, ink)
    return inked(im.resize((round(w * k), round(h * k)), art.Image.LANCZOS), ink)


def under(put, k):
    """The black label in the recess below; names after the ports, then the small print."""
    ink = SILVER
    put("u_tube®", tube_mark(k, ink), k)
    put("u_1MHz BUS", mhz(k, ink), k)
    for s in ("user port", "printer", "disc drive", "serial number"):
        put("u_" + s, words([[("light", s)]], 2.6, k, ink, track=0.12), k)
    tri = art.Image.new("L", (90, 60), 0)
    art.ImageDraw.Draw(tri).polygon([(2, 58), (45, 2), (88, 58)], fill=255)
    put("u_arrow", inked(tri.resize((45, 30), art.Image.LANCZOS), ink), k)

    def para(name, head, lines, width):
        rows = [[("helvb", head)]] if head else []
        rows += [ln if isinstance(ln, list) else [("light", ln)] for ln in lines]
        put(name, words(rows, 2.7, k, ink, width, lead=1.14), k)

    para("u_caution", "caution", ["before opening this case ensure that the", "product is disconnected from the mains",
         [("light", "power and that all "), ("helvb", "four"), ("light", " fixing screws")], "are removed."], 68.5)  # fmt: skip
    para("u_warning", "warning", ["this product must have sufficient", "ventilation around the base grille", "and at the rear."], 57)
    para("u_power", None, ["auxiliary power output", "+   5v DC @ 1·25A", "+ 12v DC @ 1·25A", "–   5v DC @    75ma"], 36)
    para("u_design", None, ["Industrial design by Allen Boothroyd", "Assembled in United Kingdom."], 59)
    k = 6
    sticker = art.Image.new("RGBA", (round(50 * k), round(13.4 * k)), (38, 34, 36, 255))
    art.ImageDraw.Draw(sticker).rectangle((2.3 * k, 2.2 * k, 47.7 * k, 10.9 * k), fill=(214, 215, 216, 255))
    put("u_serial", sticker, k)
