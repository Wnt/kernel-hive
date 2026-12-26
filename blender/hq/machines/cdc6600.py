"""CONTROL DATA 6600 (Control Data Corporation, 1964): the central computer, a cross of four wings with a refrigeration unit at every
outer end, and its display console. Colours, details and console follow serial 1 in the Computer History Museum, sizes the maker's site
preparation manual of 1965: see cdc6600.sources.md. Origin on the floor in the middle of the footprint, front -Y.

One face stands without its two doors, as in the museum: the gauges and the refrigeration unit, and the wiring side of a logic chassis.
The two pictures of the console are drawn for this model (cdc6600_screen.webp, left half for the left tube).

How it opens (hinges from the swing arcs in the plan of the manual):
1. panel_narrow_<wing><face>: door of a refrigeration unit, hinged at its inner edge, handle at the wing's end.
2. panel_wide_<wing><face>: door of a logic chassis, hinged in the inner corner of the cross. Two of them share a corner, so each opens
   40 degrees here; the one that faces the console less, for it stands nearer than in a machine room.
3. panel_rear_left, _right: the two doors at the back of the console.
Closed wings are empty; the chassis and the refrigeration unit of the open face are there to be seen and stay.
"""

import commodore as cbm
import pipeline as pl
from machines import cdc6600_art as print_art
from machines import cdc6600_bay as bay
from machines import cdc6600_console as console
from machines import cdc6600_cooler as cooler
from machines import cdc6600_far as distant
from machines import cdc6600_layout as lay
from machines import cdc6600_live as live
from machines import cdc6600_wing as wing
from machines import paint

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def open_art(a):
    from machines import cdc6600_inside_art

    return cdc6600_inside_art.artwork(a)


def open_kit(a, arts):
    from machines import cdc6600_open

    return cdc6600_open.kit(a, arts)


def materials(a):
    m = {
        "grey": pl.material("cd_grey", "#626468", 0.5, grain=a, normal=0.3),
        "cream": pl.material("cd_cream", "#d6cdb6", 0.42, grain=a, normal=0.15),
        "print": pl.material("cd_print", "#ffffff", 0.45, tex=f"{a}/cdc6600_print.png", shine=f"{a}/cdc6600_shine.png"),
        "screen": pl.material("screen", "#26322a", 0.1),
        "tube": pl.material("tube", "#26322a", 0.1),
    }
    for n, (c, rough, _) in lay.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def build(a, arts, opened=False):
    """`opened`: for the version that comes apart, which makes its own chassis behind every door and has no controls."""
    m = materials(a)
    fixed, panels, wires = wing.core(m), {}, []
    for i in range(4):
        f = lay.Face(i, "A")
        fixed += f.set(wing.end(f, m) + wing.roof(f, m))
        if i == lay.LIVE[0] and not opened:
            fixed += live.bay_behind(m, arts)
        else:
            fixed += f.set([f.box("fill_wing", (40, lay.BAY), (68, lay.WING - (68 if i != lay.OPEN[0] else 458)), (80, 2000), m["cd_void"])])
        for side in "AB":
            f = lay.Face(i, side)
            if (i, side) == lay.OPEN:
                fixed += f.set(wing.frame(f, m, False) + [f.box("rail", (78, 554), (lay.FRAME, 66), (1093, 1148), m["grey"], 1.2)])
                fixed += f.set(cooler.back(f, m) + bay.gauges(f, m, arts) + bay.chassis(f, m, arts) + cooler.parts(f, m, arts))
                wires = f.set(bay.looms(f, m, arts))
                continue
            fixed += f.set(wing.frame(f, m))
            narrow, wide = wing.doors(f, m)
            near = (i, side) == lay.PLATE  # the console stands before it
            if near:
                narrow += wing.name_plate(f, m, arts)
            for name, part, s, deg in (("narrow", narrow, lay.NARROW[1], 35 if near else 100), ("wide", wide, lay.WIDE[1], 14 if near else 40)):
                panels[f"panel_{name}_{i + 1}{side}"] = {"of": "frame", "parts": f.set(part), "pivot": f.world(s, lay.DOOR_D[0], 1000), "axis": (0, 0, 1), "deg": f.k * deg, "order": 1}
    desk, caps, doors, glass = console.build(m, arts)
    panels |= doors
    for obs in (fixed, desk, caps, wires, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
    y = lay.CONSOLE_Y
    return {
        "groups": {"frame": fixed, "console": desk, "keyboard": caps, "wires": wires}, "noao": ("wires",), "glass": glass, "panels": panels, "controls": {} if opened else live.controls(fixed, panels),
        "bays": {"core": ((-200, lay.CROSS_Y - 200, 100), (200, lay.CROSS_Y + 200, 1900)), "console": ((-560, y + 720, 110), (560, y + 1130, 610))},
        "ground": paint(m["grey"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"frame": (2048, 2048), "console": (2048, 2048), "keyboard": (512, 512)},
    }  # fmt: skip


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("cd_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return distant.solids(m["grey"])
