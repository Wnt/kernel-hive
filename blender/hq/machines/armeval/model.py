"""Acorn ARM Evaluation System for the station armeval: a BBC Micro Model B as on bbcmicro (bbc/model.py) with the ARM second processor
in its own box at its right side, joined by the Tube cable. The box is in box.py, its inside in open.py,
sizes and sources in sources.md.

Two units open: `armeval`, the box, and `bbc`, the computer, whose open file is the same as bbcmicro's."""

import geo
import pipeline as pl
from commodore import paint as paint_faces
from commodore import swatch
from machines.armeval import art as prints
from machines.armeval import box
from machines import place
from machines.bbc import cub as bbc_cub, model as bbc

AT = (322.5, bbc.AT_PC[1], bbc.AT_PC[2])
TUBE_X = 162.7 + bbc.AT_PC[0] - AT[0]  # the BBC Micro's Tube header, seen from the box
ZB = 9.6


def art(a):
    return bbc.art(a) | prints.artwork(a)


def materials(a):
    m = bbc.materials(a)
    m["armprint"] = pl.material("armprint", "#ffffff", 0.42, tex=f"{a}/arm_print.png")
    return m


def outside(m, arts):
    """The closed box by real part."""
    low = box.base(m)
    return {
        "lid": box.lid(m, arts),
        "base": [*low, *box.rear(m, arts, low[0])],
        "screws": box.screws(m),
        "tray": box.psu_tray(m, arts),
        "cable": box.tube_cable(m, arts, TUBE_X),
        "end": box.plug_end(m, arts, box.CX, 113.5, ZB),
    }


def colours(parts, m, arts):
    uv = arts["swatch"]
    swatch(parts, {n: uv[n] for n in bbc.GLOSS}, m["gloss"])
    swatch(parts, {n: v for n, v in uv.items() if n not in bbc.GLOSS}, m["prints"])


def underside(m, parts):
    """No baked shadow on what one sees with the box turned over."""
    for ob in parts:
        if ob.name.split(".")[0] in ("abase", "abase_rim"):
            paint_faces(ob, m["under_case"], lambda f: f.center.z < AT[2] + 5 and f.normal.z < -0.25)


def cord(m):
    """White mains cord with its plug, along the floor behind the desk's edge."""
    x, y, z = AT[0] + box.GLAND[0], AT[1] + box.Y1 + 2.6, AT[2] + box.GLAND[1]
    path = [(x, y - 3, z), (x, y + 8, z), (x + 1, y + 24, z - 8), (x + 2, y + 46, 9), (x - 6, y + 100, 3.6), (x - 26, y + 220, 3.6), (x - 30, y + 330, 3.8), (x - 24, y + 400, 8)]
    return [geo.tube("cordarm", path, 3.4, m["cord"], 10, 5), *bbc_cub.mains_plug(m, (x - 20.4, y + 431, 0), 0)]


def build(a, arts):
    m = materials(a)
    keep = bbc.materials
    bbc.materials = lambda _: m  # both boxes and the monitor share these
    try:
        kit = bbc.build(a, arts)
    finally:
        bbc.materials = keep
    s = outside(m, arts)
    dark = [geo.box("fill_armeval", (196, 220, 24), (0, 215, 24), m["void"], 0), geo.box("fill_armslots", (140, 3, 5), (0, 337, 58), m["void"], 0), geo.box("fill_armvents", (96, 3, 18), (-43, 328, 4), m["void"], 0),
            geo.box("fill_armfront", (196, 76, 1.2), (0, 54, 8), m["void"], 0), geo.box("fill_armgap", (100, 12, 1.2), (-43, 101, 11), m["void"], 0)]  # fmt: skip
    parts = [p for n in s for p in s[n]] + dark
    lead = cord(m)
    place(parts, AT)
    colours(parts, m, arts)
    colours(lead, m, arts)
    underside(m, parts)
    kit["groups"]["armbox"] = parts
    kit["groups"]["cables"] += lead
    kit["ao_size"]["armbox"] = (1024, 1024)
    alone = kit["far"]
    kit["far"] = lambda: [*alone(), *place(box.far(m), AT)]
    return kit


from machines.armeval.open import open_art, open_kit  # noqa: E402, F401
