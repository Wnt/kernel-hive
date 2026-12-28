"""Artwork of the Symbolics XL1200's desk set: 88 key faces, the white word on the keyboard, the ends of the leads and the plain colours.
Letters and figures are set in Helvetica, words in Optima: both are close to the print in the photos, the exact faces are not known."""

import art

from machines import symbolics3600_marks as marks

KEY = (184, 181, 171)
INK = {"k": (44, 36, 42), "r": (190, 40, 52)}
SWATCH = {
    "void": "#0c0c0d",
    "rubber": "#1a1a1b",
    "lead": "#77767a",
    "tan": "#b9b09c",
    "black": "#17171a",
    "clear": "#c6c2b0",
    "gilt": "#b8954a",
    "mousekey": "#5c625c",
    "slit": "#77766c",
    "grey": "#8f8f8a",
}
FACE, WORDS = "Helvetica Neue", "Optima"
SMALL = {
    "(": 3.5,
    ")": 3.5,
    "[": 3.5,
    "]": 3.5,
    "{": 3.5,
    "}": 3.5,
    "|": 3.3,
    "`": 7.6,
    "~": 5.0,
    "\u2014": 3.6,
    "-": 5.4,
    ":": 4.6,
    ";": 4.6,
    '"': 4.8,
    "'": 4.8,
    ",": 5.0,
    ".": 5.0,
    "^": 4.4,
    "*": 5.4,
}
BOLD = set(":;,.-\u2014")
SLANT = set("\"'`")


def shape(d, kind, x, y, k, ink):
    w = round(0.55 * k)
    r = 2.0 * k
    if kind == "square":
        d.rectangle((x - r, y - r, x + r, y + r), outline=ink, width=w)
    elif kind == "circle":
        r *= 1.14
        d.ellipse((x - r, y - r, x + r, y + r), outline=ink, width=w)
    else:
        a, b, c = (x, y - 2.5 * k), (x + 2.45 * k, y + 1.9 * k), (x - 2.45 * k, y + 1.9 * k)
        d.line([a, b, c, a, b], fill=ink, width=w, joint="curve")


def face(key, w, h, ppm):
    """Upper face of a key, w x h mm; y runs down."""
    words, tone, window = key.items
    k = ppm * 3
    im = art.Image.new("RGB", (round(w * k), round(h * k)), KEY)
    d, ink = art.ImageDraw.Draw(im), INK[tone]

    def put(s, x, y, mm, spec):
        """Capital height mm, its foot at y; punctuation keeps its place on the line."""
        if s in "\"'":  # leaning strokes, thicker at the top
            for q in (-0.62, 0.62) if s == '"' else (0.0,):
                top, foot = (x + q + 0.3, y - 3.2), (x + q - 0.25, y - 1.3)
                d.polygon(
                    [
                        ((top[0] - 0.34) * k, top[1] * k),
                        ((top[0] + 0.34) * k, top[1] * k),
                        ((foot[0] + 0.16) * k, foot[1] * k),
                        ((foot[0] - 0.16) * k, foot[1] * k),
                    ],
                    fill=ink,
                )
            return
        f = art.font(spec, mm * k * 1.39)
        d.text((x * k, y * k), s, font=f, fill=ink, anchor="ms")

    if isinstance(words, tuple):
        up, low = words
        for s, y in ((up, 5.1), (low, 10.5)):
            if s:
                mm = SMALL.get(s, 3.8 if s == up else 4.6)
                if s in SLANT:
                    y += 2.0 if s != "`" else 3.2
                if s == "~":
                    y -= 0.2
                if s == "-":
                    y += 0.5
                if s in "([{)]}|":
                    y -= 0.4
                put(
                    s,
                    w / 2,
                    y if low else y + 1.6,
                    mm,
                    FACE + (":style=Bold" if s in BOLD else ":style=Bold Italic" if s in SLANT else ":style=Medium"),
                )
    elif words.startswith("#"):
        shape(d, words[1:], w / 2 * k, h * 0.47 * k, k, ink)
    elif len(words) == 1:
        put(words, w / 2, h / 2 + 2.3, 5.7, FACE)
    elif words:
        lines = words.split("\n")
        mm = 2.75
        for i, s in enumerate(lines):
            y = h * 0.5 + 0.9 if len(lines) == 1 else 5.6 + 3.55 * i
            size = mm
            while art.font(WORDS, size * k * 1.44).getlength(s) > (w - 0.5) * k:
                size *= 0.97
            f = art.font(WORDS, size * k * 1.44)
            d.text(
                ((w / 2 - (0.6 if window else 0)) * k, y * k),
                s,
                font=f,
                fill=ink,
                anchor="ms",
                stroke_width=round(0.07 * k),
                stroke_fill=ink,
            )
    if window:  # ringed disc, let into the corner
        x, y = (w - 1.9) * k, 1.75 * k
        for r, c in (
            (1.5, (120, 118, 112)),
            (1.25, (168, 165, 156)),
            (0.95, (104, 102, 98)),
            (0.7, (158, 156, 148)),
            (0.4, (92, 90, 88)),
            (0.18, (150, 148, 142)),
        ):
            d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=c)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def keys_atlas(path, keys, top, ppm=12.4, size=(2048, 2048)):
    at = art.Atlas(*size, bg=(*KEY, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), KEY))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = [at.add(face(q, q.w - top[0], q.h - top[1], ppm)) if q.items[0] else mid for q in keys]
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def art_set(a):
    from machines import set_xl1200_kbd as kbd

    out = {"swatch": {}}
    dt, pt = art.Atlas(2048, 256, pad=6), art.Atlas(256, 256, bg=(27, 27, 30, 255), pad=4)
    w = marks.word((236, 236, 232), 0.55, 25.0)
    x0, _y0, x1, _y1 = w.getchannel("A").getbbox()
    out["setword"], out["setword_all"] = (dt.add(w), w.width / w.height), w.width / (x1 - x0)
    dt.im.save(f"{a}/xlset_decals.png")
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/xlset_prints.png")
    out["setkeys"] = keys_atlas(f"{a}/xlset_keys.png", kbd.keys(), kbd.TOP)
    return out


__all__ = ["art_set", "face"]
