"""Small signs of the Apple Keyboard A1243, drawn into a key's picture: every one is fn(draw, x, y, size, ink) in pixels."""

import math

import art

FONT = "MPLUSRounded1c-Medium"


def words(s, anchor):
    a = {"tc": "ms", "tr": "rs"}[anchor]

    def fn(d, x, y, size, ink):
        f = art.font(FONT, size * 1.36)
        for i, line in enumerate(s.split("\n")):
            d.text((x, y + i * size * 1.38), line, font=f, fill=ink, anchor=a)

    return fn


def _line(d, pts, w, ink):
    d.line(pts, fill=ink, width=max(1, round(w)), joint="curve")


def _sun(r, long):
    def fn(d, x, y, s, ink):
        c, e = x + s / 2, y + s / 2
        d.ellipse((c - s * r, e - s * r, c + s * r, e + s * r), outline=ink, width=max(1, round(s * 0.07)))
        for i in range(8):
            a = math.pi * i / 4
            _line(
                d,
                [(c + math.cos(a) * s * q, e + math.sin(a) * s * q) for q in (r + 0.1, r + 0.1 + long)],
                s * 0.07,
                ink,
            )

    return fn


dim, bright = _sun(0.14, 0.07), _sun(0.18, 0.16)


def expose(d, x, y, s, ink):
    w = max(1, round(s * 0.06))
    for a, b, c, e in ((0, 0.12, 0.42, 0.5), (0.52, 0.12, 1.0, 0.4), (0, 0.6, 0.55, 0.92), (0.65, 0.52, 1.0, 0.92)):
        d.rectangle((x + a * s, y + b * s, x + c * s, y + e * s), outline=ink, width=w)


def dash(d, x, y, s, ink):
    w = max(1, round(s * 0.07))
    d.ellipse((x + s * 0.06, y + s * 0.06, x + s * 0.94, y + s * 0.94), outline=ink, width=w)
    _line(d, [(x + s * 0.5, y + s * 0.62), (x + s * 0.7, y + s * 0.3)], w, ink)
    for a in (-150, -90, -30):
        c = (x + s * 0.5 + math.cos(math.radians(a)) * s * 0.3, y + s * 0.5 + math.sin(math.radians(a)) * s * 0.3)
        d.ellipse((c[0] - w * 0.6, c[1] - w * 0.6, c[0] + w * 0.6, c[1] + w * 0.6), fill=ink)


def _tri(d, x0, x1, y, h, ink):
    d.polygon([(x0, y - h), (x1, y), (x0, y + h)], fill=ink)


def rewind(d, x, y, s, ink):
    c = y + s / 2
    _tri(d, x + s * 0.55, x + s * 0.12, c, s * 0.25, ink)
    _tri(d, x + s * 0.98, x + s * 0.55, c, s * 0.25, ink)
    d.rectangle((x + s * 0.04, c - s * 0.25, x + s * 0.11, c + s * 0.25), fill=ink)


def forward(d, x, y, s, ink):
    c = y + s / 2
    _tri(d, x + s * 0.02, x + s * 0.45, c, s * 0.25, ink)
    _tri(d, x + s * 0.45, x + s * 0.88, c, s * 0.25, ink)
    d.rectangle((x + s * 0.89, c - s * 0.25, x + s * 0.96, c + s * 0.25), fill=ink)


def play(d, x, y, s, ink):
    c = y + s / 2
    _tri(d, x + s * 0.08, x + s * 0.52, c, s * 0.26, ink)
    for a in (0.6, 0.8):
        d.rectangle((x + a * s, c - s * 0.24, x + (a + 0.11) * s, c + s * 0.24), fill=ink)


def _speaker(waves):
    def fn(d, x, y, s, ink):
        c = y + s / 2
        d.polygon(
            [
                (x + s * a, c + s * b)
                for a, b in ((0.05, -0.12), (0.2, -0.12), (0.42, -0.32), (0.42, 0.32), (0.2, 0.12), (0.05, 0.12))
            ],
            fill=ink,
        )
        for i in range(waves):
            r = s * (0.16 + 0.15 * i)
            d.arc((x + s * 0.45 - r, c - r, x + s * 0.45 + r, c + r), -50, 50, fill=ink, width=max(1, round(s * 0.06)))

    return fn


mute, quiet, loud = _speaker(0), _speaker(1), _speaker(3)


def eject(d, x, y, s, ink):
    d.polygon([(x + s * 0.5, y + s * 0.1), (x + s, y + s * 0.62), (x, y + s * 0.62)], fill=ink)
    d.rectangle((x, y + s * 0.74, x + s, y + s * 0.92), fill=ink)


def command(d, x, y, s, ink):
    w, q = max(1, round(s * 0.085)), s * 0.3
    a, b = s * 0.32, s * 0.68
    for u, v in ((0, 0), (s - q - 1, 0), (0, s - q - 1), (s - q - 1, s - q - 1)):
        d.ellipse((x + u, y + v, x + u + q, y + v + q), outline=ink, width=w)
    e = q - w / 2
    for p in (a, b):
        p = e if p == a else s - e - 1
        _line(d, [(x + p, y + q / 2), (x + p, y + s - q / 2)], w, ink)
        _line(d, [(x + q / 2, y + p), (x + s - q / 2, y + p)], w, ink)


def delfwd(d, x, y, s, ink):
    w = max(1, round(s * 0.07))
    q = [(0, 0.2), (0.68, 0.2), (1, 0.5), (0.68, 0.8), (0, 0.8), (0, 0.2), (0.3, 0.2)]
    _line(d, [(x + a * s, y + b * s) for a, b in q], w, ink)
    for e in (1, -1):
        _line(d, [(x + s * 0.24, y + s * (0.5 - 0.15 * e)), (x + s * 0.54, y + s * (0.5 + 0.15 * e))], w, ink)


def triangle(way):
    turn = {"u": 0, "r": 90, "d": 180, "l": 270}[way]

    def fn(d, x, y, s, ink):
        c, e, t = x + s / 2, y + s / 2, math.radians(turn)
        p = []
        for a, b in ((0, -0.38), (0.42, 0.34), (-0.42, 0.34)):
            p.append((c + (a * math.cos(t) - b * math.sin(t)) * s, e + (a * math.sin(t) + b * math.cos(t)) * s))
        d.polygon(p, fill=ink)

    return fn
