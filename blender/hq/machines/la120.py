"""DEC LA120 DECwriter III: the printing terminal that stands by a VAX-11/780 as its console.

Companion model ("part": true). Metric frame: origin on the floor in the middle of the footprint, front -Y.
Everything but the floor pads is built in the housing's own frame (z = 0 its bottom edge) and lifted by `UP`.

How it would come apart, in this order: the clear cover hinges up on its two tabs; the lid with its hood lifts off (up 150 mm);
the housing shell lifts off with the keyboard panel in it (up 200 mm); the rear door comes away backwards after two quarter-turn
screws. No bays are declared: the works under the lid are modelled only as far as they show through the cover.
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import la120_art as la
from machines import la120_case as case
from machines import la120_keys as keyb
from machines import la120_mech as mech
from machines import la120_stand as stand
from machines import paint, place

try:
    import bmesh
    import bpy
except ImportError:  # the art stage runs outside Blender
    bmesh = bpy = None

UP = -stand.FLOOR


def art(a):
    return la.artwork(a)


def materials(a):
    g = {"grain": a}
    tex = f"{a}/la120_decals.png"
    m = {
        "case": pl.material("case", "#d3cebd", 0.56, normal=0.7, **g),
        "panel": pl.material("panel", "#26272a", 0.62, normal=0.5, **g),
        "stand": pl.material("stand", "#1f2022", 0.5, normal=0.5, **g),
        "steel": pl.material("steel", "#bdbab0", 0.34, 0.9),
        "gold": pl.material("gold", "#a89a62", 0.38, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=tex, blend=True),
        "flat": pl.material("flat", "#ffffff", 0.45, tex=tex),
        "clear": pl.material("clear", "#ffffff", 0.07, tex=f"{a}/la120_clear.png", blend=True),
        "paper": pl.material("paper", "#ffffff", 0.85, tex=f"{a}/la120_paper.png"),
        "key": pl.material("key", "#ffffff", 0.24, tex=f"{a}/la120_keys.png"),
    }
    for n in la.SWATCH:
        m[n] = pl.material(n, "#808080")
    return m


def without_cover(ob):
    """The far version keeps the clear cover as a part of its own, so its bake must not see this one."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = {i for i, x in enumerate(ob.data.materials) if "clear" in x.name}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gone], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def build(a, arts):
    m = materials(a)
    shell, plate = case.housing(m)
    upper = [shell, plate, *case.hood(m), *case.knob(m), *case.lever(m), *case.cover(m), *mech.works(m), *mech.web(m)]
    keys = [*keyb.keys(m, arts), *keyb.panel(m, arts)]
    low = [stand.pan(m), *stand.leg(m, -1), *stand.leg(m, 1), *stand.housing(m, arts), *mech.pile(m, stand.FLOOR)]
    cables = stand.cords(m)
    groups = {"terminal": upper, "keyboard": keys, "stand": low, "cables": cables}
    for parts in groups.values():
        swatch(parts, arts["swatch"], m["flat"])
        place(parts, (0, 0, UP))

    def far():
        without_cover(bpy.data.objects["terminal"])
        up = [*case.far_top(m), *keyb.far(m), *mech.web(m, 2, 4 * la.INCH), *stand.far(m)]
        up.append(geo.box("f", (la.PAPER_W, 279.4, 58), (la.PAPER_X, 69, stand.FLOOR), m["case"], 0))
        up.append(geo.box("f", (440, 100, 2), (0, 10, 60), m["case"], 0))
        return place(up, (0, 0, UP))

    def far_extra():
        ob = geo.join(place(case.cover_skin(m, "far_cover", 0.2), (0, 0, UP)), "cover")
        return [ob]

    return {
        "groups": groups,
        "controls": keyb.controls(upper, keys),
        "ground": paint(m["case"]), "far": far, "far_extra": far_extra, "far_size": 2048, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "stand": (1024, 1024), "cables": (256, 256)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.la120_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
