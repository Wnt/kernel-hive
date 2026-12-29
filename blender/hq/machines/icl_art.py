"""Printed matter of the ICL TeamServer Hi, drawn after the sources in icl.sources.md."""

import math

import art

WHITE, NAVY = (236, 238, 240), (24, 27, 38)
K = 26  # pixels a millimetre

# plain paints that share the picture of the prints
PAINT = {
    "dark": "#1c1d20", "void": "#08080a", "navy": "#181b26", "lampoff": "#33402f", "amberoff": "#4a3a20", "tray": "#3a3a3c", "well": "#0b0b0c",
    "wheel": "#232427", "rubber": "#1a1a1b", "slotgrey": "#77777a", "steel2": "#a9abab", "lever": "#8f8f90", "zinc": "#a4a8a6", "face": "#cfcab6",
    "bezel": "#cbc7b6", "black": "#1f2022",
}  # fmt: skip


def arc(cx, cy, r, a0, a1, n=48):
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


def logo(h, color=WHITE, slash=None):
    """The iCL mark of 1988, `h` pixels high: from the public-domain vector in Wikimedia Commons (135 x 76 units)."""
    ss = 4
    k = h * ss / 76
    size = (round(135 * k), round(76 * k))
    letters, cuts = art.Image.new("L", size, 0), art.Image.new("L", size, 0)
    d, e = art.ImageDraw.Draw(letters), art.ImageDraw.Draw(cuts)

    def poly(dr, pts, fill=255):
        dr.polygon([(x * k, y * k) for x, y in pts], fill=fill)

    # C: ring round (56.67, 38), outer radius 36, inner 20, open to the right at y 30 and 46
    cx, cy = 56.67, 38.0
    ao, ai = math.degrees(math.asin(8 / 36)), math.degrees(math.asin(8 / 20))
    poly(d, [*arc(cx, cy, 36, ao, 360 - ao), *arc(cx, cy, 20, 360 - ai, ai)])
    poly(d, [(3, 42), (3, 71), (19, 71), (19, 22)])  # stem of the i, cut off along the slashes
    poly(d, [(19, 4), (3, 4), (3, 24)])
    poly(d, [(133, 56), (110, 56), (110, 4), (94, 4), (94, 71), (121, 71)])
    for y in (4, 14):
        poly(e, [(19, y + 8), (19, y), (3, y + 20), (3, y + 28)])
    out = art.Image.new("RGBA", size, (*color, 0))
    if slash:
        out.paste(art.Image.new("RGBA", size, (*slash, 255)), (0, 0), cuts)
        out.paste(art.Image.new("RGBA", size, (*color, 255)), (0, 0), letters)
    else:
        out.putalpha(letters)  # in one colour the slashes stay dark, as on the photographed badges
    return out.resize((size[0] // ss, size[1] // ss), art.Image.LANCZOS)


def badge():
    """Dark plate, 41 x 44 mm, with the maker's mark where the photo has Fujitsu's. ESTIMATE."""
    im = art.Image.new("RGBA", (41 * K, 44 * K), (*NAVY, 255))
    pic = logo(round(15.5 * K))
    im.alpha_composite(pic, (round(6.2 * K), round(12.0 * K)))
    return im


def key_mark(kind, k=40):
    """Signs of the key switch, after ICL's own icons: off, standby, normal. 8 x 8 mm."""
    ss = 3
    n = 8 * k * ss
    im = art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(im)
    w, c, r = round(n * 0.075), n / 2, n * 0.36
    if kind == "normal":
        q = n * 0.42
        d.line(
            [(c, c - q), (c + q, c), (c, c + q), (c - q, c), (c, c - q), (c + q, c)], fill=255, width=w, joint="curve"
        )
        d.rectangle((c - w / 2, c - q * 0.45, c + w / 2, c + q * 0.45), fill=255)
    else:
        d.ellipse((c - r, c - r, c + r, c + r), outline=255, width=w)
        if kind == "standby":
            d.rectangle((c - w * 1.3, c - r - w, c + w * 1.3, c - r + w * 1.4), fill=0)
            d.rectangle((c - w / 2, c - r - w * 1.2, c + w / 2, c - r * 0.1), fill=255)
    out = art.Image.new("RGBA", im.size, (40, 42, 48, 0))
    out.putalpha(im)
    return out.resize((8 * k, 8 * k), art.Image.LANCZOS)


def cross(px=90):
    """Head of a cross-recessed screw."""
    im = art.Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    a, b, w = px * 0.12, px * 0.88, round(px * 0.17)
    d.line((px / 2, a, px / 2, b), fill=(20, 20, 22, 235), width=w)
    d.line((a, px / 2, b, px / 2), fill=(20, 20, 22, 235), width=w)
    return im


def atlas(a, name, pics, paint, size, opaque):
    """Pack `pics` {name: picture} and the patches of `paint` into one sheet: (rects with their shapes, middles of the patches)."""
    at = art.Atlas(*size, bg=(128, 128, 128, 255) if opaque else (0, 0, 0, 0), pad=6)
    out = {}
    for n, p in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(p), p.width / p.height)
    patch = {}
    for n, c in paint.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (20, 20), c))
        patch[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    (at.im.convert("RGB") if opaque else at.im).save(f"{a}/{name}.png")
    return out, patch


def artwork(a):
    prints, patch = atlas(a, "icl_prints", {"badge": badge()}, PAINT, (2048, 1400), True)
    small = {"cross": cross(), **{f"key_{k}": key_mark(k) for k in ("off", "standby", "normal")}}
    decals, _ = atlas(a, "icl_decals", small, {}, (1024, 512), False)
    return prints | decals | {"swatch": patch}
