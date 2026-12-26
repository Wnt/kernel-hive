"""Drawn faces for the electronics under the display table of the PDP-1, on one sheet with the flat colours. Nothing is cut from a photo.
The mounting panels are those of the main frame: pdp1_inside_art.py. Sources: pdp1.sources.md, "Inside"."""

import math

import inside_art as ia
from machines import pdp1_inside_art as pa
from machines import pdp1_module_art as ma
from machines.pdp1_art import font

SIZE = (2048, 2048)


def supply(k=4):
    """Lower right part of a supply's plate, 150 x 30 mm: the maker's two lines, as the photo of the table's rear shows them."""
    im, d = pa.new(150, 30, k, pa.PLATE)
    d.text(
        (146 * k, 12 * k),
        "DIGITAL EQUIPMENT CORPORATION",
        font=font("Barlow-Medium.ttf", 7.4 * k),
        fill=pa.INK,
        anchor="rm",
    )
    d.text(
        (146 * k, 20.5 * k), "MAYNARD, MASSACHUSETTS", font=font("Barlow-Medium.ttf", 4.2 * k), fill=pa.INK, anchor="rm"
    )
    return im


def controls(k=4):
    """Pale control plate of the lowest supply, 388 x 70 mm: two bars, scale of the overload dial, window. Words that cannot be read are strokes."""
    im, d = pa.new(388, 70, k, pa.FLAT["frame"][0])
    pale, ink = (222, 220, 210), (44, 48, 52)
    d.rounded_rectangle((0, 0, 388 * k - 1, 70 * k - 1), 14 * k, fill=pale)
    for y, x in ((10.2, 375), (57.8, 382)):
        d.rounded_rectangle((14 * k, (y - 2.6) * k, x * k, (y + 2.6) * k), 2.6 * k, fill=ink)
    d.text((345 * k, 10.2 * k), "OVERLOAD ADJUST", font=font("BarlowSemi-Medium.ttf", 5.2 * k), fill=pale, anchor="mm")
    for x, y, w in ((229, 10.2, 8), (239, 57.8, 7), (373, 57.8, 7)):
        d.line(((x - w / 2) * k, y * k, (x + w / 2) * k, y * k), fill=pale, width=round(1.6 * k))
    small = font("BarlowSemi-Medium.ttf", 4.2 * k)
    for i in range(41):
        t = math.radians(-130 + 6.5 * i)
        far = 16 if i % 4 == 0 else 14
        a, b = ((346 + r * math.sin(t)) * k for r in (11, far)), ((34 - r * math.cos(t)) * k for r in (11, far))
        (xa, xb), (ya, yb) = a, b
        d.line((xa, ya, xb, yb), fill=ink, width=2)
        if i % 4 == 0:
            d.text(((346 + 19.6 * math.sin(t)) * k, (34 - 19 * math.cos(t)) * k), str(i // 4 * 10), font=small, fill=ink, anchor="mm")
    d.rectangle((261 * k, 21 * k, 297 * k, 50 * k), fill=(104, 108, 110))
    d.rectangle((266 * k, 25 * k, 292 * k, 46 * k), fill=(126, 34, 28))
    for x in (270, 275, 280, 286):
        d.line((x * k, 29 * k, x * k, 37 * k), fill=(214, 180, 164), width=round(1.4 * k))
    return im


def artwork(a):
    f = pa.FLAT
    w, y, b, k = (f[n][0] for n in ("white", "wireyellow", "wireblue", "wireblack"))
    pics = [
        *(("web_" + n, pa.web(n, q, 3.4)) for n, q in (("mixed", 11), ("horiz", 12))),
        ("strip", pa.strip(f["strip"][0])), ("stripbrown", pa.strip(f["stripbrown"][0])), ("rail", pa.rail()), ("flange", pa.flange()),
        *(("t_" + n, pa.tag(n)) for n in ("1A", "1B", "1C", "S1", "S2")), ("e_blank", ma.edge("blank")), ("supply", supply()), ("controls", controls()),
        ("tw_bw", pa.twist(w, k)), ("tw_wy", pa.twist(w, y)), ("bu_w", pa.bunch((w, w, (204, 198, 180)))), ("bu_mix", pa.bunch((w, y, w, b, w), seed=3)),
    ]  # fmt: skip
    uv, rects = ia.pack(pics, f"{a}/pdp1_display_in.png", SIZE, {n: c for n, (c, _, _) in f.items()})
    return {"dis_uv": uv, "dis": rects}
