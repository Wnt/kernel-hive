"""Olivetti ELEA 9003 (1959, design Ettore Sottsass) after the machine in the school at Bibbiena: the console with its desk keyboard,
the teleprinter on its stand, one cabinet of the central unit behind the console, one tape unit and the cable duct between them.
Origin on the floor in the middle of the exhibit, front -Y. Sizes and sources: elea9003.sources.md. There is no screen.

The version that comes apart: elea9003_open.py. The panels below are only for `--case` (the wings of the cabinet are seen open in
photographs; the other ways are ESTIMATES):
1. panel_face: the framed field of 40 x 31 tiles turns up on its upper edge; panel_caps_face, its round caps, goes with it.
2. panel_keys: the tray of the desk keyboard turns up on its rear edge; panel_caps_keys goes with it.
3. panel_lower: the light sheet under the desk comes 150 mm forward.
4. panel_wing_left, panel_wing_right: the thick wings turn out on the rear corners of the core.
5. panel_tape_door: the glazed door of the tape unit turns on its left side (its pane stays, it is part of the common glass).
Console body, core of the cabinet and tape unit are empty behind them.
"""

import commodore as cbm
import pipeline as pl
from machines import elea9003_art as print_art
from machines import elea9003_cabinet as cabinet
from machines import elea9003_console as console
from machines import elea9003_far as distant
from machines import elea9003_layout as lay
from machines import elea9003_tape as tape
from machines import elea9003_typewriter as typewriter
from machines import paint, place

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def open_art(a):
    from machines import elea9003_inside_art

    return elea9003_inside_art.artwork(a)


def open_kit(a, arts):
    from machines import elea9003_open

    return elea9003_open.open_kit(a, arts, build)


def materials(a, panel="elea9003_panel"):
    m = {
        "print": pl.material("el_print", "#ffffff", 0.45, tex=f"{a}/elea9003_print.png", shine=f"{a}/elea9003_shine.png"),
        "panel": pl.material("el_panel", "#ffffff", 0.55, tex=f"{a}/{panel}.png"),
        "glow": pl.material("el_lit", "#ffffff", 0.4, tex=f"{a}/{panel}.png"),
        "alu": pl.material("el_alu", "#ffffff", 0.45, tex=f"{a}/elea9003_alu.png", shine=f"{a}/elea9003_alu_shine.png"),
    }
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    nt = m["glow"].node_tree
    p = nt.nodes["Principled BSDF"]
    sheet = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(sheet.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.6
    clear = pl.material("el_clear", "#9aa6a4", 0.06)
    clear.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.12
    clear.blend_method = "BLEND"
    m["clear"] = clear
    return m


def shifted(p):
    return tuple(a + b for a, b in zip(p, lay.SHIFT, strict=True))


def build(a, arts, panel="elea9003_panel"):
    m = materials(a, panel)
    con = console.hood(m) + [console.small_badge(m, arts)] + console.body(m, arts)
    cab = cabinet.core(m, arts) + cabinet.duct(m, arts)
    unit = tape.placed(tape.case(m, arts) + tape.controls(m, arts) + tape.deck(m, arts))
    typ = typewriter.placed(typewriter.stand(m) + typewriter.shell(m, arts) + typewriter.key_board(m, arts) + typewriter.carriage(m) + typewriter.paper(m) + typewriter.punch(m))
    typ += typewriter.lead(m)
    w = tape.G
    rear = lay.on_desk(0, lay.KB[0])
    face = {"pivot": (0, 0, lay.DOOR[2]), "axis": (1, 0, 0), "deg": -82, "order": 1}
    tray = {"pivot": rear, "axis": (1, 0, 0), "deg": -68, "order": 2}
    panels = {
        "panel_face": {"of": "console", "parts": console.door(m, arts), **face},
        "panel_caps_face": {"of": "caps", "parts": [console.panel_caps(m, arts)], **face},
        "panel_keys": {"of": "console", "parts": console.desk_keys(m, arts), **tray},
        "panel_caps_keys": {"of": "caps", "parts": [console.desk_caps(m, arts)], **tray},
        "panel_lower": {"of": "console", "parts": console.lower(m), "pivot": (0, 210, 540), "move": (0, -150, 0), "order": 1},
        "panel_tape_door": {"of": "tape", "parts": tape.placed(tape.glazed_door(m)), "pivot": tape.at(-w, tape.F, 1100), "axis": (0, 0, 1), "deg": -105, "order": 1},
    }
    for s, name in ((-1, "left"), (1, "right")):
        parts = cabinet.wing(m, arts, s, s < 0)
        panels[f"panel_wing_{name}"] = {"of": "cabinet", "parts": parts, "pivot": (s * (cabinet.CORE + 1), cabinet.Y1, 900), "axis": (0, 0, 1), "deg": s * 75, "order": 1}
    glass = tape.placed([tape.pane(m["clear"])])[0]
    glass.name = "clear"
    glass.hide_render = True  # must neither shade nor hide what lies behind it in the bakes
    for obs in (con, cab, unit, typ, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
        place(obs, lay.SHIFT)
    place([glass], lay.SHIFT)
    for p in panels.values():
        p["pivot"] = shifted(p["pivot"])
    k = cabinet.CORE - 40
    x, y = lay.TAPE["at"]
    bays = {
        "console": ((-440, 235, 270), (440, 550, 1560)), "core": ((-k, cabinet.Y0 + 50, 270), (k, cabinet.Y1 - 50, 1570)),
        "tape": ((x - 320, y - 240, 235), (x + 230, y + 240, 1500)),
    }  # fmt: skip
    return {
        "groups": {"console": con, "caps": [], "typewriter": typ, "tape": unit, "cabinet": cab}, "noao": ("caps",), "glass": glass, "panels": panels,
        "bays": {n: (shifted(lo), shifted(hi)) for n, (lo, hi) in bays.items()},
        "ground": paint(m["el_black"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"console": (2048, 2048), "typewriter": (1024, 1024), "tape": (1024, 1024), "cabinet": (2048, 2048)},
    }  # fmt: skip


def far(m):
    """The metal of the printed sheets would bake black, so their metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith(("el_print", "el_alu")):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return place(distant.solids(m["el_black"]), lay.SHIFT)
