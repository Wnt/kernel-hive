"""IBM 3036 Console, the operator's place of the IBM 3033 (1977). A companion of cpu_ibm3033.

Front: the operator's side of the L. The desk is turned by 45 degrees, so that a visitor in front (-Y) stands behind the operator's chair, in the
open corner between the two arms: display A with its keyboard is on the right arm (frame 11), display B on the left arm (frame 12), the control
panel with the System/370 bar in the middle, facing the visitor. The closed corner of the L points to the rear, where the doors of the logic gates
are. Origin on the floor under the middle of the whole outline, millimetres.

Two screens: `screen` is display A with the operator frame, `screen_b` display B with the system activity frame. The kit knows one lit picture, so
the second is a control node, as on the Nokia 9300; its picture coordinates are in TEXCOORD_2, where those of `screen` are in TEXCOORD_0.
By hand: door_indicator, flap_panel, door_front, door_a to door_d. Sources and measures: desk_ibm3036.sources.md.
"""

import os

import geo
import pipeline as pl
from machines import desk_ibm3036_art as pic
from machines import desk_ibm3036_case as case
from machines import desk_ibm3036_chair as chair
from machines import desk_ibm3036_display as display
from machines import desk_ibm3036_gates as gates
from machines import desk_ibm3036_layout as lay
from machines import desk_ibm3036_panel as panel
from machines import ibm7094_kit as kit
from machines import paint


def art(a):
    from machines import desk_ibm3036_inart

    return pic.artwork(a) | desk_ibm3036_inart.sheet(a)


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, "desk_ibm3036")
    m["screen"] = pl.material("screen", "#141a17", 0.12)
    m["screen_b"] = pl.material("screen_second", "#141a17", 0.12)
    m["tube"] = pl.material("tube", "#1d2521", 0.13)
    m["bell"] = m["black"]
    m["ground"] = pl.material("desk_ibm3036_ground", pic.FLAT["char"][0], 0.5)
    return m


def tag(parts):
    for name, obs in parts.items():
        for o in obs:
            o["part"] = name
    return [o for obs in parts.values() for o in obs]


def put(obs, place=((0, 0, 0), 0.0)):
    """From a unit's own frame over the plan to the model."""
    for o in obs:
        geo.move(o, rot=(0, 0, place[1]))
        geo.move(o, place[0])
        geo.move(o, rot=(0, 0, lay.TURN))
        geo.move(o, lay.SHIFT)
    return obs


def about(name):
    if name == "screen_b":
        return {}
    if name.startswith("lamp_check"):
        return {"on": "#ff4a2e"}
    if name in ("flap_panel", "door_indicator") or name.startswith("lamp"):
        return panel.about(name)
    return case.about(name)


def inner(a, arts, cards):
    """Gates, drives and the fixed things behind the doors, by part, in the plan's frame."""
    art, mat = arts["in"], kit.print_material(a, "desk_ibm3036_in")
    out = {f"gate_{n}": gates.gate(art, mat, n, cards) for n in "abc"}
    out["inner_fixed"] = gates.fixed(art, mat)
    for n in "ab":
        out |= {f"drive_{n}_{p}": obs for p, obs in gates.drive(art, mat, n).items()}
    return out


def pieces(a, arts, cards=False):
    """({group: objects}, picture of display A, materials), every object with its part's name in o["part"]."""
    m = materials(a)
    desk = case.tops(m) + case.panels(m) + case.frames(m, arts) + case.feet(m, arts)
    for n, obs in case.doors(m, arts).items():
        desk += [kit.mark(o, f"door_{n}") for o in obs]
    desk += tag(inner(a, arts, cards)) + tag({"chair": chair.chair(m, arts)})
    side = {
        "housing": panel.housing(m, arts), "sign": panel.sign(m, arts), "panel_inside": panel.inside(m, arts),
        "panel_door": [kit.mark(o, "door_indicator") for o in panel.door(m, arts)],
        "panel_flap": [o if o.get("control") else kit.mark(o, "flap_panel") for o in panel.flap(m, arts)],
    }  # fmt: skip
    one, glass = display.unit(m, arts, "a")
    two, _ = display.unit(m, arts, "b")
    groups = {
        "desk": put(desk),
        "panel": put(tag(side), lay.PANEL),
        "display_a": put(tag(one), lay.DISPLAY_A),
        "display_b": put(tag(two), lay.DISPLAY_B),
    }
    put([glass], lay.DISPLAY_A)
    for obs in groups.values():
        kit.swatch(obs, arts["shut"], m)
    return groups, glass, m


def build(a, arts):
    groups, glass, m = pieces(a, arts)
    return {
        "groups": groups, "controls": kit.gather(groups, about), "glass": glass, "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"desk": (2048, 2048), "panel": (1024, 1024), "display_a": (1024, 1024), "display_b": (1024, 1024)}, "under": 70,
    }  # fmt: skip


def far_look(mat):
    """For the colour bake of the far version: polished metal, which would turn out white, as the grey it looks from afar, and the
    activity frame as paint on display B."""
    nt = mat.node_tree
    p = nt.nodes["Principled BSDF"]
    base, metal = p.inputs["Base Color"], p.inputs["Metallic"]
    if "screen_second" in mat.name:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = geo.bpy.data.images.load(
            os.path.join(os.path.dirname(__file__), "desk_ibm3036_activity.webp"), check_existing=True
        )
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "art"
        gain = nt.nodes.new("ShaderNodeMix")
        gain.data_type, gain.blend_type, gain.clamp_result = "RGBA", "MULTIPLY", True
        gain.inputs["Factor"].default_value = 1
        gain.inputs["B"].default_value = (2.2, 2.2, 2.2, 1)  # it is lit by the room there, not by itself
        nt.links.new(uv.outputs[0], t.inputs[0])
        nt.links.new(t.outputs[0], gain.inputs["A"])
        nt.links.new(gain.outputs["Result"], base)
        return
    if not metal.links and metal.default_value < 0.05:
        return
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    if metal.links:
        nt.links.new(metal.links[0].from_socket, mix.inputs["Factor"])
    else:
        mix.inputs["Factor"].default_value = metal.default_value
    mix.inputs["A"].default_value = base.default_value
    if base.links:
        nt.links.new(base.links[0].from_socket, mix.inputs["A"])
    mix.inputs["B"].default_value = (0.36, 0.37, 0.38, 1)
    nt.links.new(mix.outputs["Result"], base)


def far(m):
    from machines import desk_ibm3036_far

    for mat in list(geo.bpy.data.materials):
        if mat.use_nodes and "Principled BSDF" in mat.node_tree.nodes:
            far_look(mat)
    kit.dull("")
    return desk_ibm3036_far.far(m["ground"], put)


def open_kit(a, arts):
    from machines import desk_ibm3036_open

    return desk_ibm3036_open.kit(a, arts, pieces(a, arts, True))
