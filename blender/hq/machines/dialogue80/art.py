"""Printed matter of the Ampex Dialogue 80 in its Cray version: key tops, the two Cray marks, the board edge at the rear."""

import art
import ports
from machines.dialogue80 import layout as lay
from machines.vt100 import font as vf

GREY, BLUE, CREAM = (111, 107, 100), (37, 43, 53), (226, 220, 202)
TOP = (5.4, 4.9)  # a key top is this much smaller than its field
PPM = 9.0


def strokes(d, items, k):
    """Signs whose size on the photo differs from the font's: polylines in millimetres."""
    for pts, wide in items:
        d.line([(x * k, y * k) for x, y in pts], fill=CREAM, width=round(wide * k), joint="curve")


def sign(s, c, base):
    """The large plain signs, centred on c, foot at `base`; sizes from the photo."""
    pen, y = 0.5, base
    if s == "~":
        wave = [(c - 3.1 + 0.31 * i, y - 0.75 - 0.75 * vf.math.sin(i / 20 * 2 * vf.math.pi)) for i in range(21)]
        return [(wave, pen)]
    pts = {
        "^": [(c - 2.3, y), (c, y - 3.9), (c + 2.3, y)],
        "<": [(c + 2.2, y - 3.8), (c - 2.2, y - 1.9), (c + 2.2, y)],
        ">": [(c - 2.2, y - 3.8), (c + 2.2, y - 1.9), (c - 2.2, y)],
        "|": [(c, y - 3.8), (c, y - 2.3)],
        "-": [(c - 2.5, y - 2.6), (c + 2.5, y - 2.6)],
    }[s]
    return [(pts, pen), *([([(c, y - 1.5), (c, y)], pen)] if s == "|" else [])]


def arrow(way, cx, cy):
    """Slim arrow, 6.2 mm long with a head of 2.2 x 1.9 mm: (shaft, head)."""
    dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]

    def at(a, b):
        return cx + dx * a - dy * b, cy + dy * a + dx * b

    return [at(-3.1, 0), at(1.5, 0)], [at(3.1, 0), at(0.9, 0.95), at(0.9, -0.95)]


