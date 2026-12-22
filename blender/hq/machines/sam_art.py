"""Printed matter of the MGT SAM Coupé: marks, key legends, port labels, the labels of the computer and of its supply.
Drawn from the photos named in sam.sources.md. `artwork(a, tv)` makes both atlases."""

import math
import os

import art
from machines import sam_marks as marks

SYS = "/System/Library/Fonts/"
FACES = {  # name: (file, face, free stand-in)
    "bold": (SYS + "Helvetica.ttc", 1, "Nimbus Sans:bold"),
    "med": (SYS + "HelveticaNeue.ttc", 10, "Nimbus Sans:regular"),
    "reg": (SYS + "Helvetica.ttc", 0, "Nimbus Sans:regular"),
    "cond": (SYS + "HelveticaNeue.ttc", 4, "Nimbus Sans Narrow:bold"),
}
BLUE, RED, WHITE, CREAM, BLACK = (4, 15, 92), (166, 20, 24), (226, 226, 222), (228, 219, 196), (22, 22, 23)
LIGHT, DARK, PRINT = (156, 150, 135), (103, 99, 90), (6, 6, 6)  # keys and their print
# plain small parts, folded into one draw
SWATCH = {"void": "#050506", "black": "#141416", "soft": "#202022", "steelblack": "#17171a", "socket": "#36363b", "face": "#55555b", "nickel": "#8b8a84", "screw": "#a9a8a4", "brass": "#8d7a4a",
          "cream": "#cfc8b4", "reset": "#c0201f", "foot": "#17205e", "door": "#12447a", "lamp": "#8a827f", "lead": "#131315", "slotgrey": "#6f6a60", "psuslot": "#7d7f79", "psuin": "#26241f"}  # fmt: skip
KPPM = 12.5

# --- keys ----------------------------------------------------------------------
# rows from the rear: (left edge, right edge, tone, legend, upper legend); x in mm from the middle of the machine
A, B = "a", "b"


def even(x0, x1, names, tone=A):
    w = (x1 - x0) / len(names)
    return [(x0 + i * w, x0 + (i + 1) * w, tone, *(n if isinstance(n, tuple) else (n, ""))) for i, n in enumerate(names)]


PAD = (114.9, 135.6, 156.6, 177.7)


def pad(names):
    return [(PAD[i], PAD[i + 1], A, n, "") for i, n in enumerate(names)]


ROWS = [
    [(-176.9, -156.2, B, "ESC", ""), *even(-156.2, 85.4, [("1", "!"), ("2", "@"), ("3", "#"), ("4", "$"), ("5", "%"), ("6", "&"), ("7", "stroke"), ("8", "("), ("9", ")"), ("0", "~"), ("-", "/"), ("+", "*")]),
     (85.4, 114.9, B, "DELETE", ""), *pad(("F7", "F8", "F9"))],
    [(-176.9, -145.2, B, "TAB", ""), *even(-145.2, 95.1, [("Q", "<"), ("W", ">"), "E", ("R", "["), ("T", "]"), "Y", "U", "I", "O", "P", ("=", "over"), ("\u201d", "\u00a9")]), *pad(("F4", "F5", "F6"))],
    [(-176.9, -140.6, B, "CAPS", ""), *even(-140.6, 79.7, ["A", "S", "D", ("F", "{"), ("G", "}"), ("H", "up"), "J", "K", ("L", "\u00a3"), ";", ":"]), *pad(("F1", "F2", "F3"))],
    [(-176.9, -131.0, B, "SHIFT", ""), *even(-131.0, 70.1, ["Z", ("X", "?"), "C", "V", "B", "N", "M", ",", ".", ("INV", "\\")]), (70.1, 114.9, B, "SHIFT", ""), *pad(("F0", "au", "dot"))],
    [(-176.9, -140.9, B, "SYMBOL", ""), (-140.9, -110.6, B, "CNTRL", ""), (-110.6, 49.8, A, "", ""), (49.8, 79.1, B, "EDIT", ""), (79.1, 114.9, B, "SYMBOL", ""), *pad(("al", "ad", "ar"))],
]  # fmt: skip
ROW_TOP, ROW_H = 177.5, 20.34  # distance up the slope of the rear edge of the first row; pitch of the rows
TOP_LESS = (6.2, 5.4)  # how much smaller the top of a cap is than its pitch
RETURN = (79.7, 95.1, 114.9)  # left edge below, left edge above, right edge


