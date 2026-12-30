"""Printed matter for the VIC-20 set: badges, port lettering, rating plate, key legends (Pillow only).

The letters of the VIC=20 mark are traced from the carton in ebay-2026-12-22/vic-20/117552642926/01, squared up with a
homography (its uprights and its base line), and placed as on the badge in .../227650700929/01. The Commodore word mark,
the C= emblem, the PETSCII key fronts and the plates of the 1702 come from c64_art.
"""

import math

import art
from machines.c64 import art as c64
from machines.c64.art import chicken, done, face, ink_only, plate, word
from machines.shared import c2n_art

GOTHIC = "BarlowSemi-Medium.ttf"
WHITE = (240, 238, 230)
CAP, FCAP = (45, 37, 33), (174, 130, 94)
SWATCH = {**c64.SWATCH, "socket": "#585a5b", "groove": "#8f8871", "seam": "#5b5547", "gold": "#9a8a5c", "pcb": "#77776a", "edge": "#3a8196",
          "alu2": "#d2d2cf", "hood": "#232427", "lead": "#8b8a83", "panel": "#494e58", "dot": "#e4e2da", "orange": "#e2521f"}  # fmt: skip

# the mark, in units of its letter height, y down
STRIPES = (((40, 84, 160), 0.59), ((196, 40, 74), 1.10), ((236, 116, 44), 1.59), ((246, 206, 66), 2.07), ((132, 176, 78), 2.55), ((40, 132, 84), 9))
V = [(-0.03, 0), (0.235, 0), (0.32, 0.80), (0.405, 0), (0.64, 0), (0.51, 1), (0.13, 1)]
I = [(0.76, 0), (1.0, 0), (1.0, 1), (0.76, 1)]  # noqa: E741
FLAG = (((44, 92, 178), [(1.89, 0.265), (2.29, 0.265), (2.11, 0.468), (1.89, 0.468)]), ((208, 62, 52), [(1.89, 0.515), (2.11, 0.515), (2.30, 0.71), (1.89, 0.71)]))


def _bow(cx, cy, r, a0, a1, n=30):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _cee():
    cx, cy, ro, ri, cut = 1.68, 0.495, 0.525, 0.275, 1.843
    a, b = math.degrees(math.acos((cut - cx) / ro)), math.degrees(math.acos((cut - cx) / ri))
    return _bow(cx, cy, ro, a, 360 - a) + _bow(cx, cy, ri, 360 - b, b)


def _box(x0, y0, x1, y1, r):
    return _bow(x1 - r, y1 - r, r, 0, 90, 8) + _bow(x0 + r, y1 - r, r, 90, 180, 8) + _bow(x0 + r, y0 + r, r, 180, 270, 8) + _bow(x1 - r, y0 + r, r, 270, 360, 8)


TWO = ([(2.49, 0.385), (2.49, 0.16)] + _bow(2.65, 0.16, 0.16, 180, 270, 8) + _bow(2.835, 0.155, 0.155, 270, 360, 8) + [(2.99, 0.44)]
       + [(2.965, 0.53), (2.90, 0.61), (2.755, 0.76), (2.735, 0.835), (2.99, 0.835), (2.99, 1), (2.49, 1), (2.49, 0.80), (2.525, 0.70), (2.60, 0.61), (2.735, 0.50), (2.765, 0.42),
          (2.765, 0.20), (2.74, 0.165), (2.72, 0.165), (2.695, 0.20), (2.695, 0.385)])  # fmt: skip
ZERO = (_box(3.14, 0, 3.70, 1, 0.17), _box(3.365, 0.16, 3.475, 0.84, 0.05))


