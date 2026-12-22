"""Apple Lisa 2 printed matter: rainbow badge, rear badge, underside labels, port names, legends.

The apple's outline is the one traced in apple_art; the stripe heights are the Lisa badge's own,
read off a square-on seller photo (840018020225/05). Legends follow Commons
"Apple A6MB101 keyboard top.jpg"; labels follow seller photos 840155874994/04, 06 and 07.
Serial and network numbers are left blank.
"""

import apple_art
import art
import keyboard as kb

INK = (38, 37, 35)
NAVY = (38, 41, 54)
PAPER = (206, 204, 192)
SHADE = (104, 97, 78)
# lower edge of each stripe, thousandths from the leaf's tip to the foot
STRIPES = ((392, "#4a9f4d"), (520, "#f4b934"), (635, "#ea7c2c"), (757, "#d93f48"), (878, "#6f3c96"), (1000, "#2b83cc"))
SWATCH = {"dark": "#131312", "void": "#060606", "white": "#d6d3c6", "cover": "#dad6c6",
          "taupe": "#857b69", "pinhole": "#1a1917", "ivory": "#cfcab9", "lamp": "#ffc890", "led": "#8ee02e",
          "rubber": "#4b4741", "grey": "#87837a", "pink": "#c08a84", "brown": "#6c6252", "brass": "#a5834a", "shade": "#2f2a20", "olive": "#7c7362"}  # fmt: skip
TOPCUT = (6.4, 5.8)


def rainbow(n, ground=None):
    im = art.Image.new("RGB", (n, n), "#ffffff")
    d = art.ImageDraw.Draw(im)
    y = 0
    for f, col in STRIPES:
        y1 = (66 + f * 0.854) * n / 1000
        d.rectangle((0, y, n, y1), fill=col)
        y = y1
    out = art.Image.new("RGBA", (n, n), ground or (150, 145, 130, 0))
    out.paste(im, (0, 0), apple_art.apple_mask(n))
    return out


def rear_badge(h=300):
    """Grey plate 18 x 17 mm in a silver rim, the apple raised on it."""
    w = round(h * 18 / 17)
    im = art.Image.new("RGBA", (w, h), (134, 130, 118, 255))
    n = round(h * 0.95)
    at = ((w - n) // 2 + h // 40, round(h * 0.02))
    m = apple_art.apple_mask(n)
    im.paste((84, 80, 70, 255), (at[0] + h // 60, at[1] + h // 60), m)
    im.paste(rainbow(n), at, m)
    return apple_art.rim(im)


class Sheet:
    """A label drawn in millimetres."""

    def __init__(self, w, h, k, bg=(0, 0, 0, 0), r=0.0):
        self.k = k
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*bg[:3], 0))
        self.d = art.ImageDraw.Draw(self.im)
        if len(bg) == 3:
            self.d.rounded_rectangle((0, 0, self.im.width - 1, self.im.height - 1), r * k, fill=bg)

    def text(self, x, y, s, size, bold=True, ink=INK, anchor="ls"):
        """`size` is the cap height in mm, y the baseline."""
        f = art.font("Nimbus Sans:bold" if bold else "Nimbus Sans", size * self.k * 1.372)
        self.d.text((x * self.k, y * self.k), s, font=f, fill=ink, anchor=anchor)

    def line(self, *p, w=0.3, ink=INK):
        self.d.line([(x * self.k, y * self.k) for x, y in p], fill=ink, width=max(1, round(w * self.k)), joint="curve")

    def box(self, x0, y0, x1, y1, w=0.3, r=0.0, ink=INK, fill=None):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, outline=ink, width=max(1, round(w * k)), fill=fill)

    def ring(self, x, y, r, w=0.3, ink=INK):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=ink, width=max(1, round(w * k)))

    def apple(self, x, y, s, ink):
        n = round(s * self.k)
        self.im.paste((*ink, 255), (round(x * self.k), round(y * self.k)), apple_art.apple_mask(n))