def keys():
    """(row, x0, x1, tone, legend, upper legend) of all keys but the L-shaped RETURN."""
    return [(r, *k) for r, row in enumerate(ROWS) for k in row]


def face(name, px):
    path, index, spec = FACES[name]
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)), index=index)
    return art.font(spec, px)


def ink(s, name, cap, color, k, width=None, fat=0.0):
    """Text with capitals `cap` mm high at k pixels a mm, cropped to its ink; `width` mm squeezes it, `fat` mm thickens every edge.
    Returns the picture and how far its lower edge lies under the base line (mm)."""
    ss = 3
    f = face(name, 200)
    f = face(name, 200 * cap * k * ss / -f.getbbox("H", anchor="ls")[1])
    q = cap * k * ss
    im = art.Image.new("L", (round(f.getlength(s) + 4 * q), round(3 * q)), 0)
    art.ImageDraw.Draw(im).text((2 * q, 2 * q), s, font=f, fill=255, anchor="ls", stroke_width=round(fat * k * ss))
    b = im.getbbox()
    im = im.crop(b)
    w = im.width / ss if width is None else width * k
    im = im.resize((max(1, round(w)), max(1, round(im.height / ss))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out, (b[3] - 2 * q) / (k * ss)


class Sheet:
    """A w x h mm picture; places are given in mm from the upper left corner."""

    def __init__(self, w, h, k, bg):
        self.k, self.im = k, art.Image.new("RGBA", (round(w * k), round(h * k)), bg)

    def text(self, s, name, cap, x, base, color, width=None, mid=False, fat=0.0):
        p, low = ink(s, name, cap, color, self.k, width, fat)
        x = x * self.k - (p.width / 2 if mid else 0)
        self.im.alpha_composite(p, (max(0, round(x)), max(0, round((base + low) * self.k) - p.height)))

    def put(self, pic, x, y):
        self.im.alpha_composite(pic, (round(x * self.k), round(y * self.k)))

    def box(self, x0, y0, x1, y1, fill=None, line=None, w=0.0):
        k = self.k
        art.ImageDraw.Draw(self.im).rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=fill, outline=line, width=max(1, round(w * k)))


def filled(shapes, w, h, s, off, color, holes=(), ss=4):
    """Outlines (y down, scaled by s pixels a unit after adding `off`) as one w x h pixel picture."""
    im = art.Image.new("L", (round(w * ss), round(h * ss)), 0)
    d = art.ImageDraw.Draw(im)
    for group, v in ((shapes, 255), (holes, 0)):
        for p in group:
            d.polygon([((x + off[0]) * s * ss, (y + off[1]) * s * ss) for x, y in p], fill=v)
    out = art.Image.new("RGBA", (round(w), round(h)), (*color, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def smooth(p, corner=48.0):
    """A traced outline with its small facets rounded off; vertices that turn more than `corner` degrees stay."""
    for _ in range(2):
        out = []
        for i, b in enumerate(p):
            a, c = p[i - 1], p[(i + 1) % len(p)]
            t = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]))
            if abs((t + 180) % 360 - 180) > corner:
                out.append(b)
            else:
                out += [tuple(b[j] * 0.8 + q[j] * 0.2 for j in (0, 1)) for q in (a, c)]
        p = out
    return p


SAM_W, SAM_H, SAM_UP = 330.0, 79.0, 4.5  # the whole mark in its own units; the accent stands above the letters


def sam(width, k, blue=BLUE, red=RED, thin=False, m=0):
    """The SAM coupé mark, `width` mm from the S to the end of the accent, at k pixels a mm, `m` units of margin."""
    s = width * k / SAM_W
    w, h, off = (SAM_W + 2 * m) * s, (SAM_H + 2 * m) * s, (0.5 + m, SAM_UP + m)
    a = filled([smooth(marks.S), *marks.AM, *marks.TRIANGLE], w, h, s, off, blue, marks.AM_HOLE)
    script = [smooth([(x + (0 if thin else 2.0), y) for x, y in p], 60) for p in (marks.SCRIPT_THIN if thin else marks.SCRIPT)]
    return art.Image.alpha_composite(a, filled(script[:2], w, h, s, off, red, script[2:]))