def mark(im, x, y, h, back):
    """Paint the VIC=20 mark on `im`: x, y = left end and top in pixels, h = letter height."""
    ss = 3
    size = (round(3.86 * h * ss), round(1.16 * h * ss))
    ox, oy = 0.05, 0.10

    def P(pts, dx=0.0, dy=0.0):
        return [((a + ox + dx) * h * ss, (b + oy + dy) * h * ss) for a, b in pts]

    solid = art.Image.new("L", size, 0)
    d = art.ImageDraw.Draw(solid)
    shapes = [V, I, _cee(), FLAG[0][1], FLAG[1][1], TWO, ZERO[0]]
    for s in shapes:
        for i in range(13):  # the block's thickness, up and to the right
            d.polygon(P(s, 0.07 * i / 12, -0.055 * i / 12), fill=255)
        q = P(s)
        d.line([*q, q[0]], fill=255, width=round(0.045 * h * ss), joint="curve")
    d.polygon(P(ZERO[1], 0.02, 0), fill=0)
    paint = art.Image.new("RGB", size, (20, 19, 24))
    e = art.ImageDraw.Draw(paint)
    rain = art.Image.new("RGB", size)
    r = art.ImageDraw.Draw(rain)
    lo = -9.0
    for c, hi in STRIPES:  # bands rise to the right: x + 0.95 y is constant along an edge
        r.polygon(P([(lo + 0.95, -1), (hi + 0.95, -1), (hi - 1.9, 2), (lo - 1.9, 2)]), fill=c)
        lo = hi
    mask = art.Image.new("L", size, 0)
    f = art.ImageDraw.Draw(mask)
    for s in shapes[:3]:
        f.polygon(P(s), fill=255)
    paint.paste(rain, (0, 0), mask)
    for c, s in FLAG:
        e.polygon(P(s), fill=c)
    for s in (TWO, ZERO[0]):
        e.polygon(P(s), fill=(244, 244, 242))
    e.polygon(P(ZERO[1]), fill=(20, 19, 24))
    e.polygon(P([(a + (0.02 if a < 3.4 else 0.0), b + 0.03) for a, b in ZERO[1]]), fill=back)
    d.polygon(P(ZERO[1]), fill=255)
    fine = (round(size[0] / ss), round(size[1] / ss))
    at = (round(x - ox * h), round(y - oy * h))
    im.paste(paint.resize(fine, art.Image.LANCZOS), at, solid.resize(fine, art.Image.LANCZOS))


def badge():
    im, d, k = plate(109, 9.4, (77, 71, 70), 16)
    d.rectangle((65.0 * k, 0, 109 * k, 9.4 * k), fill=(186, 191, 201))
    chicken(d, 7.8 * k, 1.35 * k, 6.9 * k, (240, 241, 240))
    c2n_art.wordmark(im, 16.9 * k, 6.35 * k, 41.4 * k, (240, 241, 240), 0.29, 0.21)
    mark(im, 70.2 * k, 1.1 * k, 7.7 * k, (186, 191, 201))
    return done(im)


def badge_power():
    im, d, k = plate(26, 9.4, (77, 71, 70), 16)
    f = face("BarlowSemi-Medium.ttf", 4.35 * k)
    t = art.Image.new("L", (round(16 * k), round(4.6 * k)), 0)
    e = art.ImageDraw.Draw(t)
    e.text((8 * k, 3.9 * k), "POWER", font=f, fill=255, anchor="ms", stroke_width=round(0.2 * k), stroke_fill=255)
    t = t.crop(t.getbbox()).resize((round(11.2 * k), round(3.05 * k)), art.Image.LANCZOS)
    im.paste((240, 241, 240), (round(1.8 * k), round(3.2 * k)), t)
    return done(im)


def rating():
    """German plate under the machine, after ebay-2026-12-22/vic-20/227650700929/02; the number is left blank."""
    w, h = 45.0, 35.4
    im, d, k = plate(w, h, (208, 212, 220), 12)
    ink = (66, 70, 76)

    def y(p):  # pixels of the photo crop
        return (p - 1307) * h / 830

    def x(p):
        return (p - 196) * w / 1066

    for p in (1531, 1684, 1776, 1908, 2032):
        d.line((0, y(p) * k, w * k, y(p) * k), fill=ink, width=round(0.2 * k))
    chicken(d, x(298) * k, y(1328) * k, 7.7 * k, ink)
    word(d, x(545) * k, y(1420) * k, (x(1168) - x(545)) * k, "commodore", ink, 3.6 * k, 0.012)
    for x0, x1, base, size, s in ((515, 935, 1650, 3.9, "VIC 20"), (232, 1218, 1752, 2.0, "Allg. Gen. n. DBP-Vfg. 529/70"), (245, 495, 1876, 3.0, "9 V ~"),
                                  (985, 1212, 1876, 3.0, "25 W"), (210, 838, 2006, 2.9, "SER.NO. WG C"), (315, 1138, 2106, 2.2, "MADE IN W.-GERMANY")):  # fmt: skip
        f = face("Barlow-Medium.ttf", size * 1.42 * k)
        n = d.textlength(s, font=f)
        t = art.Image.new("L", (round(n), round(size * 2 * k)), 0)
        art.ImageDraw.Draw(t).text((0, size * 1.45 * k), s, font=f, fill=255, anchor="ls")
        t = t.resize((round((x(x1) - x(x0)) * k), t.height), art.Image.LANCZOS)
        im.paste(ink, (round(x(x0) * k), round((y(base) - size * 1.45) * k)), t)
    return done(im)


# --- keys -------------------------------------------------------------------


