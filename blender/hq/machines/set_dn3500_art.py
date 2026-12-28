"""Artwork of the Apollo desk set: 106 key faces and the plain colours. Letters are set in Helvetica, near the print in the photo of the
light keys; the exact face is not known. The dark keys have dark print too: the photo shows it as faint, darker strokes on the grey caps."""

import art

from machines import set_dn3500_keys as table

KEY = {"l": (156, 145, 118), "d": (92, 87, 80)}
INK = {"l": (38, 35, 34), "d": (15, 12, 13)}
SWATCH = {
    "void": "#0b0b0b",
    "rubber": "#1b1b1c",
    "lead": "#cdc4ae",
    "white": "#d6d2c8",
    "black": "#17171a",
    "gilt": "#b8954a",
    "button": "#928e8d",
    "buttonlip": "#c4c1bc",
    "slit": "#8c8472",
    "shield": "#8f8f8c",
    "led": "#1d3a26",
    "red": "#8f2a26",
    "green": "#2c6a3c",
    "blue": "#27437f",
}
FACE = "Helvetica Neue"
SIGN = {"{": 3.1, "}": 3.1, "[": 3.1, "]": 3.1, "(": 3.1, ")": 3.1, "|": 3.0, "*": 4.6, "~": 6.4, "`": 6.4, "^": 4.4, '"': 5.0, "'": 5.0,
        ":": 4.0, ";": 4.0, ",": 5.0, ".": 5.0, "<": 4.0, ">": 4.0, "+": 3.9, "=": 3.9, "@": 3.0, "%": 3.0, "&": 3.1}  # fmt: skip
HEAVY = set(":;,.\"'`")


def arrow(d, way, x, y, r, w, ink, wing=1.05):
    """Shaft with a filled head, 2 r long, as in the maker's drawing."""
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[way]
    tip, tail = (x + dx * r, y + dy * r), (x - dx * r, y - dy * r)
    neck = (tip[0] - dx * wing * 1.75, tip[1] - dy * wing * 1.75)
    d.line([tail, neck], fill=ink, width=round(w))
    d.polygon([tip, (neck[0] - dy * wing, neck[1] + dx * wing), (neck[0] + dy * wing, neck[1] - dx * wing)], fill=ink)


def sign(d, name, x, y, k, ink):
    """The drawn signs of the left block, about the point x, y; k pixels a millimetre."""
    w = 0.42 * k
    boxed, _, way = name.rpartition(".")
    if boxed:
        a, b = 3.55 * k, 3.15 * k
        d.rectangle((x - a, y - b, x + a, y + b), outline=ink, width=round(w))
        arrow(d, way, x, y, (2.55 if way in ("left", "right") else 2.35) * k, w, ink, 0.95 * k)
    elif way in ("home", "end"):
        s = -1 if way == "home" else 1
        d.line([(x + s * 3.5 * k, y - 2.2 * k), (x + s * 3.5 * k, y + 2.2 * k)], fill=ink, width=round(w))
        arrow(d, "left" if s < 0 else "right", x - s * 0.15 * k, y, 3.1 * k, w, ink, 1.05 * k)
    else:
        arrow(d, way, x, y, 3.0 * k, w, ink, 1.1 * k)


def words(im, lines, x, ys, width, mm, k, ink):
    """Lines of small capitals, `mm` high, a little wider than the type and never wider than the face."""
    for s, y in zip(lines, ys, strict=True):
        f = art.font(FACE + ":style=Medium", mm * k * 1.4)
        box = f.getbbox(s, anchor="ls")
        pic = art.Image.new("L", (box[2] - box[0] + 4, box[3] - box[1] + 4), 0)
        art.ImageDraw.Draw(pic).text((2 - box[0], 2 - box[1]), s, font=f, fill=255, anchor="ls")
        w = min(pic.width * 1.1, width * k)
        pic = pic.resize((round(w), pic.height), art.Image.LANCZOS)
        im.paste(ink, (round(x * k - pic.width / 2), round(y * k - pic.height + 2)), pic)


def face(key, w, h, ppm):
    """Upper face of a key, w x h mm; y runs down, towards the typist."""
    k = ppm * 3
    legend, tone = key.items, key.tone
    im = art.Image.new("RGB", (round(w * k), round(h * k)), KEY[tone])
    d, ink = art.ImageDraw.Draw(im), INK[tone]
    x, y = w / 2, h / 2
    if key.id == "return":  # on the wide part of the L, the lower one
        y = h - 6.4
    if isinstance(legend, tuple) and len(legend[0]) > 1:
        words(im, legend, x, (y - 0.5, y + 2.75), w - 1.0, 2.25, k, ink)
    elif isinstance(legend, tuple):
        for s, foot in zip(legend, (5.05, 10.3), strict=True):
            if s in "_-":  # bars: the photo has a long one high up and a short one below
                b = 2.35 if s == "_" else 1.05
                d.rectangle(((x - b) * k, (foot - 1.6) * k, (x + b) * k, (foot - 1.14) * k), fill=ink)
                continue
            mm = SIGN.get(s, 3.15 if foot < 6 else 3.6)
            foot += {"*": 1.1, "^": 1.1, "~": 0.3, "`": 2.3, '"': 1.3, "'": 1.1, ",": -0.6, ".": -0.6}.get(s, 0)
            style = ":style=Bold" if s in HEAVY else ":style=Medium" if tone == "d" else ""
            d.text((x * k, foot * k), s, font=art.font(FACE + style, mm * k * 1.4), fill=ink, anchor="ms")
    elif legend.startswith("#"):
        sign(d, legend[1:], x * k, y * k, k, ink)
    elif len(legend) == 1:
        mm = 4.4 if legend.isalpha() else {"+": 4.6, "-": 5.6, ".": 7.0}.get(legend, 4.2)
        foot = y + (mm / 2 if legend.isalnum() else {"+": 1.6, "-": 1.7, ".": 1.0}[legend])
        style = ":style=Bold" if legend == "." else ":style=Medium" if tone == "d" else ""
        d.text((x * k, foot * k), legend, font=art.font(FACE + style, mm * k * 1.4), fill=ink, anchor="ms")
    elif legend:
        mm = 3.1 if tone == "d" and legend[1:].isdigit() else 2.25
        words(im, [legend], x, [y + mm / 2], (w if legend != "SHIFT" else 12.6) - 1.0, mm, k, ink)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def keys_atlas(path, keys, top, ppm=11.8, size=(2048, 2048)):
    at = art.Atlas(*size, bg=(*KEY["l"], 255), pad=3)
    out = {}
    for tone, colour in KEY.items():
        r = at.add(art.Image.new("RGB", (14, 14), colour))
        out[tone] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    rects = {}
    for q in sorted(keys, key=lambda q: (-q.h, -q.w)):  # tall ones first: the shelves fill better
        rects[q.id] = at.add(face(q, q.w - top[0], q.h - top[1], ppm)) if q.items else out[q.tone]
    out["rects"] = [rects[q.id] for q in keys]
    at.im.convert("RGB").save(path)
    return out


def art_set(a):
    from machines import set_dn3500_kbd as kbd

    out = {"swatch": {}}
    pt = art.Atlas(256, 256, bg=(27, 27, 30, 255), pad=4)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dnset_prints.png")
    out["setkeys"] = keys_atlas(f"{a}/dnset_keys.png", kbd.keys(), kbd.TOP)
    return out


__all__ = ["art_set", "face", "table"]
