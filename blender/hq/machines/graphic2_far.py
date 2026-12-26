"""Far version of the GRAPHIC-2 console."""

import geo
from machines import graphic2_desk as desk
from machines import graphic2_layout as lay
from machines.pdp7_front import slab


def solids(mat):
    X, x, y = lay.W / 2, lay.HX - lay.SIDE, lay.FACE
    out = []
    for s in (-1, 1):
        a, b = sorted((s * X, s * x))
        out.append(slab("side", a, b, lay.MID, 62, lay.SKIRT, lay.H - 8, mat))
        out.append(slab("rear", *sorted((s * X, s * 1.5)), 90, lay.D, lay.SKIRT, lay.H - 8, mat))
        for cy in (125, 563):
            out.append(slab("caster", s * 160 - 16, s * 160 + 16, cy - 5, cy + 49, 0, lay.SKIRT, mat))
        out.append(slab("pad", s * 190 - 20, s * 190 + 20, lay.MID + 26, lay.MID + 66, 0, lay.SKIRT, mat))
    out.append(slab("back", -X, X, 62, 90, lay.SKIRT, lay.H - 8, mat))
    out.append(slab("roof", -X, X, lay.MID, lay.D, lay.H - 8, lay.H, mat))
    out.append(slab("upper", -x, x, y, 62, lay.STRIP1, lay.H - 8, mat))
    out.append(slab("strip", -x, x, y - 2, 62, lay.RECESS1, lay.STRIP1, mat))
    out.append(slab("lower", -x, x, y, 62, lay.KICK0, lay.LOW1, mat))
    out.append(slab("apron", -x, x, y, 62, lay.LOW1, lay.TABLE - 2, mat))
    w = lay.TW / 2
    out.append(slab("table", -w, w, lay.T0, lay.T0 + lay.TD, lay.TABLE - lay.THICK, lay.TABLE, mat))
    w, h, t = lay.PLATE
    ob = slab("plate", -w / 2, w / 2, 0, t, -h / 2, h / 2, mat)
    geo.cut(ob, [geo.cylinder("hole", lay.TUBE + 3.5, -10, t + 10, "y", None, (0, 0), 40)])
    rim = geo.loft(
        "rim", [desk.circle(lay.TUBE + 3.5, t - 1, 40), desk.circle(lay.TUBE + 3.5, 30, 40)], mat, False, False
    )
    kx, kz = lay.KNOB
    knob = geo.cylinder("knob", 13, -31, 0, "y", mat, (kx, kz), 10)
    out += desk.on_plate([ob, rim, knob])
    for b in (lay.KEYS, lay.BOX):
        y, z = b["y"], lay.TABLE
        prof = [(y, z), (y + b["d"], z), (y + b["d"], z + b["rear"]), (y, z + b["front"])]
        out.append(geo.prism("case", prof, "x", b["x"] - b["w"] / 2, b["x"] + b["w"] / 2, mat))
    b = lay.KEYS
    q = (b["d"] - lay.KH) / 2
    out += desk.on_slope(b, [slab("caps", -lay.KW / 2 + 2, lay.KW / 2 - 2, q, q + lay.KH, 0, 10, mat)])
    b = lay.BOX
    for i in range(8):
        c, r = (i - 3.5) * lay.PITCH, lay.BUTTON / 2
        out += desk.on_slope(b, [slab("button", c - r, c + r, b["d"] / 2 + 7 - r, b["d"] / 2 + 7 + r, 0, 7, mat)])
    p = lay.PEN
    out.append(
        slab("holder", p["x"] - 21, p["x"] + 21, p["y"] + 14, p["y"] + p["d"] - 14, lay.TABLE, lay.TABLE + 5, mat)
    )
    out.append(geo.cylinder("pen", 7.4, p["y"] + 10, p["y"] + p["d"], "y", mat, (p["x"], lay.TABLE + 23), 8))
    return out
