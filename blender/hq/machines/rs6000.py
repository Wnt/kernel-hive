"""IBM RS/6000 7020-40P (1994) for the station aix432: system unit, keyboard, three-button mouse and their leads
(rs6000_input.py). Desk frame: origin at the desk-top centre, front -Y, millimetres. The monitor beside it is a
model of its own, mon_14v; its signal lead belongs to this one and ends where MONITOR puts it. There is no `glass`: this set has no picture of its own.
Its lamps and what opens on the closed machine: rs6000_live.py.

How the unit opens, in this order:
  1 panel_door     the drop-down door swings 88 degrees forward about its lower edge
  2 panel_screws   the two outer cover screws at the rear come out backwards, 40 mm
  3 panel_cover    bezel and sheet cover, one assembly, slide 460 mm forward off the drives (ESTIMATE)
The door hangs in the bezel and travels with it. The drive fronts stay on the chassis.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint, place
from machines import rs6000_art as print_art
from machines import rs6000_front as front
from machines import rs6000_input as desk
from machines import rs6000_live as live
from machines import rs6000_rear as rear

UNIT = (0, -223.5, 0)
MONITOR = ((-0.519, 0, 0.04), 0.2)  # place and turn of the 14V, as `with` in rs6000.json


def art(a):
    return print_art.artwork(a) | desk.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#c9c6bb", 0.6, normal=0.4, **g),
        "paint": pl.material("paint", "#c6c2b4", 0.52, normal=0.5, **g),
        "drive": pl.material("drive", "#c5c5bd", 0.58, normal=0.3, **g),
        "galv": pl.material("galv", "#dde2e3", 0.38, 0.35, speck=f"{a}/rs_zinc.png", grain=a, normal=0.12),
        "steelplate": pl.material("steelplate", "#b6b8b6", 0.38, 0.7),
        "steel": pl.material("steel", "#cfcfcb", 0.27, 0.92),
        "grey": pl.material("grey", "#a3a8a8", 0.55, normal=0.2, **g),
        "badge": pl.material("badge", "#2f2c2b", 0.4),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/rs_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/rs_plates.png"),
        "pit": pl.material("pit", "#0c0c0d", 1.0),
        "shadow": pl.material("shadow", "#0c0c0d", 1.0),
    }
    m["shadow"].use_backface_culling = True  # seen from the front only, see front.door
    for n, c in print_art.SWATCH.items():  # all end up in `print`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    m["black"], m["lampoff"] = m["void"], m["lamp_off"]
    return m


def seams():
    """Draw the door's seams wider on the finished machine, or the far version's small texture loses them.
    Runs after near.glb is written: `far` is the last thing build.py asks the kit for."""
    import bmesh
    import bpy

    me = bpy.data.objects["system"].data
    me.materials.append(next(x for x in bpy.data.objects[live.DOOR].data.materials if "badge" in x.name))
    dark = len(me.materials) - 1
    bm = bmesh.new()
    bm.from_mesh(me)
    y, h = UNIT[1], front.H
    for x in (front.XL, front.XR):
        a, b = x - 0.8, x + 0.8
        for q in ([(a, y - 0.4, front.SPLIT), (b, y - 0.4, front.SPLIT), (b, y - 0.4, h), (a, y - 0.4, h)],
                  [(a, y, h + 0.4), (b, y, h + 0.4), (b, y + front.SEAM, h + 0.4), (a, y + front.SEAM, h + 0.4)]):  # fmt: skip
            bm.faces.new([bm.verts.new(p) for p in q]).material_index = dark
    bm.to_mesh(me)
    bm.free()


def far_solids(m):
    seams()
    f, k = front, m["case"]
    out = [geo.box("f", (f.W, 440, f.H - 4), (0, 220, 4), k, 2, 1)]
    skirt = geo.hull("c", [(f.XL, -9, -1), (f.XR, -9, -1), (f.XR, 0.3, -1), (f.XL, 0.3, -1)],
                     [(f.XL, -9, f.SPLIT), (f.XR, -9, f.SPLIT), (f.XR, 7, f.SPLIT), (f.XL, 7, f.SPLIT)], None)  # fmt: skip
    geo.cut(out[0], [skirt])
    x0, x1, z0, z1 = rear.WIN
    geo.cut(out[0], [f.block(x0, x1, rear.YS, 460, z0, 118)])
    out.append(geo.box("f", (452, 390, 4.2), (0, 252.4, 0), k, 0))
    return place(out, UNIT) + desk.far(k)


def build(a, arts):
    m = materials(a)
    case = front.bezel(m, arts) + front.cover(m)
    door = live.tag(live.DOOR, *front.door(m, arts))
    panel = rear.panel(m, arts)
    body = (
        rear.chassis(m)
        + front.drives(m, arts)
        + rear.supply(m, arts)
        + rear.fan(m)
        + rear.slots(m, arts)
        + rear.ports_row(m, arts)
    )
    # the two outer screws hold the cover; hexscrew returns three objects each, the panel comes first
    screws, body = [*panel[1:4], *panel[7:10]], [panel[0], *panel[4:7], *panel[10:], *body]
    body += front.lamps(m)
    for group in (case, door, screws, body):
        cbm.swatch(group, arts["swatch"], m["print"])
    place([*case, *door, *screws, *body], UNIT)
    uy = UNIT[1]
    hx, hy, hz = front.HINGE
    groups = {"system": body, **desk.everything(a, arts, UNIT, rear, MONITOR)}
    controls = live.controls(groups | {"system": [*body, *door]}, UNIT, front.HINGE, front.BACK - 0.6)
    return {
        "groups": groups, "controls": controls, "ground": paint(m["case"]), "far": lambda: far_solids(m),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_door": {"of": "system", "parts": door, "pivot": (hx, uy + hy, hz), "axis": (1, 0, 0), "deg": 88, "move": (0, -460, 0), "order": 1},
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, uy + rear.Y, 113), "move": (0, 40, 0), "order": 2},
            "panel_cover": {"of": "system", "parts": case, "pivot": (0, uy, 60), "move": (0, -460, 0), "order": 3},
        },
        "bays": {"system": ((-218, uy + 60, 8), (218, uy + 408, 110))},
    }  # fmt: skip


def open_art(a):
    from machines import rs6000_inside_art

    return print_art.artwork(a) | rs6000_inside_art.artwork(a)


def open_kit(a, arts):
    from machines import rs6000_inside

    return rs6000_inside.open_kit(materials(a), a, arts, UNIT)
