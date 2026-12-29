"""Prints of the closed Apollo DN10000: its badge, the hexagon mesh of its fans, faces of its sockets, labels, plain colours.

No photo is sharp enough for the words on the rear labels: they carry grey lines instead of words."""

import math
import random

import art
import ports

from machines import dn3500_art as sister

SWATCH = {
    "void": "#070706", "black": "#1b1b1c", "dark": "#343331", "display": "#141a15", "lens_display": "#26382a", "lens_floppy": "#2c8a58", "steel2": "#8e908c", "paper": "#dedfdb",
    "brass": "#a88d50", "nylon": "#c9bfa6", "gold": "#b7924a",
}  # fmt: skip
CREAM, BLUE, GREY = (222, 216, 196), (24, 32, 98), (84, 79, 66)


def badge(k=4.0):
    """40 x 40 mm: the word, two lines below it, a thin frame. Places from the close photo of a badge."""
    n = round(176 * k)
    im = art.Image.new("RGB", (n, n), CREAM)
    sister.apollo(im, (13.5 * k, 34 * k, k), BLUE, 1.1)
    sister.fit(im, "DOMAIN SERIES", sister.BOLD, (13 * k, 95 * k, 165 * k, 108.6 * k), GREY)
    sister.fit(im, "10000", sister.SANS, (34 * k, 116.4 * k, 146 * k, 145.4 * k), GREY)
    art.ImageDraw.Draw(im).rectangle((0, 0, n - 1, n - 1), outline=(58, 55, 48), width=round(1.4 * k))
    return im


def mesh(w, h, k=8, pitch=6.6):
    """Punched sheet: hexagonal holes with thin bars between, a hint of the fan behind."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (146, 148, 146))
    d = art.ImageDraw.Draw(im)
    cx, cz, r = w / 2, h / 2, pitch / math.sqrt(3) * 0.86
    for j in range(-1, round(h / (pitch * 0.866)) + 2):
        for i in range(-1, round(w / pitch) + 2):
            x, z = (i + (j % 2) / 2) * pitch, j * pitch * 0.866
            q = math.hypot(x - cx, z - cz)
            a = math.atan2(z - cz, x - cx) + q * 0.012
            blade = 18 < q < 56 and math.sin(7 * a) > 0.25
            tone = (30, 31, 33) if blade or q < 18 else (8, 8, 9)
            p = [((x + r * math.sin(math.pi * t / 3)) * k, (z + r * math.cos(math.pi * t / 3)) * k) for t in range(6)]
            d.polygon(p, fill=tone)
    return im


def lines(w, h, rows, bg, ink, seed, k=5):
    """Label whose small print is grey strokes."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d, rnd = art.ImageDraw.Draw(im), random.Random(seed)
    for i in range(rows):
        y, x = (i + 0.6) * h * k / (rows + 0.4), 2.0 * k
        while x < (w - 4) * k:
            e = min((w - 2) * k, x + rnd.uniform(2, 9) * k)
            d.rectangle((x, y, e, y + 0.22 * h * k / rows), fill=ink)
            x = e + 1.3 * k
    return im


def ribbon(w=62.0, h=9.0):
    s = [(0, 0, w - 6, 3.0, (8, 8, 8))]
    s += [((i - 11.5) * 2.16, z, 0.9, 1.0, (190, 160, 90)) for i in range(24) for z in (2.3, -2.3)]
    return ports.face_art(w, h, slots=s, bg=(30, 30, 32))


def bnc():
    im = ports.face_art(8.8, 8.8, bg=(150, 146, 128))
    d, k = art.ImageDraw.Draw(im), im.width / 8.8
    for r, c in ((3.6, (96, 90, 70)), (2.5, (206, 204, 192)), (0.9, (150, 120, 52)), (0.4, (30, 24, 12))):
        d.ellipse(((4.4 - r) * k, (4.4 - r) * k, (4.4 + r) * k, (4.4 + r) * k), fill=c)
    return im


def artwork(a):
    sister.zinc(f"{a}/dnx_zinc.png")
    out = {"swatch": {}}
    dt = art.Atlas(256, 256, pad=5)
    pt = art.Atlas(2048, 2048, bg=(24, 24, 26, 255), pad=6)

    def put(name, pic, atlas=pt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("cross", sister.cross(), dt)
    dt.im.save(f"{a}/dnx_decals.png")
    put("mesh", mesh(126, 118))
    put("badge", badge())
    paper, ink = (206, 207, 204), (104, 106, 106)
    put("l_top1", lines(72, 14, 3, (196, 198, 195), ink, 1))
    put("l_top2", lines(142, 26, 4, (190, 192, 188), ink, 2))
    put("l_slots", lines(78, 6, 1, (196, 186, 190), ink, 3))
    put("l_under", lines(70, 14, 2, paper, ink, 4))
    put("l_video", lines(15, 48, 4, (186, 172, 174), ink, 5))
    put("l_ports", lines(9, 40, 6, (226, 226, 222), ink, 6))
    put("l_orange", lines(38, 15, 3, (226, 92, 28), (120, 44, 16), 7))
    put("l_white", lines(18, 19, 3, (222, 222, 218), ink, 8))
    for n in (15, 25):
        w, h, _s = ports.DSUB[n]
        put(f"d{n}", ports.face_art(w + 0.4, h + 0.4, ports.rows(n), bg=(36, 36, 38)))
    put("din8", sister.din8())
    put("ribbon", ribbon())
    put("bnc", bnc())
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dnx_prints.png")
    return out
