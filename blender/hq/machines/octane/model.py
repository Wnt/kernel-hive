"""Silicon Graphics Octane (IP30, 1997) with its granite keyboard and three-button mouse. Sources, and which object is which
part: sources.md. The monitor is a model of its own, mon_20d11, placed by "with" in spec.json.

How the case comes apart (OG chapter 7; every item is a panel here):
  door          swings out to the right on its grey plate arm, about 92 degrees; here it leaves with the bezel that carries it
  power supply  two thumbscrews, straight back
  PCI blank     two screws, straight back
  system module two latches, straight back by its handle (left seen from behind)
  XIO module    two latches on one rod, straight back (right seen from behind)
  bezel         two release buttons over the first side slots; tips forward and lifts off the base
  cover         one moulding, top and both sides; lifts straight up when the bezel is off
"""


import math

import commodore as cbm
import geo
import pipeline as pl

from machines import merge, paint, place
from machines.octane import (
    art as octane_art, front as octane_front, input as octane_input, live as octane_live, rear as octane_rear
)
from machines.octane import case
from machines.octane import shape
from machines.octane.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

AT = (250.0, 168.3, 0.0)
MON_AT = (-155.0, 35.0, 0.0)  # the monitor's foot, as in spec.json; its 13W3 socket is at (32, 263.4, 197) from there
KB_AT = (-150.0, -335.0, 0.0)
MOUSE_AT = (132.0, -330.0, 0.0)


def materials(a):
    g = {"grain": a}
    gran = f"{a}/speck_gran.png"
    m = {
        "teal": pl.material("teal", "#195968", 0.44, normal=0.2, **g),
        "tealin": pl.material("teal_in", "#17505c", 0.5),
        "blank": pl.material("blank", "#164d5a", 0.45),
        "button": pl.material("button", "#1b5356", 0.46),
        "base": pl.material("base", "#424b52", 0.5, **g),
        "cast": pl.material("cast", "#b4b8b7", 0.55, 0.25, speck=f"{a}/octane_cast.png"),
        "sheet": pl.material("sheet", "#cdd0d0", 0.36, 0.5, speck=f"{a}/octane_zinc.png"),
        "gilt": pl.material("gilt", "#cbcac4", 0.34, 0.5, speck=f"{a}/octane_gilt.png"),
        "zinc": pl.material("zinc", "#cbc9c1", 0.4, 0.5),
        "steel": pl.material("steel", "#cfcfca", 0.28, 0.9),
        "nickel": pl.material("nickel", "#cdc8bd", 0.32, 0.8),
        "copper": pl.material("copper", "#a98870", 0.4, 0.7),
        "rod": pl.material("rod", "#7d7468", 0.45, 0.5),
        "gold": pl.material("gold", "#d3a02c", 0.35, 0.6),
        "chrome": pl.material("chrome", "#ddd5c3", 0.27, 0.85),
        "clear": pl.material("clear", "#8c9ea3", 0.18),
        "bar": pl.material("bar", "#2b3336", 0.2),
        "latch": pl.material("latch", "#364553", 0.42, normal=0.12, **g),
        "black": pl.material("black", "#1d1e21", 0.5),
        "fan": pl.material("fan", "#26272a", 0.45),
        "dark": pl.material("dark", "#1a1b1d", 0.6),
        "red": pl.material("red", "#b8252b", 0.4),
        "white": pl.material("white", "#e9e9e4", 0.4),
        "ivory": pl.material("ivory", "#d8d9d2", 0.4),
        "gran": pl.material("granite", "#aeb2a9", 0.56, speck=gran, **g),
        "kpanel": pl.material("kpanel", "#8d929c", 0.5),
        "seam": pl.material("seam", "#6d6c68", 0.6),
        "mouse": pl.material("mouse", "#b7b6b0", 0.5, **g),
        "cable": pl.material("cable", "#bdbab0", 0.5),
        "key": pl.material("key", "#dcdad0", 0.5, tex=f"{a}/octane_keys.png"),
        "keymod": pl.material("keymod", "#929a9c", 0.5, tex=f"{a}/octane_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/octane_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/octane_print.png"),
        "mesh": pl.material("mesh", "#ffffff", 0.5, 0.3, tex=f"{a}/octane_mesh.png"),
    }
    return m


