"""Compaq AlphaServer ES40, pedestal, for the stations tru64 and w2kalpha.

Modelled alone: no document or photo shows which monitor, keyboard and mouse stood with one (es40.sources.md).
So there is no `screen` mesh and no `glass`; the 16-character display stays blank. Desk frame: origin on the floor under the middle, front -Y, millimetres.

Size 508 x 782 x 806 mm MEASURED (owner's guide, table 8-2). Front SCALED from one photo with a solved camera,
rear and chassis SCALED from line drawings, rear of the lower cabinet ESTIMATE.

How it comes apart, in this order:
  1 panel_door_upper   the upper front door, locked at the right, turns 110 degrees on its left edge. The small
                       door before controls and drives hangs on its right pillar and goes with it; by itself
                       it would turn 100 degrees on its right edge (panels cannot be nested)
  2 panel_door_lower   the lower one, likewise
  3 panel_top          slides back 60 mm and lifts 200 mm, after its two captive screws
  4 panel_right        slides back 60 mm and comes 220 mm out
  5 panel_fan_cover, 6 panel_card_cover   lift 160 mm; the fan cover first
  7 panel_pci_cover    160 mm out to the right
"""

import geo
import pipeline as pl

from machines import es40_art as print_art
from machines import es40_body as body
from machines import es40_front as front
from machines import es40_rear as rear
from machines import paint, place

AT = (0, -302, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    dec = {"tex": f"{a}/es40_decals.png", "blend": True}
    m = {
        "blue": pl.material("blue", "#5b6d7e", 0.5, normal=0.18, **g),
        "gloss": pl.material("gloss", "#1b1917", 0.1),
        "smoke": pl.material("smoke", "#ffffff", 0.08, **dec),
        "decal": pl.material("decal", "#ffffff", 0.45, **dec),
        "print": pl.material("print", "#ffffff", 0.55, tex=f"{a}/es40_prints.png"),
        "zinc": pl.material("zinc", "#c3c2ba", 0.45, 0.2),
        "plate": pl.material("plate", "#b8b4a5", 0.55),
        "steel": pl.material("steel", "#c4c4c0", 0.3, 0.9),
        "gold": pl.material("gold", "#c9a85a", 0.35, 0.8),
        "ocp": pl.material("ocp", "#5d6373", 0.62, normal=0.25, **g),
        "ocpdark": pl.material("ocpdark", "#383c49", 0.6),
        "drive": pl.material("drive", "#a9a89f", 0.6, normal=0.2, **g),
        "chrome": pl.material("chrome", "#eeeae2", 0.16, 1.0),
        "shade": pl.material("shade", "#465564", 0.6),
        "edge": pl.material("edge", "#28231e", 0.5),
        "lampoff": pl.material("lampoff", "#3b3c40", 0.25),
        "dark": pl.material("dark", "#17181a", 0.7),
        "black": pl.material("black", "#222326", 0.55),
        "void": pl.material("void", "#0a0a0b", 1.0),
        "green": pl.material("green", "#2f7a3c", 0.3),
        "amber": pl.material("amber", "#8a6526", 0.3),
        "lcd": pl.material("lcd", "#768a35", 0.25),
    }
    for k in ("ocp", "ocpdark"):  # shade baked behind the closed door would leave the panel black
        m[k]["noao"] = 1
    return m


def far_solids(m):
    for q in geo.bpy.data.materials:  # polished metal bakes as a white dot; called just before the far bake
        if "chrome" in q.name:
            q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.13, 0.14, 1)
    b = m["blue"]
    box = geo.box("f", (508, 704, 779), (0, 352, 3), b, 1.6, 1)
    return place([*front.far(b), box], AT)


def build(a, arts):
    m = materials(a)
    small, upper, lower = front.small_door(m, arts), front.upper_door(m, arts), front.lower_door(m)
    top, right = body.top_panel(m), body.right_panel(m)
    fan, card, pci = body.covers(m)
    box = body.cabinet(m) + body.screw_brackets(m) + body.chassis(m) + body.media(m) + body.cages(m) + body.perforated(m, arts)
    panel, lcd = body.ocp(m, arts)
    back = rear.rear(m, arts)
    system = box + panel + [lcd] + back
    for parts in (small, upper, lower, top, right, fan, card, pci, system):
        place(parts, AT)
    y = AT[1]
    hinge = {"axis": (0, 0, 1)}
    return {
        "groups": {"doors": [], "system": system},
        "ground": paint(m["blue"]), "far": lambda: far_solids(m), "noao": (),
        "far_size": 2048,
        "ao_size": {"doors": (2048, 2048), "system": (2048, 2048)},
        "panels": {
            "panel_door_upper": {"of": "doors", "parts": upper + small, "pivot": (-250, y - 2, 580), **hinge, "deg": -110, "order": 1},
            "panel_door_lower": {"of": "doors", "parts": lower, "pivot": (-250, y - 2, 200), **hinge, "deg": -110, "order": 2},
            "panel_top": {"of": "system", "parts": top, "pivot": (0, y + 350, 770), "move": (0, 60, 200), "order": 3},
            "panel_right": {"of": "system", "parts": right, "pivot": (254, y + 350, 560), "move": (220, 60, 0), "order": 4},
            "panel_fan_cover": {"of": "system", "parts": fan, "pivot": (-70, y + 118, 754), "move": (0, 0, 160), "order": 5},
            "panel_card_cover": {"of": "system", "parts": card, "pivot": (-70, y + 460, 754), "move": (0, 0, 160), "order": 6},
            "panel_pci_cover": {"of": "system", "parts": pci, "pivot": (224, y + 430, 550), "move": (160, 0, 0), "order": 7},
        },
        "bays": {"chassis": ((-200, y + 20, 408), (200, y + 670, 690)), "storage": ((-222, y + 60, 12), (222, y + 690, 368))},
    }  # fmt: skip
