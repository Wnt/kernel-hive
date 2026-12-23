"""Printed matter of the Xerox Star 8010, all drawn: XEROX plates, key legends, maintenance panel.
See star8010.sources.md for what each was traced from."""

import math

import art
import keyboard as kb
from machines import star8010_font as sf

U = kb.U
CUT = (7.0, 7.6)  # how much narrower and shorter a keytop is than its pitch
BLACK, BEIGE, RED = (27, 28, 29), (199, 189, 167), (214, 74, 44)
LIGHT, INK = (232, 229, 215), (30, 29, 27)

# --- the word mark ---------------------------------------------------------------
# Outline traced from 610E12460 page i (cap height 420 units, x 20..1785); the plates of the 8010 carry
# the light cut of the same letters, a sixth narrower. T and S are the thick and the thin stroke.


def xerox(h, color, T=36, S=21, sx=0.825):
    """XEROX, capitals h px high, as RGBA."""
    ss = 6
    k = h * ss / 420
    w = round((1765 * sx + 24) * k)
    im = art.Image.new("L", (w, round(450 * k)), 0)
    d = art.ImageDraw.Draw(im)

    def x_(v):
        return ((v - 20) * sx + 6) * k

    def y_(v):
        return (v - 18 + 2) * k

    def poly(pts, fill=255):
        d.polygon([(x, y) for x, y in pts], fill=fill)

    def bar(x0, x1, y0, y1):
        d.rectangle((x0, y0, x1, y1), fill=255)

    t, s = T * k, S * k
    slant = 1.14  # a diagonal's width measured along the cap line

    for o in (0, 1420):  # the two X: thick stroke falls, thin stroke rises
        a, b = x_(40 + o), x_(365 + o)
        poly([(a, y_(35)), (a + t * slant, y_(35)), (b, y_(455)), (b - t * slant, y_(455))])
        a, b = x_(342 + o), x_(20 + o)
        poly([(a - s * slant, y_(35)), (a, y_(35)), (b + s * slant, y_(455)), (b, y_(455))])
    e = x_(388)
    bar(e, e + t, y_(35), y_(455))
    for yy, end in ((35, 678), (224, 668), (455 - S, 680)):
        bar(e, x_(end), y_(yy), y_(yy) + s)
    r = x_(710)
    bar(r, r + t, y_(35), y_(455))
    top, low = y_(35), y_(224) + s  # bowl: a half stadium
    rad = (low - top) / 2
    right = x_(1015)
    mid = right - rad * 0.95
    bar(r, mid, top, top + s)
    bar(x_(818), mid, low - s, low)
    d.ellipse((mid - rad, top, right, low), fill=255)
    inner = (low - top) / 2 - s
    d.ellipse((mid - (right - t - mid), top + s, right - t, top + s + 2 * inner), fill=0)
    d.rectangle((r + t, top + s, mid, low - s), fill=0)
    poly([(x_(818), low - s), (x_(818) + t * slant, low - s), (x_(1035), y_(455)), (x_(1035) - t * slant, y_(455))])

    def stadium(x0, y0, x1, y1, n=2.7):
        cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        out = []
        for i in range(160):
            q = 2 * math.pi * i / 160
            c, v = math.cos(q), math.sin(q)
            out.append((cx + a * math.copysign(abs(c) ** (2 / n), c), cy + b * math.copysign(abs(v) ** (2 / n), v)))
        return out

    poly(stadium(x_(1042), y_(18), x_(1447), y_(468)))
    poly(stadium(x_(1042) + t, y_(18) + s * 1.1, x_(1447) - t, y_(468) - s * 1.1), 0)
    im = im.resize((round(w / ss), round(im.height / ss)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def plate(w, h, cap, x, base, ground, ink, ppm=20):
    """A flush metal strip w x h mm; the word starts x mm from its left."""
    im = art.Image.new("RGBA", (round(w * ppm), round(h * ppm)), (*ground, 255))
    word = xerox(round(cap * ppm), ink)
    im.alpha_composite(word, (round(x * ppm), round(base * ppm) - round(word.height * 435 / 450)))
    d = art.ImageDraw.Draw(im)  # the edge of the strip catches a little light
    lit = tuple(min(255, c + 34) for c in ground)
    d.rectangle((0, 0, im.width - 1, round(0.25 * ppm)), fill=(*lit, 255))
    return im


# --- maintenance panel --------------------------------------------------------------

SEG = {"8": "abcdefg", "0": "abcdef"}


def digits(s, h, ppm):
    """Seven-segment red digits behind a dark red window: (len*pitch) x h mm."""
    w = 54.0
    k = ppm * 4
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (34, 5, 6))
    d = art.ImageDraw.Draw(im)
    dh, dw, pen, pitch = 11.0, 7.4, 1.5, 11.6
    x0, y0 = (w - 3 * pitch - dw) / 2, (h - dh) / 2
    for i, c in enumerate(s):
        x = x0 + i * pitch
        at = {"a": (0, 0, dw, 0), "b": (dw, 0, dw, dh / 2), "c": (dw, dh / 2, dw, dh), "d": (0, dh, dw, dh),
              "e": (0, dh / 2, 0, dh), "f": (0, 0, 0, dh / 2), "g": (0, dh / 2, dw, dh / 2)}  # fmt: skip
        for n in SEG[c]:
            a, b, p, q = at[n]
            ln = math.dist((a, b), (p, q))
            ux, uy = (p - a) / ln, (q - b) / ln
            g = 1.0  # gap at the ends of a segment
            d.line([((x + a + ux * g) * k, (y0 + b + uy * g) * k), ((x + p - ux * g) * k, (y0 + q - uy * g) * k)],
                   fill=(255, 46, 36), width=round(pen * k))  # fmt: skip
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


LABEL = (120.0, 9.0)  # mm; words at these places from its left end


def label(ppm=16):
    k = ppm * 3
    im = art.Image.new("RGB", (round(LABEL[0] * k), round(LABEL[1] * k)), (52, 51, 50))
    d = art.ImageDraw.Draw(im)
    ink = (206, 204, 196)
    for text, x, y in (("B", 15, 3.9), ("RESET", 15, 7.3), ("ALT", 35, 3.9), ("B", 35, 7.3), ("0", 82, 5.8), ("1", 102, 5.8)):
        sf.draw(d, text, x, y, 2.1 if y != 5.8 else 2.8, k, ink, 0.17)
    return im.resize((round(LABEL[0] * ppm), round(LABEL[1] * ppm)), art.Image.LANCZOS)


# --- keys ------------------------------------------------------------------------


def keys():
    """x and y in mm from the top-left corner of the black block. (caps, mouldings under LOCK and SHIFT)."""
    out = []

    def add(x, r, w=1.0, items=(), h=1.0, tone="a", row=None):
        mid = (w * U - CUT[0]) / 2
        its = [(i[0], i[1], mid + i[2], *i[3:]) for i in items]
        out.append(kb.Key(x * U, r * U, w * U, h * U, its, tone, int(r + 1) if row is None else row, 0.8))

    def one(c):
        return [("w", c, 0, 8.6, 5.2)]

    def two(a, b, ya=5.0, yb=10.0):
        return [("w", a, 0, ya, 3.4), ("w", b, 0, yb, 3.7)]

    def word(*w, cap=2.25):
        if len(w) == 1:
            return [("w", w[0], 0, 6.9, cap)]
        return [("w", w[0], 0, 5.0, cap), ("w", w[1], 0, 8.5, cap)]

    # black block, 14.5 units wide
    add(0, 0, 1, [("tab", 1, 0, 5.8, 7.0)])
    for i, (a, b) in enumerate(zip("!@#$%\u00a2&*()", "1234567890", strict=True)):
        add(1 + i, 0, 1, two(a, b))
    add(11, 0, 1, [("w", "\u2014", 0, 7.2, 4.4)])
    add(12, 0, 1, two("+", "="))
    add(13, 0, 1.5, [("back", 1, 0, 5.8, 7.6)])
    add(0, 1, 1.5, [("tab", 3, 0, 5.8, 7.6)])
    for i, c in enumerate("QWERTYUIOP"):
        add(1.5 + i, 1, 1, one(c))
    add(11.5, 1, 1, two("{", "[", 4.7, 10.2))
    add(12.5, 1, 1, two("}", "]", 4.7, 10.2))
    add(0, 2, 1.15, word("LOCK"))
    for i, c in enumerate("ASDFGHJKL"):
        add(1.75 + i, 2, 1, one(c))
    add(10.75, 2, 1, two(":", ";"))
    add(11.75, 2, 1, [("w", "\u201d", 0, 6.6, 4.6), ("w", "\u2019", 0, 9.4, 4.8)])
    add(12.75, 2, 1, [("w", "\u201c", 0, 6.6, 4.6), ("w", "\u2018", 0, 9.4, 4.8)])
    add(0.5, 3, 1.15, word("SHIFT"))
    for i, c in enumerate("ZXCVBNM"):
        add(2.25 + i, 3, 1, one(c))
    for i, (a, b) in enumerate(("<,", ">.", "?/")):
        add(9.25 + i, 3, 1, two(a, b))
    add(12.97, 3, 1.15, word("SHIFT"))
    out.append(kb.Key(2.68 * U, 4 * U, 9 * U, U, [], "a", 5, -0.5))
    # function keys
    for i, w in enumerate((("CENTER",), ("BOLD",), ("ITALICS",), ("UNDER-", "LINE"), ("SUPER-", "SCRIPT"), ("SUB-", "SCRIPT"),
                           ("LARGER", "SMALLER"), ("DEFAULTS",))):  # fmt: skip
        its = word(*w)
        if w[0] == "LARGER":
            its = [("w", "LARGER", 0, 4.6, 2.2), ("w", "SMALLER", 0, 8.9, 2.2), ("rule", 9.6, 0, 5.65, 0)]
        add(1.38 + 1.5 * i, -2, 1.5, its, 1, "b", 0)
    x = -57.0 / U
    for r, (a, b) in enumerate((("AGAIN", "DELETE"), ("FIND", "COPY"), ("SAME", "MOVE"), ("OPEN", "PROP'S"))):
        add(x, r, 1, word(a), 1, "b")
        add(x + 1, r, 1.5, word(b), 1, "b")
    x = 287.6 / U
    add(x, 0, 1, [("w", "SKIP", 0, 6.4, 2.25), ("rule", 7.2, 0, 7.4, 0), ("col", "NEXT", 0, 10.9, 2.2)], 2, "b", 2)
    add(x, 2, 1, [("w", "DEF'N", 0, 5.4, 2.25), ("rule", 8.4, 0, 6.4, 0), ("col", "EXPAND", 0, 9.7, 2.2)], 2, "b", 4)
    for r, w in enumerate(("HELP", "MARGINS", "FONT", "KEYBOARD")):
        add(x + 1, r, 1.5, word(w), 1, "b")
    add(x + 2.5, 0, 1, [("w", "UNDO", 0, 13.6, 2.25)], 2, "b", 2)
    add(x + 2.5, 2, 1, [("w", "STOP", 0, 13.6, 2.25)], 2, "c", 4)
    low = [(0, 1.75, 2), (0, 2.25, 3), (12.25, 14.5, 3)]  # the whole mouldings of LOCK and SHIFT
    return out, low


RET = ((13.5, 13.76, 14.5), (1, 2, 3))  # units: upper left, lower left, right; top, step, bottom


def arrow(d, x, y, s, k, ink, way=1, bars=1):
    """Line arrow with an open head; three bars make the paragraph-tab arrow."""
    pen = max(1, round(0.62 * k))
    tip = x + way * s / 2
    for a, b in ((-1, 0), (0, 0), (1, 0)) if bars == 3 else ((0, 0),):
        reach = {0: 0.0, -1: 0.42, 1: 0.42}[a] * s
        d.line([((x - way * s / 2) * k, (y + a * 1.15 + b) * k), ((tip - way * reach) * k, (y + a * 1.15) * k)], fill=ink, width=pen)
    for v in (-1, 1):
        d.line([(tip * k, y * k), ((tip - way * s * 0.36) * k, (y + v * s * 0.32) * k)], fill=ink, width=pen)


def hook(d, x, y, k, ink, bars):
    """Return arrow: down and to the left, the paragraph one with extra bars."""
    pen = max(1, round(0.62 * k))
    d.line([((x + 2.0) * k, (y - 2.6) * k), ((x + 2.0) * k, (y + 1.2) * k), ((x - 1.6) * k, (y + 1.2) * k)], fill=ink, width=pen, joint="curve")
    for v in (-1, 1):
        d.line([((x - 1.9) * k, (y + 1.2) * k), ((x + 0.1) * k, (y + 1.2 + v * 1.8) * k)], fill=ink, width=pen)
    if bars:
        for q in (-2.6, -1.4):
            d.line([((x - 1.7) * k, (y + q) * k), ((x + 0.7) * k, (y + q) * k)], fill=ink, width=pen)


def face(w, h, items, ppm, bg, ink):
    k = ppm * 4
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for kind, v, x, y, s in items:
        if kind == "w":
            sf.draw(d, v, x, y, s, k, ink, 0.135 if s > 3 else 0.17)
        elif kind == "col":
            for i, c in enumerate(v):
                sf.draw(d, c, x, y + i * s * 1.36, s, k, ink, 0.17)
        elif kind == "rule":
            d.line([((x - v / 2) * k, y * k), ((x + v / 2) * k, y * k)], fill=ink, width=round(0.36 * k))
        elif kind == "hook":
            hook(d, x, y, k, ink, v)
        else:
            arrow(d, x, y, s, k, ink, 1 if kind == "tab" else -1, v)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def key_atlas(path):
    ks, _ = keys()
    at = art.Atlas(2048, 1536, bg=(*BLACK, 255), pad=3)
    tones = {"a": (BLACK, LIGHT), "b": (BEIGE, INK), "c": (RED, LIGHT)}
    mids = {}
    for t, (bg, _) in tones.items():
        q = at.add(art.Image.new("RGB", (24, 24), bg))
        mids[t] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) * 2
    ppm = 9.4
    rects = []
    for key in ks:
        bg, ink = tones[key.tone]
        rects.append(at.add(face(key.w - CUT[0], key.h - CUT[1], key.items, ppm, bg, ink)) if key.items else mids[key.tone])
    (x0, _, x2), (y0, _, y2) = RET
    w, h = (x2 - x0) * U, (y2 - y0) * U
    its = [("hook", 0, w / 2 + 1.6, 7.4, 0), ("hook", 1, w / 2 + 2.6, 15.6, 0)]
    ret = at.add(face(w, h, its, ppm, BLACK, LIGHT))
    at.im.convert("RGB").save(path)
    return {"white": mids, "rects": rects, "ret": ret}


def artwork(a):
    at = art.Atlas(2048, 1024)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    # the display's strip; the cabinet has the same one
    add("plate", plate(101, 13.6, 7.8, 17.3, 11.0, (68, 59, 47), (205, 197, 186), 18))
    add("kplate", plate(66, 10, 6.0, 9.2, 8.0, (103, 96, 84), (224, 219, 211), 22))
    add("digits", digits("8000", 19, 18).convert("RGBA"))
    add("label", label().convert("RGBA"))
    at.im.save(f"{a}/star8010_decals.png")
    out["keys"] = key_atlas(f"{a}/star8010_keys.png")
    return out