def hollow_arrow(d, k, x, y, way, ink):
    """The outlined arrows round CRSR."""
    pts = [(0, -1.15), (1.15, 0.05), (0.5, 0.05), (0.5, 0.95), (-0.5, 0.95), (-0.5, 0.05), (-1.15, 0.05)]
    turn = {"u": lambda a, b: (a, b), "d": lambda a, b: (a, -b), "l": lambda a, b: (b * 1.25, a * 0.8), "r": lambda a, b: (-b * 1.25, a * 0.8)}[way]
    q = [((x + turn(a, b)[0]) * k, (y + turn(a, b)[1]) * k) for a, b in pts]
    d.line([*q, q[0], q[1]], fill=ink, width=round(0.27 * k), joint="curve")


SYMBOLS = ("larr", "uarr", "+", "-", "=", "*", "[\n:", "]\n;", "<\n,", ">\n.", "?\n/")


def symbol(d, k, w, h, s):
    """Signs that the engraver cut larger or in another shape than a type face has them; strokes about its middle."""
    cx, cy = w / 2, h / 2

    def ln(*p, t=0.46):
        q = [((cx + a) * k, (cy + b) * k) for a, b in p]
        d.line(q, fill=WHITE, width=round(t * k), joint="curve")
        r = t * k / 2
        for a, b in (q[0], q[-1]):
            d.ellipse((a - r, b - r, a + r, b + r), fill=WHITE)

    def dot(x, y, r=0.36):
        d.ellipse(((cx + x - r) * k, (cy + y - r) * k, (cx + x + r) * k, (cy + y + r) * k), fill=WHITE)

    if s == "larr":
        ln((-2.7, 0), (2.7, 0), t=0.4)
        d.polygon([((cx + a) * k, (cy + b) * k) for a, b in ((-3, 0), (-1.5, -0.8), (-1.5, 0.8))], fill=WHITE)
    elif s == "uarr":
        ln((0, -2.6), (0, 2.6), t=0.4)
        d.polygon([((cx + a) * k, (cy + b) * k) for a, b in ((0, -2.9), (-0.8, -1.4), (0.8, -1.4))], fill=WHITE)
    elif s == "+":
        ln((-1.9, 0), (1.9, 0))
        ln((0, -1.9), (0, 1.9))
    elif s == "-":
        ln((-1.9, 0), (1.9, 0))
    elif s == "=":
        ln((-1.9, -0.8), (1.9, -0.8))
        ln((-1.9, 0.8), (1.9, 0.8))
    elif s == "*":
        for a in (0, 60, 120):
            c, e = 1.9 * math.cos(math.radians(a)), 1.9 * math.sin(math.radians(a))
            ln((-c, -e), (c, e))
    elif s[0] in "[]":
        f = 1 if s[0] == "[" else -1
        ln((0.7 * f, -3.5), (0.05 * f, -3.3), (-0.25 * f, -2.9), (-0.25 * f, -1.6), (0.05 * f, -1.2), (0.7 * f, -1.0), t=0.42)
        dot(0, 0.9)
        dot(0, 2.9)
        if f < 0:
            ln((0.1, 2.9), (-0.35, 3.7), t=0.36)
    elif s[0] in "<>":
        f = 1 if s[0] == "<" else -1
        ln((1.1 * f, -3.2), (-0.9 * f, -2.2), (1.1 * f, -1.2), t=0.42)
        dot(0, 2.3)
        if f > 0:
            ln((0.1, 2.3), (-0.35, 3.2), t=0.36)
    elif s[0] == "?":
        d.text((cx * k, (cy - 0.7) * k), "?", font=face(GOTHIC, 3.0 * 1.4 * k), fill=WHITE, anchor="ms")
        ln((-1.15, 3.7), (1.15, 0.3), t=0.42)


def top_art(key, w, h):
    s, bg = key["top"], key["bg"]
    if s not in SYMBOLS and s != "0" and s[0] != "f" and not s.startswith("CRSR"):
        return c64.top_art(key, w, h)

    def draw(d, k):
        if s in SYMBOLS:
            return symbol(d, k, w, h, s)
        f = face(GOTHIC, (4.3 if s == "0" else 3.2 if s[0] == "f" else 2.4) * 1.4 * k)
        if s[0] == "f":
            for x, c in ((-3.1, "f"), (3.1, s[1])):
                d.text(((w / 2 + x) * k, (h / 2 + 1.6) * k), c, font=f, fill=WHITE, anchor="ms")
            return
        if s == "0":
            y = (h / 2 + 3.3) * k
            d.text((w / 2 * k, y), "0", font=f, fill=WHITE, anchor="ms", stroke_width=round(0.03 * k), stroke_fill=WHITE)
            d.line(((w / 2 - 1.35) * k, y - 0.1 * k, (w / 2 + 1.35) * k, y - 4.1 * k), fill=WHITE, width=round(0.42 * k))
            return
        n = [d.textlength(c, font=f) + 0.35 * k for c in "CRSR"]
        x = w / 2 * k - sum(n) / 2 + 0.17 * k
        for c, q in zip("CRSR", n, strict=True):
            d.text((x, (h / 2 + 1.2) * k), c, font=f, fill=WHITE, anchor="ls")
            x += q
        a, b = ("u", "d") if s[-1] == "v" else ("l", "r")
        hollow_arrow(d, k, w / 2, h / 2 - 3.2, a, WHITE)
        hollow_arrow(d, k, w / 2, h / 2 + 3.2, b, WHITE)

    return c64.keyface(w, h, bg, draw)