def mgt(width, k, blue=BLUE, red=RED, m=0):
    s = width * k / 541
    w, h = (541 + 2 * m) * s, (131 + 2 * m) * s
    a = filled(marks.MGT, w, h, s, (0.5 + m, m), blue)
    return art.Image.alpha_composite(a, filled(marks.MGT_POINTS, w, h, s, (0.5 + m, m), red)) if red else a


NAME_W, NAME_H = 460.0, 41.0  # the name line in the units of the M.G.T mark; capitals 28.9 high
NAME_AT = (70.0, 146.0)  # its place in those units: 15 under the mark


def name(width, k, color=BLUE):
    """MILES GORDON TECHNOLOGY plc, `width` mm wide."""
    s = width * k / NAME_W
    return filled([smooth(p) for p in marks.NAME], (NAME_W + 1) * s, NAME_H * s, s, (0.5, 0.4), color, [smooth(p, 60) for p in marks.NAME_HOLES])


def plate():
    """Label under the computer, 89 x 67.6 mm. The field of the number is left empty."""
    s = Sheet(89, 67.6, 11.5, (*BLACK, 255))
    s.box(0, 0, 88.9, 67.5, line=(150, 150, 148), w=0.18)
    s.put(sam(62.2, s.k, WHITE, WHITE, True), 13.0, 1.4)
    for y in (17.9, 38.5, 47.2):
        s.box(2.6, y - 0.12, 85.4, y + 0.12, fill=WHITE)
    s.text("POWER: 5 v DC @ 2A  12 v DC @ 200 mA", "med", 3.0, 2.6, 25.0, WHITE, 81.8)
    s.text("SERIAL No.", "med", 3.1, 2.6, 33.0, WHITE, 23.0)
    s.box(27.6, 26.4, 80.7, 36.6, fill=CREAM)
    s.text("NO USER SERVICEABLE PARTS INSIDE", "bold", 2.75, 44.0, 43.8, WHITE, 78.2, True)
    s.put(name(66.4, s.k, WHITE), 10.4, 51.6)
    s.text("MADE IN UK", "reg", 2.75, 43.0, 64.0, WHITE, 21.2, True)
    return s.im


def psu_label():
    """134 x 26 mm, on the lid of the supply."""
    s = Sheet(134, 26, 11.5, (*CREAM, 255))
    s.box(0, 0, 133.95, 25.95, line=(96, 90, 80), w=0.2)
    s.box(2.1, 2.1, 131.9, 23.9, line=BLACK, w=0.5)
    s.put(sam(53.0, s.k, BLACK, BLACK, True), 7.2, 5.6)
    s.text("Power Supply Unit", "bold", 4.4, 78.6, 15.2, BLACK, 48.4)
    return s.im


def psu_under():
    """55 x 54.5 mm, under the supply."""
    s = Sheet(55, 54.5, 13.5, (*BLACK, 255))
    s.box(0, 0, 54.9, 54.4, line=WHITE, w=0.22)
    s.put(mgt(41.5, s.k, WHITE, WHITE), 10.2, 4.6)
    u = 41.5 / 541
    s.put(name(NAME_W * u, s.k, WHITE), 10.2 + NAME_AT[0] * u, 4.6 + NAME_AT[1] * u)
    rows = [("POWER SUPPLY/TV MODULATOR", 1.8, 26.4, 38.0), ("INPUT:", 1.8, 29.9, 8.0), ("240", 12.6, 29.9, 4.4), ("50 Hz", 21.6, 29.9, 6.6), ("OUTPUT:", 1.8, 33.4, 10.0),
            ("5 VOLT 2 AMP DC", 12.6, 33.4, 19.8), ("12 VOLT 100 mA DC", 12.6, 36.9, 22.0), ("DISCONNECT FROM MAINS", 1.8, 41.4, 29.5), ("WHEN NOT IN USE", 1.8, 44.6, 20.0),
            ("WARNING LIVE PARTS INSIDE", 1.8, 48.4, 32.0), ("DO NOT REMOVE COVERS", 1.8, 51.6, 28.8)]  # fmt: skip
    for t, x, base, w in rows:
        s.text(t, "med", 1.85, x, base, WHITE, w)
    wave, _ = ink("~", "bold", 3.6, WHITE, s.k, 3.0)
    s.put(wave, 17.9, 28.3)
    s.box(41.2, 42.0, 50.0, 50.8, line=WHITE, w=0.6)
    s.box(43.4, 44.2, 47.8, 48.6, line=WHITE, w=0.6)
    return s.im


