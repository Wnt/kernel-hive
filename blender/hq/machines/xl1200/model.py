"""Symbolics XL1200, a Lisp machine of 1990 in a cabinet that stands beside the desk. Its console is a pair of units of their own
(mon_xl1200/model.py, set_xl1200/model.py).

Frame: origin on the floor under the middle, front -Y, millimetres. An owner's 64 x 24 x 81 cm, and two photos whose cameras were solved
against it; the inside is an ESTIMATE but for the main board, which follows photos. Sources: sources.md.
"""

import commodore as cbm
import pipeline as pl

from machines import paint
from machines.xl1200 import art as print_art
from machines.xl1200 import case
from machines.xl1200 import front
from machines.xl1200 import live
from machines.xl1200 import rear


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "case": pl.material("case", "#c9cac4", 0.52, grain=a, normal=0.5),
        "plate": pl.material("plate", "#f2f4f5", 0.36, 0.08),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
        "gold": pl.material("gold", "#b99a52", 0.35, 0.7),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/xl_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/xl_decals.png", blend=True),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def parts(m, arts, opened=False):
    """The closed machine by what comes off together: {name: objects}, the colours not yet merged."""
    return {
        "front": case.front(m) + front.badge(m, arts), "lid": case.lid(m), "left": case.side(m, -1), "right": case.side(m, 1), "plinth": case.plinth(m) + rear.plinth_face(m, arts),
        "switches": front.switches(m), "tape": front.tape(m), "rear": rear.sheet(m, opened), "low": rear.lower_plate(m, arts), "main": rear.main_panel(m, arts), "io": rear.io_panel(m, arts),
        "bridge": rear.bridge(m), "covers": rear.covers(m, arts), "cage": rear.cage_face(m, opened), "fill": case.lid_dark(m) + front.dark(m),
    }  # fmt: skip


def far_solids(m):
    return case.far(m) + rear.far(m) + front.far(m)


def build(a, arts):
    m = materials(a)
    p = parts(m, arts)
    groups = {
        "case": p["front"] + p["lid"] + p["left"] + p["right"] + p["plinth"] + p["switches"] + p["tape"],
        "rear": p["rear"] + p["low"] + p["main"] + p["io"] + p["bridge"] + p["covers"] + p["cage"],
        "fill": p["fill"],
    }
    for group in groups.values():
        cbm.swatch(group, arts["swatch"], m["print"])
    return {
        "groups": groups, "controls": live.controls(groups), "ground": paint(m["black"]), "far": lambda: far_solids(m), "noao": ("fill",), "far_size": 2048,
        "ao_size": {"case": (2048, 2048), "rear": (2048, 2048)},
    }  # fmt: skip


def open_art(a):
    from machines.xl1200 import inart as xl1200_inart

    return xl1200_inart.artwork(a)


def open_kit(a, arts):
    from machines.xl1200 import open as xl1200_open

    return xl1200_open.open_kit(a, arts)