def front_art(key, w, h):
    s, bg = key["front"], key["bg"]
    if s[0] != "f":
        return c64.front_art(key, w, h)

    def draw(d, k):
        f = face(GOTHIC, 2.9 * 1.4 * k)
        for x, c in ((-2.6, "f"), (2.6, s[1])):
            d.text(((w / 2 + x) * k, 4.0 * k), c, font=f, fill=WHITE, anchor="ms")

    return c64.keyface(w, h, bg, draw)


def artwork(a, keys, top, front):
    """keys: list of dicts (w, top, front, bg); top/front: width -> (w, h) in mm. The atlas keeps the
    name commodore.materials() asks for."""
    out = {}
    at = art.Atlas(2560, 2048, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    rec = c2n_art.pictures()
    put("rear1702", c64.label1702())  # tall ones first
    put("jacks1702", c64.jacks1702())
    put("c2nwindow", rec["c2nwindow"])
    put("c2nstrip", rec["c2nstrip"])
    put("ratingvic", rating())
    put("bvic", badge())
    put("c2nrating", rec["c2nrating"])
    fcc, note = rec["c2nfcc"], rec["c2nclass"]  # one above the other beside it
    pair = art.Image.new("RGBA", (max(fcc.width, note.width), fcc.height + 6 + note.height))
    pair.paste(fcc, (0, 0))
    pair.paste(note, (0, fcc.height + 6))
    u0, _, _, v1 = at.add(pair)
    for n, pic, y in (("c2nfcc", fcc, 0), ("c2nclass", note, fcc.height + 6)):
        out[n] = ((u0, v1 - (y + pic.height) / at.im.height, u0 + pic.width / at.im.width, v1 - y / at.im.height), pic.width / pic.height)
    put("bpower", badge_power())
    put("b1702", c64.badge1702())
    put("m1702", c64.tag1702())
    for n in ("c2ndigits", "c2nCOUNTER", "c2nSAVE"):
        put(n, rec[n])
    dark, ink = (44, 40, 38), (152, 158, 166)
    for s in ("VIDEO", "AUDIO", "POWER"):
        put("d" + s, ink_only(s, 3.6, dark))
    for s in ("TINT", "COLOR", "BRIGHT", "CONTRAST", "H.POSITION", "V.HOLD", "VOLUME"):  # behind the door of the 1702
        put("k" + s, ink_only(s, 2.6, (134, 126, 114)))
    for s in ("CONTROL", "PORT", "OFF", "ON", "9V", "AC"):
        put("p" + s, ink_only(s, 4.4, ink))
    for n, s in (("pins15", "1  2  3  4  5"), ("pins69", "6  7  8  9")):
        t = art.Image.new("RGBA", (536, 60), (120, 124, 130, 0))
        d = art.ImageDraw.Draw(t)
        for i, c in enumerate(s.split()):
            d.text((268 + (i - (2 if n == "pins15" else 1.5)) * 110.8, 54), c, font=face(GOTHIC, 74), fill=(104, 107, 112, 255), anchor="ms")
        put(n, t)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    put("c2norigin", rec["c2norigin"])
    at.im.save(f"{a}/c64_decals.png")

    for k in keys:
        k["bg"] = FCAP if k["top"][0] == "f" else CAP
    ka = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    blank = {}
    for c in (CAP, FCAP):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[c] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    def larger(pic, q=0.93):
        """Legends a little larger and whiter than the C64's."""
        w, h = pic.size
        dx, dy = round(w * (1 - q) / 2), round(h * (1 - q) / 2)
        return pic.crop((dx, dy, w - dx, h - dy)).resize((w, h), art.Image.LANCZOS).point(lambda v: v if v < 200 else min(255, round(v * 1.06)))

    tops = [ka.add(larger(top_art(k, *top(k["w"])))) for k in keys]
    fronts = [ka.add(front_art(k, *front(k["w"]))) if k["front"] else None for k in keys]
    ka.im.convert("RGB").save(f"{a}/c64_keys.png")
    out["keys"] = [{"top": t, "front": f, "blank": blank[k["bg"]]} for k, t, f in zip(keys, tops, fronts, strict=True)]
    out["capblank"] = blank[CAP]
    return out