# --- legends -------------------------------------------------------------------------


FAT = 0.07  # mm added to every edge of the legends


def chevron(d, x, y, way, k, r=1.5, w=0.66):
    """Arrow head of the cursor keys: two strokes, `way` one of l r u d; x, y its middle in mm."""
    p = {"l": ((0.7, -1), (-0.7, 0), (0.7, 1)), "r": ((-0.7, -1), (0.7, 0), (-0.7, 1)), "u": ((-1.1, 0.6), (0, -0.6), (1.1, 0.6)), "d": ((-1.1, -0.6), (0, 0.6), (1.1, -0.6))}[way]
    d.line([((x + a * r) * k, (y + b * r) * k) for a, b in p], fill=(*PRINT, 255), width=round(w * k), joint="curve")


def keytop(w, h, tone, legend, upper):
    s = Sheet(w, h, KPPM, (*(LIGHT if tone == A else DARK), 255))
    d, k = art.ImageDraw.Draw(s.im), KPPM
    if tone == B:
        if legend == "ESC":
            s.text(legend, "reg", 2.3, 1.3, h - 5.4, PRINT, fat=FAT)
        else:
            s.text(legend, "reg", 2.3, w / 2, h - 5.4, PRINT, None, True, fat=FAT)
    elif legend[0] == "F" and len(legend) == 2:
        s.text(legend, "reg", 2.3, 1.7, h - 5.6, PRINT, fat=FAT)
    elif legend == "INV":
        s.text(legend, "reg", 2.1, 1.3, h - 2.4, PRINT, fat=FAT)
    elif len(legend) == 2 and legend[0] == "a":
        x, y = {"l": (3.7, h - 7.0), "u": (6.4, h - 10.6), "d": (7.0, h - 3.8), "r": (9.4, h - 7.0)}[legend[1]]
        chevron(d, x, y, legend[1], k)
    elif legend == "dot":
        d.ellipse([q * k for q in (6.9, h - 7.6, 7.6, h - 6.9)], fill=(*PRINT, 255))
    elif legend == "\u201d":
        for i in (0, 1.1):
            d.polygon([((1.9 + i + a) * k, (h - 4.6 + b) * k) for a, b in ((0.35, 0), (0.85, 0), (0.45, 1.5), (0.1, 1.5))], fill=(*PRINT, 255))
    else:
        s.text(legend, "reg", 4.0 if legend.isalpha() else 3.8, 1.6, h - 2.5, PRINT, fat=FAT)
    if upper == "over":
        d.line([(1.8 * k, 2.6 * k), (5.2 * k, 2.6 * k)], fill=(*PRINT, 255), width=round(0.36 * k))
    elif upper == "stroke":
        d.polygon([((2.3 + a) * k, (h - 12.7 + b) * k) for a, b in ((0.45, 0), (0.98, 0), (0.5, 1.35), (0.12, 1.35))], fill=(*PRINT, 255))
    elif upper == "up":
        d.line([(3.1 * k, 2.4 * k), (3.1 * k, 5.2 * k)], fill=(*PRINT, 255), width=round(0.34 * k))
        d.polygon([(a * k, b * k) for a, b in ((3.1, 1.6), (2.2, 3.4), (4.0, 3.4))], fill=(*PRINT, 255))
    elif upper:
        s.text(upper, "reg", 4.0 if upper == "*" else 2.7, 2.0, h - (9.0 if upper == "*" else 10.2), PRINT, fat=FAT)
    return s.im


