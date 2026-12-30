"""Symbolics 3600, the Lisp machine of 1983: the tall processor cabinet. Its console stands on a table beside it and is a unit of its own
(set_symbolics3600/model.py), as the maker allowed the two to be 15 metres apart.

Frame: origin on the floor under the middle, front -Y, millimetres. Size 610 x 1676 x 864 mm MEASURED (Symbolics' brochure of July 1983).
Front SCALED from a square photo of a real machine, rear I/O panel from another, the inside from a photo with its door open; the rest of the
rear and all depths inside are ESTIMATES. Sources: sources.md.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint
from machines.symbolics3600 import art as print_art
from machines.symbolics3600 import case
from machines.symbolics3600 import front
from machines.symbolics3600 import inside
from machines.symbolics3600 import layout as lay
from machines.symbolics3600 import rear
from machines.shared.ibm_live import gather, tag

ABOUT = {
    "lamp_run": {"on": "#38e08c"},
    "lamp_fault": {"on": "#ff3a2c"},
    "lamp_power": {"on": "#4dff6a"},
    "lamp_mains": {"on": "#ff9a4a"},
    # last: panels.apart lifts it by 1 m times its place here for the shade, and at 1 m it would hang before the top
    "door_front": {"name": "Front door", "open": {"axis": (0, 0, 1), "deg": -112, "time": 1.3}},
}


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#b5b4a4", 0.5, grain=a, normal=0.75),
        "zinc": pl.material("zinc", "#c3c6c6", 0.42, 0.35),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
        "gold": pl.material("gold", "#b99a52", 0.35, 0.7),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/sy_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sy_decals.png", blend=True),
    }
    m |= {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}
    m["dark"] = pl.material("dark", print_art.SWATCH["cap"], 0.5)
    return m


def parts(m, arts):
    """The closed machine by what comes off together: {name: objects}, the colours not yet merged."""
    return {
        "door": case.front_door(m, arts), "grille": case.grille(m, arts), "door_rear": case.rear_door(m), "left": case.side_cover(m, -1), "right": case.side_cover(m, 1), "top": case.top(m) + front.name(m, arts),
        "panel": front.panel(m, arts), "io": rear.panel(m, arts), "frame": inside.frame(m) + inside.slides(m) + case.plinth(m),
        "hinges": case.hinge(m, lay.HINGE, 170, 1440, -1) + case.hinge(m, lay.REAR_HINGE, 480, 1440, 1),
    }  # fmt: skip


def far_solids(m):
    p, k = m["paint"], m["black"]
    w, f, b = lay.W, lay.FRONT, lay.BACK
    out = [
        geo.box("f", (2 * w, b - f, lay.DOOR - lay.SILL), (0, 0, lay.SILL), p, 0),
        geo.box("f", (2 * w - 6, b - f - 6, 5.4), (0, 0, lay.DOOR - 0.2), k, 0),
    ]
    pts = geo.rrect(2 * w, lay.H - lay.CROWN, (0.5, 30, 30, 0.5), 3, 0, (lay.H + lay.CROWN) / 2)
    out.append(geo.prism("f", pts, "y", f, b, p))
    out.append(geo.box("f", (2 * lay.BODY, lay.Y1 - lay.Y0, 64), (0, 0, lay.PLINTH), p, 0))
    out += [
        geo.cylinder("f", 32, x - 12, x + 12, "x", k, (y, 32), 10)
        for x in (-229, 229)
        for y in (lay.Y0 + 55, lay.Y1 - 35)
    ]
    return out


def build(a, arts):
    m = materials(a)
    p = parts(m, arts)
    p["door"] = tag("door_front", *p["door"], *p["grille"])
    seen = inside.front_view(m, arts)
    groups = {
        "case": p["left"] + p["right"] + p["top"] + p["panel"] + p["io"],
        "doors": p["door"] + p["hinges"] + p["door_rear"],
        "inside": p["frame"] + seen,
    }
    for group in groups.values():
        cbm.swatch(group, arts["swatch"], m["print"])
    x, y = lay.HINGE
    return {
        "groups": groups,
        "controls": gather(groups, ABOUT, {"door_front": (x, y, (lay.SILL + lay.DOOR) / 2)}),
        "ground": paint(m["black"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"case": (2048, 2048), "doors": (2048, 2048), "inside": (2048, 2048)},
    }  # fmt: skip


def open_art(a):
    from machines.symbolics3600 import inart as symbolics3600_inart

    return symbolics3600_inart.artwork(a)


def open_kit(a, arts):
    from machines.symbolics3600 import open as symbolics3600_open

    return symbolics3600_open.open_kit(a, arts)
