"""Thinking Machines CM-5 (1991) of three cabinets: device cabinet, network cabinet, device cabinet, each a step behind the last, with the
lamp panels on their right ends. Origin on the floor in the middle of the outline, front (the smooth side) -Y.
Sizes and sources: cm5.sources.md. There is no screen: the machine was run from Sun workstations over a network.

What opens on the closed model: `door_power_0` .. `_2`, the louvred doors over the power supplies at the rear."""

import commodore as cbm
import geo
import pipeline as pl
from machines import cm5_art as prints
from machines import cm5_far as distant
from machines import cm5_lamps as lamps
from machines import cm5_layout as lay
from machines import cm5_power as power
from machines import cm5_shape as shape
from machines import paint, place

try:
    import bpy
except ImportError:
    bpy = None

DOORS = ("left device cabinet", "network cabinet", "right device cabinet")


def art(a):
    return prints.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("cm_paint", "#383836", 0.42, grain=a, normal=0.3),
        "louvre": pl.material("cm_louvre", "#2b2b2a", 0.45),
        "dark": pl.material("cm_body", "#121213", 0.7),
        "void": pl.material("cm_void", "#0a0a0b", 0.85),
        "lens": pl.material("cm_lens", "#2a0c0c", 0.35),
        "clear": pl.material("cm_clear", "#ffffff", 0.16, tex=f"{a}/cm5_mask.png", blend=True),
        "print": pl.material("cm_print", "#ffffff", 0.5, tex=f"{a}/cm5_print.png", shine=f"{a}/cm5_print_shine.png"),
    }
    for n, (c, rough, _) in prints.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def build(a, arts):
    m = materials(a)
    smooth, louvres, bays, controls = [], [], [], {}
    for i in range(lay.COUNT):
        at = lay.origin(i)
        smooth += place(shape.covers(m, i), at)
        louvres += place([o for obs in shape.rear_louvres(m, i).values() for o in obs], at)
        bays += place(power.bay(m, arts["print"]), at)
        leaf = place(shape.door(m), at)
        louvres += leaf
        controls[f"door_power_{i}"] = {
            "of": "louvres", "parts": leaf, "at": (at[0], at[1] + lay.DOOR[1], 1000), "name": f"Louvred door of the {DOORS[i]}",
            "open": {"axis": (0, 0, 1), "deg": 90, "time": 1.2},
        }  # fmt: skip
    cbm.swatch(bays, arts["print"]["flat"], m["print"])
    leds, lit = lamps.build(m, range(lay.COUNT))
    clear = geo.join([o for i in range(lay.COUNT) for o in lamps.sheets(m["clear"], arts["mask"], i)], "clear")
    return {
        "groups": {"cabinets": smooth, "louvres": louvres, "power": bays, "leds": leds}, "noao": ("louvres", "leds", "power"),
        "glass": clear, "controls": controls | lit, "ground": paint(m["paint"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"cabinets": (2048, 2048)},
    }  # fmt: skip


def open_art(a):
    from machines import cm5_inart

    return {"inside": cm5_inart.artwork(a)}


def open_kit(a, arts):
    """The version that comes apart: cm5_open.py."""
    from machines import cm5_open

    return cm5_open.build(a, arts, materials(a))


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("cm_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return distant.solids(m["void"])