def return_top():
    """Bounding box of the L-shaped cap; only the print matters."""
    x0, _, x1 = RETURN
    w, h = x1 - x0 - TOP_LESS[0], 2 * ROW_H - TOP_LESS[1]
    s = Sheet(w, h, KPPM, (*DARK, 255))
    s.text("RETURN", "reg", 2.3, w / 2 - 1.0, h - 5.4, PRINT, None, True, fat=FAT)
    return s.im


def skirt(tone):
    """The sloping sides of a cap, foot to top: dark down between the keys, then evenly lit. Painted, since the shade map,
    which looks straight down, has a texel or two for the nearly upright front skirts and draws bars on them."""
    im = art.Image.new("RGBA", (24, 160))
    for y in range(160):
        f = 0.25 + 0.7 * (1 - (y / 159) ** 2.2)
        im.paste((*(round(c * f) for c in tone), 255), (0, y, 24, y + 1))
    return im


# --- everything ------------------------------------------------------------------------
# labels of the port panel: text, width, height of the capitals (mm)
PORTS = {"BREAK": 11.6, "MIDI OUT": 15.0, "MIDI IN": 11.4, "NETWORK": 17.4, "JOYSTICK": 17.0, "MOUSE": 12.4, "RESET": 11.0, "EXPANSION CONNECTOR": 41.5, "CASSETTE": 16.8,
         "LIGHT PEN/GUN": 21.5, "AUDIO OUT": 15.0, "ON/OFF": 12.2, "SCART": 11.8, "POWER": 13.0}  # fmt: skip
PORT_CAP = 2.85


def artwork(a, tv):
    """All artwork; `tv` holds the television's pictures: name -> (picture, height in mm)."""
    from machines import tv_fidelity14_art

    at = art.Atlas(2048, 2048, bg=(*LIGHT, 255), pad=5)
    out = {"keys": []}

    def texel(c):
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (20, 20), (*c, 255)))
        return ((u0 + u1) / 2, (v0 + v1) / 2) * 2

    out["return"] = at.add(return_top())
    out["tone"] = {A: texel(LIGHT), B: texel(DARK)}
    out["skirt"] = {A: at.add(skirt(LIGHT)), B: at.add(skirt(DARK))}
    for _, x0, x1, tone, legend, upper in keys():
        w, h = x1 - x0 - TOP_LESS[0], ROW_H - TOP_LESS[1]
        out["keys"].append(at.add(keytop(w, h, tone, legend, upper)) if legend else out["tone"][tone])
    at.im.convert("RGB").save(f"{a}/sam_keys.png")

    k = 18.0
    pics = dict(tv)
    for s, w in PORTS.items():
        p, _ = ink(s, "cond", PORT_CAP, WHITE, k, w)
        pics[s] = (p, p.height / k)
    pics["sam"] = (sam(78.4, k, m=5), 78.4 * (SAM_H + 10) / SAM_W)
    pics["mgt"] = (mgt(39.5, 22.0, m=8), 39.5 * 147 / 541)
    pics["name"] = (name(39.5 * NAME_W / 541, 30.0), 39.5 * NAME_H / 541)
    pics["plate"], pics["psulabel"], pics["psuunder"] = (plate(), 67.6), (psu_label(), 26.0), (psu_under(), 54.5)
    at = art.Atlas(4096, 1536)
    out["swatch"] = {}
    for n, c in {**SWATCH, **tv_fidelity14_art.SWATCH}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        c = 14 if n in ("sam", "mgt", "name") else 0  # clear border round the marks on white: no neighbour bleeds in from afar
        big = art.Image.new("RGBA", (pic.width + 2 * c, pic.height + 2 * c), (0, 0, 0, 0))
        big.paste(pic, (c, c))
        u0, v0, u1, v1 = at.add(big)
        out[n] = ((u0 + c / at.im.width, v0 + c / at.im.height, u1 - c / at.im.width, v1 - c / at.im.height), pic.width / pic.height)
    at.im.save(f"{a}/sam_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    return out
