"""Atari TT030 with the 19 inch monochrome monitor TTM194, its own keyboard and Atari's mouse. The computer is the later build
with the processor on the main board. Every size and its source is in tt030.sources.md.

The set stands as in Atari's own brochure: monitor on the computer, keyboard in front, mouse at the keyboard's right side.
Case: tt030_case.py, connectors and drive front: tt030_ports.py, monitor: tt030_monitor.py, keyboard: tt030_keys.py,
leads: tt030_desk.py, printed and moulded marks: tt030_art.py.

How the case opens (service manual, section 4):
  1. panel_hdcover, the narrow lid with the hard disk on it, lifts off.
  2. panel_top, the top cover in one piece with the disk drive on it, lifts off.
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import atarist_desk as stdesk
from machines import atarist_keys as stkeys
from machines import paint, place
from machines import tt030_art as prints
from machines import tt030_case as case
from machines import tt030_desk as desk
from machines import tt030_keys as keys
from machines import tt030_monitor as ttm
from machines import tt030_ports as ports

try:
    import bpy
except ImportError:
    bpy = None

AT_PC, AT_KEYS, AT_MOUSE, MOUSE_TURN = (0, -130, 0), (0, -352, 0), (352, -286, 0), 14.0
AT_MON = (0, AT_PC[1] + 15, case.LID_Z)


def art(a):
    return prints.artwork(a, stkeys.key_list(), stkeys.top_size)


def materials(a):
    g = {"grain": a}
    atlas = f"{a}/tt030_prints.png"
    m = {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()}
    m |= {
        "case": pl.material("case", "#c5c2b7", 0.6, normal=0.26, **g),
        "base": pl.material("base", "#c3c0b5", 0.62, normal=0.24, **g),
        "cab": pl.material("cab", "#bfbbae", 0.58, normal=0.24, **g),
        "mouse": pl.material("mouse", "#c2beb0", 0.56, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/tt030_keys.png", grain=a, normal=0.1),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "galv": pl.material("galv", "#a9b0b4", 0.45, 0.7),
        "sheet": pl.material("sheet", "#b3bec3", 0.42, 0.55),
        "screen": pl.material("screen", "#262825", 0.12),
        "tube": pl.material("tube", "#262825", 0.12),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=atlas, blend=True),
        "prints": pl.material("prints", "#ffffff", 0.5, tex=atlas),
        "badge": pl.material("badge", "#ffffff", 0.34, 0.3, tex=atlas),
    }
    # the desk would shade the underside to black: these copies take no baked shadow
    for n in ("base", "prints", "mouse"):
        m["under_" + n] = m[n].copy()
        m["under_" + n].name = "under_" + n
        m["under_" + n]["noao"] = True
    return m


def lighten_below(obs, m):
    """Faces that look down at the desk take the copies without baked shadow."""
    for ob in obs:
        me = ob.data
        for i in range(len(me.materials)):
            low = m.get("under_" + me.materials[i].name)
            if low is None:
                continue
            me.materials.append(low)
            for p in me.polygons:
                if p.material_index == i and p.center.z < 12 and p.normal.z < -0.25:
                    p.material_index = len(me.materials) - 1


def parts(m, arts):
    top = [
        *case.top(m),
        case.rear_cuts(case.rear_top(m)),
        *ports.drive(m),
        *ports.lamps(m, None, ("power", "fd0")),
        *ports.badge(m, arts),
    ]
    cover = case.lid_shell("cover", *case.LIDS[1], m)
    geo.cut(cover, [case.front_hole(case.slant(*case.LAMPS["hd"], d=0.25))])
    cover = [cover, *ports.lamps(m, None, ("hd",))]
    below = [case.base(m), *case.feet(m), *ports.under(m, arts)]
    pc = [
        *below,
        case.rear_panel(m),
        *case.port_panel(m),
        case.seam(m),
        *ports.rear(m, arts),
        *ports.switch(m),
        *ports.left(m, arts),
        *ports.fills(m),
    ]
    return top, cover, pc, below


def build(a, arts):
    m = materials(a)
    top, cover, pc, below = parts(m, arts)
    kb = [*keys.case(m, arts), *keys.plate(m), keys.caps(m, arts), *keys.fkeys(m, arts)]
    mon, glass = ttm.monitor(m, arts)
    mouse = stdesk.mouse(m, arts)
    for obs, at, turn in (
        (top, AT_PC, 0),
        (cover, AT_PC, 0),
        (pc, AT_PC, 0),
        (kb, AT_KEYS, 0),
        (mon, AT_MON, 0),
        ([glass], AT_MON, 0),
        (mouse, AT_MOUSE, MOUSE_TURN),
    ):
        place(obs, at, turn)
    leads = desk.cables(m, arts, {"pc": AT_PC, "mon": AT_MON, "keys": AT_KEYS, "mouse": (*AT_MOUSE[:2], MOUSE_TURN)})
    for obs in (top, cover, pc, kb, mon, mouse, leads):
        swatch(obs, arts["swatch"], m["prints"])
    lighten_below([*below, *mouse], m)

    def far():
        for name, lines, at in (("monitor", ttm.far_lines, AT_MON), ("mouse", stdesk.far_lines, AT_MOUSE)):
            swatch(obs := place(lines(m), at, MOUSE_TURN if name == "mouse" else 0), arts["swatch"], m["prints"])
            whole = bpy.data.objects[name]
            whole.parent = None  # back to millimetres; the near version is written already
            bpy.context.view_layer.update()
            geo.join([whole, *obs], name)
        return [
            *place(case.far(m), AT_PC),
            *place(keys.far(m), AT_KEYS),
            *place(ttm.far(m), AT_MON),
            *place(stdesk.far_mouse(m), AT_MOUSE, MOUSE_TURN),
        ]

    x, y = AT_PC[:2]
    return {
        "controls": ports.controls(top, cover, pc, mon, AT_PC, AT_MON, ttm.LED),
        "groups": {"computer": pc, "keys": kb, "monitor": mon, "mouse": mouse, "cables": leads},
        "glass": glass, "ground": paint(m["case"]), "far": far, "far_size": 2048, "noao": ("cables",),
        "ao_size": {"keys": (2048, 1024), "computer": (2048, 2048), "monitor": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_hdcover": {"of": "computer", "parts": cover, "pivot": (x + 145, y + 262, 60), "move": (0, 0, 330), "order": 1},
            "panel_top": {"of": "computer", "parts": top, "pivot": (x, y + 282, 40), "move": (0, 0, 190), "order": 2},
        },
        "bays": {"computer": ((x - 216, y + 38, 6.5), (x + 218, y + 262, 30))},
    }  # fmt: skip


from machines.tt030_open import open_art, open_kit  # noqa: E402,F401