def rating(k=8):
    """Model label under the front, 79 x 114 mm, read with the head turned; no serial number."""
    s = Sheet(79, 114, k, PAPER, 2)
    s.box(0, 0, 79, 10, 0.1, 2, NAVY, NAVY)
    s.box(0, 5, 79, 10, 0.1, 0, NAVY, NAVY)
    s.apple(10, 1.2, 7.6, (232, 230, 222))
    s.text(18, 7.2, "apple computer", 4.4, ink=(232, 230, 222))
    s.text(9, 13.2, "Apple, the apple logo and Lisa are trademarks of", 1.75)
    s.text(9, 16.4, "Apple Computer, Inc., Cupertino, California 95014", 1.75)
    s.line((0, 20), (79, 20), w=0.6)
    s.text(9, 25, "Model Number", 1.75)
    s.text(9, 29.4, "A6SB100", 2.5)
    s.text(9, 33.4, "Made in USA", 1.75)
    s.text(42, 25, "Memory Option", 1.75)
    s.text(42, 29.4, "A6SB108", 2.5)
    for i in range(6):
        s.line((42, 37 + 4.2 * i), (68, 37 + 4.2 * i), w=0.25)
    s.line((0, 61), (79, 61), w=0.6)
    s.ring(15, 70, 5.8, 0.35)
    s.text(15, 71.3, "UL", 3.0, anchor="ms")
    s.text(23, 67.6, "Listed", 1.75)
    s.text(23, 70.6, "Office Equip.", 1.75)
    s.text(23, 73.6, "126Z", 1.75)
    s.ring(49, 70, 5.6, 1.0)
    s.text(49, 71.6, "SA", 3.2, anchor="ms")
    s.line((0, 80), (79, 80), w=0.6)
    s.box(8, 83, 66, 88, 0.3)
    s.text(12, 87, "FCC ID: BCG9GRA6SB100", 2.6)
    for i, t in enumerate(("Certified to comply with Class B limits, Part 15 of",
                           "FCC Rules. See instructions if interference to",
                           "radio reception is suspected.")):  # fmt: skip
        s.text(9, 91.6 + 2.9 * i, t, 1.75)
    s.line((0, 100), (79, 100), w=0.6)
    s.text(9, 104.4, "This product complies with DHHS Rules 21", 1.75)
    s.text(9, 107.4, "CFR Chapter J applicable at date of manufacture.", 1.75)
    s.text(1, 112.6, "B1", 1.5, False)
    s.text(66, 112.6, "825-4043-A", 1.2)
    return s.im


def serial(k=8):
    s = Sheet(69, 29, k, PAPER, 3)
    s.box(0, 0, 69, 9, 0.1, 3, NAVY, NAVY)
    s.box(0, 5, 69, 9, 0.1, 0, NAVY, NAVY)
    s.apple(1.8, 1, 7.4, (232, 230, 222))
    for i, t in enumerate(("Serial No:", "Applenet No:", "Manufactured:")):
        s.text(2, 15.6 + 5.4 * i, t, 2.5)
    return s.im


def kb_label(k=8):
    s = Sheet(72, 36, k, (214, 212, 178), 1)
    s.box(0, 0, 72, 12, 0.1, 1, NAVY, NAVY)
    s.apple(15, 2.4, 6.4, (232, 230, 222))
    s.text(22, 7.6, "apple computer", 3.6, ink=(232, 230, 222))
    for i, t in enumerate(("Apple Computer, Inc.", "Cupertino, California 95014", "Made in USA")):
        s.text(15, 15.6 + 3.2 * i, t, 1.8)
    s.line((0, 24.6), (72, 24.6), w=0.7)
    s.text(15, 29, "Model Number", 1.8)
    s.text(41, 29, "Serial Number", 1.8)
    s.text(15, 33.4, "A6MB101", 2.4)
    s.text(1, 33.4, "B1", 1.2)
    return s.im


