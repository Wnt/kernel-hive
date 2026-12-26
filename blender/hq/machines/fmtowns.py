"""Fujitsu FM TOWNS Model 2F desk set of 1989 for the station fmtowns: tower, 14 inch Trinitron display, keyboard FMT-KB105,
mouse FMT-MO103 and their cables. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the tower opens, in this order:
  1 panel_side_left    push the two latches down, the cover swings off to its side
  2 panel_screw_cover  the small hatch on the top lifts off its screw
  3 panel_front_upper  the moulding round the drives comes off forwards
  4 panel_top          the top cover with its handle lifts off
  5 panel_side_right   the speaker side comes off
  6 panel_front_lower  the CD front comes off forwards
"""

import commodore as cbm
import pipeline as pl

from machines import fmtowns_art as print_art
from machines import fmtowns_cables as cords
from machines import fmtowns_input as inp
from machines import fmtowns_live as live
from machines import fmtowns_monitor as mon
from machines import fmtowns_rear as rear
from machines import fmtowns_tower as tw
from machines import paint, place

TOWER = (189.0, -70.0, 2.8)  # on the right of the display, 15 mm from it, as in the photos of sets
MON = (-84.0, -60.0, mon.LIFT)
KEYS = (-20.0, -160.0, 0.0)
MOUSE = (304.0, -235.0, 0.0)


def art(a):
    return print_art.artwork(a, inp.KEYLIST, inp.top)


def materials(a):
    g = {"grain": a}
    m = {
        "body": pl.material("body", "#606267", 0.6, normal=0.14, **g),
        "kbd": pl.material("kbd", "#5f5f5e", 0.62, normal=0.14, **g),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/fmt_prints.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/fmt_prints.png"),
        "gloss": pl.material("gloss", "#ffffff", 0.22, tex=f"{a}/fmt_prints.png"),
        "steel": pl.material("steel", "#b9b7b0", 0.34, 0.9),
        "smoke": pl.material("smoke", "#ffffff", 0.06, tex=f"{a}/fmt_prints.png", blend=True),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/fmt_keys.png"),
        "screen": pl.material("screen", "#22262a", 0.1),
        "tube": pl.material("tube", "#22262a", 0.1),
    }
    for n, c in print_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.55)
    for n, c in print_art.GLOSSY.items():
        m[n] = pl.material(n, c, 0.25)
    m["print"], m["cable"], m["gold"] = m["plate"], m["black"], m["brass"]
    return m


def ready_for_far(m):
    """near.glb is written by now: from here on its groups are only what the far bake looks at. The ring needs a
    black ground and the CD door a joint that shows."""
    import bmesh
    import bpy

    extra = place(tw.far_backing(m), TOWER)
    me = bpy.data.objects["system"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    me.materials.append(m["black"])
    for ob in extra:
        ob.data.polygons.foreach_set("material_index", [len(me.materials) - 1] * len(ob.data.polygons))
        bm.from_mesh(ob.data)
        bpy.data.objects.remove(ob)
    bm.to_mesh(me)
    bm.free()


def far_solids(m):
    ready_for_far(m)
    out = place(tw.far(m), TOWER) + place(mon.far(m), MON) + place(inp.far(m), KEYS) + place(inp.mouse_far(m), MOUSE, inp.MOUSE_TURN)
    return out


def build(a, arts):
    m = materials(a)
    t = tw.tower(m, arts)
    t["rear"] += rear.rear(m, arts, t["rear"][0])
    system = t["bottom"] + t["rear"] + t["inner"]
    monitor, glass = mon.monitor(m, arts)
    keys, mouse = inp.keyboard(m, arts), inp.mouse(m, arts)
    place([p for parts in t.values() for p in parts], TOWER)
    place([*monitor, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, inp.MOUSE_TURN)
    cables = cords.cables(m, arts, TOWER, MON, KEYS, MOUSE)
    dull = {n: arts["swatch"][n] for n in print_art.SWATCH}
    shiny = {n: arts["swatch"][n] for n in print_art.GLOSSY}
    for group in (*t.values(), monitor, keys, mouse, cables):
        cbm.swatch(group, dull, m["plate"])
        cbm.swatch(group, shiny, m["gloss"])
    x, y, z = TOWER
    door = lambda parts, pivot, move, order: {"of": "system", "parts": parts, "pivot": (x + pivot[0], y + pivot[1], z + pivot[2]), "move": move, "order": order}  # noqa: E731
    controls = live.controls(t, monitor, TOWER)
    return {
        "groups": {"system": system, "monitor": monitor, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass, "ground": paint(m["body"]), "far": lambda: far_solids(m), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (1024, 1024), "keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_side_left": door(t["left"], (-72, 203, 24), (-260, 0, 0), 1),
            "panel_screw_cover": door(t["hatch"], (0, 38, 323), (0, 0, 160), 2),
            "panel_front_upper": door(t["front_up"], (0, 0, 297), (0, -300, 0), 3),
            "panel_top": door(t["top"], (0, 203, 323), (0, 0, 260), 4),
            "panel_side_right": door(t["right"], (72, 203, 24), (0, 0, 380), 5),
            "panel_front_lower": door(t["front_low"], (0, 0, 24), (0, -300, 0), 6),
        },
        "controls": controls,
        "bays": {"system": ((x - 66, y + 60, z + 24), (x + 66, y + 366, z + 290))},
    }  # fmt: skip


from machines.fmtowns_open import open_art, open_kit  # noqa: E402,F401
