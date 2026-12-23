"""Drawn pictures and plain colours for the inside of the Alto display. Sources: alto.sources.md, "Inside the display"."""

import random

import art
import inside_art as ia

GREEN = (52, 104, 62)
EXTRA = {
    "frame": (32, 32, 33), "frameedge": (62, 62, 62), "gold": (150, 134, 84), "golddark": (112, 98, 58), "lam": (112, 106, 92), "coil": (196, 132, 62), "copperband": (176, 104, 62),
    "canbody": (150, 152, 154), "canring": (186, 186, 182), "white": (222, 218, 204), "yokewhite": (206, 200, 186), "wind": (168, 36, 24), "winddark": (120, 22, 16), "ferrite": (38, 36, 38), "tapes": (204, 164, 92),
    "potted": (48, 48, 50), "core": (206, 192, 150), "fibre": (134, 110, 66), "anode": (134, 34, 16), "anodedark": (88, 44, 24), "hv": (34, 34, 36), "blueplug": (26, 78, 172), "orange": (212, 104, 40), "bluecap": (52, 118, 186), "bluepot": (44, 56, 142),
    "red": (178, 32, 40), "yellow": (214, 182, 42), "green": (38, 122, 66), "black": (26, 26, 27), "greyw": (136, 138, 138), "steel": (178, 178, 172), "spring": (118, 112, 98), "neckglass": (104, 108, 98), "gun": (150, 146, 134), "gundark": (92, 90, 82), "slider": (24, 24, 25), "brownr": (150, 98, 64),
}  # fmt: skip
BOARD = (145.0, 142.0)


def tracks(d, r, k, w, h):
    pale, dark = ia.mix(GREEN, (150, 190, 120), 0.3), ia.mix(GREEN, (0, 0, 0), 0.4)
    for i in range(110):  # wide rounded tracks of a hand-taped board, on dark gaps
        x, y = r.uniform(6, w - 6), r.uniform(6, h - 6)
        pts = [(x * k, y * k)]
        for _ in range(r.randint(2, 4)):
            if r.random() < 0.5:
                x = min(w - 5, max(5, x + r.choice((-1, 1)) * r.uniform(6, 26)))
            else:
                y = min(h - 5, max(5, y + r.choice((-1, 1)) * r.uniform(6, 26)))
            pts.append((x * k, y * k))
        wide = round(r.uniform(1.6, 5.0) * k)
        d.line(pts, fill=dark, width=wide + 7, joint="curve")
        d.line(pts, fill=pale if i % 3 else ia.mix(GREEN, (190, 180, 70), 0.3), width=wide, joint="curve")


def solder(k=7):
    """Rear of the monitor board: tracks and a crowd of bright joints."""
    r = random.Random(7)
    w, h = BOARD
    im = art.Image.new("RGB", (round(w * k), round(h * k)), GREEN)
    d = art.ImageDraw.Draw(im)
    tracks(d, r, k, w, h)
    for _ in range(105):  # joints in short rows, as the legs of the parts give them
        x, y, n, along = r.uniform(8, w - 14), r.uniform(6, h - 10), r.choice((1, 2, 2, 3, 5)), r.random() < 0.6
        for i in range(n):
            a, b = (x + 4.6 * i, y) if along else (x, y + 4.6 * i)
            if a > w - 5 or b > h - 5:
                continue
            q = r.uniform(0.9, 1.5)
            d.ellipse([v * k for v in (a - q, b - q, a + q, b + q)], fill=(158, 160, 152))
            d.ellipse([v * k for v in (a - q * 0.5, b - q * 0.7, a + q * 0.2, b)], fill=(236, 236, 228))
    for x, y in ((10, 14), (w - 10, 14), (24, h - 8), (w - 12, h - 8)):
        d.ellipse([v * k for v in (x - 3, y - 3, x + 3, y + 3)], fill=(150, 126, 66))
        d.ellipse([v * k for v in (x - 1.7, y - 1.7, x + 1.7, y + 1.7)], fill=(24, 24, 22))
    return im


def parts_side(k=4):
    w, h = BOARD
    im = art.Image.new("RGB", (round(w * k), round(h * k)), ia.mix(GREEN, (0, 0, 0), 0.3))
    d = art.ImageDraw.Draw(im)
    tracks(d, random.Random(8), k, w, h)
    return im.point(lambda v: round(v * 0.75))


def windings(k=10):
    """Enamelled copper wire, laid side by side."""
    im = art.Image.new("RGB", (40 * k, 30 * k), (150, 30, 20))
    d = art.ImageDraw.Draw(im)
    r = random.Random(2)
    for i in range(80):
        x = i * 5
        c = r.randint(0, 50)
        d.line((x, 0, x + r.randint(-3, 3), 30 * k), fill=(150 + c, 34 + c // 2, 20 + c // 3), width=3)
    return im


def warning(k=8):
    """Paper label with a red border. Its small print is left as lines, its numbers are left out."""
    im = art.Image.new("RGB", (26 * k, 62 * k), (222, 220, 212))
    d = art.ImageDraw.Draw(im)
    d.rectangle((3, 3, 26 * k - 4, 62 * k - 4), outline=(190, 40, 42), width=8)
    t = art.text("WARNING", "Helvetica", 4.4 * k, (40, 40, 42), 2).rotate(90, expand=True)
    im.paste(t, (3 * k, 44 * k - t.height // 2), t)
    for i in range(7):
        x = (9 + 1.7 * i) * k
        d.line((x, 22 * k, x, 59 * k), fill=(150, 150, 148), width=3)
    return im


def artwork(a):
    pics = [("solder", solder()), ("pside", parts_side()), ("windings", windings()), ("warning", warning())]
    uv, rects = ia.pack(pics, f"{a}/alto_display_inside.png", (2048, 2048), EXTRA)
    return {"dis_uv": uv, "dis": rects}