def key_face(w, h, s, tone):
    """One key top; the words are those of the photo, "/" starts a new line."""
    bg = GREY if tone == "a" else BLUE
    c, items, own = w / 2, [], []
    if s.endswith(">") and len(s) > 3:  # reads downwards, letters set wide
        n = len(s) - 1
        items = [("w", q, h / 2 + 15.0 * (i / (n - 1) - 0.5) * 0.88, w / 2 + 1.2, 2.4) for i, q in enumerate(s[:-1])]
        return vf.face(h, w, items, PPM, bg, CREAM).rotate(-90, expand=True)
    pointer = s[:1] == "^" and len(s) == 2
    if pointer:
        pass
    elif "=" in s and len(s) > 3:
        items = [("w", q, c, y, 2.3) for q, y in zip(s.split("="), (6.1, 10.2), strict=True)]
    elif s == "_/0":
        items = [("w", "_", c, 6.0, 4.2), ("w", "0", c, 12.0, 4.6)]
    elif s == "~/^":
        own = [*sign("~", c, 4.4), *sign("^", c, 11.9)]
    elif len(s) == 3 and s[1] == "/":
        items = [("w", s[0], c, 5.2, 3.3), ("w", s[2], c, 12.0, 4.6 if s[2].isalnum() else 4.0)]
        if s[0] in "<>|":
            own, items = sign(s[0], c, 5.4), items[1:]
    elif s == "-":
        own = sign("-", c, h / 2 + 2.6)
    elif len(s) == 1:
        items = [("w", s, c, h / 2 + 2.6, 5.2)]
    elif s:
        rows = s.split("/")
        step = 3.7
        y = h / 2 + 1.2 - step * (len(rows) - 1) / 2
        items = [("w", q, c, y + step * i, 2.4) for i, q in enumerate(rows) if q]
    im = vf.face(w, h, items, PPM * 3, bg, CREAM)
    d, k = art.ImageDraw.Draw(im), PPM * 3
    strokes(d, own, k)
    if pointer:
        shaft, head = arrow(s[1], c, h / 2)
        strokes(d, [(shaft, 0.55)], k)
        d.polygon([(x * k, y * k) for x, y in head], fill=CREAM)
    if "=" in s and len(s) > 3:
        d.rectangle((2.0 * k, 6.85 * k, (w - 2.0) * k, 7.05 * k), fill=CREAM)
    if s == "CAPS//LOCK":  # window over the lamp
        d.rectangle((w / 2 * k - 2.45 * k, h / 2 * k - 1.25 * k, w / 2 * k + 2.45 * k, h / 2 * k + 1.25 * k), fill=(52, 20, 18))
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def cray(ink, k=24):
    """The two-line mark, 38 x 7.7 mm, traced from the label on the keyboard photo."""
    w, h = 38.0, 7.7
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
    q = im.width / w
    d = art.ImageDraw.Draw(im)

    def pen(pts, wide=1.0):
        d.line([(x * q, y * q) for x, y in pts], fill=(*ink, 255), width=round(wide * q), joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse([v * q for v in (x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2)], fill=(*ink, 255))

    def bend(cx, cy, r, a, b):
        m = vf.math
        return [
            (cx + r * m.cos(m.radians(a + (b - a) * i / 10)), cy - r * m.sin(m.radians(a + (b - a) * i / 10)))
            for i in range(11)
        ]

    pen([(8.3, 0.5), *bend(2.25, 2.0, 1.5, 90, 270), (8.3, 3.5)])  # C
    pen([(10.4, 3.5), (10.4, 0.5), *bend(17.3, 1.45, 0.95, 90, -90), (10.4, 2.4)])  # R
    pen([(16.9, 2.4), (18.1, 3.5)])
    pen([(20.1, 3.5), (24.3, 0.6), (25.2, 0.6), (29.4, 3.5)])  # A
    pen([(22.0, 2.55), (27.6, 2.55)])
    pen([(30.2, 0.75), (33.8, 2.2), (37.3, 0.75)])  # Y
    pen([(33.8, 2.2), (33.8, 3.5)])
    d.rectangle((0, 4.85 * q, w * q, h * q), fill=(*ink, 255))
    t = art.text("RESEARCH, INC.", "Microgramma,Helvetica Neue:bold", 2.55 * q, (0, 0, 0), 0)
    t = t.resize((round(35.2 * q), round(2.15 * q)), art.Image.LANCZOS).getchannel("A")
    full = im.getchannel("A")
    hole = art.Image.new("L", im.size, 0)
    hole.paste(t, (round(1.6 * q), round(5.22 * q)))
    im.putalpha(art.Image.composite(art.Image.new("L", im.size, 0), full, hole))
    return im


def label(k=24):
    """Silver plate on the keyboard, 51 x 10.5 mm."""
    im = art.Image.new("RGBA", (51 * k, round(10.5 * k)), (206, 207, 206, 255))
    m = cray((12, 12, 14), k)
    im.alpha_composite(m, (round(5.9 * k), round(1.25 * k)))
    return im


def switch10(k=14, down=()):
    """Ten slide switches in a blue body; `down` are the ones the photo shows at OFF."""
    im = art.Image.new("RGB", (round(27 * k), round(11 * k)), (38, 58, 140))
    d = art.ImageDraw.Draw(im)
    for i in range(10):
        x, low = (2.07 + 2.54 * i) * k, i + 1 in down
        d.rectangle((x - 0.8 * k, 2.9 * k, x + 0.8 * k, 8.8 * k), fill=(34, 26, 44))
        y = (3.9 if low else 3.0) * k
        d.rectangle((x - 0.72 * k, y, x + 0.72 * k, y + 4.8 * k), fill=(232, 230, 224))
        edge = y + 4.2 * k if low else y
        d.rectangle((x - 0.72 * k, edge, x + 0.72 * k, edge + 0.6 * k), fill=(196, 44, 52))
        d.text((x, 1.6 * k), str(i + 1), font=art.font("Nimbus Sans", 1.6 * k), fill=(226, 230, 236), anchor="mm")
    return im


def tab(k=5):
    """Lower strip of the logic board, all that shows through the opening in the base: 277 x 41 mm."""
    im = art.Image.new("RGB", (277 * k, 41 * k), (20, 74, 50))
    d = art.ImageDraw.Draw(im)
    for i in range(34):
        x = (60 + i * 5.3) * k
        d.line([(x, 0), (x, 11 * k), (x + 6 * k, 17 * k), (x + 6 * k, 41 * k)], fill=(52, 116, 84), width=2)
    return im


def bordered(at, im, c, b=10):
    """Adds a face with a border of its own colour, so that the sides of a key never take the neighbour's colour."""
    full = art.Image.new("RGB", (im.width + 2 * b, im.height + 2 * b), c)
    full.paste(im, (b, b))
    u0, v0, u1, v1 = at.add(full)
    w, h = b / at.im.width, b / at.im.height
    return u0 + w, v0 + h, u1 - w, v1 - h


def artwork(a):
    keys = lay.keys()
    at = art.Atlas(2048, 1536, bg=(*GREY, 255), pad=3)
    mid = {}
    for t, c in (("a", GREY), ("b", BLUE)):
        r = at.add(art.Image.new("RGB", (110, 110), c))
        mid[t] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2] * 2
    rects = []
    for _, _, w, h, tone, s in keys:
        if not s:
            rects.append(mid[tone])
            continue
        rects.append(
            bordered(at, key_face(w * lay.U - TOP[0], h * lay.U - TOP[1], s, tone), GREY if tone == "a" else BLUE)
        )
    at.im.convert("RGB").save(f"{a}/d80_keys.png")
    dec, out = art.Atlas(1400, 640), {}
    for n, im in (
        ("cray", cray((92, 94, 95), 30)),
        ("label", label()),
        ("taiwan", art.text("MADE IN TAIWAN", "Helvetica", 60, (112, 106, 94))),
    ):
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/d80_decals.png")
    sheet = art.Atlas(2048, 600, bg=(20, 74, 50, 255))
    dw, dh, _ = ports.DSUB[25]
    for n, im in (("tab", tab()), ("sw1", switch10(14, lay.DIPDOWN[0])), ("sw2", switch10(14, lay.DIPDOWN[1])), ("db25", ports.face_art(dw + 0.4, dh + 0.4, ports.rows(25))),
                  ("black", art.Image.new("RGB", (16, 16), (24, 24, 26))), ("brass", art.Image.new("RGB", (16, 16), (172, 140, 74)))):  # fmt: skip
        out[n] = [sheet.add(im), im.width / im.height]
    sheet.im.convert("RGB").save(f"{a}/d80_print.png")
    return {**out, "keys": {"mid": mid, "rects": rects}}
