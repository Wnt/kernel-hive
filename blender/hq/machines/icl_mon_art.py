"""Printed matter of the ICL Alfaskop display, drawn after one photo of its front (icl_mon.sources.md)."""

import math

import art

from machines.icl_art import atlas, cross, logo

INK = (226, 227, 230)
TEAL = (53, 154, 164)
PAINT = {
    "dark": "#121318",
    "void": "#07070a",
    "teal": "#359aa4",
    "wheel": "#62b6ba",
    "patch": "#20243a",
    "lens": "#30332f",
    "rubber": "#141416",
    "cord": "#1b1c20",
    "steel": "#8c8e90",
}


def alfaskop():
    """The product name in a narrow bold italic serif; a Times stands in for the lettering."""
    return art.text("Alfaskop", "Times New Roman:bold:italic", 220, INK, 8, 0.8)


def sign(kind, px=240):
    """Contrast: a half-filled ring. Brightness: a ring with eight rays."""
    ss = 3
    n = px * ss
    im = art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(im)
    c = n / 2
    if kind == "contrast":
        r = n * 0.42
        d.ellipse((c - r, c - r, c + r, c + r), fill=255)
        q = r - n * 0.09
        d.pieslice((c - q, c - q, c + q, c + q), 90, 270, fill=0)
    else:
        r = n * 0.2
        d.ellipse((c - r, c - r, c + r, c + r), outline=255, width=round(n * 0.08))
        for i in range(8):
            a = math.pi / 4 * i
            d.line(
                [(c + n * q * math.cos(a), c + n * q * math.sin(a)) for q in (0.29, 0.46)],
                fill=255,
                width=round(n * 0.08),
            )
    out = art.Image.new("RGBA", im.size, (*INK, 0))
    out.putalpha(im)
    return out.resize((px, px), art.Image.LANCZOS)


def wedge(px=300):
    """Turquoise triangle under a wheel: upright on its right side."""
    im = art.Image.new("RGBA", (px * 2, px * 2), (*TEAL, 0))
    art.ImageDraw.Draw(im).polygon([(4, 4), (px * 2 - 4, 4), (px * 2 - 4, px * 2 - 4)], fill=(*TEAL, 255))
    return im.resize((px, px), art.Image.LANCZOS)


def mains(px=160):
    """Sign pressed into the power button: a ring with a bar, tone on tone."""
    ss = 3
    n, ink = px * ss, (52, 140, 147)
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((n * 0.08, n * 0.08, n * 0.92, n * 0.92), outline=(*ink, 255), width=round(n * 0.07))
    d.line((n / 2, n * 0.28, n / 2, n * 0.72), fill=(*ink, 255), width=round(n * 0.07))
    return im.resize((px, px), art.Image.LANCZOS)


def artwork(a):
    pics = {
        "name": alfaskop(),
        "mark": logo(330),
        "contrast": sign("contrast"),
        "bright": sign("bright"),
        "wedge": wedge(),
        "mains": mains(),
        "cross": cross(),
    }
    decals, _ = atlas(a, "icl_mon_decals", pics, {}, (2048, 1024), False)
    _, patch = atlas(a, "icl_mon_plates", {}, PAINT, (256, 256), True)
    return decals | {"swatch": patch}
