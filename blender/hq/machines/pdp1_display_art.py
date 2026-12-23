"""Drawn faces for the electronics under the display table of the PDP-1, on one sheet with the flat colours. Nothing is cut from a photo.
The mounting panels are those of the main frame: pdp1_inside_art.py. Sources: pdp1.sources.md, "Inside"."""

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


def artwork(a):
    f = pa.FLAT
    w, y, b, k = (f[n][0] for n in ("white", "wireyellow", "wireblue", "wireblack"))
    pics = [
        *(("web_" + n, pa.web(n, q, 3.4)) for n, q in (("mixed", 11), ("horiz", 12))),
        ("strip", pa.strip(f["strip"][0])), ("stripbrown", pa.strip(f["stripbrown"][0])), ("rail", pa.rail()), ("flange", pa.flange()),
        *(("t_" + n, pa.tag(n)) for n in ("1A", "1B", "1C", "S1", "S2")), ("e_blank", ma.edge("blank")), ("supply", supply()),
        ("tw_bw", pa.twist(w, k)), ("tw_wy", pa.twist(w, y)), ("bu_w", pa.bunch((w, w, (204, 198, 180)))), ("bu_mix", pa.bunch((w, y, w, b, w), seed=3)),
    ]  # fmt: skip
    uv, rects = ia.pack(pics, f"{a}/pdp1_display_in.png", SIZE, {n: c for n, (c, _, _) in f.items()})
    return {"dis_uv": uv, "dis": rects}
