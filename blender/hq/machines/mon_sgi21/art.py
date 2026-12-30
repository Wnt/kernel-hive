"""Printed matter of the 21-inch monitor: name, control strip and vent grid, drawn after figures 3-1 and 3-2 of the Onyx
Rackmount Owner's Guide. No type plate: no source shows one."""

import math

import art
import sgi_art

from machines.mon_20d11 import art as mon_20d11_art
from machines.onyx import art as onyx_art

INK = mon_20d11_art.INK
PATCH = {"dark": "#1a1b1d", "black": "#1d1e21", "ivory": "#c9cbc5", "steel": "#c4c4be", "gold": "#c99a34", "rim": "#6f6d66", "led": "#5a1a1a", "panel": "#a9a9a2"}
SIGNS = ("hpos", "hsize", "vpos", "vsize", "pin", "select", "bright", "contrast")


def sign(kind):
    """One pictogram of the control strip, in a square."""
    n = 256
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*INK, 255), 18

    def line(*p, w=w):
        d.line([(x * n, y * n) for x, y in p], fill=f, width=w, joint="curve")

    def tip(x, y, dx, dy, s=0.13):
        d.polygon([((x + dx * s) * n, (y + dy * s) * n), ((x - dy * s * 0.8) * n, (y + dx * s * 0.8) * n), ((x + dy * s * 0.8) * n, (y - dx * s * 0.8) * n)], fill=f)

    def tube():
        d.rounded_rectangle((0.14 * n, 0.2 * n, 0.86 * n, 0.8 * n), radius=0.16 * n, outline=f, width=w)

    if kind in ("hpos", "hsize"):
        tube()
        if kind == "hpos":
            tip(0.06, 0.5, -1, 0, 0.06)
            tip(0.94, 0.5, 1, 0, 0.06)
        else:
            line((0.3, 0.5), (0.7, 0.5))
            tip(0.32, 0.5, -1, 0)
            tip(0.68, 0.5, 1, 0)
    elif kind in ("vpos", "vsize"):
        tube()
        if kind == "vpos":
            tip(0.5, 0.12, 0, -1, 0.1)
            tip(0.5, 0.88, 0, 1, 0.1)
        else:
            line((0.5, 0.3), (0.5, 0.7))
            tip(0.5, 0.36, 0, -1)
            tip(0.5, 0.64, 0, 1)
    elif kind == "pin":
        for s in (-1, 1):
            line(*[(0.5 + s * (0.34 - 0.09 * math.cos(q * 1.57)), 0.5 + 0.32 * q) for q in [i / 6 - 1 for i in range(13)]])
        line((0.16, 0.18), (0.84, 0.18))
        line((0.16, 0.82), (0.84, 0.82))
    elif kind == "select":
        for x, y in ((0.5, 0.26), (0.24, 0.7), (0.76, 0.7)):
            d.ellipse(((x - 0.13) * n, (y - 0.13) * n, (x + 0.13) * n, (y + 0.13) * n), fill=f)
    elif kind == "bright":
        d.ellipse((0.32 * n, 0.32 * n, 0.68 * n, 0.68 * n), outline=f, width=w)
        for i in range(8):
            c, s = math.cos(math.pi * i / 4), math.sin(math.pi * i / 4)
            line((0.5 + 0.3 * c, 0.5 + 0.3 * s), (0.5 + 0.45 * c, 0.5 + 0.45 * s))
    elif kind in ("minus", "plus"):
        line((0.15, 0.5), (0.85, 0.5), w=28)
        if kind == "plus":
            line((0.5, 0.15), (0.5, 0.85), w=28)
    else:
        d.ellipse((0.2 * n, 0.2 * n, 0.8 * n, 0.8 * n), outline=f, width=w)
        d.pieslice((0.2 * n, 0.2 * n, 0.8 * n, 0.8 * n), -90, 90, fill=f)
    return im.resize((64, 64), art.Image.LANCZOS)


def grid():
    """Perforated strip along the top of the connector panel, 313 x 14.6 mm: four rows of square holes."""
    k, cols = 4, 90
    im = art.Image.new("RGB", (313 * k, 58), (150, 150, 144))
    d = art.ImageDraw.Draw(im)
    p = 313 * k / cols
    for c in range(cols):
        for r in range(4):
            x, y = (c + 0.5) * p, (r + 0.5) * 14.5
            d.rectangle((x - 4.6, y - 4.6, x + 4.6, y + 4.6), fill=(22, 22, 24))
    return im


def name(s, px=130):
    """Half of the maker's name on a sheet as high as "Graphics" needs, so that both halves stand on one baseline."""
    im, f = sgi_art.wordmark(s, px, INK), art.font("Nimbus Sans Narrow:bold:oblique", px)
    (_, t, _, b), (_, t0, _, b0) = f.getbbox(s), f.getbbox("Graphics")
    top, low = min(t, t0), max(b, b0)
    out = art.Image.new("RGBA", (im.width, im.height + (t - top) + (low - b)), (*INK, 0))
    out.paste(im, (0, t - top))
    return out


def artwork(a):
    at, out = art.Atlas(1024, 512), {}

    def put(key, pic):
        out[key] = (at.add(pic), pic.width / pic.height)

    for s in ("Silicon", "Graphics"):
        put(s.lower(), name(s))
    for s in ("STORE", "DEGAUSS"):
        put(s, art.text(s, "Nimbus Sans", 44, INK, 2))
    for s in (*SIGNS, "minus", "plus"):
        put(s, sign(s))
    at.im.save(f"{a}/mon_sgi21_decals.png")
    sh = art.Atlas(2048, 256, (60, 60, 62, 255))
    for key, pic in (("grid", grid()), ("13w3", onyx_art.w3())):
        out[key] = (sh.add(pic.convert("RGBA")), pic.width / pic.height)
    out["patch"] = {}
    for key, col in PATCH.items():
        q = sh.add(art.Image.new("RGBA", (10, 10), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][key] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/mon_sgi21_print.png")
    sgi_art.specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)], [(255, 255, 255), (250, 250, 240)], seed=9)
    return out