def mouse_label(k=10):
    s = Sheet(39, 20, k, (206, 208, 184), 1.5)
    s.box(0, 0, 39, 7.6, 0.1, 1.5, NAVY, NAVY)
    s.box(0, 4, 39, 7.6, 0.1, 0, NAVY, NAVY)
    s.apple(7.6, 1.2, 4.6, (232, 230, 222))
    s.text(12.4, 5.0, "apple computer", 2.4, ink=(232, 230, 222))
    for i, t in enumerate(("Apple Computer", "Cupertino, California 95014", "Made in USA")):
        s.text(8, 9.7 + 1.6 * i, t, 1.1)
    s.line((0, 13.8), (39, 13.8), w=0.3)
    s.text(8, 15.7, "Model Number", 1.1)
    s.text(22, 15.7, "Serial Number", 1.1)
    s.text(8, 18.2, "A9M0050", 1.7)
    s.text(4, 19.6, "825-0415-C", 0.8, False)
    return s.im


def power(k=16):
    s = Sheet(17, 16, k)
    for i, t in enumerate(("120 VAC", "60 Hz", "1.8 Amp", "150 W")):
        s.text(0.6, 3.2 + 3.7 * i, t, 1.75)
    return s.im


def names(k=16):
    """Every word on the port plate in one strip, 284 mm would be too long: one picture a name."""
    out = {}
    for t in ("Reset", "Video Out", "Parallel", "Mouse", "Serial A", "Serial B"):
        s = Sheet(len(t) * 1.65 + 2, 3.4, k)
        s.text((len(t) * 1.65 + 2) / 2, 2.5, t, 1.75, anchor="ms")
        out["n_" + t] = s.im
    return out


def warn(k=16):
    s = Sheet(8, 7, k)
    k3 = [(4 * k, 0.2 * k), (7.8 * k, 6.8 * k), (0.2 * k, 6.8 * k)]
    s.d.polygon(k3, fill=(214, 172, 34, 255))
    s.d.polygon([(3.55 * k, 2.2 * k), (4.45 * k, 2.2 * k), (4.15 * k, 4.9 * k), (3.85 * k, 4.9 * k)], fill=INK)
    s.d.ellipse((3.55 * k, 5.2 * k, 4.45 * k, 6.1 * k), fill=INK)
    return s.im


def icon(kind, k=14):
    """Moulded signs beside the two picture controls."""
    import math

    s = Sheet(9, 9, k)
    if kind == "sun":
        s.ring(4.5, 4.5, 2.1, 0.55, SHADE)
        for i in range(8):
            a = math.pi * i / 4
            s.line(*[(4.5 + r * math.cos(a), 4.5 + r * math.sin(a)) for r in (2.9, 4.2)], w=0.6, ink=SHADE)
    else:  # focus: a tube face seen from the front, beams crossing between two curved edges
        s.box(0.4, 1.2, 8.6, 7.8, 0.5, 2.4, SHADE)
        for sg in (-1, 1):
            s.line(*[(4.5 + sg * (1.9 + 0.9 * math.cos(t * 0.3)), 4.5 + 2.2 * math.sin(t * 0.3)) for t in range(-5, 6)], w=0.4, ink=SHADE)
            s.line((2.0, 4.5 - sg * 1.7), (7.0, 4.5 + sg * 1.7), w=0.45, ink=SHADE)
    return s.im


# --- keyboard A6MB101 -----------------------------------------------------------


def glyph(s, bold):
    def draw(d, x, y, size, ink):
        f = art.font("Nimbus Sans:bold" if bold else "Nimbus Sans", size * 1.372)
        d.text((x, y), s, font=f, fill=ink, anchor="ls", stroke_width=0 if bold else max(1, round(size * 0.022)), stroke_fill=ink)

    return draw


