"""Artwork of the CM-2, all drawn here: the smoked glass before the lamps, plain colours, perforated sheet, letters of the control panel."""

import math
import os

import art
from art import Image, ImageDraw
from machines import cm2_layout as lay

FONTS = os.environ.get("HQ_FONTS", "")
DOOR = "#1f1b1b"  # smoked doors; the same colour stands in the material and in the sheet before the lamps
# colour, roughness, metalness
FLAT = {
    "cm2_black": ("#19181a", 0.5, 0.0), "cm2_void": ("#08080a", 0.9, 0.0), "cm2_fin": ("#2d2a30", 0.42, 0.25), "cm2_edge": ("#514d57", 0.4, 0.3), "cm2_cell": ("#29282b", 0.45, 0.2),
    "cm2_rim": ("#3b3a3d", 0.34, 0.55), "cm2_steel": ("#b4b3ae", 0.3, 0.85), "cm2_plate": ("#201f21", 0.55, 0.0), "cm2_tile": ("#262527", 0.75, 0.0),
    "cm2_knob": ("#141315", 0.4, 0.0), "cm2_button": ("#101011", 0.3, 0.0), "cm2_lens": ("#4a0d0e", 0.3, 0.0),
}  # fmt: skip
MARGIN = 26.0  # of the sheet round a block of lamps, mm


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", round(px))


def block_size():
    return 8 * lay.SLOT + 2 * MARGIN, lay.ROWS * lay.STEP + 2 * MARGIN


def smoke(k=4):
    """The door before one block of 8 x 32 lamps: clear at each lamp, a soft halo round it, the door's own colour elsewhere, nothing at the edge."""
    import numpy as np

    w, h = block_size()
    x = (np.arange(round(w * k)) + 0.5) / k - MARGIN
    y = (np.arange(round(h * k)) + 0.5) / k - MARGIN
    x, y = np.meshgrid(x, y)
    cx = (np.clip(np.floor(x / lay.SLOT), 0, 7) + 0.5) * lay.SLOT
    cy = (np.clip(np.floor(y / lay.STEP), 0, lay.ROWS - 1) + 0.5) * lay.STEP
    r = np.hypot(x - cx, y - cy)
    a = np.interp(r, (0, 2.4, 3.1, 4.6, 7.0, 10.5), (0, 0.03, 0.42, 0.68, 0.86, 0.98))
    edge = np.minimum(np.minimum(x + MARGIN, w - MARGIN - x), np.minimum(y + MARGIN, h - MARGIN - y))
    a = a * np.clip((edge - 0.5) / 8, 0, 1)
    out = np.zeros((*a.shape, 4), np.uint8)
    out[..., :3] = rgb(DOOR)
    out[..., 3] = np.round(a * 255)
    return Image.fromarray(out)


def perforated(w=100, h=108, k=2.5, pitch=6.0):
    """Black sheet with round holes in staggered rows."""
    ss = 3
    q = k * ss
    im = Image.new("RGB", (round(w * q), round(h * q)), (31, 30, 32))
    d = ImageDraw.Draw(im)
    row = pitch * math.sqrt(3) / 2
    for j in range(round(h / row) + 1):
        for i in range(-1, round(w / pitch) + 1):
            x, y = (i + 0.5 * (j % 2) + 0.25) * pitch, (j + 0.5) * row
            d.ellipse(((x - 1.9) * q, (y - 1.9) * q, (x + 1.9) * q, (y + 1.9) * q), fill=(7, 7, 8))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def letter(s, k=12):
    im = Image.new("RGB", (round(5 * k), round(5.5 * k)), rgb(FLAT["cm2_tile"][0]))
    ImageDraw.Draw(im).text(
        (2.5 * k, 2.6 * k), s, font=font("EBGaramond.ttf", 5.6 * k), fill=(214, 213, 208), anchor="mm"
    )
    return im


def stop(k=10):
    """Face of the STOP button. The two small lines over and under the word cannot be read in any picture: they are bars here."""
    s = round(29 * k)
    im = Image.new("RGB", (s, s), rgb(FLAT["cm2_button"][0]))
    d = ImageDraw.Draw(im)
    for y in (7.3, 20.7):
        d.rectangle((6.5 * k, (y - 0.9) * k, 22.5 * k, (y + 0.9) * k), fill=(150, 149, 145))
    d.text(
        (14.5 * k, 14 * k), "STOP", font=font("FiraSansCondensed-Medium.ttf", 7.6 * k), fill=(196, 62, 40), anchor="mm"
    )
    return im


def sheet(a, name, flat, pics, size):
    """Plain colours and pictures in one atlas, with its roughness and metalness: {"flat": uv, "xt": rectangles}."""
    colour, shine = (art.Atlas(*size, (30, 30, 32, 255), 6) for _ in range(2))
    out = {"flat": {}, "xt": {}}
    for n, (im, rough, metal) in pics.items():
        out["xt"][n] = colour.add(im.convert("RGBA"))
        shine.add(Image.new("RGBA", im.size, (255, round(rough * 255), round(metal * 255), 255)))
    for n, (c, rough, metal) in flat.items():
        r = colour.add(Image.new("RGBA", (24, 24), (*rgb(c), 255)))
        shine.add(Image.new("RGBA", (24, 24), (255, round(rough * 255), round(metal * 255), 255)))
        out["flat"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    colour.im.convert("RGB").save(f"{a}/{name}.png")
    shine.im.convert("RGB").save(f"{a}/{name}_shine.png")
    return out


def artwork(a):
    im = smoke()
    im.save(f"{a}/cm2_smoke.png")
    pics = {"perf": (perforated(), 0.5, 0.0), "stop": (stop(), 0.35, 0.0)}
    pics |= {n: (letter(s), 0.75, 0.0) for n, s in (("alpha", "α"), ("beta", "β"), ("gamma", "γ"), ("delta", "δ"))}
    return {"print": sheet(a, "cm2_print", FLAT, pics, (1024, 512))}
