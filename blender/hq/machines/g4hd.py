"""Apple Power Mac G4 (FW 800), M8570, dual 1.42 GHz (January 2003), with the 23-inch Cinema HD Display M8536 in clear acrylic, the black
Apple Pro Keyboard and Apple Pro Mouse, for the station macosx. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it opens (one step, no tools):
  1 panel_door   pull the ring latch at the top of the right-hand side; the side turns down about its lower edge by 90
                 degrees and lies flat on the desk. It carries the silver side panel, the ports and the slots.
Display, keyboard and mouse are closed units. How the tower comes apart further: g4hd_open.py."""

try:
    import bpy
except ImportError:  # the pictures are drawn outside Blender
    bpy = None

import commodore as cbm
import geo
import pipeline as pl

from machines import apple_pro_input as pro
from machines import cinema23_display as cd
from machines import g4hd_art as drawn
from machines import g4hd_cables as leads
from machines import g4hd_case as case
from machines import g4hd_live as live
from machines import merge, paint, place

UNIT = (276.0, 70.0, 0.0)
MON = (-190.0, -70.0, 0.0)
KEYS = (-190.0, -262.0, 0.0)
MOUSE = (112.0, -280.0, 0.0)


def art(a):
    return drawn.artwork(a, cd.outline())


def materials(a):
    m = {
        "shell": pl.material("shell", "#abb1b3", 0.42, 0.1, normal=0.05, grain=a),
        "rear": pl.material("rear", "#979ea0", 0.5, normal=0.05, grain=a),
        "silver": pl.material("silver", "#ccd2d9", 0.2, 0.1),
        "steel": pl.material("steel", "#c0c4c6", 0.32, 0.85),
        "mirror": pl.material("mirror", "#c9c7c1", 0.05, 1.0),
        "duct": pl.material("duct", "#d3d6d8", 0.3, 0.55),
        "gloss": pl.material("gloss", "#101116", 0.1),
        "sheet": pl.material("sheet", "#ffffff", 0.4, tex=f"{a}/g4hd_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.3, tex=f"{a}/g4hd_decals.png", blend=True),
        "clear": pro.clear_material(a),
        "hclear": pro.clear_material(a, far=(0.66, 0.68, 0.7), name="hclear"),
        "mclear": pro.clear_material(a, far=(0.03, 0.03, 0.035), name="mclear"),
        "prokey": pro.key_material(a),
        "screen": pl.material("screen", "#15171a", 0.55),
    }
    for n, c in (drawn.SWATCH | pro.SWATCH | cd.ca.SWATCH).items():
        m[n] = pl.material(n, c, 0.4)
    m["ring"] = m["hclear"]  # the pull ring of the latch is clear
    m["bright"] = m["steel"]
    m["print"] = m["sheet"]
    return m | cd.materials(a)


def far_solids(m):
    k = m["shell"]
    # the colour bake turns metal into plain paint: from afar the mirror shows the dark room it stands in
    for q in bpy.data.materials:
        if "mirror" in q.name.split(".") and q.use_nodes:
            paint_in = q.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            for ln in list(paint_in.links):
                q.node_tree.links.remove(ln)
            paint_in.default_value = (0.03, 0.028, 0.026, 1)
    ob = place(case.far(m), UNIT) + place(cd.far(m, k), MON)
    kb = [geo.hull("f", [(-226, -61, 1), (226, -61, 1), (226, 61, 1), (-226, 61, 1)], [(-224, -59, 23), (224, -59, 23), (224, 59, 25), (-224, 59, 25)], k),
          geo.box("f", (362, 24, 13), (0, 71, 2), k, 0)]  # fmt: skip
    ob += place(kb, KEYS)
    lv = [(0.86, 1), (1.0, 8), (0.94, 20), (0.7, 29), (0.35, 33)]
    return ob + place([geo.loft("f", [pro._oval(pro.MW * r, pro.ML * r, z, 12) for r, z in lv], k)], MOUSE)


def far_clear(m, arts):
    x = {**m, "c23clear": m["c23clear"].copy()}  # the bake turns the machine's own clear material into paint
    x["c23clear"].name = "farclear"
    return [cd.geo.join(place(cd.far_clear(x, arts), MON), "farglass")]


def build(a, arts):
    m = materials(a)
    body, door = case.tower(m, arts)
    screen, glass = cd.display(m, arts)
    keys, rat = pro.keyboard(m, arts, True), pro.mouse(m, arts)
    cords = leads.cables(m, UNIT, MON, KEYS, MOUSE)
    for group in (body, door, screen, keys, rat, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    merge(cords, [(m["steel"], m["sheet"])])
    place([*body, *door], UNIT)
    place([*screen, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE)
    # the clear tray goes with the caps, whose shade map is projected from above: see g4.py
    caps = [o for o in keys if o.name.startswith(("caps", "k_clear", "k_lamp"))]
    keys = [o for o in keys if o not in caps]
    ux, uy = UNIT[:2]
    return {
        "controls": live.controls(body, caps, screen, UNIT),
        "groups": {"system": body, "monitor": screen, "keyboard": keys, "caps": caps, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["shell"]), "far": lambda: far_solids(m), "far_extra": lambda: far_clear(m, arts), "noao": ("cables",), "under": 40,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("prokey",)},
        "panels": {"panel_door": {"of": "system", "parts": door, "pivot": (ux + 88, uy, 36), "axis": (0, 1, 0), "deg": 90, "order": 1}},
        "bays": {"system": ((ux - 84, uy - 150, 58), (ux + 76, uy + 148, 358))},
    }  # fmt: skip


from machines.g4hd_open import open_art, open_kit  # noqa: E402, F401
