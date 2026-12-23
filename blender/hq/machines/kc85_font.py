"""KC 85/4: the drawn lettering. A wide single-stroke alphabet (key legends, name on the labels), the heavy "KC 85 /4"
with the maker's mark, traced from square photos, and plain Helvetica-like text. Pillow only; sources: kc85.sources.md."""

import art

# strokes in a box 0..1 wide and high, y up; a third number rounds the corner by that part of the height
R = 0.3
_O = [(0.5, 1), (1, 1, R), (1, 0, R), (0, 0, R), (0, 1, R), (0.5, 1)]
_P = [(0, 0), (0, 1), (1, 1, R), (1, 0.46, R), (0, 0.46)]
GLYPHS = {
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.36), (0.8, 0.36)]],
    "B": [[(0, 0), (0, 1), (0.94, 1, 0.22), (0.94, 0.54, 0.22), (0, 0.54)], [(0.6, 0.54), (1, 0.54, 0.24), (1, 0, 0.24), (0, 0)]],
    "C": [[(1, 0.74), (1, 1, R), (0, 1, R), (0, 0, R), (1, 0, R), (1, 0.26)]],
    "D": [[(0, 0), (0, 1), (1, 1, 0.4), (1, 0, 0.4), (0, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.52), (0.9, 0.52)]],
    "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.5), (0.85, 0.5)]],
    "G": [[(1, 0.76), (1, 1, R), (0, 1, R), (0, 0, R), (1, 0, R), (1, 0.45), (0.55, 0.45)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.52), (1, 0.52)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "J": [[(0.1, 1), (1, 1), (1, 0, R), (0, 0, R), (0, 0.24)]],
    "K": [[(0, 0), (0, 1)], [(1, 1), (0.12, 0.5), (1, 0)], [(0, 0.5), (0.12, 0.5)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "M": [[(0, 0), (0, 1), (0.5, 0.36), (1, 1), (1, 0)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "O": [_O], "P": [_P],
    "Q": [_O, [(0.66, 0.24), (1.05, -0.06)]],
    "R": [_P, [(0.5, 0.46), (1, 0)]],
    "S": [[(1, 0.76), (1, 1, 0.24), (0, 1, 0.24), (0, 0.53, 0.24), (1, 0.53, 0.24), (1, 0, 0.24), (0, 0, 0.24), (0, 0.24)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "U": [[(0, 1), (0, 0, R), (1, 0, R), (1, 1)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "W": [[(0, 1), (0.27, 0), (0.5, 0.86), (0.73, 0), (1, 1)]],
    "X": [[(0, 0), (1, 1)], [(0, 1), (1, 0)]],
    "Y": [[(0, 1), (0.5, 0.46), (1, 1)], [(0.5, 0.46), (0.5, 0)]],
    "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]],
    "0": [_O, [(0, 0), (1, 1)]],
    "1": [[(0.1, 0.72), (0.6, 1), (0.6, 0)]],
    "2": [[(0, 0.74), (0, 1, 0.26), (1, 1, 0.26), (1, 0.55, 0.2), (0, 0.18, 0.1), (0, 0), (1, 0)]],
    "3": [[(0, 0.8), (0, 1, 0.2), (0.95, 1, 0.24), (0.95, 0.54, 0.24), (0.4, 0.54)], [(0.6, 0.54), (1, 0.54, 0.24), (1, 0, 0.24), (0, 0, 0.24), (0, 0.22)]],
    "4": [[(0.72, 0), (0.72, 1), (0, 0.26), (1, 0.26)]],
    "5": [[(0.95, 1), (0.08, 1), (0.02, 0.58), (1, 0.62, 0.26), (1, 0, 0.26), (0, 0, 0.26), (0, 0.2)]],
    "6": [[(0.9, 1), (0.3, 1, 0.3), (0, 0.5, 0.2), (0, 0, 0.28), (1, 0, 0.28), (1, 0.56, 0.28), (0, 0.56, 0.2), (0, 0.3)]],
    "7": [[(0, 1), (1, 1), (0.35, 0)]],
    "8": [[(0.5, 1), (0.94, 1, 0.22), (0.94, 0.55, 0.22), (0.06, 0.55, 0.22), (0.06, 1, 0.22), (0.5, 1)],
          [(0.5, 0.55), (1, 0.55, 0.24), (1, 0, 0.24), (0, 0, 0.24), (0, 0.55, 0.24), (0.5, 0.55)]],
    "9": [[(0.1, 0), (0.7, 0, 0.3), (1, 0.5, 0.2), (1, 1, 0.28), (0, 1, 0.28), (0, 0.44, 0.28), (1, 0.44, 0.2), (1, 0.7)]],
    "!": [[(0.5, 1), (0.5, 0.34)], [(0.5, 0.06), (0.5, 0)]],
    '"': [[(0.2, 1), (0.2, 0.66)], [(0.75, 1), (0.75, 0.66)]],
    "#": [[(0.25, 0), (0.4, 1)], [(0.62, 0), (0.77, 1)], [(0.05, 0.68), (1, 0.68)], [(0, 0.32), (0.95, 0.32)]],
    "$": [[(1, 0.7), (1, 0.86, 0.18), (0, 0.86, 0.18), (0, 0.5, 0.18), (1, 0.5, 0.18), (1, 0.14, 0.18), (0, 0.14, 0.18), (0, 0.3)], [(0.5, 1), (0.5, 0)]],
    "%": [[(0.1, 0), (0.9, 1)], [(0.05, 0.9), (0.25, 0.9), (0.25, 0.68), (0.05, 0.68), (0.05, 0.9)], [(0.75, 0.32), (0.95, 0.32), (0.95, 0.1), (0.75, 0.1), (0.75, 0.32)]],
    "&": [[(1, 0), (0.22, 0.72, 0.1), (0.22, 1, 0.2), (0.7, 1, 0.2), (0.7, 0.66, 0.1), (0, 0.4, 0.2), (0, 0, 0.24), (0.7, 0, 0.2), (1, 0.42)]],
    "'": [[(0.5, 1), (0.5, 0.66)]],
    "(": [[(0.7, 1), (0.35, 0.75, 0.2), (0.35, 0.25, 0.2), (0.7, 0)]], ")": [[(0.3, 1), (0.65, 0.75, 0.2), (0.65, 0.25, 0.2), (0.3, 0)]],
    "@": [[(0.7, 0.3), (0.7, 0.72), (0.32, 0.72, 0.1), (0.32, 0.3, 0.1), (1, 0.3), (1, 1, 0.26), (0, 1, 0.26), (0, 0, 0.26), (0.9, 0)]],
    ":": [[(0.5, 0.7), (0.5, 0.62)], [(0.5, 0.06), (0.5, 0)]], "*": [[(0.5, 1), (0.5, 0)], [(0.08, 0.76), (0.92, 0.24)], [(0.08, 0.24), (0.92, 0.76)]],
    "-": [[(0, 0.3), (1, 0.3)]], "=": [[(0, 0.7), (1, 0.7)], [(0, 0.35), (1, 0.35)]], "^": [[(0, 0), (0.5, 0.8), (1, 0)]], "¬": [[(0, 1), (1, 1), (1, 0.4)]],
    "+": [[(0, 0.4), (1, 0.4)], [(0.5, 0.85), (0.5, -0.05)]], ";": [[(0.5, 0.85), (0.5, 0.78)], [(0.55, 0.3), (0.4, 0)]], "_": [[(0, 0), (1, 0)]], "|": [[(0.5, 0), (0.5, 1)]],
    ",": [[(0.6, 0.15), (0.35, -0.25)]], "<": [[(1, 1), (0, 0.55), (1, 0.1)]], ">": [[(0, 1), (1, 0.55), (0, 0.1)]], ".": [[(0.5, 0.05), (0.5, 0)]],
    "/": [[(0, -0.1), (1, 0.9)]], "?": [[(0, 0.76), (0, 1, 0.24), (1, 1, 0.24), (1, 0.55, 0.2), (0.5, 0.45, 0.1), (0.5, 0.3)], [(0.5, 0.06), (0.5, 0)]],
    "›": [[(0.2, 0.8), (0.6, 0.55), (0.2, 0.3)]], "‹": [[(0.6, 0.8), (0.2, 0.55), (0.6, 0.3)]],
}  # fmt: skip
GLYPHS["Ü"] = [*GLYPHS["U"], [(0.3, 1.24), (0.3, 1.2)], [(0.7, 1.24), (0.7, 1.2)]]


def curve(pts, w, h):
    """A stroke in mm with its corners rounded."""
    p = [(q[0] * w, q[1] * h, (q[2] if len(q) > 2 else 0) * h) for q in pts]
    out = []
    for i, (x, y, r) in enumerate(p):
        if not r or i in (0, len(p) - 1):
            out.append((x, y))
            continue
        ends = []
        for u, v, _ in (p[i - 1], p[i + 1]):
            d = ((u - x) ** 2 + (v - y) ** 2) ** 0.5
            t = min(r / d, 0.5)
            ends.append((x + (u - x) * t, y + (v - y) * t))
        (a, b), (c, e) = ends
        out += [((1 - t) ** 2 * a + 2 * t * (1 - t) * x + t * t * c, (1 - t) ** 2 * b + 2 * t * (1 - t) * y + t * t * e) for t in (k / 8 for k in range(9))]
    return out


class Pen:
    """Draws in mm, y up, origin at the lower left corner of a w x h mm mask."""

    def __init__(self, w, h, k, ss=4):
        self.k, self.w, self.h, self.s = k, w, h, k * ss
        self.im = art.Image.new("L", (round(w * self.s), round(h * self.s)), 0)
        self.d = art.ImageDraw.Draw(self.im)

    def at(self, x, y):
        return (x * self.s, (self.h - y) * self.s)

    def line(self, pts, t, ink=255, square=False):
        q = [self.at(*p) for p in pts]
        self.d.line(q, fill=ink, width=max(1, round(t * self.s)), joint="curve")
        r = t * self.s / 2
        for x, y in (q[0], q[-1]):
            if square:
                self.d.rectangle((x - r, y - r, x + r, y + r), fill=ink)
                continue
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=ink)

    def poly(self, pts, ink=255):
        self.d.polygon([self.at(*p) for p in pts], fill=ink)

    def disc(self, x, y, r, ink=255):
        (a, b), (c, d) = self.at(x - r, y + r), self.at(x + r, y - r)
        self.d.ellipse((a, b, c, d), fill=ink)

    def text(self, s, x, y, h, w, gap, t, ink=255, square=False):
        """`s` with its lower left at x, y; letters w wide, `gap` between them, stroke t. Narrow signs take less room."""
        for c in s:
            cw = {" ": 0.5, "I": 0.0, "1": 0.7, "/": 0.7, "›": 0.45, "‹": 0.45}.get(c, 1.0) * w
            if c != " ":
                for st in GLYPHS[c]:
                    self.line([(x + a - (w / 2 if c == "I" else 0), y + b) for a, b in curve(st, w if c == "I" else cw, h)], t, ink, square)
            x += cw + gap
        return x - gap

    def done(self, color):
        out = art.Image.new("RGBA", (round(self.w * self.k), round(self.h * self.k)), (*color, 0))
        out.putalpha(self.im.resize(out.size, art.Image.LANCZOS))
        return out


def width(s, w, gap):
    return Pen(1, 1, 1, 1).text(s, 0, 0, 0.01, w, gap, 0.001)


# --- the heavy name, traced; units: 110 = the height of a capital, y down from its top ---

MARK = [[(0, 112), (68, 4), (70, 112)], [(83, 0), (153, 0), (85, 110)], [(163, 0), (217, 0), (217, 112), (105, 112)]]


def heavy(pen, x, y, h, name="KC85/4"):
    """Mark and name with their lower left at x, y (mm), capitals h mm high; `name` stops early for the keyboard."""
    u = h / 112

    def p(pts, ink=255):
        pen.poly([(x + a * u, y + (112 - b) * u) for a, b in pts], ink)

    def rr(x0, y0, x1, y1, r, ink=255):
        (a, b), (c, d) = pen.at(x + x0 * u, y + (112 - y0) * u), pen.at(x + x1 * u, y + (112 - y1) * u)
        pen.d.rounded_rectangle((a, b, c, d), radius=r * u * pen.s, fill=ink)

    for m in MARK:
        p(m)
    p([(288, 0), (326, 0), (326, 112), (288, 112)])
    p([(322, 47), (378, 0), (430, 0), (365, 50), (437, 112), (385, 112), (322, 68)])
    rr(438, -2, 580, 114, 36)  # C
    rr(476, 26, 544, 86, 15, 0)
    p([(530, 41), (584, 41), (584, 72), (530, 72)], 0)
    rr(767, 43, 897, 114, 32)  # the 5 first: its trimming reaches under the 8
    rr(740, 68, 860, 88, 9, 0)
    p([(740, 40), (767, 40), (767, 114), (740, 114)], 0)
    p([(767, 84), (803, 84), (806, 90), (806, 112), (790, 112), (775, 106), (767, 94)])
    p([(775, 0), (892, 0), (892, 27), (775, 27)])
    p([(775, 0), (808, 0), (806, 58), (771, 58)])
    rr(624, -2, 751, 62, 28)  # 8
    rr(618, 48, 757, 114, 32)
    rr(661, 22, 714, 40, 8, 0)
    rr(657, 69, 718, 90, 10, 0)
    if name == "KC85/4":
        p([(936, 114), (946, 114), (1003, -2), (992, -2)])
        p([(1006, 72), (1086, 0), (1128, 0), (1128, 73), (1147, 73), (1147, 94), (1128, 94), (1128, 112), (1092, 112), (1092, 94), (1006, 94)])
        p([(1040, 73), (1092, 27), (1092, 73)], 0)
    return (1147 if name == "KC85/4" else 897) * u


def plain(s, cap, color, k, w=None, spec="Nimbus Sans", fat=0.032, track=0.0):
    """Grotesque text, cropped to its ink: capitals `cap` mm, stretched to `w` mm. `fat` thickens the regular weight, `track` spaces the
    letters out (part of the cap height)."""
    ss = 4
    f = art.font(spec, 400)
    f = art.font(spec, 400 * cap * k * ss / -f.getbbox("H", anchor="ls")[1])
    b = round(fat * cap * k * ss * 1.4)
    step = track * cap * k * ss
    im = art.Image.new("L", (round(f.getlength(s) + step * len(s) + 4 * cap * k * ss), round(4 * cap * k * ss)), 0)
    d, x = art.ImageDraw.Draw(im), 2 * cap * k * ss
    for c in s if track else [s]:
        d.text((x, 2.5 * cap * k * ss), c, font=f, fill=255, anchor="ls", stroke_width=b)
        x += f.getlength(c) + step
    im = im.crop(im.getbbox())
    size = (round(im.width / ss if w is None else w * k), round(im.height / ss))
    out = art.Image.new("RGBA", size, (*color, 0))
    out.putalpha(im.resize(size, art.Image.LANCZOS))
    return out
