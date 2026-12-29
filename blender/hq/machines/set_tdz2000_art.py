"""Art of set_tdz2000: key tops, the print of the control panel, the strip with the lamps, the lock window, the warning label and signs.
Words and places from photos of the keyboard; everything is drawn."""

import math

import art
import ports

from machines import mon_interview21_art as maker
from machines import set_tdz2000_keys as table

CASE, KEY, INK = (206, 204, 194), (219, 217, 207), (52, 53, 56)
STRIP, WINDOW, FRAME = (205, 214, 217), (142, 154, 158), (60, 64, 67)
SANS, BOLD = "Helvetica Neue", "Helvetica Neue:bold"
SWATCH = {"void": "#1d1d1e", "slot": "#2b2b2b", "grille": "#77746a", "knob": "#d6d4c8", "lampoff": "#5b615f", "rubber": "#3d3c3a", "cable": "#a9aba8", "mouselead": "#cbc9c0",
          "seam": "#77766f", "gold": "#c9b37a", "label": "#c9ccc8"}  # fmt: skip
PANEL = (128.0, 35.8)  # print on the floor of the pocket, mm
STRIP_MM, WINDOW_MM, LABEL_MM = (126.0, 15.4), (77.0, 20.0), (56.0, 16.0)
S = 4


def window_sign(d, x, y, s, ink):
    """The flag with four panes, simplified, with its trailing blocks."""
    for i in range(2):
        for j in range(2):
            x0, y0 = x + s * (0.30 + 0.36 * i), y + s * (0.05 + 0.42 * j)
            lift = [0.05 * math.sin(math.pi * (0.36 * i + t)) * s for t in (0, 0.33)]
            d.polygon(
                [
                    (x0, y0 + lift[0]),
                    (x0 + 0.31 * s, y0 + lift[1]),
                    (x0 + 0.31 * s, y0 + 0.36 * s + lift[1]),
                    (x0, y0 + 0.36 * s + lift[0]),
                ],
                fill=ink,
            )
    for k in range(3):
        for r in range(4):
            d.rectangle(
                (x + s * 0.09 * k, y + s * (0.08 + 0.22 * r), x + s * (0.09 * k + 0.05), y + s * (0.16 + 0.22 * r)),
                fill=ink,
            )


def menu_sign(d, x, y, s, ink):
    w = max(1, round(s * 0.05))
    d.rectangle((x, y, x + s * 0.72, y + s * 0.86), outline=ink, width=w)
    for i in range(4):
        d.line([(x + s * 0.12, y + s * (0.17 + 0.17 * i)), (x + s * 0.6, y + s * (0.17 + 0.17 * i))], fill=ink, width=w)
    d.polygon(
        [(x + s * 0.5, y + s * 0.45), (x + s * 0.92, y + s * 0.8), (x + s * 0.72, y + s * 0.82), (x + s * 0.62, y + s)],
        fill=ink,
    )


def items(i, w, h):
    """(kind, x, y, size, value) of art.keytop: print at the upper left, as on the keyboard in the photos."""
    if i.startswith("Key"):
        out = [("t", 1.7, 5.0, 3.9, i[3:])]
        return out + (
            [
                (
                    "fn",
                    w / 2 - 1.4,
                    h - 1.6,
                    2.8,
                    lambda d, x, y, s, ink: d.line([(x, y), (x + s, y)], fill=(170, 168, 160), width=8),
                )
            ]
            if i in ("KeyF", "KeyJ")
            else []
        )
    if i in table.SHIFTED:
        a, b = table.SHIFTED[i]
        return [("t", 1.8, 4.4, 3.1, a), ("t", 1.8, h - 2.2, 3.1, b)]
    if i in table.WORDS:
        return [("t", 1.5, 3.7, 2.35, table.WORDS[i])]
    if i in table.SIGNS:
        s = table.SIGNS[i]
        if s in ("win", "menu"):
            return [("fn", 1.7, 1.8, 5.6, window_sign if s == "win" else menu_sign)]
        return [("a", w / 2 - 0.4, h / 2 - 0.8, 4.6, s)]
    if i in table.FIGURES:
        v = table.FIGURES[i]
        first = (
            [("t", 1.8, 4.6, 3.4, v[0])]
            if v[0] not in "/*-+"
            else [("t", w / 2 - 1.3, h / 2 + 1.0, 4.0, "×" if v[0] == "*" else "−" if v[0] == "-" else v[0])]
        )
        if len(v) == 2:
            return [*first, ("a", 3.4, h - 3.4, 3.2, v[1])]
        return first + ([("t", 1.8, h - 2.1, 2.4, v[1:])] if len(v) > 2 else [])
    return [("t", 1.7, 4.0, 2.7, i)] if i[0] == "F" else []


