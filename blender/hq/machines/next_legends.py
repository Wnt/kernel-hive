"""Key legends of the NeXT keyboard, drawn with Pillow: signs as items of art.keytop (y at the base line)
and the sheet of all key tops. Light prints on dark caps. Traced beside the photographs in next.sources.md.
"""

import math

import art

KEY, KEYGREEN, FONT = (45, 46, 48), (70, 160, 122), "Helvetica"


def _ln(d, pts, ink, w):
    d.line(pts, fill=ink, width=max(1, round(w)), joint="curve")


def _head(d, x, y, dx, dy, s, ink, w):
    """Open arrow head with its tip at x, y, pointing along dx, dy."""
    e = s * 0.8
    _ln(d, [(x - dx * s - dy * e, y - dy * s - dx * e), (x, y), (x - dx * s + dy * e, y - dy * s + dx * e)], ink, w)


def arrow(way):
    dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]

    def f(d, x, y, s, ink):
        cx, cy, h = x + s / 2, y + s / 2, s / 2
        _ln(d, [(cx - dx * h, cy - dy * h), (cx + dx * h, cy + dy * h)], ink, s * 0.075)
        _head(d, cx + dx * h, cy + dy * h, dx, dy, s * 0.22, ink, s * 0.075)

    return f


def tab(d, x, y, s, ink):
    w = s * 0.075
    for yy, f, a in ((y, -1, x), (y + s * 0.62, 1, x + s * 0.25)):
        tip = a if f < 0 else a + s
        _ln(d, [(a, yy), (a + s, yy)], ink, w)
        _head(d, tip, yy, f, 0, s * 0.22, ink, w)
        _ln(d, [(tip, yy - s * 0.26), (tip, yy + s * 0.26)], ink, w)


def shift(d, x, y, s, ink):
    """Double-stemmed arrow."""
    for q in ([(0.28, 1.05), (0.28, 0.2)], [(0.56, 1.05), (0.56, 0.2)], [(0.04, 0.42), (0.42, 0), (0.8, 0.42)]):
        _ln(d, [(x + s * a, y + s * b) for a, b in q], ink, s * 0.085)


def enter(d, x, y, s, ink):
    _ln(d, [(x + s, y - s * 0.34), (x + s, y), (x, y)], ink, s * 0.075)
    _head(d, x, y, -1, 0, s * 0.22, ink, s * 0.075)


def power(d, x, y, s, ink):
    d.arc((x, y, x + s, y + s), -55, 235, fill=ink, width=round(s * 0.09))
    _ln(d, [(x + s / 2, y - s * 0.12), (x + s / 2, y + s * 0.45)], ink, s * 0.09)


def sun(r0, r1):
    def f(d, x, y, s, ink):
        c, r = (x + s / 2, y + s / 2), s * r0
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=ink, width=round(s * 0.07))
        for i in range(8):
            a = math.pi * i / 4
            _ln(d, [(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for q in (r * 1.35, s * r1)], ink, s * 0.07)

    return f


def speaker(waves):
    def f(d, x, y, s, ink):
        horn = [(0, 0.3), (0.2, 0.3), (0.48, 0), (0.48, 1), (0.2, 0.7), (0, 0.7), (0, 0.3)]
        _ln(d, [(x + s * a, y + s * b) for a, b in horn], ink, s * 0.07)
        _ln(d, [(x + s * 0.2, y + s * 0.3), (x + s * 0.2, y + s * 0.7)], ink, s * 0.07)
        for i in range(waves):
            r, cx, cy = s * (0.2 + 0.17 * i), x + s * 0.5, y + s / 2
            d.arc((cx - r, cy - r, cx + r, cy + r), -48, 48, fill=ink, width=round(s * 0.07))

    return f


SIGNS = {"tab": (2.2, 4.0, 5.2, tab), "shift": (1.2, 2.6, 4.6, shift), "back": (2.0, 1.4, 4.6, arrow("l")), "enter": (1.6, 7.4, 6.2, enter),
         "up": (4.0, 1.8, 4.8, arrow("u")), "down": (4.0, 2.4, 4.8, arrow("d")), "left": (2.4, 1.4, 4.8, arrow("l")), "right": (3.4, 1.4, 4.8, arrow("r")),
         "vol+": (2.0, 2.8, 5.0, speaker(3)), "vol-": (2.4, 2.8, 4.6, speaker(1)), "sun+": (2.8, 1.6, 7.2, sun(0.27, 0.52)), "sun-": (2.8, 1.6, 7.2, sun(0.2, 0.38))}  # fmt: skip


def legend(s):
    """Items of one key from a short code: a sign's name, one letter, two stacked characters or a word."""
    if s in SIGNS:
        return [("fn", *SIGNS[s])]
    if s == "power":
        return [("t", 1.4, 2.9, 2.0, "Power"), ("fn", 3.6, 5.4, 4.0, power)]
    if len(s) == 1:
        return [("t", 1.3, 3.9, 3.0, s)]
    if len(s) == 2:
        return [("t", 1.5, 3.6, 2.75, s[0]), ("t", 1.5, 8.0, 2.75, s[1])]
    return [("t", 1.2, 3.2, 2.0 if s in ("Esc", "Enter") else 2.35, s)]


def key_atlas(keys, path, top, ppm=9.0):
    """Like keyboard.legends, but light prints on dark caps: the colour of the cap is in the picture too."""
    at = art.Atlas(2048, 1024, bg=(*KEY, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (14, 14), KEY))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = []
    for k in keys:
        if not k.items:
            rects.append(mid)
            continue
        ink = KEYGREEN if k.items[0][-1] == "Command" else (206, 205, 192)
        rects.append(at.add(art.keytop(k.w - top[0], k.h - top[1], k.items, ink, FONT, ppm, KEY)))
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}
