"""Apple II word marks and label letters, shared by the IIe, the Disk II and the Monitor II (Pillow only).

"apple" and "//e" TRACED from a straight view of the badge, "disk ][" from the drive's front (rows "Badge"
and "disk ][" of apple2e.sources.md); the corner points of the plates took out the perspective.
"""

import math

import apple_art
import art

SILVER, WHITE = (203, 201, 196), (232, 231, 226)
STRIPES = ((362, "#2f9a4b"), (487, "#f2bd3a"), (590, "#e2632b"), (712, "#d43a48"), (815, "#8549a0"), (1000, "#2f7fd6"))
DISK = ((362, "#43a04c"), (487, "#f3c21d"), (590, "#ee6226"), (712, "#df2f3c"), (815, "#ee93b8"), (1000, "#3d97d2"))

# badge outlines in quarter pixels of the photo; QUAD maps the two plates to 89.4 x 23.5 mm
QUAD = ((76, 60), (1476, 56), (1464, 452), (28, 456))
A = ((503, 198), (430, 198), (404, 203), (380, 216), (364, 238), (357, 265), (363, 290), (378, 308), (400, 319), (424, 322),
     (436, 322), (437, 298), (424, 297), (410, 288), (403, 270), (404, 250), (413, 235), (430, 228), (462, 228), (457, 322), (498, 322))  # fmt: skip
P = ((511, 198), (600, 198), (622, 206), (638, 224), (645, 250), (641, 280), (628, 303), (608, 317), (585, 322), (554, 322),
     (557, 298), (580, 297), (596, 288), (604, 268), (603, 248), (594, 233), (580, 228), (551, 228), (540, 356), (500, 356))  # fmt: skip
L = ((803, 163), (840, 163), (828, 320), (789, 320))
E = ((980, 198), (892, 198), (864, 207), (846, 228), (838, 256), (842, 284), (856, 306), (880, 319), (904, 322), (970, 322),
     (974, 298), (910, 298), (892, 289), (883, 268), (885, 246), (895, 232), (912, 228), (934, 228), (910, 275), (950, 275), (978, 228))  # fmt: skip
SLASH = ((1205, 157), (1252, 157), (1187, 316), (1142, 316))
SMALL_E = ((1372, 250), (1332, 250), (1312, 260), (1299, 280), (1299, 300), (1312, 312), (1326, 314), (1368, 314), (1370, 300),
           (1338, 299), (1328, 290), (1333, 274), (1346, 266), (1354, 266), (1340, 283), (1358, 283), (1371, 264))  # fmt: skip
# tenth pixels of the photo; 0.272 mm x 0.296 mm a pixel
DISK2 = (
    ((285, 690), (372, 690), (375, 958), (250, 958), (190, 950), (142, 912), (120, 850), (133, 798), (178, 760), (240, 748), (280, 748),
     (282, 808), (250, 808), (215, 820), (200, 850), (210, 885), (242, 898), (290, 900)),
    ((378, 692), (448, 692), (448, 742), (380, 742)),
    ((380, 752), (450, 752), (455, 958), (383, 958)),
    ((630, 752), (540, 752), (485, 770), (461, 810), (470, 850), (510, 870), (560, 873), (585, 884), (572, 900), (470, 900), (470, 958),
     (580, 958), (625, 940), (645, 900), (640, 860), (610, 835), (560, 825), (527, 815), (540, 806), (632, 806)),
    ((640, 700), (720, 700), (722, 830), (745, 815), (765, 762), (845, 762), (835, 808), (800, 850), (838, 890), (850, 960), (775, 960),
     (764, 912), (725, 885), (728, 958), (650, 958)),
    ((905, 708), (1008, 708), (1010, 968), (918, 968), (918, 935), (940, 905), (932, 765), (905, 740)),
    ((1018, 708), (1108, 708), (1105, 748), (1085, 770), (1090, 905), (1115, 935), (1115, 968), (1022, 968)),
)  # fmt: skip
DISK2_MM = (27.2, 8.2)