def boxed(way):
    def draw(d, x, y, s, ink):
        w = max(1, round(s * 0.09))
        d.rectangle((x, y, x + s * 1.3, y + s), outline=ink, width=w)
        cx, cy, r = x + s * 0.65, y + s / 2, s * 0.27
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        d.polygon([(cx + dx * r, cy + dy * r), (cx - dx * r + dy * r, cy - dy * r + dx * r),
                   (cx - dx * r - dy * r, cy - dy * r - dx * r)], fill=ink)  # fmt: skip

    return draw


def small_apple(d, x, y, s, ink):
    k = s / 1000
    for pts in (apple_art.smooth(apple_art.BODY, (0, 5, 10), 4), apple_art.smooth(apple_art.LEAF, (0, 4), 4)):
        d.polygon([(x + px * k, y + py * k) for px, py in pts], fill=ink)


def keys():
    """76 keys; origin at the top-left corner of the ~ key. The pad starts two units after the block."""
    u, out = kb.U, []

    def add(x, y, spec, **kw):
        out.extend(kb.row(x, y, spec, **kw)[0])

    def al(c):
        return [("fn", 1.9, 5.0, 3.0, glyph(c, False))]

    def two(a, b):
        return [("fn", 2.0, 4.7, 2.7, glyph(a, False)), ("fn", 2.0, 10.6, 2.7, glyph(b, False))]

    def word(s):
        return [("fn", 1.7, 4.3, 2.0, glyph(s, True))]

    def sign(s, way):
        return [("fn", 2.0, 4.7, 2.7, glyph(s, False)), ("fn", 2.0, 8.2, 2.7, boxed(way))]

    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 \u2014- +=".split()
    add(0, 0, [*[(1, two(c[0], c[1])) for c in nums], (1.5, word("Backspace"))], row=1)
    top = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]")), (1, two("|", "\\"))]
    add(0, u, [(1.5, word("Tab")), *top], row=2)
    home = [(1, al(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Caps Lock")), *home, (1.75, word("Return"))], row=3)
    low = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, word("Shift")), *low, (2.25, word("Shift"))], row=3)
    add(u, 4 * u, [(1, word("Option")), (1.5, [("fn", 1.6, 1.6, 3.6, small_apple)])], row=4)
    out.append(kb.Key(3.5 * u, 4 * u, 7.5 * u, u, [], "a", 4, -0.6))
    add(11 * u, 4 * u, [(1.5, word("Enter")), (1, word("Option"))], row=4)
    x = 16.5 * u
    add(x, 0, [(1, word("Clear")), (1, al("\u2013")), (1, sign("+", "l")), (1, sign("*", "r"))], row=1)
    add(x, u, [(1, al("7")), (1, al("8")), (1, al("9")), (1, sign("/", "u"))], row=2)
    add(x, 2 * u, [(1, al("4")), (1, al("5")), (1, al("6")), (1, sign(",", "d"))], row=3)
    add(x, 3 * u, [(1, al("1")), (1, al("2")), (1, al("3"))], row=3)
    out.append(kb.Key(x + 3 * u, 3 * u, u, 2 * u, word("Enter"), "a", 3))
    add(x, 4 * u, [(2, al("0")), (1, al("."))], row=4)
    return out


def artwork(a):
    at = art.Atlas(2048, 1536)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("rating", rating())
    put("rear", rear_badge())
    put("front", rainbow(400))
    put("serial", serial())
    put("kblabel", kb_label())
    put("mlabel", mouse_label())
    put("power", power())
    sq = apple_art.apple_line(220, SHADE)
    art.ImageDraw.Draw(sq).rectangle((1, 1, sq.width - 2, sq.height - 2), outline=SHADE, width=5)
    put("apple", sq)
    for k, v in names().items():
        put(k, v)
    put("warn", warn())
    put("i_sun", icon("sun"))
    put("i_focus", icon("focus"))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/lisa_decals.png")
    out["keys"] = kb.legends(keys(), f"{a}/lisa_keys.png", (40, 39, 38), "Nimbus Sans:bold", TOPCUT, 8.4)
    return out