def art(a):
    return octane_art.artwork(a)


def on_front(m, arts, name, x0, z, w, lift=0.12):
    """Print laid on the bowed front: left end at x0, centre height z, width w."""
    rect, asp = arts[name]
    h = w / asp

    def at(u, v):
        x, zz = x0 + (u + 0.5) * w, z + v * h
        return (x, shape.main(x, zz) - lift, zz)

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, 10, 1)


def badges(m, arts):
    """(on the door, on the lower front)"""
    import sgi

    cube = sgi.badge(m, 0.6, 57.8, 9.7, 0.0)
    y = shape.main(0.8, 57.6) - 0.85  # whole bars, standing on the surface
    lean = math.degrees(math.atan2(shape.main(0.8, 53.6) - shape.main(0.8, 61.6), 8))
    for p in cube:
        geo.move(p, (0, y, 0), (lean, 0, 0), (0, 0, 57.6))
    return [on_front(m, arts, "octane", -73.9, 256.0, 85.2)], [*cube, on_front(m, arts, "sgw", 13.4, 59.8, 52.4)]


def fold(parts, m, arts):
    """Small plain parts sample one patch each of the printed sheet; the bright metals share one material."""
    merge(parts, [(m["nickel"], m["steel"]), (m["copper"], m["steel"]), (m["zinc"], m["sheet"])])
    cbm.swatch(parts, arts["patch"], m["print"])
    return parts


def build(a, arts):
    m = materials(a)
    door_print, low_print = badges(m, arts)
    front = octane_front
    rear = octane_rear
    sets = {
        "cover": [case.cover(m)],
        "bezel": [case.left_strip(m), case.lower(m), case.back_roof(m), case.eave_run(m, 1), case.eave_run(m, -1), case.step_wall(m), *front.recess(m, arts), *front.switches(m, arts), *front.release(m), *low_print],
        "blanks": front.blanks(m),
        "lamp": [*front.light_bar(m), *octane_live.glow(m)],
        "door": octane_live.tag("door_front", case.door(m), case.step_wall(m, True), *door_print),
        "arm": octane_live.tag("door_arm", *front.arm(m)),
        "system": rear.system_module(m, arts),
        "xio": rear.xio_module(m, arts),
        "pci": rear.pci_blank(m, arts),
        "supply": rear.supply(m, arts),
        "body": [*case.base(m), *front.chassis(m, arts), *front.lockbar(m), *rear.frame(m, arts)],
    }
    for ps in sets.values():
        fold(ps, m, arts)
        place(ps, AT)
    keys = place(fold(octane_input.keyboard(m, arts), m, arts), KB_AT)
    mouse = place(fold(octane_input.mouse(m), m, arts), MOUSE_AT)
    x, y = AT[0], AT[1]
    leads = octane_input.leads(m, ((x + 112.4, y, 85.4), (x + 98.2, y, 85.4)), KB_AT, MOUSE_AT, (x - 6.6, y, 21.5))
    leads += octane_input.video(m, (x - 87.5, y, 277.6), (MON_AT[0] + 32.0, MON_AT[1] + 263.4, 197.0))
    fold(leads, m, arts)
    for ob in leads:  # nothing opens before its plugs are out: an opened machine stands without leads
        ob.name = "fill_" + ob.name
    b = sets["bezel"]
    off = (0, -200, 60)  # the bezel's way off; the door and its arm hang on it and go along
    back = {"of": "octane", "pivot": (x, y, 200)}
    panels = {
        "panel_door": {"of": "octane", "parts": sets["door"], "pivot": (x + 137, y - 250, 200), "axis": (0, 0, 1), "deg": 92, "move": (-22, off[1] - 6, off[2]), "order": 2},
        "panel_arm": {"of": "octane", "parts": sets["arm"], "pivot": (x + front.ARM_PIVOT[0], y + front.ARM_PIVOT[1], 300), "axis": (0, 0, 1), "deg": 155, "move": (8, off[1], off[2]), "order": 2},
        "panel_supply": {**back, "parts": sets["supply"], "move": (0, 190, 0), "order": 1},
        "panel_pci": {**back, "parts": sets["pci"], "move": (0, 120, 0), "order": 1},
        "panel_system": {**back, "parts": sets["system"], "move": (0, 260, 0), "order": 1},
        "panel_xio": {**back, "parts": sets["xio"], "move": (0, 260, 0), "order": 1},
        "panel_blanks": {**back, "parts": sets["blanks"], "move": (0, -330, 60), "order": 2},
        "panel_bezel": {**back, "parts": [*b, *sets["lamp"]], "move": off, "order": 2},
        "panel_cover": {**back, "parts": sets["cover"], "move": (0, 0, 260), "order": 3},
    }
    return {
        "groups": {"octane": sets["body"], "keyboard": keys, "mouse": mouse, "cables": leads},
        "ground": paint(m["base"]),
        "noao": ("cables",),
        "controls": octane_live.controls(AT, [ob for p in panels.values() for ob in p["parts"]], keys),
        "far": lambda: far(m),
        "far_size": 2048,
        "ao_size": {"octane": (2048, 2048), "keyboard": (1024, 1024), "mouse": (512, 512)},
        "panels": panels,
        "bays": {"octane": ((x - 120, y - 246, 45), (x + 120, y - 34, 285))},
    }


