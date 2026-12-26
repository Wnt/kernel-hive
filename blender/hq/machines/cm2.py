"""Thinking Machines Connection Machine CM-2 (1987) of 65 536 processors: eight black cubes in four towers, red lamps behind smoked doors.
Origin on the floor in the middle, the front (the side with the control panel) -Y. Sizes and sources: cm2.sources.md. There is no
screen: the machine was run from a front end computer.

How it opens: the eight doors with lamps slide outwards on telescopic slides (a photo shows one); the plain side covers and the
gratings on the tops come straight off (ESTIMATE). The lamps are described in cm2_lamps.py."""

import commodore as cbm
import pipeline as pl
from machines import cm2_art as prints
from machines import cm2_far as distant
from machines import cm2_lamps as lamps
from machines import cm2_layout as lay
from machines import cm2_panel as panel
from machines import cm2_shape as shape
from machines import paint

try:
    import bpy
    from mathutils import Matrix
except ImportError:
    bpy = Matrix = None


def art(a):
    return prints.artwork(a)


def materials(a):
    m = {
        "door": pl.material("cm2_door", prints.DOOR, 0.32),
        "cover": pl.material("cm2_cover", "#252222", 0.42, normal=0.18, grain=a),
        "clear": pl.material("cm2_clear", "#ffffff", 0.32, tex=f"{a}/cm2_smoke.png", blend=True),
        "print": pl.material("cm2_print", "#ffffff", 0.5, tex=f"{a}/cm2_print.png", shine=f"{a}/cm2_print_shine.png"),
    }
    m["door"]["noao"] = 1  # like the glass before the lamps, which must not stand out from it
    for n, (c, rough, _) in prints.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def build(a, arts):
    m = materials(a)
    uv, rects = arts["print"]["flat"], arts["print"]["xt"]
    case, fins, tops, panels = [], [], [], {}
    for t in lay.TOWERS:
        sx, sy = t
        word = ("front" if sy < 0 else "rear") + ("_left" if sx < 0 else "_right")
        for cube, level in enumerate(("lower", "upper")):
            z = sum(lay.CUBES[cube]) / 2
            case += shape.frame(m, t, cube)
            panels[f"panel_door_{word}_{level}"] = {
                "of": "case",
                "parts": [shape.door(m, t, cube)],
                "pivot": (sx * 385, sy * lay.FACE, z),
                "move": (sx * 560, 0, 0),
                "order": 1,
            }
            panels[f"panel_cover_{word}_{level}"] = {
                "of": "case",
                "parts": [shape.cover(m, t, cube)],
                "pivot": (sx * lay.SIDE, sy * 375, z),
                "move": (sx * 200, 0, 0),
                "order": 2,
            }
        panels[f"panel_top_{word}"] = {
            "of": "tops",
            "parts": shape.grating(m, t),
            "pivot": (sx * 385, sy * 375, lay.H),
            "move": (0, 0, 180),
            "order": 1,
        }
        case += shape.base(m, t, rects["perf"])
        fins += shape.band(m, t, rects["perf"])
    w, h, mid = lay.CONTROL
    gaps = ((2, mid - h / 2, mid + h / 2), (1, lay.STOP[2] - lay.STOP[1] / 2, lay.STOP[2] + lay.STOP[1] / 2))
    fins += shape.channel_fins(m, -1, gaps) + shape.channel_fins(m, 1) + shape.cross(m)
    for s in (-1, 1):
        case += shape.cap(m, s) + shape.flank(m, s)
    desk, lenses = panel.control(m, rects)
    desk += panel.stop(m, rects)
    for obs in (case, fins, desk, [*lenses.values()], *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, uv, m["print"])
    leds = {n: ob for side in (-1, 1) for n, ob in lamps.cells(m, side).items()}
    clear = lamps.glass(m)
    clear.hide_render = True  # must not hide the doors in the bakes
    return {
        "groups": {"case": case, "fins": fins, "tops": tops, "panel": [*desk, *lenses.values(), *leds.values()]},
        "noao": ("tops", "panel"), "glass": clear, "panels": panels, "controls": lamps.controls(leds, lenses),
        "bays": {"case": ((140, -640, 960), (560, -260, 1540))},
        "ground": paint(m["cm2_black"]), "far": lambda: far(m), "far_size": 2048, "ao_size": {"case": (2048, 2048), "fins": (2048, 2048)},
    }  # fmt: skip


def open_art(a):
    from machines import cm2_inside_art

    return cm2_inside_art.artwork(a)


def open_kit(a, arts):
    """The version that comes apart: cm2_open.py."""
    from machines import cm2_open

    return cm2_open.build(a, arts, materials(a))


def far(m):
    """The far version is baked from the near one, which is written already and may change here: the metal of the printed sheet would bake
    black; the seams between the LEDs would show; the cells of the gratings are finer than the far picture, so a plain veil hides them.
    The glass before the lamps goes into the far file as well and would show as dull patches: it is put inside the machine."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("cm2_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    leds = [o for o in bpy.data.objects if o.name.startswith("lamp_leds_")]
    for o in leds:
        o.data.clear_geometry()
    for v in bpy.data.objects["clear"].data.vertices:
        v.co.y *= 0.8
    veil = shape.veil(m)
    veil.data.transform(Matrix.Translation(-leds[0].location))
    leds[0].data = veil.data
    bpy.data.objects.remove(veil)
    return distant.solids(m["door"])