def keys_atlas(path, keys, top, ppm=12.5, size=(2048, 2048)):
    at = art.Atlas(*size, bg=(*KEY, 255), pad=3)
    r = at.add(art.Image.new("RGB", (14, 14), KEY))
    out = {"white": ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2}
    rects = {}
    for q in sorted(keys, key=lambda q: (-q.h, -q.w)):
        w, h = q.w - top[0], q.h - top[1]
        rects[q.id] = at.add(art.keytop(w, h, q.items, INK, SANS, ppm, KEY)) if q.items else out["white"]
    out["rects"] = [rects[q.id] for q in keys]
    at.im.convert("RGB").save(path)
    return out


class Sheet:
    """Drawing board in millimetres from the upper left corner."""

    def __init__(self, size, k, bg):
        self.k, self.s = k, k * S
        self.im = art.Image.new("RGB", (round(size[0] * self.s), round(size[1] * self.s)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, s, x, y, h, font=SANS, ink=INK, anchor="ms"):
        """`h` is the height of a capital letter, y its foot."""
        self.d.text((x * self.s, y * self.s), s, font=art.font(font, h * 1.39 * self.s), fill=ink, anchor=anchor)

    def line(self, *p, w=0.18, ink=INK):
        self.d.line([(x * self.s, y * self.s) for x, y in p], fill=ink, width=round(w * self.s))

    def dot(self, x, y, r, ink=INK):
        self.d.ellipse([q * self.s for q in (x - r, y - r, x + r, y + r)], fill=ink)

    def srs(self, x, y, h, ink=INK):
        """SRS and its ball between two brackets; x the left end."""
        f = art.font(BOLD, h * 1.39 * self.s)
        self.d.text((x * self.s, y * self.s), "SRS", font=f, fill=ink, anchor="ls")
        x += f.getlength("SRS") / self.s + h * 0.15
        c = x + h * 1.15
        self.dot(c, y - h / 2, h * 0.62, ink)
        for s in (-1, 1):
            a0, a1 = (125, 235) if s < 0 else (-55, 55)
            m, r = c + s * h * 0.12, h * 1.02
            self.d.arc(
                [q * self.s for q in (m - r, y - h / 2 - r, m + r, y - h / 2 + r)],
                a0,
                a1,
                fill=ink,
                width=round(h * 0.17 * self.s),
            )

    def done(self):
        return self.im.resize((self.im.width // S, self.im.height // S), art.Image.LANCZOS)


def mic(sh, x, y, h, ink=INK):
    """Microphone sign, x its middle, y its foot."""
    d, s = sh.d, sh.s
    d.rounded_rectangle(
        [q * s for q in (x - h * 0.17, y - h, x + h * 0.17, y - h * 0.38)], radius=h * 0.17 * s, fill=ink
    )
    d.arc(
        [q * s for q in (x - h * 0.3, y - h * 0.8, x + h * 0.3, y - h * 0.2)],
        0,
        180,
        fill=ink,
        width=round(h * 0.08 * s),
    )
    sh.line((x, y - h * 0.2), (x, y), w=h * 0.09, ink=ink)
    sh.line((x - h * 0.22, y), (x + h * 0.22, y), w=h * 0.09, ink=ink)


def speaker(sh, x, y, h, ink=INK):
    s = sh.s
    sh.d.polygon(
        [
            (a * s, b * s)
            for a, b in (
                (x - h * 0.7, y - h * 0.65),
                (x - h * 0.4, y - h * 0.65),
                (x, y - h),
                (x, y),
                (x - h * 0.4, y - h * 0.35),
                (x - h * 0.7, y - h * 0.35),
            )
        ],
        fill=ink,
    )
    for r in (0.35, 0.65):
        sh.d.arc(
            [q * s for q in (x - h * r + h * 0.1, y - h * (0.5 + r), x + h * r + h * 0.1, y - h * (0.5 - r))],
            -45,
            45,
            fill=ink,
            width=round(h * 0.1 * s),
        )


def panel():
    sh = Sheet(PANEL, 14, CASE)
    sh.text("Off", 10.6, 6.7, 1.7)
    speaker(sh, 18.9, 7.0, 2.4)
    mic(sh, 25.1, 7.2, 3.0)
    sh.line((12.8, 11.2), (12.8, 9.8), (24.6, 9.8), (24.6, 11.2), w=0.14, ink=(120, 120, 116))
    sh.text("Stereo", 44.0, 8.5, 1.7)
    sh.srs(53.2, 6.2, 1.6)
    sh.text("3-D Stereo", 59.0, 8.7, 1.1)
    sh.line((46.0, 11.2), (46.0, 9.8), (55.8, 9.8), (55.8, 11.2), w=0.14, ink=(120, 120, 116))
    sh.text("Min", 77.0, 21.7, 1.7)
    sh.dot(81.2, 20.9, 0.55)
    sh.dot(90.8, 20.9, 0.95)
    sh.text("Max", 96.6, 21.7, 1.7)
    sh.text("Volume", 86.2, 26.8, 1.9)
    sh.text("Mute", 111.6, 26.8, 1.9)
    return sh.done()


def strip():
    sh = Sheet(STRIP_MM, 14, STRIP)
    sh.text("Power", 16.4, 6.6, 1.7, BOLD)
    sh.srs(23.7, 6.5, 1.8)
    sh.text("Mute", 45.4, 6.6, 1.7, BOLD)
    name = maker.intergraph(round(42.4 * sh.s), (116, 126, 130), True)
    sh.im.paste(name, (round(70.2 * sh.s), round(4.4 * sh.s)), name)
    return sh.done()


def window():
    w, h = WINDOW_MM
    sh = Sheet(WINDOW_MM, 12, FRAME)
    sh.d.rectangle([q * sh.s for q in (1.6, 1.6, w - 1.6, h - 1.6)], fill=WINDOW)
    third = (w - 3.2) / 3
    for i, s in enumerate(("Num", "Caps", "Scroll")):
        x = 1.6 + third * i
        if i:
            sh.line((x, 1.6), (x, h - 1.6), w=0.35, ink=FRAME)
        for j, line in enumerate((s, "Lock")):
            sh.text(line, x + 5.4, 6.4 + 3.3 * j, 2.0, anchor="ls")
    return sh.done()


def warning():
    """The printed label between the two blocks of keys, word for word."""
    sh = Sheet(LABEL_MM, 14, (184, 190, 190))
    lines = (
        "WARNING: Some experts believe that use",
        "of any keyboard may cause serious injury.",
        "Consult statement on back of this",
        "keyboard.",
    )
    for i, s in enumerate(lines):
        sh.text(s, 1.6, 3.9 + 3.3 * i, 1.62, anchor="ls")
    return sh.done()


def sign(kind):
    k = 24
    im = art.Image.new("RGBA", (6 * k * S, 6 * k * S), (*INK, 0))
    sh = Sheet.__new__(Sheet)
    sh.k, sh.s, sh.im, sh.d = k, k * S, im, art.ImageDraw.Draw(im)
    ink = (*INK, 255)
    mic(sh, 3, 5.6, 5.0, ink)
    return im.resize((6 * k, 6 * k), art.Image.LANCZOS) if kind else im


def artwork(a):
    from machines import set_tdz2000_kbd as kbd

    out = {"swatch": {}}
    pt = art.Atlas(2048, 1024, (*CASE, 255), 5)
    pics = {
        "panel": panel(),
        "strip": strip(),
        "window": window(),
        "warning": warning(),
        "minidin": ports.minidin_art(9.0, 6),
    }
    for n, pic in pics.items():
        out[n] = (pt.add(pic), pic.width / pic.height)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/tdzset_print.png")
    dt = art.Atlas(256, 256, pad=6)
    pic = sign("mic")
    out["mic"] = (dt.add(pic), 1.0)
    dt.im.save(f"{a}/tdzset_decals.png")
    out["setkeys"] = keys_atlas(f"{a}/tdzset_keys.png", kbd.keys(), kbd.TOP)
    return out
