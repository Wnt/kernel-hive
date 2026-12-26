"""hp workstation c3700 (A6057B, 2001), the last of HP's PA-RISC desk workstations of the C class, with keyboard, mouse and leads.
The tower stands on the desk to the right of the display, as on the photos of a running one. The display is the companion mon_p1130.

Desk frame: origin at the desk-top centre, front -Y, millimetres. The machine's own frame: c3700_layout. How it opens (service
handbook, chapter 4): press the two round buttons at the front's right edge, swing the front to the left and lift it off; undo
two thumbscrews at the rear, swing the left panel out by its rear edge and unhook it.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import c3700_art as artset
from machines import c3700_case as case
from machines import c3700_desk as desk
from machines import c3700_front as front
from machines import c3700_layout as lay
from machines import c3700_live as live
from machines import c3700_rear as rear
from machines import mon_p1130, paint, place

AT = (272.0, -240.0, 0.0)
MON = (-140.0, 0.0, 0.0)  # middle of the display's foot, as in c3700.json
KEYS = (-140.0, -330.0, 0.0)
MOUSE = (147.0, -368.0, 0.0)


def art(a):
    return artset.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "bezel": pl.material("bezel", "#59554f", 0.62, normal=0.32, **g),
        "case": pl.material("case", "#555451", 0.55, normal=0.25, **g),
        "blue": pl.material("blue", "#8292b8", 0.5, normal=0.25, **g),
        "beige": pl.material("beige", "#c0b49b", 0.5, normal=0.25, **g),
        "galv": pl.material("galv", "#b9bbb4", 0.45, 0.3, normal=0.05, **g),
        "steel": pl.material("steel", "#c9c9c6", 0.3, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/c37_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/c37_print.png"),
        "kcase": pl.material("kcase", "#cac7bf", 0.58, **g),
        "key": pl.material("key", "#cbc2ae", 0.5, tex=f"{a}/hpkeys.png"),
        "mouse": pl.material("mouse", "#c6c3ba", 0.42, **g),
    }
    for n, c in artset.SWATCH.items():  # all of these end up in `print`, see commodore.swatch
        m[n] = pl.material(n, "#%02x%02x%02x" % c, 0.5)
    m["lilac"], m["blank"] = m["lcdrim"], m["galv"]
    return m


def tower(m, arts):
    """(chassis with everything in it, front panel, left panel) in the machine's own frame."""
    moving, still = live.drive(m, arts)
    body = (
        case.cover(m)
        + case.runners(m)
        + front.arch(m)
        + front.unit(m, arts)
        + front.dark(m)
        + rear.rear(m, arts)
        + moving
        + still
    )
    return body, front.panel(m, arts), case.side(m, arts)


def build(a, arts):
    m = materials(a)
    body, face, side = tower(m, arts)
    keys, mouse = desk.keyboard(m, arts), desk.mouse(m, arts)
    socket = tuple(geo.Vector(mon_p1130.VIDEO) - geo.Vector((0, mon_p1130.FOOT_Y, 0)) + geo.Vector(MON))
    cords = desk.leads(m, arts, AT, KEYS, MOUSE, socket)
    for group in (body, face, side, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
    place([*body, *face, *side], AT)
    place(keys, KEYS)
    place(mouse, MOUSE)
    groups = {"system": body, "keyboard": keys, "mouse": mouse, "cables": cords}
    x, y, z = AT
    h = lay.HALF

    def far():
        return place(case.far(m), AT) + desk.far(m, KEYS, MOUSE)

    return {
        "groups": groups,
        "controls": live.controls(groups | {"front": face}),
        "ground": paint(m["case"]),
        "far": far,
        "noao": (),
        "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_front": {
                "of": "system",
                "parts": face,
                "pivot": (x - h, y + 22, 0),
                "axis": (0, 0, 1),
                "deg": -100,
                "order": 1,
            },
            "panel_side": {
                "of": "system",
                "parts": side,
                "pivot": (x - h, y + 22, 0),
                "axis": (0, 0, 1),
                "deg": 45,
                "move": (-160, 0, 0),
                "order": 2,
            },
        },
        "bays": {"system": ((x - h + 3, y + 40, 16), (x + h - 3, y + lay.POCKET - 6, 440))},
    }


from machines.c3700_open import open_art, open_kit  # noqa: E402, F401
