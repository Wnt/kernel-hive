"""GRAPHIC-2 (Bell Telephone Laboratories, about 1967 to 1969): the display console on the PDP-7 on which Space Travel and the first Unix were
written. The display processor, the keyboard and the lit push buttons were Bell Labs' own; the picture tube stood in DEC's slave
display Type 343, slightly changed, which is modelled here after the display bay of DEC's Type 340. Origin on the floor in the middle of the
bay, y = 0 where the outer bays of the PDP-7 have their front; front -Y. Sizes and estimates: graphic2.sources.md.

How it opens: panel_rear_l, _r swing out; panel_end_left, _right move sideways; panel_upper, panel_lower, panel_kick come forward.
The version that comes apart: graphic2_open.py.
"""

import commodore as cbm
import pipeline as pl
from machines import graphic2_art as print_art
from machines import graphic2_cabinet as cabinet
from machines import graphic2_desk as desk
from machines import graphic2_far as distant
from machines import graphic2_inside as inside
from machines import graphic2_open as opened
from machines import paint

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "blue": pl.material("p7_blue", "#4e6f83", 0.5, normal=0.5, grain=a),
        "print": pl.material(
            "g2_print", "#ffffff", 0.45, tex=f"{a}/graphic2_print.png", shine=f"{a}/graphic2_shine.png"
        ),
        "caps": pl.material("g2_caps", "#ffffff", 0.45, tex=f"{a}/graphic2_keys.png"),
        "screen": pl.material("screen", "#59645a", 0.12),
        "tube": pl.material("g2_tube", "#59645a", 0.12),
    }
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def open_art(a):
    return {"inside": inside.artwork(a)}


def open_kit(a, arts):
    return opened.open_kit(a, arts, build)


def build(a, arts, units=None):
    """`units`, a dict, gets the objects of the things on the table by name: for the version that comes apart."""
    m = materials(a)
    fixed = cabinet.frame(m)
    panels = cabinet.doors(m) | cabinet.panels(m, arts)
    front, screen = desk.plate(m)
    front += desk.strip(m, arts)
    buttons, controls = desk.lamps(m, arts)
    own = {
        "table": cabinet.table(m),
        "keyboard": desk.typing(m, arts),
        "button_box": buttons,
        "light_pen": desk.pen(m, units is None),
        "leads": desk.leads(m),
    }
    if units is not None:
        units |= own
    top = [ob for obs in own.values() for ob in obs]
    for obs in (fixed, front, top, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
    return {
        "controls": controls,
        "groups": {"cabinet": fixed, "front": front, "desk": top},
        "panels": panels,
        "bays": {"bay": ((-220, 80, 90), (220, 620, 1690))},
        "glass": screen,
        "ground": paint(m["blue"]),
        "far": lambda: far(m),
        "far_size": 2048,
        "ao_size": {"cabinet": (2048, 2048), "front": (1024, 1024), "desk": (2048, 2048)},
    }


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("g2_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return distant.solids(m["blue"])