def _flat(quad, w, h):
    """Projective map of the photo's plate onto w x h mm (four corners TL TR BR BL)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad
    dx1, dx2, sx = x1 - x2, x3 - x2, x0 - x1 + x2 - x3
    dy1, dy2, sy = y1 - y2, y3 - y2, y0 - y1 + y2 - y3
    den = dx1 * dy2 - dx2 * dy1
    g, k = (sx * dy2 - dx2 * sy) / den, (dx1 * sy - sx * dy1) / den
    a, b, c = x1 - x0 + g * x1, x3 - x0 + k * x3, x0
    d, e, f = y1 - y0 + g * y1, y3 - y0 + k * y3, y0

    def back(p):
        x, y = p  # solve (a u + b v + c) = x (g u + k v + 1), same for y
        m = (a - g * x, b - k * x, x - c)
        n = (d - g * y, e - k * y, y - f)
        det = m[0] * n[1] - m[1] * n[0]
        return ((m[2] * n[1] - m[1] * n[2]) / det * w, (m[0] * n[2] - m[2] * n[0]) / det * h)

    return back


_mm = _flat(QUAD, 89.4, 23.5)


def soft(pts, times=3, limit=62):
    """Round the traced curves; corners that turn more than `limit` degrees stay sharp."""
    for _ in range(times):
        out = []
        for i, p in enumerate(pts):
            a, b = pts[i - 1], pts[(i + 1) % len(pts)]
            t = math.degrees(math.atan2(b[1] - p[1], b[0] - p[0]) - math.atan2(p[1] - a[1], p[0] - a[0]))
            if abs((t + 180) % 360 - 180) > limit or abs((t + 180) % 360 - 180) < 2:
                out.append(p)
            else:
                out += [(p[0] + (q[0] - p[0]) * 0.25, p[1] + (q[1] - p[1]) * 0.25) for q in (a, b)]
        pts = out
    return pts


def _move(pts, dx):
    return [(x + dx, y) for x, y in pts]


APPLE = [[_mm(p) for p in soft(q)] for q in (A, P, _move(P, 143), L, E)]
SLASHE = [[_mm(p) for p in soft(q)] for q in (SLASH, _move(SLASH, 73), SMALL_E)]


def poly(d, pts, k, ink, dx=0.0, dy=0.0):
    d.polygon([((x + dx) * k, (y + dy) * k) for x, y in pts], fill=ink)


LEAF = ((516, 262), (522, 196), (556, 132), (614, 86), (684, 64), (680, 134), (648, 196), (590, 244))  # pointed at both ends


def rainbow(n, stripes=STRIPES):
    """The striped apple on nothing, n pixels square."""
    im = art.Image.new("RGB", (n, n), "#ffffff")
    d = art.ImageDraw.Draw(im)
    y = 0
    for y1, col in stripes:
        d.rectangle((0, y, n, y1 * n / 1000), fill=col)
        y = y1 * n / 1000
    im = im.convert("RGBA")
    k = 2 * n / 1000
    m = art.Image.new("L", (2 * n, 2 * n), 0)
    d = art.ImageDraw.Draw(m)
    d.polygon([(x * k, y * k) for x, y in apple_art.smooth(apple_art.BODY, (0, 5, 10))], fill=255)
    d.polygon([(x * k, y * k) for x, y in apple_art.smooth(LEAF, (0, 4))], fill=255)
    im.putalpha(m.resize((n, n), art.Image.LANCZOS))
    return im


def paste_apple(im, x, y, n, ink=None, stripes=STRIPES):
    """Apple whose 1000-unit box starts at pixel x, y; one colour when `ink` is given."""
    n = round(n)
    pic = rainbow(n, stripes) if ink is None else art.Image.new("RGBA", (n, n), ink)
    im.paste(pic, (round(x), round(y)), pic if ink is None else apple_art.apple_mask(n))


# --- the small "apple computer inc." of the labels ----------------------------
# strokes on a grid whose unit is the x-height, y down from the top of the x-height


def _arc(cx, cy, rx, ry, a, b, n=8):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


T = 0.12  # half a stroke
GLYPH = {
    "a": (1.45, [[(0.86, 1 - T), *_arc(0.62, 0.5, 0.48, 0.36, 90, 270), (1.12, T), (1.24, 0.95)]]),
    "p": (1.42, [[(0.22, 1.32), (0.16, T), *_arc(0.82, 0.5, 0.46, 0.36, -90, 90), (0.66, 1 - T)]]),
    "l": (0.42, [[(0.2, -0.3), (0.24, 0.92)]]),
    "e": (1.42, [[(0.96, 0.52), (1.24, T), *_arc(0.62, 0.5, 0.48, 0.36, 270, 90), (1.28, 1 - T)]]),
    "c": (1.02, [[(0.9, T), *_arc(0.62, 0.5, 0.48, 0.36, 270, 90), (0.9, 1 - T)]]),
    "o": (1.52, [[*_arc(0.72, 0.5, 0.58, 0.36, 0, 360, 20)]]),
    "m": (2.15, [[(0.16, 0.92), (0.16, T), *_arc(0.54, 0.5, 0.4, 0.36, -90, 0, 5), (0.94, 0.92)],
                 [(1.24, T), *_arc(1.5, 0.5, 0.36, 0.36, -90, 0, 5), (1.86, 0.92)]]),
    "u": (1.42, [[(0.16, 0.08), (0.16, 0.5), *_arc(0.54, 0.5, 0.38, 0.36, 180, 90, 5), (1.12, 1 - T), (1.12, 0.08)]]),
    "t": (0.86, [[(0.16, -0.26), (0.16, 0.5), *_arc(0.5, 0.5, 0.34, 0.36, 180, 90, 5), (0.68, 1 - T)], [(0.16, T), (0.68, T)]]),
    "r": (0.9, [[(0.16, 0.92), (0.16, 0.5), *_arc(0.52, 0.5, 0.36, 0.36, 180, 270, 5), (0.74, T)]]),
    "i": (0.44, [[(0.18, 0.08), (0.18, 0.92)]]),
    "n": (1.4, [[(0.16, 0.92), (0.16, T), (0.66, T), *_arc(0.72, 0.5, 0.42, 0.36, -90, 0, 5), (1.14, 0.92)]]),
    ".": (0.4, [[(0.16, 0.84), (0.2, 0.84)]]),
    " ": (0.42, []),
}  # fmt: skip


def word(d, s, x, y, xh, ink, fit=None):
    """`s` with its x-height `xh` pixels high and the top of the x-height at y; squeezed to `fit` pixels."""
    k = fit / (sum(GLYPH[c][0] for c in s)) if fit else xh
    w = max(2, round(2 * T * xh))
    for c in s:
        adv, strokes = GLYPH[c]
        for st in strokes:
            q = [(x + a * k, y + b * xh) for a, b in st]
            d.line(q, fill=ink, width=w, joint="curve")
            for a, b in (q[0], q[-1]):
                d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=ink)
        x += adv * k
    return x


def lockup(im, x, y, xh, ink, s, fit=None):
    """The one-colour apple and the word beside it; the apple is 2.75 x-heights high."""
    n = xh * 2.2 / 0.662
    paste_apple(im, x - 0.133 * n, y - 0.76 * xh - 0.258 * n + 0.1 * xh, n, ink)
    d = art.ImageDraw.Draw(im)
    word(d, s, x + 0.655 * n, y, xh, ink, fit)


def txt(d, x, y, s, h, ink, spec="Helvetica", anchor="ls", fit=None):
    """Text with capitals h pixels high on the base line y; `fit` squeezes it to that width."""
    f = art.font(spec, h / 0.72)
    w = f.getlength(s)
    if not fit:
        d.text((x, y), s, font=f, fill=ink, anchor=anchor)
        return x + w
    im = art.Image.new("L", (round(w) + 4, round(h * 2)), 0)
    art.ImageDraw.Draw(im).text((2, h * 1.4), s, font=f, fill=255, anchor="ls")
    im = im.resize((max(1, round(fit)), im.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(x), round(y - h * 1.4)), im)
    return x + fit


def corners(im, r):
    """Round the corners of a print."""
    im = im.convert("RGBA")
    m = art.Image.new("L", (im.width * 2, im.height * 2), 0)
    art.ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 2, fill=255)
    im.putalpha(m.resize(im.size, art.Image.LANCZOS))
    return im


def ul(d, x, y, r, ink):
    """The UL ring."""
    w = max(1, round(r * 0.09))
    d.ellipse((x - r, y - r, x + r, y + r), outline=ink, width=w)
    s = max(1, round(r * 0.15))
    d.line([(x - r * 0.5, y - r * 0.55), (x - r * 0.5, y + r * 0.05), *[(x - r * 0.24 + r * 0.26 * math.cos(math.radians(a)), y + r * 0.05 + r * 0.26 * math.sin(math.radians(a))) for a in range(180, -1, -30)],
            (x + r * 0.02, y - r * 0.55)], fill=ink, width=s)  # fmt: skip
    d.line([(x + r * 0.24, y - r * 0.2), (x + r * 0.24, y + r * 0.6), (x + r * 0.6, y + r * 0.6)], fill=ink, width=s)


def csa(d, x, y, r, ink):
    """The CSA ring: an open C round the letters S and A."""
    w = max(2, round(r * 0.22))
    d.arc((x - r, y - r * 0.82, x + r, y + r * 0.82), 38, 322, fill=ink, width=w)
    txt(d, x - r * 0.52, y + r * 0.36, "S", r * 0.72, ink, "Helvetica:bold")
    txt(d, x + r * 0.02, y + r * 0.36, "A", r * 0.72, ink, "Helvetica:bold")
