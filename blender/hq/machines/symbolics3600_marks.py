"""The word "symbolics" and the outlined figures of the 3600, drawn with strokes of our own after the photo of the keyboard, where the word is
largest. Units: x-height 160, stems about 26, the letters leaning 10 degrees. Runs in the system Python."""

import math

import art

X = 160.0
LEAN = 0.18


def bend(points, r, n=8):
    """The path with its corners rounded by `r`."""
    out = [points[0]]
    for a, p, b in zip(points, points[1:], points[2:], strict=False):
        la, lb = math.dist(a, p), math.dist(p, b)
        q = min(r, la / 2, lb / 2)
        s = (p[0] + (a[0] - p[0]) * q / la, p[1] + (a[1] - p[1]) * q / la)
        e = (p[0] + (b[0] - p[0]) * q / lb, p[1] + (b[1] - p[1]) * q / lb)
        for i in range(n + 1):
            t = i / n
            out.append(tuple((1 - t) ** 2 * s[k] + 2 * t * (1 - t) * p[k] + t * t * e[k] for k in (0, 1)))
    return [*out, points[-1]]


def ring(x0, x1, z0, z1, r):
    m = (x0 + x1) / 2
    return bend([(m, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0), (m, z0)], r)


def ess(x0, x1, r=34):
    return bend([(x1, 116), (x1, 148), (x0, 148), (x0, 82), (x1, 82), (x1, 12), (x0, 12), (x0, 46)], r)


def upright(points):
    """A path given as it stands in the photo, taken back to before the lean."""
    return [(x - LEAN * z, z) for x, z in points]


WORD = [
    ess(92, 262),
    upright([(322, 150), (394, 24)]),
    upright([(522, 150), (333, -62)]),
    [(522, 0), (522, 152)],
    bend([(522, 90), (536, 148), (666, 148), (666, 0)], 52),
    bend([(666, 90), (680, 148), (810, 148), (810, 0)], 52),
    [(865, 0), (865, 226)],
    ring(865, 1058, 12, 148, 58),
    ring(1106, 1298, 12, 148, 58),
    [(1345, 0), (1345, 226)],
    [(1404, 0), (1404, 154)],
    [(1404, 182), (1404, 204)],
    bend([(1640, 112), (1640, 148), (1457, 148), (1457, 12), (1640, 12), (1640, 48)], 58),
    ess(1690, 1868),
]
D = 213.0  # height of the figures
FIGURES = [
    bend([(24, 160), (24, D - 28), (240, D - 28), (240, 28), (24, 28), (24, 54)], 50),
    [(90, D / 2), (226, D / 2)],
    bend([(574, 160), (574, D - 28), (350, D - 28), (350, 28), (574, 28), (574, D / 2), (350, D / 2)], 50),
    ring(684, 916, 28, D - 28, 66),
    ring(1036, 1268, 28, D - 28, 66),
]


def shorter(path, by):
    """The path with both ends drawn in, so that the outline runs round them too."""
    if path[0] == path[-1]:
        return path
    out = list(path)
    for i, k in ((0, 1), (-1, -2)):
        a, b = path[i], path[k]
        q = by / math.dist(a, b)
        out[i] = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
    return out


def drawn(paths, wide, ink, px, z0, z1, x0, x1, hollow=0.0):
    """Picture of the leaning strokes, `px` pixels for a unit."""
    ss = 3
    k = px * ss
    w, h = round((x1 - x0) * k), round((z1 - z0) * k)
    im = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(im)

    def at(p):
        return ((p[0] + LEAN * p[1] - x0) * k, (z1 - p[1]) * k)

    for t, fill in ((wide, 255), (wide - 2 * hollow, 0)) if hollow else ((wide, 255),):
        for path in paths:
            pts = [at(p) for p in (path if fill else shorter(path, hollow))]
            d.line(pts, fill=fill, width=round(t * k))
            for q in pts[1:-1]:
                r = t * k / 2 - 0.5
                d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=fill)
    mask = im.resize((round(w / ss), round(h / ss)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", mask.size, (*ink, 0))
    out.putalpha(mask)
    return out


WORD_BOX = (66.0, 1932.0, -78.0, 234.0)  # x0, x1, z0, z1 of the picture; the letters run from 75 to 1915


def word(ink, px, wide=25.0):
    x0, x1, z0, z1 = WORD_BOX
    return drawn(WORD, wide, ink, px, z0, z1, x0, x1)


def figures(ink, px):
    return drawn(FIGURES, 50.0, ink, px, -10.0, D + 10.0, -20.0, 1350.0, 7.5)


def word_label(ink, px):
    """The word with the small "inc." of the card labels and of the type plate."""
    w = word(ink, px, 22.0)
    inc = art.text("inc.", "Helvetica:style=Oblique", 120 * px, ink, 2)
    out = art.Image.new("RGBA", (w.width + inc.width, w.height), (*ink, 0))
    out.paste(w, (0, 0))
    out.paste(inc, (w.width - round(8 * px), round((234 + 4) * px) - inc.height), inc)
    return out