def far(m):
    out = [case.cover(m, False), case.left_strip(m, False), case.lower(m, False), case.door(m, False), case.back_roof(m, False), *case.base(m, False)]
    out.append(geo.face("far_rear", [(-137, 0.4, 32), (-141.6, 0.4, 0.6), (141.6, 0.4, 0.6), (137, 0.4, 32), (137, 0.4, 385), (124, 0.4, 393), (0, 0.4, 400), (-124, 0.4, 393), (-137, 0.4, 385)], (0, 1, 0), m["cast"]))
    # a core just under the skins, so that no joint is a hole
    core = []
    for y, g in ((-400, 9), (-120, 3.4), (-3, 3.4)):
        w = shape.W - g
        ring = [(-w, 34), (-w, 236), (-w, 372), (-112, None), (0, None), (112, None), (w, 372), (w, 236), (w, 34), (0, 34)]
        core.append([(x, max(y, min((shape.strip if x < -90 else shape.main)(x, 390 if z is None else z), -262) + 9), shape.roof(x, max(y, -290)) - g if z is None else z) for x, z in ring])
    out.append(geo.loft("far_core", core, m["teal"]))
    for sd in (-1, 1):  # the rolled roof edge over the slots
        out.append(case.eave_run(m, sd, False))
    out += octane_front.light_bar(m, False)
    out.append(geo.box("far_supply", (131, 38, 120.4), (-6.5, 19, 37), m["sheet"], 0))
    for pts, r in (([(93, -2, 234), (93, 36, 228), (93, 40, 206), (93, 40, 172), (93, 34, 156), (93, -2, 156)], 4.7), ([(45.9, 38, 151.7), (45.9, 60, 151.7), (28, 73, 133), (-37, 73, 69), (-59.1, 66, 47), (-59.1, 38, 46.7)], 3.6)):
        out.append(geo.loft("far_handle", [[(x + r * a, y, z + r * b) if i in (0, 5) else (x + r * a, y + r * b * 0.7, z - r * b * 0.7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i, (x, y, z) in enumerate(pts)], m["black"]))
    place(out, AT)
    return out + place(octane_input.far(m), KB_AT) + place(octane_input.far_mouse(m), MOUSE_AT)
